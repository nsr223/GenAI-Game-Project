const byId = (id) => document.getElementById(id);
const hotspots = byId("hotspots");
const image = byId("room-image");
image.addEventListener("load", () => { image.hidden = false; });
image.addEventListener("error", () => { image.hidden = true; });
let locationId;
let previousItems;
let layout;
let stageKey;
let stage;
let stageRoom;
let currentPeople = [];
let fallbackBoxes = [];
const scene = hotspots.parentElement;
const inspected = new Set();
let investigation;
let hovered;
let stagePaused = false;
// The ship has three decks; the room pill lights the one(s) the current room is on.
const DECK_COUNT = 3;

// Full-screen dialogs (journal, ship map, menu) pause the WebGL render loop while open.
export function setStagePaused(paused) {
  stagePaused = Boolean(paused);
  if (stagePaused) stage?.pause?.();
  else stage?.resume?.();
}

function showDeck(decks) {
  const ticks = byId("deck-ticks");
  if (!ticks) return;
  ticks.replaceChildren(...Array.from({length: DECK_COUNT}, (_, i) => {
    const tick = document.createElement("i");
    tick.classList.toggle("on", Boolean(decks?.includes(i + 1)));
    return tick;
  }));
}

export function trackInspection(caseId, objectId) {
  if (caseId !== investigation) {
    inspected.clear();
    investigation = caseId;
  }
  if (objectId) inspected.add(objectId);
  for (const button of hotspots.querySelectorAll(".inspect")) {
    if (button.dataset.target) button.classList.toggle("inspected", inspected.has(button.dataset.target));
  }
}

// ---- Nameplates ---------------------------------------------------------------
// Hover or keyboard focus shows one verb nameplate; holding Space (or Menu → markers
// "Always") shows every nameplate in the room. Nameplates are top-layer popovers clamped
// to a safe rect that keeps clear of the HUD band and the bottom exit strip.
const SAFE_TOP = 72;
const SAFE_BOTTOM = 88;
const INSET = 25;
const GAP = 7;
const SVG_NS = "http://www.w3.org/2000/svg";
let revealAll = false;
let shown = new Map();
let tracking = false;
let edgeTrigger;

export function setReveal(on) {
  revealAll = Boolean(on);
  updateTooltip();
}
export const refreshLabels = () => updateTooltip();

function labelOf(trigger) {
  return trigger.querySelector(".hotspot-label, .stage-pin-label");
}

function wantedLabels() {
  const wanted = new Map();
  if (!scene.classList.contains("eye-level-room") || document.querySelector("dialog[open]")) return wanted;
  const focused = hotspots.querySelector(":focus-visible");
  const active = (focused || hovered)?.closest(".hotspot:not(.stage-edge), .stage-pin");
  const all = revealAll || document.documentElement.dataset.markers === "always";
  for (const trigger of hotspots.querySelectorAll(".hotspot:not(.stage-edge), .stage-pin")) {
    if (trigger.hidden || trigger.getAttribute("aria-disabled") === "true") continue;
    if (trigger !== active && !all) continue;
    const label = labelOf(trigger);
    if (label) wanted.set(label, {trigger, active: trigger === active});
  }
  return wanted;
}

function safeRect() {
  const b = hotspots.getBoundingClientRect();
  const top = Math.max(b.top, SAFE_TOP);
  const bottom = b.bottom - SAFE_BOTTOM;
  // Tiny letterboxed stages have no room for the bands; fall back to the scene itself.
  if (bottom - top < 80) return {left: b.left, right: b.right, top: b.top, bottom: b.bottom};
  return {left: b.left, right: b.right, top, bottom};
}

function overlaps(a, b) {
  return a.x < b.x + b.w + 4 && b.x < a.x + a.w + 4 && a.y < b.y + b.h + 3 && b.y < a.y + a.h + 3;
}

function positionLabels() {
  if (!shown.size) return;
  const safe = safeRect();
  const maxWidth = Math.max(0, Math.min(safe.right - safe.left - 2 * INSET, 360)) + "px";
  const boxes = [];
  for (const [label, {trigger, active}] of shown) {
    if (label.style.maxWidth !== maxWidth) label.style.maxWidth = maxWidth;
    const anchor = (trigger.querySelector(".hotspot > .symbol") || trigger).getBoundingClientRect();
    const {width: w, height: h} = label.getBoundingClientRect();
    const below = anchor.bottom + GAP;
    const above = anchor.top - h - GAP;
    let y = trigger.matches(".stage-pin") || below + h > safe.bottom - INSET ? above : below;
    const x = Math.max(safe.left + INSET, Math.min(anchor.left + (anchor.width - w) / 2, safe.right - w - INSET));
    y = Math.max(safe.top + INSET, Math.min(y, safe.bottom - h - INSET));
    boxes.push({label, x, y, w, h, active});
  }
  const markers = [...hotspots.querySelectorAll(".hotspot:not(.stage-edge) > .symbol, .stage-pin:not([hidden])")]
    .map(marker => {
      const {x, y, width: w, height: h} = marker.getBoundingClientRect();
      return {x, y, w, h};
    });
  nudge(boxes, safe, markers);
  for (const box of boxes) {
    box.label.style.left = box.x.toFixed(1) + "px";
    box.label.style.top = box.y.toFixed(1) + "px";
  }
}

// Push plates away from markers and earlier plates, preferring the active plate's position.
function nudge(boxes, safe, markers) {
  const settle = (order, step) => {
    const placed = [...markers];
    for (const box of order) {
      for (let guard = 0; guard < placed.length; guard++) {
        const hit = placed.find(other => overlaps(box, other));
        if (!hit) break;
        box.y = step > 0 ? hit.y + hit.h + 4 : hit.y - box.h - 4;
      }
      placed.push(box);
    }
  };
  const byY = (a, b) => (b.active - a.active) || a.y - b.y;
  settle([...boxes].sort(byY), 1);
  const limit = safe.bottom - INSET;
  if (boxes.some(box => box.y + box.h > limit)) {
    for (const box of boxes) box.y = Math.min(box.y, limit - box.h);
    settle([...boxes].sort((a, b) => (b.active - a.active) || (b.y + b.h) - (a.y + a.h)), -1);
  }
  for (const box of boxes) box.y = Math.max(safe.top + INSET, box.y);
}

// A 1 px brass line along the projected hit region of the hovered/focused object.
// The polygon lives inside the clipped button, so only its inner half shows.
function syncEdge(trigger) {
  if (edgeTrigger && edgeTrigger !== trigger) edgeTrigger.classList.remove("lit");
  edgeTrigger = trigger;
  if (!trigger || !trigger.classList.contains("hotspot")) return;
  const poly = trigger.style.getPropertyValue("--clip-poly");
  if (!poly) return;
  let svg = trigger.querySelector(":scope > .region-edge");
  if (!svg) {
    svg = document.createElementNS(SVG_NS, "svg");
    svg.setAttribute("class", "region-edge");
    svg.setAttribute("viewBox", "0 0 100 100");
    svg.setAttribute("preserveAspectRatio", "none");
    svg.setAttribute("aria-hidden", "true");
    svg.append(document.createElementNS(SVG_NS, "polygon"));
    trigger.prepend(svg);
  }
  if (svg.dataset.poly !== poly) {
    svg.dataset.poly = poly;
    svg.firstChild.setAttribute("points", poly.replace(/^polygon\(|\)$/g, "").replace(/%/g, ""));
  }
  trigger.classList.add("lit");
}

function track() {
  if (!shown.size) {
    tracking = false;
    return;
  }
  positionLabels();
  requestAnimationFrame(track);
}

function updateTooltip() {
  const next = wantedLabels();
  for (const label of shown.keys()) {
    if (next.has(label)) continue;
    try { label.hidePopover(); } catch { /* removed with its room */ }
    label.classList.remove("plate-active");
  }
  for (const [label, {active}] of next) {
    if (!shown.has(label)) {
      label.setAttribute("popover", "manual");
      try { label.showPopover(); } catch { next.delete(label); continue; }
    }
    label.classList.toggle("plate-active", active);
  }
  shown = next;
  syncEdge([...next.values()].find(info => info.active)?.trigger);
  positionLabels();
  if (shown.size && !tracking) {
    tracking = true;
    requestAnimationFrame(track);
  }
}

if (typeof HTMLElement.prototype.showPopover === "function") {
  hotspots.addEventListener("pointerover", event => {
    const target = event.target.closest("button");
    if (hovered === target) return;
    hovered = target;
    updateTooltip();
  });
  hotspots.addEventListener("pointerleave", () => { hovered = null; updateTooltip(); });
  hotspots.addEventListener("focusin", updateTooltip);
  hotspots.addEventListener("focusout", () => queueMicrotask(updateTooltip));
  window.addEventListener("scroll", updateTooltip, {passive: true});
  new ResizeObserver(updateTooltip).observe(scene);
  // New buttons (room change, inspected state, pins) and busy/ready flips re-evaluate the plates.
  new MutationObserver(() => queueMicrotask(updateTooltip))
    .observe(hotspots, {childList: true, attributes: true, attributeFilter: ["aria-disabled", "hidden"], subtree: true});
}

/** The engine's display name for a hotspot in the current room (its button label). */
export function hotspotName(id) {
  const button = [...hotspots.querySelectorAll(".hotspot")].find(b => b.dataset.target === id);
  return button?.querySelector(".hotspot-label")?.textContent || "";
}

function place(button, box) {
  ["left", "top", "width", "height"].forEach((key, i) => button.style[key] = box[i] + "%");
}

function restoreFlat() {
  scene.classList.remove("eye-level-room");
  updateTooltip();
  stage?.destroy();
  stage = undefined;
  stageRoom = undefined;
  for (const [i, button] of [...hotspots.querySelectorAll(".hotspot")].entries()) {
    place(button, fallbackBoxes[i]);
    button.classList.remove("stage-edge", "stage-exit");
    button.style.removeProperty("z-index");
    button.style.removeProperty("--edge-width");
    button.style.removeProperty("--clip-poly");
    button.style.removeProperty("--marker-x");
    button.style.removeProperty("--marker-y");
    const symbol = button.querySelector(".symbol");
    if (symbol) {
      for (const prop of ["position", "left", "top", "transform"]) symbol.style.removeProperty(prop);
    }
  }
}

async function enterStage(key, id) {
  try {
    const {readLayout, renderStage} = await import("./stage.js");
    const model = await readLayout(id);
    if (!model || stageKey !== key) return;
    if (model.fallback && !layout[id]?.image) {
      image.src = `/static/rooms/${encodeURIComponent(id)}/${model.fallback}`;
    }
    const rendered = await renderStage(id, model, currentPeople);
    if (stageKey !== key) {
      rendered.destroy();
      return;
    }
    stage = rendered;
    stageRoom = id;
    stage.attach(hotspots, [...hotspots.querySelectorAll(".hotspot")], () => {
      if (stage === rendered) restoreFlat();
    });
    scene.classList.add("eye-level-room");
    if (stagePaused) stage.pause?.();
  } catch {
    if (stageKey === key) restoreFlat();
  }
}

// Each tuple is [left, top, width, height], as percentages of the scene.
function autoPosition(index, count) {
  const columns = Math.ceil(Math.sqrt(count * 1.45));
  const rows = Math.ceil(count / columns);
  const width = 84 / columns, height = 78 / rows;
  return [9.5 + (index % columns) * width, 13 + Math.floor(index / columns) * height,
    width - 3, height - 4];
}

export async function loadLayout() {
  if (layout) return;
  const response = await fetch("/scenes.json");
  if (!response.ok) throw new Error("Scene layout unavailable");
  layout = await response.json();
}

function buttonFor(action, item, box) {
  const button = document.createElement("button");
  const locked = action === "move" && !item.accessible;
  const symbol = locked ? "locked" : action;
  button.type = "button";
  button.className = "hotspot " + action + (locked ? " locked" : "");
  button.classList.toggle("inspected", action === "inspect" && inspected.has(item.id));
  button.dataset.action = action;
  button.dataset.target = item.id;
  const verb = locked ? "Locked exit" : action === "move" ? "Exit to" : "Inspect";
  button.setAttribute("aria-label", verb + " " + item.name);
  button.title = locked ? item.locked_text : item.name;
  const icon = document.createElement("i");
  icon.className = "symbol " + symbol;
  icon.setAttribute("aria-hidden", "true");
  const label = document.createElement("span");
  label.className = "hotspot-label";
  label.textContent = item.name;
  if (locked && item.locked_text) label.dataset.locked = item.locked_text;
  button.append(icon, label);
  place(button, box);
  return button;
}

export function showRoom(view) {
  const room = view.location;
  const changed = room.id !== locationId;
  const focused = document.activeElement;
  const hadFocus = hotspots.contains(focused);
  const items = [...view.objects.map(item => ["inspect", item]), ...view.exits.map(item => ["move", item])];
  const custom = layout[room.id];
  // If content grows before the art does, lay out the whole room to avoid overlaps.
  const mapped = items.every(([, item]) => custom?.[item.id]);
  const signature = JSON.stringify(items);
  const roster = JSON.stringify(view.npcs_present);
  const itemsChanged = changed || signature !== previousItems;
  const rosterChanged = byId("people").dataset.roster !== roster;
  currentPeople = view.npcs_present;

  if (changed) {
    stageKey = undefined;
    if (stage) restoreFlat();
    if (locationId) {
      const veil = scene.querySelector(".scene-veil");
      const fade = veil.cloneNode();
      fade.classList.add("fading");
      veil.replaceWith(fade);
    }
  }
  if (itemsChanged) {
    fallbackBoxes = items.map(([, item], i) => mapped ? custom[item.id] : autoPosition(i, items.length));
    const buttons = items.map(([action, item], i) =>
      buttonFor(action, item, fallbackBoxes[i]));
    hotspots.replaceChildren(...buttons);
    // Auto-placed hotspots don't line up with the art, so they keep visible labels.
    hotspots.classList.toggle("auto", !mapped);
    if (hadFocus) {
      const next = !changed && buttons.find(b => b.dataset.target === focused.dataset.target);
      (next || byId("room")).focus({preventScroll: true});
    }
    previousItems = signature;
  }
  byId("deck").textContent = "Deck " + room.deck.map(n => String(n).padStart(2, "0")).join(" / ");
  showDeck(room.deck);
  byId("room").textContent = room.name;
  byId("turn").textContent = view.turn;
  byId("present").hidden = !view.npcs_present.length;
  const people = byId("people");
  if (rosterChanged) {
    people.dataset.roster = roster;
    people.replaceChildren(...view.npcs_present.map(person => {
      const button = document.createElement("button");
      button.type = "button";
      button.dataset.npc = person.id;
      button.setAttribute("aria-haspopup", "dialog");
      button.setAttribute("aria-label", "Talk to " + person.name);
      const face = document.createElement("img");
      face.alt = "";
      face.src = "/static/art/characters/" + person.id + ".webp";
      face.addEventListener("error", () => { face.hidden = true; });
      const name = document.createElement("span");
      name.className = "person-name";
      name.textContent = person.name;
      const talk = document.createElement("span");
      talk.className = "talk";
      talk.setAttribute("aria-hidden", "true");
      talk.textContent = "Talk";
      button.append(face, name, talk);
      return button;
    }));
  }
  if (changed) {
    image.hidden = true;
    if (custom?.image) image.src = custom.image;
    else image.removeAttribute("src");
    byId("arrival").textContent = "Current location: " + room.name + ".";
  }
  locationId = room.id;
  document.body.dataset.room = room.id; // audio.js plays this room's ambience
  if (changed) {
    stageKey = Symbol();
    void enterStage(stageKey, room.id);
  } else if (stage && stageRoom === room.id && (itemsChanged || rosterChanged)) {
    stage.update({
      buttons: itemsChanged ? [...hotspots.querySelectorAll(".hotspot")] : undefined,
      people: rosterChanged ? view.npcs_present : undefined,
    });
  }
}

export function clearRoom() {
  trackInspection(undefined);
  stageKey = undefined;
  if (stage) restoreFlat();
  locationId = undefined;
  previousItems = undefined;
  currentPeople = [];
  delete document.body.dataset.room;
  hotspots.replaceChildren();
  byId("deck").textContent = "Saved investigation";
  showDeck([]);
  byId("room").textContent = "Save unavailable";
  byId("turn").textContent = "—";
  image.hidden = true;
  image.removeAttribute("src");
  byId("present").hidden = true;
  byId("people").replaceChildren();
  delete byId("people").dataset.roster;
  byId("arrival").textContent = "";
}
