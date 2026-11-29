"""Penilaian otomatis soal istimā', qirā'ah, dan kitābah memakai kunci jawaban.

Soal kalām (tipe `rekam_suara`) tidak dinilai di sini, melainkan oleh AI (lihat kalam_ai.py).
"""

from dataclasses import dataclass, field
from typing import Any

from lughaverse.arabic import normalize, same_text

AUTO_TYPES = {"pilihan_ganda", "benar_salah", "isian", "susun_kata", "jodohkan"}


@dataclass
class ActivityResult:
    score: float                                   # 0–100
    correct: int                                   # jumlah soal yang benar penuh
    total: int                                     # jumlah soal yang dinilai
    per_question: dict[str, float] = field(default_factory=dict)  # id soal → 0..1


def _as_list(value: Any) -> list:
    return value if isinstance(value, list) else [value]


def grade_question(question: dict, answer: Any) -> float:
    """Mengembalikan nilai 0..1 untuk satu soal. Jawaban kosong bernilai 0."""
    qtype = question["tipe"]
    key = question["jawaban"]

    if answer is None or answer == "" or answer == [] or answer == {}:
        return 0.0

    if qtype == "pilihan_ganda":
        return 1.0 if answer == key else 0.0

    if qtype == "benar_salah":
        return 1.0 if bool(answer) == bool(key) else 0.0

    if qtype == "isian":
        # kunci boleh berisi beberapa jawaban yang sama-sama benar
        return 1.0 if any(same_text(str(answer), str(k)) for k in _as_list(key)) else 0.0

    if qtype == "susun_kata":
        given = " ".join(answer) if isinstance(answer, list) else str(answer)
        return 1.0 if any(same_text(given, str(k)) for k in _as_list(key)) else 0.0

    if qtype == "jodohkan":
        # kunci: {kiri: kanan}; nilai sebagian sesuai jumlah pasangan yang benar
        if not isinstance(answer, dict):
            return 0.0
        right = sum(
            1 for left, target in key.items()
            if left in answer and normalize(str(answer[left])) == normalize(str(target))
        )
        return right / len(key)

    raise ValueError(f"Tipe soal tidak dikenal untuk penilaian otomatis: {qtype}")


def grade_activity(activity: dict, answers: dict[str, Any]) -> ActivityResult:
    """Menilai semua soal otomatis dalam satu latihan. Skor = rata-rata nilai soal × 100."""
    per_question: dict[str, float] = {}
    for q in activity["soal"]:
        if q["tipe"] in AUTO_TYPES:
            per_question[q["id"]] = grade_question(q, answers.get(q["id"]))

    total = len(per_question)
    if total == 0:
        return ActivityResult(score=0.0, correct=0, total=0)

    score = round(sum(per_question.values()) / total * 100, 2)
    correct = sum(1 for v in per_question.values() if v == 1.0)
    return ActivityResult(score=score, correct=correct, total=total, per_question=per_question)
