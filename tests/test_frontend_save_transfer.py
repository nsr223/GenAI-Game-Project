"""Menu · Save file: export the save and import it again, also from another server key."""

from frontend.saves import pack_game
from game import Game
from tests.helpers import goto
from tests.test_frontend_journal_tabs import SLOT, browser, enter_investigation, local_game, playwright  # noqa: F401


def open_menu(page):
    page.locator("#menu-open").click()
    page.locator("#options[open]").wait_for()


def test_export_then_import_restores_the_investigation(browser, local_game, playwright, tmp_path):  # noqa: F811
    with browser.new_context(accept_downloads=True) as context:
        page = context.new_page()
        page.on("dialog", lambda dialog: dialog.accept())
        enter_investigation(page, local_game)
        page.locator("[data-target=player_desk]").click()
        playwright.expect(page.locator("#turn")).to_have_text("1")

        open_menu(page)
        with page.expect_download() as download:
            page.locator("#save-export").click()
        exported = download.value.path().read_text().strip()
        assert exported == page.evaluate("slot => localStorage.getItem(slot)", SLOT)

        page.locator("#new-game").click()
        page.locator("#decision-confirm").click()
        playwright.expect(page.locator("#turn")).to_have_text("0")
        page.locator("#title-begin").click()
        page.locator("#title-screen").wait_for(state="hidden")

        open_menu(page)
        page.locator("#save-code").fill("not a save")
        page.locator("#save-import").click()
        playwright.expect(page.locator("#save-transfer-status")).to_have_text("This is not a valid save for this game.")
        playwright.expect(page.locator("#turn")).to_have_text("0")

        save_file = tmp_path / "save.txt"
        save_file.write_text(exported + "\n")
        page.locator("#save-file").set_input_files(save_file)
        page.locator("#options").wait_for(state="hidden")
        playwright.expect(page.locator("#turn")).to_have_text("1")
        page.reload()
        page.locator("body[data-mode=ready]").wait_for()
        playwright.expect(page.locator("#turn")).to_have_text("1")


def test_import_of_a_save_signed_elsewhere(browser, local_game, playwright, content):  # noqa: F811
    game = Game.new(content=content)
    goto(game, "crew_quarters")
    foreign = pack_game(game, b"another-deployment-key".ljust(32, b"."))
    page = browser.new_page()
    page.on("dialog", lambda dialog: dialog.accept())
    enter_investigation(page, local_game)
    open_menu(page)
    page.locator("#save-code").fill(foreign)
    page.locator("#save-import").click()
    page.locator("#options").wait_for(state="hidden")
    playwright.expect(page.locator("body")).to_have_attribute("data-room", "crew_quarters")
    stored = page.evaluate("slot => localStorage.getItem(slot)", SLOT)
    assert stored and stored != foreign
