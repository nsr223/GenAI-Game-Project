# Vendored web fonts (offline runtime)

The HUD fonts are served from this folder so the game makes zero external font requests.
All three families are licensed under the **SIL Open Font License 1.1**; each license
text sits next to the fonts (`OFL-*.txt`). Files are the Latin subsets published by
[Fontsource](https://fontsource.org), unmodified. `@font-face` rules live in `../../scene.css`.

| Family | Use | Version | File | Bytes | SHA-256 |
|---|---|---|---|---|---|
| Instrument Serif | display: room names, titles | `@fontsource/instrument-serif@5.3.1` | `instrument-serif-latin-400-normal.woff2` | 21 032 | `5eb09b5ac0e28b67c2f041c8ba6d244604ca0c0980d65912ab2d47fed84ddc31` |
| Instrument Serif | display italic | `@fontsource/instrument-serif@5.3.1` | `instrument-serif-latin-400-italic.woff2` | 22 128 | `5a51946dfffa82972bc98745359c46761515641fda557c25116459a9f83da4a7` |
| Source Serif 4 (variable, `wght` 200–900) | reading text | `@fontsource-variable/source-serif-4@5.3.2` | `source-serif-4-latin-wght-normal.woff2` | 50 936 | `382475f38242c52d42a3e5ff8dc69b5d73f10d0d21e4550b5fe232984688779a` |
| IBM Plex Mono 500 | labels, eyebrows | `@fontsource/ibm-plex-mono@5.3.2` | `ibm-plex-mono-latin-500-normal.woff2` | 14 904 | `6e618344335cc436ffd25deba4f4cb5a60ca6c3a4832e67f236ca43922f74eea` |
| IBM Plex Mono 600 | labels, badges | `@fontsource/ibm-plex-mono@5.3.2` | `ibm-plex-mono-latin-600-normal.woff2` | 15 588 | `cecb8f0bc58b996a828bc0a23e2814e4acec33f0f531adf565c0248e242061e1` |

Total: ≈ 125 KB (budget ≈ 300 KB).

Sources (`https://cdn.jsdelivr.net/npm/<package>@<version>/files/<file>`), downloaded 2026-12-08.
Licenses: `https://cdn.jsdelivr.net/npm/<package>@<version>/LICENSE`.
