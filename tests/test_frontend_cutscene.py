"""Voiced cutscenes: script/asset consistency (offline) and the opening/ending flow in a browser."""
from __future__ import annotations

from copy import deepcopy
import json
import re
from pathlib import Path

import pytest

from frontend.saves import pack_game
from frontend.server import app
from tests.test_frontend_accusation import KEY, bridge
from tests.test_frontend_journal_tabs import SLOT, browser, enter_investigation, local_game, playwright  # noqa: F401 (fixtures)

ROOT = Path(__file__).resolve().parents[1]
STATIC = ROOT / "frontend/static"
SCRIPT = json.loads((STATIC / "cutscenes.json").read_text(encoding="utf-8"))
LINES = [(name, i, line) for name, scene in SCRIPT["cutscenes"].items() for i, line in enumerate(scene["lines"])]


def _words(text: str) -> list[str]:
    text = re.sub(r"\[[^\]]*\]", " ", text).replace("’", "'").replace("…", " ").replace("...", " ")
    return re.findall(r"[a-z0-9'-]+", text.lower())


def test_every_scene_the_player_triggers_exists():
    assert {"intro", "ending_substantiated", "ending_inconclusive"} <= set(SCRIPT["cutscenes"])


@pytest.mark.parametrize("name,index,line", LINES, ids=[f"{n}-{i}" for n, i, _ in LINES])
def test_line_assets_exist_and_subtitle_matches_spoken_text(name, index, line):
    assert line["speaker"] in SCRIPT["speakers"]
    assert (STATIC / "art" / line["image"]).is_file()
    audio = STATIC / "audio" / line["audio"]
    assert audio.is_file() and audio.suffix == ".ogg"
    assert 0 < audio.stat().st_size < 200_000
    # The subtitle must say exactly what the voice says (tags are direction, not words).
    assert _words(line["tts"]) == _words(line["text"])


def test_sarahs_briefing_is_the_canon_wording():
    bible = (ROOT / "docs/story_bible.md").read_text(encoding="utf-8")
    canon = re.search(r"\*\*Opening dialogue:\*\*\s*>\s*“([^”]+)”", bible).group(1)
    sarah = [line for line in SCRIPT["cutscenes"]["intro"]["lines"] if line["speaker"] == "sarah"]
    assert len(sarah) == 1
    assert _words(sarah[0]["text"]) == _words(canon)


def test_inconclusive_ending_names_no_suspect():
    """The inconclusive ending follows any failed accusation, so it must not reveal the culprit."""
    names = ("maya", "chen", "daniel", "thomas", "olivia", "lucas")
    for line in SCRIPT["cutscenes"]["ending_inconclusive"]["lines"]:
        assert line["speaker"] in {"narrator", "sarah"}
        assert not any(n in _words(line["text"]) for n in names)


def test_substantiated_ending_only_narrator_and_sarah():
    for line in SCRIPT["cutscenes"]["ending_substantiated"]["lines"]:
        assert line["speaker"] in {"narrator", "sarah"}


def _autoplay(page):
    page.add_init_script("localStorage.setItem('cutscene.autoplay', 'on')")


def test_f_toggles_fullscreen_from_the_title_without_starting_the_game(browser, local_game):
    with browser.new_page(viewport={"width": 1280, "height": 760}) as page:
        page.goto(local_game)
        title = page.locator("#title-screen")
        title.wait_for(state="visible")
        page.keyboard.press("f")
        page.wait_for_function("document.fullscreenElement === document.documentElement")
        assert title.is_visible()
        page.keyboard.press("f")
        page.wait_for_function("document.fullscreenElement === null")
        assert title.is_visible()
        assert page.locator("#cutscene").is_hidden()


def test_f_toggles_fullscreen_during_play_when_not_typing(browser, local_game, content):
    with browser.new_page(viewport={"width": 1280, "height": 760}) as page:
        token = pack_game(bridge(content), KEY)
        page.add_init_script(f"if (!localStorage.getItem({SLOT!r})) localStorage.setItem({SLOT!r}, {token!r})")
        enter_investigation(page, local_game)

        page.keyboard.press("f")
        page.wait_for_function("document.fullscreenElement === document.documentElement")
        page.keyboard.press("f")
        page.wait_for_function("document.fullscreenElement === null")

        page.locator("#people [data-npc=sarah_morgan]").click()
        page.locator("#dialogue[open]").wait_for()
        question = page.locator("#question")
        question.press("f")
        assert question.input_value() == "f"
        assert page.evaluate("document.fullscreenElement === null")

        page.locator("#leave").focus()
        page.keyboard.press("f")
        page.wait_for_function("document.fullscreenElement === document.documentElement")
        assert page.locator("#dialogue[open]").is_visible()
        page.keyboard.press("f")
        page.wait_for_function("document.fullscreenElement === null")
        assert page.locator("#dialogue[open]").is_visible()


def test_new_investigation_waits_on_the_title_before_replaying_intro(browser, local_game):
    with browser.new_page(viewport={"width": 1280, "height": 760}) as page:
        _autoplay(page)
        enter_investigation(page, local_game)
        cutscene = page.locator("#cutscene")
        cutscene.wait_for(state="visible")
        page.keyboard.press("Escape")
        cutscene.wait_for(state="hidden")

        page.locator("#menu-open").click()
        page.locator("#new-game").click()
        page.locator("#decision-confirm").click()
        page.locator("#title-screen").wait_for(state="visible")
        assert cutscene.is_hidden()

        page.locator("#title-begin").click()
        cutscene.wait_for(state="visible")
        assert cutscene.get_attribute("data-scene") == "intro"


def test_title_covers_room_b_until_delayed_intro_opens(browser, local_game, playwright):
    with browser.new_page(viewport={"width": 1280, "height": 760}) as page:
        _autoplay(page)
        script_request = []
        page.route("**/static/cutscenes.json", script_request.append)
        page.goto(local_game)
        title = page.locator("#title-screen")
        page.locator("#title-begin").click()
        playwright.expect(title.locator(".title-copy")).to_have_css("opacity", "0")
        playwright.expect(title).to_have_css("opacity", "1")
        assert title.is_visible()
        assert page.locator("#cutscene").is_hidden()

        script_request[0].fulfill(json=SCRIPT)
        page.locator("#cutscene").wait_for(state="visible")
        assert title.is_hidden()


def test_intro_follows_the_title_once_and_can_be_skipped(browser, local_game):
    with browser.new_page(viewport={"width": 1280, "height": 760}) as page:
        _autoplay(page)
        enter_investigation(page, local_game)
        cutscene = page.locator("#cutscene")
        cutscene.wait_for(state="visible")
        assert page.locator("#cutscene-label").inner_text().strip().lower() == "before dawn"
        first = page.locator("#cutscene-text").inner_text()
        assert first.startswith("Wednesday, before dawn")
        page.locator("#cutscene").click()  # advance one line
        page.wait_for_function("t => document.getElementById('cutscene-text').textContent !== t", arg=first)
        page.keyboard.press("Escape")
        cutscene.wait_for(state="hidden")
        assert page.evaluate("document.activeElement.id") == "room"
        page.reload()
        page.locator("body[data-mode=ready]").wait_for()
        page.wait_for_timeout(800)
        assert cutscene.is_hidden()


@pytest.mark.parametrize("outcome", ["substantiated", "inconclusive"])
def test_ending_plays_for_a_closing_accusation_and_returns_to_the_ending(browser, local_game, content, outcome, monkeypatch):
    closing = deepcopy(content)
    closing.rules["accusation"]["allow_continue_after_failure"] = False
    with browser.new_page(viewport={"width": 1280, "height": 760}) as page:
        _autoplay(page)
        token = pack_game(bridge(content, full=outcome == "substantiated"), KEY)
        page.add_init_script(f"if (!localStorage.getItem({SLOT!r})) localStorage.setItem({SLOT!r}, {token!r})")
        enter_investigation(page, local_game)
        monkeypatch.setattr(app.state, "content", closing)
        page.locator("#people [data-npc=sarah_morgan]").click()
        page.locator("#present-case").click()
        page.get_by_role("radio", name="Dr. Maya Chen", exact=True).check()
        page.locator("#case-next").click()
        page.locator("#decision-confirm").click()
        cutscene = page.locator("#cutscene")
        cutscene.wait_for(state="visible")
        assert cutscene.get_attribute("data-scene") == f"ending_{outcome}"
        page.locator("#cutscene-skip").click()
        cutscene.wait_for(state="hidden")
        assert page.locator("#ending").is_visible()
        assert page.locator("#ending").get_attribute("data-outcome") == outcome
        assert page.evaluate("document.activeElement.id") == "ending-title"
        # The same case does not replay its ending on reload.
        page.reload()
        page.locator("#ending").wait_for(state="visible")
        page.wait_for_timeout(800)
        assert cutscene.is_hidden()


def test_cutscenes_stay_out_of_webdriver_sessions_by_default(browser, local_game):
    """Other browser tests click through the title; the cutscene must not cover the stage for them."""
    with browser.new_page() as page:
        enter_investigation(page, local_game)
        page.wait_for_timeout(800)
        assert page.locator("#cutscene").is_hidden()


@pytest.mark.parametrize("skip", [True, False])
def test_unsupported_case_returns_to_sarah_and_can_be_retried(browser, local_game, content, playwright, skip):
    with browser.new_page(viewport={"width": 1280, "height": 760}) as page:
        _autoplay(page)
        token = pack_game(bridge(content), KEY)
        page.add_init_script(f"if (!localStorage.getItem({SLOT!r})) localStorage.setItem({SLOT!r}, {token!r})")
        enter_investigation(page, local_game)
        page.locator("#people [data-npc=sarah_morgan]").click()
        for attempt in range(2):
            page.locator("#present-case").click()
            page.get_by_role("radio", name="Dr. Maya Chen", exact=True).check()
            page.locator("#case-next").click()
            page.locator("#decision-confirm").click()
            cutscene = page.locator("#cutscene")
            cutscene.wait_for(state="visible")
            assert cutscene.get_attribute("data-scene") == "ending_inconclusive"
            if skip:
                page.keyboard.press("Escape")
            else:
                # Advance through both lines to exercise normal completion.
                playwright.expect(page.locator("#cutscene-speaker")).to_have_text("Capt. Sarah Morgan")
                page.keyboard.press("Enter")
                playwright.expect(page.locator("#cutscene-text")).to_contain_text("The storm will pass")
                page.keyboard.press("Enter")
            cutscene.wait_for(state="hidden")
            assert page.locator("#dialogue").is_visible()
            assert page.locator("#ending").is_hidden()
            for category in ("Motive:", "Opportunity:", "Means — accident:", "Means — object:"):
                playwright.expect(page.locator("#lines")).to_contain_text(category)
            assert page.locator("#present-case").is_enabled()
        page.reload()
        page.locator("#dialogue").wait_for(state="visible")
        playwright.expect(page.locator("#lines")).to_contain_text("Motive:")
        page.wait_for_timeout(800)
        assert page.locator("#cutscene").is_hidden()


def test_preview_link_waits_for_a_click_and_uses_the_scene_music(browser, local_game):
    with browser.new_page(viewport={"width": 1280, "height": 760}) as page:
        page.goto(f"{local_game}/?cutscene=ending_inconclusive")
        page.locator(".cutscene-preview-hint").wait_for()
        assert page.locator("#cutscene").is_hidden()
        page.mouse.click(640, 380)
        page.locator("#cutscene").wait_for(state="visible")
        page.wait_for_function("window.gameAudio.state().track === 'ending_wrong'")
        assert page.locator(".cutscene-preview-hint").count() == 0


def test_cutscene_music_is_declared_for_every_scene():
    manifest = json.loads((STATIC / "audio/audio.json").read_text(encoding="utf-8"))
    for scene in SCRIPT["cutscenes"]:
        assert manifest["cutscene"]["music"][scene] in manifest["music"]
