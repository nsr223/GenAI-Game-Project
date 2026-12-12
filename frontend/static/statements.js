// Pre-recorded voices for the fixed NPC statements (audio/statements.json).
// A line is voiced only when its text appears exactly (quotes and spacing ignored) in what the
// player reads, so a reworded statement in data/interactions.yaml stays silent instead of
// playing an outdated take. Playback goes through audio.js (window.gameSpeech).

let lines = null;
const manifest = fetch("/static/audio/statements.json")
  .then(r => (r.ok ? r.json() : null))
  .then(data => { lines = data; return data; })
  .catch(() => null);

const RECORDED = /^Statement recorded · /;

export function normalize(text) {
  return String(text || "")
    .replace(RECORDED, "")
    .replace(/[“”"]/g, "")
    .replace(/\s+/g, " ")
    .trim();
}

// The recorded line for this NPC whose wording matches one of the texts, or null.
export function lineFor(npc, ...texts) {
  if (!lines) return null;
  const wanted = new Set(texts.map(normalize).filter(Boolean));
  return lines.lines.find(line => line.npc === npc && wanted.has(normalize(line.text))) || null;
}

export async function speak(line) {
  await manifest;
  if (!line || !window.gameSpeech) return null;
  return window.gameSpeech.speak(line.file, {volume: lines?.volume ?? 1, musicDuck: lines?.music_duck ?? 0.6});
}

export function hush() {
  window.gameSpeech?.hush();
}

export const ready = manifest;
