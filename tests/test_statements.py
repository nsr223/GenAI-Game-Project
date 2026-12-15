"""Recorded statements in the conversation: fixed wording in the record, voiced by the LLM in the chat.

These tests cover ``prompts.statement_delivery: llm``. The game itself ships with ``verbatim``
(pre-recorded voice lines); that mode is tested in test_statement_voices.py.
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
from game.prompts import build_npc_prompt
from tests.helpers import do, goto

MAYA_CLAIM = "I was already in bed when Olivia came in. I did not leave the room again that night."
QUESTION = "Where were you last night?"
STATEMENT_HEADING = "## What you are telling the auditor now"
ALREADY_TOLD = "## What you have already told the auditor"
KEY = b"statement-fixture-only".ljust(32, b".")


@pytest.fixture
def content(content):
    """The shipped content, with fixed statements voiced by the LLM instead of said verbatim."""
    prompts = {**content.rules.get("prompts", {}), "statement_delivery": "llm"}
    return dataclasses.replace(content, rules={**content.rules, "prompts": prompts})


def section(prompt, heading):
    """Text of one prompt section, up to the next heading."""
    rest = prompt.split(heading, 1)[1]
    return rest.split("\n## ", 1)[0]


def at_maya(content, llm=None):
    game = Game.new(content=content, llm=llm)
    goto(game, "dry_lab")
    return game


def test_statement_topic_is_voiced_once_and_recorded_with_fixed_wording(content):
    # The reply even contradicts the claim: the record keeps the engine's wording regardless.
    llm = FakeLLM(["*She folds her arms.* I went to bed early. **Nothing** else happened."])
    game = at_maya(content, llm)
    result = game.interact("ask_maya_whereabouts")
    assert result.ok and result.message == ""
    assert result.reply == "*She folds her arms.* I went to bed early. **Nothing** else happened."
    assert len(llm.calls) == 1
    (claim,) = game.state.claims
    assert claim.text == MAYA_CLAIM
    assert {"type": "claim_recorded", "speaker": "maya_chen", "topic": "whereabouts_critical_window",
            "text": MAYA_CLAIM} in result.events
    # The model is asked to say it now; it is not yet listed as something already said.
    prompt = llm.last_system_prompt
    assert MAYA_CLAIM in section(prompt, STATEMENT_HEADING)
    assert MAYA_CLAIM not in section(prompt, ALREADY_TOLD)
    assert llm.calls[0]["messages"][-1] == {"role": "user", "content": QUESTION}
    assert game.state.conversations["maya_chen"] == [
        {"role": "user", "content": QUESTION}, {"role": "assistant", "content": result.reply}]


def test_later_turns_treat_the_statement_as_already_said(content):
    llm = FakeLLM(["I was in bed.", "As I said."])
    game = at_maya(content, llm)
    game.interact("ask_maya_whereabouts")
    assert game.talk("maya_chen", "Are you sure?").ok
    prompt = llm.last_system_prompt
    assert STATEMENT_HEADING not in prompt
    assert MAYA_CLAIM in section(prompt, ALREADY_TOLD)
    assert [m["content"] for m in llm.calls[-1]["messages"]] == [QUESTION, "I was in bed.", "Are you sure?"]


@pytest.mark.parametrize("failure", [RuntimeError("provider down"), "   "])
def test_statement_survives_a_missing_voice(content, failure):
    def respond(prompt, messages):
        if isinstance(failure, Exception):
            raise failure
        return failure

    game = at_maya(content, FakeLLM(responder=respond))
    result = game.interact("ask_maya_whereabouts")
    assert result.ok and result.reply is None
    assert result.message == content.interactions["ask_maya_whereabouts"].result_text
    assert game.state.claims[0].text == MAYA_CLAIM
    assert game.state.conversations.get("maya_chen", []) == []


def test_without_llm_the_topic_stays_deterministic(content):
    game = at_maya(content)
    result = game.interact("ask_maya_whereabouts")
    assert result.ok and result.reply is None and result.message
    assert game.state.claims[0].text == MAYA_CLAIM


def test_placeholder_statements_and_fixed_grants_do_not_call_the_model(content):
    # No claim in the data is TBD right now; make Daniel's a placeholder again for this test.
    daniel = content.interactions["ask_daniel_whereabouts"]
    placeholder = dataclasses.replace(daniel, effects={"record_claim": {
        "topic": "whereabouts_critical_window", "text": "[TBD] Daniel's account of the evening.", "tbd": True}})
    llm = FakeLLM()
    game = Game.new(content=dataclasses.replace(
        content, interactions={**content.interactions, daniel.id: placeholder}), llm=llm)
    # A TBD claim records a placeholder that must not be voiced (it would invite an invented alibi).
    result = do(game, "ask_daniel_whereabouts")
    assert result.reply is None and {"type": "claim_recorded", "speaker": "daniel_reyes",
                                      "topic": "whereabouts_critical_window", "text": ""} in result.events
    # An approved reply describes the grant, with no model call.
    result = do(game, "tell_sarah_about_warning")
    assert result.reply == content.interactions["tell_sarah_about_warning"].reply_text
    assert not llm.calls


WHEREABOUTS = ["maya", "daniel", "thomas", "sarah", "olivia", "lucas"]


@pytest.mark.parametrize("name", WHEREABOUTS)
def test_every_whereabouts_question_gets_a_voiced_answer(content, name):
    inter = content.interactions[f"ask_{name}_whereabouts"]
    llm = FakeLLM(["In my own words."])
    game = Game.new(content=content, llm=llm)
    result = do(game, inter.id)
    claim = inter.effects["record_claim"]
    assert result.reply == "In my own words." and len(llm.calls) == 1
    assert claim["text"] in section(llm.last_system_prompt, STATEMENT_HEADING)
    assert "[TBD" not in claim["text"] and not claim.get("tbd")
    # Spoiler-free: none of the solution's terms, and nobody accounts for the critical minutes.
    for term in ("22:35", "22:45", "reference mass", "calibration", "Nereid", "killed", "struck"):
        assert term.lower() not in claim["text"].lower()


@pytest.mark.parametrize("name", [n for n in WHEREABOUTS if n != "maya"])
def test_drafted_statements_stay_flagged_as_proposed(content, name):
    # Only Maya's lie is fixed canon (Story §7.1). The other five are drafts for the alibi owners.
    inter = content.interactions[f"ask_{name}_whereabouts"]
    assert "effects" in inter.tbd and "PROPOSED" in inter.tbd_note
    assert any(line.startswith(f"interaction {inter.id}: effects - PROPOSED") for line in content.tbd_report())


def test_statement_prompt_is_only_added_with_a_statement(content):
    game = at_maya(content)
    assert STATEMENT_HEADING not in build_npc_prompt(content, game.state, "maya_chen")
    prompt = build_npc_prompt(content, game.state, "maya_chen", statement="Fixed words.")
    assert prompt.rstrip().endswith("this is being written down.")
    assert '"Fixed words."' in section(prompt, STATEMENT_HEADING)


# ---------------------------------------------------------------- player server layer

def topic(content, game, voice):
    option = next(t for t in act({"action": "resume", "save": pack_game(game, KEY)}, KEY, content)["view"]["topics"]
                  if t["label"] == "Ask Maya where she was last night")
    assert option["question"] == QUESTION
    return act({"target": "maya_chen", "topic": option["id"], "save": pack_game(game, KEY)},
               KEY, content, endpoint="topic", voice=voice)


def test_chat_shows_the_voiced_answer_then_the_recorded_statement(content):
    result = topic(content, at_maya(content), FakeLLM(["I was in bed, I think."]))
    assert result["reply"] == "I was in bed, I think." and result["message"] == ""
    assert [(line["role"], line["content"]) for line in result["history"]["maya_chen"]] == [
        ("user", QUESTION),
        ("assistant", "I was in bed, I think."),
        ("notice", "Statement recorded · “" + MAYA_CLAIM + "”"),
    ]
    assert result["journal"]["statements"][0]["text"] == MAYA_CLAIM
    assert {"type": "claim_recorded"} in result["events"]  # the internal topic id stays private
    assert "whereabouts_critical_window" not in str(result)


def test_chat_falls_back_to_fixed_text_when_the_voice_fails(content):
    def fail(prompt, messages):
        raise RuntimeError("provider down")

    result = topic(content, at_maya(content), FakeLLM(responder=fail))
    assert result["reply"] is None and not result["retryable"]
    assert [(line["role"], line["content"]) for line in result["history"]["maya_chen"]] == [
        ("user", QUESTION),
        ("narration", content.interactions["ask_maya_whereabouts"].result_text),
        ("notice", "Statement recorded · “" + MAYA_CLAIM + "”"),
    ]


def test_topics_without_question_speak_their_label(content):
    game = Game.new(content=content)
    goto(game, "bridge")
    view = act({"action": "resume", "save": pack_game(game, KEY)}, KEY, content)["view"]
    discovery = next(t for t in view["topics"] if t["label"] == "Ask what happened when Elena was found")
    assert discovery["question"] == discovery["label"]


def test_validation_rejects_question_on_present_interaction(tmp_path, repo_root):
    data = tmp_path / "data"
    shutil.copytree(repo_root / "data", data)
    raw = yaml.safe_load((data / "interactions.yaml").read_text(encoding="utf-8"))
    shown = next(i for i in raw["interactions"] if i["id"] == "sarah_shown_recording")
    shown["question"] = "What do you make of this?"
    (data / "interactions.yaml").write_text(yaml.safe_dump(raw), encoding="utf-8")
    with pytest.raises(ContentError, match="question only applies to topic interactions"):
        load_content(data, root=tmp_path)
