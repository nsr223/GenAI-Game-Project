from unittest.mock import Mock

import pytest
from fastapi.testclient import TestClient

from frontend import saves
from frontend.saves import MAX_TOKEN
from frontend.server import app
from game import Game


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setenv("SAVE_SECRET", "unit-test-key".ljust(32, "."))
    with TestClient(app) as client:
        yield client


def send(client, action, save=None, target=None):
    response = client.post("/action", json={"action": action, "save": save, "target": target})
    assert response.status_code == 200
    return response.json()


def test_action_sequence(client):
    fresh = send(client, "new")
    start = Game.new().view()
    for key in ("turn", "exits", "objects", "npcs_present", "evidence", "topics"):
        assert fresh["view"][key] == start[key]
    assert fresh["view"]["location"] == {k: start["location"][k] for k in ("id", "name", "deck")}
    result = send(client, "inspect", fresh["save"], "player_desk")
    assert result["view"]["turn"] == 1 and result["message"]
    for target in ("crew_quarters", "main_corridor"):
        result = send(client, "move", result["save"], target)
        assert result["events"][0]["type"] == "moved"
    locked = next(e for e in result["view"]["exits"] if e["id"] == "wet_lab")
    refused = send(client, "move", result["save"], "wet_lab")
    assert refused["view"]["location"]["id"] == "main_corridor"
    # The locked door also opens a lead and reveals a question for the captain (topic discovery).
    assert refused["message"] == (locked["locked_text"] + "\nNew lead · The captain has secured the wet lab. "
                                  "Ask Sarah for access; she will want a reason, such as what Olivia needs to compare."
                                  "\nNew topic for Capt. Sarah Morgan · "
                                  "Explain Olivia's need for scene details and request wet-lab inspection")
    assert {"type": "topic_offered", "npc": "sarah_morgan",
            "label": "Explain Olivia's need for scene details and request wet-lab inspection"} in refused["events"]
    moved = send(client, "move", refused["save"], "mess_hall")
    forged = send(client, "move", moved["save"], "wet_lab")
    assert forged["view"]["location"]["id"] == "mess_hall"
    assert send(client, "resume", forged["save"])["view"] == forged["view"]


def test_startup_key_retained_then_reloaded(client, monkeypatch):
    saved = send(client, "new")
    monkeypatch.setenv("SAVE_SECRET", "other-test-key".ljust(32, "."))
    assert send(client, "resume", saved["save"])["view"] == saved["view"]
    with TestClient(app) as other:
        assert send(other, "resume", saved["save"])["error"] == "invalid_save"


def test_unset_secret_uses_a_stable_fallback(monkeypatch):
    monkeypatch.setattr("frontend.server.load_dotenv", lambda _: None)
    monkeypatch.delenv("SAVE_SECRET", raising=False)
    with TestClient(app) as first:
        fresh = send(first, "new")
        assert "temporary_save" not in fresh
    with TestClient(app) as restarted:
        assert send(restarted, "resume", fresh["save"])["view"] == fresh["view"]
    monkeypatch.setenv("SAVE_SECRET", "42")
    with TestClient(app) as short:
        assert send(short, "resume", fresh["save"])["error"] == "invalid_save"
        assert send(short, "resume", send(short, "new")["save"])["view"]


def test_save_limit_leaves_prior_investigation_usable(client, monkeypatch):
    fresh = send(client, "new")
    with monkeypatch.context() as limit:
        limit.setattr(saves, "pack", Mock(side_effect=saves.InvalidSave))
        rejected = send(client, "inspect", fresh["save"], "player_desk")
        assert rejected["error"] == "save_limit"
        assert "save" not in rejected and "view" not in rejected
    assert send(client, "resume", fresh["save"])["view"] == fresh["view"]
    moved = send(client, "move", fresh["save"], "crew_quarters")
    assert moved["view"]["location"]["id"] == "crew_quarters"
    assert moved["view"]["turn"] == 1


def test_invalid_inputs(client):
    for token in (None, "broken", "x" * (MAX_TOKEN + 5000)):
        assert send(client, "resume", token)["error"] == "invalid_save"
    assert send(client, "talk")["error"] == "invalid_action"
    assert send(client, "inspect", target={})["error"] == "invalid_action"
    assert client.post("/action", content="[").json()["error"] == "invalid_action"
    for url in ("/docs", "/redoc", "/openapi.json"):
        assert client.get(url).status_code == 404


def test_import_accepts_a_save_from_another_server_and_re_signs_it(client):
    foreign_key = b"another-deployment-key".ljust(32, b".")
    game = Game.new()
    game.move("crew_quarters")
    foreign = saves.pack(game.to_dict(), foreign_key)
    assert send(client, "resume", foreign)["error"] == "invalid_save"
    imported = send(client, "import", foreign)
    assert imported["view"]["location"]["id"] == "crew_quarters"
    assert imported["save"] != foreign
    assert send(client, "resume", imported["save"])["view"] == imported["view"]


def test_import_of_own_save(client):
    fresh = send(client, "new")
    moved = send(client, "move", fresh["save"], "crew_quarters")
    assert send(client, "import", moved["save"])["view"] == moved["view"]


def test_import_of_a_closed_investigation(content):
    from copy import deepcopy
    from frontend.server import act
    from tests.helpers import goto
    content = deepcopy(content)
    content.rules["accusation"]["allow_continue_after_failure"] = False
    game = Game.new(content=content)
    goto(game, "bridge")
    key, other = b"k" * 32, b"o" * 32
    closed = act({"action": "accuse", "save": saves.pack_game(game, other), "target": "sarah_morgan"}, other, content)
    assert closed["ending"]
    reopened = act({"action": "import", "save": closed["save"]}, key, content)
    assert reopened["ending"] == closed["ending"] and reopened["outcome"] == "inconclusive"
    assert act({"action": "move", "save": reopened["save"], "target": "main_corridor"}, key, content)["error"] == "closed"


def test_import_refuses_garbage(client):
    for broken in ["", "not a save", "v1.AAAA.deadbeef", None, "x" * (MAX_TOKEN + 1)]:
        assert send(client, "import", broken)["error"] == "invalid_save"
