const el = id => document.getElementById(id);
// Public cast roles for the current name-and-ID-only suspect projection.
const suspectRoles = {
  maya_chen: "Research scientist",
  daniel_reyes: "Chief engineer",
  thomas_blake: "Investor representative",
  sarah_morgan: "Captain",
  olivia_hart: "Medic",
  lucas_weber: "Documentary filmmaker",
};

export function setupCase({journal, perform, canAct, sessionOnly}) {
  const file = el("case-file"), decision = el("decision"), ending = el("ending");
  const menu = el("options"), observation = document.querySelector("#observation .caption-actions");
  const closeMenu = () => { if (menu?.open) menu.close(); };
  let state, chosen, intent, expected;

  function section(title, key, lines, empty) {
    const group = document.createElement("section");
    const link = document.createElement("a");
    link.href = "#journal";
    link.textContent = title;
    link.setAttribute("aria-label", title + " in the journal");
    link.onclick = event => { event.preventDefault(); journal.open(link, key, true); };
    const heading = document.createElement("h3");
    heading.append(link);
    group.append(heading);
    if (lines.length) {
      const list = document.createElement("ul");
      for (const line of lines) {
        const item = document.createElement("li");
        item.textContent = line;
        item.dir = "auto";
        list.append(item);
      }
      group.append(list);
    } else {
      const text = document.createElement("p");
      text.textContent = empty;
      group.append(text);
    }
    return group;
  }

  el("present-case").onclick = () => {
    if (!canAct() || state.ending || !el("dialogue").open || file.open) return;
    expected = state.save;
    chosen = null;
    const {evidence, statements, leads} = state.journal;
    el("case-records").replaceChildren(
      section("Evidence", "evidence", evidence.map(e => e.name + " · " + (e.reviewed ? "Read" : "Unread")), "No evidence collected."),
      section("Statements", "statements", statements.map(s => s.speaker + " · " + s.text), "No statements recorded."),
      section("Open leads", "leads", leads, "No active leads.")
    );
    // Right-hand page: one portrait card per person, 3 × 2. The radio's name is the person's name.
    el("suspects").replaceChildren(...state.view.suspects.map(person => {
      const label = document.createElement("label");
      label.className = "suspect-card";
      const radio = document.createElement("input");
      radio.type = "radio";
      radio.name = "suspect";
      radio.onchange = () => { chosen = person; el("case-next").disabled = false; };
      radio.setAttribute("aria-label", person.name);
      const photo = document.createElement("span");
      photo.className = "suspect-photo";
      const face = document.createElement("img");
      face.className = "suspect-portrait";
      face.alt = "";
      face.src = "/static/art/characters/" + encodeURIComponent(person.id) + ".webp";
      face.addEventListener("error", () => { face.hidden = true; });
      photo.append(face);
      const plate = document.createElement("span");
      plate.className = "suspect-plate";
      const name = document.createElement("strong");
      name.textContent = person.name;
      plate.append(radio, name);
      const role = person.role || suspectRoles[person.id];
      if (role) {
        const subtitle = document.createElement("small");
        subtitle.id = "suspect-role-" + person.id;
        subtitle.textContent = role;
        radio.setAttribute("aria-describedby", subtitle.id);
        plate.append(subtitle);
      }
      label.append(photo, plate);
      return label;
    }));
    el("case-next").disabled = true;
    file.showModal();
    el("case-title").focus();
  };
  el("case-back").onclick = () => file.close();

  function confirm(action) {
    if (!canAct() || decision.open) return;
    intent = action;
    if (action === "new") {
      expected = state.save;
      el("decision-title").textContent = "Start a new investigation?";
      el("decision-text").textContent = sessionOnly() ? "This will replace this tab’s investigation." :
        "This will replace the saved investigation in every tab.";
    } else {
      el("decision-title").textContent = "Accuse " + chosen.name + "?";
      el("decision-text").textContent = "Captain Morgan will hear your case. Presenting it takes one turn and may close the investigation.";
    }
    decision.showModal();
  }
  el("case-next").onclick = () => { if (chosen) confirm("accuse"); };
  el("ending-new").onclick = el("new-game").onclick = () => confirm("new");
  el("ending-journal").onclick = event => journal.open(event.currentTarget, "evidence", true);
  el("decision-cancel").onclick = () => decision.close();
  el("decision-confirm").onclick = () => {
    if (!decision.open || !canAct()) return;
    decision.close();
    file.close();
    closeMenu();
    perform(intent, intent === "accuse" ? chosen.id : undefined, expected);
  };

  return {
    mode(mode) {
      el("new-game").disabled = el("ending-new").disabled = mode !== "ready";
      el("ending-journal").disabled = !["ready", "readonly"].includes(mode);
      el("ending-note").textContent = mode === "readonly" ? "Read-only in this tab." :
        sessionOnly() ? "Saving is off. This investigation lasts until you reload or close this tab." : "";
      if (mode !== "ready" && mode !== "readonly" && !ending.hidden)
        el("ending-note").textContent = el("message").textContent;
    },
    dismiss() {
      decision.close();
      file.close();
      closeMenu();
      ending.hidden = true;
      el("investigation").hidden = false;
      observation.append(el("recovery"), el("without-saving"));
    },
    update(result, writable, reaction) {
      const changed = state?.save !== result.save;
      const wasClosed = !ending.hidden;
      const replaced = state && state.case !== result.case;
      if (changed || !writable) {
        if ((file.open || decision.open || wasClosed !== Boolean(result.ending)) && el("journal").open)
          journal.close();
        decision.close();
        file.close();
        closeMenu();
      }
      if (state?.case !== result.case) {
        el("case-records").replaceChildren();
        el("suspects").replaceChildren();
        el("decision-title").textContent = el("decision-text").textContent = "";
        el("ending-text").textContent = el("ending-counts").textContent = "";
        chosen = null;
      }
      state = result;
      ending.hidden = !result.ending;
      el("investigation").hidden = !!result.ending;
      if (result.ending) {
        el("ending-recovery").append(el("recovery"), el("without-saving"));
        el("ending-text").textContent = result.ending;
        ending.dataset.outcome = result.outcome || ""; // audio.js picks the ending music
        const solved = ending.dataset.outcome === "substantiated";
        el("ending-title").textContent = solved ? "Case solved" : "Case not solved";
        el("ending-verdict").textContent = solved
          ? "Congratulations! You found Elena's killer and proved it."
          : "Your case did not hold up. Elena's killer is still free aboard the Meridian. Start a new investigation to try again.";
        const art = ending.dataset.outcome === "substantiated" ? "ending_dawn" : "ending_storm";
        const artUrl = `/static/art/scenes/${art}.webp`;
        if (el("ending-art").getAttribute("src") !== artUrl) el("ending-art").src = artUrl;
        const counts = [[result.view.turn, "turn"], [result.journal.evidence.length, "entry"], [result.journal.statements.length, "statement"]];
        el("ending-counts").textContent = counts.map(([n, noun]) => n + " " +
          (n === 1 ? noun : noun === "entry" ? "entries" : noun + "s")).join(" · ");
        if (!wasClosed) el("ending-title").focus();
      } else if (wasClosed || replaced) {
        observation.append(el("recovery"), el("without-saving"));
        if (!el("journal").open) el("room").focus();
      }
      if (changed) {
        el("reaction").hidden = !reaction;
        el("reaction").textContent = reaction ? result.message : "";
        if (reaction && !result.ending) el("reaction").focus({preventScroll: true});
      }
    }
  };
}
