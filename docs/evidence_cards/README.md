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
| EV-01 | M-17 experiment index | Baran | record | EV-00, lead `check_m17_records` | EV-02, EV-03 | in game |
| EV-02 | M-17 raw measurements | Baran | record | EV-01, EV-00 | EV-03 (compare), EV-17 → EV-15 | in game |
| EV-03 | Investor-facing M-17 summary | Baran | document | EV-01, EV-00 | EV-04, EV-05, confront Thomas | in game |
| EV-04 | Revision / approval history | Baran | record | EV-03 (who changed it?) | EV-05, confront Thomas, his evening | in game |
| EV-05 | Thomas's pressure message | Baran | document | EV-04, EV-03 | confront Thomas, his night (Room B), back to apparatus / EV-17 | in game |
| EV-06 | Elena's note on Daniel's incident | Baran | document (notebook entry) | EV-17; Olivia/Thomas: Elena went to Daniel about "an old report" | EV-07 (ask Daniel, ask Sarah) | in game |
| EV-07 | Follow-up testimony on C-2 | Baran | testimony | EV-06, Olivia/Thomas | Daniel's fear of exposure → EV-08/09 | in game |
| EV-08 | Unresolved apparatus fault | Baran | record (fault entry) | EV-09, Daniel's "cover was up", maintenance reputation, EV-12 | confront Daniel, EV-12/EV-11 | in game |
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
| EV-20 | Dinner argument testimony | Baran | testimony (journal, topic button) | ask anyone about dinner | Thomas (21:10, seen by Lucas/Sarah), EV-02/03 | drafted, team check |
| EV-21 | Sarah's operational decision | Baran | document (notebook entry) + testimony | EV-17 | Thomas (pressure pattern), closes Sarah's thread | in game |
| EV-22 | Lucas's unauthorized recording | Lennart | document | EV-17, Maya misdirection | EV-18 | draft |
| EV-23 | Elena's Noah incident lead | Baran | document (notebook entry) | EV-17 | Olivia → EV-24 | in game |
| EV-24 | Olivia's account of Noah | Baran | testimony | EV-23, others point to Olivia | closes Noah thread, back to EV-17 | in game |
| EV-26 | Discovery and cover exchange | Lennart | | | | ☐ |

EV-25 has been retired (Evidence §4).

## Decided (team, 2026-12-02)
- [x] Maya's false alibi: fixed in Maik v3/v5.
- [x] Approved engineering-record policy (Sarah §8): EV-10 or attributed testimony about Daniel’s cover concern supports Daniel sharing records or Sarah authorizing if he refuses. Both runtime requests now check that basis; no mandatory refusal step is introduced.
- [x] Approved medical-comparison policy (Sarah §8): included in Sarah’s wet-lab grant after EV-10 and explanation of Olivia’s need for scene details; no separate permission request. Implemented by the wet-lab request; the separate comparison-permission topic is removed.
- [x] Dry-lab records (EV-01–05): behind Sarah's warning-based grant (Story §7.3). Evidence §4.1 to be aligned.
- [x] Scene details (EV-12): rubber mat, blood drops at the calibration bench, goggles at Elena's place on the dry-lab shared workstation, Maya moved Elena about 2 m. Now in World §3.2/§3.3 and Story §6.2.
- [x] EV-04: Thomas made all edits weeks ago; his 22:10 laptop work is unrelated.
- [x] EV-05: Thomas gets no alibi for the murder window; none is needed.
- [x] EV-07: Daniel admits C-2 only when shown EV-06 after being confronted with EV-08 or EV-09.
- [x] EV-08: the entry names him (`Reported by: D. Reyes`, `deferred to port (D.R.)`); no earlier symptoms.
- [x] NPCs learn from evidence only when it is shown to them (shown-flags in `interactions.yaml`). Evidence that only gates access or derived flags works by possession.
- [x] Diego has left. Pair A now owns `rules.yaml`, `interactions.yaml` and the data migration too.

## Still open
**To draft (Claude), then the team checks:**
- [ ] EV-02/03: M-17 values and investor text. A draft is on the cards.
- [x] EV-20: the full dinner scene, one memory per person, for Story §7.1 and all six knowledge files (#21; team check pending).
- [ ] EV-26 card (discovery and cover exchange).
- [ ] EV-17: exact wording of Elena's Nereid entry (draft on the card).

**Additional approved decisions (remaining bible/content integration pending):**
- [x] Wet-lab inspection: after EV-10, explain Olivia’s need for scene details to Sarah; no moving the body or operating the apparatus. See Sarah §8 for engineering, footage, reference-mass and audit-record scope.
- [x] EV-10 Q2: Olivia shares preliminary observations when asked, without prior permission.

**To decide:**
- [ ] Did Maya know that Elena kept a notebook at all (Story §12)? She doesn't know its contents or location.

**To build:**
- [ ] Data: Room A/B storage instead of private cabins, the start position in Room B, Elena's and Maya's belongings grants, footage preservation requiring EV-22. **Separate PR after this one.**
- [ ] `evidence.yaml`: transfer all agreed cards (EV-00–24), incl. the stale EV-10/11/13/16/17/18/19 entries Baran listed. EV-12 collection/review and replacement of the scene-detail placeholder are implemented.
- [x] Shown-flag presentations for EV-04, EV-05, EV-06, EV-08 and EV-21; Daniel's, Thomas's and Sarah's facts are gated on them (#38).
- [ ] `rules.yaml`: leads for EV-10 ("Find out exactly what the apparatus did"), EV-11 and EV-13; `reference_mass_lead`; Maya's confession epilogue (EV-19).
- [ ] Knowledge files for Olivia, Lucas and Maya (incl. Baran's handoffs: dinner refusal, Noah).
