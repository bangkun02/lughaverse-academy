"""Uji logika mini-game baru dan bank kosakata."""

import random

from lughaverse import bank, minigame
from lughaverse.arabic import normalize
from lughaverse.content import load_world, load_worlds

WORLDS = {w["id"]: load_world(w["id"]) for w in load_worlds()}


def test_bank_loaded_completely():
    rows = bank.load_bank()
    assert len(rows) == 2100
    assert {r["jenis"] for r in rows} == {"kosakata", "kalimat"}
    assert {r["world"] for r in rows} == {1, 2, 3, 4, 5, 6}


def test_words_pool_only_open_worlds_and_no_duplicates():
    pool1 = bank.words_pool(WORLDS, [1])
    assert {w["world_id"] for w in pool1} == {1}
    keys = [(normalize(w["ar"]), w["id"].lower()) for w in pool1]
    assert len(keys) == len(set(keys))              # tidak ada entri dengan tulisan + arti sama
    assert len(pool1) > 150                          # materi buku + bank
    assert len(bank.words_pool(WORLDS, [1, 2])) > len(pool1)


def test_sentences_have_at_least_three_words():
    for wid in range(1, 7):
        pool = bank.sentences_pool(WORLDS, [wid])
        assert len(pool) >= 15, wid
        assert all(3 <= len(s["ar"].split()) <= 8 for s in pool)


def _no_conflicts(items):
    for i, a in enumerate(items):
        for b in items[i + 1:]:
            assert not minigame.similar_meaning(a["id"], b["id"])
            assert a["id"].lower() != b["id"].lower()
            assert normalize(a["ar"]) != normalize(b["ar"])


def test_connect_and_memory_rounds_have_unambiguous_pairs():
    pool = bank.words_pool(WORLDS, list(WORLDS))
    for seed in range(20):
        rnd = minigame.connect_round(pool, random.Random(seed))
        assert len(rnd["pairs"]) == 5 and sorted(rnd["right"]) == list(range(5))
        _no_conflicts(rnd["pairs"])
        cards = minigame.memory_round(pool, random.Random(seed))
        assert len(cards) == 12
        assert sorted(c["pair"] for c in cards) == sorted(list(range(6)) * 2)


def test_sentence_round_is_a_permutation():
    pool = bank.sentences_pool(WORLDS, [1])
    for item in minigame.sentence_round(pool, random.Random(1)):
        assert sorted(item["kata"]) == sorted(item["ar"].split())
        assert item["kata"] != item["ar"].split()


def test_typing_accepts_answer_without_harakat():
    pool = bank.words_pool(WORLDS, [1])
    items = minigame.typing_round(pool, random.Random(2))
    assert len(items) == 5
    for it in items:
        assert it["ar"] in it["diterima"]
        bare = "".join(ch for ch in it["ar"] if not ("ً" <= ch <= "ٟ" or ch == "ٰ"))
        assert minigame.check_typed(bare, it["diterima"])
        assert not minigame.check_typed("", it["diterima"])
        assert not minigame.check_typed("كتب سيارة", it["diterima"])


def test_listening_questions_have_one_correct_unique_answer():
    pool = bank.words_pool(WORLDS, list(WORLDS))
    meanings: dict[str, set] = {}
    for w in pool:                                   # satu kata Arab bisa punya >1 arti (buku & bank)
        meanings.setdefault(w["ar"], set()).add(w["id"])
    for seed in range(10):
        for q in minigame.listening_round(pool, random.Random(seed)):
            assert len(q["pilihan"]) == 4 and len(set(q["pilihan"])) == 4
            assert q["pilihan"][q["jawaban"]] in meanings[q["soal"]]
            assert sum(p in meanings[q["soal"]] for p in q["pilihan"]) == 1
            others = [p for i, p in enumerate(q["pilihan"]) if i != q["jawaban"]]
            assert not any(minigame.similar_meaning(q["pilihan"][q["jawaban"]], o) for o in others)
