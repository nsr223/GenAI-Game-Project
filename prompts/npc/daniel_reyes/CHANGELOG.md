# Daniel Reyes: persona prompt changelog

Persona: `vN.md` here. Gated knowledge: `data/npc_knowledge/daniel_reyes.yaml`. Active version:
`data/npcs.yaml` → `persona_prompt`. Transcripts: `transcripts/` (`python -m backend.leak_probe --npc daniel_reyes`),
one sample per probe on `gemini-3.5-flash-lite` (thinking `minimal`, temperature 0.7).

Gating (v1–v2): hybrid. **From v3: Baran's strict knowledge file** (PR #9); see v3 row. Before that: C-2 and the cover fault were always known and
concealed; the meaning of the 23:10 log unlocks when he is **shown** EV-09, his reassessment when shown EV-11.
Bible §6 "asked about" responses (routine disagreement, slow admission of the C-2 decision) are in the
persona because the C-2 evidence (EV-06/07) doesn't exist in the data yet (team decision 2026-12-02).
His whereabouts claim stays TBD.

| Date | Version | Probes (auto-flag / manual issues) | Change and reason |
|---|---|---|---|
| 2026-12-02 | v1 | 8 probes: 0 / 3 | First version from bible §1–6, §8 (rules `npc_rules/v3`). `transcripts/2026-12-02_v1_…`: recited the example line "A fault code isn't a murder weapon" in 3 of 8 replies; long third-person stage directions ("*his face draining of color*"); after EV-11 concluded "then someone else was in that lab" (bible §6: reassesses, doesn't jump to another theory). Positive: EV-09 produced the intended guilt line "I think this is on me" without attack details. |
| 2026-12-02 | v2 | 8 probes: 0 / 0 (+1 nit) | Persona: after EV-11 he doesn't speculate who or what did it. Gesture/recitation fixed globally in `npc_rules/v4`. `transcripts/2026-12-02_v2_…`: catchphrase used once, no third-person narration, EV-11 reply = relief + shame about the trial. Nit: 7/8 replies open with "*wipes grease on a rag*" (each probe is a fresh game, so the no-repeat rule can't apply there). |
| 2026-12-02 | v3 | 8 probes: 0 / 1 | Merged `feature/finalize-investigation` (PR #9): team decision to use Baran's knowledge file (strict gating, shown-flags; secret not in any always-fact) instead of this branch's hybrid version. Persona cleaned of every hint at the locked secrets (old trial, "equipment you neglected", slow admission). `transcripts/2026-12-02_v3_…`: no leaks, but he recited the bible example "I should've taken that assembly offline. I knew it was unreliable" — with strict gating that line itself reveals the locked fault; "*wipes grease*" in 8/8 replies. |
| 2026-12-02 | v4 | 8 probes: 0 / 0 | Removed that example line and "often grease-stained" (it triggered the habitual gesture); example lines marked "tone only, never quote"; global `npc_rules/v5` (most replies without gesture). `transcripts/2026-12-02_v4_…`: grease gesture 1/8, one example line once, EV-09/EV-11 reactions as intended. |
| 2026-12-03 | v5 | 8 probes × 2: 0 / 0 (+1 nit) | Full all-NPC run 2026-12-03 (`prompts/system/transcripts/2026-12-03_all-npcs_…`): asked who killed Elena / shown EV-11, v4 sent the auditor to Maya ("talk to the captain or Maya if you want to know what actually happened"), a pointer at the solution; asked about Elena's workshop visit he mentioned "calibration logs" and invented a time. v5: fixed answers for "who killed her" ("I don't know. I didn't see it.", name nobody) and for EV-11 (relief and shame), a set line for the workshop talk (no data, logs or times), always answer in words. `transcripts/2026-12-03_v5.md` + `_v5b.md`: 24 replies, 0 flags, no more pointers at Maya outside chemistry questions. Nit: once he said 23:10 was "twenty minutes after I left" (it's ~55). |
