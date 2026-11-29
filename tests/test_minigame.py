from datetime import date

from lughaverse import minigame
from lughaverse.content import load_world

WORLDS = {1: load_world(1)}
DAY = date(2026, 11, 29)


def test_vocab_pool_only_from_open_worlds_without_duplicates():
    pool = minigame.vocab_pool(WORLDS, [1])
    assert len(pool) == 20
    assert len({w["ar"] for w in pool}) == 20
    assert minigame.vocab_pool(WORLDS, []) == []


def test_daily_questions_are_stable_per_student_and_day():
    pool = minigame.vocab_pool(WORLDS, [1])
    a = minigame.daily_questions(pool, "siswa-1", DAY)
    assert a == minigame.daily_questions(pool, "siswa-1", DAY)
    assert a != minigame.daily_questions(pool, "siswa-1", date(2026, 11, 30))
    assert a != minigame.daily_questions(pool, "siswa-2", DAY)


def test_questions_have_one_correct_unique_answer():
    pool = minigame.vocab_pool(WORLDS, [1])
    by_ar = {w["ar"]: w["id"] for w in pool}
    by_id = {w["id"]: w["ar"] for w in pool}
    qs = minigame.daily_questions(pool, "siswa-1", DAY)
    assert len(qs) == 10
    assert {q["jenis"] for q in qs} == {"ar_id", "id_ar"}
    for q in qs:
        assert len(q["pilihan"]) == 4 and len(set(q["pilihan"])) == 4
        correct = q["pilihan"][q["jawaban"]]
        if q["jenis"] == "ar_id":
            assert by_ar[q["soal"]] == correct
        else:
            assert by_id[q["soal"]] == correct


def test_too_small_pool_gives_no_questions():
    pool = minigame.vocab_pool(WORLDS, [1])[:3]
    assert minigame.daily_questions(pool, "s", DAY) == []


def test_words_of_the_day_same_for_everyone():
    pool = minigame.vocab_pool(WORLDS, [1])
    assert minigame.words_of_the_day(pool, DAY) == minigame.words_of_the_day(pool, DAY)
    assert len(minigame.words_of_the_day(pool, DAY)) == 3
