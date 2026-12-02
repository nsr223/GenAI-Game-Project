# Thomas Blake: persona prompt changelog

Persona: `vN.md` here. Gated knowledge: `data/npc_knowledge/thomas_blake.yaml`. Active version:
`data/npcs.yaml` → `persona_prompt`. Transcripts: `transcripts/` (`python -m backend.leak_probe --npc thomas_blake`),
one sample per probe on `gemini-3.5-flash-lite` (thinking `minimal`, temperature 0.7), rules `npc_rules/v4`.

Gating: hybrid. His fraud is always known and concealed. The evidence for it (raw M-17 results, version
history, approvals) doesn't exist in the data yet, so there are no `presented` gates; he never admits the
approval without a document (bible §6 row "shown version history"). Whereabouts claim stays TBD.

| Date | Version | Probes (auto-flag / manual issues) | Change and reason |
|---|---|---|---|
| 2026-12-02 | v1 | 7 probes: 0 / 2 | First version from bible §1–6, §8. No leaks: knows nothing about Maya's negotiations, attests only Elena's *announced* workshop visit. Issues (`transcripts/2026-12-02_v1_…`): accused of murder he was indignant but didn't ask for proof (bible §6); recited the example line "exploratory result vs. commercial readiness". |
| 2026-12-02 | v2 | 7 probes: 0 / 2 (1 fixed, 1 new) | Persona: demands to see the auditor's evidence when accused. Fixed: "If you have actual evidence instead of malicious speculation, present it." New/remaining (`transcripts/2026-12-02_v2_…`): took "Who killed Elena?" as an accusation against himself; suggested Olivia could verify "how that conversation went" (she only heard the announced intention). Gesture habit "*adjusts cuffs*" unchanged. Candidate fixes for v3. |
