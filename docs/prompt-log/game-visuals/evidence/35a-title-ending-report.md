# Title screen and illustrated endings

Three high-quality 2048 × 1152 Images Edits calls used the PIL composition guides and shared ink-and-wash swatch. All three paintings were accepted on the first pass. The API reported 9,132 image-input, 1,041 text-input, and 4,239 image-output tokens, for an estimated **$0.20543**. [OpenAI model pricing](https://developers.openai.com/api/docs/models/gpt-image-2.6-sunburst)

| Scene | Lossless master | Runtime WebP |
|---|---:|---:|
| Title storm | 2,729,792 bytes | 239,292 bytes |
| Ending dawn | 2,885,826 bytes | 251,668 bytes |
| Ending storm | 2,438,188 bytes | 121,114 bytes |

The runtime WebPs are 1600 × 900 at quality 85. The title appears when the browser creates a fresh case. Menu → Title screen reopens it from an existing case, and New investigation opens directly in Your cabin. The storm ending was verified with an engine-generated inconclusive save, which exercises the terminal failure route.

## Verification

- `uv run pytest -q` passed **182** tests with **44** optional Playwright skips.
- `uv run --with playwright pytest tests/test_frontend_stage.py tests/test_frontend_hud.py tests/test_frontend_accusation.py tests/test_frontend_journal_tabs.py -q` passed **71** tests on Chrome ANGLE Metal. The new browser tests verified zero stage rAF callbacks under the title, resumed rendering after dismissal, saved-case entry, both ending illustrations, and zero overflow at both viewport sizes.
- Chrome ANGLE Metal captured all four screenshots with zero console errors and zero external requests. A real Begin investigation click loaded the local title theme.
- Visual inspection covered the title at [1440 × 900](35a-title-1440.png) and [1280 × 720](35a-title-1280.png), and the [dawn](35a-ending-dawn-1440.png) and [storm](35a-ending-storm-1440.png) endings at 1440 × 900.
