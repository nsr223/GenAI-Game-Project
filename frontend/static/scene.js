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
let tooltip;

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

function updateTooltip() {
  const focused = hotspots.querySelector(":focus-visible");
  const trigger = (focused || hovered)?.closest(".hotspot:not(.stage-edge), .stage-pin");
  const next = scene.classList.contains("eye-level-room") && hotspots.contains(trigger) &&
    trigger.getAttribute("aria-disabled") !== "true" &&
    trigger.querySelector(".hotspot-label, .stage-pin-label");
  if (tooltip !== next) {
    tooltip?.hidePopover();
    tooltip = next || undefined;
    if (tooltip) {
      tooltip.setAttribute("popover", "manual");
      tooltip.showPopover();
    }
  }
  if (!tooltip) return;
  const bounds = hotspots.getBoundingClientRect();
  const anchor = (trigger.querySelector(".symbol") || trigger).getBoundingClientRect();
  tooltip.style.maxWidth = Math.max(0, bounds.width - 12) + "px";
  const {width, height} = tooltip.getBoundingClientRect();
  const x = anchor.left + (anchor.width - width) / 2;
  const below = anchor.bottom + 7;
  const y = below + height > bounds.bottom - 6 ? anchor.top - height - 7 : below;
  tooltip.style.left = Math.max(bounds.left + 6, Math.min(x, bounds.right - width - 6)) + "px";
  tooltip.style.top = Math.max(bounds.top + 6, Math.min(y, bounds.bottom - height - 6)) + "px";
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
  byId("room").textContent = "Save unavailable";
  byId("turn").textContent = "—";
  image.hidden = true;
  image.removeAttribute("src");
  byId("present").hidden = true;
  byId("people").replaceChildren();
  delete byId("people").dataset.roster;
  byId("arrival").textContent = "";
}
