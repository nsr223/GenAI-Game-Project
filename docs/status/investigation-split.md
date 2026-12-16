# Pair A plan: evidence + NPC knowledge (Lennart, Baran)

**Base:** `feature/finalize-investigation`. Story §7.1 there holds the actual evening movements and is the new truth.
**Other pair:** Maik + Diego, on alibis and blockers. Maik is finishing Maya's false alibi now.
**Team rules for evidence:** six kinds of evidence, three ways to find it, three ways to use it. Statements are recorded by the engine, never by the AI.

## Decisions (2026-11-25)
- **Lennart** takes **Maya + medical** (the essential chain).
- **Baran** takes **Thomas, Daniel + records**.
- **Cards** are separate draft files in `docs/evidence_cards/EV-xx.md`, using the template in that folder's README. Once a card is agreed, it goes into `evidence_bible.md` §4 and `data/evidence.yaml`. **The bible wins** if the two disagree.
- **Claude drafts the cards** from the bibles and marks every gap as a question. You two decide.
- **NPC knowledge** is written **per character**, as soon as all of that character's cards are done. Then run the leak test straight away.

## Split
| | Lennart: Maya + medical | Baran: Thomas, Daniel, records |
|---|---|---|
| Evidence | EV-10, 11, 12, 13, 14 (medical/scene) · EV-15, 16, 17 (motive) · EV-18, 19, 22 (footage/alibi) · EV-26 (discovery) | EV-00 to 05 (M-17 / Thomas) · EV-06 to 09 (Daniel / fault / 23:10 log) · EV-20, 21, 23, 24 (optional threads) |
| NPC knowledge | `olivia_hart`, `lucas_weber`, `maya_chen` | `thomas_blake`, `daniel_reyes`, `sarah_morgan` |

## Order

### Lennart (start with whatever nobody else is blocking)
1. **Medical chain:** EV-10 → EV-12 → EV-13 → EV-14 → EV-11. Needs EV-09 from Baran, so he does that one first.
2. → Write and leak-test **Olivia's** knowledge file.
3. **Motive:** EV-17 (Elena's notes) → EV-16 (Nereid agreement) → EV-15.
4. **Footage:** EV-22 (Lucas's filming) → EV-18 (the clip; its story content is already in §7.1) → EV-26.
5. → Write and leak-test **Lucas's** knowledge file.
6. **EV-19** comes last. It needs Maik's alibi.
7. → Write and leak-test **Maya's** knowledge file.

### Baran
1. **EV-09** (the 23:10 log) first, because Lennart needs it. Then EV-08 → EV-06 → EV-07.
2. → Write and leak-test **Daniel's** knowledge file.
3. **M-17 / Thomas:** EV-00 → EV-01 → EV-02 → EV-03 → EV-04 → EV-05, plus EV-20.
4. → Write and leak-test **Thomas's** knowledge file.
5. **Optional threads:** EV-21, EV-23, EV-24.
6. → Write and leak-test **Sarah's** knowledge file. Her authorizations come from Maik/Diego.

### Together, at the end
1. **Lead check:** every card has a lead in and a lead out, so the player is never stuck. Fill in the index table in `docs/evidence_cards/README.md`.
2. **Test playthrough:** a short story from start to accusation, using only the cards. Walk through it with Maik and Diego.
3. **Transfer:** agreed cards go into `evidence_bible.md` §4 and `data/evidence.yaml`, and the summaries are updated in the same PR.

## Waiting on Maik / Diego
Collect these in `docs/evidence_cards/README.md` → *Open questions*, and bring them to the next sync.
- Maya's false alibi (claim text). Needed for EV-19.
- What makes Sarah authorize the wet lab, cabins, footage preservation and the medical comparison.
- Whether Thomas's laptop edits are his clue (EV-04).

## Git
```bash
git fetch
git switch -c feature/investigation-evidence origin/feature/finalize-investigation
```
- Both of you work on this branch.
- Each card is its own file, so you won't edit the same lines.
- Commit small and often, and `git pull --rebase` before every push.
- At each sync, open a PR into `feature/finalize-investigation`. Maik or Diego reviews it.
