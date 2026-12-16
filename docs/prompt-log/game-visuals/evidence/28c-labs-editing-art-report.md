# Task 28C repaint review

Use **Wet Lab v2, Dry Lab v3, Editing Room v2** for Stage 2. The [comparison sheet](28c-art-compare.png) includes both Dry Lab versions.

Four high-quality `gpt-image-2.6-sunburst` edits used the 40 mm pinhole guides and technique swatch. Estimated cost **$0.233** from 11,968 image input, 2,327 text input and 4,192 image output tokens. One Dry Lab retry strengthened the desk light pools and removed the corridor sconce. [OpenAI model pricing](https://developers.openai.com/api/docs/models/gpt-image-2.6-sunburst)

The rooms share the references’ thin ink contours, broken washes and riveted hardware. The Wet Lab’s bench projects in front of the cabinet and its green pools are subtler than the Mess Hall’s amber. Dry Lab v3 has stronger warm/cool contrast than v2 and a clear aisle beside its receding desk. Editing Room has the deepest indigo shadows and a tight lamp pool comparable to Medical Bay’s. All 9/6/4 runtime objects are identifiable, including both labs’ inset corridor panels. The reference mass sits amid ordinary tools. No visible canon or spoiler violations.

## Stage 2 coordinates

2048×960 source pixels, origin top-left. Quads run clockwise from top-left, inside painted edges. Porthole radii follow the glazing, with outer rim values for reference.

| Master | Fixture centers and portholes | Animation coordinates |
|---|---|---|
| Wet Lab v2 | Work lamp `[998,308]`. Porthole `[1131,181]`, `radius_px=63` (outer 89). | Left tank `[[381,492],[496,492],[496,562],[381,562]]`. Right tank `[[547,491],[654,490],[654,562],[547,562]]`. Pump LED `[1177,483]`. Status screen `[[652,306],[771,305],[771,385],[652,385]]`. |
| Dry Lab v3 | Desk lamp `[1548,319]`. Porthole `[742,203]`, `radius_px=66` (outer 92). | Analysis left `[[372,357],[550,357],[550,463],[372,466]]`. Analysis right `[[579,356],[755,356],[755,461],[579,463]]`. Shared `[[1485,374],[1623,374],[1621,480],[1484,474]]`. |
| Editing Room v2 | Desk lamp `[459,287]`. | Laptop `[[333,388],[497,386],[516,511],[351,523]]`. Dock LED `[1281,506]`. |

Dry Lab v2 archive fixtures `[1577,365]` (task) and `[1886,317]` (corridor). Porthole `[740,189]`, `radius_px=69` (outer 93). Analysis left `[[349,351],[535,351],[535,463],[349,464]]`. Analysis right `[[572,350],[754,350],[753,462],[572,462]]`. Shared `[[1598,384],[1733,384],[1730,500],[1594,488]]`.
