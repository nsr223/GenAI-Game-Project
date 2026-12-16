import {setupCase} from "./case.js";
import {setupJournal} from "./journal.js";
import {setupDialogue} from "./dialogue.js";
import {createShipMapDialog} from "./map.js";
import {clearRoom, hotspotName, loadLayout, showRoom, trackInspection} from "./scene.js";
import {caption, showFreshTitle, showTitle} from "./hud.js";
import {isSlotChange, openFallback, readSave, slot, StorageUnavailable, writeSave} from "./save-slot.js";
import {setupSaveTransfer} from "./save-transfer.js";

const locks = navigator.locks;
const channel = locks && typeof BroadcastChannel === "function" ? new BroadcastChannel(slot) : null;
const scene = document.querySelector(".scene");
const recovery = document.getElementById("recovery");
const withoutSaving = document.getElementById("without-saving");
const message = document.getElementById("message");
const elapsed = document.getElementById("elapsed");
const room = document.getElementById("room");
const note = document.getElementById("session-note");
const notice = document.getElementById("temporary-notice");
const defaultMessage = "Select an object to inspect it, or an exit to move.";
const elsewhere = "The game is open in another tab. Take over to play here.";
const recoveryLabels = {
  error: "Retry", storage: "Retry", invalid: "New game",
  limit: "Return to investigation", readonly: "Take over",
};
// Eyebrows for the amber caption. UI wording only: no game names.
const warningSubjects = {
  error: "Connection", storage: "Saving", invalid: "Saved investigation",
  limit: "Save limit", readonly: "Another tab",
};
let displayed;
let currentCase;
let actionDone;
let running = false;
let syncPending = false;
let retry;
let continueSession;
let fallback;
let established = false;
let sessionOnly = false;
let mode = "busy";
let lastObservation = defaultMessage;
let timer;
let seenTemporaryKey;
// Outcome of the latest "import" action: undefined while running, null on success, else a message.
let importOutcome;
// The amber "saving is off" note shows once in the caption when it first appears.
let sessionNoteFresh = false;

const dialogue = setupDialogue({
  currentSave: () => displayed, canPlay: () => mode === "ready" && !closed,
  saving: () => !sessionOnly, commit: commitDialogue, refreshJournal: () => journal.refresh()
});

const journal = setupJournal({
  review: async (id, caseId) => {
    await dialogue.afterReply();
    while (running) await actionDone;
    if (mode === "ready" && !closed && currentCase === caseId && journal.unread(id)) await perform("review", id);
  },
  waiting: () => dialogue.waiting(), saving: () => !sessionOnly
});

let closed = false;
let latest;
const caseFile = setupCase({journal, perform, canAct: () => mode === "ready", sessionOnly: () => sessionOnly});
const shipMap = createShipMapDialog({
  onMove: id => { if (!closed && mode === "ready") perform("move", id); }
});
document.getElementById("ship-map-open")?.addEventListener("click", () => shipMap.open());
const saveTransfer = setupSaveTransfer({
  currentSave: () => displayed,
  canExport: () => mode === "ready" || mode === "readonly",
  canImport: () => mode === "ready",
  importSave
});
document.getElementById("options").addEventListener("close", () => saveTransfer.reset());

async function importSave(token) {
  await dialogue.afterReply();
  while (running) await actionDone;
  if (mode !== "ready") return "The game is busy. Try again in a moment.";
  importOutcome = undefined;
  await perform("import", token, displayed);
  if (importOutcome === undefined) {
    // Another tab changed the save first, or the request failed.
    return mode === "ready" ? "The save changed in another tab. Try the import again." :
      "The save could not be imported. Check the connection, then try again.";
  }
  return importOutcome;
}

function status(next, text) {
  mode = next;
  journal.mode(next);
  document.body.dataset.mode = next;
  scene.setAttribute("aria-busy", String(next === "busy"));
  for (const button of scene.querySelectorAll("button")) {
    button.setAttribute("aria-disabled", String(next !== "ready"));
  }
  for (const button of document.querySelectorAll("#people button")) button.disabled = next !== "ready";
  message.textContent = text;
  caseFile.mode(next);
  saveTransfer.sync();
  if (warningSubjects[next]) caption.show(warningSubjects[next], {tone: "warn"});
  else if (next === "ready" && caption.tone === "warn" && !sessionNoteFresh) caption.hide();
  if (next === "busy") {
    // Keep an activated recovery button mounted and focused during its request.
    recovery.setAttribute("aria-disabled", "true");
    return;
  }
  clearInterval(timer);
  elapsed.hidden = true;
  withoutSaving.hidden = next !== "storage";
  recovery.hidden = !recoveryLabels[next];
  recovery.setAttribute("aria-disabled", "false");
  if (!recovery.hidden) {
    recovery.textContent = recoveryLabels[next];
    if (next !== "readonly" || scene.contains(document.activeElement)) {
      recovery.focus({preventScroll: true});
    }
  }
}

function startTimer(button) {
  if (!button) return;
  const started = performance.now();
  elapsed.style.setProperty("--origin-x", button.offsetLeft + button.offsetWidth / 2 + "px");
  elapsed.style.setProperty("--origin-y", button.offsetTop + button.offsetHeight / 2 + "px");
  timer = setInterval(() => {
    const seconds = Math.floor((performance.now() - started) / 1000);
    if (seconds < 2) return;
    elapsed.textContent = `Working… ${seconds} s`;
    elapsed.hidden = false;
  }, 250);
}

function showTemporaryNotice(id) {
  if (!id || seenTemporaryKey === id) return;
  seenTemporaryKey = id;
  const key = slot + ".temporary-key-seen";
  if (!sessionOnly) {
    try {
      if (localStorage.getItem(key) === id) return;
      localStorage.setItem(key, id);
    } catch { /* Session storage can still remember the notice. */ }
  }
  try {
    if (sessionStorage.getItem(key) === id) return;
    sessionStorage.setItem(key, id);
  } catch { /* The in-memory check still prevents repeat notices on this page. */ }
  notice.hidden = false;
}

async function request(action, save, target) {
  const response = await fetch("/action", {
    method: "POST", headers: {"Content-Type": "application/json"},
    body: JSON.stringify({action, save, target})
  });
  if (!response.ok) throw new Error("Request failed");
  const result = await response.json();
  showTemporaryNotice(result.temporary_save);
  return result;
}

// Arrivals are announced by #arrival and the title card; the caption only carries
// anything the engine added after the arrival line (e.g. "New topic for …").
function afterArrival(text) {
  return (text || "").split("\n").slice(1).join("\n").trim();
}

function render(result, save, writable, ownDialogue = false, keepObservation = false, reaction = false, acted = {}) {
  if (acted.newInvestigation) showTitle();
  else if (!latest && acted.fresh && result.view.turn === 0 && !result.ending) showFreshTitle();
  latest = result;
  closed = Boolean(result.ending);
  if (result.case !== currentCase) caption.reset();
  currentCase = result.case;
  displayed = save;
  const recoveryFocused = document.activeElement === recovery || document.activeElement === withoutSaving;
  const subject = acted.target ? hotspotName(acted.target) : "";
  const previousRoom = document.body.dataset.room;
  trackInspection(result.case, acted.action === "inspect" ? acted.target : undefined);
  showRoom(result.view);
  const arrived = acted.action === "move" && result.view.location.id !== previousRoom;
  let observation = result.message || defaultMessage;
  if (arrived) observation = afterArrival(result.message) || defaultMessage;
  lastObservation = ownDialogue || keepObservation ? lastObservation : observation;
  status(writable ? "ready" : "readonly", writable ? lastObservation : elsewhere);
  if (writable && !ownDialogue && !keepObservation) {
    if (acted.action === "inspect") caption.show(subject || result.view.location.name, {record: true});
    else if (acted.action === "move" && !arrived) caption.show(subject || result.view.location.name, {tone: "locked", record: true});
    else if (arrived && observation !== defaultMessage) caption.show(result.view.location.name, {record: true});
    else if (!sessionNoteFresh) caption.hide();
  }
  if (writable && sessionNoteFresh && !caption.open) caption.show("Saving", {tone: "warn"});
  dialogue.update(result, writable && !closed, ownDialogue);
  caseFile.update(result, writable, reaction);
  journal.update(result);
  shipMap.update(result.view, {canMove: writable && !closed});
  // audio.js reacts to new evidence, statements and leads in result.events.
  document.dispatchEvent(new CustomEvent("game:result", {detail: result}));
  if (writable && !closed && recoveryFocused) room.focus({preventScroll: true});
}

// Slow model calls run outside the save lock. Only the compare-and-write is serialized.
async function commitDialogue(result, expected, current) {
  async function commit() {
    if (closed || !current() || running || mode !== "ready") return false;
    if (!sessionOnly) {
      if (fallback) {
        if (!await fallback.commit(expected, result.save, current)) return false;
      } else {
        if (readSave() !== expected) return false;
        writeSave(result.save);
      }
    }
    render(result, result.save, true, true);
    return true;
  }
  try {
    const applied = locks && !sessionOnly ? await locks.request(slot, commit) : await commit();
    if (!applied) synchronize();
    return applied;
  } catch (error) {
    if (!(error instanceof StorageUnavailable)) throw error;
    dialogue.leave();
    retry = () => perform("sync");
    continueSession = () => {
      sessionOnly = true;
      note.hidden = false;
      sessionNoteFresh = true;
      fallback?.release().catch(() => {});
      render(result, result.save, true);
    };
    status("storage", error.message);
    return false;
  }
}

async function perform(intent = "sync", target, expected = displayed, button) {
  if (running) {
    if (intent === "sync") syncPending = true;
    return;
  }
  running = true;
  let done;
  actionDone = new Promise(resolve => { done = resolve; });
  const expectedCase = currentCase;
  const previousMode = mode;
  let pending, pendingAction, pendingReaction = false;
  status("busy", intent === "sync" ? "Updating the scene…" : "Action in progress…");
  startTimer(button);
  retry = () => perform(intent, target, expected, button?.isConnected ? button : undefined);
  const execute = async () => {
    while (true) {
      let stored;
      let writable = true;
      if (sessionOnly) {
        stored = displayed ?? null;
      } else if (locks) {
        stored = readSave();
      } else {
        fallback ??= openFallback();
        ({stored, writable} = await fallback.read({initial: !established, takeover: intent === "takeover"}));
        established = true;
        if (intent === "takeover") intent = "sync";
      }

      let action = intent;
      if (intent === "sync" || stored !== expected || !writable) {
        if (stored === displayed && previousMode === "ready" && writable && intent === "sync") {
          status("ready", lastObservation);
          return;
        }
        if (stored === null && !writable) {
          status("readonly", elsewhere);
          return;
        }
        action = stored === null ? "new" : "resume";
      }

      if (action !== "resume" && !sessionOnly) channel?.postMessage("updating");
      await loadLayout();
      let result = action === "import" ? await request(action, target) :
        await request(action, action === "new" ? null : stored, target);
      if (action === "accuse" && !result.error) {
        result = {...latest, ...result, view: {...latest.view, turn: result.turn}, events: [], reply: null};
      }
      if (intent === "review" && action === "resume" && !result.ending && writable && result.case === expectedCase &&
          result.journal?.evidence.some(e => e.id === target && !e.reviewed)) {
        action = "review";
        result = await request(action, stored, target);
      }
      if (!sessionOnly && fallback && (action === "resume" || result.error)) {
        const latest = await fallback.read();
        if (latest.stored !== stored || latest.writable !== writable) {
          intent = "sync";
          continue;
        }
      }
      if (result.error && action === "import") {
        // A refused import leaves the current investigation as it was.
        importOutcome = result.error === "invalid_save" ? "This is not a valid save for this game." : result.message;
        status("ready", lastObservation);
        return;
      }
      if (result.error) {
        if (result.error === "invalid_save") {
          // Retain the refused token until the player explicitly starts a new game.
          displayed = stored;
          dialogue.leave();
          journal.clear();
          caseFile.dismiss();
          shipMap.update(null);
          clearRoom();
        }
        const next = {invalid_save: "invalid", save_limit: "limit"}[result.error] || "error";
        status(writable ? next : "readonly", writable ? result.message : elsewhere);
        return;
      }

      const acted = {action, target: action === "import" ? undefined : target,
        fresh: intent === "sync" && action === "new", newInvestigation: intent === "new" && action === "new"};
      if (action !== "resume" && !sessionOnly) {
        pending = result;
        pendingAction = acted;
        pendingReaction = action === "accuse";
        if (fallback) {
          if (!await fallback.commit(stored, result.save)) {
            pending = undefined;
            intent = "sync";
            continue;
          }
        } else {
          writeSave(result.save);
        }
      }
      if (action === "import") importOutcome = null;
      render(result, action === "resume" ? stored : result.save, writable, false, intent === "review",
        action === "accuse", acted);
      return;
    }
  };

  try {
    if (locks && !sessionOnly && (intent === "accuse" || intent === "review")) {
      // Coalesce identical decisions before tabs queue for the shared save.
      // Even a stale localStorage read in a second renderer cannot resubmit one.
      const decision = [slot, expectedCase, intent, intent === "review" ? target : expected.slice(-64)].join(".");
      await locks.request(decision, {ifAvailable: true}, async lock => {
        if (lock) return locks.request(slot, execute);
        intent = "sync";
        await locks.request(decision, () => locks.request(slot, execute));
      });
    } else if (locks && !sessionOnly) await locks.request(slot, execute);
    else await execute();
  } catch (error) {
    if (error instanceof StorageUnavailable || error?.name === "SecurityError") {
      continueSession = async () => {
        sessionOnly = true;
        note.hidden = false;
        sessionNoteFresh = true;
        fallback?.release().catch(() => {});
        if (pending) render(pending, pending.save, true, false, false, pendingReaction, pendingAction);
        else if (previousMode === "invalid") await perform("new");
        else {
          if (displayed === undefined) {
            try { displayed = readSave(); } catch { /* Start fresh if the save cannot be read. */ }
          }
          await perform();
        }
      };
      const failure = error instanceof StorageUnavailable ? error : new StorageUnavailable(error);
      status("storage", failure.message);
    } else {
      status("error", "The scene could not be updated. Check the connection, then retry.");
    }
  } finally {
    running = false;
    done();
    if (syncPending) {
      syncPending = false;
      synchronize();
    }
  }
}

function synchronize() {
  if (sessionOnly || mode === "storage") return;
  // Events can arrive after a newer write. Always read the current slot.
  try {
    if (locks && !running && mode === "ready" && readSave() === displayed) return;
  } catch { /* perform() displays the storage error and retry control. */ }
  perform();
}

document.addEventListener("keydown", event => {
  if (event.repeat && (event.key === "Enter" || event.key === " ")) event.preventDefault();
  // map.js handles M first (open, or close while the map is on top); never undo that here.
  if ((event.key === "m" || event.key === "M") && !event.defaultPrevented && !event.ctrlKey && !event.metaKey && !event.altKey) {
    const tag = document.activeElement?.tagName;
    if (tag === "INPUT" || tag === "TEXTAREA" || document.querySelector("dialog[open]")) return;
    event.preventDefault();
    shipMap.open();
  }
});
scene.addEventListener("click", event => {
  const button = event.target.closest(".hotspot");
  if (closed || !button || mode !== "ready" || event.detail > 1) return;
  perform(button.dataset.action, button.dataset.target, displayed, button);
});
caption.onDismiss(() => { sessionNoteFresh = false; });
recovery.addEventListener("click", () => {
  if (mode === "invalid") perform("new");
  else if (mode === "readonly") perform("takeover");
  else if (mode === "limit") {
    if (displayed != null) {
      status("ready", lastObservation);
      room.focus({preventScroll: true});
    } else {
      perform();
    }
  } else if (mode === "error" || mode === "storage") retry();
});
withoutSaving.addEventListener("click", () => {
  if (mode === "storage") continueSession();
});
document.getElementById("dismiss-temporary").addEventListener("click", () => {
  notice.hidden = true;
  room.focus({preventScroll: true});
});
window.addEventListener("storage", event => {
  if (isSlotChange(event.key)) synchronize();
});
channel?.addEventListener("message", synchronize);
window.addEventListener("pagehide", () => {
  fallback?.release().catch(() => {});
});
window.addEventListener("pageshow", event => { if (event.persisted) synchronize(); });
perform();
