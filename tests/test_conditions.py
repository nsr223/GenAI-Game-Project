import pytest

from game.conditions import ConditionError, evaluate, iter_references


class Ctx:
    def __init__(self, flags=(), collected=(), reviewed=(), claims=(), storages=(), world=None, present=(),
                 noticed=(), mentions=(), completed=(), presented=()):
        self.flags, self.collected, self.reviewed = set(flags), set(collected), set(reviewed)
        self.claims, self.storages, self.world, self.present = set(claims), set(storages), world or {}, set(present)
        self.noticed, self.mentions, self.completed = set(noticed), set(mentions), set(completed)
        self.presented = set(presented)

    def flag(self, name): return name in self.flags
    def has_collected(self, e): return e in self.collected
    def has_reviewed(self, e): return e in self.reviewed
    def has_claim(self, s, t): return (s, t) in self.claims
    def search_authorized(self, s): return s in self.storages
    def world_value(self, k): return self.world.get(k)
    def npc_present(self, n): return n in self.present
    def has_noticed(self, x): return x in self.noticed
    def has_mentioned(self, n, g): return (n, g) in self.mentions
    def has_completed(self, i): return i in self.completed
    def has_presented(self, n, e): return (n, e) in self.presented


def test_discovery_conditions():
    ctx = Ctx(noticed={"terminal"}, mentions={("sarah", "records")}, completed={"ask_x"})
    assert evaluate({"noticed": "terminal"}, ctx)
    assert not evaluate({"noticed": "wet_lab"}, ctx)
    assert evaluate({"mentioned": {"npc": "sarah", "about": "records"}}, ctx)
    assert not evaluate({"mentioned": {"npc": "daniel", "about": "records"}}, ctx)
    assert evaluate({"completed": "ask_x"}, ctx)
    with pytest.raises(ConditionError):
        evaluate({"mentioned": {"npc": "sarah"}}, ctx)
    refs = list(iter_references({"any_of": [{"noticed": "t"}, {"mentioned": {"npc": "s", "about": "g"}},
                                            {"completed": "i"}]}))
    assert refs == [("noticed", "t"), ("mention", ("s", "g")), ("interaction", "i")]


@pytest.mark.parametrize("cond", [None, {}, [], "always"])
def test_trivially_true(cond):
    assert evaluate(cond, Ctx())


def test_flags_and_groups():
    ctx = Ctx(flags={"a"})
    assert evaluate("a", ctx)
    assert not evaluate("b", ctx)
    assert evaluate({"any_of": ["a", "b"]}, ctx)
    assert not evaluate({"all_of": ["a", "b"]}, ctx)
    assert evaluate({"not": "b"}, ctx)
    assert not evaluate(["a", "b"], ctx)


def test_leaf_conditions():
    ctx = Ctx(
        collected={"EV-09"}, reviewed={"EV-10"}, claims={("maya_chen", "t")},
        storages={"personal_storage_elena"}, world={"weather": "severe"}, present={"olivia_hart"},
    )
    assert evaluate({"evidence_collected": "EV-09"}, ctx)
    assert not evaluate({"evidence_reviewed": "EV-09"}, ctx)
    assert evaluate({"evidence_reviewed": "EV-10"}, ctx)
    assert evaluate({"claim_recorded": {"speaker": "maya_chen", "topic": "t"}}, ctx)
    assert evaluate({"search_authorized": "personal_storage_elena"}, ctx)
    assert not evaluate({"search_authorized": "personal_storage_maya"}, ctx)
    assert evaluate({"world_equals": {"weather": "severe"}}, ctx)
    assert evaluate({"npc_present": "olivia_hart"}, ctx)


def test_malformed_conditions_raise():
    with pytest.raises(ConditionError):
        evaluate({"bogus": 1}, Ctx())
    with pytest.raises(ConditionError):
        evaluate({"a": 1, "b": 2}, Ctx())
    with pytest.raises(ConditionError):
        evaluate({"claim_recorded": {"speaker": "x"}}, Ctx())


def test_iter_references():
    refs = set(iter_references({"all_of": ["f", {"evidence_reviewed": "EV-09"}, {"not": {"search_authorized": "s"}}]}))
    assert refs == {("flag", "f"), ("evidence", "EV-09"), ("storage", "s")}


def test_presented_condition():
    ctx = Ctx(presented={("maya", "EV-18")})
    assert evaluate({"presented": {"npc": "maya", "evidence": "EV-18"}}, ctx)
    assert not evaluate({"presented": {"npc": "sarah", "evidence": "EV-18"}}, ctx)
    with pytest.raises(ConditionError):
        evaluate({"presented": {"npc": "maya"}}, ctx)
    assert list(iter_references({"presented": {"npc": "m", "evidence": "EV-1"}})) == [("npc", "m"), ("evidence", "EV-1")]
