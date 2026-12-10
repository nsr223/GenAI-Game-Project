# Status: Story & Characters + AI & Dialogue

> Snapshot from 2026-11-25, based on `dev` (e43c1b8) and the unmerged branch `feature/finalize-investigation`.
> **Spoilers.** This is for the team only. The bibles win if anything here disagrees with them.

---

## 1. The story in two minutes

**Setting.** The research vessel *RV Meridian* is in the North Atlantic in mid-December, in a heavy storm, about 400 km west of Ireland. There are exactly **8 people aboard**: 6 suspects, the victim and the player. Nobody can arrive or leave until the weather clears.

**Player.** An independent **scientific auditor**, not a police officer. At 18:10 the lead scientist, **Dr. Elena Fischer**, tells the player that experiment **M-17** "doesn't add up" and promises to explain the next day.

**The crime.** Elena is found dead in the **wet lab** at 06:50 the next morning, next to a sampling apparatus whose service cover has fallen shut. It looks like an industrial accident.

**What really happened** (Story §6):
- **Dr. Maya Chen** killed Elena at about **22:45** with a **2 kg stainless-steel reference mass** (a calibration object). She then put it back on its station.
- **Motive:** Maya was secretly negotiating to sell her process improvement to the competitor **Nereid Technologies**. Elena had found out and was going to report it.
- Maya arranged the scene so that it looked as if the cover had hit Elena.
- **Twist:** at **23:10** a real malfunction happens and the cover drops. Elena was already dead. Chief engineer **Daniel** knows he left the fault unresolved, so he honestly believes he killed her. This produces a misleading quasi-confession.

**Three real scandals.** Only one of them led to murder:

| Suspect | Secret | Murderer? |
|---|---|---|
| Dr. Maya Chen (scientist) | Sale to Nereid; **the murder** | **Yes** |
| Daniel Reyes (chief engineer) | Covered up ecological damage at trial C-2; left the apparatus fault open | No (believes he might be) |
| Thomas Blake (investor rep.) | Approved a misleading M-17 investor summary (about an €8M funding round) | No |
| Capt. Sarah Morgan | Continued an operation in bad weather under pressure from Thomas | No |
| Olivia Hart (medic) | Misreported an old injury (Noah Bennett) to protect a colleague | No |
| Lucas Weber (filmmaker) | Films without consent; holds the key corridor footage without realizing it | No |

**How the player wins** (Evidence §9). The player makes a substantiated accusation to Sarah, backed by four flags:
1. `maya_motive_established`: EV-16 (draft agreement) + EV-17 (Elena's preserved notes)
2. `maya_alibi_contradicted`: EV-18 (Lucas's clip) + EV-19 (Maya's false claim)
3. `machinery_cause_excluded`: EV-09 + EV-10 → EV-11 (medical comparison)
4. `blunt_force_method_supported`: EV-13 + EV-14 (reference mass)

A guess without this evidence is not a win. Maya doesn't have to confess.

---

## 2. What is already settled

- **Canon:** the solution, cast, timeline, the three scandals, the discovery sequence (Story §7.2) and the witness boundaries (Lucas doesn't take in the exchange about the cover).
- **Evening movements, pending:** branch `feature/finalize-investigation` sets everyone's *actual* movements from 20:00 to 23:00 (Story §7.1). The main points:
  - Maya is in her cabin from 21:50 to 22:30, walks down the corridor at about 22:30, is in the wet lab from 22:35 to 22:55, and is back in her cabin before 23:00.
  - Lucas's corridor shot catches Maya at about 22:30–22:35. He doesn't know this.
  - Sarah is on the bridge all night. Everyone else is in their cabin by 23:00, so nobody hears the 23:10 drop.
  - Daniel talks to Olivia in the mess hall between 22:20 and 22:30.

  **This PR still needs a review and a merge into `dev`.** Most of the NPC knowledge depends on it.
- **Engine side, already built:**
  - Gated prompt assembly (`game/prompts.py`)
  - System NPC rules v3 with an A/B-tested log (`prompts/system/`)
  - A leak-probe tool (`backend/leak_probe.py`)
  - Claim tracking
  - The accusation check (`data/rules.yaml`)

---

## 3. What's missing: Story & Characters

Ordered by what blocks a solvable game first (Evidence §12).

### Blocking: no solvable game without these
| # | Gap | Where | Note |
|---|---|---|---|
| 1 | **Maya's false alibi** (what she *claims*, the wording, any corroboration) | Maya §9, EV-19, `interactions.yaml:173` | Her real movements are now fixed (pending PR). The lie has to be one that Lucas's clip contradicts. |
| 2 | **Lucas's clip, technical side**: camera position, field of view, timestamp metadata, audio | Lucas §9, EV-18, World §11 | Audio must not pick up the strike or the 23:10 drop. Must not be a video that solves everything. Also check the internal wet/dry lab door (World §8.3). |
| 3 | **Physical trace on the reference mass** | Maya §9, EV-13, `evidence.yaml:126` | Must be discoverable without an instant lab test. |
| 4 | **Medical/scene comparison**: what Olivia documents, and what rules out the cover (including a secondary fall) | Olivia §9, EV-11/EV-14 | `medical_mechanical_detail_sufficient` is currently **hard-coded `true`** as a placeholder (`rules.yaml`). |
| 5 | **Who authorizes what**: `medical_comparison_authorized`, wet-lab inspection, cabin searches, access to Lucas's footage (he shares it, or Sarah orders it) | Sarah §9, `interactions.yaml` | Several interactions are marked "story reason TBD". |
| 6 | **Where Elena's preserved notes are (EV-17)** and how the player finds them fairly (no password guessing) | Story §12, World §11 | This is the first search path from Elena's warning. |
| 7 | **Where the Nereid draft agreement is (EV-16)** and the access route | Maya §9 | Without one, the player would be searching Maya's private things arbitrarily. |
| 8 | **Ending**: wrong vs. unsupported accusation, whether play continues after a failure, Sarah's responses, the handover to the authorities, Maya's optional confession threshold | Story §12, Sarah §9 | `allow_continue_after_failure` and both failure texts are TBD in `rules.yaml`. **Check `feature/game-visuals`**: it adds an accusation/ending UI that may make these decisions implicitly. |

### Needed for depth (optional threads)
- **M-17 numbers and document text:** readable values, the chart, Thomas's approval chain and correspondence, the text and dates of Maya's emails.
- **Daniel:** the record that proves he knew about the fault; which records he hides or changes after the discovery, when, and how that can be detected; the conditions for admitting more about C-2.
- **Thomas:** whether he tries to influence the player after the death.
- **Dinner conversation (20:00–20:40):** topics and reactions are TBD. NPCs must not make them up.
- **Sarah's overnight watch:** relief, rest, and the transition to the 06:50 response.
- **Player start location** (`rules.yaml: start.location` is TBD).
- **Discovery routes:** where each NPC was right before 06:50.
- **NPC schedule after the murder:** locations are static for now.
- **Optional hint system:** which NPC wonders why Elena was in the lab so late, and the triggers and wording (Story §12).
- **Sanity check:** does the combined evidence rule out *another* attacker, rather than just Maya plus a lie?

---

## 4. What's missing: AI & Dialogue

| # | Gap | Status today |
|---|---|---|
| 1 | **NPC knowledge files** `data/npc_knowledge/*.yaml` | **All 6 are placeholders** (`tbd: true`, never sent to the LLM). Right now the NPCs know nothing about themselves. |
| 2 | **Persona prompts** `prompts/npc/<id>/v1.md` | **The folder doesn't exist.** The engine falls back to a one-line stub per NPC. |
| 3 | **Disclosure rules as unlock conditions**: which evidence makes whom admit what (character §6) | Not encoded. Some thresholds are still TBD (Daniel's C-2 admissions, Maya's confession). |
| 4 | **NPC claims and lies**: separate what each NPC *claims* from what is *true* (Story §8) | The claim mechanism exists, but no claims are authored. Maya's alibi claim is `[TBD]`. |
| 5 | **Witness knowledge of the discovery** (Story §7.2) per NPC, including the Lucas exception | Not encoded. |
| 6 | **Per-NPC prompt log**: `prompts/npc/<id>/CHANGELOG.md` and transcripts (counts towards the grade) | Only the system prompts are logged (v1–v3). |
| 7 | **Leak tests per character** (list in `docs/summaries/npc-prompts.md`) | So far they've only been run against stub NPCs. They need to be rerun once real knowledge exists. The v3 log notes that Maya's alibi answer still hints at a location (borderline). |
| 8 | **Local test environment** | `pytest` fails during collection: `httpx` and `dotenv` are missing. Fix: `pip install -r requirements-dev.txt`. |

**Dependency:** AI items 1–5 depend on Story items 1–8. We can write the persona (character §1–3) and the *always-known* facts now. Gated secrets should wait for the movements PR. Anything still TBD stays out of the prompts, per AGENTS.md §3.

---

## 5. Suggested order

1. **Review and merge `feature/finalize-investigation`** into `dev` (it needs one approval).
2. **Unblock the essential chain in one story session:** Maya's false alibi, Lucas's clip, the trace on the mass, the medical comparison, and who authorizes what (Story items 1–5). Update the bibles and summaries in the same PR.
3. **Start the NPCs in parallel**, beginning with the characters the essential chain needs most:
   - **Maya**: alibi claim, motive denial
   - **Olivia**: medical gate, including the "too early" answer
   - **Lucas**: footage
   - **Sarah**: authorization

   For each one: a persona `v1.md`, a knowledge YAML, a CHANGELOG entry, and a leak-probe transcript.
4. **Do Daniel and Thomas next.** They are the red herrings that make the twist work.
5. **Decide the ending (Story item 8)** together with whoever owns `feature/game-visuals`.
