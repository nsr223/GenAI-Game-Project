"""Movement and access checks (World §2.3, §3.2, §5, §10.3-10.4)."""

import pytest

from game import Game
from tests.helpers import do, goto


@pytest.fixture
def game(content):
    return Game.new(content=content)


def test_start_state(game):
    assert game.state.location == "sleeping_room_b"  # Story §7.3
    assert game.state.collected_evidence_ids == ["EV-00"]
    assert game.state.flag("wet_lab_secured")
    assert game.state.personal_storage_search_authorized == ["personal_storage_player"]


def test_non_adjacent_move_fails(game):
    result = game.move("bridge")
    assert not result.ok
    assert game.state.location == "sleeping_room_b"


def test_unknown_location_fails(game):
    assert not game.move("secret_passage").ok


def test_wet_lab_locked_from_main_corridor(game):
    goto(game, "main_corridor")
    result = game.move("wet_lab")
    assert not result.ok
    assert "secured" in result.message
    assert game.state.location == "main_corridor"


def test_wet_lab_locked_from_dry_lab_internal_door(game):
    goto(game, "dry_lab")
    assert not game.move("wet_lab").ok
    assert game.state.location == "dry_lab"


def test_wet_lab_opens_after_authorization(game):
    do(game, "ask_olivia_initial_observations")
    do(game, "request_wet_lab_inspection")
    goto(game, "dry_lab")
    assert game.move("wet_lab").ok
    assert game.move("main_corridor").ok


def test_crew_quarters_lead_to_two_shared_sleeping_rooms(game):
    # World §2.3 / §3.6: no private cabins.
    goto(game, "crew_quarters")
    assert {e["id"] for e in game.view()["exits"]} == {"main_corridor", "sleeping_room_a", "sleeping_room_b"}
    result = game.move("sleeping_room_a")
    assert not result.ok and "Room A" in result.message
    assert game.move("sleeping_room_b").ok  # the player's own room


def test_room_a_opens_after_telling_sarah_about_the_warning(game):
    goto(game, "crew_quarters")
    assert not game.move("sleeping_room_a").ok
    do(game, "tell_sarah_about_warning")
    goto(game, "sleeping_room_a")
    assert game.state.location == "sleeping_room_a"


def test_equipment_storage_and_engine_room_locked(game):
    goto(game, "lower_corridor")
    assert not game.move("equipment_storage").ok
    assert not game.move("engine_room").ok


def test_aft_deck_closed_by_storm(game):
    game.state.location = "equipment_storage"
    assert not game.move("aft_work_deck").ok


def test_view_marks_locked_exits(game):
    goto(game, "main_corridor")
    exits = {e["id"]: e for e in game.view()["exits"]}
    assert exits["wet_lab"]["accessible"] is False
    assert exits["wet_lab"]["locked_text"]
    assert exits["mess_hall"]["accessible"] is True


def test_view_has_no_internal_flags(game):
    view = game.view()
    text = repr(view)
    for flag in game.state.flags:
        assert flag not in text
    assert "maya_chen" not in repr(view["topics"])  # Maya isn't in the player's sleeping room
