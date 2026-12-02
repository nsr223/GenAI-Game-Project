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
| EV-00 | Elena's warning | Baran | memory | game start | check M-17 records | ☐ |
| EV-01 | M-17 experiment index | Baran | | | | ☐ |
| EV-02 | M-17 raw measurements | Baran | | | | ☐ |
| EV-03 | Investor-facing M-17 summary | Baran | | | | ☐ |
| EV-04 | Revision / approval history | Baran | | | | ☐ |
| EV-05 | Thomas's pressure message | Baran | | | | ☐ |
| EV-06 | Elena's note on Daniel's incident | Baran | | | | ☐ |
| EV-07 | Follow-up testimony on C-2 | Baran | | | | ☐ |
| EV-08 | Unresolved apparatus fault | Baran | | | | ☐ |
| EV-09 | 23:10 automated cycle log | Baran | | | | ☐ |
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
| EV-20 | Dinner argument testimony | Baran | | | | ☐ |
| EV-21 | Sarah's operational decision | Baran | | | | ☐ |
| EV-22 | Lucas's unauthorized recording | Lennart | document | EV-17, Maya misdirection | EV-18 | draft |
| EV-23 | Elena's Noah incident lead | Baran | | | | ☐ |
| EV-24 | Olivia's account of Noah | Baran | | | | ☐ |
| EV-26 | Discovery and cover exchange | Lennart | | | | ☐ |

EV-25 has been retired (Evidence §4).

## Open questions for Maik / Diego
- [x] Maya's false alibi: fixed in Maik v3/v5.
- [ ] What makes Sarah authorize the wet lab, cabins, footage preservation and the medical comparison?
- [ ] Are Thomas's laptop edits his clue (EV-04)?
- [ ] World: the wet-lab floor is a studded rubber anti-slip mat; there are blood drops at the calibration bench; Elena's goggles are on her dry-lab desk (EV-12).
- [ ] Story §6.2: Maya moved Elena about 2 m from the calibration bench to the apparatus (EV-12).
- [ ] Who grants `medical_comparison_authorized` (EV-11)?
- [ ] `rules.yaml`: Maya's confession epilogue after a successful accusation (EV-19); new leads for EV-10, EV-11 and EV-13.
- [ ] Engine data: Room A/B storage instead of private cabins. Is the migration (Maik v3 "follow-up") still to come?
- [ ] EV-10 Q2: does Olivia share her observations freely, or because Sarah tells the crew to cooperate with the auditor?
- [ ] EV-10: new lead "Find out exactly what the apparatus did" in `rules.yaml` (Pair B's file). OK to add?
