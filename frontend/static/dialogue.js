import {formatted, plain} from "./format.js";
import {slot} from "./save-slot.js";
import {hush, lineFor, speak} from "./statements.js";

const el = id => document.getElementById(id);
const panel = el("dialogue");
const field = el("question");
const choices = el("choices");
const transcript = panel.querySelector(".transcript");
const marker = slot + ".dialogue";
const limit = 500;
const failedLine = "There is a pause. No answer comes.";

async function queued(endpoint, body, signal) {
  // One plain request per exchange (no Gradio event stream), so it also works on serverless hosts.
  let response;
  try {
    response = await fetch("/dialogue/" + endpoint, {
      method: "POST", headers: {"Content-Type": "application/json"},
      body: JSON.stringify(body), signal
    });
  } catch (error) {
    if (signal.aborted) throw new Error("Left conversation");
    throw new Error("Reply unavailable");
  }
  if (!response.ok) throw new Error("Reply unavailable");
  return response.json();
}

export function setupDialogue({currentSave, commit, canPlay, saving, refreshJournal}) {
  let state, person, opener, pending, timer, retry, menu, opening = true;
  let selectedEvidence = null;

  let replyDone, finishReply;
  function remember(waiting = false) {
    try {
      if (person && saving()) sessionStorage.setItem(marker, JSON.stringify({npc: person.id, waiting}));
      else sessionStorage.removeItem(marker);
    } catch { /* Session-only mode carries the conversation in memory. */ }
  }

  function tell(text) {
    const line = document.createElement("p");
    line.textContent = plain(text);
    el("spoken").append(line);
  }

  function note(text) {
    if (!text && !saving()) text = "Saving is off. This conversation lasts until you reload or close this tab.";
    el("dialogue-note").textContent = text;
    el("dialogue-note").hidden = !text;
  }

  function append({role, content}) {
    const item = document.createElement("li");
    item.className = "line-" + role;
    if (role === "assistant" || role === "user") {
      const label = document.createElement("span");
      label.className = "line-label";
      label.textContent = role === "user" ? "You" : person.name;
      item.append(label);
    }
    const text = document.createElement("p");
    text.dir = "auto";
    // The player's own words stay exactly as typed; replies may carry **bold** / *italic*.
    if (role === "user") text.textContent = content;
    else text.append(...formatted(content));
    item.append(text);
    // Fixed statements have a recorded voice: offer a replay, once per statement.
    const voiced = role === "user" ? null : lineFor(person.id, content);
    if (voiced && el("lines").lastElementChild?.dataset.voice !== voiced.id) {
      item.dataset.voice = voiced.id;
      const replay = document.createElement("button");
      replay.type = "button";
      replay.className = "line-voice";
      replay.textContent = "▶";
      replay.title = "Play " + person.name + "'s voice";
      replay.setAttribute("aria-label", replay.title);
      replay.addEventListener("click", () => speak(voiced));
      item.append(replay);
    }
    el("lines").append(item);
    el("empty").hidden = true;
  }

  function history() {
    const top = transcript.scrollTop;
    const reading = el("journal").open && top + transcript.clientHeight < transcript.scrollHeight - 2;
    el("lines").replaceChildren();
    el("empty").hidden = false;
    (state.history?.[person.id] || []).forEach(append);
    transcript.scrollTop = reading ? top : transcript.scrollHeight;
  }

  function buttons() {
    const length = Array.from(field.value).length;
    el("counter").textContent = length + " / " + limit;
    const invalid = length > limit;
    field.setAttribute("aria-invalid", String(invalid));
    field.readOnly = Boolean(pending);
    el("send").textContent = retry ? "Retry" : "Send";
    el("send").setAttribute("aria-disabled", String(Boolean(pending) || invalid ||
      (!field.value.trim() && !retry && !selectedEvidence)));
    el("evidence-toggle").textContent = selectedEvidence ? "Evidence selected" : "Evidence";
    el("evidence-toggle").title = selectedEvidence ? selectedEvidence.name : "Select evidence to present";
    el("present-case").hidden = person?.id !== "sarah_morgan";
    el("present-case").disabled = Boolean(pending);
    el("topics-toggle").hidden = !state?.view.topics.some(t => t.npc === person?.id);
    for (const id of ["topics-toggle", "evidence-toggle"]) {
      el(id).disabled = Boolean(pending);
      el(id).setAttribute("aria-expanded", String(menu === id));
    }
  }

  function showMenu(id) {
    menu = id;
    choices.replaceChildren();
    choices.hidden = !id;
    if (id) {
      const topics = id === "topics-toggle";
      const options = topics ? state.view.topics.filter(t => t.npc === person.id) : state.view.evidence;
      for (const [index, option] of options.entries()) {
        const button = document.createElement("button");
        button.type = "button";
        button.className = "chip";
        // Options 1–9 are numbered and can be picked with the number keys.
        if (index < 9) {
          const number = document.createElement("span");
          number.className = "chip-n";
          number.setAttribute("aria-hidden", "true");
          number.textContent = String(index + 1);
          button.append(number);
          button.setAttribute("aria-keyshortcuts", String(index + 1));
        }
        const label = document.createElement("span");
        label.className = "chip-label";
        label.textContent = topics ? option.label : option.name;
        button.append(label);
        if (!topics) button.setAttribute("aria-pressed", String(selectedEvidence?.id === option.id));
        button.onclick = () => {
          if (topics) return submit("topic", option);
          selectedEvidence = selectedEvidence?.id === option.id ? null : option;
          retry = null;
          showMenu(null);
          field.focus();
        };
        choices.append(button);
      }
      if (!options.length) choices.textContent = "You have no evidence to show.";
    }
    buttons();
  }

  function stopWaiting() {
    clearInterval(timer);
    pending?.abort();
    pending = null;
    finishReply?.();
    finishReply = null;
    el("thinking").hidden = true;
  }

  function clearReaction() {
    if (!el("reaction").hidden) {
      el("reaction").hidden = true;
      refreshJournal();
    }
  }

  function leave() {
    if (!person) return;
    const origin = opener || el("people").querySelector('[data-npc="' + CSS.escape(person.id) + '"]');
    stopWaiting();
    clearReaction();
    hush();
    person = null;
    remember();
    panel.close();
    const canFocusOrigin = origin?.isConnected && !origin.disabled && !origin.hidden &&
      origin.getAttribute("aria-disabled") !== "true";
    (canFocusOrigin ? origin : el("room")).focus({preventScroll: true});
    opener = null;
    el("spoken").replaceChildren();
    el("lines").replaceChildren();
    choices.replaceChildren();
  }

  function open(id, interrupted = false, origin = null) {
    if (!canPlay() || panel.open) return;
    person = state?.view.npcs_present.find(p => p.id === id);
    if (!person) return;
    opener = origin;
    el("speaker-role").textContent = person.role;
    el("speaker-name").textContent = person.name;
    // Placeholder art for now; a missing file falls back to the silhouette.
    const portrait = el("portrait").querySelector("img");
    portrait.hidden = true;
    portrait.onload = () => { portrait.hidden = false; };
    portrait.onerror = () => { portrait.hidden = true; };
    portrait.src = "/static/art/characters/" + person.id + ".webp";
    retry = null;
    field.value = "";
    selectedEvidence = null;
    showMenu(null);
    el("spoken").replaceChildren();
    panel.showModal();
    window.scrollTo(0, 0);
    history();
    note(interrupted ? "You left before the answer. Ask again to continue." : "");
    remember();
    field.focus({preventScroll: true});
  }

  async function submit(endpoint, option) {
    if (pending || !person || !canPlay()) return;
    const message = field.value;
    if (Array.from(message).length > limit || (endpoint === "talk" && !option && !message.trim())) return;
    clearReaction();
    hush();
    const expected = currentSave();
    const ticket = new AbortController();
    const current = () => pending === ticket && !ticket.signal.aborted && currentSave() === expected;
    const data = {save: expected, target: person.id};
    let outgoing;
    if (endpoint === "topic") {
      data.topic = option.id;
      outgoing = option.question || option.label;
    } else {
      data.message = message;
      data.present = option ? [option.id] : [];
      if (option) window.gameAudio?.play("present_evidence");
      outgoing = ((option ? "[I show you: " + option.name + "] " : "") + message.trim()).trim();
    }
    retry = null;
    pending = ticket;
    replyDone = new Promise(resolve => { finishReply = resolve; });
    const start = performance.now();
    showMenu(null);
    append({role: "user", content: outgoing});
    tell("You: " + outgoing);
    if (endpoint === "talk") field.value = "";
    field.focus({preventScroll: true});
    buttons();
    el("thinking").textContent = person.name + " is thinking…";
    el("thinking").hidden = false;
    transcript.scrollTop = transcript.scrollHeight;
    note("Leaving before the answer discards this exchange.");
    remember(true);
    timer = setInterval(() => {
      const seconds = Math.floor((performance.now() - start) / 1000);
      if (seconds >= 2) el("thinking").textContent = person.name + " is thinking… " + seconds + " s";
    }, 200);
    let acknowledged = false;
    try {
      const result = await queued(endpoint, data, ticket.signal);
      if (!current()) return;
      if (result.error) throw new Error(result.error);
      if (!await commit(result, expected, current)) {
        if (current()) {
          history();
          field.value = message;
          retry = {endpoint, option};
          note("The investigation has changed. Try your question again.");
        }
        return;
      }
      if (pending !== ticket) return;
      acknowledged = true;
      // The engine may retain deterministic evidence effects even if the voice failed.
      if (result.retryable) {
        field.value = message;
        retry = {endpoint, option};
      } else if (endpoint === "talk") {
        selectedEvidence = null;
      }
      if (result.reply) tell(person.name + ": " + result.reply);
      if (result.message) tell(result.message);
      const notices = [];
      for (const line of (result.history[person.id] || []).slice().reverse()) {
        if (line.role !== "notice") break;
        tell(line.content);
        notices.push(line.content);
      }
      speak(lineFor(person.id, result.reply, result.message, ...notices));
      note("");
    } catch (error) {
      if (!current()) return;
      history();
      const explanation = error.message === "save_limit" ? "This exchange would exceed the save size limit." : failedLine;
      append({role: "narration", content: explanation});
      tell(explanation);
      field.value = message;
      retry = {endpoint, option};
      note("");
    } finally {
      if (pending === ticket) {
        stopWaiting();
        // Navigation can close the event stream before pagehide. A transport
        // failure must leave the reload marker until the player acknowledges it.
        remember(!acknowledged);
        buttons();
        if (!el("journal").open) transcript.scrollTop = transcript.scrollHeight;
      }
    }
  }

  document.addEventListener("click", e => {
    const button = e.target.closest("#people [data-npc], #hotspots .stage-pin");
    if (button && e.detail <= 1) open(button.dataset.npc, false, button);
  });
  panel.addEventListener("cancel", e => { e.preventDefault(); leave(); });
  // 1–9 pick the numbered topic or evidence option, unless the player is typing.
  document.addEventListener("keydown", e => {
    if (!panel.open || choices.hidden || e.ctrlKey || e.metaKey || e.altKey || e.isComposing || e.repeat) return;
    if (!/^[1-9]$/.test(e.key) || document.querySelector("dialog[open]:not(#dialogue)")) return;
    if (e.target instanceof Element && e.target.closest("input, textarea, select, [contenteditable]")) return;
    const choice = choices.querySelectorAll("button.chip")[Number(e.key) - 1];
    if (!choice || pending) return;
    e.preventDefault();
    choice.focus({preventScroll: true});
    choice.click();
  });
  el("leave").onclick = leave;
  window.addEventListener("resize", () => {
    if (panel.open) transcript.scrollTop = transcript.scrollHeight;
  });
  field.oninput = () => {
    const tooLong = Array.from(field.value).length > limit;
    if (tooLong || field.getAttribute("aria-invalid") === "true") {
      note(tooLong ? "Shorten your question to 500 characters." : "");
    }
    if (retry && !retry.option) retry = null;
    buttons();
  };
  el("composer").onsubmit = e => {
    e.preventDefault();
    submit(retry?.endpoint || "talk", retry?.option || selectedEvidence);
  };
  for (const id of ["topics-toggle", "evidence-toggle"]) {
    el(id).onclick = () => { clearReaction(); showMenu(menu === id ? null : id); };
  }

  return {
    leave,
    waiting: () => Boolean(pending),
    afterReply: () => pending ? replyDone : undefined,
    update(result, writable, ownCommit = false) {
      const changed = state?.save !== result.save;
      const previousHistory = state?.history?.[person?.id];
      state = result;
      if (person && (!writable || !result.view.npcs_present.some(p => p.id === person.id))) leave();
      if (person && changed) {
        const interrupted = pending && !ownCommit;
        if (interrupted) {
          stopWaiting();
          remember();
          note("The investigation continued in another tab. Ask again to continue.");
        }
        if (interrupted || JSON.stringify(previousHistory) !== JSON.stringify(result.history?.[person.id])) history();
        showMenu(menu);
      }
      if (opening) {
        opening = false;
        if (!saving() || !writable) return;
        try {
          const saved = JSON.parse(sessionStorage.getItem(marker));
          if (saved) open(saved.npc, saved.waiting);
        } catch { /* Restoring a dialogue is optional. */ }
      }
    }
  };
}
