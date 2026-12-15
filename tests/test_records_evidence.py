"""M-17 records, Daniel's fault entry and the threads in Elena's notebook (issue #38).

Cards: docs/evidence_cards/EV-00 to EV-08, EV-21, EV-23, EV-24. FakeLLM only.
"""

import json

import pytest

from backend.llm import FakeLLM
from frontend.journal import journal_page, scene_view
from game import Game
from game.prompts import unlocked_facts
from tests.helpers import do, goto, inspect_at, offered

NEW_ITEMS = {"EV-01", "EV-02", "EV-03", "EV-04", "EV-05", "EV-06", "EV-07", "EV-08", "EV-21", "EV-23", "EV-24"}
DRY_LAB = {
    "dry_lab_experiment_index": {"EV-01"},
    "dry_lab_analysis_terminal": {"EV-02"},
    "dry_lab_document_shelf": {"EV-03"},
    "dry_lab_shared_workstation": {"EV-04", "EV-05"},
}


@pytest.fixture
def game(content):
    return Game.new(content=content, llm=FakeLLM(default="..."))


def collected(game):
    return set(game.state.collected_evidence_ids)


def leads(game):
    return {lead["id"] for lead in game.view()["leads"]}


def show(game, npc, evidence):
    goto(game, game.state.npc_locations[npc])
    result = game.present_evidence(npc, evidence)
    assert result.ok, result.message
    return result


def read_notebook(game):
    do(game, "tell_sarah_about_warning")
    inspect_at(game, "sleeping_room_a", "personal_storage_elena")


def open_engineering_records(game):
    do(game, "ask_olivia_initial_observations")
    do(game, "request_engineering_records")
    inspect_at(game, "engineering_workshop", "engineering_maintenance_terminal")


def establish_discrepancy(game):
    do(game, "tell_sarah_about_warning")
    for obj in ("dry_lab_analysis_terminal", "dry_lab_document_shelf"):
        inspect_at(game, "dry_lab", obj)
    for ev in ("EV-02", "EV-03"):
        assert game.review(ev).ok


def follow_every_thread(game):
    """Collect every new item through its intended route and use every new interaction."""
    read_notebook(game)
    for obj in DRY_LAB:
        inspect_at(game, "dry_lab", obj)
    game.review("EV-02")
    game.review("EV-03")
    do(game, "confront_thomas_m17")
    show(game, "thomas_blake", "EV-04")
    show(game, "thomas_blake", "EV-05")
    do(game, "ask_sarah_about_c2")
    show(game, "sarah_morgan", "EV-21")
    do(game, "ask_olivia_about_noah")
    open_engineering_records(game)
    show(game, "daniel_reyes", "EV-06")
    show(game, "daniel_reyes", "EV-08")
    do(game, "ask_daniel_about_c2")


# ------------------------------------------------------------------ collecting

@pytest.mark.parametrize(("obj", "items"), DRY_LAB.items())
def test_dry_lab_records_need_sarahs_grant(game, obj, items):
    locked = inspect_at(game, "dry_lab", obj)
    assert not items & collected(game)
    assert locked.message.count("the captain's permission") == 1  # one hint, also with two items on the object
    do(game, "tell_sarah_about_warning")
    opened = inspect_at(game, "dry_lab", obj)
    assert items <= collected(game)
    assert "the captain's permission" not in opened.message


def test_elenas_notes_yield_the_whole_notebook_at_once(game):
    goto(game, "crew_quarters")
    assert not game.move("sleeping_room_a").ok
    do(game, "tell_sarah_about_warning")
    before = collected(game)
    inspect_at(game, "sleeping_room_a", "personal_storage_elena")
    assert collected(game) - before == {"EV-17", "EV-06", "EV-21", "EV-23"}


def test_fault_entry_and_cycle_log_share_the_terminal_and_its_access(game):
    inspect_at(game, "engineering_workshop", "engineering_maintenance_terminal")
    assert not {"EV-08", "EV-09"} & collected(game)
    open_engineering_records(game)
    assert {"EV-08", "EV-09"} <= collected(game)


def test_every_new_item_is_collectable_by_its_route(game):
    follow_every_thread(game)
    assert NEW_ITEMS <= collected(game)


# ------------------------------------------------------------------ M-17 route

def test_m17_playthrough(game):
    """EV-00 -> tell Sarah -> EV-01 -> EV-02 + EV-03 -> compare -> confront Thomas, one lead at a time."""
    assert {"check_m17_records", "tell_sarah_about_m17"} <= leads(game)

    do(game, "tell_sarah_about_warning")
    assert "tell_sarah_about_m17" not in leads(game) and "look_up_m17_index" in leads(game)

    inspect_at(game, "dry_lab", "dry_lab_experiment_index")
    assert "look_up_m17_index" not in leads(game) and "find_m17_records" in leads(game)

    inspect_at(game, "dry_lab", "dry_lab_analysis_terminal")
    assert "find_m17_records" in leads(game)  # the summary is still missing
    inspect_at(game, "dry_lab", "dry_lab_document_shelf")
    assert "find_m17_records" not in leads(game) and "compare_m17_records" in leads(game)

    game.review("EV-02")
    assert not game.state.flag("m17_discrepancy_identified")
    game.review("EV-03")
    assert game.state.flag("m17_discrepancy_identified")
    assert not {"check_m17_records", "compare_m17_records"} & leads(game)
    assert {"ask_thomas_about_m17", "check_m17_revisions"} <= leads(game)

    assert not game.state.flag("thomas_motive_investigated")
    result = do(game, "confront_thomas_m17")
    assert result.message and game.state.flag("thomas_motive_investigated")
    assert "ask_thomas_about_m17" not in leads(game)


def test_records_can_be_found_without_the_index(game):
    establish_discrepancy(game)
    assert game.state.flag("m17_discrepancy_identified")
    assert not {"look_up_m17_index", "find_m17_records", "compare_m17_records"} & leads(game)


def test_thomas_cannot_be_confronted_without_the_comparison(game):
    do(game, "tell_sarah_about_warning")
    inspect_at(game, "dry_lab", "dry_lab_analysis_terminal")
    game.review("EV-02")
    goto(game, "mess_hall")
    assert game.talk("thomas_blake", "The M-17 summary is misleading, isn't it?").ok
    assert "confront_thomas_m17" not in offered(game)
    assert not game.interact("confront_thomas_m17").ok
    assert not game.state.flag("thomas_motive_investigated")


def test_thomas_documents_lead_closes_after_both_are_shown(game):
    establish_discrepancy(game)
    inspect_at(game, "dry_lab", "dry_lab_shared_workstation")
    assert "show_thomas_m17_documents" in leads(game) and "check_m17_revisions" not in leads(game)
    show(game, "thomas_blake", "EV-04")
    assert "show_thomas_m17_documents" in leads(game)
    show(game, "thomas_blake", "EV-05")
    assert "show_thomas_m17_documents" not in leads(game)


# ------------------------------------------------------------------ C-2, weather note and Noah

def test_sarahs_c2_account_is_recorded_once_the_note_is_found(game):
    goto(game, "bridge")
    assert "ask_sarah_about_c2" not in offered(game)
    read_notebook(game)
    assert "ask_about_c2_trial" in leads(game)
    do(game, "ask_sarah_about_c2")
    assert "EV-07" in collected(game)
    (claim,) = [c for c in game.state.claims if c.topic == "c2_trial"]
    assert claim.speaker == "sarah_morgan" and "Daniel had dealt with it" in claim.text
    # Neither the note nor Sarah's account proves Daniel's part (Evidence §4.2 EV-07).
    assert not game.state.flag("daniel_coverup_involvement_supported")


def daniel_facts(game):
    return " ".join(unlocked_facts(game.content, game.state, "daniel_reyes")).lower()


C2_SECRETS = ("plankton", "overrode", "override", "biological")


@pytest.mark.parametrize("fault_evidence", ["EV-08", "EV-09"])
def test_daniel_admits_c2_after_the_fault_evidence_and_the_note(game, fault_evidence):
    """EV-07 card Q1: confronted with EV-08 or EV-09, then shown EV-06."""
    read_notebook(game)
    open_engineering_records(game)
    show(game, "daniel_reyes", fault_evidence)
    assert "ask_daniel_about_c2" not in offered(game)  # holding the note isn't enough
    assert not game.interact("ask_daniel_about_c2").ok
    show(game, "daniel_reyes", "EV-06")
    assert "ask_daniel_again_about_c2" in leads(game)
    assert "you play it down" in daniel_facts(game)
    assert not any(word in daniel_facts(game) for word in C2_SECRETS)

    result = do(game, "ask_daniel_about_c2")
    assert "plankton" in result.message
    assert game.state.flag("daniel_coverup_involvement_supported")
    assert "ask_daniel_again_about_c2" not in leads(game)
    assert "plankton" in daniel_facts(game) and "you play it down" not in daniel_facts(game)
    # EV-07 §4.2: the admission is kept as Daniel's own testimony.
    (claim,) = [c for c in game.state.claims if c.topic == "c2_override"]
    assert claim.speaker == "daniel_reyes" and "overrode the safeguard" in claim.text


def test_daniel_plays_c2_down_without_the_fault_evidence(game):
    read_notebook(game)
    show(game, "daniel_reyes", "EV-06")
    assert "check_apparatus_records" in leads(game)
    open_engineering_records(game)  # collected, but not shown to him
    goto(game, "engineering_workshop")
    refused = game.interact("ask_daniel_about_c2")
    assert not refused.ok and "monitoring irregularity" in refused.message
    assert not any(word in refused.message.lower() for word in C2_SECRETS)
    assert not game.state.flag("daniel_coverup_involvement_supported")
    assert not any(word in daniel_facts(game) for word in C2_SECRETS)


@pytest.mark.parametrize("question", [
    "Can you tell me what really happened during trial C2?",
    "Now that you've seen the fault entry, talk me through that old trial.",
    "I'd like to go over the maintenance records, but first tell me what actually happened at the test last year.",
])
def test_daniel_records_c2_admission_from_typed_follow_up(game, question):
    read_notebook(game)
    open_engineering_records(game)
    show(game, "daniel_reyes", "EV-08")
    game.talk("daniel_reyes", question)
    assert not game.state.has_claim("daniel_reyes", "c2_override")

    result = game.talk("daniel_reyes", question, present=["EV-06"])
    assert result.ok and "plankton" in result.message
    assert game.state.has_claim("daniel_reyes", "c2_override")
    assert game.state.flag("daniel_coverup_involvement_supported")
    assert "ask_daniel_again_about_c2" not in leads(game)


def test_typing_about_old_trial_without_showing_fault_record_keeps_admission_locked(game):
    read_notebook(game)
    show(game, "daniel_reyes", "EV-06")
    open_engineering_records(game)
    goto(game, "engineering_workshop")
    result = game.talk("daniel_reyes", "What went wrong in that earlier trial?")
    assert not result.ok and "monitoring irregularity" in result.message
    assert not game.state.has_claim("daniel_reyes", "c2_override")


def test_noah_topic_stays_hidden_until_the_note(game):
    goto(game, "medical_bay")
    assert "ask_olivia_about_noah" not in offered(game)
    assert "Noah" not in json.dumps(game.view())
    read_notebook(game)
    assert "ask_about_noah" in leads(game)
    result = do(game, "ask_olivia_about_noah")
    assert "EV-24" in collected(game) and result.reply  # she answers in her own voice
    assert "ask_about_noah" not in leads(game)


def test_sarah_reacts_to_the_weather_note_not_to_the_rest_of_the_notebook(game):
    read_notebook(game)
    show(game, "sarah_morgan", "EV-17")
    assert not game.state.flag("sarah_shown_weather_note")
    show(game, "sarah_morgan", "EV-21")
    assert game.state.flag("sarah_shown_weather_note")
    assert "ask_sarah_about_weather_note" not in leads(game)


# ------------------------------------------------------------------ what players and NPCs get to see

def test_leads_are_gone_once_every_thread_is_followed(game):
    follow_every_thread(game)
    ours = {"check_m17_records", "tell_sarah_about_m17", "look_up_m17_index", "find_m17_records",
            "compare_m17_records", "ask_thomas_about_m17", "check_m17_revisions", "show_thomas_m17_documents",
            "ask_about_c2_trial", "check_apparatus_records", "confront_daniel_with_fault",
            "ask_daniel_again_about_c2", "ask_sarah_about_weather_note", "ask_about_noah"}
    assert ours <= {lead["id"] for lead in game.content.rules["leads"]}
    assert not ours & leads(game)


def test_nothing_player_facing_contains_developer_fields(game, content):
    follow_every_thread(game)
    raw = json.dumps([game.view(), game.journal()], ensure_ascii=False)
    # The frontend strips [TBD: ...] notes before anything reaches the player (EV-17 still has one).
    sent = json.dumps([scene_view(game.view(), game.journal()), journal_page(game)], ensure_ascii=False)
    assert "TBD" not in sent
    shown = raw + sent
    for ev_id in NEW_ITEMS:
        ev = content.evidence[ev_id]
        assert "TBD" not in ev.player_visible_summary and "EV-" not in ev.player_visible_summary, ev_id
        for developer_value in (*ev.verified_facts, *ev.not_established, ev.slug):
            assert developer_value not in shown, (ev_id, developer_value)
    for word in ("verified_facts", "not_established", "tbd_note", "m17_discrepancy_identified",
                 "thomas_motive_investigated", "daniel_coverup", "_shown_"):
        assert word not in shown, word


def test_new_player_texts_are_spoiler_free(content):
    ids = ("confront_thomas_m17", "ask_sarah_about_c2", "ask_daniel_about_c2", "ask_olivia_about_noah",
           "daniel_confronted_with_fault_record", "daniel_shown_c2_note", "thomas_shown_approval_record",
           "thomas_shown_pressure_message", "sarah_shown_weather_note")
    texts = [content.evidence[e].player_visible_summary for e in NEW_ITEMS]
    texts += [content.evidence[e].name for e in NEW_ITEMS]
    for i in ids:
        inter = content.interactions[i]
        texts += [inter.label, inter.question, inter.result_text, inter.blocked_text]
    texts += [lead["text"] for lead in content.rules["leads"]]
    for text in texts:
        for term in ("22:35", "22:45", "reference mass", "Nereid", "murder", "killed", "struck", "weapon"):
            assert term.lower() not in text.lower(), (term, text)


# (npc, evidence shown, words only the unlocked fact contains)
SHOWN_FACTS = [
    ("thomas_blake", "EV-04", "approved the final version"),
    ("thomas_blake", "EV-05", "you wrote that message"),
    ("daniel_reyes", "EV-06", "monitoring irregularity"),
    ("daniel_reyes", "EV-08", "support catch"),
    ("sarah_morgan", "EV-21", "unnecessary risk"),
]


@pytest.mark.parametrize(("npc", "evidence", "words"), SHOWN_FACTS)
def test_npcs_open_up_only_when_shown_the_evidence(game, content, npc, evidence, words):
    game.state.collected_evidence_ids = list(content.evidence)
    assert words not in " ".join(unlocked_facts(content, game.state, npc)).lower()
    show(game, npc, evidence)
    assert words in " ".join(unlocked_facts(content, game.state, npc)).lower()


def test_thomas_tells_more_about_2110_only_after_seeing_his_own_documents(game, content):
    def facts():
        return " ".join(unlocked_facts(content, game.state, "thomas_blake")).lower()

    establish_discrepancy(game)
    do(game, "confront_thomas_m17")
    assert "tell the auditor" not in facts()
    inspect_at(game, "dry_lab", "dry_lab_shared_workstation")
    show(game, "thomas_blake", "EV-05")
    assert "tell the auditor" in facts()
