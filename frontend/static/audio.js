// Game audio: music, room ambience, sound effects and the "thinking" hum.
// Self-contained: it reads /static/audio/audio.json and reacts to what the UI already shows,
// so the dialogue, scene and case code need no audio calls. Other code may still call
// window.gameAudio.play("<sfx name>") for events the DOM does not reveal.

const base = "/static/audio/";
const el = id => document.getElementById(id);
let manifest, ctx, master, musicBus, ambienceBus, sfxBus, lineBus;
const buffers = new Map();
let muted = false;
try { muted = localStorage.getItem("audio.muted") === "1"; } catch { /* storage off: default on */ }

function load(file) {
  if (!buffers.has(file)) {
    buffers.set(file, fetch(base + file)
      .then(r => { if (!r.ok) throw new Error(file); return r.arrayBuffer(); })
      .then(data => ctx.decodeAudioData(data))
      .catch(() => null));
  }
  return buffers.get(file);
}

function ramp(param, value, seconds) {
  const now = ctx.currentTime;
  param.cancelScheduledValues(now);
  param.setValueAtTime(param.value, now);
  param.linearRampToValueAtTime(value, now + seconds);
}

// A looping or one-off source with its own gain, faded in and out.
async function voice(file, bus, {loop = false, volume = 1, fadeIn = 0.02} = {}) {
  const buffer = await load(file);
  if (!buffer) return null;
  const source = ctx.createBufferSource();
  const gain = ctx.createGain();
  source.buffer = buffer;
  source.loop = loop;
  gain.gain.value = 0;
  source.connect(gain).connect(bus);
  source.start();
  ramp(gain.gain, volume, fadeIn);
  return {
    source, gain,
    stop(fade = 0.4) {
      ramp(gain.gain, 0, fade);
      source.stop(ctx.currentTime + fade + 0.05);
    }
  };
}

// ---- recorded NPC statements -----------------------------------------------
// statements.js plays the pre-recorded voice of a fixed NPC statement. One line at a time:
// a new line or hush() cuts the current one. Music dips while a line is spoken.
let speech = null;
async function speak(file, {volume = 1, musicDuck = 0.6} = {}) {
  hush(0.15);
  if (!ctx || muted || !file) return null;
  if (ctx.state === "suspended") await ctx.resume().catch(() => {});
  const handle = await voice(file, sfxBus, {volume, fadeIn: 0.03});
  if (!handle) return null;
  speech = handle;
  ramp(musicBus.gain, musicDuck, 0.5);
  const ended = new Promise(resolve => {
    handle.source.onended = () => {
      if (speech === handle) { speech = null; ramp(musicBus.gain, 1, 1.2); }
      resolve();
    };
  });
  return {ended, stop: fade => handle.stop(fade ?? 0.2)};
}
function hush(fade = 0.25) {
  if (!speech) return;
  speech.stop(fade);
  speech = null;
  ramp(musicBus.gain, 1, 1.2);
}
window.gameSpeech = {speak, hush, speaking: () => Boolean(speech)};

// ---- music --------------------------------------------------------------
let currentMusic = null, currentTrack = null, musicTicket = 0;
async function music(name, fade = 1.5) {
  if (!manifest || name === currentTrack) return;
  currentTrack = name;
  const ticket = ++musicTicket;
  currentMusic?.stop(fade);
  currentMusic = null;
  const track = manifest.music[name];
  if (!track) return;
  const next = track.zones
    ? await zonedMusic(track, fade)
    : await voice(track.file, musicBus, {loop: track.loop, volume: track.volume, fadeIn: fade});
  if (ticket !== musicTicket) { next?.stop(0.1); return; }
  currentMusic = next;
  // The title theme hands over to the investigation loop once it has played through.
  if (name === "title" && next) next.source.onended = () => { if (currentTrack === "title") music("investigation"); };
}

// Area variations of one theme: every version starts at the same instant and loops in sync,
// only the current area's version is audible, and changing area crossfades between them,
// so the tune carries on and only the arrangement changes.
function zoneFor(track, roomId) {
  return track.rooms?.[roomId] || "base";
}
async function zonedMusic(track, fade) {
  const files = {base: track.file, ...track.zones};
  const names = Object.keys(files);
  const buffers = await Promise.all(names.map(n => load(files[n])));
  const startAt = ctx.currentTime + 0.05;
  const layers = {};
  names.forEach((n, i) => {
    if (!buffers[i]) return;
    const source = ctx.createBufferSource();
    const gain = ctx.createGain();
    source.buffer = buffers[i];
    source.loop = true;
    gain.gain.value = 0;
    source.connect(gain).connect(musicBus);
    source.start(startAt);
    layers[n] = {source, gain};
  });
  let active = null;
  const handle = {
    zoned: true,
    get zone() { return active; },
    setZone(zone, seconds = track.crossfade_s ?? 3) {
      if (!layers[zone]) zone = "base";
      if (zone === active) return;
      active = zone;
      for (const [n, layer] of Object.entries(layers)) ramp(layer.gain.gain, n === zone ? track.volume : 0, seconds);
    },
    stop(seconds = 0.4) {
      for (const layer of Object.values(layers)) {
        ramp(layer.gain.gain, 0, seconds);
        layer.source.stop(ctx.currentTime + seconds + 0.05);
      }
    },
  };
  handle.setZone(zoneFor(track, document.body.dataset.room), fade);
  return handle;
}

// ---- ambience -----------------------------------------------------------
const baseLayers = [];
let roomLayers = [], roomKey = null, roomTicket = 0;
// A room entry is a file, or a list of files / {file, volume} objects (e.g. the room's
// ambience plus detail layers matching the 3D stage: radar, fluorescent buzz, beeps, water).
function roomEntries(roomId, amb) {
  const entry = amb.rooms[roomId];
  const list = entry == null ? [] : Array.isArray(entry) ? entry : [entry];
  return list.map(e => typeof e === "string" ? {file: e, volume: amb.volume} : {file: e.file, volume: e.volume ?? amb.volume});
}
async function ambience(roomId) {
  if (!manifest) return;
  const amb = manifest.ambience;
  if (!baseLayers.length) {
    for (const file of amb.base) baseLayers.push(voice(file, ambienceBus, {loop: true, volume: amb.volume, fadeIn: 2}));
  }
  const entries = roomEntries(roomId, amb);
  const key = JSON.stringify(entries);
  if (key === roomKey) return;
  roomKey = key;
  const ticket = ++roomTicket;
  for (const layer of roomLayers) layer?.stop(1.2);
  roomLayers = [];
  const started = await Promise.all(entries.map(e => voice(e.file, ambienceBus, {loop: true, volume: e.volume, fadeIn: 1.2})));
  if (ticket !== roomTicket) { for (const layer of started) layer?.stop(0.3); return; }
  roomLayers = started;
}

// ---- one-shot effects ---------------------------------------------------
// A sound never overlaps itself: playing it again (e.g. footsteps when the player changes
// room twice in quick succession) quickly fades out the copy still playing and starts anew.
const playing = new Map();
let playTicket = 0;
async function play(name, volumeScale = 1) {
  const fx = manifest?.sfx[name];
  if (!ctx || !fx) return;
  const ticket = ++playTicket;
  playing.get(name)?.handle?.stop(0.04);
  playing.set(name, {ticket, handle: null});
  const handle = await voice(fx.file, sfxBus, {volume: fx.volume * volumeScale});
  if (playing.get(name)?.ticket !== ticket) { handle?.stop(0.04); return; }  // superseded while loading
  playing.set(name, {ticket, handle});
  if (handle) handle.source.onended = () => { if (playing.get(name)?.ticket === ticket) playing.delete(name); };
}

// Inspecting an object: a sound that fits what it is, chosen from its name.
function inspectSound(label) {
  const rules = manifest?.inspect || [];
  const name = (label || "").toLowerCase();
  const hit = rules.find(r => r.match.some(word => name.includes(word)));
  return hit ? hit.sfx : manifest?.inspect_default;
}

// ---- random storm and ship events ----------------------------------------
// Thunder, hull groans and radio bursts at irregular intervals, weighted by room,
// so the ship keeps moving around the player without any game code calling them.
let eventTimer = null;
function scheduleEvent() {
  clearTimeout(eventTimer);
  const cfg = manifest?.random_events;
  if (!cfg) return;
  const [lo, hi] = cfg.interval_s;
  eventTimer = setTimeout(() => {
    const room = document.body.dataset.room;
    const quiet = humActive || !el("title-screen")?.hidden || !el("ending")?.hidden || el("cutscene")?.open || !room;
    if (!quiet) {
      const options = cfg.events.map(e => ({...e, weight: (e.rooms?.[room] ?? e.weight)})).filter(e => e.weight > 0);
      let pick = Math.random() * options.reduce((sum, e) => sum + e.weight, 0);
      const chosen = options.find(e => (pick -= e.weight) < 0);
      if (chosen) {
        const volumeScale = chosen.volume_by_room?.[room] ?? 1;
        if (chosen.sfx === "thunder") {
          document.dispatchEvent(new CustomEvent("game:lightning", {detail: {room}}));
          setTimeout(() => play(chosen.sfx, volumeScale), 250);
        } else {
          play(chosen.sfx, volumeScale);
        }
      }
    }
    scheduleEvent();
  }, (lo + Math.random() * (hi - lo)) * 1000);
}

// ---- journal and conversation results ----------------------------------
// player.js announces every new result; new entries get a pen scratch, new evidence a chime.
document.addEventListener("game:result", ({detail: result}) => {
  const kinds = new Set((result?.events || []).map(e => e.type));
  if (kinds.has("evidence_collected")) play("evidence_found");
  if (kinds.has("evidence_collected") || kinds.has("claim_recorded") || kinds.has("lead_added")) {
    setTimeout(() => play("pen_scratch"), kinds.has("evidence_collected") ? 700 : 0);
  }
  if (kinds.has("evidence_reviewed")) play("journal_open");
});

// ---- clicks the UI already handles --------------------------------------
const clickSounds = [
  ["#new-game, #ending-new", "new_game"],
  [".pin-control, #compare-open, #topics-toggle, #evidence-toggle, #case-back, #case-next, #decision-cancel, #close-journal", "ui_click"],
];
document.addEventListener("click", event => {
  if (!ctx) return;
  const hotspot = event.target.closest(".hotspot");
  if (hotspot) {
    if (hotspot.classList.contains("locked")) play("locked_hint");
    else if (hotspot.dataset.action === "inspect") play(inspectSound(hotspot.querySelector(".hotspot-label")?.textContent));
    return;
  }
  for (const [selector, name] of clickSounds) {
    if (!event.target.closest(selector)) continue;
    if (name === "new_game") {
      play("ui_click");
      play("opening");
      music("investigation", 2.5);
    } else play(name);
    return;
  }
});

// ---- thinking sounds ----------------------------------------------------
// While "<name> is thinking…" is visible, short "hmm"/"uhh" clips play in random order with
// pauses between them, so the sound lasts exactly as long as the model needs without one held note.
let hum = null, humTimer = null, humActive = false, lastClip = null;
function speakerClips() {
  const src = el("portrait")?.querySelector("img")?.getAttribute("src") || "";
  const id = src.split("/").pop().replace(".webp", "");
  const t = manifest?.thinking;
  return t?.voices[t.speakers[id]] || t?.voices[t.default] || [];
}
async function nextHum() {
  const t = manifest.thinking;
  const clips = speakerClips();
  if (!humActive || !clips.length) return;
  const pool = clips.length > 1 ? clips.filter(c => c !== lastClip) : clips;
  lastClip = pool[Math.floor(Math.random() * pool.length)];
  const current = await voice(lastClip, sfxBus, {volume: t.volume, fadeIn: 0.03});
  if (!humActive) { current?.stop(0.1); return; }
  hum = current;
  if (!current) return;
  current.source.onended = () => {
    if (hum !== current || !humActive) return;
    hum = null;
    const [lo, hi] = t.gap_ms;
    humTimer = setTimeout(nextHum, lo + Math.random() * (hi - lo));
  };
}
function startHum() {
  const t = manifest?.thinking;
  if (!ctx || !t || humActive) return;
  humActive = true;
  // Quick replies stay silent; the sounds only start once the wait is noticeable.
  humTimer = setTimeout(nextHum, t.delay_ms);
}
function stopHum() {
  humActive = false;
  clearTimeout(humTimer); humTimer = null;
  hum?.stop(0.2); hum = null;
}

// ---- cutscene voice lines -------------------------------------------------
// cutscene.js plays one pre-generated line at a time. Returns null when nothing will sound
// (no audio yet, muted, file missing), so the cutscene falls back to a reading time.
async function line(file) {
  if (!ctx || muted || !file) return null;
  if (ctx.state === "suspended") await ctx.resume().catch(() => {});
  const handle = await voice(file, lineBus, {volume: manifest?.cutscene?.voice_volume ?? 1, fadeIn: 0.03});
  if (!handle) return null;
  return {
    ended: new Promise(resolve => { handle.source.onended = resolve; }),
    stop: fade => handle.stop(fade ?? 0.2),
  };
}
// Music and ship sounds sit under the voices while a cutscene runs.
function duck() {
  if (!ctx) return;
  const on = el("cutscene")?.open;
  const c = manifest?.cutscene || {};
  ramp(musicBus.gain, on ? (c.music_duck ?? 0.4) : 1, on ? 0.8 : 1.5);
  ramp(ambienceBus.gain, on ? (c.ambience_duck ?? 0.35) : (el("title-screen").hidden ? 1 : 0), on ? 0.8 : 1.5);
}

// ---- wiring to the UI ---------------------------------------------------
function watch(node, attributes, callback) {
  if (node) new MutationObserver(callback).observe(node, {attributes: true, attributeFilter: attributes});
}

function currentScreen() {
  if (el("cutscene")?.open) return manifest?.cutscene?.music?.[el("cutscene").dataset.scene] || "accusation";
  if (!el("title-screen").hidden) return "title";
  if (el("ending") && !el("ending").hidden) return el("ending").dataset.outcome === "substantiated" ? "ending" : "ending_wrong";
  if (el("case-file")?.open || el("decision")?.open) return "accusation";
  // The title theme opens every session and hands over to the investigation loop when it ends.
  return currentTrack === null || currentTrack === "title" ? "title" : "investigation";
}

function syncMusic() { music(currentScreen()); }

async function start() {
  if (ctx) return;
  ctx = new AudioContext();
  master = ctx.createGain();
  master.gain.value = muted ? 0 : 1;
  master.connect(ctx.destination);
  [musicBus, ambienceBus, sfxBus, lineBus] = [0, 1, 2, 3].map(() => { const g = ctx.createGain(); g.connect(master); return g; });
  ambienceBus.gain.value = el("title-screen").hidden ? 1 : 0;
  if (el("cutscene")?.open) duck();
  manifest = await fetch(base + "audio.json").then(r => r.json()).catch(() => null);
  if (!manifest) return;
  syncMusic();
  if (document.body.dataset.room) ambience(document.body.dataset.room);
  scheduleEvent();
}

function toggle() {
  // Before the first gesture the page is silent whatever the setting says, so the first press
  // of a sound button means "let me hear it": it unlocks audio and leaves sound on.
  if (!ctx && !muted) { start(); return; }
  muted = !muted;
  try { localStorage.setItem("audio.muted", muted ? "1" : "0"); } catch { /* not persisted */ }
  if (ctx) ramp(master.gain, muted ? 0 : 1, 0.2);
  showState();
  start();
  wake();
}

// Browsers and phones can suspend audio (autoplay rules, switching apps, locking the screen).
// Any later gesture or coming back to the tab resumes it.
function wake() {
  if (ctx && ctx.state !== "running" && !muted) ctx.resume().catch(() => {});
}

// The toggle lives in the HUD dock as a glyph button (aria-pressed carries on/off).
const button = document.createElement("button");
button.type = "button";
button.id = "sound-toggle";
button.setAttribute("aria-label", "Sound");
const tip = document.createElement("span");
tip.className = "tip";
tip.setAttribute("aria-hidden", "true");
button.innerHTML = '<svg class="glyph" viewBox="0 0 24 24" aria-hidden="true"><path d="M9 18.5V5.5l10-2v12.5"/>' +
  '<circle cx="6.5" cy="18.5" r="2.5"/><circle cx="16.5" cy="16" r="2.5"/></svg>';
button.append(tip);
function showState() {
  tip.textContent = muted ? "Sound off" : "Sound on";
  button.setAttribute("aria-pressed", String(!muted));
  el("title-sound").setAttribute("aria-pressed", String(!muted));
  el("title-sound").textContent = muted ? "Sound off" : "Sound on";
}
showState();
button.onclick = toggle;
el("title-sound").onclick = toggle;
el("title-begin").addEventListener("click", start);
const dock = document.querySelector(".hud-dock");
if (dock) dock.prepend(button);
else {
  button.style.cssText = "position:fixed;right:1rem;bottom:1rem;z-index:50;";
  document.body.append(button);
}

// Browsers only allow sound after a user gesture. Sound buttons are left to toggle(), so the
// gesture that unlocks audio is not also counted as switching it off.
const soundButtons = "#title-sound, #sound-toggle, #opt-sound";
function unlock(event) {
  if (event.target?.closest?.(soundButtons)) return;
  start();
  wake();
}
for (const type of ["pointerdown", "pointerup", "touchend", "keydown"]) addEventListener(type, unlock, {capture: true});
document.addEventListener("visibilitychange", () => { if (!document.hidden) wake(); });

let lastRoom = document.body.dataset.room;
new MutationObserver(() => {
  const roomId = document.body.dataset.room;
  if (roomId === lastRoom) return;
  if (lastRoom && roomId) play("move_room");
  lastRoom = roomId;
  if (!ctx) return;
  ambience(roomId);
  syncMusic();
  if (currentMusic?.zoned) currentMusic.setZone(zoneFor(manifest.music[currentTrack], roomId));
}).observe(document.body, {attributes: true, attributeFilter: ["data-room"]});

watch(el("thinking"), ["hidden"], () => (el("thinking").hidden ? stopHum() : startHum()));
watch(el("dialogue"), ["open"], () => { if (el("dialogue").open) play("chair_scrape"); else stopHum(); });
watch(el("case-file"), ["open"], () => { if (el("case-file").open && currentTrack !== "accusation") play("accusation_open"); syncMusic(); });
watch(el("decision"), ["open"], syncMusic);
watch(el("ending"), ["hidden", "data-outcome"], syncMusic);
watch(el("cutscene"), ["open"], () => { duck(); syncMusic(); });
watch(el("cutscene"), ["data-scene"], syncMusic);
watch(el("title-screen"), ["hidden"], () => {
  if (ctx && !el("cutscene")?.open) ramp(ambienceBus.gain, el("title-screen").hidden ? 1 : 0, 0.3);
  syncMusic();
});
watch(el("journal"), ["open"], () => { if (el("journal").open) play("journal_open"); });

// state() is for debugging and tests: the current music track and, for area music, the audible version.
window.gameAudio = {play, music, toggle, line, state: () => ({track: currentTrack, zone: currentMusic?.zone ?? null})};
