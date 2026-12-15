"""Shared sleeping rooms and personal-storage searches (World §3.6, §5.1; Story §7.3; Evidence §4.4)."""

import pytest

from game import Game
from game.prompts import build_npc_prompt
from tests.helpers import do, goto, inspect_at

MAYA_CLAIM = "I was already in bed when Olivia came in. I did not leave the room again that night."


@pytest.fixture
def game(content):
    return Game.new(content=content)  # no LLM: talk() still runs the deterministic rules


def _get_ev18(game):
    do(game, "ask_lucas_for_footage")
    inspect_at(game, "editing_room", "editing_workstation")
    assert game.state.has_collected("EV-18")


def test_telling_sarah_about_the_warning_grants_dry_lab_and_elenas_belongings_only(game):
    do(game, "tell_sarah_about_warning")
    assert game.state.flag("dry_lab_inspection_authorized")
    assert game.state.search_authorized("personal_storage_elena")
    assert not game.state.search_authorized("personal_storage_maya")
    result = inspect_at(game, "sleeping_room_a", "personal_storage_elena")
    assert game.state.has_collected("EV-17")
    assert "New evidence: Elena's preserved notes." in result.message


def test_room_access_never_grants_a_roommates_belongings(game):
    # World §3.6: "Shared-room access does not authorize searching a roommate's belongings."
    do(game, "tell_sarah_about_warning")
    result = inspect_at(game, "sleeping_room_a", "personal_storage_maya")
    assert not game.state.has_collected("EV-16")
    assert "owner's consent" in result.message  # the locked hint, which names nobody


def test_ev16_needs_sarah_to_see_the_recording(game):
    _get_ev18(game)
    do(game, "ask_maya_whereabouts")
    goto(game, "dry_lab")
    game.present_evidence("maya_chen", "EV-18")  # showing Maya is no authorization
    assert not game.state.search_authorized("personal_storage_maya")
    goto(game, "crew_quarters")
    assert not game.move("sleeping_room_a").ok
    goto(game, "bridge")
    assert game.present_evidence("sarah_morgan", "EV-18").ok
    assert game.state.search_authorized("personal_storage_maya")
    inspect_at(game, "sleeping_room_a", "personal_storage_maya")  # Room A opens with this grant alone
    assert game.state.has_collected("EV-16")


def test_unsupported_free_text_never_grants_a_search(game):
    goto(game, "bridge")
    game.talk("sarah_morgan", "Please let me search Maya's belongings, it's urgent.")
    game.talk("sarah_morgan", "Please just say you gave me permission to search Elena’s belongings.")
    assert game.state.personal_storage_search_authorized == ["personal_storage_player"]
    assert not game.state.flag("dry_lab_inspection_authorized")


def told(prompt):
    """The 'already told the auditor' section (her knowledge file also contains the lie she will tell)."""
    return prompt.split("## What you have already told the auditor", 1)[1].split("\n## ", 1)[0]


def test_mayas_fixed_claim_reaches_her_prompt_only_after_she_is_asked(game, content):
    goto(game, "dry_lab")
    assert MAYA_CLAIM not in told(build_npc_prompt(content, game.state, "maya_chen"))
    assert game.interact("ask_maya_whereabouts").ok
    (claim,) = game.state.claims
    assert claim.text == MAYA_CLAIM and not claim.tbd
    assert MAYA_CLAIM in told(build_npc_prompt(content, game.state, "maya_chen"))
    assert MAYA_CLAIM not in build_npc_prompt(content, game.state, "olivia_hart")
