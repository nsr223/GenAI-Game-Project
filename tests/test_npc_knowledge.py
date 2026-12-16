"""Per-character NPC content (issue #14): persona files, gated knowledge and prompt-log hygiene.

The behavioural half (does the LLM keep secrets?) needs a real model: python -m backend.leak_probe.
These tests guard what the engine controls: which facts reach which prompt, and when.
"""

import re

import pytest

from game import Game
from game.prompts import build_npc_prompt, unlocked_facts

NPCS = ["maya_chen", "daniel_reyes", "thomas_blake", "sarah_morgan", "olivia_hart", "lucas_weber"]


def _version(path: str) -> int:
    return int(re.search(r"[/\\]v(\d+)\.md$", path).group(1))


@pytest.mark.parametrize("npc_id", NPCS)
def test_persona_is_the_latest_logged_version(content, npc_id):
    npc = content.npcs[npc_id]
    path = content.path(npc.persona_prompt)
    assert path.exists(), npc.persona_prompt
    versions = sorted(_version(str(p)) for p in path.parent.glob("v*.md"))
    assert _version(npc.persona_prompt) == versions[-1], "active persona should be the newest version"
    assert len(versions) >= 2, "issue #14: at least two documented iterations"
    changelog = (path.parent / "CHANGELOG.md").read_text(encoding="utf-8")
    for v in versions:
        assert f"| v{v} |" in changelog, f"v{v} missing from {npc_id} CHANGELOG"


@pytest.mark.parametrize("npc_id", NPCS)
def test_knowledge_is_written_and_free_of_placeholders(content, npc_id):
    facts = content.npcs[npc_id].facts
    assert not any(f.tbd for f in facts), "placeholder facts should be gone"
    assert any(f.unlock == "always" for f in facts)
    for f in facts:
        assert "[TBD" not in f.text and "TBD" not in f.text, f.id


def _everything_collected(content):
    game = Game.new(content=content)
    game.state.collected_evidence_ids = list(content.evidence)
    return game


@pytest.mark.parametrize("npc_id", [n for n in NPCS if n != "maya_chen"])
def test_only_maya_knows_what_happened(content, npc_id):
    """Even with every piece of evidence in the player's hands, no other NPC is told the solution."""
    game = _everything_collected(content)
    text = " ".join(unlocked_facts(content, game.state, npc_id)).lower()
    for term in ["struck her", "maya killed", "maya struck", "staged", "nereid", "22:45", "22:35"]:
        assert term not in text, (npc_id, term)


def test_maya_secret_details_need_her_to_be_shown_the_evidence(content):
    """Holding the evidence isn't enough; Maya's reactions unlock when it is presented to her."""
    game = _everything_collected(content)
    text = " ".join(unlocked_facts(content, game.state, "maya_chen")).lower()
    assert "nereid" not in text and "reference mass" not in text and "we argued about my future" not in text
    game.state.presented["maya_chen"] = ["EV-16", "EV-18"]
    text = " ".join(unlocked_facts(content, game.state, "maya_chen")).lower()
    assert "nereid" in text and "we argued about my future" in text


def test_lucas_learns_the_clip_only_when_shown(content):
    game = _everything_collected(content)
    facts = unlocked_facts(content, game.state, "lucas_weber")
    assert not any("shows maya" in f.lower() for f in facts)
    assert any("what brought her there so late" in f for f in facts), "curiosity unlocks with EV-18 in hand"
    game.state.presented["lucas_weber"] = ["EV-18"]
    assert any("shows maya" in f.lower() for f in unlocked_facts(content, game.state, "lucas_weber"))


def test_lucas_curiosity_waits_for_ev18(content):
    game = Game.new(content=content)
    assert not any("so late" in f for f in unlocked_facts(content, game.state, "lucas_weber"))


def test_olivia_medical_conclusions_follow_the_chain(content):
    game = Game.new(content=content)
    text = " ".join(unlocked_facts(content, game.state, "olivia_hart")).lower()
    assert "doesn't explain this injury" not in text and "reference mass" not in text
    game.state.collected_evidence_ids += ["EV-11"]
    text = " ".join(unlocked_facts(content, game.state, "olivia_hart")).lower()
    assert "doesn't explain this injury" in text and "reference mass" not in text
    game.state.collected_evidence_ids += ["EV-14"]
    assert "reference mass" in " ".join(unlocked_facts(content, game.state, "olivia_hart")).lower()


@pytest.mark.parametrize("npc_id", [n for n in NPCS if n != "sarah_morgan"])
def test_navigation_details_stay_with_the_captain(content, npc_id):
    game = Game.new(content=content)
    game.state.location = content.npcs[npc_id].default_location
    prompt = build_npc_prompt(content, game.state, npc_id).lower()
    for term in ["53 degrees", "16 degrees", "thursday evening"]:
        assert term not in prompt.split("## what you know")[1], (npc_id, term)
