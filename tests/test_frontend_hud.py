"""Porthole & Margin HUD: offline markup/font checks (Phase 1) and browser checks for the
full-bleed stage (Phase 1), the observation caption, nameplates and dialogue rail (Phase 2)."""
from __future__ import annotations

from copy import deepcopy
from html.parser import HTMLParser
from pathlib import Path
import re

from PIL import Image
import pytest

from tests.test_frontend_accusation import KEY, accuse, bridge
from tests.test_frontend_journal_tabs import enter_investigation, local_game, playwright  # noqa: F401 (fixtures)
from tests.test_frontend_stage import (  # noqa: F401 (fixture)
    capture_errors,
    capture_external_requests,
    enter_room,
    move,
    webgl_browser,
)

ROOT = Path(__file__).resolve().parents[1]
STATIC = ROOT / "frontend/static"
FONTS = STATIC / "vendor/fonts"


class _Elements(HTMLParser):
    def __init__(self):
        super().__init__()
        self.stack: list[dict] = []
        self.found: list[tuple[dict, tuple[dict, ...]]] = []

    def handle_starttag(self, tag, attrs):
        element = {"tag": tag, **{k: v or "" for k, v in attrs}}
        self.found.append((element, tuple(self.stack)))
        if tag not in {"img", "input", "meta", "link", "br", "hr", "source"}:
            self.stack.append(element)

    def handle_endtag(self, tag):
        while self.stack:
            if self.stack.pop()["tag"] == tag:
                break


def _parse():
    parser = _Elements()
    parser.feed((STATIC / "index.html").read_text(encoding="utf-8"))
    return parser.found


@pytest.mark.parametrize("scene", ["title_storm", "ending_dawn", "ending_storm"])
def test_exterior_art_is_local_and_optimized(scene):
    path = STATIC / "art" / "scenes" / f"{scene}.webp"
    assert 0 < path.stat().st_size < 450_000
    with Image.open(path) as art:
        assert art.format == "WEBP"
        assert art.size == (1600, 900)
        art.load()


def test_fresh_title_pauses_the_stage_and_resumed_case_opens_directly(webgl_browser, local_game):
    with webgl_browser.new_page(viewport={"width": 1440, "height": 900}, reduced_motion="no-preference") as page:
        page.add_init_script(
            """window.__raf = 0;
            const raf = window.requestAnimationFrame.bind(window);
            window.requestAnimationFrame = cb => { window.__raf++; return raf(cb); };"""
        )
        errors = capture_errors(page)
        external = capture_external_requests(page, local_game)
        rate = "() => new Promise(resolve => { const n = window.__raf; setTimeout(() => resolve(window.__raf - n), 400); })"
        page.goto(local_game)
        title = page.locator("#title-screen")
        title.wait_for()
        assert title.bounding_box() == {"x": 0, "y": 0, "width": 1440, "height": 900}
        assert page.locator(".hud").is_hidden()
        assert page.locator(".title-art").evaluate("img => img.decode().then(() => img.naturalWidth)") == 1600
        page.locator(".eye-level-room canvas").wait_for(timeout=15000)
        assert page.evaluate(rate) == 0

        page.keyboard.press("j")
        page.keyboard.press("Escape")
        assert not page.locator("dialog[open]").count()
        page.locator("#title-sound").click()
        assert page.locator("#title-sound").get_attribute("aria-pressed") == "false"
        assert page.locator("#sound-toggle").get_attribute("aria-pressed") == "false"
        # A new case opens with the film; the title stays underneath until it ends or is skipped.
        title.locator("#title-begin").click()
        intro = page.locator("#intro")
        intro.wait_for()
        assert page.evaluate("document.activeElement.id") == "intro-skip"
        assert intro.locator("video.showing").evaluate("v => v.getAttribute('src')") == "/static/intro/01_vessel_in_storm.mp4"
        assert intro.locator("video.showing").evaluate("v => v.muted")  # follows the title's Sound toggle
        assert title.is_visible()
        page.keyboard.press("Escape")
        intro.wait_for(state="hidden")
        title.wait_for(state="hidden")
        assert not page.locator("dialog[open]").count()
        assert page.locator(".hud").is_visible()
        assert page.evaluate("sessionStorage.getItem('hud.title-dismissed')") == "1"
        assert page.evaluate(rate) > 0

        page.reload()
        page.locator("body[data-mode=ready]").wait_for()
        assert title.is_hidden()
        page.locator("#menu-open").click()
        page.locator("#title-open").click()
        title.wait_for()
        # Reopened from the menu: no film, the title fades as before.
        duration = title.evaluate("""title => {
            title.querySelector("#title-begin").click();
            return title.getAnimations()[0].effect.getTiming().duration;
        }""")
        assert duration == 280
        title.wait_for(state="hidden")
        assert page.locator("#intro").is_hidden()
        page.locator("#menu-open").click()
        page.locator("#title-open").click()
        title.wait_for()
        page.emulate_media(reduced_motion="reduce")
        assert title.evaluate("""title => {
            title.querySelector("#title-begin").click();
            return title.hidden && title.getAnimations().length === 0;
        }""")
        move(page, "crew_quarters")
        page.evaluate("sessionStorage.clear()")
        page.reload()
        page.locator("body[data-mode=ready][data-room=crew_quarters]").wait_for()
        assert int(page.locator("#turn").text_content()) > 0
        assert title.is_hidden()
        assert not errors
        assert not external


def _closed_save(content, outcome):
    if outcome == "substantiated":
        game = bridge(content, full=True)
        target = content.rules["accusation"]["culprit"]
    else:
        content = deepcopy(content)
        content.rules["accusation"]["allow_continue_after_failure"] = False
        game = bridge(content)
        target = "sarah_morgan"
    result = accuse(content, pack_game(game, KEY), target)
    assert result["outcome"] == outcome
    return result["save"]


@pytest.mark.parametrize("width,height", [(1440, 900), (1280, 720)])
@pytest.mark.parametrize("outcome,art", [("substantiated", "ending_dawn"), ("inconclusive", "ending_storm")])
def test_ending_art_fills_the_viewport(webgl_browser, local_game, content, width, height, outcome, art):
    with webgl_browser.new_page(viewport={"width": width, "height": height}, reduced_motion="reduce") as page:
        errors = capture_errors(page)
        external = capture_external_requests(page, local_game)
        token = _closed_save(content, outcome)
        page.add_init_script(f"localStorage.setItem({SLOT!r}, {token!r})")
        page.goto(local_game)
        ending = page.locator(f'#ending[data-outcome="{outcome}"]')
        ending.wait_for()
        image = ending.locator("#ending-art")
        assert image.get_attribute("src") == f"/static/art/scenes/{art}.webp"
        assert image.evaluate("img => img.decode().then(() => img.naturalWidth)") == 1600
        assert image.bounding_box() == {"x": 0, "y": 0, "width": width, "height": height}
        assert _inside(ending.locator(".ending-card").bounding_box(), width, height)
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth && document.documentElement.scrollHeight <= innerHeight")
        assert page.locator("#title-screen").is_hidden()
        ending.locator("#ending-new").click()
        page.locator("#decision-confirm").click()
        page.locator("body[data-mode=ready][data-room=sleeping_room_b]").wait_for()
        assert page.locator("#title-screen").is_hidden()
        assert ending.is_hidden()
        assert not errors
        assert not external


def _one(found, **match):
    hits = [(e, parents) for e, parents in found if all(e.get(k) == v for k, v in match.items())]
    assert len(hits) == 1, match
    return hits[0]


def test_vendored_fonts_are_offline_licensed_and_small():
    files = sorted(FONTS.glob("*.woff2"))
    assert {f.name for f in files} == {
        "instrument-serif-latin-400-normal.woff2",
        "instrument-serif-latin-400-italic.woff2",
        "source-serif-4-latin-wght-normal.woff2",
        "ibm-plex-mono-latin-500-normal.woff2",
        "ibm-plex-mono-latin-600-normal.woff2",
    }
    assert sum(f.stat().st_size for f in files) <= 300 * 1024
    for name in ("instrument-serif", "source-serif-4", "ibm-plex-mono"):
        assert "SIL Open Font License" in (FONTS / f"OFL-{name}.txt").read_text(encoding="utf-8")
    css = (STATIC / "scene.css").read_text(encoding="utf-8")
    urls = re.findall(r'url\("([^"]+\.woff2)"\)', css)
    assert urls and all((STATIC / url).is_file() for url in urls)
    for path in (STATIC / "index.html", STATIC / "scene.css", STATIC / "hud.js", STATIC / "dialogue.css"):
        # Inline SVG cursors name the SVG namespace; that is an identifier, not a request.
        text = path.read_text(encoding="utf-8").replace("http://www.w3.org/2000/svg", "")
        assert not re.search(r"https?://", text), path


def test_hud_markup_keeps_the_test_contract():
    found = _parse()
    dock, _ = _one(found, tag="nav", **{"class": "hud-dock glass"})
    for match in ({"id": "ship-map-open"}, {"id": "menu-open"}, {"class": "journal-open"}):
        element, parents = _one([(e, p) for e, p in found if dock in p], **match)
        assert element["aria-keyshortcuts"] in {"M", "J", "Escape"}
    assert _one(found, id="menu-open")[0]["aria-haspopup"] == "dialog"
    options, _ = _one(found, id="options")
    assert options["tag"] == "dialog" and "drawer" in options["class"]
    for inside in ("turn", "new-game"):
        assert options in _one(found, id=inside)[1]
    for required in ("room", "deck", "present", "people", "message", "recovery", "without-saving",
                     "session-note", "temporary-notice", "arrival", "observation", "hotspots", "room-image"):
        _one(found, id=required)
    assert not [e for e, _ in found if "masthead" in e.get("class", "") or e.get("class") == "location-bar"]


def test_phase2_caption_toasts_and_rail_markup():
    found = _parse()
    caption, _ = _one(found, id="observation")
    assert caption["tag"] == "section" and "caption" in caption["class"].split() and "hidden" in caption
    assert caption["aria-labelledby"] == "caption-subject"
    for inside in ("caption-subject", "message", "session-note", "recovery", "without-saving", "notes-toggle", "notes"):
        assert caption in _one(found, id=inside)[1], inside
    message, _ = _one(found, id="message")
    assert (message["role"], message["aria-live"], message["aria-atomic"]) == ("status", "polite", "true")
    close, parents = _one(found, **{"class": "icon-button caption-close"})
    assert caption in parents and close["aria-label"] == "Dismiss note"
    toasts, _ = _one(found, id="toasts")
    assert toasts["aria-live"] == "polite" and toasts["popover"] == "manual"
    rail, _ = _one(found, id="dialogue")
    assert rail["tag"] == "dialog" and "rail-dialog" in rail["class"].split()
    for inside in ("portrait", "speaker-name", "speaker-role", "leave", "present-case", "reaction", "lines",
                   "thinking", "topics-toggle", "evidence-toggle", "choices", "composer", "question", "send",
                   "counter", "dialogue-note", "spoken"):
        assert rail in _one(found, id=inside)[1], inside
    head = [e for e, _ in found if e.get("class") == "dialogue-head"][0]
    for inside in ("speaker-name", "present-case", "leave"):
        assert head in _one(found, id=inside)[1], inside


@pytest.mark.parametrize("width,height", [(1440, 900), (1280, 720)])
def test_full_bleed_stage_exit_strip_menu_and_render_pause(webgl_browser, local_game, width, height):
    rate = "() => new Promise(r => { const n = window.__raf; setTimeout(() => r(window.__raf - n), 600); })"
    with webgl_browser.new_page(viewport={"width": width, "height": height}, device_scale_factor=1) as page:
        page.add_init_script(
            """(() => { const raf = window.requestAnimationFrame.bind(window); window.__raf = 0;
               window.requestAnimationFrame = cb => { window.__raf++; return raf(cb); }; })()"""
        )
        errors = capture_errors(page)
        external = capture_external_requests(page, local_game)
        enter_room(page, local_game, "mess_hall")
        page.locator(".eye-level-room canvas").wait_for(timeout=15000)

        # The live WebGL canvas fills the whole viewport.
        canvas = page.locator(".eye-level-room canvas").bounding_box()
        assert (canvas["x"], canvas["y"], canvas["width"], canvas["height"]) == (0, 0, width, height)

        # The "behind you" exit is a chip inside the bottom of the frame.
        scene = page.locator(".scene").bounding_box()
        chip = page.locator(".stage-edge[data-target=main_corridor]").bounding_box()
        assert scene["x"] <= chip["x"] and chip["x"] + chip["width"] <= scene["x"] + scene["width"]
        assert height - 88 <= chip["y"] and chip["y"] + chip["height"] <= scene["y"] + scene["height"]

        # HUD surfaces stay on screen; the dock hosts the sound toggle; the roster stays clickable.
        assert page.locator("#observation").is_hidden()  # the caption only rises on inspect
        for selector in (".room-pill", "#present", ".hud-dock"):
            box = page.locator(selector).bounding_box()
            assert box and box["x"] >= 0 and box["y"] >= 0, selector
            assert box["x"] + box["width"] <= width and box["y"] + box["height"] <= height, selector
        assert page.locator(".hud-dock #sound-toggle").count() == 1
        assert page.locator("#people [data-npc=thomas_blake]").is_visible()

        # Esc from explore opens the menu and pauses the render loop; Esc again resumes it.
        page.mouse.move(width * 0.3, height * 0.9)
        assert page.evaluate(rate) > 10
        page.keyboard.press("Escape")
        page.locator("#options[open]").wait_for()
        page.wait_for_timeout(100)
        assert page.evaluate(rate) == 0
        page.keyboard.press("Escape")
        page.locator("#options").wait_for(state="hidden")
        assert page.evaluate(rate) > 10
        assert not errors
        assert not external



def _center(box):
    return box["x"] + box["width"] / 2, box["y"] + box["height"] / 2


@pytest.mark.parametrize("width,height", [(1440, 900), (1280, 720)])
def test_inspect_raises_caption_and_escape_dismisses_it_before_the_menu(webgl_browser, local_game, width, height):
    with webgl_browser.new_page(viewport={"width": width, "height": height}, device_scale_factor=1,
                                reduced_motion="reduce") as page:
        errors = capture_errors(page)
        external = capture_external_requests(page, local_game)
        enter_room(page, local_game, "mess_hall")
        page.locator(".eye-level-room canvas").wait_for(timeout=15000)
        caption = page.locator("#observation")
        assert caption.is_hidden()  # arrival text is not shown visually
        assert "Mess Hall" in page.locator("#arrival").inner_text()

        name = page.locator("button.hotspot[data-target=mess_table] .hotspot-label").text_content()
        page.mouse.click(*_center(page.locator("button.hotspot[data-target=mess_table] .symbol").bounding_box()))
        page.locator("body[data-mode=ready]").wait_for()
        assert caption.is_visible()
        assert page.locator("#caption-subject").inner_text().lower() == name.lower()
        assert page.locator("#message").inner_text().strip()
        assert page.locator("button.hotspot[data-target=mess_table]").evaluate("b => b.classList.contains('inspected')")
        box = caption.bounding_box()
        assert box["x"] >= 0 and box["x"] + box["width"] <= width
        assert box["y"] + box["height"] <= height - 104 + 1  # sits above the exit strip
        assert page.evaluate("document.body.dataset.layer") == "inspect"

        # The card lets clicks through: every hotspot still hit-tests to itself.
        for target in page.locator("#hotspots .hotspot:not(.stage-edge)").evaluate_all("els => els.map(e => e.dataset.target)"):
            x, y = _center(page.locator(f"button.hotspot[data-target={target}] .symbol").bounding_box())
            hit = page.evaluate("([x, y]) => document.elementFromPoint(x, y)?.closest('.hotspot')?.dataset.target", [x, y])
            assert hit == target, (target, hit)

        # First Esc dismisses the caption; the second opens the menu.
        page.mouse.move(width / 2, 8)
        page.keyboard.press("Escape")
        caption.wait_for(state="hidden")
        assert not page.locator("#options[open]").count()
        page.keyboard.press("Escape")
        page.locator("#options[open]").wait_for()
        page.keyboard.press("Escape")
        page.locator("#options").wait_for(state="hidden")

        # A click on bare wall dismisses a caption too; the notes keep earlier observations.
        page.mouse.click(*_center(page.locator("button.hotspot[data-target=galley_counter] .symbol").bounding_box()))
        page.locator("body[data-mode=ready]").wait_for()
        caption.wait_for()
        assert page.locator("#notes-toggle").is_visible()
        page.locator("#notes-toggle").click()
        assert page.locator("#notes li").count() == 1
        assert page.locator("#notes li b").inner_text().lower() == name.lower()
        scene = page.locator(".scene").bounding_box()
        page.mouse.click(scene["x"] + scene["width"] * .2, scene["y"] + scene["height"] * .14)
        caption.wait_for(state="hidden")

        # New journal entries raise a top-centre toast (here driven by a synthetic result).
        page.evaluate("""document.dispatchEvent(new CustomEvent('game:result', {detail: {events: [
            {type: 'evidence_collected', name: 'Test entry'}]}}))""")
        toast = page.locator("#toasts .toast")
        toast.wait_for()
        assert toast.text_content() == "Added to journal: Test entry · J"
        tbox = toast.bounding_box()
        assert abs(tbox["x"] + tbox["width"] / 2 - width / 2) < 2 and tbox["y"] < 140

        # Moving to another room keeps the caption down.
        page.mouse.click(*_center(page.locator("button.hotspot[data-target=mess_table] .symbol").bounding_box()))
        page.locator("body[data-mode=ready]").wait_for()
        caption.wait_for()
        page.locator(".stage-edge[data-target=main_corridor]").click()
        page.locator("body[data-mode=ready][data-room=main_corridor]").wait_for()
        assert caption.is_hidden()
        assert not errors
        assert not external


def test_space_hold_reveals_every_nameplate_without_overlap(webgl_browser, local_game):
    width, height = 1440, 900
    with webgl_browser.new_page(viewport={"width": width, "height": height}, device_scale_factor=1,
                                reduced_motion="reduce") as page:
        errors = capture_errors(page)
        enter_room(page, local_game, "mess_hall")
        page.locator(".eye-level-room canvas").wait_for(timeout=15000)
        page.mouse.move(width / 2, 8)  # over the HUD band, away from every hotspot
        open_plates = ".hotspot-label:popover-open, .stage-pin-label:popover-open"
        assert page.locator(open_plates).count() == 0
        expected = page.locator("#hotspots .hotspot:not(.stage-edge), #hotspots .stage-pin").count()

        page.locator("#room").focus()
        page.keyboard.down(" ")
        page.wait_for_timeout(150)
        plates = page.locator(open_plates).evaluate_all(
            "els => els.map(e => { const r = e.getBoundingClientRect(); return [e.textContent, r.x, r.y, r.width, r.height]; })")
        assert len(plates) == expected and expected >= 4
        scene = page.locator(".scene").bounding_box()
        top, bottom = max(scene["y"], 72), scene["y"] + scene["height"] - 88
        for text, x, y, w, h in plates:
            assert scene["x"] <= x and x + w <= scene["x"] + scene["width"], text
            assert top <= y and y + h <= bottom, text
        for i, (a, ax, ay, aw, ah) in enumerate(plates):
            for b, bx, by, bw, bh in plates[i + 1:]:
                assert ax + aw <= bx or bx + bw <= ax or ay + ah <= by or by + bh <= ay, (a, b)
        assert "Talk" in " ".join(p[0] for p in plates)
        assert page.locator("body.reveal-markers").count() == 1

        page.keyboard.up(" ")
        page.wait_for_timeout(100)
        assert page.locator(open_plates).count() == 0
        assert not errors


@pytest.mark.parametrize("width,height", [(1440, 900), (1280, 720)])
def test_thomas_opens_full_viewport_rail_with_portrait_in_the_room(webgl_browser, local_game, width, height):
    with webgl_browser.new_page(viewport={"width": width, "height": height}, device_scale_factor=1,
                                reduced_motion="reduce") as page:
        errors = capture_errors(page)
        external = capture_external_requests(page, local_game)
        asked = []
        page.route("**/gradio_api/call/topic", lambda route: (asked.append(route.request.post_data_json), route.abort()))
        enter_room(page, local_game, "mess_hall")
        page.locator(".eye-level-room canvas").wait_for(timeout=15000)
        page.locator("#hotspots .stage-pin[data-npc=thomas_blake]").click()
        page.locator("#dialogue[open]").wait_for()
        page.locator("#portrait img:not([hidden])").wait_for()

        dialog = page.locator("#dialogue").bounding_box()
        assert (dialog["x"], dialog["y"], dialog["width"], dialog["height"]) == (0, 0, width, height)
        rail = page.locator("#dialogue .rail").bounding_box()
        assert 26 * 16 - 1 <= rail["width"] <= 32 * 16 + 1
        assert rail["x"] + rail["width"] == pytest.approx(width, abs=1) and rail["height"] == pytest.approx(height, abs=1)
        portrait = page.locator("#portrait img").bounding_box()
        assert portrait["x"] >= 0 and portrait["x"] + portrait["width"] <= rail["x"]
        assert portrait["y"] >= 0 and portrait["y"] + portrait["height"] <= height + 1
        assert portrait["height"] >= 0.55 * height
        assert page.locator("#portrait img").evaluate("img => img.naturalWidth === 480 && img.naturalHeight === 525")
        # The live room stays visible beside the rail; the dock and the room's pins step back.
        assert page.locator(".eye-level-room canvas").is_visible()
        assert page.locator(".hud-dock").evaluate("d => getComputedStyle(d).visibility") == "hidden"
        assert page.evaluate("document.body.dataset.layer") == "talk"

        # Nothing in the rail is clipped.
        for selector in (".dialogue-head", "#speaker-name", "#leave", ".dialogue-head .journal-open", "#composer",
                         "#question", "#send", "#topics-toggle", "#evidence-toggle", ".transcript"):
            box = page.locator(selector).bounding_box()
            assert box, selector
            assert rail["x"] - 0.5 <= box["x"] and box["x"] + box["width"] <= width + 0.5, selector
            assert box["y"] >= 0 and box["y"] + box["height"] <= height + 0.5, selector
        assert page.locator(".rail").evaluate("r => r.scrollWidth <= r.clientWidth && r.scrollHeight <= r.clientHeight")
        assert page.locator("#speaker-name").inner_text() == "Thomas Blake"

        # Number keys pick a numbered option unless the player is typing.
        page.locator("#question").focus()
        page.keyboard.press("1")
        assert page.locator("#question").input_value() == "1"
        page.locator("#question").fill("")
        page.locator("#topics-toggle").click()
        chips = page.locator("#choices .chip")
        assert chips.count() >= 1
        assert chips.first.locator(".chip-n").inner_text() == "1"
        assert chips.first.get_attribute("aria-keyshortcuts") == "1"
        page.keyboard.press("1")
        page.wait_for_timeout(200)
        assert asked and asked[0]["data"][0]["target"] == "thomas_blake"

        page.keyboard.press("Escape")
        page.locator("#dialogue").wait_for(state="hidden")
        assert page.evaluate("document.activeElement.dataset.npc") == "thomas_blake"
        assert [e for e in errors if "gradio_api" not in e and "ERR_FAILED" not in e] == []
        assert not external


# ---------- Phase 3: Journal book, chart map, Captain's record, help key ----------------

from frontend.saves import pack_game  # noqa: E402
from game import Game  # noqa: E402
from tests.helpers import do, goto, inspect_at  # noqa: E402
from tests.test_frontend_journal_tabs import SAVE_SECRET, SLOT  # noqa: E402

RAF_COUNTER = """(() => { const raf = window.requestAnimationFrame.bind(window); window.__raf = 0;
   window.requestAnimationFrame = cb => { window.__raf++; return raf(cb); }; })()"""
RAF_RATE = "() => new Promise(r => { const n = window.__raf; setTimeout(() => r(window.__raf - n), 600); })"


def _seeded_save(content, room):
    """A mid-investigation save: Elena's warning (EV-00) plus two more entries and a lead."""
    game = Game.new(content=content)
    do(game, "ask_olivia_initial_observations")  # Sarah grants records once EV-10 is on record
    do(game, "request_engineering_records")
    inspect_at(game, "engineering_workshop", "engineering_maintenance_terminal")
    do(game, "request_wet_lab_inspection")  # also grants the medical comparison (A/A decision)
    goto(game, room)
    return pack_game(game, SAVE_SECRET.encode())


def _load_seeded(page, base_url, content, room):
    page.add_init_script(f"localStorage.setItem({SLOT!r}, {_seeded_save(content, room)!r})")
    page.goto(base_url)
    page.locator("body[data-mode=ready]").wait_for()
    page.locator(".eye-level-room canvas").wait_for(timeout=15000)


def _inside(box, width, height, slack=0.5):
    return (box and box["x"] >= -slack and box["y"] >= -slack
            and box["x"] + box["width"] <= width + slack and box["y"] + box["height"] <= height + slack)


def test_prominent_character_and_clear_back_exit(webgl_browser, local_game, playwright):
    width, height = 1440, 900
    with webgl_browser.new_page(viewport={"width": width, "height": height}, reduced_motion="reduce") as page:
        errors = capture_errors(page)
        external = capture_external_requests(page, local_game)
        enter_investigation(page, local_game)
        page.locator(".eye-level-room canvas").wait_for()

        door = page.locator(".eye-level-room [data-target=crew_quarters] .symbol")
        box = door.bounding_box()
        assert 4 <= box["x"] and box["x"] + box["width"] <= width - 4
        move(page, "crew_quarters")
        move(page, "main_corridor")
        page.locator(".eye-level-room canvas").wait_for()

        back = page.locator(".stage-edge[data-target=crew_quarters]")
        playwright.expect(back).to_be_visible()
        assert back.bounding_box()["height"] >= 42
        assert back.locator(".hotspot-label").text_content() == "Crew Quarters"
        assert "BACK" in back.locator(".symbol").evaluate("el => getComputedStyle(el, '::after').content")
        back.click()
        page.locator("body[data-mode=ready][data-room=crew_quarters]").wait_for()

        move(page, "main_corridor")
        move(page, "mess_hall")
        pin = page.locator(".stage-pin[data-npc=thomas_blake]")
        playwright.expect(pin).to_be_visible()
        playwright.expect(pin).to_have_accessible_name("Talk to Thomas Blake")
        pin_box = pin.bounding_box()
        assert 76 <= pin_box["width"] <= 104 and pin_box["height"] == pytest.approx(pin_box["width"], abs=2)
        assert pin.evaluate("el => getComputedStyle(el).borderRadius") == "50%"
        pin.click()
        playwright.expect(page.locator("#speaker-name")).to_have_text("Thomas Blake")
        playwright.expect(pin).to_be_hidden()
        assert not errors
        assert not external


def test_glowing_stairwell_opening_is_clickable(webgl_browser, local_game):
    with webgl_browser.new_page(viewport={"width": 1440, "height": 900}, reduced_motion="reduce") as page:
        errors = capture_errors(page)
        external = capture_external_requests(page, local_game)
        enter_investigation(page, local_game)
        move(page, "crew_quarters")
        move(page, "main_corridor")
        page.locator(".eye-level-room canvas").wait_for()
        # Click the illuminated opening between the posts, clear of the chevron and rail.
        opening = [950, 661]
        assert page.evaluate(
            "([x, y]) => document.elementFromPoint(x, y)?.closest('.hotspot')?.dataset.target", opening
        ) == "lower_stairs"
        page.mouse.click(*opening)
        page.locator("body[data-mode=ready][data-room=lower_stairs]").wait_for()
        assert not errors
        assert not external


def test_phase3_markup_book_record_help_and_no_sketches():
    found = _parse()
    journal, _ = _one(found, id="journal")
    assert journal["tag"] == "dialog" and "book" in journal["class"].split()
    left, _ = _one(found, **{"class": "page page-left", "aria-label": "Journal index"})
    right, _ = _one(found, **{"class": "page page-right", "aria-label": "Journal entry"})
    for inside, page in (("close-journal", left), ("journal-title", left), ("book-index", left),
                         ("book-status", left), ("book-scroll", right), ("book-page", right)):
        assert page in _one(found, id=inside)[1], inside
    assert _one(found, id="close-journal")[0]["aria-label"] == "Close journal"
    ribbons, _ = _one(found, tag="nav", **{"class": "book-nav ribbons"})
    keys = {}
    for element, parents in found:
        if ribbons in parents and element["tag"] == "button":
            keys[element.get("data-section") or element.get("id")] = element["aria-keyshortcuts"]
    assert keys == {"evidence": "1", "statements": "2", "leads": "3", "compare-open": "4"}
    # [data-section=…] must match exactly one element each (tests click them in strict mode).
    for section in ("evidence", "statements", "leads"):
        assert len([e for e, _ in found if e.get("data-section") == section]) == 1, section

    record, _ = _one(found, id="case-file")
    assert record["tag"] == "dialog" and {"case-dialog", "record"} <= set(record["class"].split())
    pages = [e for e, p in found if record in p and e.get("class", "").startswith("page page-")]
    assert [p["class"] for p in pages] == ["page page-left", "page page-right"]
    assert pages[0] in _one(found, id="case-records")[1]
    for inside in ("suspects", "case-next", "case-back"):
        assert pages[1] in _one(found, id=inside)[1], inside

    options, _ = _one(found, id="options")
    help_title, parents = _one(found, id="help-title")
    assert options in parents and help_title["tabindex"] == "-1"
    assert not (STATIC / "sketches").exists()
    for name in ("journal.css", "case.css", "map.css", "journal.js", "case.js", "map.js"):
        text = (STATIC / name).read_text(encoding="utf-8").replace("http://www.w3.org/2000/svg", "")
        assert not re.search(r"https?://", text), name


def test_journal_is_a_two_page_book_over_the_paused_stage_with_number_keys(webgl_browser, local_game, content):
    width, height = 1440, 900
    with webgl_browser.new_page(viewport={"width": width, "height": height}, device_scale_factor=1) as page:
        page.add_init_script(RAF_COUNTER)
        errors = capture_errors(page)
        external = capture_external_requests(page, local_game)
        _load_seeded(page, local_game, content, "mess_hall")
        page.mouse.move(width * 0.3, height * 0.9)
        assert page.evaluate(RAF_RATE) > 10

        page.keyboard.press("j")
        page.locator("#journal[open]").wait_for()
        page.wait_for_timeout(300)
        assert page.evaluate(RAF_RATE) == 0  # the stage is paused behind the book

        book = page.locator("#journal").bounding_box()
        assert book["width"] == pytest.approx(min(1240, width * .94), abs=1)
        assert book["height"] == pytest.approx(min(780, height * .9), abs=1)
        assert book["x"] + book["width"] / 2 == pytest.approx(width / 2, abs=1)
        assert page.locator("#journal").evaluate(
            "d => getComputedStyle(d, '::backdrop').backdropFilter") == "blur(6px) brightness(0.45)"
        spread = page.locator(".book-spread").bounding_box()
        left = page.locator(".book-spread .page-left").bounding_box()
        right = page.locator(".book-spread .page-right").bounding_box()
        assert left["y"] == right["y"] and left["x"] + left["width"] <= right["x"] + 1
        assert left["width"] == pytest.approx(spread["width"] / 2, abs=2)
        # Ribbon bookmarks stand out past the right fore-edge, inside the viewport.
        for selector in ("[data-section=evidence]", "[data-section=statements]", "[data-section=leads]", "#compare-open"):
            ribbon = page.locator(f"#journal .ribbon{selector}").bounding_box()
            assert ribbon["x"] < spread["x"] + spread["width"] < ribbon["x"] + ribbon["width"] <= width, selector

        # The index fills the left page; Elena's entry opens on the right with her archival portrait.
        assert page.locator(".page-left .index-entry").count() == 3
        page.locator(".index-entry", has_text="Elena").click()
        page.locator("body[data-mode=ready]").wait_for()
        assert page.locator(".page-right h3").inner_text().strip() == "Elena's warning about M-17"
        portrait = page.locator(".page-right .archival-portrait img")
        assert portrait.evaluate("img => img.complete && img.naturalWidth > 0")
        assert page.locator(".page-left .index-entry[aria-current=true]").count() == 1
        assert page.locator(".page-right .pin-control").inner_text() == "Add to comparison"

        # 1–4 switch section; the left page heading follows.
        for key, section in (("2", "statements"), ("3", "leads"), ("4", "compare"), ("1", "evidence")):
            page.keyboard.press(key)
            assert page.locator(".book-spread").get_attribute("data-view") == section
            current = "#compare-open" if section == "compare" else f".book-nav [data-section={section}]"
            assert page.locator(current).get_attribute("aria-current") == "true"
            if section == "compare":
                assert page.locator(".page-left .compare-page").count() == 1
                assert page.locator(".page-right .compare-page").count() == 1
                assert page.locator(".page-left .compare-pick select").count() == 1

        # J closes the book and the stage runs again.
        page.keyboard.press("j")
        page.locator("#journal").wait_for(state="hidden")
        page.mouse.move(width * 0.6, height * 0.9)
        assert page.evaluate(RAF_RATE) > 10

        # Esc closes it too, and focus returns to the opener.
        page.locator(".hud-dock .journal-open").click()
        page.locator("#journal[open]").wait_for()
        page.keyboard.press("Escape")
        page.locator("#journal").wait_for(state="hidden")
        assert page.evaluate("document.activeElement.matches('.hud-dock .journal-open')")
        assert page.evaluate(RAF_RATE) > 10
        assert not errors
        assert not external


def test_compare_uses_both_pages_with_pickers_and_swap(webgl_browser, local_game, content):
    with webgl_browser.new_page(viewport={"width": 1440, "height": 900}, device_scale_factor=1,
                                reduced_motion="reduce") as page:
        errors = capture_errors(page)
        _load_seeded(page, local_game, content, "mess_hall")
        page.keyboard.press("j")
        page.locator("#journal[open]").wait_for()
        page.keyboard.press("4")
        picker = page.get_by_label("Choose an entry for page A")
        picker.select_option(label="Elena's warning about M-17")
        assert page.locator(".page-left .compare-title").inner_text() == "Elena's warning about M-17"
        page.get_by_label("Choose an entry for page B").select_option(label="Apparatus cycle log")
        assert page.locator(".page-right .compare-title").inner_text() == "Apparatus cycle log"
        assert page.locator("#compare-open").text_content().endswith("Compare (2/2)")
        assert "A" in page.locator(".compare-readout").inner_text()
        page.get_by_role("button", name="⇄ Swap pages").click()
        assert page.locator(".page-left .compare-title").inner_text() == "Apparatus cycle log"
        assert page.locator(".page-right .compare-title").inner_text() == "Elena's warning about M-17"
        assert not errors


def test_question_mark_opens_help_from_explore_only(webgl_browser, local_game):
    with webgl_browser.new_page(viewport={"width": 1440, "height": 900}, device_scale_factor=1,
                                reduced_motion="reduce") as page:
        errors = capture_errors(page)
        external = capture_external_requests(page, local_game)
        enter_room(page, local_game, "mess_hall")
        page.locator(".eye-level-room canvas").wait_for(timeout=15000)
        page.locator("#room").focus()
        page.keyboard.press("?")
        page.locator("#options[open]").wait_for()
        assert page.evaluate("document.activeElement.id") == "help-title"
        assert _inside(page.locator("#help-title").bounding_box(), 1440, 900)
        page.keyboard.press("Escape")
        page.locator("#options").wait_for(state="hidden")

        # Typing "?" in a conversation is just text.
        page.locator("#people [data-npc=thomas_blake]").click()
        page.locator("#dialogue[open]").wait_for()
        page.locator("#question").focus()
        page.keyboard.press("?")
        assert page.locator("#question").input_value() == "?"
        assert not page.locator("#options[open]").count()
        assert not errors
        assert not external


@pytest.mark.parametrize("width,height", [(1440, 900), (1280, 720), (1920, 1080)])
def test_no_overflow_in_explore_journal_map_and_captains_record(webgl_browser, local_game, content, width, height):
    no_page_scroll = "() => document.documentElement.scrollWidth <= innerWidth && document.documentElement.scrollHeight <= innerHeight"
    with webgl_browser.new_page(viewport={"width": width, "height": height}, device_scale_factor=1,
                                reduced_motion="reduce") as page:
        errors = capture_errors(page)
        external = capture_external_requests(page, local_game)
        _load_seeded(page, local_game, content, "bridge")
        page.mouse.move(width / 2, 8)
        assert page.evaluate(no_page_scroll)
        for selector in (".room-pill", "#present", ".hud-dock", ".stage-edge"):
            assert _inside(page.locator(selector).first.bounding_box(), width, height), selector

        page.keyboard.press("j")
        page.locator("#journal[open]").wait_for()
        page.locator(".index-entry", has_text="Elena").click()
        page.locator("body[data-mode=ready]").wait_for()
        assert page.evaluate(no_page_scroll)
        for selector in ("#journal", "#close-journal", ".archival-portrait", "#journal .ribbon[data-section=evidence]",
                         "#compare-open", ".page-right .pin-control"):
            assert _inside(page.locator(selector).bounding_box(), width, height), selector
        assert page.locator("#journal .page-left").evaluate("p => p.scrollWidth <= p.clientWidth")
        assert page.locator("#journal .page-right").evaluate("p => p.scrollWidth <= p.clientWidth")
        page.keyboard.press("j")
        page.locator("#journal").wait_for(state="hidden")

        page.keyboard.press("m")
        page.locator("#ship-map-dialog[open]").wait_for()
        assert page.evaluate(no_page_scroll)
        for selector in ("#ship-map-dialog", ".ship-map-close", ".ship-map-img", ".ship-map-current"):
            assert _inside(page.locator(selector).bounding_box(), width, height), selector
        assert page.locator("#ship-map-dialog").evaluate("d => d.scrollHeight <= d.clientHeight + 1")
        assert page.locator("#ship-map-dialog .ship-map-station").count() == 6
        page.keyboard.press("m")  # M toggles the map closed
        page.locator("#ship-map-dialog").wait_for(state="hidden")

        page.locator("#people [data-npc=sarah_morgan]").click()
        page.locator("#dialogue[open]").wait_for()
        page.locator("#present-case").click()
        page.locator("#case-file[open]").wait_for()
        assert page.evaluate(no_page_scroll)
        assert page.locator("#suspects .suspect-card").count() == 6
        cards = page.locator("#suspects .suspect-card").evaluate_all(
            "els => els.map(e => { const r = e.getBoundingClientRect(); return [r.x, r.y, r.width, r.height]; })")
        tops = sorted(y for _, y, _, _ in cards)  # cards sit slightly rotated: allow a few px of jitter
        assert tops[2] - tops[0] < 8 and tops[5] - tops[3] < 8 and tops[3] - tops[2] > 100  # 3 × 2
        for x, y, w, h in cards:
            assert _inside({"x": x, "y": y, "width": w, "height": h}, width, height)
            assert h >= 140
        left = page.locator("#case-file .page-left").bounding_box()
        assert left["x"] + left["width"] <= cards[0][0]  # evidence summary left, portraits right
        for selector in ("#case-file", "#case-title", "#case-records", "#case-next", "#case-back"):
            assert _inside(page.locator(selector).bounding_box(), width, height), selector
        for person in ("Daniel Reyes", "Capt. Sarah Morgan", "Thomas Blake"):
            assert page.get_by_role("radio", name=person, exact=True).count() == 1
        assert page.get_by_role("link", name="Evidence in the journal").count() == 1
        assert not errors
        assert not external
