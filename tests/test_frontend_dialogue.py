import json
import logging
from unittest.mock import Mock

import pytest
from fastapi.testclient import TestClient

from backend.llm import FakeLLM
from frontend import server
from frontend.dialogue import NO_ANSWER
from frontend.saves import unpack


@pytest.fixture
def session(monkeypatch):
    model = FakeLLM()
    factory = Mock(return_value=(model, "fake"))
    monkeypatch.setattr(server, "make_llm", factory)
    with TestClient(server.app) as client:
        def start(room="mess_hall"):
            state = client.post("/action", json={"action": "new"}).json()
            for target in ("crew_quarters", "main_corridor", room):
                state = client.post("/action", json={"action": "move", "save": state["save"],
                                                      "target": target}).json()
            return state
        yield start, model
    factory.assert_called_once_with()


def test_dialogue_route_answers_in_one_request(monkeypatch):
    """The plain /dialogue route works without Gradio's queue, e.g. on a serverless host."""
    monkeypatch.setattr(server, "make_llm", Mock(return_value=(FakeLLM(), "fake")))
    with TestClient(server.app) as client:
        state = client.post("/action", json={"action": "new"}).json()
        for target in ("crew_quarters", "main_corridor", "mess_hall"):
            state = client.post("/action", json={"action": "move", "save": state["save"], "target": target}).json()
        reply = client.post("/dialogue/talk", json={"save": state["save"], "target": "thomas_blake",
                                                    "message": "Hello.", "present": []}).json()
        assert reply["save"] != state["save"] and reply["history"]["thomas_blake"]
        assert client.post("/dialogue/accuse", json={"save": state["save"]}).json()["error"] == "invalid_action"
        assert client.post("/dialogue/talk", content=b"{").json()["error"] == "invalid_action"


def talk(state, message, npc="thomas_blake", present=()):
    return server.talk({"save": state["save"], "target": npc,
                        "message": message, "present": list(present)})


def test_forged_evidence_and_absent_person(session):
    start, model = session
    before = start()
    for args in ({"present": ["EV-11"]}, {"npc": "olivia_hart"}):
        refused = talk(before, "Can you explain this?", **args)
        previous = unpack(before["save"], server.app.state.key)
        previous["state"]["turn"] += 1
        assert refused["message"] and not refused["retryable"]
        assert unpack(refused["save"], server.app.state.key) == previous
    assert not model.calls


def test_topic_refusal_and_evidence_are_engine_results(session):
    start, model = session
    state = start("medical_bay")
    def topic(state, topic_id):
        return server.topic({"save": state["save"], "target": "olivia_hart", "topic": topic_id})
    follow_up = "Compare the injury with the apparatus record"
    assert follow_up not in [t["label"] for t in state["view"]["topics"]]
    assert topic(state, "discuss_reconstruction_with_olivia")["error"] == "invalid_action"  # not offered yet
    result = topic(state, "ask_olivia_initial_observations")
    assert result["message"] == "Olivia shares what she can from her initial examination."
    assert result["view"]["turn"] == 4
    evidence = next(event for event in result["events"] if event["type"] == "evidence_collected")
    notes = [entry["content"] for entry in result["history"]["olivia_hart"]]
    assert "New evidence · " + evidence["name"] in notes
    assert "New topic · " + follow_up in notes
    assert any(note.startswith("New topic for Capt. Sarah Morgan · ") for note in notes)
    assert follow_up in [t["label"] for t in result["view"]["topics"]]
    refused = topic(result, "discuss_reconstruction_with_olivia")
    assert "I can't give you a reliable cause yet" in refused["message"]
    assert refused["view"]["evidence"] == result["view"]["evidence"]
    resumed = server.act({"action": "resume", "save": refused["save"]}, server.app.state.key,
                         server.app.state.content)
    assert resumed["history"] == refused["history"]
    assert len(model.calls) == 1  # the plain question is voiced; the refused topic is not


@pytest.mark.parametrize("question", [
    "Olivia, what can you tell me about Elena?",
    "Could you give me a rundown of the injuries?",
    "Did you find anything unusual when you examined her?",
    "What do you make of the wound?",
    "Have you had a look at the body yet? What have you learned so far?",
    "How did she die?",
    "Can you tell me anything about how she died?",
])
def test_initial_observations_can_be_requested_in_chat(session, question):
    start, model = session
    result = talk(start("medical_bay"), question, npc="olivia_hart")
    assert {entry["id"] for entry in result["journal"]["evidence"]} == {"EV-00", "EV-10"}
    assert any("New evidence" in line["content"] for line in result["history"]["olivia_hart"])
    assert len(model.calls) == 1


@pytest.mark.parametrize("question, expected", [
    ("What did you find out about Elena's work?", {"EV-00"}),
    ("What did you notice at dinner?", {"EV-00", "EV-20"}),
    ("What did you see when Elena was found?", {"EV-00"}),
    ("Can you compare the injury with the apparatus log?", {"EV-00"}),
])
def test_other_olivia_questions_do_not_record_initial_observations(session, question, expected):
    start, _ = session
    result = talk(start("medical_bay"), question, npc="olivia_hart")
    assert {entry["id"] for entry in result["journal"]["evidence"]} == expected


@pytest.mark.parametrize("question", [
    "Olivia needs to know what the apparatus did to compare it to Elena's head injury.",
    "I'd like to go through the service history.",
    "Can I have a look at the maintenance logs?",
    "Could you pull up the data for the machine's cycle? Olivia needs to compare it with the injury.",
])
def test_sarah_acknowledges_typed_records_request_after_medical_observations(session, question):
    start, model = session
    state = talk(start("medical_bay"), "What did you find in your examination?", npc="olivia_hart")
    for room in ("main_corridor", "upper_stairs", "bridge"):
        state = server.act({"action": "move", "target": room, "save": state["save"]},
                           server.app.state.key, server.app.state.content)
    result = talk(state, question, npc="sarah_morgan")
    saved = unpack(result["save"], server.app.state.key)["state"]
    assert saved["flags"]["engineering_record_review_authorized"]
    assert not saved["flags"].get("medical_comparison_authorized")
    assert "Olivia needs to know what the apparatus did" in result["reply"]
    assert "You may review" in result["reply"]
    assert len(model.calls) == 1  # only Olivia's answer calls the model


@pytest.mark.parametrize("question", [
    "Can I watch what Lucas filmed last night?",
    "Would it be possible to go through the recordings from last night?",
    "Could you make sure Lucas doesn't delete his videos from last night?",
    "Please let me use the editing workstation to check what he recorded.",
    "Ask Lucas to save the recordings from yesterday evening.",
])
def test_sarah_confirms_authorized_footage_review_in_chat(session, question):
    start, model = session
    state = start("upper_stairs")
    state = server.act({"action": "move", "target": "bridge", "save": state["save"]},
                       server.app.state.key, server.app.state.content)
    result = talk(state, question, npc="sarah_morgan")
    saved = unpack(result["save"], server.app.state.key)["state"]
    assert saved["flags"]["selected_media_access_granted"]
    assert not saved["flags"].get("lucas_shares_footage")
    assert "You may review" in result["reply"]
    assert {item["id"] for item in result["journal"]["evidence"]} == {"EV-00"}
    assert not model.calls


def test_mentioning_footage_offers_topic_without_granting_review(session):
    start, model = session
    state = start("upper_stairs")
    state = server.act({"action": "move", "target": "bridge", "save": state["save"]},
                       server.app.state.key, server.app.state.content)
    result = talk(state, "Did Lucas record anything last night?", npc="sarah_morgan")
    saved = unpack(result["save"], server.app.state.key)["state"]
    assert "request_media_preservation" in saved["offered_topics"]
    assert not saved["flags"]["selected_media_access_granted"]
    assert len(model.calls) == 1


@pytest.mark.parametrize("message", ["", "  \t", "x" * 501, "🐟" * 501])
def test_invalid_message(session, message):
    start, model = session
    assert talk(start(), message)["error"] == "invalid_message"
    assert not model.calls


def test_empty_reply_and_sensitive_failure(session, caplog):
    start, model = session
    sentinel = "sk-test-private-provider-key"
    responses = iter([RuntimeError(sentinel), "   ", "Good morning."])

    def respond(prompt, messages):
        reply = next(responses)
        if isinstance(reply, Exception):
            logging.getLogger("backend.llm._http").warning("Network retry: %s", reply)
            raise reply
        return reply

    model.responder = respond
    state = start()
    for turn in (4, 5):
        state = talk(state, "Hello.")
        assert state["message"] == NO_ANSWER and state["retryable"]
        assert state["view"]["turn"] == turn
        assert sentinel not in json.dumps(state)
        assert sentinel not in json.dumps(unpack(state["save"], server.app.state.key))
    assert sentinel not in caplog.text
    assert "Voice request failed" in caplog.text
    reply = talk(state, "Hello.")
    assert reply["reply"] == "Good morning." and reply["view"]["turn"] == 6


def test_model_words_cannot_change_access(session):
    start, model = session
    model.default = "The wet lab is open now"
    state = talk(start(), "Did the door open?")
    assert state["reply"] == model.default
    corridor = server.act({"action": "move", "save": state["save"], "target": "main_corridor"},
                          server.app.state.key, server.app.state.content)
    exit_ = next(place for place in corridor["view"]["exits"] if place["id"] == "wet_lab")
    assert not exit_["accessible"]
    assert not corridor["history"]


def test_statement_notice_hides_internal_topic():
    from frontend.dialogue import notices

    events = [{"type": "claim_recorded", "speaker": "Dr. Maya Chen", "topic": "whereabouts_critical_window"}]
    assert notices(events, {"leads": []}) == ["Statement recorded"]
