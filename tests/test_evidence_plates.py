"""Verify the journal's offline evidence illustrations and facing-page layout."""

import re
from pathlib import Path

import pytest
from PIL import Image

from frontend.saves import pack_game
from game import Game
from tests.test_frontend_journal_tabs import SAVE_SECRET, SLOT, local_game, playwright  # noqa: F401
from tests.test_frontend_stage import webgl_browser  # noqa: F401

STATIC = Path(__file__).resolve().parents[1] / "frontend" / "static"
PLATES = {
    "EV-09": "ev_09.webp",
    "EV-11": "ev_11.webp",
    "EV-13": "ev_13.webp",
    "EV-14": "ev_13.webp",
    "EV-16": "ev_16.webp",
    "EV-17": "ev_17.webp",
    "EV-18": "ev_18.webp",
}


def test_evidence_plate_assets_are_local_webps():
    journal = (STATIC / "journal.js").read_text(encoding="utf-8")
    # The SVG namespace is an identifier and makes no network request.
    assert re.search(r"https?://", journal.replace("http://www.w3.org/2000/svg", "")) is None
    registry = journal.split("const evidencePlates = {", 1)[1].split("\n};", 1)[0]
    for evidence_id, filename in PLATES.items():
        assert re.search(rf'"{evidence_id}":\s*\{{\s*src: "/static/art/evidence/{re.escape(filename)}"', registry)
    for filename in set(PLATES.values()):
        asset = STATIC / "art" / "evidence" / filename
        assert asset.stat().st_size < 150_000
        with Image.open(asset) as image:
            assert image.format == "WEBP"
            image.load()


def open_seeded_journal(page, base_url, content):
    game = Game.new(content=content)
    game.state.collected_evidence_ids.extend(PLATES)
    game.state.reviewed_evidence_ids.extend(PLATES)
    token = pack_game(game, SAVE_SECRET.encode())
    page.add_init_script(f"localStorage.setItem({SLOT!r}, {token!r})")
    page.goto(base_url)
    page.locator("body[data-mode=ready]").wait_for()
    page.locator(".hud-dock .journal-open").click()


def expect_plate(page, scope, filename):
    image = page.locator(f'{scope} .archival-plate img[src="/static/art/evidence/{filename}"]')
    image.wait_for()
    page.wait_for_function(
        "img => img.complete && img.naturalWidth > 0",
        arg=image.element_handle(),
    )


def assert_no_horizontal_overflow(page):
    assert page.locator("#journal, #journal .page-scroll").evaluate_all(
        "elements => elements.every(el => el.scrollWidth <= el.clientWidth)"
    )


@pytest.mark.parametrize(("width", "height"), [(1440, 900), (1280, 720)])
def test_journal_plates_and_compare(webgl_browser, local_game, content, width, height):
    with webgl_browser.new_context(viewport={"width": width, "height": height}) as context:
        page = context.new_page()
        errors, external = [], []
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.on("console", lambda message: errors.append(message.text) if message.type == "error" else None)
        page.on("request", lambda request: external.append(request.url)
                if not request.url.startswith(local_game + "/") else None)
        open_seeded_journal(page, local_game, content)

        for evidence_id, filename in PLATES.items():
            page.locator(f'[data-key="open-{evidence_id}"]').click()
            expect_plate(page, "#book-page", filename)
            assert_no_horizontal_overflow(page)

        page.locator("#compare-open").click()
        page.locator('[data-key="pick-A"]').select_option("EV-13")
        page.locator('[data-key="pick-B"]').select_option("EV-11")
        expect_plate(page, "#book-index", PLATES["EV-13"])
        expect_plate(page, "#book-page", PLATES["EV-11"])
        assert_no_horizontal_overflow(page)
        assert errors == []
        assert external == []
