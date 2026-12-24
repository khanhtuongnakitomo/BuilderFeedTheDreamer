import pytest

from server.content import CONCEPTS
from server.rules import Progress, level, next_concept, next_step, suggest

IDEAS = ["scan", "slower", "set_fast"]


def kinds(p, mode, turns):
    out = []
    for labels, intent, sure in turns:
        if intent != "dont_know":
            p.merge(labels, {})
        s = next_step(p, mode, intent, sure)
        out.append((s.kind, s.idea))
    return out


def test_worked_example_learning():
    """Section 1.9 of the methodology: list vs set, ending in "needs hints"."""
    p = Progress(IDEAS)
    path = kinds(p, "learning", [
        ({"scan": "correct", "slower": "partly_right", "set_fast": "not_mentioned"}, "answer", 2),
        ({"slower": "correct"}, "answer", 3),
        ({}, "dont_know", None),
        ({}, "dont_know", None),
        ({}, "dont_know", None),
        ({"set_fast": "correct"}, "answer", 4),
    ])
    assert path == [("followup", "slower"), ("followup", "set_fast"), ("hint", "set_fast"), ("hint", "set_fast"), ("explain", "set_fast"), ("next", None)]
    assert level(p) == "needs_hints"


def test_worked_example_assessment_is_seven_of_ten():
    p = Progress(IDEAS)
    path = kinds(p, "assessment", [
        ({"scan": "correct", "slower": "partly_right", "set_fast": "not_mentioned"}, "answer", 2),
        ({"slower": "correct"}, "answer", 3),
        ({}, "dont_know", None),
    ])
    assert path == [("followup", "slower"), ("followup", "set_fast"), ("next", None)]
    assert suggest(p, {"scan": 4, "slower": 3, "set_fast": 3}) == {"scan": 4, "slower": 3, "set_fast": 0}


@pytest.mark.parametrize("label", ["correct", "wrong", "partly_right", "words_only", "unsure", "not_mentioned"])
def test_assessment_never_helps_and_everyone_gets_a_followup(label):
    p = Progress(IDEAS)
    seen = []
    for _ in range(5):
        p.merge(dict.fromkeys(IDEAS, label), {})
        seen.append(next_step(p, "assessment", "answer", 5).kind)
        if seen[-1] == "next":
            break
    assert seen[0] in ("followup", "stretch") and seen[-1] == "next" and len(seen) <= 3
    assert not {"hint", "explain", "counter", "reassure"} & set(seen)


def test_sureness_never_changes_assessment():
    def run(sure):
        p = Progress(IDEAS)
        p.merge({"scan": "wrong", "slower": "correct", "set_fast": "partly_right"}, {})
        return next_step(p, "assessment", "answer", sure), suggest(p, dict.fromkeys(IDEAS, 3))
    assert run(1) == run(5) == run(None)


def test_confident_and_wrong_gets_a_counterexample_but_unsure_gets_a_hint():
    for sure, want in ((5, "counter"), (2, "hint"), (None, "hint")):
        p = Progress(IDEAS)
        p.merge({"scan": "wrong", "slower": "not_mentioned", "set_fast": "not_mentioned"}, {})
        assert next_step(p, "learning", "answer", sure).kind == want


@pytest.mark.parametrize("label", ["wrong", "partly_right", "words_only", "not_mentioned", "unsure", "too_complicated", "wrong_words"])
@pytest.mark.parametrize("intent", ["answer", "dont_know"])
def test_learning_never_gets_stuck(label, intent):
    p = Progress(IDEAS)
    for n in range(12):
        p.merge(dict.fromkeys(IDEAS, label), {})
        if next_step(p, "learning", intent, 5).kind == "next":
            break
    assert n <= 6 and p.followups <= 2 and p.hints <= 2


def test_contradicting_yourself_lowers_the_label():
    p = Progress(["a"])
    p.merge({"a": "correct"}, {})
    p.merge({"a": "wrong"}, {})
    assert p.first["a"] == "correct" and p.final["a"] == "partly_right"


def test_unsure_never_gets_points_suggested():
    p = Progress(["a", "b"])
    p.merge({"a": "unsure", "b": "correct"}, {})
    assert suggest(p, {"a": 3, "b": 3}) == {"a": None, "b": 3}
    assert level(p) == "not_enough"


def test_topics_follow_prerequisites_and_go_back_when_stuck():
    chosen = ["polymorphism", "overriding", "inheritance"]
    assert next_concept({}, chosen, CONCEPTS, "learning") == "inheritance"
    stuck = Progress(["x"])
    stuck.merge({"x": "wrong"}, {})
    assert next_concept({"polymorphism": stuck}, ["polymorphism"], CONCEPTS, "learning", "polymorphism") == "overriding"
    assert next_concept({}, chosen, CONCEPTS, "assessment") == "polymorphism"


def test_graph_is_complete():
    for cid, c in CONCEPTS.items():
        assert all(n in CONCEPTS for n in c["needs"] + c["confused_with"])
        assert 2 <= len(c["ideas"]) <= 4
        for i in c["ideas"].values():
            assert len(i["ask"]) == 2 and len(i["hints"]) == 2 and i["explain"] and i["points"] > 0
