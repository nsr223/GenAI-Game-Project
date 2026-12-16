# Runtime art (placeholders)

The player UI loads rooms from `scenes.json` → `<room>.image` and portraits from
`/static/art/characters/<npc_id>.webp`. A missing file falls back to the drawn bulkhead or silhouette.

Everything here is **placeholder art** copied or cut from `prompts/assets/` (the versioned prompt log).
Looks are PROPOSED, not canon. Replace a file with the approved version when it exists, keeping the file name.

| File | Source | Notes |
|---|---|---|
| `rooms/bridge.webp` | `prompts/assets/rooms/bridge/v2.webp` | Production render; review says too dark, bridge too large |
| `rooms/mess_hall.webp` | `prompts/assets/rooms/mess_hall/v2.webp` | Production render; hotspots in `scenes.json` are placed on it |
| `rooms/wet_lab.webp`, `dry_lab`, `medical_bay`, `crew_quarters`, `editing_room`, `engineering_workshop` | Cells of `prompts/assets/concepts/rooms/v2.webp` | Square concept thumbnails (~385 px), cropped to 16:9 by CSS; hotspots auto-placed |
| `characters/sarah_morgan.webp`, `thomas_blake.webp` | `prompts/assets/characters/<id>/v1.webp` | Transparent production sprites; differ from the concept sheet looks |
| `characters/maya_chen.webp`, `daniel_reyes`, `olivia_hart`, `lucas_weber` | Figures of `prompts/assets/concepts/people/v2.webp` | Paper background removed automatically |
| `brand/logo.svg` (+ `favicon-32.png`, `apple-touch-icon.png`) | Hand-drawn SVG, PNGs rendered from it | Porthole with a sounding line below the waterline; favicon and title-screen logo |

Shared sleeping rooms (World §3.6) replaced the eight cabins:
- **Room B** (`static/rooms/sleeping_room_b/`, the start room) shows the former player-cabin painting as a
  **flat** placeholder. Its bunk bed matches bunk 2 (Daniel above the player) and the desk; bunk 1
  (Sarah above Thomas) is out of frame, so their berths and belongings sit in a row along the floor in
  `scenes.json`. The old 3D bundle (`rooms.json` entry, `albedo.webp`, `depth.png`, `scene.json`) was
  removed because it had no hotspots for the new objects; it is in git history under
  `frontend/static/rooms/cabin_player/`. Erik's later 3D rebuilds of `cabin_player` and `cabin_elena` (dev, PRs
  #25–28) were removed in the prototype merge for the same reason and are in history too. Rebuild Room B (and
  Room A) in 3D with two bunk beds each.
- **Crew quarters** art still shows eight cabin doors; only the left and right foreground doors are mapped
  (Room B and Room A).
- No art yet: Room A.
