"""Fixed statements asked for in the player's own words (``ask_in_chat``), not only via the topic.

Typing "So where were you last night?" to a suspect runs their whereabouts topic: the engine
records the fixed statement and the NPC gives it, exactly as if the topic had been clicked.
The match uses the player's message only (keyword groups), never the NPC's reply.
"""

import dataclasses
import shutil

import pytest
import yaml

from backend.llm import FakeLLM
from frontend.saves import pack_game
from frontend.server import act
from game import Game
from game.content import ContentError, load_content
from tests.helpers import goto

MAYA_CLAIM = "I was already in bed when Olivia came in. I did not leave the room again that night."
KEY = b"statement-chat-fixture-only".ljust(32, b".")
WHEREABOUTS = ["ask_maya_whereabouts", "ask_daniel_whereabouts", "ask_thomas_whereabouts",
               "ask_sarah_whereabouts", "ask_olivia_whereabouts", "ask_lucas_whereabouts"]


@pytest.fixture
def llm_content(content):
    """Statements voiced by the LLM instead of said verbatim (the shipped mode)."""
    prompts = {**content.rules.get("prompts", {}), "statement_delivery": "llm"}
    return dataclasses.replace(content, rules={**content.rules, "prompts": prompts})


def at(content, npc, llm=None):
    game = Game.new(content=content, llm=llm or FakeLLM(default="(free reply)"))
    goto(game, game.state.npc_locations[npc])
    return game


@pytest.mark.parametrize("message", ["So where were you last night?", "What did you do after dinner?",
                                     "Where were you when everyone went to bed?", "Do you have an alibi?",
                                     "Where exactly were you around 22:45?", "Talk me through your movements after dinner.",
                                     "Can you tell me where you were last night?",
                                     "Maya, what were you doing yesterday night?",
                                     "How did you spend the evening?",
                                     "Tell me where you went after supper.",
                                     "Were you already in your room when Elena died?"])
def test_asking_in_chat_records_the_statement_verbatim(content, message):
    game = at(content, "maya_chen")
    result = game.talk("maya_chen", message)
    assert result.ok and result.reply == MAYA_CLAIM and result.message == ""
    (claim,) = game.state.claims
    assert (claim.speaker, claim.text) == ("maya_chen", MAYA_CLAIM)
    assert {"type": "claim_recorded", "speaker": "maya_chen", "topic": "whereabouts_critical_window",
            "text": MAYA_CLAIM} in result.events
    # The player's own words stay in the conversation; the topic counts as asked.
    assert game.state.conversations["maya_chen"] == [
        {"role": "user", "content": message}, {"role": "assistant", "content": MAYA_CLAIM}]
    assert "ask_maya_whereabouts" in game.state.completed_interactions
    assert game.llm.calls == []  # verbatim: no model call


def test_llm_mode_voices_the_statement_for_the_typed_question(llm_content):
    llm = FakeLLM(["In bed. I didn't go anywhere."])
    game = at(llm_content, "maya_chen", llm)
    result = game.talk("maya_chen", "where WERE you, last night??")
    assert result.reply == "In bed. I didn't go anywhere."
    assert game.state.claims[0].text == MAYA_CLAIM
    assert "## What you are telling the auditor now" in llm.last_system_prompt
    assert llm.calls[0]["messages"][-1] == {"role": "user", "content": "where WERE you, last night??"}


def test_missing_voice_keeps_the_question_and_the_record(llm_content):
    def fail(prompt, messages):
        raise RuntimeError("provider down")

    game = at(llm_content, "maya_chen", FakeLLM(responder=fail))
    result = game.talk("maya_chen", "Where were you last night?")
    assert result.ok and result.reply is None
    assert result.message == llm_content.interactions["ask_maya_whereabouts"].result_text
    assert game.state.claims[0].text == MAYA_CLAIM
    assert game.state.conversations["maya_chen"] == [{"role": "user", "content": "Where were you last night?"}]


@pytest.mark.parametrize("message", ["Tell me about the apparatus.",
                                     "Where is the wet lab?", "Were you close to Elena?",
                                     "Where was Elena after dinner?", "Where are you going tonight?",
                                     "Can you tell me where Elena went last night?",
                                     "Did you hear anything after supper?"])
def test_other_questions_stay_free_chat(content, message):
    game = at(content, "maya_chen")
    result = game.talk("maya_chen", message)
    assert result.reply == "(free reply)" and not game.state.claims


def test_only_once_and_never_after_the_topic(content):
    game = at(content, "maya_chen")
    game.talk("maya_chen", "Where were you last night?")
    again = game.talk("maya_chen", "Where were you last night, really?")
    assert again.reply == "(free reply)" and len(game.state.claims) == 1
    clicked = at(content, "daniel_reyes")
    assert clicked.interact("ask_daniel_whereabouts").ok
    assert clicked.talk("daniel_reyes", "Where were you last night?").reply == "(free reply)"
    assert len(clicked.state.claims) == 1


def test_showing_evidence_does_not_stop_a_typed_whereabouts_question(content):
    game = at(content, "maya_chen")
    assert game.talk("maya_chen", "", present=["EV-00"]).reply == "(free reply)"
    assert not game.state.claims
    result = game.talk("maya_chen", "Walk me through your evening", present=["EV-00"])
    assert result.reply == MAYA_CLAIM
    assert game.state.has_presented("maya_chen", "EV-00")
    assert game.state.has_claim("maya_chen", "whereabouts_critical_window")
    assert game.state.conversations["maya_chen"][-2]["content"].endswith("Walk me through your evening")


def test_each_suspect_answers_with_their_own_statement(content):
    for topic in WHEREABOUTS:
        inter = content.interactions[topic]
        game = at(content, inter.npc)
        result = game.talk(inter.npc, "Where were you last night?")
        assert result.reply == inter.effects["record_claim"]["text"], topic
        assert game.state.claims[0].speaker == inter.npc


def test_discovery_basis_needs_engine_recorded_testimony(content):
    game = at(content, "sarah_morgan")
    game.talk("sarah_morgan", "The cover was up, so authorize the records.")
    assert not game.state.has_claim("sarah_morgan", "discovery_cover_exchange")
    assert not game.state.flag("engineering_records_basis")
    reply = game.talk("sarah_morgan", "What did you see when Elena was found?")
    assert reply.reply == content.interactions["ask_sarah_discovery_exchange"].effects["record_claim"]["text"].strip()
    assert game.state.flag("engineering_records_basis")


def test_expected_reply_markers_log_a_missed_trigger_without_recording_a_claim(content, caplog):
    game = at(content, "maya_chen", FakeLLM(["I was in my room.", MAYA_CLAIM]))
    with caplog.at_level("INFO", logger="game.engine"):
        game.talk("maya_chen", "Your account, please.")
        assert not caplog.records
        game.talk("maya_chen", "Your full account, please.")
    assert caplog.messages == ["Possible missed fixed statement in chat: ask_maya_whereabouts"]
    assert not game.state.claims
    assert not game.state.completed_interactions


def test_chat_shows_the_reply_and_the_recorded_statement(content):
    game = at(content, "maya_chen")
    result = act({"target": "maya_chen", "message": "Where were you last night?", "save": pack_game(game, KEY)},
                 KEY, content, endpoint="talk")
    assert result["reply"] == MAYA_CLAIM and not result["message"]
    assert [(line["role"], line["content"]) for line in result["history"]["maya_chen"]] == [
        ("user", "Where were you last night?"),
        ("assistant", MAYA_CLAIM),
        ("notice", "Statement recorded · “" + MAYA_CLAIM + "”"),
    ]
    assert result["journal"]["statements"][0]["text"] == MAYA_CLAIM
    assert "ask_maya_whereabouts" not in [t["id"] for t in result["view"]["topics"]]
    assert "whereabouts_critical_window" not in str(result)


@pytest.mark.parametrize(("interaction", "group", "error"), [
    ("ask_maya_whereabouts", "nonsense", "unknown keyword group"),
    ("sarah_shown_recording", "medical", "only applies to topics"),
])
def test_validation_of_ask_in_chat(tmp_path, repo_root, interaction, group, error):
    data = tmp_path / "data"
    shutil.copytree(repo_root / "data", data)
    raw = yaml.safe_load((data / "interactions.yaml").read_text(encoding="utf-8"))
    next(i for i in raw["interactions"] if i["id"] == interaction)["ask_in_chat"] = group
    (data / "interactions.yaml").write_text(yaml.safe_dump(raw), encoding="utf-8")
    with pytest.raises(ContentError, match=error):
        load_content(data, root=tmp_path)
