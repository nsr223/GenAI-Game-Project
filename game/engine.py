"""The public engine API: :class:`Game`.

Rules of the road (AGENTS.md §3, Evidence §6.2, §7.4):
* The engine owns all state. Evidence, access, flags and claims change only through the
  deterministic code paths below.
* LLM output is returned to the caller as text and is never parsed into state changes.
* Player-facing views never expose internal conclusion flags or developer-only evidence fields.
"""

from __future__ import annotations

import logging
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Iterable

from .chat_matching import (
    asks_about_c2, asks_for_object_comparison, asks_for_reconstruction, asks_initial_observations, asks_whereabouts,
    includes_statement_markers, requests_access, requests_footage_access,
    requests_engineering_records,
)
from .conditions import evaluate
from .content import Content, Evidence, Interaction, load_content, mentioned_groups
from .llm import LLMClient
from .prompts import strip_tbd
from .state import Claim, GameState

log = logging.getLogger(__name__)
# Topic effects that still let the NPC answer the question freely (nothing granted, nothing claimed).
FREE_ANSWER_EFFECTS = {"collect_evidence"}


@dataclass
class ActionResult:
    """Return value of every action.

    ok       False if the action was not allowed / not valid (state unchanged except ``turn``)
    message  player-facing narration or system text
    reply    NPC reply text (talk, or a topic that records a fixed statement)
    outcome  accusation outcome: "substantiated" | "not_substantiated" | "inconclusive"
    events   player-safe events, e.g. {"type": "evidence_collected", "id": "EV-09", "name": ...}
    """

    ok: bool
    message: str
    reply: str | None = None
    outcome: str | None = None
    events: list[dict] = field(default_factory=list)

    def to_dict(self) -> dict:
        return asdict(self)


class Game:
    """One playthrough. Create with :meth:`Game.new`."""

    def __init__(self, content: Content, state: GameState, llm: LLMClient | None = None):
        self.content = content
        self.state = state
        self.llm = llm
        self._refresh_derived([])

    # ================================================================== construction

    @classmethod
    def new(
        cls,
        data_dir: str | Path | None = None,
        llm: LLMClient | None = None,
        content: Content | None = None,
    ) -> "Game":
        content = content or load_content(data_dir)
        return cls(content, GameState.initial(content), llm)

    def to_dict(self) -> dict:
        """JSON-serialisable save game (state only; content is reloaded from data/)."""
        return {"version": 1, "state": self.state.to_dict()}

    @classmethod
    def from_dict(
        cls,
        data: dict,
        data_dir: str | Path | None = None,
        llm: LLMClient | None = None,
        content: Content | None = None,
    ) -> "Game":
        content = content or load_content(data_dir)
        return cls(content, GameState.from_dict(data["state"]), llm)

    # ================================================================== queries (no side effects)

    def can_enter(self, location_id: str) -> bool:
        loc = self.content.locations.get(location_id)
        return loc is not None and evaluate(loc.access, self.state)

    def npcs_here(self) -> list[str]:
        return [npc_id for npc_id in self.content.npcs if self.state.npc_present(npc_id)]

    def available_topics(self) -> list[Interaction]:
        """Topics offered right now: discovered (``offered_when`` met once), NPC present, and not
        already done (a successful ``once`` topic leaves the menu)."""
        s = self.state
        return [
            i for i in self.content.interactions.values()
            if i.trigger == "topic"
            and i.id in s.offered_topics
            and s.npc_present(i.npc)
            and not (i.once and s.has_completed(i.id))
        ]

    def view(self) -> dict:
        """Player-safe snapshot for the UI. Contains no solution data or internal flags."""
        c, s = self.content, self.state
        loc = c.locations[s.location]
        return {
            "turn": s.turn,
            "game_over": s.game_over,
            "ending": s.ending,
            "weather": s.world.get("weather"),
            "location": {"id": loc.id, "name": loc.display_name, "kind": loc.kind, "deck": list(loc.deck)},
            "exits": [
                {
                    "id": other,
                    "name": c.locations[other].display_name,
                    "accessible": self.can_enter(other),
                    "locked_text": None if self.can_enter(other) else c.locations[other].locked_text,
                }
                for other in loc.connects_to
            ],
            "objects": [{"id": o, "name": c.objects[o].name} for o in loc.object_ids],
            "npcs_present": [
                {"id": n, "name": c.npcs[n].name, "role": c.npcs[n].role} for n in self.npcs_here()
            ],
            "topics": [{"id": i.id, "label": i.label, "question": i.question, "npc": i.npc}
                       for i in self.available_topics()],
            "evidence": [
                {"id": e, "name": c.evidence[e].name, "reviewed": s.has_reviewed(e)}
                for e in s.collected_evidence_ids
            ],
            "leads": self.leads(),
            # Sorted by id so list order never hints at the culprit (data order is arbitrary).
            "suspects": [{"id": n, "name": c.npcs[n].name} for n in sorted(c.npcs)],
        }

    def leads(self) -> list[dict]:
        texts = {lead["id"]: lead["text"] for lead in self.content.rules.get("leads") or []}
        return [{"id": lid, "text": texts[lid]} for lid in self.state.active_leads]

    def journal(self) -> dict:
        """Journal / evidence board (Evidence §7.3): evidence entries, recorded claims and leads."""
        c, s = self.content, self.state
        entries = []
        for ev_id in s.collected_evidence_ids:
            ev = c.evidence[ev_id]
            entries.append({
                "id": ev.id,
                "name": ev.name,
                "observed": ev.player_visible_summary,
                "interpretation": "",
                "questions": list(ev.questions),
                "related": {
                    "evidence": [x for x in ev.linked_clues if s.has_collected(x)],
                    "characters": [c.npcs[n].name for n in ev.linked_characters],
                },
                "reviewed": s.has_reviewed(ev.id),
            })
        claims = [
            {"speaker": c.npcs[cl.speaker].name, "topic": cl.topic, "text": cl.text, "turn": cl.turn}
            for cl in s.claims
        ]
        return {"evidence": entries, "claims": claims, "leads": self.leads()}

    def debug_state(self) -> dict:
        """Full internal state including conclusion flags. Debug UI and tests only."""
        return self.state.to_dict()

    # ================================================================== actions

    def move(self, location_id: str) -> ActionResult:
        if (blocked := self._begin()) is not None:
            return blocked
        c, s = self.content, self.state
        here = c.locations[s.location]
        if location_id not in c.locations:
            return ActionResult(False, f"There is no place called '{location_id}'.")
        if location_id not in here.connects_to:
            return ActionResult(False, f"You can't get to {c.locations[location_id].display_name} directly from here.")
        target = c.locations[location_id]
        self._notice(location_id)
        if not self.can_enter(location_id):
            events: list[dict] = []
            self._refresh_derived(events)  # a locked door can make a request topic appear
            return ActionResult(False, target.locked_text, events=events)
        s.location = location_id
        events = [{"type": "moved", "id": location_id, "name": target.display_name}]
        self._refresh_derived(events)
        return ActionResult(True, f"You go to {target.display_name}.", events=events)

    def inspect(self, object_id: str) -> ActionResult:
        if (blocked := self._begin()) is not None:
            return blocked
        c, s = self.content, self.state
        obj = c.objects.get(object_id)
        if obj is None or s.location not in obj.location_ids:
            # Undefined objects get no invented clue (Evidence §7.4).
            return ActionResult(False, "There's nothing like that to inspect here.")
        self._notice(object_id)
        events: list[dict] = []
        lines = [obj.description]
        for ev in c.evidence.values():
            if (
                ev.acquisition != "inspect"
                or ev.object_id != object_id
                or ev.location_id != s.location
                or s.has_collected(ev.id)
            ):
                continue
            if self._collect(ev, events):
                lines.append(f"New evidence: {ev.name}.")
            elif ev.locked_hint:
                # Tells the player that coming back later can pay off; never reveals the content.
                lines.append(ev.locked_hint)
        self._refresh_derived(events)
        return ActionResult(True, "\n".join(lines), events=events)

    def review(self, evidence_id: str) -> ActionResult:
        if (blocked := self._begin()) is not None:
            return blocked
        s = self.state
        if not s.has_collected(evidence_id):
            return ActionResult(False, "You don't have that evidence.")
        events: list[dict] = []
        if not s.has_reviewed(evidence_id):
            s.reviewed_evidence_ids.append(evidence_id)
            events.append({"type": "evidence_reviewed", "id": evidence_id})
        self._refresh_derived(events)
        ev = self.content.evidence[evidence_id]
        return ActionResult(True, f"{ev.name}\n{ev.player_visible_summary}", events=events)

    def interact(self, interaction_id: str) -> ActionResult:
        """Run a topic interaction (ask/request) with an NPC who is present.

        The effects are deterministic. If the topic records a fixed (non-TBD) statement, the LLM
        then voices that statement in the conversation (``reply``); the recorded wording stays
        the engine's. With ``prompts.statement_delivery: verbatim`` in rules.yaml the NPC says the
        fixed wording itself instead (it has a pre-recorded voice line), without an LLM call. Without an LLM, or if the call fails, ``message`` is ``result_text`` instead.
        A plain question (effects only collect evidence) is answered freely by the NPC (``reply``)
        next to ``result_text``; requests and TBD claims stay fixed text.
        """
        if (blocked := self._begin()) is not None:
            return blocked
        inter = self.content.interactions.get(interaction_id)
        if inter is None or inter.trigger != "topic" or inter.id not in self.state.offered_topics:
            # Undiscovered topics can't be asked, even by a client that knows their ids.
            return ActionResult(False, "That isn't something you can do here.")
        if not self.state.npc_present(inter.npc):
            return ActionResult(False, f"{self.content.npcs[inter.npc].name} isn't here.")
        return self._resolve_topic(inter)

    def _resolve_topic(self, inter: Interaction, asked: str = "", presented: Iterable[str] = (),
                       events: list[dict] | None = None) -> ActionResult:
        """One engine-checked topic, whether chosen in the menu or invoked in chat."""
        events = events if events is not None else []
        ok = self._run_interaction(inter, events)
        self._refresh_derived(events)
        if not ok:
            return ActionResult(False, inter.blocked_text, events=events)
        shown = "".join(f"[I show you: {self.content.evidence[e].name}] " for e in presented)
        chat_line = (shown + asked).strip()
        if inter.reply_text:
            question = chat_line or inter.question or inter.label
            reply = strip_tbd(inter.reply_text)
            self.state.conversations.setdefault(inter.npc, []).extend([
                {"role": "user", "content": question},
                {"role": "assistant", "content": reply},
            ])
            return ActionResult(True, inter.result_text, reply=reply, events=events)
        statement = next((e["text"] for e in events if e["type"] == "claim_recorded" and e["text"]), "")
        if statement:
            reply = self._say_statement(inter, statement, asked=chat_line)
            if not reply and chat_line:
                self.state.conversations.setdefault(inter.npc, []).append({"role": "user", "content": chat_line})
            return ActionResult(True, "" if reply else inter.result_text, reply=reply, events=events)
        # Plain questions (e.g. dinner: effects only collect evidence) are answered by the NPC in
        # their own voice from their unlocked knowledge; result_text stays as the narration.
        # Requests that grant something, and TBD claims, stay fixed text (NPC rules, rule 8).
        if set(inter.effects) <= FREE_ANSWER_EFFECTS:
            reply = self._voice_statement(inter, "", asked=chat_line, presented=presented)
            if reply:
                return ActionResult(True, inter.result_text, reply=reply, events=events)
        if chat_line:
            self.state.conversations.setdefault(inter.npc, []).append({"role": "user", "content": chat_line})
        return ActionResult(True, inter.result_text, events=events)

    def talk(self, npc_id: str, message: str, present: Iterable[str] = ()) -> ActionResult:
        """Say something to an NPC who is present, optionally presenting collected evidence.

        1. Presentation rules and matching chat topics run deterministically.
        2. A fixed topic reply is returned as written. Otherwise the NPC's system prompt is rebuilt
           from persona, unlocked facts and presented evidence.
        3. Any LLM reply is returned and stored in the conversation history,
           but never interpreted: it cannot set flags, collect evidence or grant access.
        Without an LLM client the deterministic part still runs and ``reply`` is None.
        """
        if (blocked := self._begin()) is not None:
            return blocked
        c, s = self.content, self.state
        present = list(dict.fromkeys(present))
        if npc_id not in c.npcs:
            return ActionResult(False, "There's nobody by that name aboard.")
        if not s.npc_present(npc_id):
            return ActionResult(False, f"{c.npcs[npc_id].name} isn't here.")
        missing = [e for e in present if not s.has_collected(e)]
        if missing:
            return ActionResult(False, f"You don't have {', '.join(missing)}.")
        message = (message or "").strip()
        if not message and not present:
            return ActionResult(False, "Say something or show some evidence.")

        events: list[dict] = []
        narration: list[str] = []
        # Log player mentions for discovery and resolve topics from player input only.
        groups = mentioned_groups(c, message)
        chat_groups = set(groups) - {"whereabouts", "records_request", "footage_preservation"}
        if asks_whereabouts(message):
            chat_groups.add("whereabouts")
        if npc_id == "olivia_hart":
            compares_apparatus = "apparatus_comparison" in chat_groups or asks_for_reconstruction(message)
            if asks_for_object_comparison(message, attached_object="EV-13" in present and not compares_apparatus):
                chat_groups.add("object_comparison")
            if "object_comparison" in chat_groups:
                chat_groups.discard("apparatus_comparison")
            elif compares_apparatus or asks_for_reconstruction(
                    message, attached_scene_evidence=bool({"EV-09", "EV-12"}.intersection(present))):
                chat_groups.add("apparatus_comparison")
            if chat_groups & {"apparatus_comparison", "object_comparison", "discovery_account", "dinner_account", "noah_question"}:
                chat_groups.discard("initial_observations")
            elif asks_initial_observations(message):
                chat_groups.add("initial_observations")
        if npc_id in {"sarah_morgan", "daniel_reyes"} and requests_engineering_records(
                message, named_records="records_request" in groups):
            chat_groups.add("records_request")
            if "engineering_records" not in groups:
                groups.append("engineering_records")
        if npc_id == "daniel_reyes":
            shown_note = s.flag("daniel_shown_c2_note") or "EV-06" in present
            if asks_about_c2(message, shown_note=shown_note):
                chat_groups.add("c2_question")
            if shown_note and "c2_question" in chat_groups:
                chat_groups.discard("records_request")
        if npc_id == "sarah_morgan" and requests_footage_access(message):
            chat_groups.add("footage_preservation")
            if "footage" not in groups:
                groups.append("footage")
        if not requests_access(message):
            chat_groups.discard("wet_lab_request")
        for group in groups:
            if not s.has_mentioned(npc_id, group):
                s.mentions.setdefault(npc_id, []).append(group)
        for ev_id in present:
            if not s.has_presented(npc_id, ev_id):
                s.presented.setdefault(npc_id, []).append(ev_id)
            for inter in c.interactions.values():
                if inter.trigger == "present" and inter.npc == npc_id and inter.evidence == ev_id:
                    ok = self._run_interaction(inter, events)
                    narration.append(inter.result_text if ok else inter.blocked_text)
        self._refresh_derived(events)

        topics = [inter for inter in c.interactions.values()
                  if inter.trigger == "topic" and inter.npc == npc_id and inter.id in s.offered_topics]
        # Prefer an explicit typed request, then check whether the shown clue invokes a topic.
        typed = next((inter for inter in topics if inter.ask_in_chat in chat_groups
                      and (not inter.once or inter.reply_text or inter.id not in s.completed_interactions)), None)
        evidence_topic = next((inter for inter in topics if inter.present_in_chat in present), None)
        inter = typed or evidence_topic
        if inter:
            result = self._resolve_topic(inter, message, present, events)
            result.message = "\n".join(filter(None, [*narration, result.message]))
            return result

        shown = "".join(f"[I show you: {c.evidence[e].name}] " for e in present)
        user_turn = {"role": "user", "content": (shown + message).strip()}
        history = s.conversations.setdefault(npc_id, [])
        history.append(user_turn)

        if self.llm is None:
            return ActionResult(True, "\n".join(narration) or "(No LLM configured: no reply.)", events=events)

        from .prompts import build_npc_prompt  # local import keeps engine import light

        system_prompt = build_npc_prompt(c, s, npc_id, present)
        window = int(c.rules.get("prompts", {}).get("history_turns", 12))
        try:
            reply = self.llm.chat(system_prompt, history[-window:])
        except Exception as exc:  # any provider failure must not crash the game
            history.pop()
            log.warning("LLM call failed for %s: %s", npc_id, exc)
            text = "\n".join(narration + [f"{c.npcs[npc_id].name} doesn't answer. (LLM error: {exc})"])
            return ActionResult(False, text, events=events)
        reply = (reply or "").strip()
        history.append({"role": "assistant", "content": reply})
        for topic in topics:
            if (topic.id not in s.completed_interactions and evaluate(topic.requires, s)
                    and includes_statement_markers(reply, topic.statement_markers)):
                log.info("Possible missed fixed statement in chat: %s", topic.id)
        return ActionResult(True, "\n".join(narration), reply=reply, events=events)

    def present_evidence(self, npc_id: str, evidence_id: str, message: str = "") -> ActionResult:
        """Convenience wrapper: show one piece of evidence, with an optional message."""
        return self.talk(npc_id, message or "What can you tell me about this?", present=[evidence_id])

    def accuse(self, suspect_id: str) -> ActionResult:
        """Present a case against ``suspect_id`` (Evidence §9).

        Wrong and unsupported accusations return the same player-facing outcome, so guessing can't
        reveal the culprit. The precise result is kept in ``accusations_made`` (debug only).
        """
        if (blocked := self._begin()) is not None:
            return blocked
        c, s = self.content, self.state
        acc = c.rules["accusation"]
        if suspect_id not in c.npcs:
            return ActionResult(False, "You can only accuse someone aboard.")
        required_npc = acc.get("requires_npc_present")
        if required_npc and not s.npc_present(required_npc):
            return ActionResult(False, acc.get("requires_npc_text", "You need the captain present."))

        correct = suspect_id == acc["culprit"]
        supported = all(s.flag(f) for f in acc["required_flags"])
        if correct and supported:
            result, outcome, text = "substantiated", "substantiated", acc["substantiated_text"]
            s.game_over, s.ending = True, "substantiated"
        else:
            result = "correct_but_unsupported" if correct else "wrong"
            if acc.get("allow_continue_after_failure", True):
                outcome, text = "not_substantiated", acc["not_substantiated_text"]
            else:
                outcome, text = "inconclusive", acc["inconclusive_text"]
                s.game_over, s.ending = True, "inconclusive"
        s.accusations_made.append({"suspect": suspect_id, "turn": s.turn, "result": result})
        if s.game_over:
            s.active_leads.clear()
        reply = None
        if outcome == "not_substantiated":
            requests = [item["text"] for item in acc.get("feedback_requests", [])
                        if not s.flag(item["flag"])]
            reply = "\n\n".join([acc["feedback_intro"], *requests,
                                    acc["feedback_connection"]])
            history = s.conversations.setdefault(required_npc, [])
            history.extend([
                {"role": "user", "content": "Please assess my case using the findings I have established."},
                {"role": "assistant", "content": reply},
            ])
        events = [{"type": "accusation", "suspect": suspect_id, "outcome": outcome}]
        return ActionResult(True, text.strip(), reply=reply, outcome=outcome, events=events)

    # ================================================================== internals

    def _begin(self) -> ActionResult | None:
        self.state.turn += 1
        if self.state.game_over:
            return ActionResult(False, "The investigation is closed.")
        return None

    def _evidence_obtainable(self, ev: Evidence) -> bool:
        return evaluate(ev.access, self.state) and evaluate(ev.prerequisites, self.state)

    def _collect(self, ev: Evidence, events: list[dict]) -> bool:
        if self.state.has_collected(ev.id):
            return True
        if not self._evidence_obtainable(ev):
            return False
        self.state.collected_evidence_ids.append(ev.id)
        events.append({"type": "evidence_collected", "id": ev.id, "name": ev.name})
        return True

    def _run_interaction(self, inter: Interaction, events: list[dict]) -> bool:
        """Check and apply one interaction. Returns False if blocked."""
        s = self.state
        if inter.once and inter.id in s.completed_interactions:
            return True  # repeat the outcome text, no new effects
        if not evaluate(inter.requires, s):
            return False
        to_collect = [self.content.evidence[e] for e in inter.effects.get("collect_evidence", [])]
        if not all(s.has_collected(ev.id) or self._evidence_obtainable(ev) for ev in to_collect):
            return False

        for ev in to_collect:
            self._collect(ev, events)
        # Flags are internal: they are set here but never reported in player-facing events.
        for flag in inter.effects.get("set_flags", []):
            s.flags[flag] = True
        storage = inter.effects.get("authorize_search")
        if storage and storage not in s.personal_storage_search_authorized:
            s.personal_storage_search_authorized.append(storage)
        claim = inter.effects.get("record_claim")
        if claim and not s.has_claim(inter.npc, claim["topic"]):
            tbd = bool(claim.get("tbd", False))
            s.claims.append(Claim(
                speaker=inter.npc,
                topic=claim["topic"],
                text=claim.get("text", ""),
                turn=s.turn,
                tbd=tbd,
            ))
            # `text` is the fixed wording, or "" while the claim is still TBD.
            text = "" if tbd else strip_tbd(claim.get("text", ""))
            events.append({"type": "claim_recorded", "speaker": inter.npc, "topic": claim["topic"], "text": text})
        if inter.id not in s.completed_interactions:
            s.completed_interactions.append(inter.id)
            events.append({"type": "interaction_completed", "id": inter.id})
        return True

    def _say_statement(self, inter: Interaction, statement: str, asked: str = "") -> str | None:
        """The NPC gives a just-recorded statement: word for word with ``statement_delivery:
        verbatim`` (it has a pre-recorded voice line), otherwise voiced by the LLM.
        ``asked`` is the player's line for the history (default: the topic's question)."""
        if self.content.rules.get("prompts", {}).get("statement_delivery") == "verbatim":
            return self._say_verbatim(inter, statement, asked)
        return self._voice_statement(inter, statement, asked)

    def _say_verbatim(self, inter: Interaction, statement: str, asked: str = "") -> str:
        """The NPC says a just-recorded fixed statement word for word, without an LLM call.

        The question and the statement join the conversation history like a voiced reply, so
        later LLM turns see it as already said.
        """
        history = self.state.conversations.setdefault(inter.npc, [])
        history.append({"role": "user", "content": asked or inter.question or inter.label})
        history.append({"role": "assistant", "content": statement})
        return statement

    def _voice_statement(self, inter: Interaction, statement: str, asked: str = "",
                         presented: Iterable[str] = ()) -> str | None:
        """Let the LLM say a statement the engine has just recorded, in the NPC's own voice.
        With an empty ``statement`` the NPC simply answers the topic's question from its prompt.

        The question and the reply join the conversation history like a normal exchange.
        Returns None (and leaves the history unchanged) without an LLM or if the call fails.
        """
        if self.llm is None:
            return None
        from .prompts import build_npc_prompt

        c, s = self.content, self.state
        history = s.conversations.setdefault(inter.npc, [])
        history.append({"role": "user", "content": asked or inter.question or inter.label})
        system_prompt = build_npc_prompt(c, s, inter.npc, presented_ids=presented, statement=statement)
        window = int(c.rules.get("prompts", {}).get("history_turns", 12))
        try:
            reply = (self.llm.chat(system_prompt, history[-window:]) or "").strip()
        except Exception as exc:  # the statement is already recorded; only the voice is missing
            log.warning("LLM call failed for %s: %s", inter.npc, exc)
            reply = ""
        if not reply:
            history.pop()
            return None
        history.append({"role": "assistant", "content": reply})
        return reply

    def _refresh_derived(self, events: list[dict]) -> None:
        """Re-evaluate derived flags (sticky) and active leads after every action."""
        s = self.state
        derived = self.content.rules.get("derived_flags") or {}
        changed = True
        while changed:  # derived flags may depend on each other
            changed = False
            for name, cond in derived.items():
                if not s.flag(name) and evaluate(cond, s):
                    s.flags[name] = True
                    changed = True
        active = [
            lead["id"] for lead in self.content.rules.get("leads") or []
            if not s.game_over and evaluate(lead.get("when"), s)
        ]
        for lid in active:
            if lid not in s.active_leads:
                events.append({"type": "lead_added", "id": lid})
        s.active_leads = active
        for inter in self.content.interactions.values():
            if (
                inter.trigger == "topic"
                and inter.id not in s.offered_topics
                and evaluate(inter.offered_when, s)
            ):
                s.offered_topics.append(inter.id)
                events.append({"type": "topic_offered", "id": inter.id, "npc": inter.npc, "label": inter.label})

    def _notice(self, thing_id: str) -> None:
        if thing_id not in self.state.noticed:
            self.state.noticed.append(thing_id)
