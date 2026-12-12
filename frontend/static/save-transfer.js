// Menu · Save file: download or copy the current save, and import one from a code or file.
// The save is the same token the browser keeps in local storage. The server re-signs an
// imported save, so a save from another device or server works too.

const el = id => document.getElementById(id);

export function setupSaveTransfer({currentSave, canExport, canImport, importSave}) {
  const code = el("save-code");
  const file = el("save-file");
  const info = el("save-transfer-status");

  function say(text, tone = "") {
    info.textContent = text;
    info.dataset.tone = tone;
  }

  function sync() {
    const exportable = canExport() && Boolean(currentSave());
    el("save-export").disabled = el("save-copy").disabled = !exportable;
    el("save-import").disabled = el("save-import-file").disabled = !canImport();
  }

  el("save-export").addEventListener("click", () => {
    const save = currentSave();
    if (!save) return;
    const stamp = new Date().toISOString().slice(0, 16).replace(/[:T]/g, "-");
    const link = document.createElement("a");
    link.href = URL.createObjectURL(new Blob([save + "\n"], {type: "text/plain"}));
    link.download = `beneath-the-surface-save-${stamp}.txt`;
    document.body.append(link);
    link.click();
    link.remove();
    setTimeout(() => URL.revokeObjectURL(link.href), 1000);
    say("Save downloaded.");
  });

  el("save-copy").addEventListener("click", async () => {
    const save = currentSave();
    if (!save) return;
    try {
      await navigator.clipboard.writeText(save);
      say("Save code copied.");
    } catch {
      // Without clipboard access, show the code so it can be copied by hand.
      code.value = save;
      code.select();
      say("Copy the selected code with Ctrl+C.");
    }
  });

  async function run(text) {
    const token = (text || "").trim();
    if (!token) {
      say("Paste a save code or choose a save file first.", "error");
      return;
    }
    if (!canImport()) return;
    if (!window.confirm("Replace the current investigation with the imported save?")) return;
    say("Importing…");
    el("save-import").disabled = el("save-import-file").disabled = true;
    const failure = await importSave(token);
    sync();
    if (failure) {
      say(failure, "error");
      return;
    }
    code.value = "";
    say("Save imported.");
    el("options").close();
  }

  el("save-import").addEventListener("click", () => run(code.value));
  el("save-import-file").addEventListener("click", () => file.click());
  file.addEventListener("change", async () => {
    const chosen = file.files?.[0];
    file.value = "";
    if (!chosen) return;
    if (chosen.size > 256 * 1024) {
      say("This file is too large to be a save.", "error");
      return;
    }
    run(await chosen.text());
  });

  return {sync, reset: () => say("")};
}
