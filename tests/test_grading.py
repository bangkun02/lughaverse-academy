import pytest

from lughaverse.grading import grade_activity, grade_question


def test_pilihan_ganda():
    q = {"id": "q1", "tipe": "pilihan_ganda", "pilihan": ["a", "b"], "jawaban": 1}
    assert grade_question(q, 1) == 1.0
    assert grade_question(q, 0) == 0.0


def test_pilihan_ganda_first_option_is_not_treated_as_empty():
    q = {"id": "q1", "tipe": "pilihan_ganda", "pilihan": ["a", "b"], "jawaban": 0}
    assert grade_question(q, 0) == 1.0


def test_benar_salah_false_answer_counts():
    q = {"id": "q1", "tipe": "benar_salah", "jawaban": False}
    assert grade_question(q, False) == 1.0
    assert grade_question(q, True) == 0.0


def test_isian_accepts_any_listed_key_without_harakat():
    q = {"id": "q1", "tipe": "isian", "jawaban": ["اسْمِي", "إسمي"]}
    assert grade_question(q, "اسمي") == 1.0
    assert grade_question(q, "اسمك") == 0.0


def test_susun_kata_list_or_string():
    q = {"id": "q1", "tipe": "susun_kata", "jawaban": "أَنَا مِنْ بَانْدُونْج"}
    assert grade_question(q, ["أنا", "من", "باندونج"]) == 1.0
    assert grade_question(q, ["من", "أنا", "باندونج"]) == 0.0


def test_jodohkan_gives_partial_credit():
    q = {"id": "q1", "tipe": "jodohkan", "jawaban": {"أب": "ayah", "أم": "ibu"}}
    assert grade_question(q, {"أب": "ayah", "أم": "ibu"}) == 1.0
    assert grade_question(q, {"أب": "ayah", "أم": "kakak"}) == 0.5


def test_empty_answer_scores_zero():
    q = {"id": "q1", "tipe": "isian", "jawaban": "اسمي"}
    assert grade_question(q, "") == 0.0
    assert grade_question(q, None) == 0.0


def test_unknown_type_raises():
    with pytest.raises(ValueError):
        grade_question({"id": "q1", "tipe": "rekam_suara", "jawaban": None}, "x")


def test_grade_activity_skips_kalam_and_averages():
    activity = {
        "soal": [
            {"id": "a", "tipe": "pilihan_ganda", "pilihan": ["x", "y"], "jawaban": 0},
            {"id": "b", "tipe": "pilihan_ganda", "pilihan": ["x", "y"], "jawaban": 1},
            {"id": "c", "tipe": "rekam_suara", "perintah": "تكلم"},
        ]
    }
    result = grade_activity(activity, {"a": 0, "b": 0})
    assert result.total == 2
    assert result.correct == 1
    assert result.score == 50.0
    assert "c" not in result.per_question
