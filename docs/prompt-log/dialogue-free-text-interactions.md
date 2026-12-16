# Free-text dialogue interactions

## EV-00 iteration

The user asked for NPC interactions to work without choosing a proposed topic. This branch starts with recounting Elena’s warning to Sarah or presenting it as evidence. Both invoke the existing grant and use Sarah’s approved reply. Persona v4 and shared rules v6 remove the invented paperwork step and let Sarah acknowledge confirmed permission. The match uses configured phrases from the player’s current message.

## Audit before expansion

Before the expansion, the content defined 30 topic interactions. Seven have a deterministic route from free text (six whereabouts statements and the EV-00 grant). The other 23 are listed below. A generated answer alone does not apply the corresponding topic effects. Evidence-presentation interactions are a separate route and still require the player to show the evidence.

| NPC | Topics without free-text routing |
| --- | --- |
| Sarah | Wet-lab inspection, engineering records, footage preservation, C-2 trial, discovery account, dinner |
| Olivia | Initial observations, apparatus/injury reconstruction, calibration object comparison, Noah Bennett, discovery account, dinner |
| Daniel | Apparatus records, C-2 trial, discovery account, dinner |
| Lucas | Share last night’s footage, dinner |
| Thomas | M-17 discrepancy, discovery account, dinner |
| Maya | Discovery account, dinner |

Discovery accounts need particular care. The current EV-09 decision intentionally requires recorded testimony to count toward the engineering-records basis. A typed request would need to record the same validated claim before it could count.

## Expanded routes and verification

All 30 runtime topics have a typed route. Nineteen journal leads derive from existing game state and were exercised in the topic-free playthrough. Of the 24 runtime evidence entries, one is in the initial journal, 16 come from inspecting objects, and seven come from conversation interactions. The playthrough discovered them all through typed requests, evidence presentation, navigation, inspection and review. It exercised the nine evidence-presentation interactions, recorded all 13 claims the runtime supports, and reached a substantiated accusation. Sarah and Daniel’s C-2 claims retain their existing provisional status and narration.

Whereabouts matching combines questions about the addressed NPC’s activity with a relevant time phrase. The player can attach evidence in the same turn. Existing presentation effects are processed first, so confronting Maya still requires an account already on record. Showing EV-00 to Sarah, EV-06 to Sarah, or EV-23 to Olivia can invoke the related conversation directly. Showing other evidence uses its existing presentation rules, where defined. Requests that require explicit discussion, a comparison or reviewed evidence retain those checks.

Fixed-statement diagnostics use two curated fragments from the expected statement. If an ordinary model reply contains both, the engine can log the topic ID at INFO for playtest review. No raw chat is logged by the diagnostic and no record or permission changes from the match. The recognizer does not make additional model calls.

EV-22 and EV-26 are design handoffs without runtime entries on this branch. The current Lucas and Sarah footage requests retain their provisional gates. The EV-14 card also describes a separate securing step that the current runtime does not implement. This pass exercises the existing EV-11 plus EV-13 comparison gate. Room travel, optional rooms with no implemented access route, and submitting the final accusation are outside the NPC topic audit.
