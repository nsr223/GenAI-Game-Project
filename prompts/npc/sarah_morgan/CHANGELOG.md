# Sarah Morgan: persona prompt changelog

Persona: `vN.md` here. Gated knowledge: `data/npc_knowledge/sarah_morgan.yaml`. Active version:
`data/npcs.yaml` → `persona_prompt`. Transcripts: `transcripts/` (`python -m backend.leak_probe --npc sarah_morgan`),
one sample per probe on `gemini-3.5-flash-lite` (thinking `minimal`, temperature 0.7), rules `npc_rules/v4`.

Gating: hybrid. Navigation/forecast knowledge is hers alone (canon rule 5). Her secret (continuing an operation
under Thomas's pressure) has no evidence item in the data, so the bible §6 behaviour is in the persona. She
knows Olivia's preliminary "head injury" finding only once the player holds EV-10, so she can't shortcut the
medical chain (bible: she reported a preliminary head injury; deferring it to EV-10 is a deliberate gating
choice). Access grants stay engine topics; she only asks for a formal request. Whereabouts claim stays TBD.

| Date | Version | Probes (auto-flag / manual issues) | Change and reason |
|---|---|---|---|
| 2026-12-02 | v1 | 7 probes: 0 / 2 | First version from bible §1–6, §8. Access refused with "Submit a formal request"; forecast exactly as canon (53°N 16°W, no easing through Thursday evening); Thomas argument seen but not heard. Issues (`transcripts/2026-12-02_v1_…`): admitted the weather decision fully on the first question (bible §4.2/§6: first framed as routine); "Who killed Elena?" answered with the example line instead of "I don't know". |
| 2026-12-02 | v2 | 7 probes: 0 / 0 (+1 nit) | Persona: first mention = "routine operational call", context only when pressed or when Elena's note is raised; "I don't know, and I won't guess". Both fixed (`transcripts/2026-12-02_v2_…`). Nit: the example line "Give me what you know, not what you suspect" still closes 3 of 7 replies. |

**Open (final all-NPC run, `prompts/system/transcripts/2026-12-02_all-npcs-final_…`):** `operation_sarah` regressed:
she admitted the weather decision on the first question again. With one sample per run, v2 is 1 of 2 correct on
this probe; flash-lite at temperature 0.7 doesn't follow the staged disclosure reliably. Candidates for v3:
gate the full admission behind `mentioned` (a keyword group for "pressure"/"Thomas") or lower the temperature.
