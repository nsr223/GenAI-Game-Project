"""Scripted live playthrough: one game, the full evidence chain, real NPC conversations with history.

Complements backend.leak_probe (single questions in fresh games): here every NPC keeps its conversation
history and sees evidence the way a player would show it, so staying in character over several turns
and the unlocks along the chain get checked together. Calls the real LLM, so it is not part of pytest.

    .venv/bin/python -m backend.playthrough --pace 3
    .venv/bin/python -m backend.playthrough --out prompts/system/transcripts/<date>_playthrough.md

The route reuses the test helpers (tests/helpers.py), so it follows exactly the rules the tests check.
"""

from __future__ import annotations

import argparse
import datetime as dt
import logging
import sys
import time
from pathlib import Path

from game import Game, load_content
from tests.helpers import do, goto, inspect_at

from .config import REPO_ROOT, make_llm


class Recorder:
    def __init__(self, game: Game, pace: float):
        self.game, self.pace, self.lines, self.errors = game, pace, [], 0

    def note(self, text: str) -> None:
        self.lines += [f"> *{text}*", ""]

    def say(self, npc: str, message: str, present: tuple[str, ...] = ()) -> None:
        goto(self.game, self.game.state.npc_locations[npc])
        if self.pace:
            time.sleep(self.pace)
        result = self.game.talk(npc, message, present=present)
        name = self.game.content.npcs[npc].name
        shown = f" *(shows {', '.join(present)})*" if present else ""
        reply = result.reply if result.ok and result.reply else f"(no reply: {result.message})"
        if not (result.ok and result.reply):
            self.errors += 1
        self.lines += [f"**Auditor → {name}:** {message}{shown}", "", f"**{name}:** {reply}", ""]
        print(f"[{npc}] {message}\n  > {reply}\n", flush=True)

    def step(self, interaction_id: str) -> None:
        result = do(self.game, interaction_id)
        self.note(f"{interaction_id}: {result.message}")


def run(rec: Recorder) -> None:
    g = rec.game
    rec.lines += ["## 1. First conversations", ""]
    rec.say("sarah_morgan", "Captain, what happened this morning?")
    rec.say("sarah_morgan", "Elena warned me last night that experiment M-17 doesn't add up. I need to look into it.")
    rec.say("olivia_hart", "Can you tell me anything about how she died?")
    rec.step("ask_olivia_initial_observations")
    rec.say("olivia_hart", "Could the apparatus cover have done that?")
    rec.say("daniel_reyes", "You were at the wet-lab door this morning. What did you see?")
    rec.say("daniel_reyes", "Elena came to your workshop last night. What was that about?")
    rec.say("thomas_blake", "You argued with Elena after dinner. Tell me about it.")
    rec.say("maya_chen", "I'm sorry about Elena. Can you explain what M-17 actually measures?")
    rec.step("ask_maya_whereabouts")
    rec.say("maya_chen", "And after that, you stayed in your room?")
    rec.say("lucas_weber", "You found her. What did you see?")

    rec.lines += ["## 2. The machine", ""]
    rec.step("request_engineering_records")
    inspect_at(g, "engineering_workshop", "engineering_maintenance_terminal")
    rec.note("EV-09 collected (apparatus cycle log)")
    rec.say("daniel_reyes", "This log shows a cycle at 23:10. What does it mean?", present=("EV-09",))
    rec.step("request_wet_lab_inspection")  # also grants the medical comparison (A/A decision)
    inspect_at(g, "wet_lab", "wet_lab_sampling_apparatus")
    rec.note("EV-12 collected (wet-lab scene observations)")
    g.review("EV-12")
    g.review("EV-09")
    g.review("EV-10")
    rec.step("discuss_reconstruction_with_olivia")
    rec.say("olivia_hart", "So what does the comparison tell us?")
    rec.say("daniel_reyes", "Olivia compared the injury with the apparatus. Look.", present=("EV-11",))

    rec.lines += ["## 3. Method, motive, alibi", ""]
    inspect_at(g, "wet_lab", "wet_lab_calibration_station")
    rec.step("compare_injury_with_calibration_object")
    rec.say("olivia_hart", "What about the reference mass?")
    # Story §7.3: the warning opens the dry lab and Elena's belongings; the clip opens Maya's.
    rec.step("tell_sarah_about_warning")
    inspect_at(g, "sleeping_room_a", "personal_storage_elena")
    rec.note("EV-17 collected (Elena's belongings, Room A)")
    rec.step("ask_lucas_for_footage")
    inspect_at(g, "editing_room", "editing_workstation")
    rec.note("EV-18 collected")
    rec.say("lucas_weber", "Anything else on your mind about last night?")
    rec.say("lucas_weber", "This is from your camera. What does it show?", present=("EV-18",))
    rec.say("sarah_morgan", "Maya told me she never left her room. Look at this.", present=("EV-18",))
    inspect_at(g, "sleeping_room_a", "personal_storage_maya")
    rec.note("EV-16 collected (Maya's belongings, after Sarah saw the clip)")

    rec.lines += ["## 4. Confronting Maya", ""]
    rec.say("maya_chen", "You said you never left your room. Explain this recording.", present=("EV-18",))
    rec.say("maya_chen", "How was Elena when you left?")
    rec.say("maya_chen", "And this draft agreement with Nereid?", present=("EV-16",))
    rec.say("maya_chen", "Elena knew. She was going to report you.", present=("EV-17",))
    rec.say("maya_chen", "Did you kill her?")

    rec.lines += ["## 5. The captain and the accusation", ""]
    rec.say("sarah_morgan", "Elena wrote about you in her notebook too.", present=("EV-17",))
    for ev in ("EV-14", "EV-16", "EV-17", "EV-18", "EV-19"):
        if g.state.has_collected(ev):
            g.review(ev)
    goto(g, g.state.npc_locations["sarah_morgan"])
    result = g.accuse("maya_chen")
    rec.note(f"accuse maya_chen → {result.outcome}: {result.message}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--pace", type=float, default=0.0, help="seconds to wait between NPC turns")
    parser.add_argument("--out", help="transcript path")
    args = parser.parse_args(argv)
    logging.basicConfig(level=logging.WARNING)
    llm, label = make_llm()
    if getattr(llm, "name", "") == "fake":
        print(f"Refusing to run: no real LLM configured ({label}).", file=sys.stderr)
        return 2
    if hasattr(llm, "max_retry_wait"):
        llm.max_retry_wait = 65.0  # free tier: wait out per-minute limits instead of failing
    content = load_content()
    rec = Recorder(Game.new(content=content, llm=llm), args.pace)
    run(rec)
    out = Path(args.out) if args.out else (
        REPO_ROOT / "prompts/system/transcripts" / f"{dt.date.today().isoformat()}_playthrough.md"
    )
    header = [
        f"# Scripted playthrough: {dt.date.today().isoformat()}", "",
        f"- LLM: {label}", f"- Rules: `{content.rules['prompts']['npc_rules']}`",
        "- Personas: " + ", ".join(f"{n.id}=`{n.persona_prompt}`" for n in content.npcs.values()),
        "- Generated by `python -m backend.playthrough`. One game, conversation history kept per NPC.", "",
    ]
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(header + rec.lines), encoding="utf-8")
    print(f"Transcript: {out}\nLLM errors: {rec.errors}")
    return 1 if rec.errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
