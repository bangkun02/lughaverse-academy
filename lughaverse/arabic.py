"""Alat bantu teks Arab: menghapus harakat dan menormalkan ejaan untuk mencocokkan jawaban."""

import re

# Harakat, tanwin, syaddah, sukun, alif khanjariyah, dan tanda tajwid Al-Qur'an
_HARAKAT = re.compile(r"[ؐ-ًؚ-ٰٟۖ-ۭ]")
_TATWEEL = "ـ"
_ALEF_VARIANTS = str.maketrans({"أ": "ا", "إ": "ا", "آ": "ا", "ٱ": "ا", "ى": "ي"})
# Tanda baca Arab dan Latin yang tidak memengaruhi benar/salahnya jawaban
_PUNCTUATION = re.compile(r"[؟?!.,،؛;:\"'«»()\[\]\-–—]")
_SPACES = re.compile(r"\s+")


def strip_harakat(text: str) -> str:
    """Menghapus semua harakat dan tatwil, huruf lain dibiarkan apa adanya."""
    return _HARAKAT.sub("", text).replace(_TATWEEL, "")


def normalize(text: str) -> str:
    """Bentuk baku untuk membandingkan jawaban siswa dengan kunci.

    - harakat dan tatwil dihapus (siswa tidak wajib menulis harakat)
    - variasi alif (أ إ آ ٱ) menjadi ا, dan alif maqshurah ى menjadi ي
    - tanda baca dihapus, spasi dirapikan

    Ta marbuthah (ة) sengaja TIDAK disamakan dengan ه, karena itu termasuk kesalahan imla'.
    """
    text = strip_harakat(text).translate(_ALEF_VARIANTS)
    text = _PUNCTUATION.sub(" ", text)
    return _SPACES.sub(" ", text).strip()


def same_text(a: str, b: str) -> bool:
    """True jika dua teks Arab sama setelah dinormalkan."""
    return normalize(a) == normalize(b)
