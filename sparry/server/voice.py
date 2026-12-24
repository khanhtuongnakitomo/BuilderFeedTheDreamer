"""AssemblyAI: live speech-to-text (ears) and streaming text-to-speech (mouth)."""
import asyncio
import hashlib
import json
import logging
from collections.abc import AsyncIterator, Callable
from urllib.parse import urlencode

import httpx
import websockets

from . import config
from .content import KEYTERMS

log = logging.getLogger("sparry.voice")
RATE_OUT = 24000


class Mouth:
    """Speaks Vietnamese. Every finished clip is saved, so repeated lines start instantly."""

    def __init__(self) -> None:
        self.dir = config.DATA / "clips"
        self.dir.mkdir(parents=True, exist_ok=True)
        self.http = httpx.AsyncClient(
            base_url="https://tts.us.assemblyai.com", headers={"Authorization": config.ASSEMBLY_KEY},
            timeout=httpx.Timeout(20, connect=5), limits=httpx.Limits(max_keepalive_connections=6, keepalive_expiry=120))
        self.gate = asyncio.Semaphore(3)

    def _path(self, text: str):
        kind = "mock" if config.MOCK else config.VOICE
        return self.dir / (hashlib.sha256(f"{kind}|{RATE_OUT}|{text}".encode()).hexdigest()[:24] + ".pcm")

    def ready(self, text: str) -> bool:
        return self._path(text).exists()

    async def speak(self, text: str) -> AsyncIterator[bytes]:
        path = self._path(text)
        if path.exists():
            data = path.read_bytes()
            for i in range(0, len(data), 9600):  # 200 ms pieces
                yield data[i : i + 9600]
            return
        if config.MOCK:
            data = bytes(2 * int(RATE_OUT * min(3.0, 0.06 * len(text.split()))))
            path.write_bytes(data)
            yield data
            return
        whole, rest = bytearray(), b""
        async with self.http.stream("POST", "/v1/speech", json={
            "text": text, "language": "vietnamese", "voice_id": config.VOICE, "sample_rate": RATE_OUT}) as r:
            if r.status_code != 200:
                await r.aread()
                raise RuntimeError(f"speech failed: HTTP {r.status_code}")
            async for chunk in r.aiter_bytes():
                chunk = rest + chunk
                cut = len(chunk) // 2 * 2
                chunk, rest = chunk[:cut], chunk[cut:]
                if chunk:
                    whole += chunk
                    yield chunk
        if whole:
            tmp = path.with_suffix(f".{id(whole)}.tmp")
            tmp.write_bytes(whole)
            tmp.replace(path)

    async def prepare(self, texts: list[str]) -> None:
        """Record lines before they are needed. Failures are fine: they are spoken live later."""
        async def one(text: str) -> None:
            if self.ready(text):
                return
            async with self.gate:
                try:
                    async for _ in self.speak(text):
                        pass
                except Exception as e:
                    log.warning("could not prepare a clip: %s", type(e).__name__)
        await asyncio.gather(*(one(t) for t in dict.fromkeys(texts)))


class Ears:
    """One live transcription stream per interview. Reconnects by itself if the line drops."""

    def __init__(self, on_turn: Callable[[int, str, bool], None], on_status: Callable[[str], None]) -> None:
        self.on_turn, self.on_status = on_turn, on_status
        self.queue: asyncio.Queue[bytes | str] = asyncio.Queue(maxsize=200)
        self.base = 0      # keeps turn numbers rising across reconnects
        self.top = -1
        self.task: asyncio.Task | None = None

    def start(self) -> None:
        if self.task is None and not config.MOCK:
            self.task = asyncio.create_task(self._run())

    def feed(self, pcm: bytes) -> None:
        if self.task and not self.queue.full():
            self.queue.put_nowait(pcm)

    def end_turn(self) -> None:
        if self.task and not self.queue.full():
            self.queue.put_nowait(json.dumps({"type": "ForceEndpoint"}))

    async def close(self) -> None:
        if self.task:
            self.task.cancel()
            await asyncio.gather(self.task, return_exceptions=True)
            self.task = None

    async def _run(self) -> None:
        query = urlencode({
            "sample_rate": 16000, "encoding": "pcm_s16le", "format_turns": "true", "mode": "balanced",
            "speech_model": config.STT_MODEL, "language_codes": json.dumps(["vi", "en"]), "keyterms_prompt": json.dumps(KEYTERMS)})
        for attempt in range(8):
            try:
                async with websockets.connect("wss://streaming.assemblyai.com/v3/ws?" + query, open_timeout=6,
                                              additional_headers={"Authorization": config.ASSEMBLY_KEY}) as ws:
                    first = json.loads(await asyncio.wait_for(ws.recv(), 6))
                    if first.get("type") != "Begin":
                        raise ConnectionError(first.get("error", "no session"))
                    self.on_status("ready")
                    self.base = self.top + 1
                    sender = asyncio.create_task(self._send(ws))
                    try:
                        async for raw in ws:
                            m = json.loads(raw)
                            if m["type"] == "Turn":
                                order = self.base + m["turn_order"]
                                self.top = max(self.top, order)
                                self.on_turn(order, m["transcript"], m["end_of_turn"])
                            elif m["type"] == "Error":
                                raise ConnectionError(m.get("error", ""))
                    finally:
                        sender.cancel()
                        try:  # free the account's session slot straight away
                            await asyncio.shield(ws.send(json.dumps({"type": "Terminate"})))
                        except Exception:
                            pass
            except asyncio.CancelledError:
                raise
            except Exception as e:
                busy = "concurrent" in str(e).lower()
                log.warning("speech-to-text dropped (%s), attempt %d", "too many sessions" if busy else type(e).__name__, attempt + 1)
                self.on_status("busy" if busy else "down")
                await asyncio.sleep(min(8, 1.5 * (attempt + 1)) if busy else min(4, 0.5 * (attempt + 1)))
        self.on_status("failed")

    async def _send(self, ws) -> None:
        while True:
            await ws.send(await self.queue.get())
