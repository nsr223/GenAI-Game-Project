"""Evidence is staged in the composer and presented only by Send."""

import pytest

from frontend.saves import pack_game, unpack
from game import Game
from tests.helpers import goto
from tests.test_frontend_journal_tabs import (
    SAVE_SECRET, SLOT, browser, enter_investigation, local_game, playwright,
)


def open_chat(page, local_game, content):
    game = Game.new(content=content)
    goto(game, "mess_hall")
    game.state.collected_evidence_ids = ["EV-00", "EV-01"]
    token = pack_game(game, SAVE_SECRET.encode())
    page.add_init_script(f"localStorage.setItem({SLOT!r}, {token!r})")
    enter_investigation(page, local_game)
    page.locator("#people [data-npc=thomas_blake]").click()
    return token


def pick(page, evidence, content):
    page.locator("#evidence-toggle").click()
    page.locator("#choices .chip").filter(has_text=content.evidence[evidence].name).click()


@pytest.mark.parametrize("message", ["", "What do you make of this?"])
def test_selection_replacement_clear_and_send(browser, local_game, content, playwright, message):
    with browser.new_page() as page:
        initial = open_chat(page, local_game, content)
        requests = []
        page.on("request", lambda req: requests.append(req.post_data_json)
                if req.url.endswith("/dialogue/talk") else None)
        page.locator("#question").fill(message)
        pick(page, "EV-00", content)
        assert page.locator("#choices").is_hidden()
        assert page.locator("#evidence-toggle").text_content() == "Evidence selected"
        assert page.locator("#question").input_value() == message
        assert page.evaluate("key => localStorage.getItem(key)", SLOT) == initial
        assert not requests
        page.locator("#evidence-toggle").click()
        assert page.locator('#choices [aria-pressed=true]').text_content().endswith(content.evidence["EV-00"].name)
        selected = page.locator("#choices [aria-pressed=true]")
        assert selected.count() == 1
        assert page.get_by_role("button", name="Clear selection", exact=True).count() == 0
        page.wait_for_function("""() => {
            const selected = getComputedStyle(document.querySelector('#choices [aria-pressed=true]'));
            const toggle = getComputedStyle(document.getElementById('evidence-toggle'));
            return ['backgroundColor', 'borderTopColor', 'color'].every(key => selected[key] === toggle[key]);
        }""")
        selected.click()
        assert page.locator("#evidence-toggle").text_content() == "Evidence"
        pick(page, "EV-00", content)
        pick(page, "EV-01", content)
        page.locator("#evidence-toggle").click()
        selected = page.locator("#choices [aria-pressed=true]")
        assert selected.count() == 1
        assert selected.text_content().endswith(content.evidence["EV-01"].name)
        unselected = page.locator("#choices [aria-pressed=false]")
        assert unselected.count() == 1
        assert unselected.evaluate("el => getComputedStyle(el).boxShadow") == "none"
        page.locator("#evidence-toggle").click()
        assert not requests
        assert page.locator("#send").get_attribute("aria-disabled") == "false"
        page.locator("#send").click()
        playwright.expect(page.locator("#evidence-toggle")).to_have_text("Evidence")
        assert len(requests) == 1
        assert requests[0]["present"] == ["EV-01"]
        assert requests[0]["message"] == message
        saved = unpack(page.evaluate("key => localStorage.getItem(key)", SLOT), SAVE_SECRET.encode())
        assert saved["state"]["presented"]["thomas_blake"] == ["EV-01"]


def test_failed_send_can_clear_or_replace_evidence_and_leaving_resets_selection(browser, local_game, content, playwright):
    with browser.new_page() as page:
        open_chat(page, local_game, content)
        page.route("**/dialogue/talk", lambda route: route.abort())
        pick(page, "EV-00", content)
        page.locator("#send").click()
        playwright.expect(page.locator("#send")).to_have_text("Retry")
        assert page.locator("#evidence-toggle").text_content() == "Evidence selected"
        page.locator("#evidence-toggle").click()
        selected = page.locator("#choices [aria-pressed=true]")
        assert selected.count() == 1
        assert page.get_by_role("button", name="Clear selection", exact=True).count() == 0
        page.wait_for_function("""() => {
            const selected = getComputedStyle(document.querySelector('#choices [aria-pressed=true]'));
            const toggle = getComputedStyle(document.getElementById('evidence-toggle'));
            return ['backgroundColor', 'borderTopColor', 'color'].every(key => selected[key] === toggle[key]);
        }""")
        selected.click()
        assert page.locator("#send").text_content() == "Send"
        assert page.locator("#send").get_attribute("aria-disabled") == "true"
        pick(page, "EV-01", content)
        page.locator("#leave").click()
        page.locator("#people [data-npc=thomas_blake]").click()
        assert page.locator("#evidence-toggle").text_content() == "Evidence"
        assert page.locator("#send").get_attribute("aria-disabled") == "true"
