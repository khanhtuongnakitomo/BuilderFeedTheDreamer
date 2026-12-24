"""Fixed rules that choose the next step. No AI here, so every decision can be tested and explained."""
from dataclasses import dataclass, field

from .config import MAX_FOLLOWUPS, MAX_HINTS

LABELS = ["correct", "too_complicated", "wrong_words", "partly_right", "words_only", "wrong", "not_mentioned", "unsure"]
RANK = {"not_mentioned": 0, "unsure": 0, "wrong": 1, "words_only": 2, "partly_right": 3, "wrong_words": 4, "too_complicated": 5, "correct": 6}
# Which weakness to work on first.
URGENCY = ["wrong", "words_only", "partly_right", "wrong_words", "too_complicated", "not_mentioned", "unsure"]
SHARE = {"correct": 1.0, "too_complicated": 0.5, "wrong_words": 0.5, "partly_right": 0.5, "words_only": 0.0, "wrong": 0.0, "not_mentioned": 0.0}


@dataclass
class Progress:
    """What we know about one concept so far."""
    idea_ids: list[str]
    first: dict[str, str] = field(default_factory=dict)
    final: dict[str, str] = field(default_factory=dict)
    quotes: dict[str, str] = field(default_factory=dict)
    followups: int = 0
    hints: int = 0
    counter: bool = False
    explained: bool = False
    asked_again: bool = False
    stretched: bool = False
    answers: int = 0
    skipped: bool = False
    focus: str | None = None
    used: list[str] = field(default_factory=list)

    def merge(self, labels: dict[str, str], quotes: dict[str, str]) -> None:
        self.answers += 1
        for idea in self.idea_ids:
            new, old = labels.get(idea, "not_mentioned"), self.final.get(idea)
            if old is None:
                self.first[idea] = self.final[idea] = new
            elif new in ("not_mentioned", "unsure"):
                continue
            elif new == "wrong" and old == "correct":
                self.final[idea] = "partly_right"  # contradicted an earlier correct answer
            elif RANK[new] >= RANK[old] or old == "unsure":
                self.final[idea] = new
            else:
                continue
            if quotes.get(idea):
                self.quotes[idea] = quotes[idea]

    @property
    def weak(self) -> list[str]:
        """Ideas still to work on, most urgent first; ties keep the course order."""
        left = [i for i in self.idea_ids if self.final.get(i, "not_mentioned") != "correct"]
        return sorted(left, key=lambda i: URGENCY.index(self.final.get(i, "not_mentioned")))


@dataclass
class Step:
    kind: str  # followup | stretch | reassure | counter | hint | explain | next
    idea: str | None = None
    n: int = 0


def next_step(p: Progress, mode: str, intent: str, sureness: int | None) -> Step:
    return _assessment(p, intent) if mode == "assessment" else _learning(p, intent, sureness)


def _assessment(p: Progress, intent: str) -> Step:
    """No hints, no explanations. Everyone who answers gets at least one follow-up, so it gives nothing away."""
    if intent == "dont_know":
        return Step("next")
    if p.followups >= MAX_FOLLOWUPS or (p.followups >= 1 and not p.weak):
        return Step("next")
    p.followups += 1
    if not p.weak:
        return Step("stretch")
    return _followup(p, p.weak[0])


def _learning(p: Progress, intent: str, sureness: int | None) -> Step:
    if not p.weak:
        if p.hints or p.explained or p.stretched or p.followups >= MAX_FOLLOWUPS:
            return Step("next")
        p.stretched = True
        p.followups += 1
        return Step("reassure" if sureness is not None and sureness <= 2 else "stretch")

    if p.asked_again:
        return Step("next")
    # When stuck, stay on the idea we just asked about.
    idea = p.focus if intent == "dont_know" and p.focus in p.weak else p.weak[0]
    label = p.final.get(idea, "not_mentioned")
    stuck = intent == "dont_know" or label == "wrong"

    if label == "wrong" and intent != "dont_know" and (sureness or 0) >= 4 and not p.counter:
        p.counter, p.focus = True, idea
        return Step("counter", idea)
    if p.hints and p.focus in p.weak:
        idea, stuck = p.focus, True  # a hint is in progress: finish it before moving on
    if not stuck and p.followups < MAX_FOLLOWUPS:
        p.followups += 1
        return _followup(p, idea)
    if p.hints < MAX_HINTS:
        p.hints += 1
        p.focus = idea
        return Step("hint", idea, p.hints)
    p.explained = p.asked_again = True
    p.focus = idea
    return Step("explain", idea)


def _followup(p: Progress, idea: str) -> Step:
    p.focus = idea
    n = sum(u == idea for u in p.used)
    p.used.append(idea)
    return Step("followup", idea, n)


def next_concept(done: dict[str, Progress], chosen: list[str], graph: dict, mode: str, current: str | None = None) -> str | None:
    """Most important unvisited topic, but its prerequisites first."""
    if mode == "assessment":  # same order for everyone
        return next((c for c in chosen if c not in done), None)
    if current and done[current].weak:
        # Still stuck: go back to the basics once, even if the student skipped that topic.
        for need in graph[current]["needs"]:
            if need not in done:
                return need
    left = sorted((c for c in chosen if c not in done), key=lambda c: -graph[c]["importance"])
    if not left:
        return None
    pick, seen = left[0], set()
    while pick not in seen:
        seen.add(pick)
        pick = next((n for n in graph[pick]["needs"] if n in left), pick)
    return pick


def level(p: Progress | None) -> str:
    """Learning mode result for one concept."""
    if p is None or not p.answers and not p.hints:
        return "not_enough"
    if any(p.final.get(i, "unsure") == "unsure" for i in p.idea_ids) and p.answers:
        return "not_enough"
    if p.weak:
        return "not_yet"
    return "needs_hints" if p.hints or p.explained or p.counter else "alone"


def suggest(p: Progress | None, points: dict[str, float]) -> dict[str, float | None]:
    """Assessment mode: suggested points per idea. None means the lecturer must decide."""
    out: dict[str, float | None] = {}
    for idea, worth in points.items():
        if p is None or (not p.answers and not p.skipped):
            out[idea] = None
            continue
        label = p.final.get(idea, "not_mentioned")
        out[idea] = None if label == "unsure" else round(worth * SHARE[label], 2)
    return out
