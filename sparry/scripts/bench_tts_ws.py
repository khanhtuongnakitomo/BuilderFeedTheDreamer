"""AssemblyAI speech over one warm WebSocket: first audio per request, and Cancel."""
import asyncio, base64, json, time
from pathlib import Path
from urllib.parse import urlencode
import websockets
ENV = dict(l.split("=", 1) for l in (Path(__file__).parents[2] / ".env").read_text("utf-8-sig").splitlines() if "=" in l)
KEY = ENV["ASSEMBLY_KEY"].strip().strip("\"'")
async def main():
    q = {"language": "vietnamese", "voice_id": "aai-tuan", "sample_rate": 24000, "encoding": "pcm_s16le", "word_boundaries": "false"}
    async with websockets.connect("wss://tts.us.assemblyai.com/v1/ws?" + urlencode(q), additional_headers={"Authorization": KEY}) as ws:
        print(str(json.loads(await ws.recv()))[:700])
        for text in ["Em nhìn lại dòng bốn nhé.", "Mỗi lần kiểm tra, nó phải duyệt qua bao nhiêu phần tử?", "Đúng rồi, em đã thấy là danh sách phải duyệt hết."]:
            t = time.perf_counter(); first = None; n = 0
            await ws.send(json.dumps({"type": "Generate", "text": text})); await ws.send(json.dumps({"type": "Flush"}))
            while True:
                j = json.loads(await asyncio.wait_for(ws.recv(), 10))
                if j["type"] == "Audio":
                    first = first or (time.perf_counter() - t) * 1000; n += len(base64.b64decode(j["audio"]))
                elif j["type"] == "FlushDone": break
                else: print(str(j)[:300]); break
            print(f"first audio {first or -1:.0f} ms, {n/48000:.1f} s speech, done {(time.perf_counter()-t)*1000:.0f} ms")
        await ws.send(json.dumps({"type": "Generate", "text": "Đây là một câu dài để thử ngắt giữa chừng, nó sẽ còn tiếp tục thêm một lúc nữa."})); await ws.send(json.dumps({"type": "Flush"}))
        await ws.recv(); t = time.perf_counter(); await ws.send(json.dumps({"type": "Cancel"}))
        while True:
            j = json.loads(await asyncio.wait_for(ws.recv(), 10))
            if j["type"] != "Audio": print("cancel ->", j["type"], f"{(time.perf_counter()-t)*1000:.0f} ms"); break
asyncio.run(main())
