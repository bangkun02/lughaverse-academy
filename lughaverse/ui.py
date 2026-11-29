"""Komponen tampilan bersama: font Arab, teks RTL, dan kartu."""

import html

import streamlit as st

_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Amiri:wght@400;700&family=Noto+Naskh+Arabic:wght@400;600&display=swap');

.arab {
  font-family: 'Amiri', 'Noto Naskh Arabic', serif;
  direction: rtl;
  text-align: right;
  line-height: 2.1;
}
.arab-center { text-align: center; }
.lv-card {
  border: 1px solid rgba(128, 128, 128, 0.25);
  border-radius: 14px;
  padding: 1rem 1.1rem;
  margin-bottom: 0.8rem;
}
.lv-muted { opacity: 0.7; font-size: 0.9rem; }
/* Tombol pilihan mini-game */
.st-key-lv-game button p {
  font-family: 'Amiri', 'Noto Naskh Arabic', serif;
  font-size: 1.4rem;
}
/* Pilihan jawaban di halaman latihan: font Arab yang lebih besar */
.st-key-lv-soal [data-testid="stWidgetLabel"] p,
.st-key-lv-soal [role="radiogroup"] p,
.st-key-lv-soal [data-baseweb="tag"] span,
.st-key-lv-soal li span {
  font-family: 'Amiri', 'Noto Naskh Arabic', serif;
  font-size: 1.3rem;
}
</style>
"""

CHARACTERS = {
    "hasan": {"nama": "Hasan", "ar": "حَسَن", "ikon": "👦"},
    "nisa": {"nama": "Nisa'", "ar": "نِسَاء", "ikon": "👧"},
}


def setup() -> None:
    """Dipanggil sekali di awal setiap halaman."""
    st.markdown(_CSS, unsafe_allow_html=True)


def arabic(text: str, size: str = "1.6rem", center: bool = False) -> None:
    """Menampilkan teks Arab kanan-ke-kiri dengan font yang jelas harakatnya."""
    cls = "arab arab-center" if center else "arab"
    st.markdown(
        f'<div class="{cls}" style="font-size:{size}">{html.escape(text)}</div>',
        unsafe_allow_html=True,
    )


def has_arabic(text: str) -> bool:
    return any("؀" <= ch <= "ۿ" for ch in text)


def arabic_inline(text: str, size: str = "1.3rem") -> str:
    """Potongan HTML teks Arab untuk disisipkan di dalam markdown lain."""
    return f'<span class="arab" style="font-size:{size}">{html.escape(text)}</span>'
