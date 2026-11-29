"""Mini-game harian "Tantangan Kosakata".

- Bank kata diambil dari materi mufradat di World yang sudah terbuka untuk siswa.
- Setiap siswa mendapat 10 soal per hari. Soalnya sama sepanjang hari (diacak dengan benih
  id siswa + tanggal), dan berganti keesokan harinya.
- Dua jenis soal: Arab → arti Indonesia, dan Indonesia → kata Arab.
- XP: 5 per jawaban benar, maksimal 50 XP per hari (lihat gamification.minigame_xp).
"""

import random
import re
from datetime import date

QUESTIONS_PER_DAY = 10
WORDS_OF_THE_DAY = 3
OPTIONS = 4


def vocab_pool(worlds: dict[int, dict], open_world_ids: list[int]) -> list[dict]:
    """Semua kosakata dari World yang terbuka: [{ar, id, world_id}], tanpa duplikat."""
    pool, seen = [], set()
    for wid in open_world_ids:
        for m in (worlds.get(wid) or {}).get("materi", []):
            if m.get("jenis") != "mufradat":
                continue
            for k in m.get("kata", []):
                if k["ar"] not in seen:
                    seen.add(k["ar"])
                    pool.append({"ar": k["ar"], "id": k["id"], "world_id": wid})
    return pool


def _meaning_base(meaning: str) -> str:
    """Inti arti tanpa keterangan: 'paman (saudara ayah)' → 'paman', 'saya - namaku' → 'saya'."""
    return re.split(r"[(\-–]", meaning)[0].strip().lower()


def similar_meaning(a: str, b: str) -> bool:
    """True jika dua arti terlalu mirip untuk dijadikan pengecoh satu sama lain,
    misalnya 'guru (lk)' dan 'guru', atau 'taman' dan 'taman yang indah'."""
    ka, kb = _meaning_base(a), _meaning_base(b)
    return ka == kb or ka.startswith(kb + " ") or kb.startswith(ka + " ")


def words_of_the_day(pool: list[dict], day: date, k: int = WORDS_OF_THE_DAY) -> list[dict]:
    """Kosakata hari ini: sama untuk semua siswa pada tanggal yang sama."""
    if not pool:
        return []
    rng = random.Random(f"kata-{day.isoformat()}")
    return rng.sample(pool, min(k, len(pool)))


def daily_questions(pool: list[dict], student_id: str, day: date,
                    n: int = QUESTIONS_PER_DAY) -> list[dict]:
    """Soal harian untuk satu siswa. Setiap soal: {jenis, soal, pilihan, jawaban}.

    jenis 'ar_id': soal kata Arab, pilihan arti Indonesia.
    jenis 'id_ar': soal arti Indonesia, pilihan kata Arab.
    """
    if len(pool) < OPTIONS:
        return []
    rng = random.Random(f"{student_id}-{day.isoformat()}")
    targets = rng.sample(pool, min(n, len(pool)))
    questions = []
    for i, word in enumerate(targets):
        kind = "ar_id" if i % 2 == 0 else "id_ar"
        field = "id" if kind == "ar_id" else "ar"
        # pengecoh: kata lain yang artinya juga berbeda, supaya tidak ada dua jawaban benar
        distractors = [w for w in pool if w is not word and w["ar"] != word["ar"]
                       and not similar_meaning(w["id"], word["id"])]
        if len(distractors) < OPTIONS - 1:
            continue
        options = [w[field] for w in rng.sample(distractors, OPTIONS - 1)] + [word[field]]
        rng.shuffle(options)
        questions.append({
            "jenis": kind,
            "soal": word["ar"] if kind == "ar_id" else word["id"],
            "pilihan": options,
            "jawaban": options.index(word[field]),
        })
    return questions
