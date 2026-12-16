// Floating HUD: Options drawer, arrival title card, marker style, text size, fullscreen,
// stage pause while full-screen dialogs are open, the observation caption with its session
// notes, new-entry toasts, and Space-to-reveal nameplates.
// UI only: it never talks to the engine and never changes game state.
import {refreshLabels, setReveal, setStagePaused} from "./scene.js";
import {startPendingIntro} from "./cutscene.js";

const el = id => document.getElementById(id);
const root = document.documentElement;
const options = el("options");
const titleScreen = el("title-screen");
const titleBegin = el("title-begin");
const titleBackground = [document.querySelector(".hud"), el("investigation"), el("ending")];
const titleSeenKey = "hud.title-dismissed";
const pill = document.querySelector(".room-pill");
const titleCard = document.querySelector(".title-card");
const reducedMotion = matchMedia("(prefers-reduced-motion: reduce)");
const PAUSING_DIALOGS = "#journal[open], #ship-map-dialog[open], #options[open], #case-file[open], #cutscene[open]";

function remember(key, value) {
  try { localStorage.setItem("hud." + key, value); } catch { /* preference lasts for this page only */ }
}
function recall(key) {
  try { return localStorage.getItem("hud." + key); } catch { return null; }
}
function editing(target) {
  return target instanceof Element && target.closest("input, textarea, select, [contenteditable]:not([contenteditable=false])");
}

// ---- opening screen ----------------------------------------------------------
export function showTitle() {
  titleScreen.hidden = false;
  for (const layer of titleBackground) layer.inert = true;
  syncPause();
  titleBegin.focus({preventScroll: true});
}

export function showFreshTitle() {
  try { if (sessionStorage.getItem(titleSeenKey)) return; } catch { /* storage unavailable */ }
  showTitle();
}

titleBegin.addEventListener("click", async () => {
  if (titleScreen.classList.contains("leaving")) return;
  titleScreen.classList.add("leaving");
  // Fade the artwork and copy while the title's solid background still covers the room.
  const fades = reducedMotion.matches ? [] : [...titleScreen.querySelectorAll(".title-art, .title-copy")]
    .map(layer => layer.animate({opacity: [1, 0]}, {duration: 280, easing: "ease", fill: "forwards"}));
  await Promise.allSettled(fades.map(fade => fade.finished));
  const introOpened = await startPendingIntro();
  titleScreen.hidden = true;
  for (const fade of fades) fade.cancel();
  titleScreen.classList.remove("leaving");
  try { sessionStorage.setItem(titleSeenKey, "1"); } catch { /* storage unavailable */ }
  for (const layer of titleBackground) layer.inert = false;
  syncPause();
  if (!introOpened) el(el("ending").hidden ? "room" : "ending-title").focus({preventScroll: true});
});

// Keep in-game shortcuts from opening a dialog above the title. Native buttons still activate.
document.addEventListener("keydown", event => {
  if (!titleScreen.hidden) event.stopPropagation();
  if (event.key.toLowerCase() !== "f" || event.defaultPrevented || event.repeat || event.isComposing ||
      event.ctrlKey || event.metaKey || event.altKey || editing(event.target) ||
      titleScreen.classList.contains("leaving") || !document.fullscreenEnabled) return;
  event.preventDefault();
  toggleFullscreen();
}, {capture: true});

// ---- segmented preferences: hotspot markers and text size -----------------
function segmented(group, key, attribute, fallback) {
  const buttons = [...group.querySelectorAll("button[data-value]")];
  const apply = value => {
    if (!buttons.some(b => b.dataset.value === value)) value = fallback;
    root.dataset[attribute] = value;
    for (const b of buttons) b.setAttribute("aria-pressed", String(b.dataset.value === value));
  };
  for (const b of buttons) b.addEventListener("click", () => { apply(b.dataset.value); remember(key, b.dataset.value); });
  apply(recall(key) || fallback);
}
segmented(el("opt-markers"), "markers", "markers", "subtle");
el("opt-markers").addEventListener("click", () => refreshLabels());
segmented(el("opt-text"), "text", "text", "M");

// ---- sound: mirrors the dock toggle that audio.js owns ----------------------
const soundSwitch = el("opt-sound");
function syncSound() {
  const toggle = el("sound-toggle");
  soundSwitch.disabled = !toggle;
  soundSwitch.setAttribute("aria-checked", toggle?.getAttribute("aria-pressed") === "true" ? "true" : "false");
}
soundSwitch.addEventListener("click", () => { el("sound-toggle")?.click(); syncSound(); });

// ---- fullscreen ------------------------------------------------------------
const fullscreenSwitch = el("opt-fullscreen");
fullscreenSwitch.disabled = !document.fullscreenEnabled;
function syncFullscreen() { fullscreenSwitch.setAttribute("aria-checked", String(Boolean(document.fullscreenElement))); }
function toggleFullscreen() {
  const request = document.fullscreenElement ? document.exitFullscreen() : root.requestFullscreen();
  request?.catch(() => {}).finally(syncFullscreen);
}
fullscreenSwitch.addEventListener("click", toggleFullscreen);
document.addEventListener("fullscreenchange", syncFullscreen);

// ---- turn readout in the Journal header (#turn itself lives in the menu) --
const turn = el("turn");
function syncTurn() {
  for (const mirror of document.querySelectorAll(".turn-mirror")) mirror.textContent = "Turn " + turn.textContent;
}
new MutationObserver(syncTurn).observe(turn, {childList: true, characterData: true, subtree: true});
syncTurn();

// ---- Options drawer ----------------------------------------------------------
let menuOpener;
function sessionInfo() {
  if (!el("session-note").hidden) return "Saving is off. This investigation lasts until you reload or close this tab.";
  if (!el("temporary-notice").hidden) return "Saved progress lasts only until this server stops.";
  return "Your investigation is saved in this browser.";
}
function openMenu(from = document.activeElement) {
  if (options.open || document.querySelector("dialog[open]")) return;
  menuOpener = from;
  syncSound();
  syncFullscreen();
  el("session-info").textContent = sessionInfo();
  options.showModal();
}
function closeMenu() { if (options.open) options.close(); }
options.addEventListener("close", () => {
  if (!titleScreen.hidden || document.querySelector("dialog[open]")) return;
  const target = menuOpener?.isConnected && menuOpener.getClientRects().length ? menuOpener : el("room");
  target?.focus({preventScroll: true});
});
el("menu-open").addEventListener("click", event => openMenu(event.currentTarget));
el("close-options").addEventListener("click", closeMenu);
el("resume").addEventListener("click", closeMenu);
el("title-open").addEventListener("click", () => { closeMenu(); showTitle(); });
// A click on the drawer's backdrop (outside the panel) resumes play.
options.addEventListener("click", event => { if (event.target === options) closeMenu(); });

// ---- room pill opens the ship map -----------------------------------------
pill?.addEventListener("click", () => el("ship-map-open")?.click());

// ---- Esc from explore opens the menu ---------------------------------------
document.addEventListener("keydown", event => {
  if (event.key !== "Escape" || event.defaultPrevented || event.repeat || event.isComposing ||
      event.ctrlKey || event.metaKey || event.altKey || editing(event.target)) return;
  // Open dialogs handle Escape natively (cancel closes the top layer).
  if (document.querySelector("dialog[open]")) return;
  event.preventDefault();
  if (caption.dismissable) caption.hide();
  else openMenu();
});

// ---- ? from explore opens the menu at Controls & help ----------------------------
document.addEventListener("keydown", event => {
  if (event.key !== "?" || event.defaultPrevented || event.repeat || event.isComposing ||
      event.ctrlKey || event.metaKey || event.altKey || editing(event.target)) return;
  if (document.querySelector("dialog[open]") || !el("ending").hidden) return;
  event.preventDefault();
  openMenu();
  if (!options.open) return;
  const help = el("help-title");
  help.scrollIntoView({block: "nearest", behavior: "instant"});
  help.focus({preventScroll: true});
});

// ---- hold Space to reveal every marker ---------------------------------------
function hideReveal() {
  if (!document.body.classList.contains("reveal-markers")) return;
  document.body.classList.remove("reveal-markers");
  setReveal(false);
}
document.addEventListener("keydown", event => {
  if (event.key !== " " || event.ctrlKey || event.metaKey || event.altKey || document.querySelector("dialog[open]")) return;
  const target = event.target;
  if (target instanceof Element && target !== el("room") &&
      target.closest("button, a, input, textarea, select, summary, [role=button], [contenteditable]")) return;
  event.preventDefault();
  if (event.repeat && document.body.classList.contains("reveal-markers")) return;
  document.body.classList.add("reveal-markers");
  setReveal(true);
});
document.addEventListener("keyup", event => { if (event.key === " ") hideReveal(); });
window.addEventListener("blur", hideReveal);

// ---- pause the WebGL stage while a full-screen dialog covers it -------------
// Any open dialog also hides the room's nameplates and sets the layer hook for CSS.
function syncPause() {
  setStagePaused(!titleScreen.hidden || Boolean(document.querySelector(PAUSING_DIALOGS)));
  if (!titleScreen.hidden || document.querySelector("dialog[open]")) hideReveal();
  refreshLabels();
  syncLayer();
}
new MutationObserver(syncPause).observe(document.body, {subtree: true, attributes: true, attributeFilter: ["open"]});
syncPause();

// ---- journal badge pulses once per new unread entry -------------------------
const journalButton = document.querySelector(".hud-dock .journal-open");
let lastCount = Number(journalButton?.dataset.count) || 0;
if (journalButton) {
  new MutationObserver(() => {
    const count = Number(journalButton.dataset.count) || 0;
    if (count > lastCount && !reducedMotion.matches) {
      journalButton.classList.remove("pulse");
      void journalButton.offsetWidth;
      journalButton.classList.add("pulse");
    }
    lastCount = count;
  }).observe(journalButton, {attributes: true, attributeFilter: ["data-count"]});
  journalButton.addEventListener("animationend", () => journalButton.classList.remove("pulse"));
}

// ---- arrival title card: room name, then it settles into the pill ----------
let lastRoom = document.body.dataset.room;
let settle;
function settled() {
  clearTimeout(settle);
  titleCard.classList.remove("show");
  pill?.classList.remove("arriving");
}
function arrive() {
  const roomId = document.body.dataset.room;
  if (!roomId || roomId === lastRoom) { lastRoom = roomId; return; }
  lastRoom = roomId;
  settled();
  if (reducedMotion.matches || !titleCard) return;
  titleCard.querySelector(".eyebrow").textContent = el("deck").textContent;
  titleCard.querySelector(".title-card-name").textContent = el("room").textContent;
  void titleCard.offsetWidth;
  titleCard.classList.add("show");
  pill?.classList.add("arriving");
  settle = setTimeout(settled, 2300);
}
titleCard?.addEventListener("animationend", settled);
new MutationObserver(arrive).observe(document.body, {attributes: true, attributeFilter: ["data-room"]});
arrive();


// ---- observation caption (#observation) --------------------------------------
// Hidden at rest. It rises for an inspection, a locked door, or a warning, and stays
// until ✕, Esc, a click on the bare room, or the next room. No timer (WCAG 2.2.1).
const observation = el("observation");
const captionSubject = el("caption-subject");
const message = el("message");
const notesToggle = el("notes-toggle");
const notesList = el("notes");
const notesCount = el("notes-count");
const NOTES_KEPT = 8;
// Session notes: UI-only memory for this tab. Never stored, never sent to the engine or NPC prompts.
let notes = [];
let tone = "";
let captionOrigin;
const dismissListeners = [];

function syncLayer() {
  document.body.dataset.layer = !titleScreen.hidden ? "title" :
    el("dialogue")?.open ? "talk" : el("observation").hidden ? "explore" : "inspect";
}

function renderNotes() {
  const earlier = notes.slice(1);
  notesList.replaceChildren(...earlier.map(({name, text}) => {
    const item = document.createElement("li");
    const label = document.createElement("b");
    label.textContent = name;
    const body = document.createElement("span");
    body.textContent = text;
    item.append(label, body);
    return item;
  }));
  notesCount.textContent = earlier.length ? " (" + earlier.length + ")" : "";
  notesToggle.hidden = !earlier.length;
  if (!earlier.length) setNotesOpen(false);
}
function setNotesOpen(open) {
  notesToggle.setAttribute("aria-expanded", String(open));
  notesList.hidden = !open;
}
notesToggle.addEventListener("click", () => setNotesOpen(notesList.hidden));

function restoreFocus() {
  if (!observation.contains(document.activeElement)) return;
  const target = captionOrigin?.isConnected && captionOrigin.getClientRects().length &&
    captionOrigin.getAttribute("aria-disabled") !== "true" ? captionOrigin : el("room");
  target.focus({preventScroll: true});
}

export const caption = {
  get open() { return !observation.hidden; },
  get tone() { return observation.hidden ? "" : tone; },
  /** ✕ / Esc / bare-room clicks close it, except while a recovery button is offered. */
  get dismissable() {
    return !observation.hidden && el("recovery").hidden && el("without-saving").hidden;
  },
  show(subject, {tone: nextTone = "", record = false} = {}) {
    const wasHidden = observation.hidden;
    if (!observation.contains(document.activeElement)) captionOrigin = document.activeElement;
    tone = nextTone;
    captionSubject.textContent = subject || "";
    observation.classList.toggle("warn", tone === "warn");
    observation.classList.toggle("locked", tone === "locked");
    observation.hidden = false;
    // The live region was not rendered while hidden: set its text again so it is announced.
    if (wasHidden) message.textContent = message.textContent;
    if (record && subject && message.textContent) {
      if (notes[0]?.name !== subject || notes[0]?.text !== message.textContent) {
        notes.unshift({name: subject, text: message.textContent});
        notes = notes.slice(0, NOTES_KEPT + 1);
      }
      renderNotes();
    }
    if (!reducedMotion.matches) {
      observation.classList.remove("rise");
      void observation.offsetWidth;
      observation.classList.add("rise");
    }
    syncLayer();
  },
  hide() {
    if (observation.hidden) return;
    restoreFocus();
    observation.hidden = true;
    setNotesOpen(false);
    tone = "";
    syncLayer();
    for (const listener of dismissListeners) listener();
  },
  reset() {
    notes = [];
    renderNotes();
  },
  onDismiss(listener) { dismissListeners.push(listener); },
};
renderNotes();
syncLayer();

observation.querySelector(".caption-close").addEventListener("click", () => caption.hide());
// A click on the bare room (no hotspot, pin or exit) dismisses the caption.
document.querySelector(".drawing")?.addEventListener("click", event => {
  if (!event.target.closest("button") && caption.dismissable) caption.hide();
});

// ---- new-entry toasts (#toasts) ---------------------------------------------------
// "Added to journal: ‹engine title› · J" for 4 s per new entry in result.events.
const toasts = el("toasts");
const TOAST_MS = 4000;
function toast(title) {
  const item = document.createElement("p");
  item.className = "toast glass";
  const name = document.createElement("b");
  name.textContent = title;
  const key = document.createElement("kbd");
  key.textContent = "J";
  item.append("Added to journal: ", name, " · ", key);
  toasts.append(item);
  while (toasts.children.length > 3) toasts.firstElementChild.remove();
  // Re-open the popover so the stack sits above any dialog opened since.
  if (typeof toasts.showPopover === "function") {
    try {
      if (toasts.matches(":popover-open")) toasts.hidePopover();
      toasts.showPopover();
    } catch { /* still shown in page flow */ }
  }
  setTimeout(() => {
    item.classList.add("out");
    setTimeout(() => {
      item.remove();
      if (!toasts.children.length && toasts.matches?.(":popover-open")) toasts.hidePopover();
    }, reducedMotion.matches ? 0 : 200);
  }, TOAST_MS);
}
document.addEventListener("game:result", ({detail}) => {
  for (const event of detail?.events || []) {
    if (event.type === "evidence_collected" && event.name) toast(event.name);
    else if (event.type === "lead_added" && event.text) toast(event.text);
    else if (event.type === "claim_recorded") toast("a new statement");
  }
});
