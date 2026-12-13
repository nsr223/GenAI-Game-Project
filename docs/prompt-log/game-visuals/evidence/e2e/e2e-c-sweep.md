# E2E C · Room and hotspot sweep

## Findings

- **Major — Dry Lab’s internal-door inspect marker can fall outside the viewport.** In WebGL at 1440 × 900, enter the Dry Lab as an authorized player, inspect the objects in the table through the viewing panel, then try the internal-door inspect marker at the left edge. Its centre measured x = −1.6 px, so there was no in-viewport centre to click. At 1280 × 720 the marker was clipped, but its centre click showed the correct caption. The exit to the Wet Lab worked when authorized. [1440 room](img/e2e-c-dry_lab-1440.webp) · [1280 room](img/e2e-c-dry_lab-1280.webp)
- **Minor — Two WebGL controls have labels but no visible marker.** In the Wet Lab, inspect through the main corridor door and continue to the viewing panel. In the Dry Lab, seed the secured Wet Lab state, enter the Dry Lab, and find the locked Wet Lab exit. The sweep and a repeat measured zero-width, zero-height marker elements at both sizes. Clicking the labeled pill instead showed the expected text in each case. Both had working markers in the 2D sweep. [Wet Lab](img/e2e-c-wet_lab-1440.webp) · [Dry Lab](img/e2e-c-dry_lab-1440.webp)
- **Minor — Other WebGL inspect markers clip at the side edges.** In the Wet Lab, inspect the main corridor door at either size and the internal door at 1280 × 720. In the Dry Lab inspect the corridor viewing panel at either size. At 1280 × 720 inspect Daniel’s and the player’s berths in Room B. Inspect Lucas’s and Elena’s berths in Room A at either size. Their measured marker centres remained clickable and opened the expected text. [Wet Lab](img/e2e-c-wet_lab-1280.webp) · [Dry Lab](img/e2e-c-dry_lab-1280.webp) · [Room B](img/e2e-c-sleeping_room_b-1280.webp) · [Room A](img/e2e-c-sleeping_room_a-1280.webp)

## Coverage

Chromium via Playwright against the local frontend on port 7862. Tested 17 YAML locations, including 14 authored scenes and three non-MVP locations with generic layouts. The browser loaded signed saves patterned on the HUD fixture to position the player and exercise gates. Room A used seeded storage grants, Engine Room used a seeded escort, and the Aft Working Deck entrance was tested both during the storm and with fair weather. The sweep used pointer clicks at rendered marker centres. Two supplemental checks clicked the labeled pill when its marker had no dimensions. No NPC dialogue was opened.

The WebGL runs used normal motion at 1440 × 900 and reduced motion at 1280 × 720. Both 2D runs used reduced motion and Chromium’s `--disable-webgl`. All 14 authored scenes rendered with canvases in WebGL and decoded room images in 2D. Engine Room, Equipment Storage and Aft Working Deck displayed generic layouts with exits. No browser console warnings/errors, uncaught exceptions, failed non-aborted requests or missing images were recorded. Successful observation captions had one animation in the normal-motion run and zero in all reduced-motion runs.

Every observed inspect description matched the YAML after whitespace normalization. Observed additions were evidence and topic notifications or gated hints. No inspect caption disclosed the solution. Locked captions matched their YAML reasons where shown. The Wet Lab gate also surfaced a Sarah topic notification. All authorized exits reached their YAML destinations. The Aft Working Deck exit’s open state was confirmed in a separate pass in all four configurations. The table records marker-centre results.

## Results

`off-screen` means any part of the marker box extended beyond the viewport. Counts include 91 checks in each main pass and one extra open Aft Working Deck check per configuration. Room links are baseline WebGL screenshots in WebP, one per room and viewport. The screenshot precedes the clicks in its room.

| Room | Hotspot | Action | WebGL 1440 | WebGL 1280 | 2D 1440 | 2D 1280 |
| --- | --- | --- | --- | --- | --- | --- |
| `bridge` [1440](img/e2e-c-bridge-1440.webp) [1280](img/e2e-c-bridge-1280.webp) | `bridge_navigation_console` | Inspect | ok | ok | ok | ok |
| `bridge` | `bridge_weather_display` | Inspect | ok | ok | ok | ok |
| `bridge` | `bridge_log_station` | Inspect | ok | ok | ok | ok |
| `bridge` | `bridge_comms_console` | Inspect | ok | ok | ok | ok |
| `bridge` | `bridge_noticeboard` | Inspect | ok | ok | ok | ok |
| `bridge` | `upper_stairs` | Exit | ok | ok | ok | ok |
| `upper_stairs` [1440](img/e2e-c-upper_stairs-1440.webp) [1280](img/e2e-c-upper_stairs-1280.webp) | `bridge` | Exit | ok | ok | ok | ok |
| `upper_stairs` | `main_corridor` | Exit | ok | ok | ok | ok |
| `main_corridor` [1440](img/e2e-c-main_corridor-1440.webp) [1280](img/e2e-c-main_corridor-1280.webp) | `upper_stairs` | Exit | ok | ok | ok | ok |
| `main_corridor` | `lower_stairs` | Exit | ok | ok | ok | ok |
| `main_corridor` | `wet_lab` | Exit | ok | ok | ok | ok |
| `main_corridor` | `dry_lab` | Exit | ok | ok | ok | ok |
| `main_corridor` | `mess_hall` | Exit | ok | ok | ok | ok |
| `main_corridor` | `medical_bay` | Exit | ok | ok | ok | ok |
| `main_corridor` | `crew_quarters` | Exit | ok | ok | ok | ok |
| `main_corridor` | `editing_room` | Exit | ok | ok | ok | ok |
| `main_corridor` | `wet_lab` | Locked exit | ok | ok | ok | ok |
| `wet_lab` [1440](img/e2e-c-wet_lab-1440.webp) [1280](img/e2e-c-wet_lab-1280.webp) | `wet_lab_sampling_apparatus` | Inspect | ok | ok | ok | ok |
| `wet_lab` | `wet_lab_calibration_station` | Inspect | ok | ok | ok | ok |
| `wet_lab` | `wet_lab_sample_bench` | Inspect | ok | ok | ok | ok |
| `wet_lab` | `wet_lab_treatment_unit` | Inspect | ok | ok | ok | ok |
| `wet_lab` | `wet_lab_workstation` | Inspect | ok | ok | ok | ok |
| `wet_lab` | `wet_lab_storage_cabinet` | Inspect | ok | ok | ok | ok |
| `wet_lab` | `wet_lab_door_main` | Inspect | off-screen | off-screen | ok | ok |
| `wet_lab` | `wet_lab_viewing_panel` | Inspect | miss | miss | ok | ok |
| `wet_lab` | `lab_internal_door` | Inspect | ok | off-screen | ok | ok |
| `wet_lab` | `main_corridor` | Exit | ok | ok | ok | ok |
| `wet_lab` | `dry_lab` | Exit | ok | ok | ok | ok |
| `dry_lab` [1440](img/e2e-c-dry_lab-1440.webp) [1280](img/e2e-c-dry_lab-1280.webp) | `dry_lab_analysis_terminal` | Inspect | ok | ok | ok | ok |
| `dry_lab` | `dry_lab_experiment_index` | Inspect | ok | ok | ok | ok |
| `dry_lab` | `dry_lab_shared_workstation` | Inspect | ok | ok | ok | ok |
| `dry_lab` | `dry_lab_document_shelf` | Inspect | ok | ok | ok | ok |
| `dry_lab` | `dry_lab_viewing_panel` | Inspect | off-screen | off-screen | ok | ok |
| `dry_lab` | `lab_internal_door` | Inspect | off-screen | off-screen | ok | ok |
| `dry_lab` | `main_corridor` | Exit | ok | ok | ok | ok |
| `dry_lab` | `wet_lab` | Exit | ok | ok | ok | ok |
| `dry_lab` | `wet_lab` | Locked exit | miss | miss | ok | ok |
| `mess_hall` [1440](img/e2e-c-mess_hall-1440.webp) [1280](img/e2e-c-mess_hall-1280.webp) | `mess_table` | Inspect | ok | ok | ok | ok |
| `mess_hall` | `galley_counter` | Inspect | ok | ok | ok | ok |
| `mess_hall` | `mess_noticeboard` | Inspect | ok | ok | ok | ok |
| `mess_hall` | `mess_coffee_station` | Inspect | ok | ok | ok | ok |
| `mess_hall` | `main_corridor` | Exit | ok | ok | ok | ok |
| `medical_bay` [1440](img/e2e-c-medical_bay-1440.webp) [1280](img/e2e-c-medical_bay-1280.webp) | `medical_exam_station` | Inspect | ok | ok | ok | ok |
| `medical_bay` | `medical_records_terminal` | Inspect | ok | ok | ok | ok |
| `medical_bay` | `medical_supply_cabinet` | Inspect | ok | ok | ok | ok |
| `medical_bay` | `medical_report_desk` | Inspect | ok | ok | ok | ok |
| `medical_bay` | `main_corridor` | Exit | ok | ok | ok | ok |
| `crew_quarters` [1440](img/e2e-c-crew_quarters-1440.webp) [1280](img/e2e-c-crew_quarters-1280.webp) | `main_corridor` | Exit | ok | ok | ok | ok |
| `crew_quarters` | `sleeping_room_a` | Exit | ok | ok | ok | ok |
| `crew_quarters` | `sleeping_room_b` | Exit | ok | ok | ok | ok |
| `crew_quarters` | `sleeping_room_a` | Locked exit | ok | ok | ok | ok |
| `editing_room` [1440](img/e2e-c-editing_room-1440.webp) [1280](img/e2e-c-editing_room-1280.webp) | `editing_workstation` | Inspect | ok | ok | ok | ok |
| `editing_room` | `camera_storage` | Inspect | ok | ok | ok | ok |
| `editing_room` | `media_drive_case` | Inspect | ok | ok | ok | ok |
| `editing_room` | `editing_shot_list` | Inspect | ok | ok | ok | ok |
| `editing_room` | `main_corridor` | Exit | ok | ok | ok | ok |
| `sleeping_room_b` [1440](img/e2e-c-sleeping_room_b-1440.webp) [1280](img/e2e-c-sleeping_room_b-1280.webp) | `player_desk` | Inspect | ok | ok | ok | ok |
| `sleeping_room_b` | `berth_sarah` | Inspect | ok | ok | ok | ok |
| `sleeping_room_b` | `berth_thomas` | Inspect | ok | ok | ok | ok |
| `sleeping_room_b` | `berth_daniel` | Inspect | ok | off-screen | ok | ok |
| `sleeping_room_b` | `berth_player` | Inspect | ok | off-screen | ok | ok |
| `sleeping_room_b` | `personal_storage_player` | Inspect | ok | ok | ok | ok |
| `sleeping_room_b` | `personal_storage_sarah` | Inspect | ok | ok | ok | ok |
| `sleeping_room_b` | `personal_storage_thomas` | Inspect | ok | ok | ok | ok |
| `sleeping_room_b` | `personal_storage_daniel` | Inspect | ok | ok | ok | ok |
| `sleeping_room_b` | `crew_quarters` | Exit | ok | ok | ok | ok |
| `sleeping_room_a` [1440](img/e2e-c-sleeping_room_a-1440.webp) [1280](img/e2e-c-sleeping_room_a-1280.webp) | `berth_olivia` | Inspect | ok | ok | ok | ok |
| `sleeping_room_a` | `berth_maya` | Inspect | ok | ok | ok | ok |
| `sleeping_room_a` | `berth_lucas` | Inspect | off-screen | off-screen | ok | ok |
| `sleeping_room_a` | `berth_elena` | Inspect | off-screen | off-screen | ok | ok |
| `sleeping_room_a` | `personal_storage_olivia` | Inspect | ok | ok | ok | ok |
| `sleeping_room_a` | `personal_storage_maya` | Inspect | ok | ok | ok | ok |
| `sleeping_room_a` | `personal_storage_lucas` | Inspect | ok | ok | ok | ok |
| `sleeping_room_a` | `personal_storage_elena` | Inspect | ok | ok | ok | ok |
| `sleeping_room_a` | `crew_quarters` | Exit | ok | ok | ok | ok |
| `lower_stairs` [1440](img/e2e-c-lower_stairs-1440.webp) [1280](img/e2e-c-lower_stairs-1280.webp) | `main_corridor` | Exit | ok | ok | ok | ok |
| `lower_stairs` | `lower_corridor` | Exit | ok | ok | ok | ok |
| `lower_corridor` [1440](img/e2e-c-lower_corridor-1440.webp) [1280](img/e2e-c-lower_corridor-1280.webp) | `lower_stairs` | Exit | ok | ok | ok | ok |
| `lower_corridor` | `engineering_workshop` | Exit | ok | ok | ok | ok |
| `lower_corridor` | `engine_room` | Exit | ok | ok | ok | ok |
| `lower_corridor` | `equipment_storage` | Exit | ok | ok | ok | ok |
| `lower_corridor` | `engine_room` | Locked exit | ok | ok | ok | ok |
| `engineering_workshop` [1440](img/e2e-c-engineering_workshop-1440.webp) [1280](img/e2e-c-engineering_workshop-1280.webp) | `engineering_maintenance_terminal` | Inspect | ok | ok | ok | ok |
| `engineering_workshop` | `engineering_parts_cabinet` | Inspect | ok | ok | ok | ok |
| `engineering_workshop` | `engineering_workbench` | Inspect | ok | ok | ok | ok |
| `engineering_workshop` | `engineering_safety_board` | Inspect | ok | ok | ok | ok |
| `engineering_workshop` | `lower_corridor` | Exit | ok | ok | ok | ok |
| `engine_room` [1440](img/e2e-c-engine_room-1440.webp) [1280](img/e2e-c-engine_room-1280.webp) | `lower_corridor` | Exit | ok | ok | ok | ok |
| `equipment_storage` [1440](img/e2e-c-equipment_storage-1440.webp) [1280](img/e2e-c-equipment_storage-1280.webp) | `lower_corridor` | Exit | ok | ok | ok | ok |
| `equipment_storage` | `aft_work_deck` | Locked exit | ok | ok | ok | ok |
| `equipment_storage` | `aft_work_deck` | Exit (fair weather) | ok | ok | ok | ok |
| `aft_work_deck` [1440](img/e2e-c-aft_work_deck-1440.webp) [1280](img/e2e-c-aft_work_deck-1280.webp) | `equipment_storage` | Exit | ok | ok | ok | ok |
