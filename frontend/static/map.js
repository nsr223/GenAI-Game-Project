export const TRAVERSAL_ROOMS = new Set(["main_corridor", "lower_corridor", "upper_stairs", "lower_stairs"]);

const point = (x, y) => ({x: x * 100 / 2048, y: y * 100 / 1152});
const room = (x, y, deck, label) => ({...point(x, y), deck, label});
const cabin = (x, y, label) => room(x, y, [2], label);

// Coordinates are measured on the 2048 × 1152 master and stored as percentages.
export const SHIP_MAP_NODES = {
  bridge: room(232, 212, [3], "Bridge"),
  upper_stairs: room(422, 514, [2, 3], "Upper stairs"),
  main_corridor: room(919, 554, [2], "Main corridor"),
  wet_lab: room(728, 477, [2], "Wet Laboratory"),
  dry_lab: room(916, 477, [2], "Dry Laboratory"),
  mess_hall: room(1120, 477, [2], "Mess Hall"),
  medical_bay: room(737, 661, [2], "Medical Bay"),
  crew_quarters: room(1554, 554, [2], "Crew Quarters"),
  editing_room: room(1036, 638, [2], "Editing Room"),
  lower_stairs: room(566, 604, [1, 2], "Lower stairs"),
  lower_corridor: room(908, 947, [1], "Lower corridor"),
  engineering_workshop: room(1050, 869, [1], "Engineering Workshop"),
  engine_room: room(750, 869, [1], "Engine Room"),
  equipment_storage: room(1100, 1028, [1], "Equipment Storage"),
  aft_work_deck: room(1604, 1031, [1], "Aft Working Deck"),
  cabin_player: cabin(1311, 479, "Your cabin"),
  cabin_elena: cabin(1473, 479, "Elena's cabin"),
  cabin_sarah: cabin(1635, 479, "Captain's cabin"),
  cabin_daniel: cabin(1797, 479, "Daniel's cabin"),
  cabin_maya: cabin(1311, 625, "Maya's cabin"),
  cabin_thomas: cabin(1473, 625, "Thomas's cabin"),
  cabin_olivia: cabin(1635, 625, "Olivia's cabin"),
  cabin_lucas: cabin(1797, 625, "Lucas's cabin"),
};

const decks = [
  ["Deck 03 · Command", point(158, 68)],
  ["Deck 02 · Main", point(158, 367)],
  ["Deck 01 · Lower", point(158, 764)],
];

const otherLandings = {
  upper_stairs: {deck: 3, ...point(422, 212)},
  lower_stairs: {deck: 1, ...point(566, 947)},
};

const mainStairApproaches = {
  upper_stairs: point(494, 514),
  lower_stairs: point(492, 604),
};

const stations = {
  bridge: ["sarah_morgan", "Capt. Sarah Morgan", point(287, 274)],
  medical_bay: ["olivia_hart", "Olivia Hart", point(795, 607)],
  mess_hall: ["thomas_blake", "Thomas Blake", point(1120, 418)],
  dry_lab: ["maya_chen", "Dr. Maya Chen", point(916, 418)],
  editing_room: ["lucas_weber", "Lucas Weber", point(1160, 688)],
  engineering_workshop: ["daniel_reyes", "Daniel Reyes", point(1120, 817)],
};

const svgNS = "http://www.w3.org/2000/svg";
const isCabin = id => id.startsWith("cabin_");
const shortLabels = {
  wet_lab: "Wet Lab",
  dry_lab: "Dry Lab",
  engineering_workshop: "Workshop",
  equipment_storage: "Storage",
  aft_work_deck: "Aft Deck",
};

function element(tag, className = "", text = "") {
  const node = document.createElement(tag);
  node.className = className;
  node.textContent = text;
  return node;
}

function position(node, {x, y}) {
  node.style.setProperty("--map-x", x + "%");
  node.style.setProperty("--map-y", y + "%");
  return node;
}

function landingFor(id, adjacentId) {
  const alternate = otherLandings[id];
  return alternate && SHIP_MAP_NODES[adjacentId]?.deck.includes(alternate.deck)
    ? alternate
    : SHIP_MAP_NODES[id];
}

function routeLine(originId, destinationId) {
  const origin = landingFor(originId, destinationId);
  const destination = landingFor(destinationId, originId);
  const bends = [];
  const fromLobby = originId === "main_corridor" && mainStairApproaches[destinationId];
  const toLobby = destinationId === "main_corridor" && mainStairApproaches[originId];
  if (fromLobby) {
    bends.push({x: fromLobby.x, y: origin.y}, fromLobby);
  } else if (toLobby) {
    bends.push(toLobby, {x: toLobby.x, y: destination.y});
  } else if (originId.endsWith("_corridor") || originId === "crew_quarters") {
    bends.push({x: destination.x, y: origin.y});
  } else if (destinationId.endsWith("_corridor") || destinationId === "crew_quarters") {
    bends.push({x: origin.x, y: destination.y});
  }
  const line = document.createElementNS(svgNS, "polyline");
  line.setAttribute("points", [origin, ...bends, destination].map(({x, y}) => x + "," + y).join(" "));
  return line;
}

function exitButton(exit, onMove, canMove) {
  const locked = !exit.accessible;
  const button = element("button", "hotspot move ship-map-exit" + (locked ? " locked" : ""));
  button.type = "button";
  button.dataset.action = "move";
  button.dataset.target = exit.id;
  button.disabled = !canMove;
  button.title = locked ? exit.locked_text || "Locked" : exit.name;
  button.setAttribute("aria-label", (locked ? "Locked exit to " : "Exit to ") + exit.name);
  if (locked && exit.locked_text) button.setAttribute("aria-description", exit.locked_text);
  const icon = element("span", "ship-map-icon", locked ? "🔒" : "→");
  icon.setAttribute("aria-hidden", "true");
  button.append(icon, element("span", "ship-map-label", shortLabels[exit.id] ?? exit.name));
  if (onMove) {
    button.addEventListener("click", event => {
      event.stopPropagation();
      if (event.detail <= 1 && button.getAttribute("aria-disabled") !== "true") onMove(exit.id, button);
    });
  }
  return button;
}

function stationBadge([id, name, anchor], room) {
  const badge = element("span", "ship-map-station");
  badge.setAttribute("role", "img");
  badge.setAttribute("aria-label", name + " · " + room.label);
  badge.title = name;
  const face = element("img");
  face.src = "/static/art/characters/" + id + ".webp";
  face.alt = "";
  badge.append(face);
  return position(badge, anchor);
}

function createMapImage() {
  const image = element("img", "ship-map-img");
  image.src = "/static/art/map/ship_map.webp";
  image.alt = "RV Meridian three-deck top-down plan, bow left";
  return image;
}

function buildMap(view, onMove, showStations = false, canMove = true, image = createMapImage()) {
  const map = element("div", "ship-map");
  map.setAttribute("role", "group");
  map.setAttribute("aria-label", "RV Meridian ship map");
  map.append(image);

  const currentId = view.location.id;
  const here = SHIP_MAP_NODES[currentId];
  const exits = new Map(view.exits.map(exit => [exit.id, exit]));
  const routes = document.createElementNS(svgNS, "svg");
  routes.classList.add("ship-map-routes");
  routes.setAttribute("viewBox", "0 0 100 100");
  routes.setAttribute("preserveAspectRatio", "none");
  routes.setAttribute("aria-hidden", "true");
  if (here) {
    for (const exit of exits.values()) {
      const destination = SHIP_MAP_NODES[exit.id];
      if (exit.accessible && destination) routes.append(routeLine(currentId, exit.id));
    }
  }
  map.append(routes);
  for (const [label, anchor] of decks) {
    map.append(position(element("span", "ship-map-deck", label), anchor));
  }
  for (const [id, node] of Object.entries(SHIP_MAP_NODES)) {
    if (isCabin(id)) continue;
    const exit = exits.get(id);
    const anchor = exit ? landingFor(id, currentId) : node;
    const label = shortLabels[id] ?? node.label;
    if (id !== currentId) {
      const pin = exit ? exitButton(exit, onMove, canMove) :
        element("span", "ship-map-context", label);
      map.append(position(pin, anchor));
    }
    const alternate = otherLandings[id];
    if (alternate) {
      const secondary = anchor === alternate ? node : alternate;
      map.append(position(element("span", "ship-map-context", label), secondary));
    }
  }
  if (here) {
    const current = element("span", "ship-map-current", "You are here");
    const name = element("span", "ship-map-current-room", " · " + view.location.name);
    current.append(name);
    map.append(position(current, here));
  }
  if (showStations) {
    for (const [id, station] of Object.entries(stations)) {
      map.append(stationBadge(station, SHIP_MAP_NODES[id]));
    }
  }
  return map;
}

export function renderTraversalMap(container, view, onMove) {
  const focused = container.contains(document.activeElement) && document.activeElement.dataset.target;
  const map = buildMap(view, onMove);
  container.replaceChildren(map);
  if (focused) {
    [...map.querySelectorAll("button")].find(button => button.dataset.target === focused)?.focus({preventScroll: true});
  }
}

export function createShipMapDialog({onMove}) {
  const image = createMapImage();
  const dialog = element("dialog", "ship-map-dialog");
  dialog.id = "ship-map-dialog";
  dialog.setAttribute("aria-labelledby", "ship-map-title");
  const heading = element("h2", "", "Ship Map");
  heading.id = "ship-map-title";
  const titles = element("div", "ship-map-titles");
  titles.append(element("p", "eyebrow", "RV Meridian · General arrangement"), heading);
  const legend = element("p", "ship-map-legend");
  for (const [cls, text] of [["here", "You are here"], ["go", "Exit from this room"], ["locked", "Locked"]]) {
    const item = element("span", "legend-" + cls);
    item.append(element("i"), text);
    item.firstChild.setAttribute("aria-hidden", "true");
    legend.append(item);
  }
  const closeButton = element("button", "ship-map-close");
  closeButton.type = "button";
  closeButton.autofocus = true;
  closeButton.setAttribute("aria-label", "Close ship map");
  closeButton.setAttribute("aria-keyshortcuts", "M Escape");
  closeButton.title = "Close (M or Esc)";
  const cross = element("span", "", "✕");
  const key = element("kbd", "", "M");
  cross.setAttribute("aria-hidden", "true");
  key.setAttribute("aria-hidden", "true");
  closeButton.append(cross, key);
  const header = element("header", "ship-map-header");
  header.append(titles, legend, closeButton);
  const content = element("div", "ship-map-content");
  const foot = element("p", "ship-map-foot", "Faces mark where each person is usually found. Choose a lit exit to go there.");
  dialog.append(header, content, foot);
  document.body.append(dialog);

  let view;
  let canMove = true;
  function open() {
    if (!view || document.querySelector("dialog[open]")) return;
    render();
    dialog.showModal();
    const here = SHIP_MAP_NODES[view.location.id];
    if (here && content.scrollWidth > content.clientWidth) {
      content.scrollLeft = content.scrollWidth * here.x / 100 - content.clientWidth / 2;
    }
  }
  function close() {
    dialog.close();
    content.replaceChildren();
  }
  function move(id) {
    close();
    onMove(id);
  }
  closeButton.addEventListener("click", close);
  dialog.addEventListener("close", () => {
    if (!dialog.open) content.replaceChildren();
  });
  document.addEventListener("keydown", event => {
    const editing = event.target instanceof Element && event.target.closest("input, textarea, select, [contenteditable]");
    if (event.defaultPrevented || event.repeat || editing || event.ctrlKey || event.altKey || event.metaKey ||
        event.key.toLowerCase() !== "m") return;
    // M toggles: it closes the map only while the map is the top (and only) open window.
    if (dialog.open) {
      if ([...document.querySelectorAll("dialog[open]")].every(open => open === dialog)) {
        event.preventDefault();
        close();
      }
      return;
    }
    if (document.querySelector("dialog[open]")) return;
    if (view) {
      event.preventDefault();
      open();
    }
  });

  function render() {
    const focused = content.contains(document.activeElement) && document.activeElement.dataset.target;
    const map = buildMap(view, move, true, canMove, image);
    // Keep cabin controls in a readable row below the deck plan.
    const cabinExits = view.exits.filter(exit => isCabin(exit.id));
    content.replaceChildren(map);
    if (cabinExits.length) {
      const cabins = element("div", "ship-map-cabins");
      cabins.setAttribute("role", "group");
      cabins.setAttribute("aria-label", "Cabin exits from Crew Quarters");
      for (const exit of cabinExits) cabins.append(exitButton(exit, move, canMove));
      content.append(cabins);
    }
    if (focused) {
      const replacement = [...content.querySelectorAll("button")].find(button => button.dataset.target === focused);
      (replacement && !replacement.disabled ? replacement : closeButton).focus({preventScroll: true});
    }
  }

  return {
    open,
    close,
    update(nextView, options = {}) {
      view = nextView;
      canMove = options.canMove ?? true;
      if (!view) close();
      else if (dialog.open) render();
    },
  };
}
