"""Typed whereabouts appear in live chat and in the conversation response's journal data."""

import pytest

from frontend.saves import pack_game
from game import Game
from tests.helpers import do, goto
from tests.test_frontend_journal_tabs import (
    SAVE_SECRET, SLOT, browser, enter_investigation, local_game, playwright,
)


@pytest.mark.parametrize("topic,question", [
    ("ask_thomas_whereabouts", "Walk me through your evening after dinner."),
    ("ask_maya_whereabouts", "Where were you last night?"),
    ("ask_maya_whereabouts", "Can you tell me where you were last night?"),
])
def test_typed_whereabouts_appears_in_chat_and_journal(browser, local_game, content, playwright, topic, question):
    game = Game.new(content=content)
    inter = content.interactions[topic]
    if inter.npc == "maya_chen":
        do(game, "tell_sarah_about_warning")
    goto(game, game.state.npc_locations[inter.npc])
    token = pack_game(game, SAVE_SECRET.encode())
    with browser.new_page(viewport={"width": 1280, "height": 760}) as page:
        page.add_init_script(f"localStorage.setItem({SLOT!r}, {token!r})")
        enter_investigation(page, local_game)
        page.locator(f"#people [data-npc={inter.npc}]").click()
        page.locator("#question").fill(question)
        with page.expect_response(lambda response: response.url.endswith("/dialogue/talk")) as sent:
            page.locator("#send").click()
        data = sent.value.json()
        statement = inter.effects["record_claim"]["text"]
        assert data["journal"]["statements"][0]["text"] == statement
        playwright.expect(page.locator("#lines")).to_contain_text(statement)
