"""One live interview. Listening, judging and speaking run at the same time; nothing here waits for an LLM to talk.

Two independent facts drive everything:
  playing  which of Sparry's utterances the student's browser is still playing
  phase    answering -> sureness -> deciding -> (next question) answering ... -> done
"""
import asyncio
import logging
import struct
import time
from dataclasses import dataclass, field

from . import config, rules, turns
from .content import CONCEPTS, LINES, SOURCE
from .rules import Progress, Step

log = logging.getLogger("sparry.interview")


@dataclass
class Answer:
    id: int
    concept: str
    question: str
    original: str
    text: str
    order: int               # last speech-to-text turn it contains
    spoke_until: float       # when the student stopped talking
    sureness: int | None = None
    intent: str = "answer"
    labels: dict = field(default_factory=dict)
    quotes: dict = field(default_factory=dict)


@dataclass
class Utterance:
    id: int
    text: str
    kind: str
    deadline: float = 0.0    # safety net if the browser never reports the end
    bytes: int = 0


class Interview:
    def __init__(self, sid: str, mode: str, chosen: list[str], code: str, matches: dict, exit_limit: int, points: dict, store, brain, mouth, ears_factory) -> None:
        self.sid, self.mode, self.chosen, self.code, self.matches = sid, mode, chosen, code, matches
        self.exit_limit, self.points, self.store, self.brain, self.mouth = exit_limit, points, store, brain, mouth
        self.ears = ears_factory(self.on_turn, self.on_ears)
        self.detector = turns.SpeechDetector()
        self.progress: dict[str, Progress] = {}
        self.concept: str | None = None
        self.question = ""
        self.asked: dict[str, str] = {}
        self.answers: list[Answer] = []
        self.phase = "idle"
        # transcript
        self.heard: dict[int, str] = {}
        self.ended: set[int] = set()
        self.start = 0            # first turn of the current answer
        self.kept = ""            # words carried over when an answer is reopened
        self.last_change = 0.0
        self.shown = ""
        # speech out
        self.epoch = 0
        self.next_utt = 0
        self.playing: dict[int, Utterance] = {}
        self.voice_lock = asyncio.Lock()
        self.voice_tasks: set[asyncio.Task] = set()
        self.quiet_since = 0.0
        self.barge_from = 0
        # judging
        self.guess: tuple[str, asyncio.Task] | None = None
        self.guesses = 0
        self.decider: asyncio.Task | None = None
        self.sure_event = asyncio.Event()
        self.patient_until = 0.0
        self.nudged = False
        self.sure_asked = 0
        # connection
        self.ws = None
        self.loop_task: asyncio.Task | None = None
        self.jobs: set[asyncio.Task] = set()
        self.exits = 0
        self.last_exit = 0.0
        self.pending_latency: dict[int, tuple[str, float]] = {}

    # ---- connection -------------------------------------------------------------------------
    async def attach(self, ws) -> None:
        """A browser connected, or reconnected after losing its network."""
        self.ws = ws
        self.playing.clear()
        self.quiet_since = time.monotonic()
        await self.send(type="ready", mode=self.mode, phase=self.phase, exits=self.exits, limit=self.exit_limit,
                        concepts=[{"id": c, "name": CONCEPTS[c]["name"]} for c in self.chosen], code=self.code,
                        answers=[{"id": a.id, "text": a.text, "question": a.question} for a in self.answers], epoch=self.epoch)
        if self.loop_task is None:
            self.loop_task = asyncio.create_task(self._loop())
        if self.phase in ("answering", "sureness", "deciding"):  # came back mid-interview
            if self.phase == "answering":
                self._begin_listening()
                self.say([self.question], "question")

    def detach(self, ws) -> None:
        if self.ws is ws:
            self.ws = None

    async def send(self, **msg) -> None:
        if self.ws is not None:
            try:
                await self.ws.send_json(msg)
            except Exception:
                self.ws = None

    def post(self, **msg) -> None:
        self._job(self.send(**msg))

    def _job(self, coro) -> asyncio.Task:
        t = asyncio.create_task(coro)
        self.jobs.add(t)
        t.add_done_callback(self._job_done)
        return t

    def _job_done(self, t: asyncio.Task) -> None:
        self.jobs.discard(t)
        if not t.cancelled() and t.exception():
            log.error("background job failed", exc_info=t.exception())

    async def close(self) -> None:
        for t in [self.loop_task, self.decider, *self.voice_tasks, *([self.guess[1]] if self.guess else [])]:
            if t:
                t.cancel()
        self.loop_task = None
        await self.ears.close()

    # ---- messages from the browser ----------------------------------------------------------
    async def on_audio(self, pcm: bytes) -> None:
        if self.phase in ("idle", "done"):
            return
        self.ears.start()
        self.ears.feed(pcm)
        self.detector.feed(pcm, time.monotonic())

    async def on_message(self, m: dict) -> None:
        kind = m.get("type")
        if kind == "start" and self.phase == "idle":
            self._job(self.brain.warm())
            self._go_to(rules.next_concept(self.progress, self.chosen, CONCEPTS, self.mode), [LINES[f"hello_{self.mode}"]])
        elif kind == "played":
            self._played(m)
        elif kind == "exit":
            await self._left_screen()
        elif kind == "end" and self.phase not in ("idle", "done"):
            self._interrupt("ended")
            self._finish()
        elif self.phase == "done":
            return
        elif kind == "text" and str(m.get("text", "")).strip():
            self._typed(str(m["text"]).strip()[:2000])
        elif kind == "done" and self.phase == "answering" and self.current_text():
            self._close_answer(time.monotonic(), pressed=True)
        elif kind == "sureness" and self.phase == "sureness":
            v = m.get("value")
            if isinstance(v, int) and 1 <= v <= 5:
                self._rate(v)
        elif kind == "edit" and self.phase == "sureness" and self.answers:
            a, text = self.answers[-1], str(m.get("text", "")).strip()[:2000]
            if m.get("id") == a.id and text:
                a.text = text  # the original words are kept in a.original
                self.store.add(self.sid, "corrected", answer=a.id, original=a.original, text=text)
                self._think(text)

    def _played(self, m: dict) -> None:
        utt, event = m.get("utt"), m.get("event")
        if event == "first" and utt in self.pending_latency:
            name, since = self.pending_latency.pop(utt)
            ms = round((time.monotonic() - since) * 1000)
            self.store.add(self.sid, "latency", name=name, ms=ms)
            self.post(type="latency", name=name, ms=ms)
        elif event == "end" and utt in self.playing:
            self.playing.pop(utt)
            if not self.playing:
                self.quiet_since = time.monotonic()
        elif event == "stopped":  # what the student really heard
            self.store.add(self.sid, "cut_off", utterance=utt, heard_ms=m.get("ms"))
        elif event == "ducked":
            self.store.add(self.sid, "latency", name="duck", ms=m.get("ms"))
            self.post(type="latency", name="duck", ms=m.get("ms"))

    async def _left_screen(self) -> None:
        now = time.monotonic()
        if self.mode != "assessment" or self.phase in ("idle", "done") or now - self.last_exit < 1.0:
            return
        self.last_exit = now
        self.exits += 1
        self.store.add(self.sid, "screen_exit", count=self.exits)
        await self.send(type="exits", count=self.exits, limit=self.exit_limit)
        if self.exits > self.exit_limit:
            self._interrupt("void")
            self._finish(void=True)

    # ---- speech-to-text ---------------------------------------------------------------------
    def on_ears(self, status: str) -> None:
        self.post(type="ears", status=status)

    def on_turn(self, order: int, text: str, ended: bool) -> None:
        if ended:
            self.ended.add(order)
        if self.heard.get(order) == text:
            return
        self.heard[order] = text
        now = time.monotonic()
        if self.phase in ("sureness", "deciding") and self.answers and order <= self.answers[-1].order:
            self._late_words()
            return
        self.last_change = now
        self._check_barge_in()
        if self.phase == "answering" and not self.playing:
            self._show()

    def _late_words(self) -> None:
        """The recogniser finalised the last words just after the turn closed."""
        a = self.answers[-1]
        text = self._join(self.start, a.order)
        if a.text == a.original and text and turns.words(text) != turns.words(a.text):
            a.original = a.text = text
            self.post(type="answer", id=a.id, text=text)
            if self.phase == "sureness":
                self._think(text)
        elif a.text == a.original and text:
            a.original = a.text = text
            self.post(type="answer", id=a.id, text=text)

    def _join(self, first: int, last: int | None = None) -> str:
        said = [self.heard[o].strip() for o in sorted(self.heard) if o >= first and (last is None or o <= last)]
        return " ".join(x for x in [self.kept, *said] if x).strip()

    def current_text(self) -> str:
        return self._join(self.start)

    def _top(self) -> int:
        return max(self.heard, default=-1)

    def _show(self) -> None:
        text = self.current_text()
        if text != self.shown:
            self.shown = text
            self.post(type="partial", text=text)

    def _begin_listening(self) -> None:
        """Start a fresh answer. Anything already transcribed belongs to the past."""
        top = self._top()
        if top >= 0 and top not in self.ended:
            self.ears.end_turn()
        self.start, self.kept, self.shown = top + 1, "", ""
        self.barge_from = top + 1
        self.nudged = False
        self.patient_until = 0.0

    # ---- interruptions ----------------------------------------------------------------------
    def _new_words(self, first: int) -> list[str]:
        echo = " ".join(u.text for u in self.playing.values())
        return turns.real_words(" ".join(self.heard[o] for o in sorted(self.heard) if o >= first), echo)

    def _check_barge_in(self) -> None:
        if self.phase == "answering" and self.playing:
            if len(self._new_words(self.barge_from)) >= 2:
                self._interrupt("student spoke")
        elif self.phase in ("sureness", "deciding") and self.answers:
            after = self.answers[-1].order + 1
            new = " ".join(self.heard[o] for o in sorted(self.heard) if o >= after)
            value = turns.parse_sureness(new)
            if value and self.phase == "sureness":
                self._rate(value)
            elif not value and len(self._new_words(after)) >= 3:
                self._reopen()

    def _reopen(self) -> None:
        """The student was not finished: put the answer back and keep listening."""
        a = self.answers.pop()
        if self.decider:
            self.decider.cancel()
        self._interrupt("answer continued")
        self.kept, self.start = a.text, a.order + 1
        self.phase = "answering"
        self.store.add(self.sid, "reopened", answer=a.id)
        self.post(type="reopen", id=a.id)
        self._show()

    def _interrupt(self, why: str) -> None:
        self.epoch += 1
        for t in list(self.voice_tasks):
            t.cancel()
        if self.playing:
            self.store.add(self.sid, "interrupted", why=why, utterances=[u.id for u in self.playing.values()])
        self.playing.clear()
        self.pending_latency.clear()
        self.quiet_since = time.monotonic()
        self.post(type="stop", epoch=self.epoch)

    # ---- speaking ---------------------------------------------------------------------------
    def say(self, parts, kind: str, measure: tuple[str, float] | None = None, lines=None) -> None:
        """Queue speech. `parts` is a list of lines, or an async iterator of sentences being written live."""
        self.next_utt += 1
        utt = Utterance(self.next_utt, " ".join(parts) if isinstance(parts, list) else "", kind, time.monotonic() + 30)
        self.playing[utt.id] = utt
        if measure:
            self.pending_latency[utt.id] = measure
        self.barge_from = self._top() + 1
        t = asyncio.create_task(self._speak(utt, parts, self.epoch, lines))
        self.voice_tasks.add(t)
        t.add_done_callback(self.voice_tasks.discard)

    async def _speak(self, utt: Utterance, parts, epoch: int, lines) -> None:
        async def fixed():
            for p in parts:
                yield p

        async with self.voice_lock:
            await self.send(type="say", utt=utt.id, epoch=epoch, kind=utt.kind, text=utt.text, lines=lines)
            ok = True
            async for part in fixed() if isinstance(parts, list) else parts:
                if not isinstance(parts, list):
                    utt.text = f"{utt.text} {part}".strip()
                    await self.send(type="say", utt=utt.id, epoch=epoch, kind=utt.kind, text=utt.text, lines=lines)
                try:
                    async for chunk in self.mouth.speak(part):
                        if epoch != self.epoch or self.ws is None:
                            return
                        utt.bytes += len(chunk)
                        await self.ws.send_bytes(struct.pack("<II", utt.id, epoch) + chunk)
                except asyncio.CancelledError:
                    raise
                except Exception as e:  # voice down: the text is still on screen
                    ok = False
                    log.warning("speech failed: %s", type(e).__name__)
            await self.send(type="said", utt=utt.id, epoch=epoch, voice=ok)
            self.store.add(self.sid, "sparry", utterance=utt.id, role=utt.kind, text=utt.text, concept=self.concept)
            ahead = sum(u.bytes for u in self.playing.values()) / 48000
            utt.deadline = time.monotonic() + ahead + 3

    # ---- the loop ---------------------------------------------------------------------------
    async def _loop(self) -> None:
        while True:
            await asyncio.sleep(0.04)
            try:
                self._tick(time.monotonic())
            except Exception:
                log.exception("tick failed")

    def _tick(self, now: float) -> None:
        for u in [u for u in self.playing.values() if now > u.deadline]:
            self.playing.pop(u.id)
            self.quiet_since = now
        if self.phase != "answering" or self.playing:
            return
        text = self.current_text()
        # A very quiet mic may never trip the detector, so fresh words also count as speech.
        silent = (now - max(self.detector.last_speech, self.last_change - 0.4)) * 1000
        if not turns.real_words(text) and not turns.quick_intent(text):
            wait = config.NUDGE_AFTER if now > self.patient_until else 60
            if not self.nudged and self.ws is not None and now - max(self.quiet_since, self.detector.last_speech) > wait:
                self.nudged = True
                self.say([LINES["nudge"]], "nudge")
            return
        settled = (now - self.last_change) * 1000
        if silent > 250 and settled > 120 and self.guesses < 6:
            self._think(text)  # start judging before we are sure they finished
        wait = turns.wait_ms(text, self.mode == "assessment")
        # Second test: in a noisy room the detector never goes quiet, so trust the transcript instead.
        if (silent > wait and settled > 250) or settled > turns.PATIENT + 1500:
            self._close_answer(max(self.detector.last_speech, self.last_change - 0.4) if silent > wait else self.last_change)

    # ---- answers ----------------------------------------------------------------------------
    def _typed(self, text: str) -> None:
        if self.phase in ("sureness", "deciding"):
            value = turns.parse_sureness(text) if self.phase == "sureness" else None
            if value:
                self._rate(value)
                return
            if self.phase == "deciding":
                return
            self._reopen()
        if self.phase != "answering":
            return
        if self.playing:
            self._interrupt("typed")
        self.kept = " ".join(x for x in [self.current_text(), text] if x)
        self.start = self._top() + 1
        self._close_answer(time.monotonic(), pressed=True)

    def _close_answer(self, spoke_until: float, pressed: bool = False) -> None:
        text, order = self.current_text(), self._top()
        if not text:
            return
        if self.playing:
            self._interrupt("answered")
        if order >= 0 and order not in self.ended:
            self.ears.end_turn()
        intent = turns.quick_intent(text)
        since = spoke_until
        if intent in ("repeat", "need_time"):
            self.store.add(self.sid, "request", request=intent, text=text)
            self.post(type="partial", text="")
            self._begin_listening()
            if intent == "repeat":
                self.say([self.question], "question", ("reply", since))
            else:
                self.patient_until = time.monotonic() + 60
                self.say([LINES["wait"]], "wait", ("reply", since))
            return
        a = Answer(len(self.answers) + 1, self.concept, self.question, text, text, order, spoke_until)
        self.answers.append(a)
        self.post(type="answer", id=a.id, text=text)
        self.sure_event.clear()
        if intent == "dont_know":
            a.intent = intent
            self.phase = "deciding"
            self.decider = self._job(self._decide(a, since))
            return
        self._think(text)
        self.phase = "sureness"
        if self.mode == "assessment":
            line = LINES["ack"]  # the same neutral reply for everyone, right or wrong
        else:
            line = LINES["sure"] if self.sure_asked < 2 else LINES["sure_short"]
        self.sure_asked += 1
        self.say([line], "ack", ("reply", since))
        self.post(type="ask_sureness", id=a.id)
        self.decider = self._job(self._decide(a, None))

    def _rate(self, value: int) -> None:
        self.answers[-1].sureness = value
        self.post(type="sureness", id=self.answers[-1].id, value=value)
        if self.mode == "learning" and self.playing:
            self._interrupt("rated")  # they answered already: no need to finish asking
        if self._top() not in self.ended:
            self.ears.end_turn()
        self.sure_event.set()

    def _think(self, text: str) -> None:
        """Judge this text now, unless we already are. Older guesses are dropped."""
        if self.guess and self.guess[0] == text and not (self.guess[1].done() and self.guess[1].cancelled()):
            return
        if self.guess:
            self.guess[1].cancel()
        self.guesses += 1
        history = [{"hoi": a.question, "dap": a.text} for a in self.answers if a.concept == self.concept and a.text != text]
        self.guess = (text, asyncio.create_task(self.brain.judge_live(CONCEPTS[self.concept], self.question, text, history, self._snippet())))

    async def _decide(self, a: Answer, since: float | None) -> None:
        if a.intent != "dont_know":
            while not self.sure_event.is_set():  # wait for a rating, but never block the conversation
                try:
                    await asyncio.wait_for(self.sure_event.wait(), 0.1)
                except TimeoutError:
                    if not self.playing and time.monotonic() - max(self.quiet_since, self.detector.last_speech) > config.SURENESS_WAIT:
                        break
            since = time.monotonic()
            self.phase = "deciding"
            self.post(type="deciding")
            if self.guess is None or self.guess[0] != a.text:
                self._think(a.text)
            task = self.guess[1]
            if not (await asyncio.wait({task}, timeout=1.2))[0] and not self.playing:
                self.say([LINES["thinking"]], "thinking", ("next", since))
            result = await task
            if result["intent"] in ("repeat", "need_time"):
                result["intent"] = "answer"  # only the exact short phrases may skip an answer
            a.intent, a.labels, a.quotes = result["intent"], result["labels"], result["quotes"]
        p = self.progress[a.concept]
        before = dict(p.final)
        if a.intent == "dont_know":
            if not p.answers:
                p.skipped = True
                for i in p.idea_ids:
                    p.first.setdefault(i, "not_mentioned"), p.final.setdefault(i, "not_mentioned")
        else:
            p.merge(a.labels, a.quotes)
        self.store.add(self.sid, "answer", answer=a.id, concept=a.concept, question=a.question, original=a.original, text=a.text,
                       sureness=a.sureness, intent=a.intent, labels=a.labels, quotes=a.quotes, judge=config.JUDGE_MODEL)
        step = rules.next_step(p, self.mode, a.intent, a.sureness)
        self.store.add(self.sid, "step", step=step.kind, idea=step.idea, n=step.n)
        self._perform(step, p, a, before, since)

    # ---- acting on the rules ----------------------------------------------------------------
    def _perform(self, step: Step, p: Progress, a: Answer, before: dict, since: float) -> None:
        c = CONCEPTS[self.concept]
        teach = self.mode == "learning"
        lead: list[str] = []
        if teach and step.kind != "explain":
            focus = p.focus if p.focus in p.final else None
            if a.intent == "dont_know":
                lead = [LINES["no_worry"]] if step.kind == "hint" else []
            elif not p.weak:
                lead = [LINES["calm" if step.kind == "reassure" else "good"]]
            elif step.idea and p.final.get(step.idea) == "wrong":
                lead = [LINES["rethink"]]
            elif any(rules.RANK[p.final[i]] > rules.RANK[before.get(i, "not_mentioned")] for i in p.idea_ids):
                lead = [LINES["good" if focus and p.final[focus] == "correct" and before.get(focus) != "correct" else "close"]]

        if step.kind == "next":
            nxt = rules.next_concept(self.progress, self.chosen, CONCEPTS, self.mode, self.concept)
            if nxt is None:
                self._finish(lead)
                return
            bridge = LINES["back"] if teach and p.weak and nxt in c["needs"] else LINES["move"]
            self._go_to(nxt, [*lead, bridge], since)
            return
        if step.kind == "explain":
            snippet = self._snippet()
            self.say([LINES["explain"]], "explain", ("next", since))
            self.say(self.brain.explain(c, step.idea, snippet), "explain")
            self._ask(c["again"], [], None)
            return
        if step.kind == "followup":
            special = {"too_complicated": "simple", "words_only": "example", "wrong_words": "meaning"}.get(p.final.get(step.idea, ""))
            asks = c["ideas"][step.idea]["ask"]
            text = LINES[special] if special and step.n == 0 else asks[min(step.n, len(asks) - 1)]
        elif step.kind == "hint":
            text = c["ideas"][step.idea]["hints"][step.n - 1]
        else:
            text = c[{"stretch": "stretch", "reassure": "angle", "counter": "counter"}[step.kind]]
        self._ask(text, lead, since)

    def _go_to(self, concept: str, lead: list[str], since: float | None = None) -> None:
        self.concept = concept
        c = CONCEPTS[concept]
        self.progress[concept] = Progress(list(c["ideas"]))
        m = self.matches.get(concept)
        text = m["question"] if m else c["question"] if not self.matches.get("_custom") else c["generic"]
        self.asked[concept] = text
        self.post(type="concept", id=concept, name=c["name"], lines=self._lines(),
                  done=[k for k in self.progress if k != concept])
        self._prepare(concept)
        self._ask(text, lead, since)

    def _ask(self, text: str, lead: list[str], since: float | None) -> None:
        self.question = text
        self.phase = "answering"
        self.guess, self.guesses = None, 0
        self._begin_listening()
        if lead:
            self.say(lead, "feedback", ("next", since) if since else None)
        self.say([text], "question", ("next", since) if since and not lead else None, self._lines())

    def _prepare(self, concept: str) -> None:
        """Record what might be said next, while the student is busy answering."""
        c = CONCEPTS[concept]
        texts = [t for i in c["ideas"].values() for t in i["ask"]] + [c["stretch"]]
        if self.mode == "learning":
            texts += [t for i in c["ideas"].values() for t in [*i["hints"], i["explain"]]] + [c["angle"], c["counter"], c["again"]]
        for other in self.chosen:
            if other not in self.progress:
                m = self.matches.get(other)
                texts.append(m["question"] if m else CONCEPTS[other]["generic" if self.matches.get("_custom") else "question"])
        self._job(self.mouth.prepare(texts))

    def _lines(self) -> list[int] | None:
        m = self.matches.get(self.concept)
        if m:
            return [m["start"], m["end"]]
        return None if self.matches.get("_custom") else CONCEPTS[self.concept]["lines"]

    def _snippet(self) -> str:
        lines = self._lines()
        rows = self.code.splitlines()
        return "\n".join(rows[lines[0] - 1 : lines[1]]) if lines else "\n".join(rows[:60])

    # ---- the end ----------------------------------------------------------------------------
    def _finish(self, lead: list[str] | None = None, void: bool = False) -> None:
        self.phase = "done"
        report = self.report()
        self.store.finish(self.sid, "void" if void else "done", report)
        self.store.add(self.sid, "void" if void else "finished")
        if not void:
            self.say([*(lead or []), LINES[f"bye_{self.mode}"]], "bye")
        self.post(type="void" if void else "finished")
        self._job(self._after(report, void))

    async def _after(self, report: dict, void: bool) -> None:
        await self.ears.close()
        if self.mode == "assessment" and not void:
            await self._recheck(report)

    def report(self) -> dict:
        out = []
        for cid in dict.fromkeys([*self.chosen, *self.progress]):
            c, p = CONCEPTS[cid], self.progress.get(cid)
            points = self.points.get(cid) or {k: v["points"] for k, v in c["ideas"].items()}
            suggested = rules.suggest(p, points)
            out.append({
                "id": cid, "name": c["name"], "source": SOURCE, "question": self.asked.get(cid), "level": rules.level(p),
                "hints": p.hints if p else 0, "explained": bool(p and p.explained),
                "ideas": [{"id": i, "text": v["text"], "explain": v["explain"], "first": p.first.get(i) if p else None,
                           "final": p.final.get(i) if p else None, "quote": p.quotes.get(i) if p else None,
                           "points": points[i], "suggested": suggested[i], "second": None} for i, v in c["ideas"].items()],
                "answers": [{"id": a.id, "question": a.question, "original": a.original, "text": a.text, "sureness": a.sureness,
                             "intent": a.intent, "labels": a.labels, "quotes": a.quotes} for a in self.answers if a.concept == cid],
            })
        return {"concepts": out, "exits": self.exits, "limit": self.exit_limit, "rechecked": False}

    async def _recheck(self, report: dict) -> None:
        """A slower, stronger model labels each concept again. Where the two disagree, no points are suggested."""
        async def one(c: dict) -> None:
            said = " ".join(a["text"] for a in c["answers"] if a["intent"] != "dont_know")
            if not said:
                return
            try:
                m = self.matches.get(c["id"])
                rows = self.code.splitlines()
                code = "\n".join(rows[m["start"] - 1 : m["end"]]) if m else self.code
                got = await self.brain.judge(CONCEPTS[c["id"]], c["question"] or "", said, [], code, model=config.RECHECK_MODEL, effort="low")
            except Exception as e:
                log.warning("recheck failed: %s", type(e).__name__)
                report["recheck_failed"] = True
                return
            for i in c["ideas"]:
                i["second"] = got["labels"].get(i["id"], "unsure")
                if i["suggested"] is not None and rules.SHARE.get(i["second"]) != rules.SHARE.get(i["final"]):
                    i["suggested"], i["disagree"] = None, True
        await asyncio.gather(*(one(c) for c in report["concepts"]))
        report["rechecked"] = not report.get("recheck_failed", False)
        self.store.add(self.sid, "rechecked", model=config.RECHECK_MODEL, ok=report["rechecked"])
        current = self.store.session(self.sid)
        self.store.finish(self.sid, current["status"], report)
