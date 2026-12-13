const isMaskWorker = typeof WorkerGlobalScope !== "undefined" && self instanceof WorkerGlobalScope;
const THREE = isMaskWorker ? null : await import("three");

const ASSET_ROOT = new URL("./rooms/", import.meta.url);
const DEFAULT_SIZE = [2048, 960];
const DEFAULT_FOCAL_PX = 1568.3014;
const SWELL_X_M = 0.022;
const SWELL_Y_M = 0.012;
const POINTER_X_M = 0.050;
const POINTER_Y_M = 0.024;
const TEST_DRIFT_X_M = 0.022;
const TEST_DRIFT_Y_M = 0.012;
const PORTHOLE_OFFSET_Z = 0.15;
const MESH_SEGMENTS_X = 256;
const MESH_SEGMENTS_Y = 128;
// Safe-width camera: every viewport sees the same horizontal slice of the painting as a
// 16:9 frame does. Taller viewports (16:10) gain up to 6 % vertical overscan per edge,
// which the HUD's top and bottom ink scrims cover; scene.css letterboxes anything taller.
const SAFE_ASPECT = 16 / 9;
const MAX_OVERSCAN = 1.12;
const MAX_EXIT_SPREAD = 22;
// The ambient animation is slow (swell, sea, flicker), so 30 fps looks the same as the
// display rate and halves the GPU work on 60 Hz screens (more on 120/144 Hz).
const FRAME_INTERVAL_MS = 1000 / 30;

let roomIndexPromise;

function clamp(value, min, max) {
  return Math.max(min, Math.min(max, value));
}

function readDriftOverride() {
  try {
    const raw = new URLSearchParams(location.search).get("test-drift");
    if (raw === null) return null;
    const parsed = Number(raw);
    return Number.isFinite(parsed) ? clamp(parsed, 0, 20) : 1;
  } catch {
    return null;
  }
}

export async function readLayout(id) {
  roomIndexPromise ||= fetch(new URL("rooms.json", ASSET_ROOT), { cache: "no-cache" })
    .then(res => (res.ok ? res.json() : {}))
    .catch(() => ({}));
  const index = await roomIndexPromise;
  if (!index || !Object.hasOwn(index, id)) return undefined;
  const res = await fetch(new URL(`${encodeURIComponent(id)}/scene.json`, ASSET_ROOT), { cache: "no-cache" });
  if (!res.ok) return undefined;
  const data = await res.json();
  return data?.version === 2 ? data : undefined;
}

function paethPredictor(a, b, c) {
  const p = a + b - c;
  const pa = Math.abs(p - a);
  const pb = Math.abs(p - b);
  const pc = Math.abs(p - c);
  if (pa <= pb && pa <= pc) return a;
  if (pb <= pc) return b;
  return c;
}

async function decode16BitPng(buffer) {
  const bytes = new Uint8Array(buffer);
  const sig = [137, 80, 78, 71, 13, 10, 26, 10];
  for (let i = 0; i < 8; i++) {
    if (bytes[i] !== sig[i]) throw new Error("Invalid PNG signature");
  }

  const view = new DataView(bytes.buffer, bytes.byteOffset, bytes.byteLength);
  let pos = 8;
  let width = 0;
  let height = 0;
  const idatChunks = [];
  let idatTotal = 0;

  while (pos + 8 <= bytes.length) {
    const len = view.getUint32(pos);
    const type = String.fromCharCode(bytes[pos + 4], bytes[pos + 5], bytes[pos + 6], bytes[pos + 7]);
    const dataStart = pos + 8;
    const dataEnd = dataStart + len;
    if (dataEnd + 4 > bytes.length) throw new Error("Truncated PNG chunk");

    if (type === "IHDR") {
      width = view.getUint32(dataStart);
      height = view.getUint32(dataStart + 4);
      const bitDepth = bytes[dataStart + 8];
      const colorType = bytes[dataStart + 9];
      const interlace = bytes[dataStart + 12];
      if (bitDepth !== 16 || colorType !== 0 || interlace !== 0) {
        throw new Error(`Unsupported depth PNG format (depth=${bitDepth}, color=${colorType}, interlace=${interlace})`);
      }
    } else if (type === "IDAT") {
      const chunk = bytes.subarray(dataStart, dataEnd);
      idatChunks.push(chunk);
      idatTotal += chunk.length;
    } else if (type === "IEND") {
      break;
    }
    pos = dataEnd + 4;
  }

  if (!width || !height || !idatTotal) throw new Error("Incomplete depth PNG");

  const compressed = new Uint8Array(idatTotal);
  let offset = 0;
  for (const chunk of idatChunks) {
    compressed.set(chunk, offset);
    offset += chunk.length;
  }

  const decompressedBuf = await new Response(
    new Blob([compressed]).stream().pipeThrough(new DecompressionStream("deflate"))
  ).arrayBuffer();
  const raw = new Uint8Array(decompressedBuf);

  const rowBytes = width * 2;
  const stride = 1 + rowBytes;
  if (raw.length < height * stride) throw new Error("Truncated PNG image data");

  // Store rows bottom-up (flipY=false) so WebGL uv.y=1 maps to image top (row 0).
  const rgData = new Uint8Array(height * rowBytes);
  let prev = new Uint8Array(rowBytes);
  let cur = new Uint8Array(rowBytes);

  for (let y = 0; y < height; y++) {
    const srcOff = y * stride;
    const filter = raw[srcOff];
    const rowIn = raw.subarray(srcOff + 1, srcOff + stride);

    if (filter === 0) {
      cur.set(rowIn);
    } else if (filter === 1) {
      for (let i = 0; i < rowBytes; i++) {
        cur[i] = (rowIn[i] + (i >= 2 ? cur[i - 2] : 0)) & 0xff;
      }
    } else if (filter === 2) {
      for (let i = 0; i < rowBytes; i++) {
        cur[i] = (rowIn[i] + prev[i]) & 0xff;
      }
    } else if (filter === 3) {
      for (let i = 0; i < rowBytes; i++) {
        const a = i >= 2 ? cur[i - 2] : 0;
        const b = prev[i];
        cur[i] = (rowIn[i] + ((a + b) >> 1)) & 0xff;
      }
    } else if (filter === 4) {
      for (let i = 0; i < rowBytes; i++) {
        const a = i >= 2 ? cur[i - 2] : 0;
        const b = prev[i];
        const c = i >= 2 ? prev[i - 2] : 0;
        cur[i] = (rowIn[i] + paethPredictor(a, b, c)) & 0xff;
      }
    } else {
      throw new Error(`Unsupported PNG filter ${filter}`);
    }

    const dstOff = (height - 1 - y) * rowBytes;
    rgData.set(cur, dstOff);
    const tmp = prev;
    prev = cur;
    cur = tmp;
  }

  return { width, height, data: rgData };
}

const ATMOSPHERE_GLSL = `
  float hash21(vec2 p) {
    p = fract(p * vec2(123.34, 456.21));
    p += dot(p, p + 45.32);
    return fract(p.x * p.y);
  }

  float noise(vec2 p) {
    vec2 i = floor(p);
    vec2 f = fract(p);
    f = f * f * (3.0 - 2.0 * f);
    return mix(mix(hash21(i), hash21(i + vec2(1, 0)), f.x),
               mix(hash21(i + vec2(0, 1)), hash21(i + vec2(1, 1)), f.x), f.y);
  }

  float cloudWash(vec2 p) {
    mat2 octave = mat2(1.8, 0.9, -0.9, 1.8);
    return noise(p) * 0.57 + noise(octave * p) * 0.29
           + noise(octave * octave * p) * 0.14;
  }

  float shipRoll(float t) {
    return 0.025 * sin(t * 0.62);
  }
`;

const STORM_SEA_GLSL = `
      ${ATMOSPHERE_GLSL}

      vec3 stormSky(vec2 uv, float height, float t, float flash) {
        vec2 drift = vec2(t * 0.16, t * 0.042);
        float cloud = cloudWash(uv * vec2(3.2, 8.5) + drift);
        float bank = noise(uv * vec2(1.25, 4.0) - drift * 0.36);
        vec3 col = mix(vec3(0.157, 0.231, 0.286), vec3(0.051, 0.094, 0.133),
                       smoothstep(0.0, 0.46, height));
        col += vec3(0.14, 0.18, 0.22) * (cloud * 0.8 + bank * 0.2 - 0.47);
        float fissures = smoothstep(0.38, 0.78, cloud + bank * 0.20);
        return col + flash * vec3(0.54, 0.67, 0.86) * (0.50 + 0.46 * fissures);
      }

      vec3 stormSea(vec2 uv, float height, float t, float flash, float circular) {
        float depth = 1.0 / max(-height + 0.045, 0.045);
        float seaX = uv.x - mix(2.0, 0.5, circular);
        vec2 water = vec2(seaX * 0.74, 1.0) * depth;
        float breakUp = noise(water * vec2(0.85, 1.35) + vec2(t * 0.27, -t * 0.19));
        float swell = 0.0;
        vec2 slope = vec2(0.0);
        vec2 direction = vec2(0.37, 0.93);
        float amplitude = 0.58;
        float frequency = 2.6;
        for (int i = 0; i < 5; i++) {
          float phase = dot(water, direction) * frequency + t * (1.7 + float(i) * 0.54)
                        + breakUp * (2.05 + float(i) * 0.43);
          // Fade wavelengths that project below a pixel near the horizon.
          float weight = amplitude * (1.0 - smoothstep(0.8, 2.6, fwidth(phase)));
          swell += sin(phase) * weight;
          slope += cos(phase) * weight * direction;
          direction = mat2(0.78, 0.626, -0.626, 0.78) * direction;
          frequency *= 1.88;
          amplitude *= 0.54;
        }
        float face = clamp(0.48 + 0.48 * dot(slope, vec2(-0.75, -1.0)) + swell * 0.28, 0.0, 1.0);
        vec3 col = mix(vec3(0.035, 0.078, 0.114), vec3(0.090, 0.188, 0.243), face);
        float sheen = pow(face, 2.5);
        col += vec3(0.11, 0.15, 0.18) * sheen;
        float flecks = noise(water * vec2(6.6, 12.5) + vec2(t * 0.72, t * 0.37));
        float crest = smoothstep(0.48, 0.88, swell + (breakUp - 0.48) * 0.7);
        float foam = crest * smoothstep(0.35, 0.79, flecks + breakUp * 0.29);
        float spindrift = noise(vec2(water.x * 2.2, water.y * 11.0 - water.x * 3.5)
                                + vec2(t * 1.8, t * 0.74));
        float spray = smoothstep(0.72, 0.94, spindrift) * smoothstep(0.27, 0.57, swell);
        col = mix(col, vec3(0.68, 0.77, 0.81), foam * 0.85 + spray * 0.28);
        col += flash * vec3(0.38, 0.49, 0.64) * (0.45 + sheen * 0.65 + foam * 0.28);
        vec3 mist = vec3(0.15, 0.225, 0.275) + flash * vec3(0.28, 0.36, 0.48);
        return mix(col, mist, smoothstep(5.0, 21.0, depth) * (0.92 + 0.08 * breakUp));
      }

      vec3 stormColor(vec2 uv, float t, float flash, float circular) {
        float horizon = mix(0.54, 0.63, circular)
                        + (uv.x - mix(2.0, 0.5, circular)) * shipRoll(t);
        float height = uv.y - horizon;
        vec3 col;
        if (height > 0.0) {
          col = stormSky(uv, height, t, flash);
        } else {
          col = stormSea(uv, height, t, flash, circular);
          col = mix(col, stormSky(uv, height, t, flash), smoothstep(-0.035, 0.0, height));
        }

        // Wind-driven rain outside the glass.
        vec2 rain = vec2(uv.x * 32.0 - uv.y * 13.0, uv.y * 12.0 + t * 7.5);
        vec2 cell = fract(rain);
        float streak = (1.0 - smoothstep(0.028, 0.13, abs(cell.x - 0.5)))
                     * smoothstep(0.0, 0.65, cell.y) * (1.0 - smoothstep(0.69, 1.0, cell.y))
                     * smoothstep(0.62, 0.93, hash21(floor(rain)));

        // Gravity pulls beaded trails down the pane at varying speeds.
        float lane = floor(uv.x * 25.0);
        float seed = hash21(vec2(lane, 4.7));
        float run = uv.y * (3.0 + seed) + t * (0.18 + seed * 0.58) + seed * 9.0;
        float track = fract(uv.x * 25.0) - mix(0.26, 0.73, seed)
                      + 0.082 * sin(uv.y * 36.0 + seed * 12.0);
        float tail = fract(run);
        float bead = 1.0 - smoothstep(0.13, 1.0, length(vec2(track * 27.0, (tail - 0.23) * 26.0)));
        float rivulet = (1.0 - smoothstep(0.011, 0.075, abs(track)))
                        * smoothstep(0.22, 0.32, tail) * (1.0 - smoothstep(0.33, 0.83, tail));
        float glass = (bead * 0.24 + rivulet * 0.087) * step(0.53, seed);
        col += vec3(0.57, 0.71, 0.83) * (streak * (0.29 + flash * 0.24) + glass * (1.0 + flash));
        col *= 1.0 - smoothstep(0.34, 0.52, length(uv - 0.5)) * 0.25 * circular;
        return col;
      }
`;

function makeStormSeaMaterial(circular = true) {
  return new THREE.ShaderMaterial({
    depthWrite: true,
    depthTest: true,
    side: THREE.FrontSide,
    uniforms: {
      uTime: { value: 0 },
      uLightning: { value: 0 },
      uCircular: { value: circular ? 1 : 0 },
    },
    vertexShader: `
      varying vec2 vUv;
      void main() {
        vUv = uv;
        gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
      }
    `,
    fragmentShader: `
      varying vec2 vUv;
      uniform float uTime;
      uniform float uLightning;
      uniform float uCircular;


      ${STORM_SEA_GLSL}
      void main() {
        gl_FragColor = vec4(stormColor(vUv, uTime, clamp(uLightning, 0.0, 1.4), uCircular), 1.0);
      }
    `,
  });
}

// Fixed shader slots keep the fragment cost bounded and avoid per-frame allocation.
const LIGHT_SLOTS = [0, 1, 2, 3];
const WINDOW_SLOTS = [0, 1, 2, 3];

function makeAnimationMesh(cfg, mask, imgW, imgH, focalPx) {
  const kinds = [
    "radar_sweep", "weather_pulse", "screen_flicker", "status_led",
    "water_ripple", "steam_wisp", "dust_motes", "diagnostic_trace",
  ];
  const kind = kinds.indexOf(cfg.type);
  if (kind < 0) return null;
  const [x, y, z] = cfg.pos || [0, 0, 0];
  const r = cfg.radius || 0.01;
  const corners = cfg.quad || [[x - r, y + r, z], [x + r, y + r, z], [x + r, y - r, z], [x - r, y - r, z]];
  const geometry = new THREE.BufferGeometry();
  let vertices = corners;
  let uv = [0, 1, 1, 1, 1, 0, 0, 0];
  const bounds = cfg.mask?.bounds_px;
  if (mask && bounds?.length === 4) {
    // Keep the original pattern scale while giving the image-space mask room to extend.
    const pixels = corners.map(([cx, cy, cz]) => [
      imgW * 0.5 + cx * focalPx / -cz,
      imgH * 0.5 - cy * focalPx / -cz,
    ]);
    const left = Math.min(...pixels.map(([px]) => px));
    const top = Math.min(...pixels.map(([, py]) => py));
    const right = Math.max(...pixels.map(([px]) => px));
    const bottom = Math.max(...pixels.map(([, py]) => py));
    const margin = 3;
    const footprint = [
      [Math.min(left, bounds[0] - margin), Math.min(top, bounds[1] - margin)],
      [Math.max(right, bounds[2] + margin), Math.min(top, bounds[1] - margin)],
      [Math.max(right, bounds[2] + margin), Math.max(bottom, bounds[3] + margin)],
      [Math.min(left, bounds[0] - margin), Math.max(bottom, bounds[3] + margin)],
    ];
    vertices = footprint.map(([px, py]) => unproject2D(px, py, corners[0][2], imgW, imgH, focalPx).toArray());
    uv = footprint.flatMap(([px, py]) => [(px - left) / (right - left), (bottom - py) / (bottom - top)]);
  }
  geometry.setAttribute("position", new THREE.Float32BufferAttribute(vertices.flat(), 3));
  geometry.setAttribute("uv", new THREE.Float32BufferAttribute(uv, 2));
  geometry.setIndex([0, 2, 1, 0, 3, 2]);
  const material = new THREE.ShaderMaterial({
    transparent: true,
    depthTest: true,
    depthWrite: false,
    blending: kind === 4 || kind === 5 ? THREE.NormalBlending : THREE.AdditiveBlending,
    defines: mask ? { USE_ANIMATION_MASK: 1, MASK_CHANNEL: "rgba"[cfg.mask.channel] } : {},
    uniforms: {
      uMask: { value: mask },
      uImgSize: { value: new THREE.Vector2(imgW, imgH) },
      uFocalPx: { value: focalPx },
      uTime: { value: 0 },
      uKind: { value: kind },
      uSpeed: { value: cfg.speed ?? 1 },
      uOpacity: { value: cfg.opacity ?? 0.55 },
      uColor: { value: new THREE.Vector3(...(cfg.color || [0.42, 0.60, 0.55])) },
      uPhase: { value: corners[0][0] * 7.13 },
      uCircular: { value: cfg.quad ? 0 : 1 },
    },
    vertexShader: `
      varying vec2 vUv;
      #ifdef USE_ANIMATION_MASK
        varying vec3 vWorldPos;
      #endif
      void main() {
        vUv = uv;
        #ifdef USE_ANIMATION_MASK
          vWorldPos = (modelMatrix * vec4(position, 1.0)).xyz;
        #endif
        gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
      }
    `,
    fragmentShader: `
      varying vec2 vUv;
      uniform float uTime, uKind, uSpeed, uOpacity, uPhase, uCircular;
      uniform vec3 uColor;
      #ifdef USE_ANIMATION_MASK
        varying vec3 vWorldPos;
        uniform vec2 uImgSize;
        uniform float uFocalPx;
        uniform sampler2D uMask;
      #endif
      ${ATMOSPHERE_GLSL}

      float radarEcho(vec2 p, vec2 target, float heading) {
        float age = mod(heading - atan(target.y, target.x), 6.283185);
        vec2 delta = p - target;
        return exp(-dot(delta, delta) * 460.0 - age * 0.73);
      }

      void main() {
        float t = uTime * uSpeed;
        vec2 p = (vUv - 0.5) * 2.0;
        float r = length(p);
        float edge = smoothstep(0.0, 0.06, min(min(vUv.x, 1.0-vUv.x), min(vUv.y, 1.0-vUv.y)));
        #ifdef USE_ANIMATION_MASK
          // The PNG starts at the top-left, so invert room-space Y.
          vec2 imageUv = 0.5 + vWorldPos.xy * vec2(1.0, -1.0)
                                * (uFocalPx / -vWorldPos.z) / uImgSize;
          edge = texture2D(uMask, imageUv).MASK_CHANNEL;
          if (edge <= 0.0) discard;
        #endif
        float glow = 0.0;
        if (uKind < 0.5) {
          float heading = t * 1.15;
          float age = mod(heading - atan(p.y, p.x), 6.283185);
          float sweep = 0.49 * exp(-age * 3.8) + 0.20 * (1.0 - smoothstep(0.012, 0.047, age));
          float rings = 1.0 - smoothstep(0.018, 0.10, abs(fract(r * 4.0 + 0.5) - 0.5));
          float echoes = radarEcho(p, vec2(0.33, 0.26), heading)
                         + radarEcho(p, vec2(-0.40, -0.22), heading)
                         + radarEcho(p, vec2(0.16, -0.67), heading);
          glow = (sweep + rings * 0.14 + echoes * 0.50) * (1.0 - smoothstep(0.87, 0.99, r));
        } else if (uKind < 1.5) {
          vec2 low = p - vec2(0.18 * sin(t * 0.65), 0.12 * cos(t * 0.59));
          float pressure = length(vec2(low.x * 0.82 + low.y * 0.22, low.y * 1.18))
                           + 0.076 * sin(low.x * 7.0 + low.y * 4.2 + t);
          float isobars = abs(fract(pressure * 4.7 - t * 0.28) - 0.5);
          float core = exp(-14.0 * dot(low, low)) * (0.54 + 0.46 * sin(t * 2.4));
          glow = (1.0 - smoothstep(0.04, 0.18, isobars)) * 0.30 + core * 0.31;
        } else if (uKind < 2.5) {
          float line = exp(-pow((fract(vUv.y-t*0.045)-0.5)*35.0, 2.0));
          glow = 0.075 * (1.0 + 0.04*sin(t*1.6)) + 0.025*line;
          glow *= 0.96 + 0.04*sin(vUv.y*420.0);
        } else if (uKind < 3.5) {
          glow = exp(-r*r*5.0) * (0.24 + 0.16*sin(t*1.8+uPhase));
        } else if (uKind < 4.5) {
          float slosh = vUv.y - 0.78 - shipRoll(uTime) * 4.5 * p.x
                        + 0.032 * sin(p.x * 6.0 + t * 1.6);
          float sheen = exp(-abs(slosh) * 19.0) * noise(vec2(p.x * 4.5 + t * 0.5, 5.0));
          float caustics = noise(vec2(p.x * 7.0 + p.y * 3.0 - t * 0.32, p.y * 9.0 + t * 0.23));
          glow = sheen * 0.31 + smoothstep(0.54, 0.92, caustics) * 0.20;
          for (int i = 0; i < 7; i++) {
            float seed = float(i);
            float rise = fract(t * (0.12 + seed * 0.014) + seed * 0.187 + uPhase);
            vec2 bubble = vec2(0.23 + mod(seed, 3.0) * 0.27 + 0.033 * sin(t * 1.5 + seed + rise * 7.0),
                               rise * 0.78);
            float d = length((vUv - bubble) * vec2(1.0, 0.66));
            glow += (1.0 - smoothstep(0.005, 0.017, abs(d - 0.012))) * 0.31
                    * smoothstep(0.0, 0.15, rise) * (1.0 - smoothstep(0.76, 1.0, rise));
          }
        } else if (uKind < 5.5) {
          float height = vUv.y;
          float curl = sin(height * 7.0 - t * 1.6 + uPhase) * (0.05 + height * 0.20);
          float spread = mix(0.11, 0.61, height);
          float plume = 1.0 - smoothstep(spread * 0.16, spread, abs(p.x - curl));
          float wisps = cloudWash(vec2(p.x * 3.4 - t * 0.22, height * 4.3 - t * 1.10 + uPhase));
          edge = smoothstep(0.06, 0.24, height) * (1.0 - smoothstep(0.72, 0.94, height))
               * (1.0 - smoothstep(0.65, 0.90, abs(p.x)));
          glow = plume * smoothstep(0.20, 0.76, wisps) * (1.0 - smoothstep(0.22, 0.98, height)) * 0.74;
        } else if (uKind < 6.5) {
          for (int i = 0; i < 13; i++) {
            vec2 seed = vec2(float(i), uPhase);
            vec2 origin = vec2(hash21(seed), hash21(seed + 13.7));
            float phase = origin.x * 6.283185;
            vec2 drift = vec2(sin(t * 0.69 + phase), cos(t * 0.54 + phase * 1.29));
            vec2 mote = 0.12 + origin * 0.76 + drift * vec2(0.12, 0.17);
            float size = mix(0.008, 0.022, origin.y);
            float fleck = 1.0 - smoothstep(size * 0.20, size * 1.45, length(vUv - mote));
            glow += fleck * (0.51 + 0.35 * sin(t * 0.87 + phase));
          }
          edge = 1.0 - smoothstep(0.26, 0.90, r);
        } else {
          float x = vUv.x * 25.0 - t * 3.4;
          float signal = sin(x) * 0.062 + sin(x * 2.27) * 0.036 + sin(x * 0.37) * 0.081;
          float trace = 1.0 - smoothstep(0.012, 0.052, abs(vUv.y - 0.48 - signal));
          float playhead = abs(vUv.x - fract(t * 0.22 + 0.19));
          float cursor = 1.0 - smoothstep(0.013, 0.040, playhead);
          glow = trace * 0.43 + cursor * 0.36;
        }
        #ifndef USE_ANIMATION_MASK
          edge *= mix(1.0, 1.0-smoothstep(0.85, 1.0, r), uCircular);
        #endif
        gl_FragColor = vec4(uColor, glow * edge * uOpacity);
      }
    `,
  });
  const mesh = new THREE.Mesh(geometry, material);
  mesh.renderOrder = 2;
  return mesh;
}

function makeRoomMeshMaterial(uniforms, seaPlanes) {
  return new THREE.ShaderMaterial({
    depthWrite: true,
    depthTest: true,
    side: THREE.FrontSide,
    uniforms,
    vertexShader: `
      uniform sampler2D uDepthMap;
      uniform vec2 uDepthSize;
      uniform vec2 uImgSize;
      uniform float uFocalPx;
      uniform float uZMin;
      uniform float uZMax;

      varying vec2 vUv;
      varying vec3 vWorldPos;

      float decode16(vec2 rg) {
        return (rg.r * 65280.0 + rg.g * 255.0) / 65535.0;
      }

      float sampleDepth(vec2 texUv) {
        vec2 px = clamp(texUv, 0.0, 1.0) * uDepthSize - 0.5;
        vec2 f = fract(px);
        vec2 base = (floor(px) + 0.5) / uDepthSize;
        vec2 stepUv = 1.0 / uDepthSize;
        float d00 = decode16(texture2D(uDepthMap, base).rg);
        float d10 = decode16(texture2D(uDepthMap, base + vec2(stepUv.x, 0.0)).rg);
        float d01 = decode16(texture2D(uDepthMap, base + vec2(0.0, stepUv.y)).rg);
        float d11 = decode16(texture2D(uDepthMap, base + stepUv).rg);
        return mix(mix(d00, d10, f.x), mix(d01, d11, f.x), f.y);
      }

      void main() {
        vUv = uv;
        float d = sampleDepth(uv);
        float invZ = mix(1.0 / uZMax, 1.0 / uZMin, d);
        float z = -1.0 / invZ;
        vec3 worldPos = vec3((uv - 0.5) * uImgSize * (-z / uFocalPx), z);
        vWorldPos = worldPos;
        gl_Position = projectionMatrix * modelViewMatrix * vec4(worldPos, 1.0);
      }
    `,
    fragmentShader: `
      uniform sampler2D uAlbedoMap;
      uniform sampler2D uDepthMap;
      uniform vec2 uDepthSize;
      uniform vec2 uImgSize;
      uniform float uFocalPx;
      uniform float uZMin;
      uniform float uZMax;

      uniform vec3 uAmbient;
      uniform vec3 uL0Pos;
      uniform vec3 uL0Col;
      uniform float uL0Range;
      uniform vec3 uL1Pos;
      uniform vec3 uL1Col;
      uniform float uL1Range;
      uniform vec3 uL2Pos, uL2Col, uL3Pos, uL3Col;
      uniform float uL2Range, uL3Range;
      uniform float uWCount;
      ${WINDOW_SLOTS.map(i => `
        uniform vec2 uW${i}A, uW${i}B, uW${i}C, uW${i}D;
        uniform vec3 uW${i}Pos, uW${i}Dir;
        uniform float uW${i}Range;
      `).join("")}
      uniform float uPCount;
      uniform vec3 uP0Pos;
      uniform float uP0Rad;
      uniform vec3 uP0Dir;
      uniform float uP0Range;
      uniform vec3 uP1Pos;
      uniform float uP1Rad;
      uniform vec3 uP1Dir;
      uniform float uP1Range;
      uniform vec3 uStormCol;

      varying vec2 vUv;
      varying vec3 vWorldPos;

      float decode16(vec2 rg) {
        return (rg.r * 65280.0 + rg.g * 255.0) / 65535.0;
      }

      float sampleDepth(vec2 texUv) {
        vec2 px = clamp(texUv, 0.0, 1.0) * uDepthSize - 0.5;
        vec2 f = fract(px);
        vec2 base = (floor(px) + 0.5) / uDepthSize;
        vec2 stepUv = 1.0 / uDepthSize;
        float d00 = decode16(texture2D(uDepthMap, base).rg);
        float d10 = decode16(texture2D(uDepthMap, base + vec2(stepUv.x, 0.0)).rg);
        float d01 = decode16(texture2D(uDepthMap, base + vec2(0.0, stepUv.y)).rg);
        float d11 = decode16(texture2D(uDepthMap, base + stepUv).rg);
        return mix(mix(d00, d10, f.x), mix(d01, d11, f.x), f.y);
      }

      vec3 worldPosFromUv(vec2 texUv) {
        float d = sampleDepth(texUv);
        float invZ = mix(1.0 / uZMax, 1.0 / uZMin, d);
        float z = -1.0 / invZ;
        return vec3((texUv - 0.5) * uImgSize * (-z / uFocalPx), z);
      }

      vec3 pointLightContrib(vec3 P, vec3 N, vec3 lPos, vec3 lCol, float lRange) {
        if (lRange <= 0.01) return vec3(0.0);
        vec3 d = lPos - P;
        float dist = length(d);
        float att = pow(clamp(1.0 - dist / lRange, 0.0, 1.0), 1.65);
        float ndl = mix(0.45, 1.0, max(dot(N, d / max(dist, 0.001)), 0.0));
        return lCol * att * ndl;
      }

      vec3 portholeBeamContrib(vec3 P, vec3 N, vec3 pPos, vec3 pDir, float pRange) {
        vec3 v = P - pPos;
        float fwd = dot(v, pDir);
        float dist = length(v);
        vec3 dirOut = v / max(dist, 0.001);
        float cosTheta = dot(dirOut, pDir);
        float gate = smoothstep(0.14, 0.55, fwd);
        float cone = smoothstep(0.55, 0.88, cosTheta);
        float att = pow(clamp(1.0 - dist / pRange, 0.0, 1.0), 1.25);
        float ndl = mix(0.35, 1.0, max(dot(N, -dirOut), 0.0));
        return uStormCol * gate * cone * att * ndl;
      }

      ${seaPlanes ? `
        uniform sampler2D uGlassMap;
        uniform vec4 uGlassChannel;
        uniform bool uUseGlassMask;
        uniform float uSeaTime, uSeaFlash;
        uniform vec3 uSeaCenter[${seaPlanes}];
        uniform vec4 uSeaScale[${seaPlanes}];

        ${STORM_SEA_GLSL}

        vec3 windowSea(vec3 roomPoint) {
          vec3 ray = roomPoint - cameraPosition;
          vec2 local = vec2(0.0);
          vec4 scale = vec4(1.0);
          float nearest = 1e10;
          for (int i = 0; i < ${seaPlanes}; i++) {
            vec3 center = uSeaCenter[i];
            vec2 onPlane = cameraPosition.xy + ray.xy * ((center.z - cameraPosition.z) / ray.z);
            vec2 candidate = (onPlane - center.xy) * uSeaScale[i].xy;
            float distanceToCenter = dot(candidate, candidate);
            if (distanceToCenter < nearest) {
              nearest = distanceToCenter;
              local = candidate;
              scale = uSeaScale[i];
            }
          }
          // The projected sea extends past the original quad. Only the glass mask reveals it.
          return stormColor((local + 0.5) * vec2(scale.z, 1.0), uSeaTime,
                            clamp(uSeaFlash, 0.0, 1.4), scale.w);
        }
      ` : ""}
      float edgeSide(vec2 p, vec2 a, vec2 b) {
        vec2 e = b-a;
        vec2 d = p-a;
        return e.x*d.y-e.y*d.x;
      }

      bool insideQuad(vec2 p, vec2 a, vec2 b, vec2 c, vec2 d) {
        vec4 sides = vec4(edgeSide(p,a,b), edgeSide(p,b,c), edgeSide(p,c,d), edgeSide(p,d,a));
        return all(greaterThanEqual(sides, vec4(0.0))) || all(lessThanEqual(sides, vec4(0.0)));
      }

      // Reduced motion: no cutouts, the painting's own sea shows in every window.
      uniform bool uPaintedWindows;

      void main() {
        vec3 P = vWorldPos;
        float glass = 0.0;
        ${seaPlanes ? `
        if (uUseGlassMask) {
          glass = dot(texture2D(uGlassMap, vec2(vUv.x, 1.0 - vUv.y)), uGlassChannel);
          if (glass >= 1.0) {
            gl_FragColor = vec4(windowSea(P), 1.0);
            return;
          }
        } else
        ` : ""}
        if (!uPaintedWindows) {
          ${WINDOW_SLOTS.map(i => `
            if (uWCount > ${i}.5 && abs(P.z-uW${i}Pos.z) < 0.55
                && insideQuad(vUv,uW${i}A,uW${i}B,uW${i}C,uW${i}D)) discard;
          `).join("")}
          if (uPCount > 0.5) {
            if (length(P.xy - uP0Pos.xy) < uP0Rad * 0.96 && abs(P.z - uP0Pos.z) < 0.45) {
              discard;
            }
          }
          if (uPCount > 1.5) {
            if (length(P.xy - uP1Pos.xy) < uP1Rad * 0.96 && abs(P.z - uP1Pos.z) < 0.45) {
              discard;
            }
          }
        }

        vec2 du = vec2(1.5 / uDepthSize.x, 0.0);
        vec2 dv = vec2(0.0, 1.5 / uDepthSize.y);
        vec3 pR = worldPosFromUv(vUv + du);
        vec3 pL = worldPosFromUv(vUv - du);
        vec3 pU = worldPosFromUv(vUv + dv);
        vec3 pD = worldPosFromUv(vUv - dv);
        vec3 N = normalize(cross(pR - pL, pU - pD));
        if (dot(N, -P) < 0.0) N = -N;
        float jump = max(abs(pR.z - pL.z), abs(pU.z - pD.z));
        N = normalize(mix(N, vec3(0.0, 0.0, 1.0), smoothstep(0.08, 0.28, jump)));

        vec3 addL = pointLightContrib(P, N, uL0Pos, uL0Col, uL0Range)
                  + pointLightContrib(P, N, uL1Pos, uL1Col, uL1Range)
                  + pointLightContrib(P, N, uL2Pos, uL2Col, uL2Range)
                  + pointLightContrib(P, N, uL3Pos, uL3Col, uL3Range);
        if (uPCount > 0.5) addL += portholeBeamContrib(P, N, uP0Pos, uP0Dir, uP0Range);
        if (uPCount > 1.5) addL += portholeBeamContrib(P, N, uP1Pos, uP1Dir, uP1Range);
        vec3 winL = vec3(0.0);
        ${WINDOW_SLOTS.map(i => `
          if (uWCount > ${i}.5) winL += portholeBeamContrib(P, N, uW${i}Pos, uW${i}Dir, uW${i}Range);
        `).join("")}
        if (uWCount > 0.5) addL += winL * (1.25 / max(uWCount, 1.0));

        vec3 texCol = texture2D(uAlbedoMap, vUv).rgb;
        vec3 outCol = texCol * (uAmbient + addL * 1.15) + addL * 0.14;
        // Subtle ink-and-wash color depth: gently deepen mid/shadow tones and lift muted pigments without clipping paper highlights.
        outCol = pow(max(outCol, vec3(0.0)), vec3(1.07)) * 1.035;
        float luma = dot(outCol, vec3(0.2126, 0.7152, 0.0722));
        float sat = max(outCol.r, max(outCol.g, outCol.b)) - min(outCol.r, min(outCol.g, outCol.b));
        float vib = 0.22 * (1.0 - smoothstep(0.18, 0.58, sat));
        outCol = clamp(mix(vec3(luma), outCol, 1.0 + vib), 0.0, 1.0);
        ${seaPlanes ? 'if (glass > 0.0) outCol = mix(outCol, windowSea(P), glass);' : ''}
        gl_FragColor = vec4(outCol, 1.0);
      }
    `,
  });
}

function makePin(person) {
  const pin = document.createElement("button");
  pin.type = "button";
  pin.className = "stage-pin";
  pin.dataset.npc = person.id;
  pin.setAttribute("aria-label", "Talk to " + person.name);
  pin.setAttribute("aria-haspopup", "dialog");
  pin.setAttribute("aria-disabled", String(document.body.dataset.mode !== "ready"));
  const face = document.createElement("img");
  face.alt = "";
  face.src = "/static/art/characters/" + encodeURIComponent(person.id) + ".webp";
  face.addEventListener("error", () => { face.hidden = true; });
  const label = document.createElement("span");
  label.className = "stage-pin-label";
  label.setAttribute("aria-hidden", "true");
  label.textContent = person.name + " · Talk";
  pin.append(face, label);
  return pin;
}

function unproject2D(px, py, depthZ, imgW, imgH, focalPx) {
  const factor = -depthZ / focalPx;
  return new THREE.Vector3((px - imgW * 0.5) * factor, -(py - imgH * 0.5) * factor, depthZ);
}

function fovForAspect(baseTanY, aspect) {
  const tanY = Math.min((baseTanY * SAFE_ASPECT) / aspect, baseTanY * MAX_OVERSCAN);
  return (2 * Math.atan(tanY) * 180) / Math.PI;
}

function computeLightningFlash(dt) {
  if (dt < 0 || dt > 0.85) return 0;
  const p1 = Math.exp(-Math.pow((dt - 0.025) / 0.07, 2));
  const p2 = 0.85 * Math.exp(-Math.pow((dt - 0.21) / 0.11, 2));
  const tail = 0.35 * Math.exp(-dt * 4.0);
  return Math.min(1.25, Math.max(p1, p2) + tail * (dt > 0.14 ? 1 : 0));
}

function loadTexture(url) {
  return new Promise((resolve, reject) => {
    const loader = new THREE.TextureLoader();
    loader.load(url, resolve, undefined, () => reject(new Error(`Failed loading ${url}`)));
  });
}

if (isMaskWorker) {
  self.onmessage = async ({ data: { sources, dir } }) => {
    const images = await Promise.all(sources.map(async src => {
      try {
        const response = await fetch(new URL(src, dir));
        if (!response.ok) return null;
        // Packed RGBA channels must survive even where alpha is zero.
        return await createImageBitmap(await response.blob(), {
          premultiplyAlpha: "none",
          colorSpaceConversion: "none",
        });
      } catch {
        return null;
      }
    }));
    self.postMessage(images, images.filter(Boolean));
  };
}

async function loadRoomMasks(sources, dir) {
  if (!sources.length) return [];
  // Fetch optional assets in a same-origin worker so a missing file does not log a page error.
  let worker;
  try {
    worker = new Worker(import.meta.url, { type: "module" });
    return await new Promise(resolve => {
      worker.onmessage = ({ data }) => resolve(data);
      worker.onerror = event => {
        event.preventDefault();
        resolve([]);
      };
      worker.postMessage({ sources, dir: dir.href });
    });
  } catch {
    return [];
  } finally {
    worker?.terminate();
  }
}

export async function renderStage(id, model, initialPeople = []) {
  const dir = new URL(encodeURIComponent(id) + "/", ASSET_ROOT);
  const [imgW, imgH] = model.size || DEFAULT_SIZE;
  const focalPx = model.focal_px || DEFAULT_FOCAL_PX;
  const targetZ = Number.isFinite(model.target_z) ? model.target_z : -3.5;
  const zMin = Number.isFinite(model.z_min) ? model.z_min : 1.0;
  const zMax = Number.isFinite(model.z_max) ? model.z_max : 6.0;

  const canvas = document.createElement("canvas");
  canvas.className = "stage-canvas";
  canvas.setAttribute("aria-hidden", "true");

  const ctxOpts = {
    alpha: false,
    antialias: false,
    powerPreference: "high-performance",
    preserveDrawingBuffer: false,
  };
  const context = canvas.getContext("webgl2", ctxOpts) || canvas.getContext("webgl", ctxOpts);
  if (!context) {
    canvas.remove();
    throw new Error("WebGL unavailable");
  }

  let renderer;
  try {
    renderer = new THREE.WebGLRenderer({
      canvas,
      context,
      antialias: false,
      powerPreference: "high-performance",
      preserveDrawingBuffer: false,
    });
  } catch (err) {
    canvas.remove();
    throw err;
  }

  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 1.5));
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.NoToneMapping;

  const scene = new THREE.Scene();
  scene.background = new THREE.Color(0x0a0d0f);

  const baseTanY = (imgH * 0.5) / focalPx;
  const camera = new THREE.PerspectiveCamera(fovForAspect(baseTanY, SAFE_ASPECT), SAFE_ASPECT, 0.05, 100);
  camera.position.set(0, 0, 0);
  camera.lookAt(0, 0, targetZ);

  const lights = model.lights || [];
  const portholes = model.portholes || [];
  const windows = model.windows || [];
  const animations = model.animations || [];
  const defaultLight = { pos: [0, 0, -3], color: [0, 0, 0], radius: 0, flicker: "steady", intensity: 1.0 };
  const lightSlots = LIGHT_SLOTS.map(i => lights[i] || defaultLight);
  const p0 = portholes[0] || { x: 0, y: 0, z: -10, radius: 0, beam_dir: [0, 0, 1], range: 1 };
  const p1 = portholes[1] || { x: 0, y: 0, z: -10, radius: 0, beam_dir: [0, 0, 1], range: 1 };
  const defaultWin = {
    quad_uv: [[0, 0], [0, 0], [0, 0], [0, 0]],
    center: [0, 0, -10],
    size: [0, 0],
    beam_dir: [0, 0, 1],
    range: 1,
  };
  const winSlots = WINDOW_SLOTS.map(i => windows[i] || defaultWin);

  const seaMeshes = [];
  const seaMats = [];
  const seaScales = [];
  for (const port of portholes) {
    const geom = new THREE.PlaneGeometry(port.radius * 2.7, port.radius * 2.7);
    const mat = makeStormSeaMaterial(true);
    const quad = new THREE.Mesh(geom, mat);
    quad.position.set(port.x, port.y, port.z - PORTHOLE_OFFSET_Z);
    quad.renderOrder = 0;
    scene.add(quad);
    seaMeshes.push(quad);
    seaMats.push(mat);
    const { width, height } = geom.parameters;
    seaScales.push(new THREE.Vector4(1 / width, 1 / height, 1, 1));
  }
  if (windows.length) {
    const panes = windows.slice(0, WINDOW_SLOTS.length);
    const corners = panes.flatMap(win => win.quad_uv);
    const minX = Math.min(...corners.map(([u]) => u));
    const maxX = Math.max(...corners.map(([u]) => u));
    const minY = Math.min(...corners.map(([, v]) => v));
    const maxY = Math.max(...corners.map(([, v]) => v));
    const z = Math.min(...panes.map(win => win.center[2])) - PORTHOLE_OFFSET_Z;
    const scale = -z / focalPx;
    const geom = new THREE.PlaneGeometry(
      (maxX - minX) * imgW * scale * 1.45,
      (maxY - minY) * imgH * scale * 1.45,
    );
    const uv = geom.getAttribute("uv");
    for (let i = 0; i < uv.count; i++) uv.setX(i, uv.getX(i) * panes.length);
    const mat = makeStormSeaMaterial(false);
    // The room's cutouts reveal one continuous sea across all the panes.
    // Avoid depth writes so an inferred recess in the painted wall cannot expose the sea.
    mat.depthWrite = false;
    const quad = new THREE.Mesh(geom, mat);
    quad.position.set(
      ((minX + maxX) * 0.5 - 0.5) * imgW * scale,
      ((minY + maxY) * 0.5 - 0.5) * imgH * scale,
      z,
    );
    quad.renderOrder = 0;
    scene.add(quad);
    seaMeshes.push(quad);
    seaMats.push(mat);
    const { width, height } = geom.parameters;
    seaScales.push(new THREE.Vector4(1 / width, 1 / height, panes.length, 0));
  }

  const animMeshes = [];
  const animMats = [];
  const maskTextures = new Map();

  let roomMesh;
  let roomGeom;
  let roomMat;
  let albedoTex;
  let depthTex;
  let detach;
  let resizeObserver;
  let destroyed = false;

  function destroy() {
    if (destroyed) return;
    destroyed = true;
    detach?.();
    resizeObserver?.disconnect();
    for (const mesh of seaMeshes) {
      scene.remove(mesh);
      mesh.geometry.dispose();
    }
    for (const mat of seaMats) mat.dispose();
    for (const mesh of animMeshes) {
      scene.remove(mesh);
      mesh.geometry.dispose();
    }
    for (const mat of animMats) mat.dispose();
    for (const texture of maskTextures.values()) {
      texture?.dispose();
      texture?.image.close();
    }
    if (roomMesh) scene.remove(roomMesh);
    roomGeom?.dispose();
    roomMat?.dispose();
    albedoTex?.dispose();
    depthTex?.dispose();
    renderer.dispose();
    canvas.remove();
  }

  try {
    const albedoUrl = new URL(model.albedo || "albedo.webp", dir).href;
    const depthUrl = new URL(model.depth || "depth.png", dir).href;

    const maskSource = mask =>
      typeof mask?.src === "string" && mask.src && Number.isInteger(mask.channel)
        && mask.channel >= 0 && mask.channel < 4 ? mask.src : null;
    const maskRefs = animations.map(({ mask }) => maskSource(mask));
    const glassSource = seaMeshes.length ? maskSource(model.window_mask) : null;
    const maskSources = [...new Set([...maskRefs, glassSource].filter(Boolean))];
    const loadMasks = loadRoomMasks(maskSources, dir).then(images => {
      images.forEach((bitmap, i) => {
        if (!bitmap) return;
        if (destroyed) {
          bitmap.close();
          return;
        }
        const texture = new THREE.Texture(bitmap);
        texture.flipY = false;
        texture.minFilter = THREE.LinearFilter;
        texture.magFilter = THREE.LinearFilter;
        texture.generateMipmaps = false;
        texture.needsUpdate = true;
        maskTextures.set(maskSources[i], texture);
      });
    });

    const [loadedAlbedo, depthBuf] = await Promise.all([
      loadTexture(albedoUrl),
      fetch(depthUrl).then(res => {
        if (!res.ok) throw new Error(`HTTP ${res.status} loading ${depthUrl}`);
        return res.arrayBuffer();
      }),
      loadMasks,
    ]);
    if (destroyed) {
      loadedAlbedo.dispose();
      return { attach() {}, update() {}, pause() {}, resume() {}, destroy };
    }

    for (const [i, anim] of animations.entries()) {
      const mask = maskTextures.get(maskRefs[i]);
      const mesh = makeAnimationMesh(anim, mask, imgW, imgH, focalPx);
      if (!mesh) continue;
      scene.add(mesh);
      animMeshes.push(mesh);
      animMats.push(mesh.material);
    }

    const decodedDepth = await decode16BitPng(depthBuf);
    if (destroyed) {
      loadedAlbedo.dispose();
      return { attach() {}, update() {}, pause() {}, resume() {}, destroy };
    }

    albedoTex = loadedAlbedo;
    albedoTex.colorSpace = THREE.NoColorSpace;
    albedoTex.minFilter = THREE.LinearFilter;
    albedoTex.magFilter = THREE.LinearFilter;
    albedoTex.wrapS = THREE.ClampToEdgeWrapping;
    albedoTex.wrapT = THREE.ClampToEdgeWrapping;
    albedoTex.generateMipmaps = false;

    depthTex = new THREE.DataTexture(
      decodedDepth.data,
      decodedDepth.width,
      decodedDepth.height,
      THREE.RGFormat,
      THREE.UnsignedByteType
    );
    depthTex.flipY = false;
    depthTex.minFilter = THREE.NearestFilter;
    depthTex.magFilter = THREE.NearestFilter;
    depthTex.wrapS = THREE.ClampToEdgeWrapping;
    depthTex.wrapT = THREE.ClampToEdgeWrapping;
    depthTex.generateMipmaps = false;
    depthTex.needsUpdate = true;

    const glassTexture = maskTextures.get(glassSource);
    const glassSize = glassTexture?.image;
    const hasGlassMask = glassSize?.width === imgW && glassSize.height === imgH;
    const glassChannel = new THREE.Vector4(0, 0, 0, 0);
    if (hasGlassMask) glassChannel.setComponent(model.window_mask.channel, 1);
    const tint = lightSlots[0].ambient_tint || [0.98, 0.99, 1.02];
    const uniforms = {
      uAlbedoMap: { value: albedoTex },
      uGlassMap: { value: hasGlassMask ? glassTexture : null },
      uGlassChannel: { value: glassChannel },
      uUseGlassMask: { value: false },
      uPaintedWindows: { value: false },
      uSeaTime: { value: 0 },
      uSeaFlash: { value: 0 },
      uSeaCenter: { value: seaMeshes.map(mesh => mesh.position) },
      uSeaScale: { value: seaScales },
      uDepthMap: { value: depthTex },
      uDepthSize: { value: new THREE.Vector2(decodedDepth.width, decodedDepth.height) },
      uImgSize: { value: new THREE.Vector2(imgW, imgH) },
      uFocalPx: { value: focalPx },
      uZMin: { value: zMin },
      uZMax: { value: zMax },
      uAmbient: { value: new THREE.Vector3(tint[0], tint[1], tint[2]) },
      uPCount: { value: portholes.length },
      uP0Pos: { value: new THREE.Vector3(p0.x, p0.y, p0.z) },
      uP0Rad: { value: p0.radius || 0 },
      uP0Dir: { value: new THREE.Vector3(...(p0.beam_dir || [0, 0, 1])) },
      uP0Range: { value: p0.range || 5.0 },
      uP1Pos: { value: new THREE.Vector3(p1.x, p1.y, p1.z) },
      uP1Rad: { value: p1.radius || 0 },
      uP1Dir: { value: new THREE.Vector3(...(p1.beam_dir || [0, 0, 1])) },
      uP1Range: { value: p1.range || 5.0 },
      uWCount: { value: Math.min(windows.length, WINDOW_SLOTS.length) },
      uStormCol: { value: new THREE.Vector3(0, 0, 0) },
    };
    for (const i of LIGHT_SLOTS) {
      const cfg = lightSlots[i];
      uniforms[`uL${i}Pos`] = { value: new THREE.Vector3(...(cfg.pos || [0, 0, -3])) };
      uniforms[`uL${i}Col`] = { value: new THREE.Vector3(0, 0, 0) };
      uniforms[`uL${i}Range`] = { value: cfg.radius || 0 };
    }
    for (const i of WINDOW_SLOTS) {
      const w = winSlots[i];
      const q = w.quad_uv || [[0, 0], [0, 0], [0, 0], [0, 0]];
      uniforms[`uW${i}A`] = { value: new THREE.Vector2(q[0][0], q[0][1]) };
      uniforms[`uW${i}B`] = { value: new THREE.Vector2(q[1][0], q[1][1]) };
      uniforms[`uW${i}C`] = { value: new THREE.Vector2(q[2][0], q[2][1]) };
      uniforms[`uW${i}D`] = { value: new THREE.Vector2(q[3][0], q[3][1]) };
      uniforms[`uW${i}Pos`] = { value: new THREE.Vector3(...(w.center || [0, 0, -10])) };
      uniforms[`uW${i}Dir`] = { value: new THREE.Vector3(...(w.beam_dir || [0, 0, 1])) };
      uniforms[`uW${i}Range`] = { value: w.range || 5.5 };
    }

    roomGeom = new THREE.PlaneGeometry(1, 1, MESH_SEGMENTS_X, MESH_SEGMENTS_Y);
    roomMat = makeRoomMeshMaterial(uniforms, hasGlassMask ? seaMeshes.length : 0);
    roomMesh = new THREE.Mesh(roomGeom, roomMat);
    roomMesh.frustumCulled = false;
    roomMesh.renderOrder = 1;
    scene.add(roomMesh);

    let currentPeople = initialPeople;
    let targets = [];
    let pins = [];
    let updatePeopleFn = () => {};
    let pauseFn = () => {};
    let resumeFn = () => {};

    function attach(layer, buttons, onFailure) {
      const container = layer.parentElement;
      const reduced = matchMedia("(prefers-reduced-motion: reduce)");
      const driftOverride = readDriftOverride();

      let viewW = 1;
      let viewH = 1;
      // Set once the scene is wired up: a resize clears the WebGL buffer, so redraw it
      // when no animation loop is running (reduced motion, or paused behind a dialog).
      let redrawStill = null;

      function syncSize() {
        const rect = container.getBoundingClientRect();
        viewW = Math.max(1, Math.round(rect.width));
        viewH = Math.max(1, Math.round(rect.height));
        renderer.setSize(viewW, viewH, false);
        camera.aspect = viewW / viewH;
        camera.fov = fovForAspect(baseTanY, camera.aspect);
        camera.updateProjectionMatrix();
        if (targets.length || pins.length) layoutHotspots();
        redrawStill?.();
      }
      resizeObserver = new ResizeObserver(syncSize);
      resizeObserver.observe(container);

      function buildTargets(buttonList) {
        const spots = model.hotspots || {};
        targets = buttonList.map(button => {
          const spot = spots[button.dataset.target];
          if (!spot) {
            return { button, offscreenOnly: true };
          }
          const depthZ = spot.depth_z;
          const anchor = new THREE.Vector3(...spot.anchor);
          const poly3D = (spot.polygon || []).map(([px, py]) =>
            unproject2D(px, py, depthZ, imgW, imgH, focalPx)
          );
          return {
            button,
            offscreenOnly: false,
            depthZ,
            anchor,
            poly3D,
          };
        });
      }

      function buildPins(peopleList) {
        for (const { pin } of pins) pin.remove();
        pins = peopleList.flatMap(person => {
          const coords = model.people?.[person.id];
          if (!coords) return [];
          const pin = makePin(person);
          layer.append(pin);
          return [{ pin, pos: new THREE.Vector3(...coords) }];
        });
      }

      buildTargets(buttons);
      buildPins(currentPeople);

      let frame = 0;
      let previous;
      let elapsedMs = 0;
      let targetX = 0;
      let targetY = 0;
      let curX = 0;
      let curY = 0;
      let flashStart = -10;
      let nextQuietFlash = 14 + Math.random() * 10;
      const projVec = new THREE.Vector3();

      function projectToPercent(vec3) {
        projVec.copy(vec3).project(camera);
        return [(projVec.x * 0.5 + 0.5) * 100, (-projVec.y * 0.5 + 0.5) * 100];
      }

      function fitsPolygon(x, y, polygon, radius) {
        let inside = false;
        let [ax, ay] = polygon.at(-1);
        for (const [bx, by] of polygon) {
          const vx = bx - ax;
          const vy = by - ay;
          const lengthSquared = vx * vx + vy * vy;
          const t = lengthSquared ? clamp(((x - ax) * vx + (y - ay) * vy) / lengthSquared, 0, 1) : 0;
          if (Math.hypot(x - ax - t * vx, y - ay - t * vy) < radius) return false;
          if ((ay > y) !== (by > y) && x < ax + ((y - ay) * vx) / vy) inside = !inside;
          ax = bx;
          ay = by;
        }
        return inside;
      }

      function placeMarker(item, dx, dy) {
        const [left, top, right, bottom] = item.box;
        // Allow for the marker's hover scale and ring, plus percentage rounding.
        const radius = item.button.dataset.action === "move" ? 12 : 8;
        const inset = 24 + radius;
        const minX = Math.max(left + radius, inset - dx);
        const maxX = Math.min(right - radius, viewW - inset - dx);
        const minY = Math.max(top + radius, inset - dy);
        const maxY = Math.min(bottom - radius, viewH - inset - dy);
        if (minX > maxX || minY > maxY) return false;

        const x = clamp(item.markerX, minX, maxX);
        const y = clamp(item.markerY, minY, maxY);
        let point = [x, y];
        if (!fitsPolygon(x, y, item.polygon, radius)) {
          // Concave outlines and diagonal edges can put a clamped point outside
          // the object. Search the remaining safe region for the nearest fit.
          const columns = Math.max(1, Math.ceil((maxX - minX) / 4));
          const rows = Math.max(1, Math.ceil((maxY - minY) / 4));
          let bestDistance = Infinity;
          point = null;
          for (let row = 0; row <= rows; row++) {
            const py = minY + row * (maxY - minY) / rows;
            for (let column = 0; column <= columns; column++) {
              const px = minX + column * (maxX - minX) / columns;
              const distance = (px - x) ** 2 + (py - y) ** 2;
              if (distance < bestDistance && fitsPolygon(px, py, item.polygon, radius)) {
                bestDistance = distance;
                point = [px, py];
              }
            }
          }
        }
        if (!point) return false;

        item.button.style.setProperty("--marker-x", (point[0] - left).toFixed(2) + "px");
        item.button.style.setProperty("--marker-y", (point[1] - top).toFixed(2) + "px");
        return point;
      }

      function applyLighting(tSec) {
        const isReduced = reduced.matches;
        for (const i of LIGHT_SLOTS) {
          const cfg = lightSlots[i];
          const colUni = uniforms[`uL${i}Col`].value;
          if (!cfg.radius) {
            colUni.set(0, 0, 0);
            continue;
          }
          const intensity = Number.isFinite(cfg.intensity) ? cfg.intensity : 1.0;
          let s = (cfg.flicker === "warm_sconce" ? 0.34 : 0.28) * intensity;
          if (!isReduced && cfg.flicker === "warm_sconce") {
            const flicker = 1.0
              + 0.055 * Math.sin(tSec * 5.3 + i * 1.7)
              + 0.03 * Math.sin(tSec * 11.7 + 1.3 + i)
              + 0.02 * Math.cos(tSec * 19.1 + i * 2.1);
            s *= flicker;
          } else if (!isReduced && cfg.flicker === "fluorescent_hum") {
            const hum = 1.0
              + 0.02 * Math.sin(tSec * 29.0 + i * 2.3)
              + 0.012 * Math.sin(tSec * 53.0 + i);
            s *= hum;
          }
          colUni.set(s * cfg.color[0], s * cfg.color[1], s * cfg.color[2]);
        }

        let flash = 0;
        if (!isReduced && (portholes.length || windows.length)) {
          if (tSec >= nextQuietFlash) {
            flashStart = tSec;
            nextQuietFlash = tSec + 18 + Math.random() * 14;
          }
          flash = computeLightningFlash(tSec - flashStart);
        }

        const useGlassMask = hasGlassMask && !isReduced;
        uniforms.uUseGlassMask.value = useGlassMask;
        uniforms.uPaintedWindows.value = isReduced;
        uniforms.uSeaTime.value = isReduced ? 0 : tSec;
        uniforms.uSeaFlash.value = flash;
        for (const mesh of seaMeshes) mesh.visible = !useGlassMask && !isReduced;

        for (const mat of seaMats) {
          mat.uniforms.uTime.value = isReduced ? 0 : tSec;
          mat.uniforms.uLightning.value = flash;
        }
        for (const mat of animMats) {
          mat.uniforms.uTime.value = isReduced ? 0 : tSec;
        }

        const lf = flash * 1.85;
        uniforms.uStormCol.value.set(lf * 0.55, lf * 0.82, lf * 1.30);
      }

      function layoutHotspots() {
        camera.position.set(0, 0, 0);
        camera.lookAt(0, 0, targetZ);
        camera.updateMatrixWorld();

        const controls = [];
        const dock = item => {
          const {button} = item;
          item.isEdge = true;
          button.classList.add("stage-edge");
          button.classList.toggle("stage-exit", button.dataset.action === "move");
          for (const prop of ["--clip-poly", "--marker-x", "--marker-y", "z-index"]) {
            button.style.removeProperty(prop);
          }
          controls.push(button);
        };
        for (const item of targets) {
          const { button, offscreenOnly, depthZ, anchor, poly3D } = item;
          button.style.removeProperty("transform");
          item.lastDx = 0;
          item.lastDy = 0;

          if (offscreenOnly) {
            dock(item);
            continue;
          }

          let minX = Infinity;
          let minY = Infinity;
          let maxX = -Infinity;
          let maxY = -Infinity;
          const projectedPoly = new Array(poly3D.length);
          for (let i = 0; i < poly3D.length; i++) {
            const [px, py] = projectToPercent(poly3D[i]);
            projectedPoly[i] = [px, py];
            if (px < minX) minX = px;
            if (px > maxX) maxX = px;
            if (py < minY) minY = py;
            if (py > maxY) maxY = py;
          }
          const cMinX = clamp(minX, 0, 100);
          const cMaxX = clamp(maxX, 0, 100);
          const cMinY = clamp(minY, 0, 100);
          const cMaxY = clamp(maxY, 0, 100);
          const bw = cMaxX - cMinX;
          const bh = cMaxY - cMinY;
          const [ax, ay] = projectToPercent(anchor);
          item.homeAx = ax;
          item.homeAy = ay;
          item.markerX = ax * viewW / 100;
          item.markerY = ay * viewH / 100;
          item.box = [cMinX * viewW / 100, cMinY * viewH / 100, cMaxX * viewW / 100, cMaxY * viewH / 100];
          item.polygon = projectedPoly.map(([x, y]) => [x * viewW / 100, y * viewH / 100]);
          const marker = bw >= 0.25 && bh >= 0.25 && placeMarker(item, 0, 0);
          if (!marker) {
            dock(item);
            continue;
          }

          [item.markerX, item.markerY] = marker;
          item.isEdge = false;
          item.area = bw * bh;
          item.zIndex = 10 + Math.round((10 + depthZ) * 10);
          button.classList.remove("stage-edge", "stage-exit");
          button.style.left = cMinX.toFixed(3) + "%";
          button.style.top = cMinY.toFixed(3) + "%";
          button.style.width = bw.toFixed(3) + "%";
          button.style.height = bh.toFixed(3) + "%";
          button.style.zIndex = String(item.zIndex);

          const polyStr = projectedPoly
            .map(([px, py]) => `${(((px - cMinX) / bw) * 100).toFixed(2)}% ${(((py - cMinY) / bh) * 100).toFixed(2)}%`)
            .join(", ");
          button.style.setProperty("--clip-poly", `polygon(${polyStr})`);
        }
        // Keep smaller inset hotspots (e.g. a glazed viewing panel inside a door) clickable above their container.
        const placed = targets.filter(item => !item.offscreenOnly && !item.isEdge);
        for (const inner of placed) {
          for (const outer of placed) {
            if (inner === outer || inner.area >= outer.area * 0.6) continue;
            const [ox0, oy0, ox1, oy1] = outer.box;
            if (inner.markerX >= ox0 && inner.markerX <= ox1 && inner.markerY >= oy0 && inner.markerY <= oy1) {
              if (inner.zIndex <= outer.zIndex) {
                inner.zIndex = outer.zIndex + 2;
                inner.button.style.zIndex = String(inner.zIndex);
              }
            }
          }
        }
        // Controls outside the safe part of the painting share the bottom strip.
        const spread = Math.min(100 / Math.max(controls.length, 1), MAX_EXIT_SPREAD);
        controls.forEach((button, index) => {
          button.style.left = 50 + (index - (controls.length - 1) / 2) * spread + "%";
          button.style.setProperty("--edge-width", spread + "%");
        });
        for (const item of pins) {
          const [px, py] = projectToPercent(item.pos);
          item.homePx = px;
          item.homePy = py;
          item.lastDx = 0;
          item.lastDy = 0;
          item.lastHidden = px < 0 || px > 100 || py < 0 || py > 100;
          item.pin.hidden = item.lastHidden;
          item.pin.style.left = px.toFixed(3) + "%";
          item.pin.style.top = py.toFixed(3) + "%";
          item.pin.style.removeProperty("transform");
        }
      }

      function projectHotspots() {
        for (const item of targets) {
          if (item.offscreenOnly || item.isEdge) continue;
          const [ax, ay] = projectToPercent(item.anchor);
          const dxPx = ((ax - item.homeAx) / 100) * viewW;
          const dyPx = ((ay - item.homeAy) / 100) * viewH;
          if (Math.abs(dxPx - item.lastDx) < 0.02 && Math.abs(dyPx - item.lastDy) < 0.02) continue;
          // Hold the last safe placement if parallax briefly crops the usable part.
          if (!placeMarker(item, dxPx, dyPx)) continue;
          item.lastDx = dxPx;
          item.lastDy = dyPx;
          item.button.style.transform = `translate3d(${dxPx.toFixed(2)}px, ${dyPx.toFixed(2)}px, 0)`;
        }
        for (const item of pins) {
          const [px, py] = projectToPercent(item.pos);
          const hide = px < 0 || px > 100 || py < 0 || py > 100;
          if (hide !== item.lastHidden) {
            item.lastHidden = hide;
            item.pin.hidden = hide;
          }
          if (!hide) {
            const dxPx = ((px - item.homePx) / 100) * viewW;
            const dyPx = ((py - item.homePy) / 100) * viewH;
            if (Math.abs(dxPx - item.lastDx) >= 0.02 || Math.abs(dyPx - item.lastDy) >= 0.02) {
              item.lastDx = dxPx;
              item.lastDy = dyPx;
              item.pin.style.transform = `translate3d(calc(-50% + ${dxPx.toFixed(2)}px), calc(-50% + ${dyPx.toFixed(2)}px), 0)`;
            }
          }
        }
      }

      function draw() {
        const tSec = elapsedMs / 1000;
        const isReduced = reduced.matches;
        const useTestDrift = driftOverride !== null;
        const swellX = isReduced || useTestDrift
          ? 0
          : SWELL_X_M * (0.75 * Math.sin(tSec * 0.52) + 0.25 * Math.sin(tSec * 1.17 + 0.8));
        const swellY = isReduced || useTestDrift
          ? 0
          : SWELL_Y_M * (0.75 * Math.sin(tSec * 0.83 + 0.4) + 0.25 * Math.sin(tSec * 1.55 + 1.9));
        const scaleX = useTestDrift ? TEST_DRIFT_X_M * driftOverride : POINTER_X_M;
        const scaleY = useTestDrift ? TEST_DRIFT_Y_M * driftOverride : POINTER_Y_M;
        const dx = curX * scaleX + swellX;
        const dy = -curY * scaleY + swellY;
        camera.position.set(dx, dy, 0);
        camera.lookAt(0, 0, targetZ);
        camera.updateMatrixWorld();

        applyLighting(tSec);
        renderer.render(scene, camera);
        projectHotspots();
      }

      function tick(now) {
        frame = 0;
        // Skip display frames until a 30 fps slot is due; the 2 ms slack keeps 60 Hz at exactly every other frame.
        if (previous !== undefined && now - previous < FRAME_INTERVAL_MS - 2) {
          frame = requestAnimationFrame(tick);
          return;
        }
        const delta = previous === undefined ? 0 : Math.min(now - previous, 50);
        previous = now;
        elapsedMs += delta;
        const dampMs = driftOverride !== null ? 90 : 120;
        const alpha = 1 - Math.exp(-delta / dampMs);
        curX += (targetX - curX) * alpha;
        curY += (targetY - curY) * alpha;
        if (Math.abs(targetX - curX) < 0.001) curX = targetX;
        if (Math.abs(targetY - curY) < 0.001) curY = targetY;

        try {
          draw();
        } catch {
          onFailure();
          return;
        }
        frame = requestAnimationFrame(tick);
      }

      // Full-screen dialogs (journal, map, menu) pause rendering; the canvas keeps its last frame.
      let paused = false;
      // A window without focus (another app or browser window in front) also stops the loop.
      let unfocused = false;

      function motionChanged() {
        cancelAnimationFrame(frame);
        frame = 0;
        previous = undefined;
        if (document.hidden || paused || unfocused) return;
        if (reduced.matches) {
          curX = curY = targetX = targetY = elapsedMs = 0;
          try { draw(); } catch { onFailure(); }
        } else {
          frame = requestAnimationFrame(tick);
        }
      }

      function pointerMoved(event) {
        if (reduced.matches) return;
        const rect = container.getBoundingClientRect();
        if (event.clientY > rect.bottom) return;
        targetX = clamp(((event.clientX - rect.left) / rect.width) * 2 - 1, -1, 1);
        targetY = clamp(((event.clientY - rect.top) / rect.height) * 2 - 1, -1, 1);
      }

      function pointerLeft() {
        targetX = 0;
        targetY = 0;
      }

      function onLightning(event) {
        if (event.detail?.room && event.detail.room !== id) return;
        if (reduced.matches || paused) return;
        const tSec = elapsedMs / 1000;
        flashStart = tSec;
        nextQuietFlash = tSec + 20 + Math.random() * 14;
        try { draw(); } catch { onFailure(); }
      }

      updatePeopleFn = ({ buttons: nextButtons, people: nextPeople } = {}) => {
        if (nextButtons) buildTargets(nextButtons);
        if (nextPeople) {
          currentPeople = nextPeople;
          buildPins(currentPeople);
        }
        layoutHotspots();
        try { draw(); } catch { onFailure(); }
      };

      function focusChanged(event) {
        const next = event.type === "blur";
        if (next === unfocused) return;
        unfocused = next;
        motionChanged();
      }

      pauseFn = () => {
        if (paused) return;
        paused = true;
        motionChanged();
      };
      resumeFn = () => {
        if (!paused) return;
        paused = false;
        motionChanged();
      };

      detach = () => {
        cancelAnimationFrame(frame);
        document.removeEventListener("visibilitychange", motionChanged);
        window.removeEventListener("blur", focusChanged);
        window.removeEventListener("focus", focusChanged);
        document.removeEventListener("game:lightning", onLightning);
        reduced.removeEventListener("change", motionChanged);
        container.removeEventListener("pointermove", pointerMoved);
        container.removeEventListener("pointerleave", pointerLeft);
        for (const { pin } of pins) pin.remove();
        for (const { button } of targets) {
          button.style.removeProperty("--clip-poly");
          button.style.removeProperty("--marker-x");
          button.style.removeProperty("--marker-y");
          button.style.removeProperty("z-index");
          button.style.removeProperty("transform");
        }
      };

      layer.prepend(canvas);
      syncSize();
      document.addEventListener("visibilitychange", motionChanged);
      window.addEventListener("blur", focusChanged);
      window.addEventListener("focus", focusChanged);
      document.addEventListener("game:lightning", onLightning);
      reduced.addEventListener("change", motionChanged);
      container.addEventListener("pointermove", pointerMoved);
      container.addEventListener("pointerleave", pointerLeft);
      canvas.addEventListener("webglcontextlost", onFailure, { once: true });
      redrawStill = () => {
        if (frame) return;
        try { draw(); } catch { onFailure(); }
      };
      draw();
      motionChanged();
    }

    return {
      attach,
      update(next) {
        updatePeopleFn(next);
      },
      pause() {
        pauseFn();
      },
      resume() {
        resumeFn();
      },
      destroy,
    };
  } catch (err) {
    destroy();
    throw err;
  }
}
