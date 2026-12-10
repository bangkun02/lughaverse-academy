"""Uji penilaian kalām tanpa memanggil Groq sungguhan."""

import io
import json
import math
import shutil
import struct
import wave
from types import SimpleNamespace

import pytest

from lughaverse import kalam_ai

QUESTION = {
    "id": "q1", "tipe": "rekam_suara", "perintah": "قَدِّمْ نَفْسَكَ",
    "perintah_id": "Perkenalkan dirimu", "konteks_untuk_ai": "Perkenalan diri",
    "kosakata_target": ["اِسْمِي", "أَنَا مِنْ"], "min_kalimat": 6,
}


def make_wav(seconds: float, rate: int = 16000) -> bytes:
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        frames = b"".join(struct.pack("<h", int(8000 * math.sin(i / 10)))
                          for i in range(int(seconds * rate)))
        w.writeframes(frames)
    return buf.getvalue()


class FakeGroq:
    """Meniru klien Groq: mengembalikan transkrip dan JSON penilaian yang sudah ditentukan."""

    def __init__(self, transcript: str, grading: dict | str):
        self.calls = []
        outer = self

        class Transcriptions:
            def create(self, **kw):
                outer.calls.append(("stt", kw))
                return SimpleNamespace(text=transcript)

        class Completions:
            def create(self, **kw):
                outer.calls.append(("chat", kw))
                content = grading if isinstance(grading, str) else json.dumps(grading)
                return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=content))])

        self.audio = SimpleNamespace(transcriptions=Transcriptions())
        self.chat = SimpleNamespace(completions=Completions())


GOOD_GRADING = {
    "skor": {"isi": 4, "kosakata": 3, "tarakib": 3, "kelengkapan": 4},
    "jumlah_kalimat": 6,
    "umpan_balik": "Bagus sekali!",
    "koreksi": [
        {"salah": "انا من باندونج", "benar": "أَنَا مِنْ بَانْدُوْنْج", "penjelasan": "harakat saja"},
        {"salah": "هو طالبة", "benar": "هِيَ طَالِبَةٌ", "penjelasan": "dhamir untuk perempuan"},
    ],
}


def test_rubric_has_four_aspects_with_four_levels():
    rubric = kalam_ai.load_rubric()
    assert [a["id"] for a in rubric["aspek"]] == ["isi", "kosakata", "tarakib", "kelengkapan"]
    for a in rubric["aspek"]:
        assert sorted(a["level"]) == [1, 2, 3, 4]


def test_schema_is_strict():
    schema = kalam_ai.grade_schema(kalam_ai.load_rubric())
    assert schema["additionalProperties"] is False
    assert set(schema["required"]) == set(schema["properties"])
    skor = schema["properties"]["skor"]
    assert set(skor["required"]) == set(skor["properties"])


def test_total_score_clamps_out_of_range_values():
    rubric = kalam_ai.load_rubric()
    assert kalam_ai.total_score({"isi": 4, "kosakata": 4, "tarakib": 4, "kelengkapan": 4}, rubric) == 100
    assert kalam_ai.total_score({"isi": 9, "kosakata": 0, "tarakib": 2, "kelengkapan": 2}, rubric) == 56.25


def test_wav_duration():
    assert kalam_ai.wav_duration(make_wav(2.5)) == pytest.approx(2.5)
    assert kalam_ai.wav_duration(b"bukan audio") is None


@pytest.mark.skipif(shutil.which("ffmpeg") is None, reason="ffmpeg tidak terpasang")
def test_compress_makes_small_ogg():
    raw = make_wav(10)
    data, ext, ctype = kalam_ai.compress(raw)
    assert (ext, ctype) == ("ogg", "audio/ogg")
    assert data[:4] == b"OggS"
    assert len(data) < len(raw) / 5


def test_prompt_wraps_transcript_and_lists_rubric():
    text = kalam_ai._user_prompt("اسمي أحمد", QUESTION, kalam_ai.load_rubric())
    assert "<transkrip_siswa>\nاسمي أحمد\n</transkrip_siswa>" in text
    assert "kelengkapan" in text and "TARGET MINIMAL KALIMAT: 6" in text


def test_assess_full_flow(monkeypatch):
    fake = FakeGroq("اسمي أحمد أنا من باندونج عنواني شارع", GOOD_GRADING)
    monkeypatch.setattr(kalam_ai, "_client", lambda: fake)
    result = kalam_ai.assess(b"audio", "a.ogg", QUESTION)
    assert result.total == 87.5
    assert result.scores["isi"] == 4
    assert result.feedback == "Bagus sekali!"
    # koreksi yang hanya menambah harakat dibuang: transkrip Whisper memang tanpa harakat
    assert [k["salah"] for k in result.corrections] == ["هو طالبة"]
    stt = fake.calls[0][1]
    assert stt["model"] == "whisper-large-v3" and stt["language"] == "ar"
    assert "اِسْمِي" in stt["prompt"]                      # kosakata target membantu pengenalan kata
    chat = fake.calls[1][1]
    assert chat["model"] == "openai/gpt-oss-120b"
    assert chat["response_format"]["json_schema"]["strict"] is True


def test_prompt_forbids_grading_harakat():
    assert "TANPA HARAKAT" in kalam_ai.SYSTEM_PROMPT
    assert "JANGAN PERNAH menilai harakat" in kalam_ai.SYSTEM_PROMPT


def test_assess_rejects_too_short_transcript(monkeypatch):
    fake = FakeGroq("أنا", GOOD_GRADING)
    monkeypatch.setattr(kalam_ai, "_client", lambda: fake)
    with pytest.raises(kalam_ai.KalamError, match="terlalu singkat"):
        kalam_ai.assess(b"audio", "a.ogg", QUESTION)
    assert len(fake.calls) == 1  # tidak lanjut ke penilai


def test_unreadable_ai_answer_gives_friendly_error(monkeypatch):
    monkeypatch.setattr(kalam_ai, "_client", lambda: FakeGroq("x", "bukan json"))
    with pytest.raises(kalam_ai.KalamError, match="tidak bisa dibaca"):
        kalam_ai.grade("اسمي أحمد أنا من", QUESTION)


def test_rate_limit_message():
    import groq
    import httpx
    resp = httpx.Response(429, request=httpx.Request("POST", "https://api.groq.com"))
    err = groq.RateLimitError("limit", response=resp, body=None)
    assert "sibuk" in str(kalam_ai._friendly(err))


def test_grader_retries_when_groq_fails_to_build_json(monkeypatch):
    import groq
    import httpx
    fake = FakeGroq("x", GOOD_GRADING)
    real_create = fake.chat.completions.create
    fails = []

    def flaky(**kw):
        if not fails:
            fails.append(1)
            resp = httpx.Response(400, request=httpx.Request("POST", "https://api.groq.com"))
            raise groq.BadRequestError("json_validate_failed", response=resp, body=None)
        return real_create(**kw)

    fake.chat.completions.create = flaky
    monkeypatch.setattr(kalam_ai, "_client", lambda: fake)
    assert kalam_ai.grade("اسمي أحمد أنا من", QUESTION).total == 87.5


def test_writing_only_corrections_are_dropped():
    keep = kalam_ai.meaningful_corrections([
        {"salah": "اسكن", "benar": "أَسْكُنُ", "penjelasan": "beri harakat"},
        {"salah": "سوديرمان", "benar": "سُدِيْرْمَان", "penjelasan": "Ejaan nama kota"},
        {"salah": "هو طالبة", "benar": "هِيَ طَالِبَةٌ", "penjelasan": "dhamir perempuan"},
    ])
    assert [k["salah"] for k in keep] == ["هو طالبة"]
