# Prompt log: Baran's evidence cards and NPC knowledge (Pair A)

Coding agent: Claude Code (Claude Opus 5.5). Scope: EV-00–EV-09, EV-20, EV-21, EV-23, EV-24 and the knowledge files for Daniel, Thomas and Sarah.

## 0. Plan (2026-12-02)
- **Asked:** Draft my cards from the bibles and write the three knowledge files, after a read-only first pass (plan, inconsistencies, risks).
- **Approach:** EV-09 first (it unblocks Lennart's EV-11), then the Daniel thread, the M-17 records, Thomas, the optional threads, and finally the knowledge files.
- **Key decision:** Everything in one pass. Decide on the card whatever canon or common sense settles; at most 2 open questions per card, only for Maik/Diego. Knowledge files use only IDs that already exist in data/.
- **Why:** Settled cards plus one question list are faster to review than rounds of questions per card.

## 1. Cards
Per-card decisions: see the Decisions section on each card.

## 2. Knowledge files
Leak check: built each start-state prompt and searched it for locked terms (23:10, 22:35, Nereid, calibration, override, catch, plankton, pending), then met each gate and confirmed the gated fact appears; `pytest` 109 passed after each file.
- **daniel_reyes.yaml (v1):** 11 always; gated: `daniel_cycle_ran` (EV-09), `daniel_machine_excluded` (EV-11).
- **thomas_blake.yaml (v1):** 10 always; gated: `thomas_concedes_gap` (`thomas_motive_investigated`). His laptop work in Room B is left out on purpose: what he did on it is open (EV-04), and naming it invites invented details.
- **sarah_morgan.yaml (v1):** 12 always; gated: `sarah_weather_decision` (EV-17, interim), `sarah_maya_search_policy` (EV-18).

## 3. Pending facts
| NPC | Fact | Needs |
|---|---|---|
| Thomas | His side of pressuring Sarah's final sampling operation | Thomas §4 doesn't cover it (character-bible decision) |

## 4. Inconsistencies found (not fixed; not my files)
1. Data still uses 8 private `cabin_*` rooms; canon (World §3.6, Story §7.3) and the EV-17 card use Room A/B `personal_storage_<name>`.
2. `locations.yaml` `dry_lab` has no access rule, and there's no flag or interaction for Sarah's warning-based grant (Story §7.3).
3. Evidence §4.1 (EV-01/EV-03 "ordinary audit") conflicts with §8.1 (Sarah's grant).
4. `evidence.yaml` EV-18/EV-19 and the `ask_maya_whereabouts` claim are outdated: Maya is inside the wet lab and the alibi is fixed. *(Lennart)*
5. `evidence.yaml` EV-16/EV-17 placement is outdated; canon puts both in Room A personal storage. *(Lennart)*
6. `evidence.yaml` EV-10 `object_id` doesn't match the EV-10 card (`null`). *(Lennart)*
7. EV-17 card says Maya didn't know about the notebook "(canon)"; Story §12 lists it as open. *(Lennart)*
8. EV-12 card uses object `elena_workstation`, which isn't in `locations.yaml`. *(Lennart)*
9. `evidence.yaml` EV-11 summary doesn't match the EV-11 card's three-part comparison. *(Lennart)*
10. README question on Sarah's authorizations is partly answered by Story §7.3.
11. `engine-api.md` leak-probe command uses the Windows path `.venv/Scripts/python`.

## 5. Leak probes
Not run yet: there is no `.env` with an API key. Results and transcripts will be added here. This includes the v1.1/v1.2 facts from §6.

## 6. Cards into the game (2026-12-13, issue #38)
- **Asked:** Move EV-01–08, EV-21, EV-23 and EV-24 from the cards into `data/`, M-17 route first, with tests; then add the pending facts and gate them like the existing ones.
- **Approach:** Data and leads first, then tests, then knowledge. The tests for the gated facts were written before the facts and failed until they existed.
- **Knowledge:** `daniel_reyes` v1.2 (`daniel_worn_catch`, `daniel_c2_minimized`, `daniel_c2_admission`), `thomas_blake` v1.1 (`thomas_approval_record`, `thomas_pressure_message`, `thomas_argument_2110_full`), `sarah_morgan` v1.1 (weather decision now follows EV-21). All on shown-flags.
- **Daniel's C-2 admission:** First kept as a stub, because the request called its condition open. The EV-07 card had decided it (Q1), so after checking back it was written: `daniel_c2_admission` replaces `daniel_c2_minimized` once he has admitted it. The minimized fact doesn't say that he is hiding something, so the model can't hint at it.
- **Probes:** Five new ones in `backend/leak_probe.py` (`revisions_thomas`, `message_thomas`, `fault_daniel`, `c2_before_note_daniel`, `c2_daniel`); `operation_shown_sarah` now shows EV-21.
