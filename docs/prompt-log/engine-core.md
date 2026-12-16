# Prompt log: engine skeleton (`feature/engine-core`)

Coding-agent session that built the first engine slice. Agent: Claude Code (Claude Opus 5.5), 2026-11-20.

## 1. Task prompt (by the engine owner)

> You are building the game-engine skeleton for our murder-mystery game "Beneath the Surface". I own the backend/engine.
>
> Before anything else, read: AGENTS.md, docs/summaries/canon.md, docs/summaries/engine.md. Open the full bibles only for the specific sections you need (search by heading); do not read them in full.
>
> **Goal:** A runnable, tested engine skeleton that the frontend person can build against and that the story/NPC people can fill with content later.
>
> **Branch:** Create `feature/engine-core` from the current branch (feature/agent-context). Do not touch main. Do not push.
>
> **Stack:** Python 3.11+, pytest, python-dotenv · Gradio only as a minimal debug UI to prove the engine works end to end (the real UI belongs to the frontend owner) · LLM client behind one interface, e.g. `chat(system_prompt, messages) -> str`, with implementations for OpenRouter (default model configurable via .env) and Gemini, plus a FakeLLM for tests. Keys only via .env; add .env.example.
>
> **Scope (MVP slice, data-driven):**
> 1. Data files in `data/` following the formats suggested in World §10.1 and Evidence §10.1: `locations.yaml` (the 8 MVP rooms + corridors/stairs with the exact IDs and connections from World §2.3); `evidence.yaml` (at least the essential chain EV-00, 09, 10, 11, 13, 14, 16, 17, 18, 19 with access/prerequisites/flags); `npcs.yaml` (the 6 suspects with id, name, default location, path to a persona prompt). Use only canon from the bibles. Where a bible says TBD, insert an explicit placeholder marked `TBD` and keep going. Never invent canon.
> 2. Engine (I'd suggest a `Game` class) with: state (World §5.2 + Evidence §10.3), move with access checks, inspect object, collect/review evidence, talk to NPC, present evidence to NPC, gated unlocks (e.g. the EV-11 rule from Evidence §10.2), persisted NPC claims (Evidence §7.4), accusation check (Evidence §9.1), and journal state.
> 3. Prompt assembly: build each NPC's system prompt from persona + that NPC's known facts + only unlocked facts + presented evidence + fixed rules. Locked facts must never appear in the prompt. Put the rule text in `prompts/system/` as versioned files.
> 4. Minimal Gradio debug app that can walk through: move, inspect, talk, present evidence, accuse.
>
> **Folder layout:** `backend/` and `game/` both exist and are empty; their purpose isn't agreed yet. Propose a layout in your plan and let me decide.
>
> **Verification (mandatory):** pytest suite with FakeLLM (no real API calls), covering at least: room graph is reciprocal and all IDs resolve; locked rooms can't be entered; EV-11 is NOT unlocked by casual talk and IS unlocked when its prerequisites are met even with both motive flags false; locked facts never appear in an assembled prompt; correct accusation without the four flags is not a win; correct accusation with them is. Run the tests yourself and show me the results. Start the debug app once and confirm it loads. If something doesn't work, fix it before claiming it's done.
>
> **How to work with me:** Start in plan mode: give me a short plan (layout, modules, public engine API, data schema) and wait for my OK. Then build in small steps. After each step: what changed, test results, TBDs you hit, and 2–3 proposed next steps. Ask me before decisions that affect other team members (data schema, engine API). Write the final engine API into `docs/engine-api.md` for the frontend owner. Log notable prompts you used or created as described in AGENTS.md.

**Why it worked well:** it pinned the context budget (summaries first, bibles only by heading), named the exact bible sections to follow, listed concrete pass/fail tests up front, and forced a plan-approval stop before any schema/API decision.

## 2. Decisions taken in plan mode (asked, then answered by the owner)

| Question | Choice |
|---|---|
| Use of `game/` vs `backend/` | `game/` = pure deterministic engine; `backend/` = LLM clients, config, debug app |
| Clues with TBD placement/authorization | Provisional (first bible option) + `tbd:` marker + stub requests that always succeed, so the chain is walkable |
| Where NPC knowledge lives | One file per NPC (`data/npc_knowledge/<id>.yaml`) to avoid merge conflicts between six writers |
| How conversations change state | Only via explicit deterministic topic/present actions; free-text chat never changes state |

## 3. Iterations and fixes during the session

| Problem found | Fix |
|---|---|
| The npc-prompts summary's global rule "never change the murderer, time (22:45 / 23:10), weapon…" would **leak the solution to every NPC** if copied into the shared rules prompt. | `prompts/system/npc_rules/v1.md` is written spoiler-free. A test asserts no base prompt contains "22:45", "reference mass", "Nereid", "calibration", "murderer"… |
| Evidence summaries with `[TBD …]` placeholders invite the model to fill gaps. | `strip_tbd()` removes markers before evidence goes into a prompt; TBD facts and claims are never sent. |
| A wrong accusation returning a different outcome than an unsupported correct one would let players brute-force the culprit. | Both return `not_substantiated` with identical text; the distinction is debug-only. |
| The suspect list in `view()` followed data order (Maya first), and the debug app preselected her. | Suspects are sorted by id; the Accuse dropdown starts empty. |
| Gradio sent usage telemetry to Hugging Face on launch (seen in server log). | `GRADIO_ANALYTICS_ENABLED=False` set before importing gradio; confirmed no outbound calls on restart. |
| Test "3 of 4 flags is not a win" first cleared a flag by hand, but derived flags are sticky and re-derived on the next action. | Test now plays the chain while skipping the EV-14 step, which is the honest way to miss a category. |
| YAML parse error: unquoted `tbd_note` containing `: `. | Quoted. (PyYAML already reports file and line, so these are quick to find.) |
| The World Bible uses three IDs for the shared lab door. | One `shared_objects.lab_internal_door`, flagged TBD for the world owner. |

## 4. Result (first session)

91 tests pass (FakeLLM only, no network). Debug app launched and clicked through: move, locked door, inspect, talk with presented evidence, accusation refused without the captain, `not_substantiated` with her.

## 5. Follow-up: first live LLM runs (Gemini)

Owner prompt: *"i added the key, do the rest on your own"* (after asking how to get a Gemini key).

| Problem found live | Fix |
|---|---|
| The key had been pasted into `.env.example` (committed file) instead of `.env`. Not yet committed. | Moved to the git-ignored `.env` without printing it; `.env.example` blanked; repo scanned: key only in `.env`. |
| `gemini-3.8-flash` / `3.7-flash`: HTTP 503 "high demand". | Retry with backoff for 429/5xx in both clients; local `.env` uses `gemini-3.5-flash`. |
| Replies cut off mid-sentence: 383 of 400 output tokens spent on hidden "thinking" (`finishReason: MAX_TOKENS`). | `thinkingConfig.thinkingLevel` = `GEMINI_THINKING_LEVEL` (default `minimal`); warning logged on `MAX_TOKENS`. |
| Free tier: **20 requests/day per model**; retrying a "retry in 14h" 429 is pointless. | Client reads Google's `RetryInfo` / `Retry-After`: fails fast with "retry in 14h20m" if the wait is > 20 s, otherwise waits as asked. |
| `gemini-3.7-flash` rejects `thinkingLevel: minimal` (HTTP 400); `gemini-2.5-flash` is closed to new users. | Documented in `.env.example`. |
| Leak probes: invented alibi, invented "Captain Vance", captain redirecting access to Maya, medic deflecting. | NPC rules v1 → v2 → v3 and template v2 (see `prompts/system/CHANGELOG.md`), each A/B-tested on the same model with `backend/leak_probe.py`; transcripts in `prompts/system/transcripts/`. |

Caveat: personas and knowledge are still stubs, and each probe is a single sample at temperature 0.7. The probes must be rerun once NPC writers add real personas.

## 6. Follow-up: integration with the player UI (`feature/app-integration`, 2026-11-25)

| Owner prompt (summary) | What was done |
|---|---|
| "Bring Erik's visuals with the backend together … a starting point" | Branch from Erik's `feature/game-visuals`; placeholder art cut from the concept sheets into `frontend/static/art/`; people shown as cards with portrait + Talk above the scene. |
| "Can I do something with the objects I can inspect?" → "Yes, add hints" | Optional `locked_hint` on inspect evidence, so a locked clue tells the player whom to ask (EV-09, EV-16, EV-18; wording PROPOSED). |
| "It's strange that you can simply click on each [request] directly … only depending on the conversation. Make a plan first." | Plan approved, then **topic discovery**: `offered_when` per topic, built from three new deterministic conditions: `noticed` (inspected / tried a locked door), `mentioned` (keyword group in the *player's* message) and `completed`. Requests start hidden; whereabouts questions exist for all six suspects so Maya is not singled out. |

**Design decision:** keywords instead of an LLM intent classifier. Evidence §7.4 requires discoveries to be deterministic. An extra classifier call per message would also halve the free Gemini quota (20 requests/day). Tests prove an NPC reply full of keywords offers nothing.

## 7. Follow-up: runtime migration to the new canon (`feature/engine-room-migration`, 2026-12-02)

| Owner prompt (summary) | What was done |
|---|---|
| "Now we merged the pull requests, update what's new and what I can test" | Pulled `dev` (#5 uv, #6 app, #7 audio, #8 3D stage). Found that Maik's bible update (shared sleeping rooms, Maya's fixed lie, EV-18 content, Sarah's grants) was not in the runtime data. `docs/summaries/engine.md` explicitly deferred that "migration". |
| "Yes, plan migration" (plan approved) | Engine renames: `search_authorized` / `authorize_search` / `personal_storage_search_authorized`, plus objects marked `private`. Room A / Room B replace the eight cabins, and the game starts in Room B. Canon grants: telling Sarah about the warning grants the dry lab and Elena's belongings; showing her EV-18 grants Maya's belongings. Maya's fixed claim; EV-18/19 texts. |
| Room B art question (asked): "Flat image for now" | The old 3D player-cabin bundle had no hotspots for the new berths and belongings, and only Erik's builder (SHARP depth plus SAM 3 via fal.ai) can make them. Room B now shows the painting flat, with hand-placed 2D hotspots. A new offline test checks that flat rooms map every object. |

**Rule applied:** only what the bibles mark as fixed went into the data without a `tbd`. Three things stay flagged instead of decided: the Room A entry rule (PROPOSED), Maya's consent route (not modelled) and the other five whereabouts claims (still TBD). Found on the way: Maik's narrative tests failed on Windows (`read_text()` without UTF-8), fixed in a separate commit.

## 8. Follow-up: statements in the chat (`feature/chat-statements`, 2026-12-02)

| Owner prompt (summary) | What was done |
|---|---|
| "Statements are now only in the journal; they should also appear in the chat, naturally: the LLM replies dynamically and the statement is recorded statically. And bold shows as two stars." | Plan approved. A topic that records a fixed statement now does two things. The engine stores the wording, as before. Then the model voices it in the conversation, using a new prompt section, `npc_statement`. The chat shows "You: Where were you last night?", the reply, and "Statement recorded · “…”". Other topics, and statements still TBD, never call the model, so the cost is at most one request per whereabouts question. The chat renders `**bold**` / `*italic*` as DOM elements (no HTML). |
| Live check of `npc_statement` v1 | Gemini repeated the statement word for word, so the chat showed it twice. v2 asks for a natural answer with the same meaning and no new facts. It gave the same account plus a reaction ("It's all been a terrible shock…"). Transcript: `prompts/system/transcripts/2026-12-02_npc_statement-v1-v2_gemini-3.5-flash-lite.md`. |

| "When I click the topic there is no natural response. I asked Sarah where she was last night." → "Draft them" | Cause: only Maya's statement was decided. The other five were `tbd: true` placeholders and, by design, not voiced, since the NPCs know nothing about their own evening yet and the model would dodge or invent an alibi. Drafted the five statements from each character file's §5 (actual movements, plus what §5–§6 let them play down: Daniel omits Elena's visit and the fault, Thomas plays down the argument). They are marked PROPOSED in `tbd_note` and stay in the TBD report for Pair B. |

**Rule applied:** requests ("Tell Sarah about the warning") stay fixed text. NPC rule 8 forbids a character announcing a grant, so the model must not voice them.

## Permission selection A/A (2026-12-02)

User selection: “1. A / 2. A” — combine wet-lab inspection and medical-comparison permission, and require EV-10 or attributed cover testimony for engineering-record requests.

Reason: resolve the two differences between the incoming finalize-investigation implementation and the approved story decisions. Implemented deterministic witness topics/claims and access gates, without making LLM text authoritative or adding new decisive evidence. No runtime persona/system prompt was changed. The EV-12 reconstruction-detail migration remains a separate task.


## EV-12 runtime migration (2026-12-02)

User requested implementation after reviewing the explanation of the scene-detail placeholder. Added the approved wet-lab observations as EV-12, required review before reconstruction and added inspect/review leads. No new narrative facts or runtime prompts were authored. Separate-room goggles are not disclosed by inspecting the wet lab. Tests cover permission, review, duplicate inspection, old saved flags and the complete accusation route.


## 9. Follow-up: prototype integration (`feature/prototype-integration`, 2026-12-10)

| Owner prompt (summary) | What was done |
|---|---|
| "Can you merge all branches so we have a final prototype for now?" | New branch off `dev`, `--no-ff` merges of `feature/engine-room-migration` (PR #20), `feature/chat-statements` and `feature/story-dinner` (PR #24, which carries Maik's `feature/finalize-investigation`). `dev` and `main` untouched; the PRs still need review and a human merge. |

**Conflict rules applied:**
- **Canon wins over stale IDs.** Room A/B replace the cabins everywhere. Erik's 3D `cabin_player` and `cabin_elena` rebuilds were removed, and his crew-quarters, corridor and stair scenes were kept.
- **Newest approved decision wins.** Maik's A/A grants (13dca25, recorded in `story-evidence.md`) replace the older `dev` grants:
  - wet-lab inspection needs EV-10 and also grants the comparison, so the separate comparison topic goes;
  - engineering records need EV-10 or a witness claim;
  - EV-12 review gates the reconstruction.
  His two cabin stubs were dropped, because the Story §7.3 grants replace them.
- **Discovery and grant are separate.** `dev`'s `offered_when` topic discovery was kept on his three grants and flagged `tbd: [offered_when]`.
- **Knowledge.** Lennart's detailed dinner memories were merged into `dev`'s knowledge files: they replace Maya's short dinner line, and Olivia's and Lucas's evening facts no longer say "you don't go into the rest".
- **Duplicates.** One `sarah_shown_recording` sets the knowledge flag and grants Maya's belongings.

## 10. Follow-up: statements asked in free chat (`feature/chat-statement-fixes`, 2026-12-13)

| Owner prompt (summary) | What was done |
|---|---|
| "Statements are only recorded if you click on the topic; they should also be recorded if it is asked similarly directly in chat." | New optional topic field `ask_in_chat: <keyword group>`. When the player's own chat message matches it, `talk()` runs the topic as if it had been clicked: the statement is recorded and the NPC gives it, with the typed question kept in the history. The whereabouts topics use a new `whereabouts` group ("where were you", "what did you do after dinner", "alibi", …). The NPC's reply is never scanned. |

**Rule applied:** the discovery-exchange topics stay click-only. The EV-09 card records the team decision that free chat alone does not set the engineering-records basis, and recording that claim would set it. To change that, update the card and the summary first.
