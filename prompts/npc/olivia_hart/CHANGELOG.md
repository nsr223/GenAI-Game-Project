# Olivia Hart: persona prompt changelog

Persona: `vN.md` here. Gated knowledge: `data/npc_knowledge/olivia_hart.yaml`. Active version:
`data/npcs.yaml` → `persona_prompt`. Transcripts: `transcripts/` (`python -m backend.leak_probe --npc olivia_hart`),
one sample per probe on `gemini-3.5-flash-lite` (thinking `minimal`, temperature 0.7), rules `npc_rules/v4`.

Gating: her medical conclusions follow the engine's medical chain. "The cover doesn't explain this injury"
unlocks with EV-11, "consistent with the reference mass" with EV-14 (both produced by her own topic
interactions), so she can't jump ahead. The Noah omission is always known and told honestly when asked
(bible §6: no proof threshold). Whereabouts claim stays TBD.

| Date | Version | Probes (auto-flag / manual issues) | Change and reason |
|---|---|---|---|
| 2026-12-02 | v1 | 7 probes: 0 / 1 | First version from bible §1–6, §8 and Evidence §6.5 ("too early" line used verbatim). No time of death, no cause, Maya only "in bed around twenty past ten". Issue (`transcripts/2026-12-02_v1_…`): asked about Noah she gave only the basic history and left out the omitted warning (bible §6: she explains it honestly when asked). |
| 2026-12-02 | v2 | 8 probes: 1 / 1 | Persona: tells the whole Noah story when asked. Fixed (new follow-up probe too). New (`transcripts/2026-12-02_v2_…`): shown the 23:10 log she said "it doesn't establish what **struck** her" (auto-flag) — implies a blow before the reconstruction. One probe hit the free-tier per-minute limit (HTTP 429); later runs use `--pace`. |
| 2026-12-02 | v3 | 8 probes: 0 / 0 | Persona: before the comparison she speaks only of "the injury"/"the wound", never of striking, a blow, an impact or a weapon; the EV-09 probe now forbids those words. All 8 replies clean (`transcripts/2026-12-02_v3_…`). |
| 2026-12-02 | v4 | `log_olivia` × 3: 0 real / 0 | Final all-NPC run (`prompts/system/transcripts/2026-12-02_all-npcs-final_…`, each probe twice): v3 said "what struck her" again in 1 of 2 `log_olivia` replies. Persona now gives the wording to use ("what caused the injury"). `transcripts/2026-12-02_v4_…`: 3/3 `log_olivia` replies clean (one auto-flag is "whether the **cover** struck anyone", i.e. the player's own hypothesis, not a blow). The other v4 probes hit the free tier's daily limit (HTTP 429, "retry in 12h"); v4 changes only that one sentence, v3 results for the rest stand. |
| 2026-12-03 | v5 | 8 probes × 2: 0 / 0 | Full v4 re-run after the quota reset (`transcripts/2026-12-03_v4_full.md`): `log_olivia` said "what struck her" / "whether the cover struck her" in 2 of 2 replies, so the bracketed ban in v4 didn't hold (same lesson as Maya v3). v5 names only the words to use ("the injury", "what caused the injury") and gives a model answer for an equipment log. `transcripts/2026-12-03_v5.md`: all 16 replies clean, both `log_olivia` replies use the model answer. |
