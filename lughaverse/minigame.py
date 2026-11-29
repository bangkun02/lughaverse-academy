"""Logika mini-game (fungsi murni, mudah diuji).

- Tantangan Kosakata harian: 10 soal per hari, sama sepanjang hari per siswa.
- Arabic Connect (cocokkan kata–arti), Kartu Memori, Susun Kalimat, Ketik Arab, dan Mendengar.
- Kosakata hanya dari World yang sudah terbuka untuk siswa (materi buku + bank kosakata).
- XP: 5 per jawaban benar, maksimal 50 XP per hari untuk semua mini-game (gamification.minigame_xp).
"""

import random
import re
from datetime import date

from lughaverse.arabic import normalize, same_text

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
        q = choice_question(word, pool, rng, kind)
        if q:
            questions.append(q)
    return questions


# ---------------------------------------------------------------- bantuan bersama

def _compatible(a: dict, b: dict) -> bool:
    """Dua kata boleh muncul bersama dalam satu soal/ronde: kata Arab dan artinya berbeda jelas."""
    return (normalize(a["ar"]) != normalize(b["ar"]) and a["id"].strip().lower() != b["id"].strip().lower()
            and not similar_meaning(a["id"], b["id"]))


def pick_distinct(pool: list[dict], rng: random.Random, n: int, max_words: int = 2,
                  exclude: list[dict] | None = None) -> list[dict]:
    """Pilih n kata yang saling berbeda jelas (tidak ada dua jawaban benar dalam satu ronde)."""
    chosen = list(exclude or [])
    candidates = [w for w in pool if len(w["ar"].split()) <= max_words]
    rng.shuffle(candidates)
    result = []
    for w in candidates:
        if all(_compatible(w, c) for c in chosen):
            chosen.append(w)
            result.append(w)
            if len(result) == n:
                break
    return result


def choice_question(word: dict, pool: list[dict], rng: random.Random, kind: str = "ar_id") -> dict | None:
    """Soal pilihan 4 opsi. kind 'ar_id': soal Arab, pilihan arti; 'id_ar': sebaliknya."""
    field = "id" if kind == "ar_id" else "ar"
    distractors = pick_distinct(pool, rng, OPTIONS - 1, max_words=4, exclude=[word])
    if len(distractors) < OPTIONS - 1:
        return None
    options = [w[field] for w in distractors] + [word[field]]
    rng.shuffle(options)
    return {"jenis": kind, "soal": word["ar"] if kind == "ar_id" else word["id"],
            "pilihan": options, "jawaban": options.index(word[field])}


# ---------------------------------------------------------------- permainan

def connect_round(pool: list[dict], rng: random.Random, n: int = 5) -> dict:
    """Arabic Connect: n pasangan kata–arti; kolom arti diacak."""
    pairs = pick_distinct(pool, rng, n)
    right = list(range(len(pairs)))
    rng.shuffle(right)
    return {"pairs": pairs, "right": right}


def memory_round(pool: list[dict], rng: random.Random, n: int = 6) -> list[dict]:
    """Kartu Memori: 2n kartu tertutup (n kartu Arab + n kartu arti), diacak."""
    pairs = pick_distinct(pool, rng, n)
    cards = [c for i, p in enumerate(pairs)
             for c in ({"pair": i, "side": "ar", "text": p["ar"]}, {"pair": i, "side": "id", "text": p["id"]})]
    rng.shuffle(cards)
    return cards


def sentence_round(sentences: list[dict], rng: random.Random, n: int = 5) -> list[dict]:
    """Susun Kalimat: n kalimat dengan urutan kata diacak (diusahakan berbeda dari aslinya)."""
    picked = rng.sample(sentences, min(n, len(sentences)))
    items = []
    for s in picked:
        words = s["ar"].split()
        shuffled = list(words)
        for _ in range(10):
            rng.shuffle(shuffled)
            if shuffled != words:
                break
        items.append({"ar": s["ar"], "id": s["id"], "kata": shuffled})
    return items


def typing_round(pool: list[dict], rng: random.Random, n: int = 5) -> list[dict]:
    """Ketik Arab: n arti Indonesia; jawaban diterima = semua kata Arab di bank dengan arti sama."""
    targets = pick_distinct(pool, rng, n, max_words=1) or pick_distinct(pool, rng, n, max_words=2)
    items = []
    for t in targets:
        accepted = sorted({w["ar"] for w in pool if w["id"].strip().lower() == t["id"].strip().lower()})
        items.append({"id": t["id"], "ar": t["ar"], "diterima": accepted})
    return items


def check_typed(answer: str, accepted: list[str]) -> bool:
    """Harakat tidak wajib; variasi alif/hamzah di awal disamakan (lihat arabic.normalize)."""
    return bool(answer.strip()) and any(same_text(answer, a) for a in accepted)


def listening_round(pool: list[dict], rng: random.Random, n: int = 5) -> list[dict]:
    """Mendengar: n ungkapan Arab (diputar sebagai suara), pilih artinya."""
    targets = pick_distinct(pool, rng, n, max_words=3)
    return [q for q in (choice_question(w, pool, rng, "ar_id") for w in targets) if q]
