"""Web server. Run: uv run uvicorn server.main:app --port 8000"""
import asyncio
import json
import logging
import secrets
from contextlib import asynccontextmanager
from typing import Literal
from urllib.parse import urlsplit

from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from . import config
from .brain import Brain
from .content import CONCEPTS, LINES, SAMPLE_CODE, SOURCE
from .interview import Interview
from .store import Store
from .voice import Ears, Mouth

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(message)s")
logging.getLogger("httpx").setLevel(logging.WARNING)
live: dict[str, Interview] = {}


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.store, app.state.brain, app.state.mouth = Store(), Brain(), Mouth()
    warm = asyncio.create_task(app.state.mouth.prepare(list(LINES.values())))
    yield
    warm.cancel()
    for i in live.values():
        await i.close()


app = FastAPI(title="Sparry", lifespan=lifespan)


class NewSession(BaseModel):
    mode: Literal["learning", "assessment"]
    concepts: list[str] = Field(min_length=1, max_length=12)
    code: str = Field(default="", max_length=20_000)
    exit_limit: int = Field(default=config.EXIT_LIMIT, ge=0, le=20)
    points: dict[str, dict[str, float]] = {}


class Decision(BaseModel):
    concept: str
    idea: str
    points: float = Field(ge=0, le=100)
    reason: str = Field(default="", max_length=500)


@app.get("/api/setup")
async def setup():
    return {
        "source": SOURCE, "code": SAMPLE_CODE, "exit_limit": config.EXIT_LIMIT, "mock": config.MOCK,
        "keys": {"openai": bool(config.OPENAI_KEY), "assembly": bool(config.ASSEMBLY_KEY)},
        "concepts": [{"id": k, "name": v["name"], "importance": v["importance"],
                      "needs": v["needs"]} for k, v in CONCEPTS.items()],
    }


@app.get("/api/lecturer/rubric")
async def rubric():
    """Key ideas, for the lecturer only. The student pages never request or receive this."""
    return {k: {"question": v["question"], "ideas": [{"id": i, "text": d["text"], "points": d["points"]} for i, d in v["ideas"].items()]} for k, v in CONCEPTS.items()}


@app.post("/api/sessions")
async def create(body: NewSession):
    chosen = [c for c in dict.fromkeys(body.concepts) if c in CONCEPTS]
    if not chosen:
        raise HTTPException(422, "Hãy chọn ít nhất một chủ đề.")
    if not config.MOCK and not (config.OPENAI_KEY and config.ASSEMBLY_KEY):
        raise HTTPException(503, "Thiếu OPENAI_KEY hoặc ASSEMBLY_KEY trong file .env.")
    code = body.code.replace("\r\n", "\n").rstrip() or SAMPLE_CODE.rstrip()
    matches: dict = {}
    matched = True
    if code != SAMPLE_CODE.rstrip():
        try:
            matches = await app.state.brain.match_code(code, {c: CONCEPTS[c] for c in chosen})
        except Exception as e:
            logging.warning("code matching failed: %s", type(e).__name__)
            matched = False
        matches["_custom"] = True
    sid = secrets.token_urlsafe(12)
    app.state.store.create(sid, body.mode, {"concepts": chosen, "code": code, "matches": matches, "exit_limit": body.exit_limit, "points": body.points})
    live[sid] = _open(app.state.store.session(sid))
    # Have the greeting and the first question recorded before the student arrives.
    first = matches.get(chosen[0]) or CONCEPTS[chosen[0]]
    await app.state.mouth.prepare([LINES[f"hello_{body.mode}"], first["question"]])
    return {"id": sid, "matched": matched}


def _open(s: dict) -> Interview:
    x = s["setup"]
    return Interview(s["id"], s["mode"], x["concepts"], x["code"], x["matches"], x["exit_limit"], x["points"],
                     app.state.store, app.state.brain, app.state.mouth, Ears)


def _find(sid: str, mode: str | None = None) -> dict:
    s = app.state.store.session(sid)
    if not s or (mode and s["mode"] != mode):
        raise HTTPException(404, "Không tìm thấy phiên này.")
    return s


@app.get("/api/sessions/{sid}/result")
async def result(sid: str):
    """What the student may see. Assessment stays closed until the lecturer releases it."""
    s = _find(sid)
    if s["mode"] == "assessment" and s["status"] != "released":
        return {"mode": s["mode"], "status": s["status"], "report": None}
    return {"mode": s["mode"], "status": s["status"], "report": s["report"], "decisions": _decisions(sid)}


def _decisions(sid: str) -> dict:
    return {f"{e['concept']}/{e['idea']}": {"points": e["points"], "reason": e["reason"]} for e in app.state.store.events(sid) if e["kind"] == "decision"}


@app.get("/api/lecturer/sessions")
async def lecturer_list():
    return [{"id": s["id"], "status": s["status"], "created": s["created"], "concepts": [CONCEPTS[c]["name"] for c in s["setup"]["concepts"]],
             "exits": (s["report"] or {}).get("exits"), "rechecked": (s["report"] or {}).get("rechecked")} for s in app.state.store.sessions("assessment")]


@app.get("/api/lecturer/sessions/{sid}")
async def lecturer_view(sid: str):
    s = _find(sid, "assessment")
    keep = ("sparry", "answer", "corrected", "screen_exit", "request", "void", "restored", "released")
    return {**s, "decisions": _decisions(sid), "timeline": [e for e in app.state.store.events(sid) if e["kind"] in keep]}


@app.post("/api/lecturer/sessions/{sid}/decisions")
async def decide(sid: str, d: Decision):
    s = _find(sid, "assessment")
    if s["status"] != "done":
        raise HTTPException(409, "Chỉ chấm được bài đã xong và chưa công bố.")
    idea = next((i for c in s["report"]["concepts"] if c["id"] == d.concept for i in c["ideas"] if i["id"] == d.idea), None)
    if idea is None:
        raise HTTPException(404, "Không tìm thấy ý này.")
    if d.points > idea["points"]:
        raise HTTPException(422, f"Tối đa {idea['points']:g} điểm cho ý này.")
    if idea["suggested"] is not None and d.points != idea["suggested"] and not d.reason.strip():
        raise HTTPException(422, "Hãy ghi lý do khi đổi điểm đề xuất.")
    app.state.store.add(sid, "decision", concept=d.concept, idea=d.idea, points=d.points, reason=d.reason.strip())
    return _decisions(sid)


@app.post("/api/lecturer/sessions/{sid}/release")
async def release(sid: str):
    s = _find(sid, "assessment")
    if s["status"] != "done":
        raise HTTPException(409, "Bài này chưa sẵn sàng để công bố.")
    made = _decisions(sid)
    missing = [i["text"] for c in s["report"]["concepts"] for i in c["ideas"] if f"{c['id']}/{i['id']}" not in made]
    if missing:
        raise HTTPException(409, f"Còn {len(missing)} ý chưa được quyết định điểm.")
    app.state.store.finish(sid, "released")
    app.state.store.add(sid, "released")
    return {"status": "released"}


@app.post("/api/lecturer/sessions/{sid}/restore")
async def restore(sid: str):
    """Undo a voided attempt, because a system pop-up can be counted by mistake."""
    if _find(sid, "assessment")["status"] != "void":
        raise HTTPException(409, "Bài này không bị hủy.")
    app.state.store.finish(sid, "done")
    app.state.store.add(sid, "restored")
    return {"status": "done"}


@app.websocket("/ws/{sid}")
async def socket(ws: WebSocket, sid: str):
    origin = urlsplit(ws.headers.get("origin", "")).hostname
    if sid not in live:  # the server restarted: a link nobody has started yet still works
        s = app.state.store.session(sid)
        if s and s["status"] == "open" and not app.state.store.events(sid):
            live[sid] = _open(s)
    if origin not in (None, "localhost", "127.0.0.1") or sid not in live:
        await ws.close(4404)
        return
    await ws.accept()
    interview = live[sid]
    await interview.attach(ws)
    try:
        while True:
            m = await ws.receive()
            if m["type"] == "websocket.disconnect":
                break
            if m.get("bytes"):
                await interview.on_audio(m["bytes"][:64_000])
            elif m.get("text"):

                try:
                    data = json.loads(m["text"])
                except ValueError:
                    continue
                if isinstance(data, dict):
                    await interview.on_message(data)
    except WebSocketDisconnect:
        pass
    finally:
        interview.detach(ws)
        if interview.phase == "done":
            live.pop(sid, None)
            await interview.close()


dist = config.ROOT / "web" / "dist"
if dist.exists():
    app.mount("/", StaticFiles(directory=dist, html=True))
