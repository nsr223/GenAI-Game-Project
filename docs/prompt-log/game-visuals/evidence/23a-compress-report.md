# Experiment 23A — SHARP SPZ Size Reduction & Quality Benchmark

## Method
SHARP outputs two `768×768` layers (`1,179,648` splats, `15.15 MB` SPZ v3, `fb=12`). **Edge- and depth-weighted footprint pruning** (`opacity × clamp(area_px, 0.05, 4.0) × (1 + 10·∇RGB + 12·∇²RGB + 20·∇z)`) beat naive `opacity × footprint` by **+4.3–5.7 dB** and GMM merging by **+2.5–3.3 dB**. **Morton sorting** plus **SPZ v3 `fractionalBits` reduction** (`11` bits = `0.49 mm` for 50%/33%; `10` bits = `0.98 mm` for 20%) cut size ~7–9% with <0.3 dB loss.

## Benchmark (Chrome WebGL, SparkJS 2.4.0, 0 Console Errors)

| Variant | Gaussians | SPZ Size | Decode/Load | FPS | PSNR Ctr (mean/max) | PSNR 6×L (mean/max) | Visual Degradation |
|---|---:|---:|---:|---:|---:|---:|---|
| **Original** (`fb=12`) | 1,179,648 | 15.15 MB | 301/361 ms | 47.5–60.0 | ref | ref | — |
| **50%** (`fb=11`) | 589,824 | **7.11 MB** | 142/172 ms | 60.0 | **39.69 dB** (1.77/53) | **39.65 dB** (1.78/56) | None (1×, 6×, 2× zoom) |
| **33%** (`fb=11`) | 393,216 | **4.84 MB** | 96/122 ms | 60.0 | **35.22 dB** (3.00/110) | **35.19 dB** (3.01/125) | Minimal (slight 2× zoom soften) |
| **20%** (`fb=10`) | 235,930 | **2.80 MB** | 60/85 ms | 60.0 | **30.58 dB** (4.88/151) | **30.57 dB** (4.88/158) | Noticeable (sconce/floor blotchy) |

## Recommendation
- **Default: `33%` (`4.84 MB`, `393k` splats, `fb=11`)** — indistinguishable at 1× and 6× parallax with crisp ink lines and `dyno` lighting (**~38.7 MB** vs **~121 MB** for 8 rooms; 3.1× smaller, 3× faster load).
- **Hero rooms: `50%` (`7.11 MB`, `~56.9 MB` / 8 rooms)** — pixel-faithful (`39.7 dB`) at 2× zoom.

Evidence: [viewer](./compress-viewer-ui.png), [centre](./compress-centre-grid.png), [6×](./compress-6xleft-grid.png), [pots](./compress-zoom-pots.png), [feet](./compress-zoom-feet.png), [lighting](./compress-lighting-dip.png).
