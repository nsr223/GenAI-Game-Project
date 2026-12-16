# Eye-level room stage

The Mess Hall passed all image-centre checks. The original Medical Bay geometry prevents it from meeting the all-fixture and floor checks at the requested lens.

## Checks

Chrome 158 on macOS, with fake dialogue. Browser checks ran at 1440 × 900 and 390 × 844.

| Check | Observed |
|---|---|
| Doorway perspective | Both cameras were level at 1.65 m. The 48.5° view and 20% wider image give a 56.79° export. Straight ahead projected to (1024, 480) in both rooms. Crew Quarters kept its flat image. The stage and scene code contain no room IDs. |
| Object actions | 30 image-centre clicks and 18 labelled bottom-control clicks each sent exactly one matching Inspect request. Neither viewport overflowed horizontally. |
| Navigation and people | All four bottom corridor controls reached Main corridor. Olivia and Thomas appeared as round pins at their projected anchors. An in-view corridor exit in a temporary layout also navigated correctly. |
| PNGs | Six 2048 × 960 exports. Depth spans 0–255. At Mess Hall floor x=1485, depth rose from 20 at y=914 to 56 at y=953. The mask has four Mess Hall IDs and two Medical Bay IDs. |
| Motion | In the Mess Hall, the table edge shifted 163 screen pixels left to right and the noticeboard edge 154. Reduced-motion scenes were pixel-identical 700 ms apart with zero animation callbacks. Real background tabs had zero callbacks over one second. |
| Fallbacks | Chrome with WebGL disabled showed both flat rooms and accepted inspection at both sizes. A forced renderer exception and GPU context loss restored the Medical Bay image and five controls. A temporary WebP was selected automatically when served. |
| Runtime | 172 tests passed in 70.86 s. Browser checks recorded zero console warnings or errors. Test servers and browsers closed. |

Cells run left, centre, right. **I** is a mask-centre click. **B** is a bottom-control click. Click coordinates are in the local evidence.

| Fixture | 1440 × 900 | 390 × 844 |
|---|---|---|
| Examination station | B / I / I | B / I / I |
| Records terminal | B / B / B | B / B / B |
| Supply cabinet | I / B / B | I / B / B |
| Report desk | B / B / B | B / B / B |
| Mess table | I / I / I | I / I / I |
| Galley counter | I / I / I | I / I / I |
| Noticeboard | I / I / I | I / I / I |
| Coffee station | I / I / I | I / I / I |

## Image review

- **Medical Bay.** The guide shows a broad back wall and thin cabinet and bed slices. Its depth grades from a white near cabinet to a black far corner. The ID mask contains only those slices. The centred screenshot is largely blank wall, and the bed marker sits at the lower right. [Guide](../img/15-medical-bay-guide.webp)
- **Mess Hall.** Four boxes read separately in the guide, with the floor visible in a narrow strip and the foreground bases cropped. Depth distinguishes the lighter table and near ceiling from the black back wall. The noticeboard is coplanar with the wall, so it appears in the IDs and guide while sharing wall depth. The screenshot shows four markers and a separate corridor strip. [Screenshot](../img/15-mess-hall.webp)

The frame reaches the floor only beyond 6.51 m forward. The Medical Bay’s farthest corner is about 4.28 m away. A level view past the doorway cannot reach the desk top either. Two tested headings left the visibility shortfall. Further progress requires a wider view or approval to revise the bay layout and camera placement.

Changed `frontend/static/{stage.js,scene.js,scene.css,iso/,rooms/}`, `tests/test_frontend_iso_stage.py`. Export via `/static/rooms/export.html?export=<room_id>`. Physical touch, other browsers, screen-reader speech and commissioned art remain untested.
