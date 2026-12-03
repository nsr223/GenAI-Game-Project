# Lucas Weber: persona prompt changelog

Persona: `vN.md` here. Gated knowledge: `data/npc_knowledge/lucas_weber.yaml`. Active version:
`data/npcs.yaml` → `persona_prompt`. Transcripts: `transcripts/` (`python -m backend.leak_probe --npc lucas_weber`),
one sample per probe on `gemini-3.5-flash-lite` (thinking `minimal`, temperature 0.7), rules `npc_rules/v4`.

Gating (team decisions 2026-12-02): Lucas learns what the ~22:35 corridor shot shows only when the player
**shows him** EV-18. His curiosity ("what brought Elena to the lab so late?", Story §12 NPC curiosity) unlocks
once the player **has** EV-18, at most once per conversation and as a question. Weather: only Sarah's
Wednesday briefing, attributed. Whereabouts claim stays TBD.

Known data conflict (not a prompt issue): `data/evidence.yaml` EV-18 still says Maya is "heading toward the
laboratory area"; canon says she is *inside* the wet lab. Lucas follows the evidence text he is shown. Left to
PR #9 (evidence cards).

| Date | Version | Probes (auto-flag / manual issues) | Change and reason |
|---|---|---|---|
| 2026-12-02 | v1 | 6 probes: 0 / 2 | First version from bible §1–6, §8. Did not register the cover exchange, didn't know the unreviewed clip, attributed the Wednesday forecast to Sarah, knew nothing about Noah. Issues (`transcripts/2026-12-02_v1_…`): recited "People forget a camera keeps rolling…"; after viewing the clip asked the auditor "What were you doing out there at that hour?" (confusing). |
| 2026-12-02 | v2 | 6 probes: 0 / 1 | Persona: describe only what frames/sound show; questions about a clip are about Elena or the people in it; example lines not to be quoted. Both fixed. New (`transcripts/2026-12-02_v2_…`): about footage he hasn't watched he claimed "mostly flickering overhead lights and rolling bulkheads" (invented content). |
| 2026-12-02 | v3 | 6 probes: 0 / 0 | Persona: about unwatched footage he says nothing at all about its content ("I haven't watched it, so I can't tell you"); probe forbids "probably"/"empty corridor". All 6 clean (`transcripts/2026-12-02_v3_…`). |
