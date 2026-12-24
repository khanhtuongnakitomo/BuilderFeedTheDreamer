"""Talks to a running Sparry server as a student with a synthetic voice, in real time.
usage: live_check.py PORT learning|assessment"""
import asyncio, json, struct, sys, time
from pathlib import Path
import httpx, numpy as np, websockets
sys.path.insert(0, str(Path(__file__).parents[1]))
from server.voice import Mouth

PORT, MODE = sys.argv[1], sys.argv[2]
SCRIPTS = {
    # (what the student says, sureness: spoken text / number tapped / None, seconds after the question STARTS to speak; None = wait for its end)
    "learning": (["list_vs_set"], [
        ("Dạ để lưu các tên, nó phải duyệt qua hết từng phần tử, nên chắc là chậm hơn ạ.", "Dạ khoảng hai ạ", None),
        ("Khi có rất nhiều dữ liệu, ví dụ cả triệu tên thì nó rất chậm ạ.", 4, 0.8),
        ("Em không biết ạ.", None, None),
        ("Em sẽ dùng HashSet, vì nó tìm thẳng tới phần tử, không cần duyệt hết ạ.", 4, None)]),
    "assessment": (["overriding"], [
        ("Dạ hàm speak trong Dog viết lại hàm speak của Animal, nên khi gọi thì nó chạy hàm của Dog ạ.", 4, None),
        ("Dạ hai hàm phải cùng tên và cùng tham số ạ.", 5, None),
        ("Em không biết ạ.", None, None)]),
}
def to16k(pcm):
    a = np.frombuffer(pcm, np.int16).astype(np.float32); n = int(len(a) / 1.5)
    a = np.interp(np.arange(n) * 1.5, np.arange(len(a)), a); loud = np.where(np.abs(a) > 400)[0]
    return a[loud[0]: loud[-1] + 1].astype(np.int16).tobytes()

async def main():
    concepts, script = SCRIPTS[MODE]; mouth = Mouth(); clips = {}
    async def clip(t): clips[t] = to16k(b"".join([c async for c in mouth.speak(t)]))
    await asyncio.gather(*(clip(t) for s in script for t in (s[0], s[1]) if isinstance(t, str)))
    async with httpx.AsyncClient(base_url=f"http://127.0.0.1:{PORT}", timeout=60) as c:
        sid = (await c.post("/api/sessions", json={"mode": MODE, "concepts": concepts})).json()["id"]
        t0 = time.monotonic(); say = lambda *a: print(f"{time.monotonic()-t0:6.1f}s", *a, flush=True)
        async with websockets.connect(f"ws://127.0.0.1:{PORT}/ws/{sid}", max_size=None) as ws:
            speech = bytearray(); utts = {}; clock = {"free": 0.0}; todo = list(script); over = asyncio.Event(); lat = []; state = {"stop": 0.0, "epoch": 0}
            async def mic():
                nxt = time.monotonic(); rng = np.random.default_rng(0)
                while not over.is_set():
                    if speech: frame = bytes(speech[:1600]).ljust(1600, b"\0"); del speech[:1600]
                    else: frame = rng.normal(0, 25, 800).astype(np.int16).tobytes()
                    await ws.send(frame); nxt += .05; await asyncio.sleep(max(0, nxt - time.monotonic()))
            async def answer(delay):
                await asyncio.sleep(delay)
                if todo and not speech: text = todo[0][0]; say("STUDENT:", text); speech.extend(clips[text])
            async def play(utt, info):
                await asyncio.sleep(max(0, info["at"] - time.monotonic()))
                if info["epoch"] < state["epoch"]: return
                await ws.send(json.dumps({"type": "played", "utt": utt, "event": "first"}))
                if info["kind"] == "question" and todo and todo[0][2] is not None: asyncio.create_task(answer(todo[0][2]))
                while not info["said"] or time.monotonic() < info["end"]:
                    await asyncio.sleep(.02)
                    if info["epoch"] < state["epoch"]: say(f"   (Sparry cut off after {time.monotonic()-info['at']:.1f}s of speech)"); return
                await ws.send(json.dumps({"type": "played", "utt": utt, "event": "end"}))
                if info["kind"] == "question" and todo and todo[0][2] is None: asyncio.create_task(answer(.4))
                if info["kind"] == "bye": over.set()
            m = asyncio.create_task(mic()); await ws.send(json.dumps({"type": "start"}))
            async def listen():
                async for raw in ws:
                    now = time.monotonic()
                    if isinstance(raw, bytes):
                        utt, ep = struct.unpack("<II", raw[:8]); i = utts[utt]
                        if ep < state["epoch"]: continue
                        if i["at"] is None: i["at"] = max(now, clock["free"]); i["end"] = i["at"]; asyncio.create_task(play(utt, i))
                        i["end"] = max(i["end"], now) + (len(raw) - 8) / 48000; clock["free"] = i["end"]; continue
                    j = json.loads(raw); k = j["type"]
                    if k == "say":
                        i = utts.setdefault(j["utt"], {"at": None, "end": 0, "said": False, "kind": j["kind"], "epoch": j["epoch"]}); i["text"] = j["text"]
                    elif k == "said": utts[j["utt"]]["said"] = True; say(f"SPARRY [{utts[j['utt']]['kind']}]:", utts[j["utt"]]["text"])
                    elif k == "stop": state["epoch"] = j["epoch"]; clock["free"] = 0
                    elif k == "answer": say("  heard:", j["text"])
                    elif k == "ask_sureness":
                        s = todo[0][1] if todo else None
                        async def rate(s=s):
                            await asyncio.sleep(1.6)
                            if isinstance(s, int): await ws.send(json.dumps({"type": "sureness", "value": s}))
                            elif s: speech.extend(clips[s])
                        asyncio.create_task(rate())
                        if todo: todo.pop(0)
                    elif k == "sureness": say("  sureness:", j["value"])
                    elif k == "latency": lat.append((j["name"], j["ms"])); say(f"  latency {j['name']}: {j['ms']} ms")
                    elif k == "reopen": say("  !! answer reopened")
                    elif k == "ears" and j["status"] != "ready": say("  ears:", j["status"])
                    elif k == "finished": say("finished")
                    if k == "answer" and todo and todo[0][1] is None: todo.pop(0)
            l = asyncio.create_task(listen())
            try: await asyncio.wait_for(over.wait(), 100)
            except asyncio.TimeoutError: say("TIMEOUT")
            m.cancel(); l.cancel()
        print("LATENCY", json.dumps(lat))
        if MODE == "assessment": print("student sees:", (await c.get(f"/api/sessions/{sid}/result")).json()); await asyncio.sleep(6)
        rep = (await c.get(f"/api/lecturer/sessions/{sid}" if MODE == "assessment" else f"/api/sessions/{sid}/result")).json()["report"]
        for x in rep["concepts"]:
            print(x["name"], "|", x["level"], "| rechecked", rep["rechecked"])
            for i in x["ideas"]: print("  ", i["id"], i["first"], "->", i["final"], "| second:", i["second"], "| points", i["suggested"], "/", i["points"], "|", i["quote"])
asyncio.run(main())
