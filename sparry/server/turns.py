"""Turn-taking: who is speaking, and has the student finished? Pure logic, no network."""
import re

import numpy as np

# Vietnamese words that signal the sentence is still going.
UNFINISHED = set("vì thì là và ờ ừm nếu của để với hoặc như bởi rằng nhưng".split())
# These also end real sentences, or are what "ạ" gets misheard as, so a full stop overrules them.
MAYBE_UNFINISHED = set("mà nên ơ kiểu khi một các những cho hay do tại từ trong cái còn".split())
BACKCHANNEL = set("dạ ừ vâng ờ à ừm um uh hm ok okay ạ rồi ơ ớ ha".split())
NUMBERS = {"1": 1, "một": 1, "2": 2, "hai": 2, "3": 3, "ba": 3, "4": 4, "bốn": 4, "tư": 4, "5": 5, "năm": 5}

FAST, NORMAL, PATIENT = 650, 1300, 3500  # ms of silence needed to close a turn


def words(text: str) -> list[str]:
    return re.findall(r"[^\W_]+", text.lower())


def real_words(text: str, echo: str = "") -> list[str]:
    """Words that count as speech: no "dạ/ừ/vâng", and not Sparry's own voice leaking into the mic."""
    heard = words(text)
    if echo and heard:
        spoken = set(words(echo))
        if sum(w in spoken for w in heard) / len(heard) >= 0.75:
            return []
    return [w for w in heard if w not in BACKCHANNEL]


def wait_ms(text: str, patient: bool = False) -> int:
    """How long to wait in silence before treating the answer as finished."""
    ws = words(text)
    if not ws:
        return PATIENT
    if quick_intent(text):
        return FAST
    stopped = text.rstrip().endswith((".", "?", "!")) and not text.rstrip().endswith("...")
    if ws[-1] in UNFINISHED or text.rstrip().endswith((",", "...", "…")) or (ws[-1] in MAYBE_UNFINISHED and not stopped):
        return PATIENT
    done = stopped or ws[-1] == "ạ"
    base = FAST if done and len(ws) >= 5 else NORMAL
    return base + (500 if patient else 0)


_DONT = re.compile(r"(không|chưa|ko) (biết|nhớ|rõ câu trả lời|trả lời được)|em chịu|bỏ qua")
_REPEAT = re.compile(r"(nhắc|lặp|đọc) lại|nói lại câu|(chưa|không) nghe (rõ|được|kịp)")
_TIME = re.compile(r"thêm (thời gian|chút|xíu)|(chờ|đợi) (em|xíu|chút|một)|để em (nghĩ|suy nghĩ|xem)")


def quick_intent(text: str) -> str | None:
    """Short requests handled instantly, without an LLM."""
    ws = words(text)
    if not ws or len(ws) > 10:
        return None
    joined = " ".join(ws)
    if _REPEAT.search(joined):
        return "repeat"
    if _TIME.search(joined):
        return "need_time"
    if _DONT.search(joined):
        return "dont_know"
    return None


def parse_sureness(text: str) -> int | None:
    ws = [w for w in words(text) if w not in BACKCHANNEL]
    if not ws or len(ws) > 7:
        return None
    joined = " ".join(ws)
    joined = re.sub(r"(trên|phần) (năm|5)$", "", joined).strip()
    nums = {NUMBERS[w] for w in joined.split() if w in NUMBERS}
    if len(nums) == 1:
        return nums.pop()
    if re.search(r"(không|chưa) (chắc|tự tin)", joined):
        return 2
    if re.search(r"(rất|hoàn toàn) (chắc|tự tin)|chắc chắn", joined):
        return 5
    if re.search(r"(khá|cũng) (chắc|tự tin)", joined):
        return 4
    return None


class SpeechDetector:
    """Adaptive loudness detector over 16 kHz PCM16. Transcripts confirm that it was really speech."""

    FRAME = 320  # 20 ms

    def __init__(self) -> None:
        self.floor = 150.0
        self.run = 0
        self.last_speech = 0.0   # when the student was last heard
        self.onset = 0.0         # when the current stretch of speech began

    def feed(self, pcm: bytes, now: float) -> bool:
        a = np.frombuffer(pcm[: len(pcm) // 2 * 2], np.int16).astype(np.float32)
        n = max(1, len(a) // self.FRAME)
        for i in range(n):
            part = a[i * self.FRAME : (i + 1) * self.FRAME]
            if not len(part):
                continue
            rms = float(np.sqrt(np.mean(part * part)))
            at = now - (n - 1 - i) * 0.02
            if rms > max(350.0, self.floor * 3):
                self.run += 1
                if self.run >= 3:  # 60 ms, so a click does not count
                    if at - self.last_speech > 0.4:
                        self.onset = at
                    self.last_speech = at
                self.floor = min(self.floor * 1.002, 1200.0)
            else:
                self.run = 0
                self.floor = 0.95 * self.floor + 0.05 * max(rms, 20.0)
        return now - self.last_speech < 0.12
