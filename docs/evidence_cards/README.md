# Evidence cards (drafts)

One file per evidence item: `EV-xx.md`. These are **drafts for team discussion**. Once a card is agreed, it is copied into `docs/evidence_bible.md` §4 and `data/evidence.yaml`. The bible wins if the two disagree.

Never decide a TBD silently. Put it under *Open questions* on the card, and add it to the list at the bottom of this file if Maik or Diego have to answer it.

## Template

```markdown
# EV-xx: <short name>

| | |
|---|---|
| **Kind** | physical scene · document/record · recording · testimony · expert finding · contradiction |
| **Owner** | Lennart / Baran |
| **Status** | fixed · proposed · TBD (per Evidence §4) |
| **Needed for** | motive · opportunity · method · not the machine · optional thread |

| Question | Answer |
|---|---|
| What is it? | |
| Where is it? | room + object (or: which NPC, which topic) |
| How does the player learn it exists? (lead in) | |
| Why is the auditor allowed to see it? | |
| Who reacts, and how? | |
| What does it prove? | |
| What doesn't it prove? | |
| What does it point to next? (lead out) | |

**Engine mapping:** acquisition (inspect / interaction / start) · access condition · prerequisites · NPC facts it unlocks
**Sources:** Story §… · Evidence §… · characters/<name>.md §…
**Open questions:** …
```

## Index and lead check
| EV | Name | Owner | Kind | Lead in | Lead out | Card |
|---|---|---|---|---|---|---|
| EV-00 | Elena's warning | Baran | memory | game start (Room B) | tell Sarah (dry lab + Elena's belongings), EV-01, EV-17 | draft |
| EV-01 | M-17 experiment index | Baran | record | EV-00, lead `check_m17_records` | EV-02, EV-03 | draft |
| EV-02 | M-17 raw measurements | Baran | record | EV-01, EV-00 | EV-03 (compare), EV-17 → EV-15 | draft |
| EV-03 | Investor-facing M-17 summary | Baran | document | EV-01, EV-00 | EV-04, EV-05, confront Thomas | draft |
| EV-04 | Revision / approval history | Baran | record | EV-03 (who changed it?) | EV-05, confront Thomas, his evening | draft |
| EV-05 | Thomas's pressure message | Baran | document | EV-04, EV-03 | confront Thomas, his night (Room B), back to apparatus / EV-17 | draft |
| EV-06 | Elena's note on Daniel's incident | Baran | document (notebook entry) | EV-17; Olivia/Thomas: Elena went to Daniel about "an old report" | EV-07 (ask Daniel, ask Sarah) | draft |
| EV-07 | Follow-up testimony on C-2 | Baran | testimony | EV-06, Olivia/Thomas | Daniel's fear of exposure → EV-08/09 | draft |
| EV-08 | Unresolved apparatus fault | Baran | record (fault entry) | EV-09, Daniel's "cover was up", maintenance reputation, EV-12 | confront Daniel, EV-12/EV-11 | draft |
| EV-09 | 23:10 automated cycle log | Baran | record (machine log) | EV-10 lead, Daniel's "cover was up" (witnesses), EV-12 | confront Daniel → EV-08, EV-11 via Olivia | draft |
| EV-10 | Preliminary medical observations | Lennart | expert finding | discovery witnesses, Daniel | EV-09, EV-12 → EV-11 | ✅ decided |
| EV-11 | Medical–technical reconstruction | Lennart | expert finding | EV-10 + EV-09 + EV-12, journal lead | EV-13 (Olivia: "compact, heavy, rounded") | draft |
| EV-12 | Apparatus scene inspection | Lennart | physical scene | Sarah briefing, Daniel "cover was up", EV-10 | EV-11, calibration bench | draft |
| EV-13 | Calibration-object discrepancy | Lennart | physical scene | Olivia hint after EV-11, blood drops (EV-12) | Sarah secures mass → EV-14 | draft |
| EV-14 | Injury / weapon correspondence | Lennart | expert finding | journal lead after EV-13 | EV-18/19, accusation | draft |
| EV-15 | Scientific revision history | Lennart | document | EV-17 note "see Maya Chen's tests" | EV-16/17 | draft |
| EV-16 | Competitor transfer proposal | Lennart | document | EV-17, EV-15 | accusation, confront Maya | draft |
| EV-17 | Elena's preserved notes | Lennart | document | EV-00 ("explain tomorrow") | EV-15, 16, 06, 21, 22, 23 | draft |
| EV-18 | Corridor recording | Lennart | recording | EV-22, Maya misdirection | EV-19, EV-16 (search) | draft |
| EV-19 | Maya's contradictory statement | Lennart | contradiction | ask Maya where she was | second version vs EV-11/14 | draft |
| EV-20 | Dinner argument testimony | Baran | testimony (free chat) | ask anyone about last night | Thomas (21:10, seen by Lucas/Sarah), EV-02/03 | draft |
| EV-21 | Sarah's operational decision | Baran | document (notebook entry) + testimony | EV-17 | Thomas (pressure pattern), closes Sarah's thread | draft |
| EV-22 | Lucas's unauthorized recording | Lennart | document | EV-17, Maya misdirection | EV-18 | draft |
| EV-23 | Elena's Noah incident lead | Baran | document (notebook entry) | EV-17 | Olivia → EV-24 | draft |
| EV-24 | Olivia's account of Noah | Baran | testimony | EV-23, others point to Olivia | closes Noah thread, back to EV-17 | draft |
| EV-26 | Discovery and cover exchange | Lennart | | | | ☐ |

EV-25 has been retired (Evidence §4).

## Open questions for Maik / Diego
- [x] Maya's false alibi: fixed in Maik v3/v5.
- [ ] What makes Sarah authorize the wet lab, cabins, footage preservation and the medical comparison?
- [ ] EV-04: who made the individual edits to the M-17 summary, and are they connected to Thomas's laptop work in Room B around 22:10–22:15 (Story §7.1)?
- [ ] World: the wet-lab floor is a studded rubber anti-slip mat; there are blood drops at the calibration bench; Elena's goggles are on her dry-lab desk (EV-12).
- [ ] Story §6.2: Maya moved Elena about 2 m from the calibration bench to the apparatus (EV-12).
- [ ] Who grants `medical_comparison_authorized` (EV-11)?
- [ ] `rules.yaml`: Maya's confession epilogue after a successful accusation (EV-19); new leads for EV-10, EV-11 and EV-13.
- [ ] Engine data: Room A/B storage instead of private cabins. Is the migration (Maik v3 "follow-up") still to come?
- [ ] EV-10 Q2: does Olivia share her observations freely, or because Sarah tells the crew to cooperate with the auditor?
- [ ] EV-10: new lead "Find out exactly what the apparatus did" in `rules.yaml` (Pair B's file). OK to add?
- [ ] EV-09/EV-08: what makes Sarah (or Daniel) let the auditor read the engineering maintenance records?
- [ ] EV-08: what on the record proves that Daniel himself knew about the cover fault (e.g. his name on the entry, a deferral note), and is there any earlier-symptoms history?
- [ ] EV-07: under what conditions does Daniel move from minimizing C-2 to admitting the override and the omitted harm (Daniel §9)?
- [ ] EV-01: are the M-17 dry-lab records behind Sarah's warning-based grant (Story §7.3, Evidence §8.1) or open under ordinary audit permissions (Evidence §4.1 EV-01/EV-03)? Our cards assume the grant.
- [ ] EV-02: which readable M-17 values and observation periods do the raw data and the investor summary show (Story §12)?
- [ ] EV-05: does the player need an explicit moment that clears Thomas for the murder window? Nothing proves he stayed in bed after Daniel saw him at ~22:20.
- [ ] EV-20: what else was said at dinner (topics, wording, reactions), and what does each person remember (Story §12)?
