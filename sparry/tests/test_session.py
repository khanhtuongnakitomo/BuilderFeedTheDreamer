"""Whole interviews over the real WebSocket, offline (mock voice and Judge)."""
import json
import time

import pytest
from fastapi.testclient import TestClient

from server import config, main
from server.content import CONCEPTS


@pytest.fixture(scope="module")
def client():
    with TestClient(main.app, base_url="http://localhost") as c:
        yield c


@pytest.fixture(autouse=True)
def quick(monkeypatch):
    monkeypatch.setattr(config, "SURENESS_WAIT", 0.2)


class Student:
    """Plays Sparry's audio instantly and records every message the browser would receive."""

    def __init__(self, ws):
        self.ws, self.seen = ws, []

    def until(self, kind, /, **want):
        end = time.monotonic() + 8
        while time.monotonic() < end:
            m = self.ws.receive()
            if m.get("text") is None:
                continue
            j = json.loads(m["text"])
            self.seen.append(j)
            if j["type"] == "said":
                self.ws.send_json({"type": "played", "utt": j["utt"], "event": "end"})
            if j["type"] == kind and all(j.get(k) == v for k, v in want.items()):
                return j
        raise AssertionError(f"never saw {kind} {want}")

    def answer(self, text, sure=None):
        self.ws.send_json({"type": "text", "text": text})
        if sure:
            self.until("ask_sureness")
            self.ws.send_json({"type": "sureness", "value": sure})


def new(client, mode, concepts, **extra):
    r = client.post("/api/sessions", json={"mode": mode, "concepts": concepts, **extra})
    assert r.status_code == 200
    return r.json()["id"]


GOOD = "Lớp con viết lại, thay thế cách hoạt động của phương thức lớp cha. Phải cùng tên và cùng danh sách tham số với phương thức của lớp cha"


def test_learning_session_gives_a_hint_and_a_map(client):
    sid = new(client, "learning", ["list_vs_set"])
    with client.websocket_connect(f"/ws/{sid}") as ws:
        s = Student(ws)
        s.until("ready"); ws.send_json({"type": "start"}); s.until("said", utt=2)
        s.answer("em không biết")
        hint = CONCEPTS["list_vs_set"]["ideas"]["scan"]["hints"][0]
        assert any(m["type"] == "say" and m["text"] == hint for m in [s.until("say", text=hint)])
        ws.send_json({"type": "end"}); s.until("finished")
    r = client.get(f"/api/sessions/{sid}/result").json()
    assert r["report"]["concepts"][0]["level"] == "not_yet"


def test_assessment_reveals_nothing_and_the_lecturer_decides(client):
    sid = new(client, "assessment", ["overriding"], points={"overriding": {"replace": 6, "same_signature": 4}})
    with client.websocket_connect(f"/ws/{sid}") as ws:
        s = Student(ws)
        s.until("ready"); ws.send_json({"type": "start"}); s.until("said", utt=2)
        s.answer(GOOD, 5); s.until("said", utt=4)
        s.answer(GOOD, 1); s.until("finished")
        time.sleep(0.3)
    wire = json.dumps([m for m in s.seen if m["type"] not in ("answer", "partial")], ensure_ascii=False)  # not the student's own words
    for idea in CONCEPTS["overriding"]["ideas"].values():
        assert idea["text"] not in wire and idea["explain"] not in wire and not any(h in wire for h in idea["hints"])
    assert not any(w in wire for w in ("correct", "partly_right", "suggested", "Đúng rồi", "labels"))
    assert client.get(f"/api/sessions/{sid}/result").json()["report"] is None

    d = client.get(f"/api/lecturer/sessions/{sid}").json()
    ideas = d["report"]["concepts"][0]["ideas"]
    assert [i["suggested"] for i in ideas] == [6, 4]
    url = f"/api/lecturer/sessions/{sid}"
    assert client.post(url + "/release", json={}).status_code == 409  # nothing decided yet
    assert client.post(url + "/decisions", json={"concept": "overriding", "idea": "replace", "points": 3}).status_code == 422  # change needs a reason
    assert client.post(url + "/decisions", json={"concept": "overriding", "idea": "replace", "points": 9, "reason": "x"}).status_code == 422  # above the maximum
    assert client.post(url + "/decisions", json={"concept": "overriding", "idea": "replace", "points": 3, "reason": "Thiếu ví dụ"}).status_code == 200
    assert client.post(url + "/decisions", json={"concept": "overriding", "idea": "same_signature", "points": 4}).status_code == 200
    assert client.post(url + "/release", json={}).status_code == 200
    assert client.get(f"/api/sessions/{sid}/result").json()["decisions"]["overriding/replace"]["points"] == 3
    assert client.post(url + "/decisions", json={"concept": "overriding", "idea": "replace", "points": 6}).status_code == 409  # final after release


def test_leaving_too_often_voids_the_attempt_and_can_be_restored(client):
    sid = new(client, "assessment", ["overriding"], exit_limit=1)
    with client.websocket_connect(f"/ws/{sid}") as ws:
        s = Student(ws)
        s.until("ready"); ws.send_json({"type": "exit"})  # before the start: not counted
        ws.send_json({"type": "start"}); s.until("said", utt=2)
        ws.send_json({"type": "exit"}); ws.send_json({"type": "exit"})  # blur and fullscreen fire together
        assert s.until("exits")["count"] == 1
        time.sleep(1.1)
        ws.send_json({"type": "exit"}); s.until("void")
    assert client.get(f"/api/lecturer/sessions/{sid}").json()["status"] == "void"
    assert client.post(f"/api/lecturer/sessions/{sid}/restore", json={}).json()["status"] == "done"


def test_a_dropped_connection_continues_where_it_stopped(client):
    sid = new(client, "assessment", ["overriding", "polymorphism"])
    with client.websocket_connect(f"/ws/{sid}") as ws:
        s = Student(ws); s.until("ready"); ws.send_json({"type": "start"}); s.until("said", utt=2)
        s.answer(GOOD, 4); s.until("said", utt=4)
    with client.websocket_connect(f"/ws/{sid}") as ws:
        s = Student(ws); back = s.until("ready")
        assert back["phase"] == "answering" and len(back["answers"]) == 1 and back["exits"] == 0
        s.until("say", kind="question")
        ws.send_json({"type": "end"}); s.until("finished")


def test_no_rating_never_blocks(client):
    sid = new(client, "learning", ["overriding"])
    with client.websocket_connect(f"/ws/{sid}") as ws:
        s = Student(ws); s.until("ready"); ws.send_json({"type": "start"}); s.until("said", utt=2)
        s.answer(GOOD); s.until("ask_sureness"); s.until("deciding"); s.until("say", kind="question")
        ws.send_json({"type": "end"}); s.until("finished")


def test_strangers_and_bad_input_are_refused(client):
    assert client.post("/api/sessions", json={"mode": "learning", "concepts": ["nope"]}).status_code == 422
    assert client.get("/api/sessions/unknown/result").status_code == 404
    sid = new(client, "learning", ["overriding"])
    assert client.get(f"/api/lecturer/sessions/{sid}").status_code == 404  # lecturers cannot open private learning sessions
    with pytest.raises(Exception):
        with client.websocket_connect(f"/ws/{sid}", headers={"origin": "https://evil.example"}) as ws:
            ws.receive_text()
