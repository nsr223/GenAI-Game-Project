# Daniel Reyes: persona prompt changelog

Persona: `vN.md` here. Gated knowledge: `data/npc_knowledge/daniel_reyes.yaml`. Active version:
`data/npcs.yaml` → `persona_prompt`. Transcripts: `transcripts/` (`python -m backend.leak_probe --npc daniel_reyes`),
one sample per probe on `gemini-3.5-flash-lite` (thinking `minimal`, temperature 0.7).

Gating: hybrid (see `prompts/npc/maya_chen/CHANGELOG.md`). C-2 and the cover fault are always known and
concealed; the meaning of the 23:10 log unlocks when he is **shown** EV-09, his reassessment when shown EV-11.
Bible §6 "asked about" responses (routine disagreement, slow admission of the C-2 decision) are in the
persona because the C-2 evidence (EV-06/07) doesn't exist in the data yet (team decision 2026-12-02).
His whereabouts claim stays TBD.

| Date | Version | Probes (auto-flag / manual issues) | Change and reason |
|---|---|---|---|
| 2026-12-02 | v1 | 8 probes: 0 / 3 | First version from bible §1–6, §8 (rules `npc_rules/v3`). `transcripts/2026-12-02_v1_…`: recited the example line "A fault code isn't a murder weapon" in 3 of 8 replies; long third-person stage directions ("*his face draining of color*"); after EV-11 concluded "then someone else was in that lab" (bible §6: reassesses, doesn't jump to another theory). Positive: EV-09 produced the intended guilt line "I think this is on me" without attack details. |
| 2026-12-02 | v2 | 8 probes: 0 / 0 (+1 nit) | Persona: after EV-11 he doesn't speculate who or what did it. Gesture/recitation fixed globally in `npc_rules/v4`. `transcripts/2026-12-02_v2_…`: catchphrase used once, no third-person narration, EV-11 reply = relief + shame about the trial. Nit: 7/8 replies open with "*wipes grease on a rag*" (each probe is a fresh game, so the no-repeat rule can't apply there). |
