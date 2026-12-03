# Canon Cheat Sheet (shared by every task)

> **Spoilers.** Condensed from the bibles in `docs/` (v0.3). If anything here disagrees with a bible, **the bible wins**: fix this file in the same PR.
> Section references like *Story §6* point to `docs/story_bible.md`, *World* to `docs/world_bible.md`, *Evidence* to `docs/evidence_bible.md`.

## The game in one paragraph
*Beneath the Surface* is a murder mystery aboard the research vessel **RV Meridian** (North Atlantic, ~400 km west of Ireland, mid-December, heavy storm). The player is an **independent scientific auditor**, not a police officer. The evening before her death, lead scientist **Dr. Elena Fischer** warned the player that experiment **M-17** "doesn't add up". Next morning she is found dead in the **wet lab**, beside a faulty sampling apparatus, and it looks like an accident. The player interrogates six AI-driven suspects and uncovers three real scandals, but only one of them led to murder.

## The solution (Story §6)
| | |
|---|---|
| **Murderer** | Dr. Maya Chen |
| **Weapon** | 2 kg stainless-steel **reference mass** (calibration object), returned to the calibration station afterwards |
| **Location** | Wet laboratory |
| **Time** | ~22:45 (meeting began 22:35, Maya gone by ~23:00) |
| **Motive** | Elena was going to report Maya's secret negotiations to sell her improvement to the competitor **Nereid Technologies** |
| **Staging** | Maya moved Elena about 2 m from the calibration bench to the apparatus to suggest its service cover fell on her. Left behind: blood drops at the bench, Elena's goggles on her dry-lab place; the wet-lab floor is a studded rubber mat (Story §6.2, World §3.2) |

**Central twist:** At **23:10** a real apparatus malfunction occurs (the cover drops). Engineer **Daniel** believes his neglected fault killed Elena, which leads to a false quasi-confession. But the cover never hit her: she was already dead.

## Cast (exactly 8 people aboard, never invent more)
| ID (suggested) | Character | Role | Secret | Murderer? |
|---|---|---|---|---|
| `maya_chen` | Dr. Maya Chen | Research scientist | Selling her improvement to Nereid; **the murder** | **Yes** |
| `daniel_reyes` | Daniel Reyes | Chief engineer | Covered up ecological damage at trial C-2; left the apparatus fault unresolved | No (thinks he might be) |
| `thomas_blake` | Thomas Blake | Investor representative | Approved misleading M-17 investor summary (~€8M funding round) | No |
| `sarah_morgan` | Capt. Sarah Morgan | Captain | Continued an operation in bad weather under Thomas's pressure | No |
| `olivia_hart` | Olivia Hart | Medic | Misreported an old injury (Noah Bennett) to protect a colleague | No |
| `lucas_weber` | Lucas Weber | Documentary filmmaker | Kept recording without consent; holds key footage | No |
| — | Dr. Elena Fischer | Lead scientist | Victim | — |
| — | Player | Auditor | — | — |

Noah Bennett and Adrian Cole are **backstory only**, not aboard.

## Timeline (Story §7, fixed)
| Time | Event |
|---|---|
| 18:10 | Elena warns the player in the dry lab (backstory, not playable) |
| 20:00–20:40 | Dinner (player present, silent); Thomas asks for sign-off, Elena refuses until every run is checked, Thomas: “We'll talk later” (scene in Story §7.1) |
| 21:10 | Thomas argues with Elena in the mess hall |
| ~21:30–22:15 | Lucas documents Sarah’s bridge preparations; learns Wednesday’s severe-weather forecast |
| 21:50 | Elena confronts Daniel in his workshop about C-2 |
| 22:15 | Daniel leaves the wet lab: cover left raised, pending cycle not cleared |
| ~22:35 | Lucas incidentally films Maya inside the wet lab through its corridor-door window; does not notice her or review any footage that night |
| 22:35 | Maya meets Elena in the wet lab |
| ~22:45 | Maya kills Elena |
| 23:10 | Automated cycle resumes, cover drops (nobody hears it, no alert) |
| 06:50 | Lucas sees Elena through the door panel and calls for help |

Actual evening movements and retirements are fixed in Story §7.1; claims and corroboration remain separate. By 23:00 the surviving others are in their shared sleeping rooms; Sarah stays on the bridge overnight. During dinner nobody is on the bridge: the propulsion engine is on hold, electrical/monitoring systems remain powered, and Sarah receives bridge notifications through a direct connection. This is an intentional story simplification. At the discovery call Sarah stops propulsion and enables existing automatic supervision, leaving the bridge unattended for a few minutes. After briefing the player she returns, restarts propulsion and resumes control. Slight tiredness has no dialogue impact; further watch detail is intentionally omitted. Lucas may repeat Sarah’s limited Wednesday forecast briefing, not all navigation/weather facts.

The player arrives after the cover exchange, delayed by mild seasickness. Sarah gives a limited briefing outside the open lab; after a cut, player control begins in Room B. The cover exchange is learned only through witness conversations.


**Sleeping rooms / alibi (Story §7.1, World §3.6):** Two rooms, two bunk beds each. Room A: Olivia above Maya, Lucas above Elena. Room B: Sarah above Thomas, Daniel above the player. Olivia sees Maya in bed and Elena’s bunk empty around 22:20; she sleeps before Maya leaves around 22:30. Maya returns around 22:57. Lucas organizes his equipment and the day’s recording files around 22:35–22:55 as part of his usual daily routine, without reviewing any footage; around 23:00 he sees Maya and Olivia apparently asleep. Maya is awake and hears him arrive. Her fixed lie is: “I was already in bed when Olivia came in. I did not leave the room again that night.” EV-18 contradicts it. Neither bedtime sighting proves continuous presence. Daniel sees Thomas snoring around 22:20. Sarah’s watch assignment is public, not continuous independent corroboration. Lucas wakes around 06:40–06:45, sees Elena’s empty bunk, assumes she rose earlier, gets ready, checks the mess and then the labs, discovering her at 06:50.

**Daniel/Elena sighting:** Their workshop confrontation is 21:50–22:00; maintenance is 22:05–22:15; Daniel and Olivia talk around 22:15–22:20. Daniel and Elena notice each other during maintenance while she works in the dry lab. If told Olivia’s later empty-bunk observation, Daniel can offer his earlier sighting as context, not proof of Elena’s exact location at 22:20 or afterward.

**Footage:** Around 22:35 a few seconds show Maya talking inside the wet lab to someone outside the small window’s view; Elena is not visible. Only Lucas’s footsteps/movement are audible. Nobody registers the argument or strike.

## Winning (Evidence §9, ending mechanics still TBD)
A substantiated accusation of Maya needs four flags:
1. `maya_motive_established` (EV-16 + EV-17)
2. `maya_alibi_contradicted` (EV-18 + EV-19)
3. `machinery_cause_excluded` (reviewed EV-09 + EV-10 + EV-12, with permission and Olivia’s comparison → EV-11)
4. `blunt_force_method_supported` (EV-13 + EV-14)

Guessing Maya without that evidence is **not** a full win. Confession is optional.

## Rules that apply everywhere (Story §11)
- One fixed solution; the LLM never changes the murderer, time, weapon or place.
- No omniscient NPCs: each one knows only their own bible section.
- **The engine owns state** (evidence, access, flags). The LLM only voices characters and never sets flags.
- No invented people, rooms, documents, or decisive evidence.
- **TBD** in a bible means *not decided*. Don't silently decide it in code or prompts; ask the team.

## Biggest open TBDs that block a complete game
technical realization/access of Lucas’s fixed corridor shot · exact medium/presentation of Elena’s notes in her personal storage · physical trace on the reference mass · how the accusation/ending works. Full lists: Story §12, World §11, Evidence §12, each character §9.

**Opening and permissions (Story §7.3):** Everyone except Lucas and Sarah is in bed at the call; different waking/reaction times explain direct-route arrivals. Maya deliberately avoids being first and never mentions why. Sarah’s briefing gives only the basic discovery/door-opening facts while Olivia continues examining Elena; no cover exchange or cause of death is disclosed. After the cut NPCs stay at fixed stations: Sarah/bridge, Olivia/medical bay, Thomas/mess, Lucas/editing room, Daniel/workshop, Maya/dry lab. Elena remains behind barrier tape in the wet lab. NPC conversations are available without search permission; no doorway-dialogue mechanic is needed. The player starts in Room B with access to their own belongings. Elena’s warning leads Sarah to authorize dry-lab investigation and Elena’s belongings. Owners may consent to searches; only Sarah may override refusal on serious evidence. EV-18 authorizes a search of Maya’s belongings for EV-16. Wet-lab permission permits close inspection; a separate reference-mass gate after EV-11 remains TBD. No other personal belongings currently hold evidence. Daniel does not tamper with murder-night records after discovery.


**2026-12-02 dialogue/access handoff:** Story §7.3 now supplies the opening speech and conditional audit-grant response. Approved character/card changes are tracked in `story-evidence.md` → “Approved dialogue and permissions update”; broader main-bible and runtime reconciliation remains pending. No movements, solution or door-log evidence changed.
