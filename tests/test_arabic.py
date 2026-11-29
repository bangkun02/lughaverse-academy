from lughaverse.arabic import normalize, same_text, strip_harakat


def test_strip_harakat_removes_vowels_and_tatweel():
    assert strip_harakat("اِسْمِيْ") == "اسمي"
    assert strip_harakat("مَدْرَسَـــةٌ") == "مدرسة"


def test_normalize_unifies_alef_and_alef_maqsura():
    assert normalize("أَنَا") == normalize("انا")
    assert normalize("إِلَى") == "الي"


def test_normalize_ignores_punctuation_and_extra_spaces():
    assert normalize("  مَنْ  خَالِدٌ؟ ") == "من خالد"


def test_ta_marbuta_is_not_treated_as_ha():
    assert not same_text("مدرسة", "مدرسه")


def test_same_text_ignores_harakat():
    assert same_text("أَنَا مِنْ جَاكَرْتَا", "انا من جاكرتا")
