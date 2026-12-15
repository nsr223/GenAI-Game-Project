"""Journal leads guide a complete case and retire as the player acts."""

from game import Game
from tests.helpers import do, goto, inspect_at


def active(game):
    return {entry["id"] for entry in game.leads()}


def test_main_case_leads_guide_player_to_substantiated_accusation(content):
    game = Game.new(content=content)
    opening = game.leads()
    assert "consult_olivia" in active(game)
    assert "request_evening_footage" not in active(game)
    assert all("Maya" not in lead["text"] for lead in opening)

    goto(game, "bridge")
    rejected = game.accuse("maya_chen")
    assert rejected.outcome == "not_substantiated"
    assert rejected.reply and "Motive:" in rejected.reply
    assert game.leads() == opening

    do(game, "ask_olivia_initial_observations")
    assert "consult_olivia" not in active(game)
    assert {"request_apparatus_log", "ask_for_wet_lab_access", "review_medical_and_cycle_records"} <= active(game)
    do(game, "request_engineering_records")
    assert "request_apparatus_log" not in active(game)
    assert "inspect_apparatus_log" in active(game)
    inspect_at(game, "engineering_workshop", "engineering_maintenance_terminal")
    assert "inspect_apparatus_log" not in active(game)
    do(game, "request_wet_lab_inspection")
    assert "ask_for_wet_lab_access" not in active(game)
    inspect_at(game, "wet_lab", "wet_lab_sampling_apparatus")
    for clue in ("EV-09", "EV-10", "EV-12"):
        assert game.review(clue).ok
    assert "review_medical_and_cycle_records" not in active(game)
    assert "return_to_olivia" in active(game)

    do(game, "discuss_reconstruction_with_olivia")
    assert {"request_evening_footage", "inspect_calibration_station"} <= active(game)
    assert "compare_calibration_findings" not in active(game)
    assert all("Maya" not in lead["text"] for lead in game.leads())
    inspect_at(game, "wet_lab", "wet_lab_calibration_station")
    assert "inspect_calibration_station" not in active(game)
    assert "compare_calibration_findings" in active(game)
    do(game, "compare_injury_with_calibration_object")
    assert "compare_calibration_findings" not in active(game)
    assert "review_case_findings" in active(game)
    assert game.review("EV-14").ok
    assert "review_case_findings" not in active(game)

    do(game, "ask_lucas_for_footage")
    assert "request_evening_footage" not in active(game)
    assert "inspect_evening_footage" in active(game)
    inspect_at(game, "editing_room", "editing_workstation")
    assert "inspect_evening_footage" not in active(game)
    assert {"ask_maya_whereabouts_after_footage", "show_sarah_evening_footage"} <= active(game)
    assert "show_maya_evening_footage" not in active(game)
    do(game, "tell_sarah_about_warning")
    inspect_at(game, "sleeping_room_a", "personal_storage_elena")
    do(game, "ask_maya_whereabouts")
    assert "ask_maya_whereabouts_after_footage" not in active(game)
    assert "show_maya_evening_footage" in active(game)
    assert game.present_evidence("maya_chen", "EV-18").ok
    assert "show_maya_evening_footage" not in active(game)
    goto(game, "bridge")
    assert game.present_evidence("sarah_morgan", "EV-18").ok
    assert "show_sarah_evening_footage" not in active(game)
    assert "search_maya_belongings" in active(game)
    inspect_at(game, "sleeping_room_a", "personal_storage_maya")
    assert "search_maya_belongings" not in active(game)
    assert "review_case_findings" in active(game)
    assert "present_case_to_sarah" not in active(game)
    for clue in ("EV-16", "EV-17", "EV-19"):
        assert game.review(clue).ok
    assert "review_case_findings" not in active(game)
    assert "present_case_to_sarah" in active(game)
    goto(game, "bridge")
    assert game.accuse("maya_chen").outcome == "substantiated"
    assert game.leads() == []
    assert Game.from_dict(game.to_dict(), content=content).leads() == []


def test_locked_editing_workstation_also_points_to_footage_request(content):
    game = Game.new(content=content)
    inspect_at(game, "editing_room", "editing_workstation")
    assert "request_evening_footage" in active(game)
    assert not game.state.has_collected("EV-18")
