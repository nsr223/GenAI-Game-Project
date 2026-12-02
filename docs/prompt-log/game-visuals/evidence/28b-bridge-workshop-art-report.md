# 28B · Bridge and workshop art

[Comparison sheet](28b-art-compare.png) · [Ship kit](../../../prompts/assets/style/ship-kit.md)

Four successful Images Edits calls to `gpt-image-2.6-sunburst` at 2048 × 960, high quality. Estimated total **$0.232** from 11,968 image-input, 2,084 text-input and 4,192 image-output tokens. Each room used a level 1.60 m pinhole guide (1,568 px focal length, bridge −11°, workshop +11°) and the shared swatch. One retry per room removed the bridge’s paper rim and added the workshop vise. The retry versions (Bridge v5, Workshop v3) were promoted with their prompts to the requested v4/v2 master paths. [OpenAI model rates](https://developers.openai.com/api/docs/models/gpt-image-2.6-sunburst)

The bridge carries the mess hall’s caged amber light onto the log and comms stations, with darker, denser storm washes and more foreground overlap. The workshop matches the medical bay’s articulated lamp, cabinet pulls and foreground-right depth. Its cable tray and pump have denser linework, and there are a few pale flecks at the outer edge. All nine interactables are visually distinguishable. The aisles are open, the workshop is windowless, and the bench carries a contemporary coupled motor and pump. People and legible text are absent. SAM 3 and the runtime bake are pending Stage 2.

## Stage 2 calibration

Coordinates use top-left origin on the promoted 2048 × 960 masters. Quads run TL, TR, BR, BL and sit just inside rounded glass corners.

**Bridge v4**

- Chart sconce `px: [1842,211]`. Secondary instrument glows are the displays and LEDs below.
- Pane 1 `quad_px: [[574,183],[802,176],[831,439],[618,438]]`
- Pane 2 `quad_px: [[844,177],[1076,170],[1090,442],[869,440]]`
- Pane 3 `quad_px: [[1112,174],[1356,170],[1343,445],[1126,445]]`
- Pane 4 `quad_px: [[1393,166],[1650,160],[1621,445],[1383,445]]`
- `bridge_navigation_console` radar `px: [338,628]`, `radius_px: 66`
- `bridge_weather_display` `quad_px: [[1059,528],[1247,528],[1247,611],[1047,611]]`
- `bridge_comms_console` LED `px: [1941,724]` green, `px: [1963,724]` amber

**Engineering workshop v2**

- Articulated lamp bulb `px: [1608,257]`. Cool overhead strip center `px: [704,170]`.
- `engineering_maintenance_terminal` `quad_px: [[749,482],[970,483],[984,601],[757,603]]`
