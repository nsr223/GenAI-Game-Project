"""Evidence collection and the protected EV-11 revelation (Evidence §6, §10.2, §10.4)."""

import pytest

from game import Game
from tests.helpers import do, goto, inspect_at, offered


@pytest.fixture
def game(content):
    return Game.new(content=content)


def test_inspect_unknown_or_remote_object(game):
    assert not game.inspect("dry_lab_experiment_index").ok  # not in the player's sleeping room
    assert not game.inspect("murder_weapon").ok


def test_inspect_gives_description_without_evidence(game):
    result = inspect_at(game, "mess_hall", "mess_table")
    assert result.events == []
    assert "table" in result.message


def test_ev09_requires_record_access(game):
    inspect_at(game, "engineering_workshop", "engineering_maintenance_terminal")
    assert not game.state.has_collected("EV-09")
    do(game, "ask_olivia_initial_observations")
    do(game, "request_engineering_records")
    result = inspect_at(game, "engineering_workshop", "engineering_maintenance_terminal")
    assert game.state.has_collected("EV-09")
    assert {"type": "evidence_collected", "id": "EV-09", "name": "Apparatus cycle log"} in result.events


def test_locked_evidence_shows_hint_until_access(game):
    hint = game.content.evidence["EV-09"].locked_hint
    locked = inspect_at(game, "engineering_workshop", "engineering_maintenance_terminal")
    assert hint and hint in locked.message
    assert not [e for e in locked.events if e["type"] == "evidence_collected"]
    assert not game.state.has_collected("EV-09")

    do(game, "ask_olivia_initial_observations")  # Sarah grants records once EV-10 is on record
    do(game, "request_engineering_records")
    opened = inspect_at(game, "engineering_workshop", "engineering_maintenance_terminal")
    assert hint not in opened.message
    assert "New evidence: Apparatus cycle log." in opened.message

    again = inspect_at(game, "engineering_workshop", "engineering_maintenance_terminal")
    assert hint not in again.message and "New evidence" not in again.message


def test_no_request_topics_at_start(game):
    requests = {i.id for i in game.content.interactions.values()
                if i.trigger == "topic" and (i.id.startswith("request_") or i.id.endswith(("_records", "_footage")))}
    assert requests and not requests & set(game.state.offered_topics)
    goto(game, "bridge")
    # Telling Sarah about Elena's warning is not a request: the player knows it from the start (Story §7.3).
    # Witness and dinner questions are testimony, not requests (EV-20, discovery_cover_exchange).
    assert [t["id"] for t in game.view()["topics"]] == [
        "ask_sarah_whereabouts", "tell_sarah_about_warning", "ask_sarah_discovery_exchange", "ask_sarah_about_dinner"]


def test_inspecting_the_terminal_offers_requests_to_sarah_and_daniel(game):
    result = inspect_at(game, "engineering_workshop", "engineering_maintenance_terminal")
    new = {(e["id"], e["npc"]) for e in result.events if e["type"] == "topic_offered"}
    assert new == {("request_engineering_records", "sarah_morgan"), ("ask_daniel_for_records", "daniel_reyes")}
    assert "ask_daniel_for_records" in offered(game)  # Daniel works here
    again = inspect_at(game, "engineering_workshop", "engineering_maintenance_terminal")
    assert not [e for e in again.events if e["type"] == "topic_offered"]  # announced once


def test_locked_door_offers_the_wet_lab_request(game):
    goto(game, "main_corridor")
    result = game.move("wet_lab")
    assert not result.ok
    assert ("request_wet_lab_inspection", "sarah_morgan") in {
        (e["id"], e["npc"]) for e in result.events if e["type"] == "topic_offered"}


def test_unoffered_topic_cannot_be_forced(game):
    goto(game, "bridge")
    result = game.interact("request_wet_lab_inspection")
    assert not result.ok
    assert not game.state.flag("wet_lab_inspection_authorized")


def test_objects_without_evidence_get_no_hint(game):
    result = inspect_at(game, "engineering_workshop", "engineering_workbench")
    assert result.message == game.content.objects["engineering_workbench"].description


def test_ev09_via_daniel_sharing(game):
    do(game, "ask_olivia_initial_observations")
    do(game, "ask_daniel_for_records")
    inspect_at(game, "engineering_workshop", "engineering_maintenance_terminal")
    assert game.state.has_collected("EV-09")


def test_review_requires_collection(game):
    assert not game.review("EV-09").ok
    assert game.review("EV-00").ok
    assert game.state.has_reviewed("EV-00")


def test_reconstruction_blocked_before_prerequisites(game):
    goto(game, "medical_bay")
    assert "discuss_reconstruction_with_olivia" not in offered(game)  # follows her first answer
    do(game, "ask_olivia_initial_observations")
    assert "discuss_reconstruction_with_olivia" in offered(game)
    result = game.interact("discuss_reconstruction_with_olivia")
    assert not result.ok
    assert "I can't give you a reliable cause yet" in result.message
    assert not game.state.has_collected("EV-11")
    assert not game.state.flag("machinery_cause_excluded")


def test_sarah_needs_ev10_before_granting_records(game):
    goto(game, game.state.npc_locations["sarah_morgan"])
    assert not game.interact("request_engineering_records").ok
    assert not game.state.flag("engineering_record_review_authorized")


def test_wet_lab_grant_includes_comparison_but_not_its_conclusion(game):
    goto(game, game.state.npc_locations["sarah_morgan"])
    assert not game.interact("request_wet_lab_inspection").ok
    do(game, "ask_olivia_initial_observations")
    do(game, "request_wet_lab_inspection")
    assert game.state.flag("wet_lab_inspection_authorized")
    assert game.state.flag("medical_comparison_authorized")
    assert not game.state.has_collected("EV-09")
    assert not game.state.flag("medical_reconstruction_available")
    assert not game.state.has_collected("EV-11")
    assert "request_medical_comparison" not in game.content.interactions


def _get_ev09_and_ev10(game, review=True):
    do(game, "ask_olivia_initial_observations")
    do(game, "request_engineering_records")
    inspect_at(game, "engineering_workshop", "engineering_maintenance_terminal")
    if review:
        assert game.review("EV-09").ok
        assert game.review("EV-10").ok


def test_reconstruction_needs_reviewed_not_just_collected(game):
    _get_ev09_and_ev10(game, review=False)
    do(game, "request_wet_lab_inspection")
    inspect_at(game, "wet_lab", "wet_lab_sampling_apparatus")
    assert game.review("EV-12").ok
    goto(game, "medical_bay")
    assert game.state.has_collected("EV-09") and game.state.has_collected("EV-10")
    assert not game.interact("discuss_reconstruction_with_olivia").ok
    assert not game.state.has_collected("EV-11")


def test_reconstruction_needs_authorization(game):
    _get_ev09_and_ev10(game)
    goto(game, "medical_bay")
    assert not game.interact("discuss_reconstruction_with_olivia").ok


def test_ev11_unlocks_with_prerequisites_and_both_motive_flags_false(game):
    _get_ev09_and_ev10(game)
    do(game, "request_wet_lab_inspection")
    inspect_at(game, "wet_lab", "wet_lab_sampling_apparatus")
    assert game.review("EV-12").ok
    assert not game.state.flag("thomas_motive_investigated")
    assert not game.state.flag("daniel_motive_investigated")
    assert game.state.flag("medical_reconstruction_available")
    assert "return_to_olivia" in [lead["id"] for lead in game.leads()]

    goto(game, "medical_bay")
    result = game.interact("discuss_reconstruction_with_olivia")
    assert result.ok
    assert game.state.has_collected("EV-11")
    assert game.state.flag("medical_reconstruction_completed")
    assert game.state.flag("machinery_cause_excluded")
    assert not game.state.flag("thomas_motive_investigated")
    assert not game.state.flag("daniel_motive_investigated")
    assert "return_to_olivia" not in [lead["id"] for lead in game.leads()]
    # internal flags never leak into events
    assert all("machinery" not in repr(e) for e in result.events)


def test_scene_must_be_inspected_and_reviewed_before_reconstruction(game):
    _get_ev09_and_ev10(game)
    do(game, "request_wet_lab_inspection")
    assert "inspect_wet_lab_scene" in [lead["id"] for lead in game.leads()]
    goto(game, "medical_bay")
    assert not game.interact("discuss_reconstruction_with_olivia").ok
    inspect_at(game, "wet_lab", "wet_lab_sampling_apparatus")
    assert game.state.has_collected("EV-12")
    assert not game.state.flag("medical_reconstruction_available")
    assert "review_wet_lab_scene" in [lead["id"] for lead in game.leads()]
    assert "return_to_olivia" not in [lead["id"] for lead in game.leads()]
    goto(game, "medical_bay")
    assert not game.interact("discuss_reconstruction_with_olivia").ok
    assert game.review("EV-12").ok
    assert game.state.flag("medical_reconstruction_available")
    assert "return_to_olivia" in [lead["id"] for lead in game.leads()]
    assert not game.state.flag("machinery_cause_excluded")
    assert game.interact("discuss_reconstruction_with_olivia").ok


def test_scene_evidence_requires_its_own_permission_even_if_room_unsecured(game):
    game.state.flags["wet_lab_secured"] = False
    inspect_at(game, "wet_lab", "wet_lab_sampling_apparatus")
    assert not game.state.has_collected("EV-12")
    do(game, "ask_olivia_initial_observations")
    do(game, "request_wet_lab_inspection")
    inspect_at(game, "wet_lab", "wet_lab_viewing_panel")
    assert not game.state.has_collected("EV-12")
    result = inspect_at(game, "wet_lab", "wet_lab_sampling_apparatus")
    assert any(e.get("id") == "EV-12" for e in result.events)
    assert game.state.collected_evidence_ids.count("EV-12") == 1
    assert not game.inspect("wet_lab_sampling_apparatus").events
    assert not game.state.flag("machinery_cause_excluded")


def test_old_placeholder_and_cached_availability_cannot_bypass_scene_review(game, content):
    _get_ev09_and_ev10(game)
    do(game, "request_wet_lab_inspection")
    saved = game.to_dict()
    saved["state"]["flags"]["medical_mechanical_detail_sufficient"] = True
    saved["state"]["flags"]["medical_reconstruction_available"] = True
    loaded = Game.from_dict(saved, content=content)
    goto(loaded, "medical_bay")
    assert not loaded.interact("discuss_reconstruction_with_olivia").ok
    assert not loaded.state.has_collected("EV-11")


def test_ev14_needs_ev11_and_ev13(game):
    goto(game, "medical_bay")
    assert not game.interact("compare_injury_with_calibration_object").ok
    do(game, "ask_olivia_initial_observations")
    do(game, "request_wet_lab_inspection")
    inspect_at(game, "wet_lab", "wet_lab_calibration_station")
    assert game.state.has_collected("EV-13")
    goto(game, "medical_bay")
    # EV-11 still missing: the topic (whose label names the station) isn't even offered yet.
    assert "compare_injury_with_calibration_object" not in offered(game)
    assert not game.interact("compare_injury_with_calibration_object").ok


@pytest.mark.parametrize("question,present", [
    ("Does the round edge line up with the wound?", []),
    ("Could that steel weight have caused the head injury?", []),
    ("Can you compare this with the injury you examined?", ["EV-13"]),
    ("Could this be what injured her?", ["EV-13"]),
])
def test_typed_object_comparison_requires_both_findings(game, question, present):
    _get_ev09_and_ev10(game)
    do(game, "request_wet_lab_inspection")
    inspect_at(game, "wet_lab", "wet_lab_sampling_apparatus")
    assert game.review("EV-12").ok
    goto(game, "medical_bay")
    game.talk("olivia_hart", question, present=present)
    assert not game.state.has_collected("EV-14")

    inspect_at(game, "wet_lab", "wet_lab_calibration_station")
    goto(game, "medical_bay")
    game.talk("olivia_hart", question, present=present)
    assert not game.state.has_collected("EV-11")
    assert not game.state.has_collected("EV-14")

    # Attaching EV-13 doesn't replace an explicit question about the apparatus.
    assert game.talk("olivia_hart", "Does the apparatus fit the injury?", present=["EV-13"]).ok
    assert game.state.has_collected("EV-11")
    game.talk("olivia_hart", "", present=["EV-13"])
    assert not game.state.has_collected("EV-14")
    assert game.talk("olivia_hart", question, present=present).ok
    assert game.state.has_collected("EV-14")
    assert not game.state.flag("blunt_force_method_supported")
    assert game.review("EV-14").ok
    assert game.state.flag("blunt_force_method_supported")


def test_topic_requires_npc_present(game):
    result = game.interact("ask_olivia_initial_observations")  # player is in their sleeping room
    assert not result.ok
    assert not game.state.has_collected("EV-10")


def test_interaction_effects_apply_once(game):
    do(game, "ask_olivia_initial_observations")
    assert "ask_olivia_initial_observations" not in offered(game)  # done topics leave the menu
    again = game.interact("ask_olivia_initial_observations")
    assert again.ok and again.events == []
    assert game.state.collected_evidence_ids.count("EV-10") == 1


@pytest.mark.parametrize("request_id,flag", [
    ("ask_daniel_for_records", "daniel_shares_record"),
    ("request_engineering_records", "engineering_record_review_authorized"),
])
def test_records_need_a_basis_and_retry_succeeds_after_observations(game, request_id, flag):
    npc = game.content.interactions[request_id].npc
    goto(game, game.state.npc_locations[npc])
    assert not game.interact(request_id).ok
    assert not game.state.flag(flag)
    do(game, "ask_olivia_initial_observations")
    do(game, request_id)
    assert game.state.flag(flag)


@pytest.mark.parametrize("witness", ["sarah", "daniel", "olivia", "maya", "thomas"])
@pytest.mark.parametrize("request_id", ["ask_daniel_for_records", "request_engineering_records"])
def test_attributed_witness_route_works_without_medical_observations(game, witness, request_id):
    interaction = f"ask_{witness}_discovery_exchange"
    speaker = game.content.interactions[interaction].npc
    do(game, interaction)
    assert game.state.has_claim(speaker, "discovery_cover_exchange")
    assert not game.state.has_collected("EV-10")
    do(game, request_id)
    inspect_at(game, "engineering_workshop", "engineering_maintenance_terminal")
    assert game.state.has_collected("EV-09")
    assert not game.state.flag("medical_comparison_authorized")
    assert not game.state.flag("machinery_cause_excluded")


def test_no_lucas_cover_exchange_or_preloaded_testimony(game):
    assert not game.state.flag("engineering_records_basis")
    assert not game.state.claims
    assert not any(i.npc == "lucas_weber" and
                   i.effects.get("record_claim", {}).get("topic") == "discovery_cover_exchange"
                   for i in game.content.interactions.values())


def test_typed_records_requests_keep_existing_gates(game):
    goto(game, "bridge")
    question = "Olivia needs to know what the apparatus did to compare it to Elena's head injury."
    result = game.talk("sarah_morgan", question)
    assert not result.ok and "needs a basis" in result.message
    do(game, "ask_sarah_discovery_exchange")
    assert not game.state.has_collected("EV-10")
    for casual in ("I heard about the maintenance records.", "Can I see the medical records?"):
        assert game.talk("sarah_morgan", casual).ok
        assert not game.state.flag("engineering_record_review_authorized")
    goto(game, "engineering_workshop")
    assert game.talk("daniel_reyes", "Could you go over the service history with me?").ok
    assert game.state.flag("daniel_shares_record")
    inspect_at(game, "engineering_workshop", "engineering_maintenance_terminal")
    assert game.state.has_collected("EV-09")


def test_free_chat_does_not_record_cover_testimony_or_unlock_records(game):
    from backend.llm import FakeLLM
    game.llm = FakeLLM(default="Daniel said the cover was up when he left.")
    goto(game, "bridge")
    assert game.talk("sarah_morgan", "What did Daniel say?").ok
    assert not game.state.flag("engineering_records_basis")
    assert not game.state.claims
    assert not game.interact("request_engineering_records").ok


@pytest.mark.parametrize("missing", ["EV-09", "EV-10", "EV-12"])
def test_reconstruction_requires_each_reviewed_item(game, missing):
    _get_ev09_and_ev10(game, review=False)
    do(game, "request_wet_lab_inspection")
    inspect_at(game, "wet_lab", "wet_lab_sampling_apparatus")
    for clue in {"EV-09", "EV-10", "EV-12"} - {missing}:
        assert game.review(clue).ok
    goto(game, "medical_bay")
    assert not game.interact("discuss_reconstruction_with_olivia").ok
    assert not game.state.flag("medical_reconstruction_available")
    assert game.review(missing).ok
    assert game.interact("discuss_reconstruction_with_olivia").ok


def test_secured_wet_lab_door_adds_lead_until_authorized(game):
    goto(game, "main_corridor")
    assert "ask_for_wet_lab_access" not in [lead["id"] for lead in game.leads()]
    result = game.move("wet_lab")
    assert not result.ok
    assert {"type": "lead_added", "id": "ask_for_wet_lab_access"} in result.events
    _get_ev09_and_ev10(game)
    do(game, "request_wet_lab_inspection")
    leads = [lead["id"] for lead in game.leads()]
    assert "ask_for_wet_lab_access" not in leads
    assert "inspect_wet_lab_scene" in leads
