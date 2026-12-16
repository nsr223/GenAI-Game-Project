"""backend.playthrough follows a route the rules allow and ends in a substantiated accusation (FakeLLM)."""

from backend.llm import FakeLLM
from backend.playthrough import Recorder, run
from game import Game


def test_scripted_playthrough_route_is_valid(content):
    game = Game.new(content=content, llm=FakeLLM(default="..."))
    rec = Recorder(game, pace=0)
    run(rec)
    assert rec.errors == 0
    assert game.state.ending == "substantiated"
    assert game.state.has_presented("maya_chen", "EV-18")
