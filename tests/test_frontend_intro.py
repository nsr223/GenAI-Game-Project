"""The opening film (frontend/static/intro.js): its shots, markup and wiring, checked offline.

Playback itself (order, Skip, Escape, no film for a title reopened from the menu) is covered by
the browser test in test_frontend_hud.py.
"""

import re
from html.parser import HTMLParser
from pathlib import Path

STATIC = Path(__file__).resolve().parents[1] / "frontend" / "static"
INTRO_JS = (STATIC / "intro.js").read_text(encoding="utf-8")


def clips():
    names = re.search(r"const CLIPS = \[(.*?)\]", INTRO_JS, re.S).group(1)
    return re.findall(r'"([^"]+)"', names)


def test_every_shot_is_a_local_mp4_and_every_file_is_played():
    listed = clips()
    assert listed == sorted(listed), "shots play in file-name order"
    assert {f"{name}.mp4" for name in listed} == {p.name for p in (STATIC / "intro").iterdir()}
    for name in listed:
        data = (STATIC / "intro" / f"{name}.mp4").read_bytes()
        assert data[4:8] == b"ftyp", name  # MP4 container
        assert len(data) < 10 * 1024 * 1024, f"{name}: keep each shot under 10 MB"
    assert "`/static/intro/${name}.mp4`" in INTRO_JS
    assert "http" not in INTRO_JS  # no external requests


def test_markup_has_two_players_and_a_skip_button():
    found = []

    class Collect(HTMLParser):
        stack = []

        def handle_starttag(self, tag, attrs):
            attrs = dict(attrs)
            if attrs.get("id") == "intro":
                self.stack.append(tag)
                found.append(("intro", attrs))
            elif self.stack:
                found.append((tag, attrs))

        def handle_endtag(self, tag):
            if self.stack and tag == "section":
                self.stack.pop()

    Collect().feed((STATIC / "index.html").read_text(encoding="utf-8"))
    (_, intro), *inside = found
    assert "hidden" in intro and intro["role"] == "dialog" and intro["aria-modal"] == "true"
    videos = [attrs for tag, attrs in inside if tag == "video"]
    assert len(videos) == 2 and all("playsinline" in v and "src" not in v for v in videos)
    assert [attrs.get("id") for tag, attrs in inside if tag == "button"] == ["intro-skip"]


def test_film_only_for_a_new_case_and_music_holds_while_it_plays():
    hud = (STATIC / "hud.js").read_text(encoding="utf-8")
    assert 'import {playIntro} from "./intro.js";' in hud
    fresh = hud[hud.index("export function showFreshTitle"):hud.index("function leaveTitle")]
    assert "introPending = true" in fresh  # set only by the fresh-case title, not the menu's
    assert "reducedMotion.matches" in INTRO_JS  # reduced motion skips the film
    audio = (STATIC / "audio.js").read_text(encoding="utf-8")
    assert 'watch(el("intro"), ["hidden"]' in audio
