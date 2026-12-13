// Voiced cutscenes: the opening before control begins in Room B, and one ending per accusation
// outcome. Script, pictures and pre-generated voice lines come from /static/cutscenes.json;
// nothing is synthesised at runtime. UI only: it never talks to the engine or changes game state.
//
// Each line shows its picture and subtitle and plays its voice clip through window.gameAudio.
// Without sound (muted, audio blocked or a clip missing) the line stays up for a reading time.
// Click, Enter or Space moves to the next line; Esc or "Skip" ends the scene.
// The opening plays once per new investigation, the ending once when the case is closed;
// "Replay opening" in the menu plays it again.

const el = id => document.getElementById(id);
const dialog = el("cutscene");
const picture = el("cutscene-art");
const speakerName = el("cutscene-speaker");
const subtitle = el("cutscene-text");
const skip = el("cutscene-skip");
const SEEN_KEY = "cutscene.seen";
const reducedMotion = matchMedia("(prefers-reduced-motion: reduce)");
// Browser tests drive the game under WebDriver; they opt in with localStorage "cutscene.autoplay" = "on".
const autoplay = (() => {
  try {
    const setting = localStorage.getItem("cutscene.autoplay");
    return setting ? setting === "on" : !navigator.webdriver;
  } catch { return !navigator.webdriver; }
})();

let script = null;
const loaded = fetch("/static/cutscenes.json").then(r => r.json()).then(data => (script = data)).catch(() => null);

// Preview links (/?cutscene=<name>) play only the named scene, never the automatic opening or ending.
const preview = new URLSearchParams(location.search).get("cutscene");
let playing = null;    // {advance(), stop()} while a scene runs
let pendingIntro = null;

function seen() {
  try { return JSON.parse(localStorage.getItem(SEEN_KEY)) || {}; } catch { return {}; }
}
function markSeen(caseId, name) {
  if (!caseId) return;
  const all = seen();
  all[caseId] = [...new Set([...(all[caseId] || []), name])];
  // Keep only the latest few investigations.
  const kept = Object.fromEntries(Object.entries(all).slice(-5));
  try { localStorage.setItem(SEEN_KEY, JSON.stringify(kept)); } catch { /* replays next time */ }
}
function wasSeen(caseId, name) {
  return Boolean(caseId) && (seen()[caseId] || []).includes(name);
}

function readingTime(text) {
  return Math.min(12000, 1600 + text.split(/\s+/).length * 330);
}

// One line: resolves when the clip ends (plus a short beat), the reading time passes or the player advances.
function showLine(line) {
  return new Promise(resolve => {
    let done = false, clip = null, timer = null;
    const finish = () => {
      if (done) return;
      done = true;
      clearTimeout(timer);
      clip?.stop(0.15);
      resolve();
    };
    playing.advance = finish;
    if (picture.getAttribute("src") !== "/static/art/" + line.image) {
      picture.src = "/static/art/" + line.image;
      if (!reducedMotion.matches) picture.animate({opacity: [0.2, 1]}, {duration: 700, easing: "ease-out"});
    }
    const name = script.speakers[line.speaker] || "";
    speakerName.textContent = name;
    speakerName.hidden = !name;
    dialog.dataset.speaker = line.speaker;
    subtitle.textContent = line.text;
    if (!reducedMotion.matches) subtitle.animate({opacity: [0, 1]}, {duration: 300, easing: "ease-out"});
    Promise.resolve(window.gameAudio?.line?.(line.audio)).then(handle => {
      if (done) { handle?.stop(0); return; }
      clip = handle;
      if (handle) handle.ended.then(() => { timer = setTimeout(finish, 650); });
      else timer = setTimeout(finish, readingTime(line.text));
    });
  });
}

export async function play(name) {
  await loaded;
  const scene = script?.cutscenes?.[name];
  if (!scene || playing) return false;
  let stopped = false;
  playing = {advance() {}, stop() { stopped = true; this.advance(); }};
  dialog.dataset.scene = name;
  el("cutscene-label").textContent = scene.label || "";
  picture.removeAttribute("src");
  if (!dialog.open) dialog.showModal();
  skip.focus({preventScroll: true});
  for (const line of scene.lines) {
    if (stopped) break;
    await showLine(line);
  }
  if (!reducedMotion.matches && dialog.open) {
    await dialog.animate({opacity: [1, 0]}, {duration: 450, easing: "ease"}).finished.catch(() => {});
  }
  dialog.close();
  playing = null;
  document.dispatchEvent(new CustomEvent("game:cutscene-ended", {detail: {name}}));
  return true;
}

function titleShown() { return !el("title-screen").hidden; }

async function playIntro() {
  const caseId = pendingIntro;
  if (!caseId || preview || titleShown() || playing) return;
  pendingIntro = null;
  markSeen(caseId, "intro");
  await play("intro");
  el("room")?.focus({preventScroll: true});
}

// ---- controls ----------------------------------------------------------------
skip.addEventListener("click", event => { event.stopPropagation(); playing?.stop(); });
dialog.addEventListener("cancel", event => { event.preventDefault(); playing?.stop(); });
dialog.addEventListener("click", event => { if (!event.target.closest("#cutscene-skip")) playing?.advance(); });
dialog.addEventListener("keydown", event => {
  if (event.key === "Enter" || event.key === " ") {
    event.preventDefault();
    playing?.advance();
  }
});

// ---- triggers ----------------------------------------------------------------
document.addEventListener("game:result", ({detail: result}) => {
  if (!autoplay || preview || !result) return;
  if (result.view?.turn === 0 && !result.ending && !wasSeen(result.case, "intro")) {
    pendingIntro = result.case;
    playIntro();
  }
  if (result.case_feedback && !result.ending) {
    const attempt = `case_feedback_${result.view.turn}`;
    if (!wasSeen(result.case, attempt)) {
      markSeen(result.case, attempt);
      play("ending_inconclusive").then(played => {
        if (played && el("dialogue")?.open) el("reaction")?.focus({preventScroll: true});
      });
    }
  }
  const ending = {substantiated: "ending_substantiated", inconclusive: "ending_inconclusive"}[result.outcome];
  if (ending && result.ending && !wasSeen(result.case, ending)) {
    markSeen(result.case, ending);
    play(ending).then(played => { if (played) el("ending-title")?.focus({preventScroll: true}); });
  }
});
// A fresh investigation opens behind the title screen; the intro follows "Begin investigation".
new MutationObserver(playIntro).observe(el("title-screen"), {attributes: true, attributeFilter: ["hidden"]});

el("replay-intro")?.addEventListener("click", () => {
  el("resume")?.click();
  play("intro");
});

// Preview link for the team: /?cutscene=intro | ending_substantiated | ending_inconclusive.
// Browsers only allow sound after a click, so the scene waits for one.
if (preview) {
  loaded.then(() => {
    const scene = script?.cutscenes?.[preview];
    if (!scene) return;
    const start = () => { removeEventListener("pointerdown", start, true); removeEventListener("keydown", start, true); play(preview); };
    addEventListener("pointerdown", start, {capture: true, once: true});
    addEventListener("keydown", start, {capture: true, once: true});
    const hint = document.createElement("p");
    hint.className = "cutscene-preview-hint";
    hint.textContent = "Cutscene preview: click anywhere to play “" + (scene.label || preview) + "”.";
    document.body.append(hint);
    document.addEventListener("game:cutscene-ended", () => hint.remove(), {once: true});
    addEventListener("pointerdown", () => hint.remove(), {capture: true, once: true});
  });
}

// For debugging and tests.
window.gameCutscene = {play, playing: () => Boolean(playing), skip: () => playing?.stop()};
