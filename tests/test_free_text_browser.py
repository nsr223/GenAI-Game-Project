"""Typed whereabouts appear in live chat and in the conversation response's journal data."""

from frontend.saves import pack_game
from game import Game
from tests.helpers import goto
from tests.test_frontend_journal_tabs import (
    SAVE_SECRET, SLOT, browser, enter_investigation, local_game, playwright,
)


def test_typed_whereabouts_appears_in_chat_and_journal(browser, local_game, content, playwright):
    game = Game.new(content=content)
    goto(game, "mess_hall")
    token = pack_game(game, SAVE_SECRET.encode())
    with browser.new_page(viewport={"width": 1280, "height": 760}) as page:
        page.add_init_script(f"localStorage.setItem({SLOT!r}, {token!r})")
        enter_investigation(page, local_game)
        page.locator("#people [data-npc=thomas_blake]").click()
        page.locator("#question").fill("Walk me through your evening after dinner.")
        with page.expect_response(lambda response: response.url.endswith("/dialogue/talk")) as sent:
            page.locator("#send").click()
        data = sent.value.json()
        statement = content.interactions["ask_thomas_whereabouts"].effects["record_claim"]["text"]
        assert data["journal"]["statements"][0]["text"] == statement
        playwright.expect(page.locator("#lines")).to_contain_text(statement)
