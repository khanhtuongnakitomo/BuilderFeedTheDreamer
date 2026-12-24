"""AssemblyAI live Vietnamese+Java transcription in real time: words, partial lag, end-of-turn lag."""
import asyncio, json, time, wave
from pathlib import Path
from urllib.parse import urlencode
import numpy as np, websockets

ROOT = Path(__file__).parents[1]
ENV = dict(l.split("=", 1) for l in (ROOT.parent / ".env").read_text("utf-8-sig").splitlines() if "=" in l)
KEY = ENV["ASSEMBLY_KEY"].strip().strip("\"'")
TERMS = ["ArrayList", "HashSet", "overriding", "overloading", "polymorphism", "method", "class", "interface", "inheritance", "encapsulation", "Animal", "Dog", "speak"]
CONFIGS = {
    "agent-balanced": {"speech_model": "assemblyai-stt-3-7-realtime-agent", "mode": "balanced"},
    "agent-minlat": {"speech_model": "assemblyai-stt-3-7-realtime-agent", "mode": "min_latency"},
}
def load(name):
    with wave.open(str(ROOT / "data/probe" / f"{name}.wav")) as w: a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32)
    n = int(len(a) * 16000 / 24000); a = np.interp(np.arange(n) * 1.5, np.arange(len(a)), a)
    loud = np.where(np.abs(a) > 500)[0]; return a[: loud[-1] + 1].astype(np.int16)

async def run(cfg, params, clip):
    q = {"sample_rate": 16000, "encoding": "pcm_s16le", "format_turns": "true", "language_codes": json.dumps(["vi", "en"]), "keyterms_prompt": json.dumps(TERMS), **params}
    pcm = load(clip); dur = len(pcm) / 16000; log = []
    try:
        async with websockets.connect("wss://streaming.assemblyai.com/v3/ws?" + urlencode(q), additional_headers={"Authorization": KEY}) as ws:
            t0 = None
            async def recv():
                async for m in ws:
                    j = json.loads(m)
                    if j["type"] == "Turn": log.append((time.perf_counter() - t0, j["end_of_turn"], j["transcript"]))
                    elif j["type"] in ("Error", "Warning"): log.append((0, False, str(j)[:250]))
                    if j["type"] == "Termination": return
            data = np.concatenate([pcm, np.zeros(16000 * 3, np.int16)]).tobytes(); step = 1600  # 50 ms
            first = json.loads(await ws.recv())
            if first["type"] != "Begin": return f"{cfg}/{clip}: {first}"
            t0 = time.perf_counter(); r = asyncio.create_task(recv())
            for i in range(0, len(data), step):
                await ws.send(data[i:i + step]); await asyncio.sleep(max(0, t0 + (i / step + 1) * .05 - time.perf_counter()))
            await ws.send(json.dumps({"type": "Terminate"}))
            try: await asyncio.wait_for(r, 5)
            except asyncio.TimeoutError: pass
    except Exception as e: return f"{cfg}/{clip}: {type(e).__name__} {str(e)[:250]}"
    part = [x for x in log if not x[1]]; fin = [x for x in log if x[1]]
    full = " ".join(x[2] for x in fin)
    lastchg = next((t for t, e, s in part if s == part[-1][2]), None) if part else None
    return (f"{cfg}/{clip} speech {dur:.1f}s | {len(part)} partials, first at {part[0][0]:.2f}s, last words {((lastchg or 0)-dur)*1000:+.0f} ms | end-of-turn "
            + ", ".join(f"{(t-dur)*1000:+.0f} ms" for t, _, _ in fin) + f"\n    {full}") if part else f"{cfg}/{clip}: {log}"
async def main():
    # One at a time: the account caps simultaneous live sessions.
    for c, k in (("agent-balanced", "ans1"), ("agent-balanced", "ans2"), ("agent-minlat", "ans1"), ("agent-minlat", "ans3")): print(await run(c, CONFIGS[c], k), flush=True)
asyncio.run(main())
