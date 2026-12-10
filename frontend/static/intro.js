// Opening film: plays the intro shots full-screen when a new case begins (hud.js calls playIntro).
// Two <video> elements take turns, so the next shot is already buffered when the current one ends.
// UI only: it never talks to the engine and never changes game state.

const CLIPS = ["01_vessel_in_storm", "02_bridge", "03_lab_corridor", "04_room_b"]
  .map(name => `/static/intro/${name}.mp4`);
const FADE = 450;  // ms, intro fade in/out and the cut between shots

const el = id => document.getElementById(id);
const intro = el("intro");
const skip = el("intro-skip");
const videos = [...intro.querySelectorAll("video")];
const reducedMotion = matchMedia("(prefers-reduced-motion: reduce)");
// The game's sound toggle (audio.js keeps the title button in step with it).
const soundOff = () => el("title-sound")?.getAttribute("aria-pressed") === "false";

function load(video, src) {
  video.muted = soundOff();
  video.src = src;
  video.load();
}

async function start(video) {
  video.muted = soundOff();
  try {
    await video.play();
  } catch {
    // Autoplay with sound refused: play silently rather than stall the opening.
    video.muted = true;
    await video.play();
  }
}

// Plays every shot once. Calls reveal() while the film still covers the screen, then fades out.
// Resolves true when the film ran (or was skipped), false when it was not shown at all.
export async function playIntro(reveal) {
  if (reducedMotion.matches || !intro || !videos.length) return false;
  let finish, finished = false;
  const done = new Promise(resolve => { finish = resolve; });
  const end = () => { finished = true; finish(); };
  const onKey = event => {
    if (event.key === "Escape") { event.preventDefault(); event.stopPropagation(); end(); }
  };

  intro.hidden = false;
  intro.dataset.shot = "0";
  addEventListener("keydown", onKey, {capture: true});
  skip.addEventListener("click", end, {once: true});
  skip.focus({preventScroll: true});
  intro.animate({opacity: [0, 1]}, {duration: FADE, easing: "ease"});

  load(videos[0], CLIPS[0]);
  if (CLIPS.length > 1) load(videos[1], CLIPS[1]);

  (async () => {
    for (let shot = 0; shot < CLIPS.length; shot++) {
      const video = videos[shot % 2];
      const other = videos[(shot + 1) % 2];
      intro.dataset.shot = String(shot);
      video.classList.add("showing");
      other.classList.remove("showing");
      const ended = new Promise(resolve => {
        video.onended = resolve;
        video.onerror = resolve;  // a missing shot is skipped, never blocks the game
      });
      if (finished) return;
      try { await start(video); } catch { /* unplayable: fall through to the next shot */ }
      if (!video.error && !finished) await Promise.race([ended, done]);
      if (finished) return;
      // Queue the shot after next into the element that just finished.
      if (shot + 2 < CLIPS.length) load(video, CLIPS[shot + 2]);
    }
    end();
  })();

  await done;
  removeEventListener("keydown", onKey, {capture: true});
  for (const video of videos) video.pause();
  reveal();
  await intro.animate({opacity: [1, 0]}, {duration: FADE, easing: "ease"}).finished;
  intro.hidden = true;
  delete intro.dataset.shot;
  for (const video of videos) {
    video.classList.remove("showing");
    video.removeAttribute("src");
    video.load();  // release the buffered shots
  }
  return true;
}
