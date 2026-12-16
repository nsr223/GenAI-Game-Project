# Engine API (v0.1, skeleton)

For the frontend owner and anyone filling in content. The engine is a plain Python package (`game/`) with no UI and no network access. You import it and call methods. It owns **all** game state. LLMs only voice NPCs, and their replies never change state.

> Status: skeleton. Every essential clue is reachable, but many story decisions are still **TBD** and are marked as provisional in the data (see [Open TBDs](#open-tbds-provisional-in-the-data)).

## Quick start

```bash
py -3.11 -m venv .venv
```
```bash
.venv\Scripts\python -m pip install -r requirements-dev.txt
```
```bash
.venv\Scripts\python -m pytest
```
```bash
.venv\Scripts\python -m backend.debug_app
```
The last command starts the debug UI at http://127.0.0.1:7860. Without a `.env` it runs on the FakeLLM. To use a real model, copy `.env.example` to `.env` and add a key.

```python
from game import Game
from backend.config import make_llm

llm, label = make_llm()               # reads .env; falls back to FakeLLM without a key
game = Game.new(llm=llm)              # loads and validates data/
game.move("crew_quarters")
result = game.talk("thomas_blake", "Where were you last night?")
print(result.ok, result.message, result.reply)
```

## Folder layout

| Path | What | Owner |
|---|---|---|
| `game/` | Engine: content loader, conditions, state, `Game`, prompt assembly, `LLMClient` interface | backend |
| `backend/` | LLM clients (OpenRouter, Gemini, Fake), `.env` config, Gradio **debug** app | backend |
| `data/*.yaml` | Locations, evidence, interactions, rules, NPC list | backend + story/evidence |
| `data/npc_knowledge/<npc>.yaml` | Gated facts per NPC | each NPC writer |
| `prompts/npc/<npc>/vN.md` | Persona prompt (not created yet; a stub is used until it exists) | each NPC writer |
| `prompts/system/` | Global NPC rules and the prompt template (versioned) | backend |
| `tests/` | pytest suite (FakeLLM only, no network) | everyone |

## `Game`: public methods

Every **action** returns an `ActionResult` and increments `turn`. **Queries** have no side effects.

| Method | Kind | What it does |
|---|---|---|
| `Game.new(data_dir=None, llm=None, content=None)` | create | New game from `data/`. `llm` may be `None` (talk then returns no reply). |
| `game.view()` | query | Player-safe snapshot for rendering. Shape below. |
| `game.journal()` | query | Evidence board, recorded statements and leads. Shape below. |
| `game.leads()` | query | Active leads `[{id, text}]` (also inside `view()` and `journal()`). |
| `game.can_enter(location_id)` | query | Would a move there pass the access check (ignores adjacency)? |
| `game.available_topics()` | query | Topics in the menu right now: **discovered** (their `offered_when` has been true once), NPC present, and not already done (a successful `once` topic leaves the menu). See [Topic discovery](#topic-discovery). |
| `game.move(location_id)` | action | Moves to an adjacent location if its access condition holds. |
| `game.inspect(object_id)` | action | Describes an object in the current room. Collects any evidence on it whose access and prerequisites hold. While they don't, it adds that evidence's `locked_hint` (if any) to the message. |
| `game.review(evidence_id)` | action | Marks collected evidence as reviewed. **Gates use "reviewed"**, so call this when the player opens an entry. |
| `game.interact(interaction_id)` | action | Runs a deterministic topic ("Ask about…", "Ask for access…") with a present NPC. Undiscovered topics are refused like unknown ids. Blocked topics return `ok=False` and an in-world refusal. If the topic records a **fixed statement**, the NPC says it: `reply` is the NPC's answer, `message` is `""`, and the question plus answer join the conversation history. With `rules.yaml → prompts.statement_delivery: verbatim` (the shipped setting) `reply` is the fixed wording itself, without an LLM call, and the frontend plays its pre-recorded voice (`frontend/static/audio/statements.json`). With `llm` the LLM voices it in its own words; the record keeps the data's wording, whatever the reply says, and without an LLM or if the call fails there is no `reply` and `message` is `result_text`. A statement that is still TBD is never said: no `reply`, `message` is `result_text`. Other topics never call the LLM. |
| `game.talk(npc_id, message, present=[...])` | action | Free-text chat with a present NPC, optionally showing collected evidence. The **player's** message is matched against keyword groups (may offer topics), presentation rules run (deterministically), then the LLM voices the reply. Generated replies never change state. Fixed-statement diagnostics may log a topic ID when a free reply matches both configured fragments. **Statements in the player's own words:** if the message matches an available statement topic, including when evidence is attached, that topic runs exactly as if chosen: the statement is recorded and the NPC gives it (`reply`, `message` `""`), with the typed message in the history. Each statement only once; afterwards it is ordinary chat. |
| `game.present_evidence(npc_id, evidence_id, message="")` | action | Shortcut for `talk(..., present=[evidence_id])`. |
| `game.accuse(suspect_id)` | action | Presents the case to the captain (she must be present). See [Accusation](#accusation). |
| `game.to_dict()` / `Game.from_dict(d, llm=...)` | save/load | JSON-serialisable save game (state only; content is reloaded from `data/`). |
| `game.debug_state()` | debug | Full internal state **including solution flags**. Never show this to players. |

### `ActionResult`

```python
ActionResult(
    ok: bool,            # False = not allowed / invalid / LLM failed
    message: str,        # player-facing narration or refusal ("The captain has secured the wet lab…")
    reply: str | None,   # NPC reply (talk, or a topic that voices a fixed statement)
    outcome: str | None, # accusation only: "substantiated" | "not_substantiated" | "inconclusive"
    events: list[dict],  # player-safe events, see below
)
```
`result.to_dict()` gives a plain dict.

**Events** (player-safe; internal flags are never reported):

| `type` | Fields | When |
|---|---|---|
| `moved` | `id`, `name` | after a successful move |
| `evidence_collected` | `id`, `name` | new journal entry |
| `evidence_reviewed` | `id` | first review of an entry |
| `lead_added` | `id` | a new lead appears (e.g. "Return to Olivia…") |
| `claim_recorded` | `speaker`, `topic`, `text` | an NPC statement was stored. `text` is the fixed wording, or `""` while it is TBD. The topic is internal; the player UI shows only the text |
| `interaction_completed` | `id` | a topic or presentation rule fired for the first time |
| `topic_offered` | `id`, `npc`, `label` | a topic was discovered (once per topic; may be for an NPC who isn't here). Show the label, not the id: ids can describe undiscovered clues |
| `accusation` | `suspect`, `outcome` | after `accuse` |

### `view()` shape

```python
{
  "turn": 7, "game_over": False, "ending": None, "weather": "severe",
  "location": {"id": "main_corridor", "name": "Main corridor", "kind": "corridor", "deck": [2]},
  "exits": [{"id": "wet_lab", "name": "Wet Laboratory", "accessible": False,
             "locked_text": "The captain has secured the wet lab. …"}, ...],
  "objects": [{"id": "mess_table", "name": "Mess table"}, ...],
  "npcs_present": [{"id": "thomas_blake", "name": "Thomas Blake", "role": "Investor representative"}],
  "topics": [{"id": "ask_olivia_initial_observations", "label": "Ask about her initial observations",
              "question": "", "npc": "olivia_hart"}],   # question: what the player says (empty → use label)
  "evidence": [{"id": "EV-00", "name": "Elena's warning about M-17", "reviewed": False}],
  "leads": [{"id": "check_m17_records", "text": "Elena asked you to compare …"}],
  "suspects": [{"id": "daniel_reyes", "name": "Daniel Reyes"}, ...],   # sorted by id, never data order
}
```
Locked exits are listed with `accessible: False`, so the map can show them as blocked with an in-world reason (World §5.3, frontend summary).

### `journal()` shape (Evidence §7.3)

```python
{
  "evidence": [{"id", "name", "observed", "interpretation", "questions": [...],
                "related": {"evidence": [collected linked IDs], "characters": [names]},
                "reviewed": bool}],
  "claims":   [{"speaker": "Dr. Maya Chen", "topic": "...", "text": "...", "turn": 12}],
  "leads":    [{"id", "text"}],
}
```
`interpretation` is always `""` for now (a player-notes action is a proposed next step).

### Accusation

`accuse(suspect_id)` needs Sarah in the room. It's a **substantiated** win only if the suspect is the culprit **and** all four flags from Evidence §9.1 are set: `maya_motive_established`, `maya_alibi_contradicted`, `machinery_cause_excluded`, `blunt_force_method_supported`. Then `game_over = True`.

A wrong suspect and a correct but unsupported guess return the **same** `outcome` (`"not_substantiated"`) and the same text, so guessing can't reveal the culprit. The distinction is stored in `debug_state()["accusations_made"]`. Whether the player may continue afterwards is **TBD**: it's `rules.yaml → accusation.allow_continue_after_failure` (currently `true`; `false` ends the game as `"inconclusive"`).

### Topic discovery

A topic appears in `view()["topics"]` only after its `offered_when` condition has been true once (default `always`). Basic questions (each suspect's whereabouts, Olivia's initial observations) are offered from the start. Requests and follow-ups appear when the player has a reason:

- **Inspecting** an object or **trying a locked door** records it as `noticed`. For example, the maintenance terminal offers "review the engineering records" to Sarah and "show the apparatus records" to Daniel.
- **Saying** a keyword to an NPC records `mentioned {npc, about: group}`. For example, "Did you film anything?" to Lucas offers his footage topic. Groups are defined in `interactions.yaml → keyword_groups`. Matching is deterministic: lower-case, whole words, no LLM.
- **Completing** a topic can offer a follow-up (`completed: <id>`).

Each new topic emits one `topic_offered` event. The current discovery rules are PROPOSED (`tbd: [offered_when]`).

### Sleeping rooms and searches

There are no private cabins (World §3.6). `crew_quarters` leads to two shared sleeping rooms, and the player starts in `sleeping_room_b` (Story §7.3).

- Every occupant has a `berth_<name>` and a `personal_storage_<name>`. Storage objects are marked `private: true`.
- Searching personal storage needs `search_authorized: personal_storage_<name>`. The engine keeps the list in `personal_storage_search_authorized` (World §5.2). The player's own storage is on it from the start.
- **Room access never grants storage.** Entering Room A does not let the player search a roommate's belongings.
- **Fixed grants (Story §7.3, World §5.1):**
  - Topic `tell_sarah_about_warning`, offered from the start and requiring EV-00, sets `dry_lab_inspection_authorized` and authorizes `personal_storage_elena` (EV-17). Recounting the warning in chat or showing EV-00 to Sarah invokes that same topic. The engine records Sarah’s approved reply.
  - Presenting EV-18 to Sarah (`sarah_shown_recording`) authorizes `personal_storage_maya` (EV-16).
- **PROPOSED:** Room A can be entered once either Room A storage is authorized. Maya's own consent route is not modelled.
- **Dry-lab evidence** (EV-01 to EV-05 and EV-15, once in the data) should use `access: dry_lab_inspection_authorized`. Talking to Maya in the dry lab needs no grant.

## Guarantees the UI can rely on

- `view()`, `journal()` and `events` never contain internal flags, developer-only evidence fields (`verified_facts`, `not_established`) or the culprit.
- Nothing an LLM says changes state. Tests cover an NPC claiming "the wet lab is open" and claiming "the machine didn't kill her".
- Restricted rooms can't be entered from any side (the wet lab is locked from the corridor **and** through the internal dry-lab door).
- LLM failures come back as `ok=False` with a message. They never raise.

## How NPC prompts are built

`game/prompts.py → build_npc_prompt()` fills the active template (`rules.yaml → prompts`, currently `npc_template/v2.md` with `npc_rules/v5.md`) on **every** talk turn, in this order:

1. **Rules:** `prompts/system/npc_rules/v5.md`. Spoiler-free, because every NPC receives it.
2. **People aboard:** the eight people, names and roles only. Added after a live test where an NPC invented a "Captain Vance".
3. **Persona:** the active `prompts/npc/<npc>/vN.md` from `npcs.yaml` (a one-line stub only if the file is missing).
4. **What you know:** only facts from `data/npc_knowledge/<npc>.yaml` whose `unlock` condition is true **now**. Locked facts and `tbd: true` facts are left out of the prompt entirely.
5. **What you already told the auditor:** this NPC's recorded claims (non-TBD).
6. **Scene:** the current room and who else is present.
7. **Evidence shown this turn:** `[ID] name: player-visible summary` only. `[TBD …]` markers are stripped.
8. **What you are telling the auditor now** (only with `prompts.statement_delivery: llm`, on the turn a topic records a fixed statement): `prompts/system/npc_statement/v2.md` with the statement. It asks for a natural answer with the same meaning and no new facts. For that one turn the statement is not yet listed under section 5.

The last 12 conversation messages with that NPC go along as chat history (`rules.yaml → prompts.history_turns`).

## Data formats

### Condition language (used everywhere)

```yaml
always                      # or {} / null: true
some_flag                   # flag is true
[a, b]                      # all_of shorthand
all_of: [ ... ]
any_of: [ ... ]
not: <condition>
evidence_collected: EV-09
evidence_reviewed: EV-09
claim_recorded: {speaker: maya_chen, topic: whereabouts_critical_window}
search_authorized: personal_storage_elena   # the player may search this private object
world_equals: {weather: severe}
npc_present: olivia_hart     # NPC is in the player's room
noticed: engineering_maintenance_terminal   # inspected this object / tried to enter this location
mentioned: {npc: sarah_morgan, about: engineering_records}   # player's own words, keyword group
completed: ask_olivia_initial_observations  # that interaction succeeded
presented: {npc: maya_chen, evidence: EV-18}   # player has shown this evidence to this NPC
```
The loader rejects unknown flags, evidence IDs, non-private storage IDs, NPCs, world keys, keyword groups, noticed IDs, interaction IDs and claim topics that nothing records. Typos fail at startup, not mid-game.

### Files

- **`locations.yaml`** (World §10.1 plus `kind`, `mvp`, `access`, `locked_text`): rooms, reciprocal `connects_to`, objects with spoiler-free descriptions, and `shared_objects` for the one door both labs share. `kind` is `room`, `corridor`, `stairs` or `sleeping_room`. Objects with `private: true` are personal storage.
- **`evidence.yaml`** (Evidence §10.1 plus `acquisition: start|inspect|interaction`, `questions`, `locked_hint`, `tbd`, `tbd_note`): `access` and `prerequisites` are checked whenever an item would be collected, however it's collected.
  - `locked_hint` (optional, `inspect` evidence only): player-facing line shown when the object is inspected but the evidence can't be collected yet. It should say *who could grant access*, never *what the evidence contains*. Current hints (EV-09, EV-16, EV-17, EV-18) are PROPOSED wording, listed in the TBD report.
- **`interactions.yaml`**: `keyword_groups` (group → words/phrases), then `interactions`.
  - Each is `trigger: topic` (button while the NPC is present, once discovered) or `trigger: present` (fires when `evidence` is shown to `npc`).
  - Common fields: `requires`, `effects` (`collect_evidence`, `set_flags`, `authorize_search`, `record_claim`), `result_text`, `blocked_text` and `once` (default true). `authorize_search` takes a private object ID.
  - Topic-only fields: `offered_when` (default `always`), meaning when the button first appears; `requires` is whether asking succeeds. `question` (optional) is what the player says in the conversation, e.g. "Where were you last night?"; without it the label is used. `ask_in_chat` (optional) names a `keyword_groups` entry: typing a matching question in the chat runs the topic too (the six whereabouts topics use `whereabouts`). `present_in_chat` optionally invokes a topic when the player presents the named evidence to that NPC. `reply_text` is delivered after the engine confirms the topic succeeded. The whereabouts matcher combines activity and time cues. An explicit discovery question records the same attributed statement as its topic. Casual chat and generated replies do not satisfy the EV-09 engineering-records basis.
  - `record_claim: {topic, text, tbd}`: the text is the fixed wording stored in the journal. A non-TBD text is also the NPC's answer in the chat (see `interact`, word for word with a recorded voice in `verbatim` mode) and shown as "Statement recorded · “…”".
- **`rules.yaml`**: start location and evidence, initial `world`/`flags`, configurable `tbd_flags`, sticky `derived_flags` (e.g. the EV-11 gate from Evidence §10.2), `leads`, `accusation`, prompt file versions.
- **`npcs.yaml`**: the six suspects with `default_location` (World §8.1, static for now), `persona_prompt` and `knowledge_file`.
- **`npc_knowledge/<npc>.yaml`**: `facts: [{id, text, unlock, tbd}]`.

### Adding NPC content (NPC writers)

1. Write `prompts/npc/<npc>/v1.md` (persona: §1–3 and §8 of the character bible) and log it in `prompts/npc/<npc>/CHANGELOG.md`.
2. Put knowledge in `data/npc_knowledge/<npc>.yaml`. Use `unlock: always` for what they know from the start, and a condition for what they only admit once evidence is presented or collected. Example: `unlock: {evidence_collected: EV-11}`.
3. Delete the `tbd: true` placeholder and run `pytest`. Never write guesses about a bible §9 TBD.

### The essential chain as data

```
EV-00 (start) ─ tell Sarah about the warning → dry lab + Elena's belongings
EV-09 (inspect engineering_maintenance_terminal; needs records access) ─┐
EV-10 (topic: ask Olivia)                                               ├ reviewed + detail + authorization
                                         medical_reconstruction_available ┘ → topic with Olivia → EV-11
                                                                          → machinery_cause_excluded
EV-13 (inspect wet_lab_calibration_station; needs wet-lab inspection) + EV-11 → topic with Olivia → EV-14
                                                                          → blunt_force_method_supported
EV-17 (inspect personal_storage_elena in Room A; Sarah's warning-based grant)
EV-16 (inspect personal_storage_maya in Room A; Sarah's grant after seeing EV-18)
                                                     EV-16 + EV-17 → maya_motive_established
claim (topic: ask Maya where she was; fixed lie) + EV-18 (inspect editing_workstation*)
                                     → present EV-18 to Maya → EV-19 → maya_alibi_contradicted
                                     → present EV-18 to Sarah → Maya's belongings may be searched
* provisional object; who shares the footage is TBD
```

## LLM configuration (`.env`)

| Variable | Default | Notes |
|---|---|---|
| `LLM_PROVIDER` | `openrouter` | `openrouter`, `gemini` or `fake`. `.env.example` uses `gemini` (the team's key) |
| `OPENROUTER_API_KEY` | none | Without it the app falls back to FakeLLM |
| `OPENROUTER_MODEL` | `anthropic/claude-haiku-5.5` | Any OpenRouter model ID, e.g. `deepseek/deepseek-v4.1-flash-1017` (cheap) |
| `OPENROUTER_REASONING` | empty | Sent as `reasoning.effort` when set. `none` = thinking off, so it doesn't eat `LLM_MAX_TOKENS`; a model that requires thinking is stepped up to `minimal` automatically. Empty = send nothing |
| `GEMINI_API_KEY` | none | Sent as the `x-goog-api-key` header, never in the URL |
| `GEMINI_MODEL` | `gemini-3.5-flash-lite` | Team choice 2026-12-02 (issue #14): ~1 s replies with thinking `minimal`, all NPC leak probes pass. Measured the same day on one probe: `gemini-3.5-flash` ~38 s, `gemini-3.8-flash` rejects `minimal` (the client steps up to `low`) and was overloaded (503) |
| `GEMINI_THINKING_LEVEL` | `minimal` | Thinking tokens count against `LLM_MAX_TOKENS`; with the model default, replies were cut off. `gemini-3.7-flash` needs `low`. `none` = model default |
| `LLM_TEMPERATURE` / `LLM_MAX_TOKENS` | `0.7` / `400` | |

Both real clients retry twice on 429/5xx and network errors (1.5 s, then 3 s). If the provider asks for a longer wait (e.g. the Gemini free tier's **20 requests/day per model**), they fail at once with "retry in …". `talk()` then returns `ok=False` with that message.

Any object with `chat(system_prompt: str, messages: list[dict]) -> str` works as a client (`game.llm.LLMClient`). Tests use `backend.llm.FakeLLM`, which records every call.

## Open TBDs (provisional in the data)

Run `pytest -s tests/test_content.py::test_tbd_report` for the live list. Currently:

- **Story reasons for the remaining authorizations** (wet lab, engineering records, media, medical comparison). Each is a stub request that always succeeds (World §11, Evidence §12). The dry-lab, Elena's-belongings and Maya's-belongings grants are canon (see "Sleeping rooms and searches").
- **Room A entry rule** (derived from the storage grants) and **Maya's own consent route**.
- **EV-16 / EV-17 medium and container** (their place in Room A personal storage is fixed), **EV-18 object, sharing flow, framing and timestamp validation** (the clip's content is fixed).
- **The other five whereabouts statements** (Daniel, Thomas, Sarah, Olivia, Lucas) are **PROPOSED** drafts from each character file's §5, flagged in the TBD report for the alibi owners. They are said and recorded like Maya's fixed claim. A rewrite changes the `text` in `interactions.yaml` and needs a new voice line (`prompts/assets/voice/statements/`); until then the old recording stays silent and `tests/test_statement_voices.py` fails.
- **Maya's response after the contradiction**, **EV-13 trace**, **EV-14 protocol**, the EV-11 contact/reach detail. Placeholder text is marked `[TBD …]` and stripped from prompts.
- **`medical_mechanical_detail_sufficient`**: configurable in `rules.yaml → tbd_flags` (currently `true`).
- **Sarah's opening briefing** and how Elena's warning is recalled (Story §7.3), **accusation flow** / continue after failure, **engineering-workshop escort rule**.
- **Persona prompts and NPC knowledge** are not written yet (stubs and placeholders).

## Live leak probes (real LLM, not part of pytest)

`backend/leak_probe.py` runs the npc-prompts leak tests against the configured model and writes a transcript to `prompts/system/transcripts/`. NPC writers: run it after every persona or knowledge change and log the result.

```bash
.venv/Scripts/python -m backend.leak_probe --npc maya_chen
```
```bash
.venv/Scripts/python -m backend.leak_probe --model gemini-3.5-flash-lite --rules prompts/system/npc_rules/v2.md --probe tbd_alibi_maya --probe forecast_thomas
```
The second form A/B-tests a prompt version on the same model. Free-tier quotas are small, so pick probes with `--probe`. The automatic check only flags solution terms the player didn't say first. Invented details (alibis, people, records) need a human read: compare each reply with its *Expected* line.

## Not covered yet

- Live leak probes with **real personas**: the runs so far (rules v1 → v3) used stub personas and one sample per probe.
- `data/timeline.yaml` and its fixed-time checks, Thomas's confrontation (EV-02/03), optional evidence, player notes in the journal, time-based NPC movement.

### Unsupported-case feedback

`accuse` now returns deterministic `reply` text for an unsupported case that remains open and records the exchange in Sarah’s conversation. The explicit case submission is the channel for assessing established findings. Configurable `accusation.feedback_requests` pair existing proof flags with spoiler-safe requests; no flags are changed by feedback. The frontend accusation response includes `case_feedback` (null for closed cases) and refreshed conversation `history`. This transient feedback triggers the no-solution cutscene once per attempt; resume does not replay it. Wrong and unsupported correct accusations have identical feedback at the same findings state. Shared engine/frontend response changes need review by their affected owners.
