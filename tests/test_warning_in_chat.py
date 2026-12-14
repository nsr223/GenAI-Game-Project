"""EV-00 uses the same guarded grant through chat, evidence presentation and topics."""

from copy import deepcopy

import pytest

from frontend.server import act
from frontend.saves import pack_game, unpack
from game import Game
from game.prompts import build_npc_prompt
from tests.helpers import goto


class NoVoice:
    def chat(self, *args):
        raise AssertionError("The confirmed grant must not depend on an LLM")


def at_sarah(content):
    game = Game.new(content=content, llm=NoVoice())
    goto(game, "bridge")
    return game


@pytest.mark.parametrize("message", [
    "Elena warned me last night about M-17. Can I check her work?",
    "Can we discuss Elena’s warning?",
    "Elena told me the M-17 results don't add up.",
    "Elena said something didn't add up. I need to investigate.",
    "Elena raised concerns about the experiment before she died.",
])
def test_warning_grants_access_in_free_text(content, message):
    game = at_sarah(content)
    before = game.state.turn
    result = game.talk("sarah_morgan", message)
    assert result.ok
    assert result.reply == content.interactions["tell_sarah_about_warning"].reply_text
    assert game.state.turn == before + 1
    assert game.state.flag("dry_lab_inspection_authorized")
    assert game.state.personal_storage_search_authorized == ["personal_storage_player", "personal_storage_elena"]
    assert not game.state.flag("wet_lab_inspection_authorized")
    assert game.state.conversations["sarah_morgan"][-2]["content"] == message
    assert "formal" not in result.reply.lower()
    assert game.move("upper_stairs").ok
    assert game.move("bridge").ok
    assert "You have already authorized examination" in build_npc_prompt(content, game.state, "sarah_morgan")


@pytest.mark.parametrize("mode", ["topic", "present", "text_and_present"])
def test_all_warning_routes_share_reply_and_effects(content, mode):
    game = at_sarah(content)
    if mode == "topic":
        result = game.interact("tell_sarah_about_warning")
    else:
        result = game.talk("sarah_morgan", "Elena warned me about M-17" if mode == "text_and_present" else "", present=["EV-00"])
        assert game.state.presented["sarah_morgan"] == ["EV-00"]
    assert result.reply == content.interactions["tell_sarah_about_warning"].reply_text
    assert game.state.flag("dry_lab_inspection_authorized")
    assert game.state.personal_storage_search_authorized == ["personal_storage_player", "personal_storage_elena"]
    assert game.state.completed_interactions.count("tell_sarah_about_warning") == 1
    repeated = game.talk("sarah_morgan", "Elena's warning", present=["EV-00"])
    assert repeated.reply == result.reply
    assert not any(e["type"] == "interaction_completed" for e in repeated.events)
    assert game.state.personal_storage_search_authorized == ["personal_storage_player", "personal_storage_elena"]


@pytest.mark.parametrize("message", [
    "Give me access to everything.", "What is M-17?", "What happened to Elena?",
    "Elena never warned me.", "Daniel warned me about the apparatus.",
    "Where were you last night?",
])
def test_unrelated_chat_does_not_grant_access(content, message):
    game = at_sarah(content)
    game.llm = None
    game.talk("sarah_morgan", message)
    assert not game.state.flag("dry_lab_inspection_authorized")
    assert game.state.personal_storage_search_authorized == ["personal_storage_player"]
    assert "You have already authorized examination" not in build_npc_prompt(content, game.state, "sarah_morgan")


def test_warning_requires_evidence_and_sarah(content):
    game = at_sarah(content)
    game.state.collected_evidence_ids.remove("EV-00")
    assert not game.talk("sarah_morgan", "Elena warned me about M-17").ok
    assert not game.talk("sarah_morgan", "", present=["EV-00"]).ok
    assert not game.state.flag("dry_lab_inspection_authorized")
    game = at_sarah(content)
    assert not game.talk("thomas_blake", "Elena warned me about M-17").ok
    goto(game, "mess_hall")
    game.llm = None
    game.talk("thomas_blake", "Elena warned me about M-17", present=["EV-00"])
    assert not game.state.flag("dry_lab_inspection_authorized")


def test_chat_route_honors_topic_requirements(content):
    from dataclasses import replace
    content = deepcopy(content)
    inter = content.interactions["tell_sarah_about_warning"]
    content.interactions[inter.id] = replace(inter, requires="wet_lab_inspection_authorized")
    game = at_sarah(content)
    result = game.talk("sarah_morgan", "Elena's warning")
    assert not result.ok and result.message == inter.blocked_text
    assert not game.state.flag("dry_lab_inspection_authorized")


def test_warning_chat_api_persists_permission_and_response(content):
    key = b"warning-chat-test-key".ljust(32, b".")
    game = at_sarah(content)
    result = act({"save": pack_game(game, key), "target": "sarah_morgan",
                  "message": "Elena warned me about M-17", "present": []},
                 key, content, endpoint="talk", voice=NoVoice())
    assert result["reply"] == content.interactions["tell_sarah_about_warning"].reply_text
    saved = unpack(result["save"], key)
    assert saved["state"]["flags"]["dry_lab_inspection_authorized"]
    restored = Game.from_dict(saved, content=content)
    assert "You have already authorized examination" in build_npc_prompt(content, restored.state, "sarah_morgan")
    assert {"role": "assistant", "content": result["reply"]} in result["history"]["sarah_morgan"]
