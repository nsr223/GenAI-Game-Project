import {slot} from "./save-slot.js";

const el = id => document.getElementById(id);
const dialog = el("journal");
const spread = dialog.querySelector(".book-spread");
const index = el("book-index");   // left page: section index (or compare page A)
const page = el("book-page");     // right page: the open entry (or compare page B)
const scroll = el("book-scroll");
const openers = document.querySelectorAll(".journal-open");
const SECTIONS = ["evidence", "statements", "leads", "compare"];
const names = {evidence: "Evidence", statements: "Statements", leads: "Leads", compare: "Compare entries"};
const EDITING = "input, textarea, select, [contenteditable]:not([contenteditable=false])";
const folded = matchMedia("(max-width: 760px), (max-height: 520px)");
const evidencePlates = {
  "EV-00": {
    src: "/static/art/characters/elena_fischer.webp",
    caption: "Dr. Elena Fischer · Lead Scientist",
    alt: "Dr. Elena Fischer",
    className: "archival-portrait"
  },
  "EV-09": {
    src: "/static/art/evidence/ev_09.webp",
    caption: "Apparatus retry trace",
    alt: "A strip chart with a single sharp spike rising from a flat baseline"
  },
  "EV-11": {
    src: "/static/art/evidence/ev_11.webp",
    caption: "Cover arc vs. compact contact profile",
    alt: "A broad hinged cover and its swing arc beside a small circular contact outline"
  },
  "EV-13": {
    src: "/static/art/evidence/ev_13.webp",
    caption: "2 kg stainless calibration reference mass",
    alt: "A round steel calibration mass resting on a laboratory tray"
  },
  "EV-14": {
    src: "/static/art/evidence/ev_13.webp",
    caption: "Calibration mass profile comparison",
    alt: "A squat cylindrical reference mass with a defined circular rim"
  },
  "EV-16": {
    src: "/static/art/evidence/ev_16.webp",
    caption: "Draft transfer dossier",
    alt: "A slate folder containing a cylindrical mixer schematic and clipped sheets"
  },
  "EV-17": {
    src: "/static/art/evidence/ev_17.webp",
    caption: "Elena's preserved notebook",
    alt: "An open field notebook with two scatter plots and circled data points"
  },
  "EV-18": {
    src: "/static/art/evidence/ev_18.webp",
    caption: "Corridor viewing-panel still",
    alt: "Maya Chen in profile through the closed lab door’s small viewing panel"
  }
};
// The current player projection only includes evidence IDs. Prefer the type when supplied.
const sourceTypes = {
  "EV-00": "memory", "EV-09": "machine_log", "EV-10": "testimony", "EV-11": "analysis",
  "EV-13": "physical", "EV-14": "analysis", "EV-16": "document", "EV-17": "document",
  "EV-18": "recording", "EV-19": "statement"
};
const sourcePaths = {
  document: "M5 2h7l4 4v12H5z M12 2v5h4 M8 10h5m-5 4h5",
  machine_log: "M2 4h16v12H2z M5 10h2l2-3 2 6 2-3h2",
  testimony: "M2 3h16v11H8l-4 3v-3H2z M6 7h8m-8 3h5",
  analysis: "M6 17h10M11 3l4 5-3 2-4-5z M8 8l-3 4a3 3 0 0 0 3 5 M10 13h6",
  physical: "M10 2l7 4v8l-7 4-7-4V6z M3 6l7 4 7-4m-7 4v8",
  recording: "M2 5h11v10H2z M13 8l5-3v10l-5-3",
  statement: "M2 3h16v11H8l-4 3v-3H2z M8 7H6v3m8-3h-2v3",
  memory: "M10 18c-2-3-7-4-7-9a7 7 0 1 1 14 0c0 5-5 6-7 9z M10 5v4l3 2"
};

function sourceIcon(entry) {
  const namespace = "http://www.w3.org/2000/svg";
  const icon = document.createElementNS(namespace, "svg");
  icon.classList.add("source-icon");
  icon.setAttribute("viewBox", "0 0 20 20");
  icon.setAttribute("aria-hidden", "true");
  const path = document.createElementNS(namespace, "path");
  const type = entry.source_type || sourceTypes[entry.id];
  path.setAttribute("d", Object.hasOwn(sourcePaths, type) ? sourcePaths[type] : sourcePaths.document);
  icon.append(path);
  return icon;
}

function node(tag, text, cls) {
  const out = document.createElement(tag);
  if (text !== undefined) out.textContent = text;
  if (cls) out.className = cls;
  return out;
}

function button(text, action, key, cls) {
  const out = node("button", text, cls);
  out.type = "button";
  out.onclick = action;
  out.dataset.key = key;
  return out;
}

function words(tag, text, cls) {
  const out = node(tag, text, cls);
  out.dir = "auto";
  return out;
}

export function setupJournal({review, waiting, saving}) {
  let book, suspects, caseId, opener, section = "evidence", selected, speaker, mode = "busy";
  let browsingOnly = false;
  let pins = [], prior = new Set(), offsets = new Map();
  const pending = new Set();
  let reviewQueue = Promise.resolve();

  function stamp() {
    return [
      ...book.evidence.map(e => e.id),
      ...book.statements.map((_, i) => "statement-" + i),
      ...book.leads.map(text => "lead-" + text)
    ];
  }

  function hint(text) {
    const status = el("book-status");
    status.textContent = text;
    status.hidden = !text;
  }

  function availability() {
    const available = book && (mode === "ready" || mode === "readonly");
    const count = book?.evidence.filter(e => !e.reviewed).length || 0;
    const showCount = book && el("reaction").hidden;
    for (const opener of openers) {
      opener.disabled = !available;
      // HUD dock openers keep their glyph: the count shows as a badge (data-count) instead.
      const label = opener.querySelector(".opener-label");
      if (label) opener.dataset.count = showCount ? String(count) : "";
      else opener.textContent = showCount ? 'Journal · ' + count : "Journal";
      opener.setAttribute("aria-label", showCount ? 'Journal, ' + count + ' unread evidence' : "Journal");
    }
    if (!book || !dialog.open) return;
    if (browsingOnly) hint("Read-only journal.");
    else if (mode === "readonly") hint("Read-only in this tab. Take over in the room to mark evidence as reviewed.");
    else if (mode === "busy") hint("Updating the investigation…");
    else if (mode !== "ready") hint("Close the journal to return to the investigation and continue.");
    else if (pending.size && waiting()) hint("Your review will be recorded after the reply.");
    else if (!saving()) hint("Saving is off. Journal progress lasts until you reload or close this tab.");
    else hint("");
  }

  function mark(item) {
    if (browsingOnly || item.reviewed || !["ready", "busy"].includes(mode) || pending.has(item.id)) return;
    const investigation = caseId;
    pending.add(item.id);
    availability();
    reviewQueue = reviewQueue.then(async () => {
      if (caseId === investigation && !book.evidence.find(e => e.id === item.id)?.reviewed) {
        await review(item.id, investigation);
      }
    }).finally(() => {
      pending.delete(item.id);
      availability();
    });
  }

  function currentPage() { return selected || section; }

  function saveOffsets() {
    offsets.set(currentPage(), scroll.scrollTop);
    offsets.set("index-" + section, index.scrollTop);
  }
  function restoreOffsets() {
    scroll.scrollTop = offsets.get(currentPage()) || 0;
    index.scrollTop = offsets.get("index-" + section) || 0;
  }

  // An entry focuses the right-hand page; a section switch focuses the left-hand index.
  function navigate(destination, entry) {
    saveOffsets();
    section = destination;
    selected = entry;
    draw();
    restoreOffsets();
    const target = (entry ? page : index).querySelector("h3");
    target?.focus({preventScroll: true});
    // Folded single-page layout: bring the newly opened page into view.
    if (entry && folded.matches) target?.scrollIntoView({block: "start"});
  }

  function chooseSpeaker(name) {
    saveOffsets();
    speaker = name;
    selected = null;
    draw();
    scroll.scrollTop = 0;
    page.querySelector("h3")?.focus({preventScroll: true});
  }

  function openEvidence(id) {
    const entry = book.evidence.find(e => e.id === id);
    if (!entry) return;
    navigate("evidence", id);
    mark(entry);
  }

  function pinControl(id) {
    const included = pins.includes(id);
    const control = button(included ? "Remove from comparison" : "Add to comparison", () => {
      if (included) pins = pins.filter(key => key !== id);
      else if (pins.length < 2) pins.push(id);
      draw();
      (spread.querySelector('[data-key="' + CSS.escape("pin-" + id) + '"]') || el("compare-open")).focus();
    }, "pin-" + id, "pin-control");
    control.disabled = !included && pins.length === 2;
    return control;
  }

  function list(values, render, ordered = false) {
    const out = node(ordered ? "ol" : "ul");
    for (const value of values) {
      const li = node("li");
      li.append(render(value));
      out.append(li);
    }
    return out;
  }

  function evidenceBody(e) {
    const body = node("div", undefined, "record-body");
    if (Object.hasOwn(evidencePlates, e.id)) {
      const {src, caption, alt, className = "archival-plate"} = evidencePlates[e.id];
      const card = node("figure", undefined, className);
      const img = node("img");
      img.alt = alt;
      img.addEventListener("error", () => { card.hidden = true; });
      img.src = src;
      card.append(img, node("figcaption", caption));
      body.append(card);
    }
    function field(label, content) {
      body.append(node("h4", label), content);
    }
    field("Observed", words("p", e.observed));
    if (e.interpretation) field("Interpretation", words("p", e.interpretation));
    if (e.questions.length) field("Questions", list(e.questions, q => words("span", q)));
    if (e.people.length) field("Related people", list(e.people, n => words("span", n)));
    if (e.related.length) field("Related evidence", list(e.related, id => {
      const linked = book.evidence.find(item => item.id === id);
      const link = node("a", linked.name);
      link.href = "#book-page";
      link.dataset.key = "related-" + e.id + "-" + id;
      link.onclick = event => { event.preventDefault(); openEvidence(id); };
      return link;
    }));
    return body;
  }

  function badge(text) { return node("span", text, "book-mark" + (text === "Unread" ? " unread" : "")); }

  function heading(title, key = "heading") {
    const h = words("h3", title, "page-heading");
    h.tabIndex = -1;
    h.dataset.key = key;
    return h;
  }

  function portrait(person, cls) {
    const face = node("img", undefined, cls);
    face.alt = "";
    face.src = "/static/art/characters/" + encodeURIComponent(person.id) + ".webp";
    face.addEventListener("error", () => { face.hidden = true; });
    return face;
  }

  function statementGroups() {
    const groups = new Map();
    book.statements.forEach((s, i) => {
      if (!groups.has(s.speaker)) groups.set(s.speaker, []);
      groups.get(s.speaker).push({...s, id: "statement-" + i});
    });
    for (const group of groups.values()) group.sort((a, b) => a.turn - b.turn);
    return groups;
  }

  function statementOf(id) { return book.statements[Number(id.slice("statement-".length))]; }

  // Right-hand page when nothing is open: plain counts of what the player holds, never a verdict.
  function ledger(hintText) {
    const out = node("div", undefined, "ledger");
    out.append(node("p", "Case ledger", "eyebrow"), heading("Nothing open"));
    const counts = node("dl", undefined, "ledger-counts");
    for (const [label, value] of [
      ["Evidence", book.evidence.length], ["Unread", book.evidence.filter(e => !e.reviewed).length],
      ["Statements", book.statements.length], ["Open leads", book.leads.length]]) {
      counts.append(node("dt", label), node("dd", String(value)));
    }
    out.append(counts, node("p", hintText, "ledger-hint"));
    return out;
  }

  function evidenceIndex() {
    const out = list(book.evidence, e => {
      const row = button("", () => openEvidence(e.id), "open-" + e.id, "index-entry");
      if (selected === e.id) row.setAttribute("aria-current", "true");
      const title = words("span", e.name, "entry-name");
      title.prepend(sourceIcon(e));
      row.append(title);
      const marks = node("span", undefined, "marks");
      if (!prior.has(e.id)) marks.append(badge("New"));
      if (!e.reviewed) marks.append(badge("Unread"));
      row.append(marks, node("span", "→", "row-arrow"));
      row.lastChild.setAttribute("aria-hidden", "true");
      return row;
    });
    out.className = "book-index";
    if (!book.evidence.length) return node("p", "No evidence collected yet.", "page-empty");
    return out;
  }

  function entryPage(e) {
    const out = document.createDocumentFragment();
    out.append(node("p", "Evidence · " + e.id, "eyebrow"));
    const title = heading(e.name);
    title.prepend(sourceIcon(e));
    title.classList.add("entry-name");
    const actions = node("div", undefined, "entry-actions");
    actions.append(pinControl(e.id));
    out.append(title, evidenceBody(e), actions);
    return out;
  }

  function speakerIndex(groups) {
    if (!groups.size) return node("p", "No statements recorded yet.", "page-empty");
    const out = list([...groups], ([name, group]) => {
      const row = button("", () => chooseSpeaker(name), "speaker-" + name, "index-entry speaker-entry");
      if (speaker === name) row.setAttribute("aria-current", "true");
      const title = words("span", name, "entry-name");
      const person = suspects.find(suspect => suspect.name === name);
      if (person) title.prepend(portrait(person, "statement-portrait"));
      row.append(title);
      const marks = node("span", undefined, "marks");
      marks.append(node("span", group.length + (group.length === 1 ? " statement" : " statements"), "turn-label"));
      if (group.some(s => !prior.has(s.id))) marks.append(badge("New"));
      row.append(marks, node("span", "→", "row-arrow"));
      row.lastChild.setAttribute("aria-hidden", "true");
      return row;
    });
    out.className = "book-index";
    return out;
  }

  function speakerPage(name, group) {
    const out = document.createDocumentFragment();
    out.append(node("p", "Statements", "eyebrow"));
    const title = heading(name);
    title.classList.add("speaker-heading");
    const person = suspects.find(suspect => suspect.name === name);
    if (person) title.prepend(portrait(person, "statement-portrait"));
    const items = list(group, s => {
      const article = node("article");
      article.append(node("span", "Turn " + s.turn, "turn-label"));
      if (!prior.has(s.id)) article.append(badge("New"));
      article.append(words("p", s.text), pinControl(s.id));
      return article;
    }, true);
    items.className = "statement-list";
    out.append(title, items);
    return out;
  }

  function leadsPage() {
    if (!book.leads.length) return node("p", "No active leads.", "page-empty");
    const out = list(book.leads, text => {
      const lead = node("div", undefined, "lead-entry");
      lead.append(words("p", text));
      if (!prior.has("lead-" + text)) lead.append(badge("New"));
      return lead;
    }, true);
    out.className = "lead-list";
    return out;
  }

  function pinnedKind(id) {
    const entry = book.evidence.find(e => e.id === id);
    if (entry) return {label: "Evidence", title: entry.name, people: entry.people};
    const s = statementOf(id);
    return {label: "Statement · Turn " + s.turn, title: s.speaker, people: [s.speaker]};
  }

  // Compare: the two facing pages become page A (left) and page B (right).
  function comparePage(slot) {
    const tag = "AB"[slot];
    const out = node("div", undefined, "compare-page");
    const id = pins[slot];
    const head = node("div", undefined, "compare-head");
    head.append(node("span", tag, "slot-tag"));
    if (!id) {
      head.append(heading("Page " + tag, slot ? "heading" : "index-heading"));
      out.append(head);
      const pick = node("label", undefined, "compare-pick");
      pick.append(node("span", "Choose an entry for page " + tag));
      const select = node("select");
      select.dataset.key = "pick-" + tag;
      select.append(new Option("Choose…", ""));
      const evidence = document.createElement("optgroup");
      evidence.label = "Evidence";
      for (const e of book.evidence) if (!pins.includes(e.id)) evidence.append(new Option(e.name, e.id));
      const said = document.createElement("optgroup");
      said.label = "Statements";
      book.statements.forEach((s, i) => {
        const key = "statement-" + i;
        if (pins.includes(key)) return;
        const text = s.text.length > 60 ? s.text.slice(0, 59) + "…" : s.text;
        said.append(new Option(s.speaker + " · Turn " + s.turn + " · " + text, key));
      });
      for (const group of [evidence, said]) if (group.children.length) select.append(group);
      select.disabled = select.options.length < 2 || pins.length === 2;
      select.onchange = () => {
        if (!select.value || pins.length === 2) return;
        pins.push(select.value);
        draw();
        (slot ? page : index).querySelector("h3")?.focus({preventScroll: true});
      };
      pick.append(select);
      out.append(pick, node("p", "Or choose “Add to comparison” on an evidence entry or a statement.", "compare-empty"));
      return out;
    }
    const kind = pinnedKind(id);
    const title = heading(kind.title, slot ? "heading" : "index-heading");
    title.classList.add("compare-title");
    head.append(title);
    out.append(node("p", "Page " + tag + " · " + kind.label, "eyebrow"), head);
    const entry = book.evidence.find(e => e.id === id);
    if (entry) out.append(evidenceBody(entry));
    else out.append(words("p", statementOf(id).text, "compare-quote"));
    const actions = node("div", undefined, "entry-actions");
    actions.append(pinControl(id));
    if (slot === 0 && pins.length === 2) {
      actions.append(button("⇄ Swap pages", () => {
        pins.reverse();
        draw();
        spread.querySelector('[data-key="swap"]')?.focus({preventScroll: true});
      }, "swap", "swap-pages"));
    }
    out.append(actions);
    if (slot === 1 && pins.length === 2) {
      // Readout: only what both pages already show on their face. Never a judgement.
      const a = pinnedKind(pins[0]), b = kind;
      const shared = a.people.filter(name => b.people.includes(name));
      const readout = node("p", undefined, "compare-readout");
      readout.append(node("b", "A"), " " + a.title + "  ·  ", node("b", "B"), " " + b.title);
      if (shared.length) readout.append(node("span", "Both pages name " + shared.join(", ") + ".", "compare-shared"));
      out.append(readout);
    }
    return out;
  }

  function draw() {
    const focus = spread.contains(document.activeElement) && document.activeElement.dataset.key;
    const left = document.createDocumentFragment();
    const right = document.createDocumentFragment();
    spread.dataset.view = section;
    for (const tab of dialog.querySelectorAll(".book-nav [data-section]")) {
      tab.setAttribute("aria-current", String(section === tab.dataset.section));
    }
    const compare = el("compare-open");
    compare.setAttribute("aria-current", String(section === "compare"));
    compare.replaceChildren(node("span", "4", "ribbon-n"), "Compare (" + pins.length + "/2)");
    compare.firstChild.setAttribute("aria-hidden", "true");
    if (section === "compare") {
      left.append(comparePage(0));
      right.append(comparePage(1));
    } else {
      left.append(heading(names[section], "index-heading"));
      if (section === "evidence") {
        left.append(evidenceIndex());
        const e = selected && book.evidence.find(item => item.id === selected);
        right.append(e ? entryPage(e) : ledger(book.evidence.length
          ? "Choose an entry from the index to read it here."
          : "Inspect the ship and talk to the crew. What you find is filed here."));
      } else if (section === "statements") {
        const groups = statementGroups();
        if (!groups.has(speaker)) speaker = groups.keys().next().value;
        left.append(speakerIndex(groups));
        right.append(speaker ? speakerPage(speaker, groups.get(speaker)) :
          ledger("What people tell you is filed here under their name."));
      } else {
        left.append(leadsPage());
        right.append(ledger("Leads are questions still open. Follow them in the rooms and in conversation."));
      }
    }
    index.replaceChildren(left);
    page.replaceChildren(right);
    if (focus) spread.querySelector('[data-key="' + CSS.escape(focus) + '"]')?.focus({preventScroll: true});
  }

  function rememberVisit(seen) {
    if (!saving()) return;
    try { sessionStorage.setItem(slot + ".visit", JSON.stringify({caseId, seen: [...seen]})); }
    catch { /* The current tab still remembers visits in memory. */ }
  }

  function open(from, destination, readOnly = false) {
    if (dialog.open || !book || !["ready", "readonly"].includes(mode)) return;
    browsingOnly = readOnly;
    if (destination) { section = destination; selected = null; }
    opener = from;
    draw();
    dialog.showModal();
    rememberVisit(stamp());
    restoreOffsets();
    availability();
  }

  function close() {
    if (!dialog.open) return;
    saveOffsets();
    prior = new Set(stamp());
    rememberVisit(prior);
    dialog.close();
    index.replaceChildren();
    page.replaceChildren();
    const destination = opener?.isConnected && !opener.disabled && opener.getClientRects().length
      ? opener : el("room");
    destination.focus({preventScroll: true});
  }

  for (const trigger of openers) trigger.onclick = () => open(trigger);
  for (const tab of dialog.querySelectorAll(".book-nav [data-section]")) tab.onclick = () => navigate(tab.dataset.section);
  el("compare-open").onclick = () => navigate("compare");
  el("close-journal").onclick = close;
  dialog.addEventListener("cancel", event => { event.preventDefault(); close(); });
  document.addEventListener("keydown", event => {
    if (event.defaultPrevented || event.repeat || event.isComposing ||
        event.ctrlKey || event.metaKey || event.altKey ||
        (event.target instanceof Element && event.target.closest(EDITING))) return;
    const key = event.key.toLowerCase();
    if (dialog.open) {
      // J closes; 1–4 turn to Evidence, Statements, Leads, Compare.
      if (key === "j") { event.preventDefault(); close(); }
      else if (/^[1-4]$/.test(key)) { event.preventDefault(); navigate(SECTIONS[Number(key) - 1]); }
      return;
    }
    if (key !== "j" || waiting()) return;
    if (!document.querySelector("#decision[open]") && ["ready", "readonly"].includes(mode)) {
      event.preventDefault();
      open(document.activeElement, undefined, !el("ending").hidden || el("case-file").open);
    }
  });

  return {
    open, close, refresh: availability,
    mode(next) { mode = next; availability(); },
    clear() { close(); book = null; caseId = null; index.replaceChildren(); page.replaceChildren(); availability(); },
    unread(id) { return Boolean(book?.evidence.some(e => e.id === id && !e.reviewed)); },
    update(result) {
      book = result.journal;
      suspects = result.view.suspects;
      if (caseId !== result.case) {
        caseId = result.case;
        pins = []; selected = null; speaker = null; section = "evidence"; prior = new Set(); offsets.clear();
        try {
          const previous = JSON.parse(sessionStorage.getItem(slot + ".visit"));
          if (previous?.caseId === caseId) prior = new Set(previous.seen);
        } catch { /* Optional visit history. */ }
      }
      const available = new Set(stamp());
      pins = pins.filter(id => available.has(id));
      if (selected && !available.has(selected)) selected = null;
      if (dialog.open) draw();
      availability();
    }
  };
}
