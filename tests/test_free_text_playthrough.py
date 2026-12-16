"""Exercise the whole runtime evidence catalog and journal leads without topic buttons."""

from backend.llm import FakeLLM
from game import Game
from tests.helpers import goto, inspect_at


def test_all_evidence_statements_and_leads_can_be_reached_without_topics(content):
    game = Game.new(content=content, llm=FakeLLM(default="I hear you."))
    leads = set(game.state.active_leads)

    def check(result):
        assert result.ok, result.message
        leads.update(event["id"] for event in result.events if event["type"] == "lead_added")
        leads.update(game.state.active_leads)

    def talk(npc, message="", evidence=None):
        goto(game, game.state.npc_locations[npc])
        check(game.talk(npc, message, present=[evidence] if evidence else []))

    def inspect(room, item):
        check(inspect_at(game, room, item))

    for npc in content.npcs:
        if npc != "maya_chen":
            talk(npc, "Talk me through your movements after dinner.")
        talk(npc, "What was said at dinner last night?")
        if npc != "lucas_weber":
            talk(npc, "What did you see when Elena was found?")

    goto(game, "main_corridor")
    assert not game.move("wet_lab").ok
    leads.update(game.state.active_leads)
    talk("sarah_morgan", "Elena told me the M-17 results don't add up.")
    inspect("dry_lab", "dry_lab_experiment_index")
    inspect("dry_lab", "dry_lab_analysis_terminal")
    inspect("dry_lab", "dry_lab_document_shelf")
    check(game.review("EV-02"))
    check(game.review("EV-03"))
    talk("thomas_blake", "Could you explain the M-17 discrepancy?")
    inspect("dry_lab", "dry_lab_shared_workstation")
    talk("thomas_blake", evidence="EV-04")
    talk("thomas_blake", evidence="EV-05")
    inspect("sleeping_room_a", "personal_storage_elena")
    talk("sarah_morgan", evidence="EV-06")
    talk("sarah_morgan", evidence="EV-21")
    talk("olivia_hart", evidence="EV-23")
    talk("daniel_reyes", evidence="EV-06")

    talk("olivia_hart", "Could you share your preliminary findings?")
    talk("daniel_reyes", "Could you share the apparatus records?")
    talk("sarah_morgan", "May I review the maintenance records?")
    inspect("engineering_workshop", "engineering_maintenance_terminal")
    talk("daniel_reyes", evidence="EV-08")
    talk("daniel_reyes", evidence="EV-09")
    talk("daniel_reyes", "What happened at the C-2 trial?")
    talk("sarah_morgan", "May I inspect the wet lab for Olivia?")
    inspect("wet_lab", "wet_lab_sampling_apparatus")
    for clue in ("EV-09", "EV-10", "EV-12"):
        check(game.review(clue))
    talk("olivia_hart", "Can we compare your findings with the cycle log?")
    talk("daniel_reyes", evidence="EV-11")
    inspect("wet_lab", "wet_lab_calibration_station")
    talk("olivia_hart", "Does the mark at the calibration station match the injury?", "EV-13")
    check(game.review("EV-14"))

    talk("lucas_weber", "Can I see what you recorded?")
    talk("sarah_morgan", "Could you preserve Lucas's footage?")
    inspect("editing_room", "editing_workstation")
    talk("maya_chen", "Talk me through your movements after dinner.")
    talk("maya_chen", evidence="EV-18")
    talk("sarah_morgan", evidence="EV-18")
    inspect("sleeping_room_a", "personal_storage_maya")
    for clue in ("EV-16", "EV-17", "EV-19"):
        check(game.review(clue))

    assert set(game.state.collected_evidence_ids) == set(content.evidence)
    assert leads == {lead["id"] for lead in content.rules["leads"]}
    assert set(game.state.completed_interactions) == set(content.interactions)
    assert {(c.speaker, c.topic) for c in game.state.claims} == {
        (i.npc, i.effects["record_claim"]["topic"])
        for i in content.interactions.values() if "record_claim" in i.effects
    }
    goto(game, "bridge")
    assert game.accuse("maya_chen").outcome == "substantiated"
