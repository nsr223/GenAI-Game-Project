"""Fixed NPC statements are said word for word and have a pre-recorded voice line.

The game ships with ``prompts.statement_delivery: verbatim`` (data/rules.yaml). The LLM mode is
covered in test_statements.py.
"""

import json
import shutil
import subprocess

import pytest

from backend.llm import FakeLLM
from frontend.saves import pack_game
from frontend.server import act
from game import Game
from tests.helpers import goto
from tests.test_frontend_journal_tabs import SAVE_SECRET, SLOT, browser, local_game, playwright  # noqa: F401

MAYA_CLAIM = "I was already in bed when Olivia came in. I did not leave the room again that night."
QUESTION = "Where were you last night?"
KEY = b"statement-voice-fixture".ljust(32, b".")


@pytest.fixture(scope="module")
def manifest(repo_root):
    return json.loads((repo_root / "frontend/static/audio/statements.json").read_text(encoding="utf-8"))


def unquote(text):
    return " ".join(text.strip().strip('"“”').split())


def fixed_texts(content):
    """Every fixed NPC wording in the interactions: (npc, text) -> where it comes from."""
    texts = {}
    for inter in content.interactions.values():
        claim = inter.effects.get("record_claim")
        if claim and not claim.get("tbd"):
            texts[(inter.npc, unquote(claim["text"]))] = inter.id
        for field in ("result_text", "blocked_text"):
            value = getattr(inter, field) or ""
            if value.strip().startswith('"'):  # quoted direct speech, not narration
                texts[(inter.npc, unquote(value))] = f"{inter.id}.{field}"
    return texts


def test_shipped_rules_say_statements_verbatim(content):
    assert content.rules["prompts"]["statement_delivery"] == "verbatim"


def test_statement_is_said_verbatim_without_a_model_call(content):
    llm = FakeLLM(["Something else entirely."])
    game = Game.new(content=content, llm=llm)
    goto(game, "dry_lab")
    result = game.interact("ask_maya_whereabouts")
    assert result.ok and result.reply == MAYA_CLAIM and result.message == ""
    assert not llm.calls
    assert game.state.claims[0].text == MAYA_CLAIM
    assert game.state.conversations["maya_chen"] == [
        {"role": "user", "content": QUESTION}, {"role": "assistant", "content": MAYA_CLAIM}]
    # The next free question sees it as already said, in the history the model receives.
    assert game.talk("maya_chen", "Are you sure?").ok
    assert [m["content"] for m in llm.calls[0]["messages"]] == [QUESTION, MAYA_CLAIM, "Are you sure?"]


def test_statement_is_said_verbatim_without_any_model(content):
    game = Game.new(content=content)
    goto(game, "dry_lab")
    result = game.interact("ask_maya_whereabouts")
    assert result.reply == MAYA_CLAIM


def test_chat_shows_the_statement_once_as_the_answer(content):
    game = Game.new(content=content, llm=FakeLLM())
    goto(game, "dry_lab")
    option = next(t for t in act({"action": "resume", "save": pack_game(game, KEY)}, KEY, content)["view"]["topics"]
                  if t["label"] == "Ask Maya where she was last night")
    result = act({"target": "maya_chen", "topic": option["id"], "save": pack_game(game, KEY)},
                 KEY, content, endpoint="topic", voice=FakeLLM())
    assert result["reply"] == MAYA_CLAIM
    assert [(line["role"], line["content"]) for line in result["history"]["maya_chen"]] == [
        ("user", QUESTION), ("assistant", MAYA_CLAIM), ("notice", "Statement recorded · “" + MAYA_CLAIM + "”")]


def test_every_fixed_statement_has_a_voice_line_with_the_same_words(content, manifest):
    lines = {(line["npc"], unquote(line["text"])): line for line in manifest["lines"]}
    missing = {where for key, where in fixed_texts(content).items() if key not in lines}
    assert not missing, f"no voice line (or reworded since recording): {sorted(missing)}"
    stale = {line["id"] for key, line in lines.items() if key not in fixed_texts(content)}
    assert not stale, f"voice lines whose wording is gone from interactions.yaml: {sorted(stale)}"
    assert len({line["id"] for line in manifest["lines"]}) == len(manifest["lines"])


def test_voice_files_exist_and_are_short_mono_ogg(repo_root, manifest):
    for line in manifest["lines"]:
        path = repo_root / "frontend/static/audio" / line["file"]
        assert path.is_file() and path.suffix == ".ogg", line["file"]
        assert 20_000 < path.stat().st_size < 400_000, line["file"]
        assert path.read_bytes()[:4] == b"OggS", line["file"]


def test_voice_lines_are_spoiler_free(manifest):
    # Spoken before the case is solved: none of the solution's terms.
    for line in manifest["lines"]:
        for term in ("22:35", "22:45", "reference mass", "calibration", "Nereid", "killed", "struck"):
            assert term.lower() not in line["text"].lower(), line["id"]


def test_voice_matching_in_the_browser_module(repo_root, tmp_path):
    """statements.js finds a line only by NPC and exact wording (quotes and spacing ignored)."""
    node = shutil.which("node") or ""
    if not node:
        pytest.skip("Node is optional")
    manifest = (repo_root / "frontend/static/audio/statements.json").read_text(encoding="utf-8")
    # A .mjs copy loads as an ES module on every Node version (and by file URL on Windows too).
    module = tmp_path / "statements.mjs"
    shutil.copyfile(repo_root / "frontend/static/statements.js", module)
    script = f"""
      globalThis.fetch = async () => ({{ok: true, json: async () => ({manifest})}});
      const m = await import({json.dumps(module.resolve().as_uri())});
      await m.ready;
      const out = [
        m.lineFor("maya_chen", {json.dumps(MAYA_CLAIM)})?.id,
        m.lineFor("maya_chen", "Statement recorded · “" + {json.dumps(MAYA_CLAIM)} + "”")?.id,
        m.lineFor("olivia_hart", "\\"I can't give you a reliable cause yet. We need to know exactly what that " +
          "apparatus did, and compare it with the injuries.   The initial scene isn't enough.\\"")?.id,
        m.lineFor("thomas_blake", {json.dumps(MAYA_CLAIM)}) ?? null,
        m.lineFor("maya_chen", "I was in bed.") ?? null,
        m.lineFor("maya_chen", null, undefined, "") ?? null,
      ];
      console.log(JSON.stringify(out));
    """
    result = subprocess.run([node, "--input-type=module", "-e", script], capture_output=True, text=True,
                            encoding="utf-8", check=True)
    assert json.loads(result.stdout) == [
        "ask_maya_whereabouts", "ask_maya_whereabouts", "discuss_reconstruction_with_olivia.blocked",
        None, None, None]


def test_browser_plays_the_voice_and_offers_a_replay(browser, local_game, playwright, content):  # noqa: F811
    game = Game.new(content=content)
    goto(game, "dry_lab")
    key = SAVE_SECRET.encode()
    token = pack_game(game, key)
    page = browser.new_page()
    page.add_init_script(f"localStorage.setItem({SLOT!r}, {token!r})")

    # The test server has no Gradio queue routes; answer the queue call with the real server logic.
    def queue_call(route):
        body = route.request.post_data_json["data"][0]
        reply = act(body, key, content, endpoint="topic", voice=FakeLLM())
        route.fulfill(json={"event_id": "e1"})
        page.route("**/gradio_api/call/topic/e1", lambda stream: stream.fulfill(
            content_type="text/event-stream", body="event: complete\ndata: " + json.dumps([reply]) + "\n\n"))
    page.route("**/gradio_api/call/topic", queue_call)

    page.goto(local_game)
    page.locator("body[data-mode=ready]").wait_for()
    # Record what audio.js is asked to play instead of decoding sound in a headless browser.
    page.evaluate("""() => { window.spoken = [];
        window.gameSpeech = {speak: file => { window.spoken.push(file); return null; }, hush() {}}; }""")
    page.locator('#people [data-npc="maya_chen"]').click()
    page.locator("#topics-toggle").click()
    page.get_by_role("button", name="Ask Maya where she was last night").click()
    answer = page.locator("#lines .line-assistant").last
    playwright.expect(answer).to_contain_text("I did not leave the room again that night.")
    playwright.expect(page.locator("#lines .line-voice")).to_have_count(1)  # not again on the notice
    assert page.evaluate("window.spoken") == ["voice/statements/maya_whereabouts.ogg"]
    answer.locator(".line-voice").click()
    playwright.expect(page.locator("#lines .line-voice")).to_have_count(1)
    assert page.evaluate("window.spoken") == ["voice/statements/maya_whereabouts.ogg"] * 2
