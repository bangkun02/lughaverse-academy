"""Bank kosakata & kalimat untuk mini-game (content/bank_kosakata.csv, 2.100 entri).

Sumber: paket "LUGHAVERSE BANK 2100 — ENAM WORLD DAN MINIGAME (PROPOSED)", 28 Nov 2026.
Seluruh entri berstatus usulan (belum ditinjau Tim Materi), sehingga hanya dipakai untuk
mini-game latihan, tidak untuk latihan wajib atau penilaian. Lihat docs/bank-kosakata.md.
"""

import csv
from functools import lru_cache
from pathlib import Path

from lughaverse.arabic import normalize
from lughaverse.content import CONTENT_DIR

BANK_FILE = "bank_kosakata.csv"
_PUNCT = "؟?!.,،؛;:"


@lru_cache
def load_bank(content_dir: Path = CONTENT_DIR) -> tuple[dict, ...]:
    with (content_dir / BANK_FILE).open(encoding="utf-8") as f:
        rows = [dict(r, world=int(r["world"])) for r in csv.DictReader(f)]
    return tuple(rows)


def words_pool(worlds: dict[int, dict], open_world_ids: list[int]) -> list[dict]:
    """Kosakata untuk mini-game: mufradat materi buku + kosakata bank, dari World yang terbuka.

    Entri dianggap ganda jika tulisan Arab (tanpa harakat) DAN artinya sama. Kata yang hanya
    berbeda harakat tetapi beda arti (أَنْتَ / أَنْتِ) tetap disimpan; pemilihan soal memastikan
    keduanya tidak muncul dalam satu ronde."""
    from lughaverse.minigame import vocab_pool
    pool = vocab_pool(worlds, open_world_ids)
    seen = {(normalize(w["ar"]), w["id"].strip().lower()) for w in pool}
    for r in load_bank():
        if r["jenis"] == "kosakata" and r["world"] in open_world_ids:
            key = (normalize(r["arab"]), r["indonesia"].strip().lower())
            if key[0] and key not in seen:
                seen.add(key)
                pool.append({"ar": r["arab"], "id": r["indonesia"], "world_id": r["world"]})
    return pool


def tokens(sentence: str) -> list[str]:
    """Kata-kata dalam kalimat Arab, tanpa tanda baca di ujungnya."""
    return [t.strip(_PUNCT) for t in sentence.split() if t.strip(_PUNCT)]


def sentences_pool(worlds: dict[int, dict], open_world_ids: list[int],
                   min_words: int = 3, max_words: int = 8) -> list[dict]:
    """Kalimat untuk Susun Kalimat: kalimat bank (≥3 kata) + baris hiwār dari materi buku."""
    pool, seen = [], set()

    def add(ar: str, meaning: str, world_id: int) -> None:
        n = len(tokens(ar))
        key = normalize(ar)
        if min_words <= n <= max_words and key not in seen:
            seen.add(key)
            pool.append({"ar": " ".join(tokens(ar)), "id": meaning, "world_id": world_id})

    for r in load_bank():
        if r["jenis"] == "kalimat" and r["world"] in open_world_ids:
            add(r["arab"], r["indonesia"], r["world"])
    # Kalimat dari buku tidak punya terjemahan; petunjuknya menyebut asal kalimat.
    for wid in open_world_ids:
        world = worlds.get(wid) or {}
        for m in world.get("materi", []):
            if m.get("jenis") == "hiwar":
                for b in m.get("baris", []):
                    for part in b["teks"].replace("؟", ".").replace("!", ".").split("."):
                        if "،" not in part:
                            add(part, "Kalimat dari hiwār di materi World ini", wid)
        for act in world.get("latihan", []):
            for part in (act.get("teks") or "").replace("\n", " ").split("."):
                if "،" not in part:
                    add(part, "Kalimat dari bacaan (qirā'ah) World ini", wid)
    return pool
