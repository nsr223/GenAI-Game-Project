# Task 35B · Journal evidence plates

Six high-quality `gpt-image-2.6-sunburst` edits used a PIL composition guide and the shared style swatch. EV-18 also used Maya’s canon portrait. All six first passes were selected. The estimated API cost was **$0.370** from 1,505 text input, 14,400 image input, and 8,232 image output tokens. [OpenAI model pricing](https://developers.openai.com/api/docs/models/gpt-image-2.6-sunburst)

| Evidence | Lossless WebP (1536 × 1024) | Runtime WebP (600 × 400) |
|---|---:|---:|
| EV-09 | 2,072,348 B | 52,254 B |
| EV-11 | 1,833,190 B | 29,580 B |
| EV-13 / EV-14 | 1,936,390 B | 36,698 B |
| EV-16 | 2,172,724 B | 58,106 B |
| EV-17 | 2,077,504 B | 47,138 B |
| EV-18 | 1,934,290 B | 37,550 B |

The shared Journal renderer uses the same local registry in the detail view and Compare. EV-00 keeps its taped portrait. EV-13 and EV-14 share the calibration plate with distinct captions. Missing images hide their cards and leave the entry text available.

## Visual checks

- Reviewed all six plates on the contact sheet. EV-09 has one retry spike. EV-11 shows a cover arc and a compact circular profile without anatomy or gore. EV-13 shows clean calibration equipment in neutral light. EV-16 and EV-17 use schematic lines, plots, and blank rules. EV-18 shows Maya alone in profile through the closed lab door’s square panel. The art contains no letters, pseudo-writing, or timestamps. [Contact sheet](35b-evidence-plates-sheet.png)
- Captured and inspected the 1440 × 900 spreads in live Chrome using the ANGLE Metal renderer on Apple M1 Pro. The frames, tape, captions, and both Compare pages fit horizontally. The book’s existing vertical page scrolling keeps the lower fields and controls reachable. [EV-18 Journal detail](35b-journal-ev18-1440.png) · [EV-13 and EV-11 Compare spread](35b-compare-ev13-ev11-1440.png)

## Tests

- `uv run pytest tests/test_evidence_plates.py tests/test_frontend_journal.py -q` passed 7 tests and skipped 2 optional browser cases.
- `uv run --with playwright pytest tests/test_evidence_plates.py tests/test_frontend_journal_tabs.py -q` passed all 5 tests. The browser cases loaded all seven mappings and checked detail and Compare for horizontal overflow, console errors, and external requests at 1440 × 900 and 1280 × 720.
- `uv run --with playwright pytest tests/test_frontend_hud.py -q -k 'phase3 or journal or compare'` passed 6 selected tests, including the EV-00 portrait check.

## Open canon issue

EV-18 follows the fixed corridor-window scene in the task and canon summary. The Journal prose from `data/evidence.yaml` still describes Maya heading toward the lab and retains provisional timing and clip wording. EV-16 and EV-17 illustrate the requested folder and notebook while their exact in-world storage and media remain TBD.

The evidence files here are local because the checkout’s Git exclude file covers `/course/`. Review the EV-18 player-facing wording against canon in a separate narrative change, then include the local verification artifacts wherever the course submission collects them.
