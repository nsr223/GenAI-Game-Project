"""Dinner scene (Story §7.1, EV-20, issue #21): testimony button and leak boundaries."""

import pytest

from game import Game
from game.prompts import build_npc_prompt
from tests.helpers import do

SIX = ["olivia_hart", "lucas_weber", "maya_chen", "daniel_reyes", "thomas_blake", "sarah_morgan"]

# Things the dinner must not reveal: the 21:10 content, other scandals, and the solution.
FORBIDDEN_IN_DINNER = [
    "investor summary", "verified removal", "R3", "61 %", "auditor about", "tell the auditor",
    "C-2", "Nereid", "weather decision", "22:35", "22:45", "reference mass", "wet lab", "murder",
]


def dinner_fact(content, npc_id):
    facts = [f for f in content.npcs[npc_id].facts if f.id.endswith("_dinner")]
    assert len(facts) == 1, npc_id
    return facts[0]


@pytest.mark.parametrize("npc_id", SIX)
def test_every_npc_knows_the_dinner_scene(content, npc_id):
    game = Game.new(content=content)
    game.state.location = content.npcs[npc_id].default_location
    prompt = build_npc_prompt(content, game.state, npc_id)
    assert "still be good in a month" in prompt
    assert "We'll talk later" in prompt
    assert "don't remember anything else" in prompt


@pytest.mark.parametrize("npc_id", SIX)
@pytest.mark.parametrize("term", FORBIDDEN_IN_DINNER)
def test_dinner_fact_leaks_nothing_beyond_the_scene(content, npc_id, term):
    fact = dinner_fact(content, npc_id)
    assert fact.unlock == "always", npc_id
    assert term.lower() not in fact.text.lower(), (npc_id, term)


@pytest.mark.parametrize("npc_id", SIX)
def test_asking_any_npc_about_dinner_collects_ev20(content, npc_id):
    game = Game.new(content=content)
    assert "EV-20" not in game.state.collected_evidence_ids
    do(game, f"ask_{npc_id.split('_')[0]}_about_dinner")
    assert game.state.collected_evidence_ids.count("EV-20") == 1


def test_second_npc_does_not_duplicate_ev20(content):
    game = Game.new(content=content)
    do(game, "ask_thomas_about_dinner")
    do(game, "ask_olivia_about_dinner")
    assert game.state.collected_evidence_ids.count("EV-20") == 1
