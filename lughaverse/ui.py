"""Komponen tampilan bersama Lughaverse Academy (UI Design Kit V2: emerald – ivory – gold).

Warna dasar dan huruf diatur di .streamlit/config.toml. File ini menambah:
- token warna (CSS variables) dan gaya komponen Streamlit (kartu, tombol, tab, metrik, sidebar)
- komponen HTML kecil: kepala halaman, kartu statistik, lencana status, avatar karakter
- teks Arab kanan-ke-kiri (arabic, arabic_inline, hiwar_line)

Semua komponen hanya mengubah tampilan; tidak ada logika aplikasi di sini.
"""

import base64
import html
from functools import lru_cache
from pathlib import Path

import streamlit as st

IMG_DIR = Path(__file__).resolve().parent / "img"

_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Amiri:wght@400;700&family=Noto+Naskh+Arabic:wght@400;600&family=Cinzel:wght@600;700&display=swap');

:root {
  --lv-emerald: #0F4D3A;
  --lv-forest: #1B6848;
  --lv-sage: #74A68A;
  --lv-ivory: #F9F5EA;
  --lv-surface: #FFFDF7;
  --lv-sand: #EAD7B8;
  --lv-gold: #D4AF37;
  --lv-gold-deep: #8A6A1F;          /* emas gelap untuk teks di atas ivory (kontras ≥ 4.5:1) */
  --lv-charcoal: #2E2E2E;
  --lv-muted: #5E5A50;              /* teks sekunder (kontras ≥ 4.5:1 di atas ivory) */
  --lv-line: rgba(184, 137, 46, 0.30);
  --lv-success: #1B7A45;
  --lv-success-bg: #E7F5EC;
  --lv-locked-bg: #EEEBE4;
  --lv-radius-card: 18px;
  --lv-radius-panel: 26px;
  --lv-shadow: 0 10px 26px rgba(15, 77, 58, 0.09);
  --lv-shadow-hover: 0 14px 30px rgba(15, 77, 58, 0.14);
  --lv-font-title: 'Cinzel', Georgia, serif;
  --lv-font-arabic: 'Amiri', 'Noto Naskh Arabic', serif;
  --lv-ease: cubic-bezier(.2, .7, .2, 1);
}

/* ------------------------------------------------------------ latar & judul */
[data-testid="stAppViewContainer"] {
  background:
    radial-gradient(1100px 420px at 100% -10%, rgba(212, 175, 55, 0.10), transparent 60%),
    radial-gradient(900px 380px at -10% 0%, rgba(15, 77, 58, 0.07), transparent 60%),
    var(--lv-ivory);
}
[data-testid="stMain"] h1 { color: var(--lv-emerald); letter-spacing: .01em; }
[data-testid="stMain"] h2, [data-testid="stMain"] h3 { color: var(--lv-emerald); }
[data-testid="stMain"] h4, [data-testid="stMain"] h5 {
  color: var(--lv-emerald);
  font-family: var(--lv-font-title);
}
[data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] p, .lv-muted { color: var(--lv-muted) !important; opacity: 1; }
.lv-muted { font-size: .92rem; }

/* ------------------------------------------------------------ kepala halaman */
.lv-head { display: flex; align-items: center; gap: .9rem; margin: .2rem 0 1.1rem; }
.lv-head-icon {
  flex: 0 0 auto; width: 52px; height: 52px; border-radius: 16px;
  display: grid; place-items: center;
  background: var(--lv-emerald); color: var(--lv-gold);
  border: 1px solid var(--lv-gold); box-shadow: var(--lv-shadow);
}
.lv-head-text { min-width: 0; }
.lv-head-eyebrow {
  font-size: .76rem; font-weight: 700; letter-spacing: .14em; text-transform: uppercase;
  color: var(--lv-gold-deep);
}
.lv-head h1 {
  font-family: var(--lv-font-title) !important; font-size: clamp(1.55rem, 4.2vw, 2.15rem) !important;
  line-height: 1.2 !important; margin: 0 !important; padding: 0 !important; color: var(--lv-emerald);
}
.lv-head-sub { color: var(--lv-muted); margin-top: .2rem; font-size: .98rem; }
.lv-head-ar { font-family: var(--lv-font-arabic); color: var(--lv-gold-deep); font-size: 1.35rem; }

/* ------------------------------------------------------------ kartu (st.container(border=True)) */
[data-testid="stMain"] [data-testid="stVerticalBlock"][class*="border"],
[data-testid="stMain"] div[data-testid="stVerticalBlockBorderWrapper"] {
  background: var(--lv-surface);
  border: 1px solid var(--lv-line) !important;
  border-radius: var(--lv-radius-card) !important;
  box-shadow: var(--lv-shadow);
}
[data-testid="stExpander"] details {
  background: var(--lv-surface);
  border: 1px solid var(--lv-line) !important;
  border-radius: 14px !important;
}
[data-testid="stExpander"] summary:hover { color: var(--lv-emerald); }
[data-testid="stForm"] {
  background: var(--lv-surface);
  border: 1px solid var(--lv-line) !important;
  border-radius: var(--lv-radius-card) !important;
  box-shadow: var(--lv-shadow);
}

/* ------------------------------------------------------------ tombol */
[data-testid="stMain"] .stButton button,
[data-testid="stMain"] .stFormSubmitButton button,
[data-testid="stMain"] .stDownloadButton button,
[data-testid="stMain"] [data-testid="stPopover"] button {
  min-height: 44px;
  font-weight: 600;
  transition: background-color .18s var(--lv-ease), box-shadow .18s var(--lv-ease),
              border-color .18s var(--lv-ease), transform .12s var(--lv-ease);
}
[data-testid="stMain"] button[kind="primary"],
[data-testid="stMain"] button[kind="primaryFormSubmit"] {
  background: var(--lv-emerald);
  border: 1px solid var(--lv-gold);
  color: #FFFFFF;
  box-shadow: 0 6px 16px rgba(15, 77, 58, 0.18);
}
[data-testid="stMain"] button[kind="primary"]:hover,
[data-testid="stMain"] button[kind="primaryFormSubmit"]:hover {
  background: var(--lv-forest);
  border-color: var(--lv-gold);
  color: #FFFFFF;
}
[data-testid="stMain"] button[kind="secondary"],
[data-testid="stMain"] button[kind="secondaryFormSubmit"] {
  background: var(--lv-surface);
  border: 1px solid rgba(15, 77, 58, 0.35);
  color: var(--lv-emerald);
}
[data-testid="stMain"] button[kind="secondary"]:hover,
[data-testid="stMain"] button[kind="secondaryFormSubmit"]:hover {
  border-color: var(--lv-gold);
  background: #FFF8E6;
  color: var(--lv-emerald);
}
[data-testid="stMain"] button:active:not(:disabled) { transform: translateY(1px); }
[data-testid="stMain"] a[data-testid^="stBaseLinkButton"] {
  min-height: 44px; font-weight: 600; background: var(--lv-surface); color: var(--lv-emerald);
  border: 1px solid rgba(15, 77, 58, 0.35);
  transition: background-color .18s var(--lv-ease), border-color .18s var(--lv-ease);
}
[data-testid="stMain"] a[data-testid^="stBaseLinkButton"]:hover { border-color: var(--lv-gold); background: #FFF8E6; color: var(--lv-emerald); }
[data-testid="stMain"] button:disabled { opacity: .55; cursor: not-allowed; }
button:focus-visible, a:focus-visible, [role="tab"]:focus-visible,
input:focus-visible, textarea:focus-visible, summary:focus-visible {
  outline: 3px solid var(--lv-gold) !important;
  outline-offset: 2px;
}

/* ------------------------------------------------------------ tab */
[data-testid="stTabs"] [role="tablist"] { gap: .35rem; border-bottom: 1px solid var(--lv-line); }
[data-testid="stTabs"] [role="tab"] {
  min-height: 44px; padding: 0 1rem; border-radius: 12px 12px 0 0; font-weight: 600;
  color: var(--lv-muted);
}
[data-testid="stTabs"] [role="tab"][aria-selected="true"] {
  color: var(--lv-emerald); background: rgba(15, 77, 58, 0.07);
}

/* ------------------------------------------------------------ metrik bawaan (dashboard guru/admin) */
[data-testid="stMetric"] {
  background: var(--lv-surface);
  border: 1px solid var(--lv-line);
  border-radius: 16px;
  padding: .8rem 1rem;
  box-shadow: var(--lv-shadow);
}
[data-testid="stMetricValue"] { color: var(--lv-emerald); }

/* ------------------------------------------------------------ progres */
[data-testid="stProgress"] [role="progressbar"] > div { border-radius: 999px; }

/* ------------------------------------------------------------ sidebar */
[data-testid="stSidebar"] { border-right: 1px solid rgba(212, 175, 55, 0.35); }
[data-testid="stSidebarNav"] a { border-radius: 10px; min-height: 40px; }
[data-testid="stSidebarNav"] a[aria-current="page"] {
  background: rgba(212, 175, 55, 0.18);
  box-shadow: inset 3px 0 0 var(--lv-gold);
}
[data-testid="stSidebar"] .stButton button {
  background: transparent; color: var(--lv-ivory); border: 1px solid rgba(249, 245, 234, 0.35);
  min-height: 44px;
}
[data-testid="stSidebar"] .stButton button:hover { border-color: var(--lv-gold); color: var(--lv-gold); }
.lv-user {
  display: flex; align-items: center; gap: .75rem; padding: .75rem; margin-bottom: .6rem;
  border-radius: 16px; background: rgba(249, 245, 234, 0.08); border: 1px solid rgba(212, 175, 55, 0.35);
}
.lv-user-name { font-weight: 700; color: var(--lv-ivory); line-height: 1.25; overflow-wrap: anywhere; }
.lv-user-role {
  display: inline-block; margin-top: .2rem; font-size: .74rem; font-weight: 700; letter-spacing: .06em;
  text-transform: uppercase; color: var(--lv-emerald); background: var(--lv-gold);
  border-radius: 999px; padding: .1rem .55rem;
}

/* ------------------------------------------------------------ avatar */
.lv-avatar {
  display: inline-block; border-radius: 50%; object-fit: cover; flex: 0 0 auto;
  border: 2px solid var(--lv-gold); background: var(--lv-sand);
}
.lv-avatar-initial {
  display: inline-grid; place-items: center; border-radius: 50%; flex: 0 0 auto;
  background: var(--lv-gold); color: var(--lv-emerald); font-weight: 700; font-family: var(--lv-font-title);
}

/* ------------------------------------------------------------ lencana status */
.lv-badge {
  display: inline-flex; align-items: center; gap: .3rem; white-space: nowrap;
  font-size: .8rem; font-weight: 700; border-radius: 999px; padding: .22rem .65rem;
  border: 1px solid transparent; line-height: 1.3;
}
.lv-badge svg { width: 14px; height: 14px; }
.lv-badge-success { color: var(--lv-success); background: var(--lv-success-bg); border-color: #9FCDB0; }
.lv-badge-active, .lv-badge-reward { color: var(--lv-gold-deep); background: #FBF1D6; border-color: #E5C97A; }
.lv-badge-locked { color: var(--lv-muted); background: var(--lv-locked-bg); border-color: #D9D4C7; }
.lv-badge-info { color: var(--lv-emerald); background: rgba(15, 77, 58, .08); border-color: rgba(15, 77, 58, .22); }
.lv-badge-optional { color: #5B3FA8; background: #F1ECFB; border-color: #CFC1F0; }

/* ------------------------------------------------------------ kartu statistik (bento) */
.lv-stats { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: .9rem; margin: .3rem 0 1.1rem; }
@media (max-width: 900px) { .lv-stats { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
.lv-stat {
  background: var(--lv-surface); border: 1px solid var(--lv-line); border-radius: var(--lv-radius-card);
  box-shadow: var(--lv-shadow); padding: 1rem 1.05rem; min-width: 0;
}
.lv-stat-top { display: flex; align-items: center; gap: .55rem; color: var(--lv-muted); font-size: .88rem; font-weight: 600; }
.lv-stat-icon {
  width: 34px; height: 34px; border-radius: 11px; display: grid; place-items: center; flex: 0 0 auto;
}
.lv-stat-icon svg { width: 19px; height: 19px; }
.lv-tone-emerald { background: rgba(15, 77, 58, .10); color: var(--lv-emerald); }
.lv-tone-gold { background: #FBF1D6; color: var(--lv-gold-deep); }
.lv-tone-fire { background: #FDEBDC; color: #B4471B; }
.lv-tone-sky { background: #E3EEF8; color: #2C5F8A; }
.lv-stat-value {
  font-family: var(--lv-font-title); font-weight: 700; color: var(--lv-emerald);
  font-size: clamp(1.45rem, 3.6vw, 1.9rem); margin-top: .45rem; line-height: 1.1;
}
.lv-stat-sub { color: var(--lv-muted); font-size: .84rem; margin-top: .25rem; }
.lv-bar { height: 8px; border-radius: 999px; background: #ECE3CF; overflow: hidden; margin-top: .55rem; }
.lv-bar > span { display: block; height: 100%; border-radius: 999px;
  background: linear-gradient(90deg, var(--lv-forest), var(--lv-sage)); }

/* ------------------------------------------------------------ hero beranda (st.container(key="lv-hero")) */
.st-key-lv-hero {
  background:
    radial-gradient(520px 260px at 85% 20%, rgba(212, 175, 55, .22), transparent 65%),
    linear-gradient(135deg, #0F4D3A 0%, #145C45 55%, #1B6848 100%);
  border: 1px solid var(--lv-gold);
  border-radius: var(--lv-radius-panel);
  padding: clamp(1.2rem, 3.5vw, 2.2rem);
  box-shadow: 0 18px 40px rgba(15, 77, 58, .22);
  color: var(--lv-ivory);
}
.st-key-lv-hero [data-testid="stMarkdownContainer"] p { color: rgba(249, 245, 234, .92); }
.lv-hero-eyebrow { font-size: .78rem; font-weight: 700; letter-spacing: .16em; text-transform: uppercase; color: var(--lv-gold); }
.lv-hero-title {
  font-family: var(--lv-font-title); font-weight: 700; color: #FFFFFF;
  font-size: clamp(1.6rem, 4.6vw, 2.6rem); line-height: 1.15; margin: .35rem 0 .2rem;
}
.lv-hero-title em { color: var(--lv-gold); font-style: normal; }
.lv-hero-ar { font-family: var(--lv-font-arabic); color: var(--lv-gold); font-size: clamp(1.5rem, 4vw, 2rem); direction: rtl; text-align: left; line-height: 1.9; margin-top: .2rem; }
.lv-hero-text { color: rgba(249, 245, 234, .9); max-width: 34rem; margin: .4rem 0 .2rem; }
.st-key-lv-hero button[kind="primary"] {
  background: var(--lv-gold) !important; border: 1px solid #F3DE94 !important;
}
.st-key-lv-hero button[kind="primary"], .st-key-lv-hero button[kind="primary"] * { color: #0B3A2C !important; }
.st-key-lv-hero button[kind="primary"]:hover { background: #E2C25A !important; }
.st-key-lv-hero button[kind="secondary"] {
  background: rgba(249, 245, 234, .96) !important; border: 1px solid var(--lv-gold) !important;
}
.st-key-lv-hero button[kind="secondary"], .st-key-lv-hero button[kind="secondary"] * { color: var(--lv-emerald) !important; }
.lv-portrait {
  display: block; margin: 0 auto; width: min(240px, 70%); aspect-ratio: 4 / 5;
  background-size: cover; background-position: center top; background-color: var(--lv-sand);
  border-radius: 999px 999px 22px 22px; border: 3px solid var(--lv-gold);
  box-shadow: 0 0 0 8px rgba(212, 175, 55, .16), 0 18px 34px rgba(0, 0, 0, .25);
}

/* ------------------------------------------------------------ halaman masuk */
.lv-login-art {
  text-align: center; color: rgba(249, 245, 234, .9);
  background: radial-gradient(420px 260px at 50% 30%, rgba(212, 175, 55, .22), transparent 70%),
              linear-gradient(160deg, #0F4D3A, #1B6848);
  border: 1px solid var(--lv-gold); border-radius: var(--lv-radius-panel);
  padding: 1.6rem 1.2rem 1.2rem; box-shadow: 0 18px 40px rgba(15, 77, 58, .22);
}
.lv-login-logo { display: block; margin: 0 auto .4rem; }
.lv-login-brand { font-family: var(--lv-font-title); font-weight: 700; color: #FFFFFF; font-size: 1.7rem; line-height: 1.1; letter-spacing: .04em; }
.lv-login-brand span { color: var(--lv-gold); font-size: 1.05rem; letter-spacing: .3em; }
.lv-login-gate {
  width: min(220px, 60%); aspect-ratio: 364 / 560; margin: .6rem auto .8rem;
  background-size: cover; background-position: center; border-radius: 999px 999px 18px 18px;
  border: 2px solid var(--lv-gold);
}
.lv-login-art p { margin: 0; }
.lv-login-art .lv-hero-ar { margin-top: .5rem; line-height: 1.9; }
@media (max-width: 640px) { .lv-login-gate { display: none; } .lv-login-art { padding: 1.1rem; } }

@media (max-width: 640px) { .st-key-lv-hero .lv-portrait { width: min(170px, 55%); } }

/* ------------------------------------------------------------ profil pengembang (halaman masuk) */
.st-key-lv-dev { margin-top: 1.2rem; }
.lv-dev { display: flex; align-items: center; gap: 1rem; }
.lv-dev-photo {
  flex: 0 0 auto; width: 84px; height: 84px; border-radius: 50%;
  background-size: cover; background-position: center; background-color: var(--lv-sand);
  border: 3px solid var(--lv-gold); box-shadow: 0 0 0 5px rgba(212, 175, 55, .15);
}
.lv-dev .lv-avatar-initial { border: 3px solid var(--lv-gold); }
.lv-dev-name { font-family: var(--lv-font-title); font-weight: 700; color: var(--lv-emerald); font-size: 1.2rem; line-height: 1.25; }
.lv-dev-role { color: var(--lv-gold-deep); font-weight: 600; font-size: .88rem; margin-top: .1rem; }
.lv-dev-bio { color: var(--lv-charcoal); font-size: .95rem; margin-top: .35rem; }
@media (max-width: 480px) { .lv-dev { flex-direction: column; text-align: center; } }

/* ------------------------------------------------------------ kartu World di peta */
.lv-world-head { display: flex; align-items: center; justify-content: space-between; gap: .5rem; }
.lv-world-num {
  display: inline-grid; place-items: center; min-width: 40px; height: 40px; border-radius: 12px;
  background: var(--lv-emerald); color: var(--lv-gold); font-family: var(--lv-font-title); font-weight: 700;
  border: 1px solid var(--lv-gold);
}
.lv-world-ar { font-family: var(--lv-font-arabic); font-size: 2rem; color: var(--lv-emerald); text-align: center; line-height: 1.9; margin-top: .3rem; }
.lv-world-title { font-family: var(--lv-font-title); font-weight: 700; color: var(--lv-charcoal); font-size: 1.12rem; text-align: center; }
.lv-world-desc { color: var(--lv-muted); font-size: .9rem; text-align: center; margin: .25rem 0 .6rem; min-height: 2.6em; }
.lv-locked { opacity: .72; }

/* ------------------------------------------------------------ banner halaman World */
.lv-banner {
  position: relative; overflow: hidden; text-align: center;
  background: linear-gradient(135deg, #0F4D3A 0%, #1B6848 100%);
  border: 1px solid var(--lv-gold); border-radius: var(--lv-radius-panel);
  padding: 1.4rem 1.2rem 1.2rem; box-shadow: 0 14px 32px rgba(15, 77, 58, .2); margin-bottom: 1rem;
}
.lv-banner .lv-banner-ar { font-family: var(--lv-font-arabic); color: var(--lv-gold); font-size: clamp(2rem, 6vw, 2.8rem); line-height: 1.9; margin-top: .5rem; }
.lv-banner .lv-banner-title { font-family: var(--lv-font-title); color: #FFFFFF; font-weight: 700; font-size: clamp(1.15rem, 3.4vw, 1.5rem); }
.lv-banner .lv-banner-sub { color: rgba(249, 245, 234, .88); margin-top: .35rem; font-size: .95rem; }

/* ------------------------------------------------------------ baris latihan */
.lv-row { display: flex; align-items: center; gap: .75rem; min-width: 0; }
.lv-row-icon { width: 42px; height: 42px; border-radius: 13px; display: grid; place-items: center; flex: 0 0 auto; }
.lv-row-icon svg { width: 21px; height: 21px; }
.lv-row-title { font-weight: 700; color: var(--lv-charcoal); line-height: 1.3; }
.lv-row-sub { color: var(--lv-muted); font-size: .86rem; }
.lv-section {
  display: flex; align-items: center; gap: .55rem; margin: 1.2rem 0 .5rem;
  font-family: var(--lv-font-title); font-weight: 700; color: var(--lv-emerald); font-size: 1.12rem;
}
.lv-section .arab { color: var(--lv-gold-deep); }

/* ------------------------------------------------------------ teks Arab */
.arab {
  font-family: var(--lv-font-arabic);
  direction: rtl;
  unicode-bidi: isolate;
  text-align: right;
  line-height: 2.1;
}
.arab-center { text-align: center; }
.lv-card {
  border: 1px solid var(--lv-line);
  border-radius: var(--lv-radius-card);
  padding: 1rem 1.1rem;
  margin-bottom: 0.8rem;
  background: var(--lv-surface);
}
/* Tabel tarakib */
.lv-table { border-collapse: separate; border-spacing: 0; border: 1px solid var(--lv-line); border-radius: 14px; overflow: hidden; }
.lv-table th { background: var(--lv-emerald); color: var(--lv-ivory); font-weight: 600; padding: .55rem .7rem; text-align: left; }
.lv-table td { padding: .45rem .7rem; border-top: 1px solid var(--lv-line); background: var(--lv-surface); }
.lv-table tr:nth-child(odd) td { background: #FBF6EA; }
/* Hiwar: nama pembicara berwarna emerald */
.lv-hiwar b { color: var(--lv-emerald); }

/* Tombol pilihan mini-game */
.st-key-lv-game button p {
  font-family: var(--lv-font-arabic);
  font-size: 1.4rem;
}
/* Pilihan jawaban di halaman latihan: font Arab yang lebih besar */
.st-key-lv-soal [data-testid="stWidgetLabel"] p,
.st-key-lv-soal [role="radiogroup"] p,
.st-key-lv-soal [data-baseweb="tag"] span,
.st-key-lv-soal li span {
  font-family: var(--lv-font-arabic);
  font-size: 1.3rem;
}
/* Susun kata: kata yang dipilih tersusun dari kanan ke kiri dan rata kanan */
[class*="st-key-lv-susun"] [data-testid="stMultiSelectTagsContainer"] {
  direction: rtl;
  flex: 1 1 auto;
}
[class*="st-key-lv-susun"] [data-testid="stMultiSelectTagsContainer"] span {
  font-family: var(--lv-font-arabic);
  font-size: 1.3rem;
  line-height: 2;
}
[class*="st-key-lv-susun"] [data-testid="stMultiSelectTagsContainer"] > span > * {
  height: auto;
  gap: 0.3rem;
  padding-inline: 0.5rem;
}
/* Kartu memori: persegi, 4 kartu per baris di semua ukuran layar */
.st-key-lv-memori [data-testid="stHorizontalBlock"] {
  flex-wrap: nowrap !important;
  gap: 0.5rem;
}
.st-key-lv-memori [data-testid="stColumn"] {
  min-width: 0 !important;
  width: auto !important;
  flex: 1 1 0 !important;
}
.st-key-lv-memori button {
  aspect-ratio: 1 / 1;
  height: auto;
  padding: 0.25rem;
  border-radius: 16px;
}
.st-key-lv-memori button p {
  font-family: var(--lv-font-arabic);
  font-size: clamp(1rem, 5vw, 1.6rem);
  line-height: 1.4;
  overflow-wrap: anywhere;
}

@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after { transition-duration: .001ms !important; animation-duration: .001ms !important; }
}
</style>
"""

CHARACTERS = {
    "hasan": {"nama": "Hasan", "ar": "حَسَن", "ikon": "👦", "gambar": "hasan.webp",
              "sifat": "Ceria, bersemangat, dan selalu ingin tahu."},
    "nisa": {"nama": "Nisa'", "ar": "نِسَاء", "ikon": "👧", "gambar": "nisa.webp",
             "sifat": "Tenang, teliti, dan suka membantu teman."},
}

# Ikon garis (Lucide, lisensi ISC) — dipakai di komponen HTML agar tidak bergantung pada emoji.
_ICON_PATHS = {
    "book": '<path d="M2 4h6a4 4 0 0 1 4 4v13a3 3 0 0 0-3-3H2z"/><path d="M22 4h-6a4 4 0 0 0-4 4v13a3 3 0 0 1 3-3h7z"/>',
    "map": '<path d="M14.1 6 9 3.5 3 6v14.5L9 18l5.1 2.5L21 18V3.5z"/><path d="M9 3.5V18"/><path d="M14.1 6v14.5"/>',
    "gamepad": '<path d="M6 12h4"/><path d="M8 10v4"/><circle cx="15" cy="13" r="1"/><circle cx="18" cy="11" r="1"/><rect x="2" y="6" width="20" height="12" rx="5"/>',
    "journal": '<path d="M4 19.5v-15A2.5 2.5 0 0 1 6.5 2H20v20H6.5a2.5 2.5 0 0 1 0-5H20"/><path d="M8 7h8"/><path d="M8 11h6"/>',
    "users": '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/>',
    "flame": '<path d="M8.5 14.5A2.5 2.5 0 0 0 11 12c0-1.38-.5-2-1-3-1.07-2.14-.22-4.05 2-6 .5 2.5 2 4.9 4 6.5 2 1.6 3 3.5 3 5.5a7 7 0 1 1-14 0c0-1.15.43-2.29 1-3a2.5 2.5 0 0 0 2.5 2.5z"/>',
    "star": '<path d="m12 2 3.09 6.26L22 9.27l-5 4.87 1.18 6.88L12 17.77l-6.18 3.25L7 14.14 2 9.27l6.91-1.01z"/>',
    "coins": '<circle cx="8" cy="8" r="6"/><path d="M18.09 10.37A6 6 0 1 1 10.34 18"/><path d="M7 6h1v4"/><path d="m16.71 13.88.7.71-2.82 2.82"/>',
    "trophy": '<path d="M6 9H4.5a2.5 2.5 0 0 1 0-5H6"/><path d="M18 9h1.5a2.5 2.5 0 0 0 0-5H18"/><path d="M4 22h16"/><path d="M10 14.66V17c0 .55-.47.98-.97 1.21C7.85 18.75 7 20.24 7 22"/><path d="M14 14.66V17c0 .55.47.98.97 1.21C16.15 18.75 17 20.24 17 22"/><path d="M18 2H6v7a6 6 0 0 0 12 0z"/>',
    "check": '<path d="M20 6 9 17l-5-5"/>',
    "lock": '<rect x="3" y="11" width="18" height="11" rx="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/>',
    "play": '<circle cx="12" cy="12" r="10"/><path d="m10 8 6 4-6 4z"/>',
    "headphones": '<path d="M3 14h3a2 2 0 0 1 2 2v3a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-7a9 9 0 0 1 18 0v7a2 2 0 0 1-2 2h-1a2 2 0 0 1-2-2v-3a2 2 0 0 1 2-2h3"/>',
    "mic": '<rect x="9" y="2" width="6" height="12" rx="3"/><path d="M19 10v2a7 7 0 0 1-14 0v-2"/><path d="M12 19v3"/>',
    "pen": '<path d="M12 20h9"/><path d="M16.5 3.5a2.12 2.12 0 0 1 3 3L7 19l-4 1 1-4z"/>',
    "target": '<circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="6"/><circle cx="12" cy="12" r="2"/>',
    "sparkle": '<path d="M12 3l1.9 5.8L20 10.7l-5.8 1.9L12 18.4l-1.9-5.8L4 10.7l6.1-1.9z"/>',
    "chart": '<path d="M3 3v18h18"/><path d="M18 17V9"/><path d="M13 17V5"/><path d="M8 17v-3"/>',
    "school": '<path d="M22 10 12 5 2 10l10 5z"/><path d="M6 12v5c3 3 9 3 12 0v-5"/>',
    "shield": '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><path d="m9 12 2 2 4-4"/>',
    "hourglass": '<path d="M5 22h14"/><path d="M5 2h14"/><path d="M17 22v-4.17a2 2 0 0 0-.59-1.42L12 12l-4.41 4.41A2 2 0 0 0 7 17.83V22"/><path d="M7 2v4.17a2 2 0 0 0 .59 1.42L12 12l4.41-4.41A2 2 0 0 0 17 6.17V2"/>',
}

MAHARAH_ICON = {"istima": ("headphones", "lv-tone-sky"), "kalam": ("mic", "lv-tone-fire"),
                "qiraah": ("book", "lv-tone-emerald"), "kitabah": ("pen", "lv-tone-gold")}


def setup() -> None:
    """Dipanggil sekali di awal setiap halaman."""
    st.markdown(_CSS, unsafe_allow_html=True)


# ---------------------------------------------------------------- gambar & ikon

@lru_cache(maxsize=None)
def image_uri(name: str) -> str:
    """Data URI untuk gambar di lughaverse/img (disematkan langsung di HTML)."""
    path = IMG_DIR / name
    mime = {"svg": "image/svg+xml", "webp": "image/webp", "png": "image/png",
            "jpg": "image/jpeg", "jpeg": "image/jpeg"}[path.suffix[1:].lower()]
    return f"data:{mime};base64,{base64.b64encode(path.read_bytes()).decode()}"


def icon(name: str, size: int = 22) -> str:
    """Ikon SVG garis (dekoratif: disembunyikan dari pembaca layar karena selalu ada teks di sampingnya)."""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 24 24" '
            f'fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" '
            f'stroke-linejoin="round" aria-hidden="true">{_ICON_PATHS[name]}</svg>')


def avatar(character: str | None, size: int = 48, name: str = "") -> str:
    """Foto karakter (Hasan/Nisa') dalam lingkaran; huruf awal nama jika belum memilih karakter."""
    char = CHARACTERS.get(character or "")
    if char:
        return (f'<img class="lv-avatar" src="{image_uri(char["gambar"])}" width="{size}" height="{size}" '
                f'alt="Karakter {html.escape(char["nama"])}" style="width:{size}px;height:{size}px">')
    initial = html.escape((name.strip() or "?")[0].upper())
    return (f'<span class="lv-avatar-initial" aria-hidden="true" '
            f'style="width:{size}px;height:{size}px;font-size:{size * 0.42:.0f}px">{initial}</span>')


# ---------------------------------------------------------------- komponen HTML

def portrait(character: str, cls: str = "lv-portrait") -> str:
    """Ilustrasi karakter dalam bingkai lengkung emas (HTML)."""
    char = CHARACTERS[character]
    return (f'<div class="{cls}" role="img" aria-label="Ilustrasi {html.escape(char["nama"])}" '
            f'style="background-image:url({image_uri(char["gambar"])})"></div>')


def page_header(title: str, subtitle: str = "", icon_name: str | None = None,
                eyebrow: str = "", arabic_text: str = "") -> None:
    """Kepala halaman: ikon emerald-emas, judul serif, dan keterangan singkat."""
    icon_html = f'<div class="lv-head-icon">{icon(icon_name, 26)}</div>' if icon_name else ""
    parts = [f'<div class="lv-head-eyebrow">{html.escape(eyebrow)}</div>' if eyebrow else "",
             f"<h1>{html.escape(title)}</h1>",
             f'<div class="lv-head-ar" lang="ar" dir="rtl">{html.escape(arabic_text)}</div>' if arabic_text else "",
             f'<div class="lv-head-sub">{html.escape(subtitle)}</div>' if subtitle else ""]
    st.markdown(f'<div class="lv-head">{icon_html}<div class="lv-head-text">{"".join(parts)}</div></div>',
                unsafe_allow_html=True)


def section(title: str, icon_name: str | None = None, arabic_text: str = "") -> None:
    """Judul bagian kecil di dalam halaman."""
    ar = f' <span class="arab" lang="ar" style="font-size:1.25rem">{html.escape(arabic_text)}</span>' if arabic_text else ""
    ic = icon(icon_name, 20) if icon_name else ""
    st.markdown(f'<div class="lv-section">{ic}<span>{html.escape(title)}</span>{ar}</div>',
                unsafe_allow_html=True)


BADGE_ICON = {"success": "check", "locked": "lock", "active": "play", "optional": "star", "info": None, "reward": None}


def badge(text: str, kind: str = "info") -> str:
    """Lencana status kecil (teks + ikon, tidak hanya warna)."""
    ic = BADGE_ICON.get(kind)
    return f'<span class="lv-badge lv-badge-{kind}">{icon(ic, 14) if ic else ""}{html.escape(text)}</span>'


def stat_card(label: str, value: str, sub: str = "", icon_name: str = "star",
              tone: str = "emerald", progress: float | None = None) -> str:
    """Satu kartu statistik (XP, Dinar, Level, Streak). Kembalikan HTML untuk stat_grid."""
    bar = ""
    if progress is not None:
        pct = max(0.0, min(1.0, progress)) * 100
        bar = (f'<div class="lv-bar" role="progressbar" aria-valuemin="0" aria-valuemax="100" '
               f'aria-valuenow="{pct:.0f}" aria-label="{html.escape(label)}"><span style="width:{pct:.0f}%"></span></div>')
    return (f'<div class="lv-stat"><div class="lv-stat-top"><span class="lv-stat-icon lv-tone-{tone}">'
            f'{icon(icon_name)}</span>{html.escape(label)}</div>'
            f'<div class="lv-stat-value">{html.escape(value)}</div>'
            f'{f"<div class=lv-stat-sub>{html.escape(sub)}</div>" if sub else ""}{bar}</div>')


def stat_grid(cards: list[str]) -> None:
    """Kisi kartu statistik: 4 kolom di layar lebar, 2 kolom di HP."""
    st.markdown(f'<div class="lv-stats">{"".join(cards)}</div>', unsafe_allow_html=True)


def user_card(profile: dict, role_label: str) -> None:
    """Kartu pengguna di sidebar: avatar karakter, nama, dan peran."""
    st.markdown(
        f'<div class="lv-user">{avatar(profile.get("character"), 46, profile.get("full_name", ""))}'
        f'<div><div class="lv-user-name">{html.escape(profile.get("full_name", ""))}</div>'
        f'<span class="lv-user-role">{html.escape(role_label)}</span></div></div>',
        unsafe_allow_html=True)


# ---------------------------------------------------------------- teks Arab

def arabic(text: str, size: str = "1.6rem", center: bool = False) -> None:
    """Menampilkan teks Arab kanan-ke-kiri dengan font yang jelas harakatnya."""
    cls = "arab arab-center" if center else "arab"
    st.markdown(
        f'<div class="{cls}" lang="ar" dir="rtl" style="font-size:{size}">{html.escape(text)}</div>',
        unsafe_allow_html=True,
    )


def hiwar_line(nama: str, teks: str, size: str = "1.45rem") -> None:
    """Satu baris percakapan: nama pembicara, titik dua, lalu ucapannya (kanan ke kiri)."""
    st.markdown(
        f'<div class="arab lv-hiwar" lang="ar" dir="rtl" style="font-size:{size}">'
        f'<b>{html.escape(nama)}</b> : {html.escape(teks)}</div>',
        unsafe_allow_html=True,
    )


def has_arabic(text: str) -> bool:
    return any("؀" <= ch <= "ۿ" for ch in text)


def arabic_inline(text: str, size: str = "1.3rem") -> str:
    """Potongan HTML teks Arab untuk disisipkan di dalam markdown lain."""
    return f'<span class="arab" lang="ar" style="font-size:{size}">{html.escape(text)}</span>'
