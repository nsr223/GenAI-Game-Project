# Mess Hall painting fit

| Check | Result |
|---|---|
| Outline mean at 2048 × 960 | All four fixtures below 12 px |
| Overlay review | Opened both overlays. Residuals below |
| Painted centres at 1440 × 900 | 12/12 real inspection clicks at left, centre and right drift. coordinates in the local evidence |
| Guide fallback | Physically removed the painting and verified the target layout and all three guide assets. Medical Bay assets and target layouts match their original hashes |
| Reproducibility | Identical fit and table component JSON on two runs, about 1.7 s each |
| Regression suite | 177 passed. Projections agree within 1e-9 px. Clean browser consoles. Test processes exited |

| Fixture | Target px | Fitted px |
|---|---:|---:|
| Table | 33.07 | 4.14 |
| Galley counter | 45.40 | 4.58 |
| Noticeboard | 34.77 | 1.37 |
| Coffee cabinet | 24.70 | 2.64 |

Means sample comparable visible outlines every ~3 px and measure to the nearest corresponding edge detected in coarse search windows. The table baseline uses target dimensions with the initial top and pedestal proportions. The guide fallback uses the original solid box.

## Fitted values and changes from target

Dimensions are metres and angles are degrees. Parentheses show changes. Values are rounded here. Fit: `frontend/static/rooms/mess_hall/fit.json`.

| Component | Position or aim | Size |
|---|---|---|
| Camera | x 2.741 (+.141), y −.335 (+.015), z 1.642 (−.008), yaw −1.834 (−1.834), pitch 7.282 (−2.968) | |
| Room | | w 5.155 (−.045), d 6.174 (−1.426), h 2.500 (.000) |
| Table | x 1.756 (−.074), y 2.802 (−.638) | w 1.675 (+.105), d 2.086 (+1.006), h 1.108 (+.228) |
| Galley | x .320 (−.400), y 4.579 (+.529) | w 1.018 (+.088), d 1.595 (+.125), h 1.176 (+.096) |
| Board | x 1.839 (−.031), y 6.174 (−1.426), z 1.698 (+.068) | w 1.350 (−.110), h .723 (+.173) |
| Coffee | x 3.997 (+.237), y 4.513 (+.773) | w .786 (+.096), d 1.064 (+.304), h 1.293 (+.053) |

## Visual review

Cyan follows the tabletop and pedestals, magenta the galley, lime the board and orange the coffee cabinet. Measured misses above 20 px are the tabletop front (29.7), back and left (33.7 each), and galley lower right (26.5). The mask also shows the apron protruding at both ends, the galley rear edge drifting right below the table and both counters’ rear top corners sitting low. Countertop appliances, rails and mugs remain part of the painting. [Mask overlay](../img/16-mess-hall-fit-overlay.webp)

The centred game screenshot shows four markers on their fixtures. Thomas’s pin floats below the board, and the crop trims the cabinets’ outer edges. [Game screenshot](../img/16-mess-hall-game.webp)

Reproduce the fit with `uv run python -m tools.fit_room mess_hall prompts/assets/rooms/mess_hall/v4-sunburst-2.webp`. After updating assets, export the painted maps from `/static/rooms/export.html?export=mess_hall`.
