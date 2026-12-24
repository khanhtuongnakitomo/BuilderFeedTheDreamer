import numpy as np
import pytest

from server.brain import clean_map
from server.turns import FAST, PATIENT, SpeechDetector, parse_sureness, quick_intent, real_words, wait_ms


@pytest.mark.parametrize("text,want", [
    ("Dạ em không biết ạ", "dont_know"), ("em chịu", "dont_know"), ("Nhắc lại câu hỏi giúp em", "repeat"),
    ("Em chưa nghe rõ ạ", "repeat"), ("chờ em xíu", "need_time"), ("Nó phải duyệt hết danh sách", None),
    ("Em không biết chắc nhưng em nghĩ danh sách phải duyệt qua hết từng phần tử một", None),
])
def test_quick_intent(text, want):
    assert quick_intent(text) == want


@pytest.mark.parametrize("text,want", [
    ("ba", 3), ("Dạ khoảng bốn ạ", 4), ("5", 5), ("ba trên năm", 3), ("năm trên năm", 5), ("em không chắc lắm", 2),
    ("rất chắc", 5), ("hai ba gì đó", None), ("vì nó phải duyệt qua ba phần tử lần lượt từ đầu", None), ("dạ", None),
])
def test_sureness_by_voice(text, want):
    assert parse_sureness(text) == want


def test_waits_longer_when_the_sentence_is_unfinished():
    assert wait_ms("Em dùng danh sách là vì") == PATIENT
    assert wait_ms("Em dùng danh sách để lưu các số.") == FAST
    assert wait_ms("Dữ liệu nhiều thì nó rất chậm mà.") == FAST  # "ạ" misheard as "mà"
    assert wait_ms("Dữ liệu nhiều mà") == wait_ms("Em dùng danh sách là vì.") == PATIENT
    assert FAST < wait_ms("nó duyệt hết") < PATIENT
    assert wait_ms("Em dùng danh sách để lưu các số.", patient=True) > FAST


def test_backchannel_and_echo_do_not_count_as_speech():
    assert real_words("dạ vâng ạ") == []
    assert real_words("em chắc mấy phần", echo="Em chắc mấy phần, từ một đến năm?") == []
    assert len(real_words("khoan đã em nói thêm", echo="Em chắc mấy phần?")) >= 2


def test_detector_hears_speech_and_ignores_silence_and_clicks():
    rng = np.random.default_rng(0)
    quiet = lambda ms: (rng.normal(0, 40, 16 * ms)).astype(np.int16).tobytes()
    loud = lambda ms: (rng.normal(0, 3000, 16 * ms)).astype(np.int16).tobytes()
    d, t = SpeechDetector(), 100.0
    for _ in range(20):
        t += 0.05; assert not d.feed(quiet(50), t)
    t += 0.05; assert not d.feed(loud(20) + quiet(30), t)
    for _ in range(10):
        t += 0.05; heard = d.feed(loud(50), t)
    assert heard and abs(d.last_speech - t) < 0.03
    for _ in range(10):
        t += 0.05; heard = d.feed(quiet(50), t)
    assert not heard


def test_a_label_without_evidence_becomes_unsure():
    raw = {"intent": "answer", "ideas": [
        {"id": "a", "label": "correct", "start": 0, "end": 2}, {"id": "b", "label": "correct", "start": 50, "end": 60},
        {"id": "ghost", "label": "correct", "start": 0, "end": 1}]}
    m = clean_map(raw, ["a", "b", "c"], "nó duyệt từng phần tử")
    assert m["labels"] == {"a": "correct", "b": "unsure", "c": "unsure"}
    assert m["quotes"] == {"a": "nó duyệt từng"}
