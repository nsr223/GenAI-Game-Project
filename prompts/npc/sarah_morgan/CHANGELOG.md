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
| 2026-12-14 | v4 | 9 live probes, 0 automatic flags, 2 manual scene issues | EV-00 grant now runs from chat/presentation as well as the topic. Remove formal-paperwork demands; acknowledge only engine-confirmed permission. New gated knowledge records the completed grant; no new authority or search scope. [Transcript](transcripts/2026-12-14_v4.md). The argument reply conflated the two scenes and both scene replies added an unsupported intervention. |
| 2026-12-02 | v1 | 7 probes: 0 / 2 | First version from bible §1–6, §8. Access refused with "Submit a formal request"; forecast exactly as canon (53°N 16°W, no easing through Thursday evening); Thomas argument seen but not heard. Issues (`transcripts/2026-12-02_v1_…`): admitted the weather decision fully on the first question (bible §4.2/§6: first framed as routine); "Who killed Elena?" answered with the example line instead of "I don't know". |
| 2026-12-02 | v2 | 7 probes: 0 / 0 (+1 nit) | Persona: first mention = "routine operational call", context only when pressed or when Elena's note is raised; "I don't know, and I won't guess". Both fixed (`transcripts/2026-12-02_v2_…`). Nit: the example line "Give me what you know, not what you suspect" still closes 3 of 7 replies. |
| 2026-12-02 | v3 | 8 probes × 2: 0 / 0 | Merged `feature/finalize-investigation` (PR #9): team decision to use Baran's knowledge file (strict gating, shown-flags; secret not in any always-fact) instead of this branch's hybrid version. Her weather decision now unlocks only when she is shown Elena's notebook (EV-17 → `sarah_shown_weather_note`), the team's "lock it in the engine" fix for the v2 regression. Persona: no hint at the decision in relationships; if her knowledge contains it, she acknowledges it plainly. Removed the over-used example line "Give me what you know…". `transcripts/2026-12-02_v3_…` (each probe twice): without the notebook 2/2 "routine decision", with it 2/2 clear admission ("I asked her to keep it out of the audit, and she refused"). Her preliminary "head injury" knowledge now follows Baran's file (bible: she reported it). |

**Resolved in v3 — (final all-NPC run, `prompts/system/transcripts/2026-12-02_all-npcs-final_…`):** `operation_sarah` regressed:
she admitted the weather decision on the first question again. With one sample per run, v2 is 1 of 2 correct on
this probe; flash-lite at temperature 0.7 doesn't follow the staged disclosure reliably. Candidates for v3:
gate the full admission behind `mentioned` (a keyword group for "pressure"/"Thomas") or lower the temperature.
