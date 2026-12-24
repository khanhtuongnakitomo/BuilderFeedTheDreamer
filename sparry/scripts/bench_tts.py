"""AssemblyAI Vietnamese speech: time to first audio. Saves clips for the speech-to-text test."""
import asyncio, time, wave
from pathlib import Path
import httpx

ROOT = Path(__file__).parents[1]
ENV = dict(l.split("=", 1) for l in (ROOT.parent / ".env").read_text("utf-8-sig").splitlines() if "=" in l)
KEY = ENV["ASSEMBLY_KEY"].strip().strip("\"'")
OUT = ROOT / "data" / "probe"; OUT.mkdir(parents=True, exist_ok=True)
LINES = {
    "ack": "Cảm ơn em, mình đã ghi nhận ý của em.",
    "sure": "Em chắc mấy phần, từ một đến năm?",
    "ans1": "Dạ em dùng ArrayList để lưu các số, nó phải duyệt qua hết từng phần tử nên chắc là chậm hơn ạ.",
    "ans2": "Dạ overriding là lớp con viết lại method của lớp cha, còn overloading là cùng tên nhưng khác tham số.",
    "ans3": "Em nghĩ polymorphism là khi biến kiểu Animal nhưng lúc chạy nó gọi hàm speak của class Dog.",
}
async def main():
    async with httpx.AsyncClient(base_url="https://tts.us.assemblyai.com", timeout=30) as c:
        for auth in (KEY, f"Bearer {KEY}"):
            c.headers["Authorization"] = auth
            r = await c.post("/v1/speech", json={"text": "Xin chào.", "language": "vietnamese"})
            print("auth style", "raw" if auth == KEY else "bearer", r.status_code, "" if r.status_code == 200 else r.text[:200])
            if r.status_code == 200: break
        for name, text in LINES.items():
            t = time.perf_counter(); first = None; buf = b""
            async with c.stream("POST", "/v1/speech", json={"text": text, "language": "vietnamese", "sample_rate": 24000}) as r:
                if r.status_code != 200: print(name, r.status_code, (await r.aread())[:200]); continue
                async for ch in r.aiter_bytes():
                    if first is None: first = (time.perf_counter() - t) * 1000
                    buf += ch
                hdr = {k: v for k, v in r.headers.items() if k.startswith("x-tts")}
            total = (time.perf_counter() - t) * 1000
            with wave.open(str(OUT / f"{name}.wav"), "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(24000); w.writeframes(buf[:len(buf)//2*2])
            print(f"{name:5} first audio {first:5.0f} ms  total {total:5.0f} ms  speech {len(buf)/48000:4.1f} s", hdr if name == "ack" else "")
asyncio.run(main())
