"""Halaman untuk siswa: beranda, peta World, jurnal, dan kelas."""

import html
from datetime import date, datetime

import streamlit as st

from lughaverse import gamification as g
from lughaverse import nav, ui
from lughaverse.auth import current_profile
from lughaverse.content import load_world, load_worlds, required_activity_ids
from lughaverse.db import user_client
from views.world import TAB_MATERI, world_status_map

# status World → (teks lencana, jenis lencana)
STATUS_LABEL = {
    "selesai": ("Lulus", "success"),
    "terbuka": ("Terbuka", "active"),
    "terkunci": ("Terkunci", "locked"),
}


@st.cache_data
def _worlds() -> list[dict]:
    return load_worlds()


@st.cache_data
def _world(world_id: int) -> dict | None:
    return load_world(world_id)


def _error_text(exc: Exception) -> str:
    return getattr(exc, "message", None) or str(exc)


def _current_world(statuses: dict[int, str]) -> dict:
    """World yang sedang dipelajari: World terbuka pertama, atau World terakhir jika semua lulus."""
    worlds = _worlds()
    return next((w for w in worlds if statuses.get(w["id"]) == "terbuka"), worlds[-1])


# ---------------------------------------------------------------- Beranda

def _pilih_karakter(profile: dict) -> None:
    ui.page_header("Pilih karaktermu", "Karakter ini akan menemanimu menjelajahi Lughaverse Academy.",
                   icon_name="users", eyebrow="Langkah pertama")
    cols = st.columns(2)
    for col, (key, c) in zip(cols, ui.CHARACTERS.items()):
        with col, st.container(border=True):
            st.markdown(
                ui.portrait(key) + f'<div class="lv-world-title" style="margin-top:1rem">{c["nama"]}</div>',
                unsafe_allow_html=True)
            ui.arabic(c["ar"], size="2rem", center=True)
            st.markdown(f"<div class='lv-world-desc'>{c['sifat']}</div>", unsafe_allow_html=True)
            if st.button(f"Pilih {c['nama']}", key=f"char_{key}", type="primary",
                         width="stretch"):
                user_client().table("profiles").update({"character": key}).eq("id", profile["id"]).execute()
                current_profile(refresh=True)
                st.rerun()


def beranda() -> None:
    profile = current_profile()
    if not profile.get("character"):
        _pilih_karakter(profile)
        return

    char = ui.CHARACTERS[profile["character"]]
    last = profile.get("last_active_date")
    streak = g.displayed_streak(
        profile["current_streak"], date.fromisoformat(last) if last else None, g.today_wib()
    )
    level, into, need = g.level_progress(profile["xp"])
    statuses, best = world_status_map(profile["id"])
    current = _current_world(statuses)
    first_name = html.escape(profile["full_name"].split()[0] if profile["full_name"].strip() else "")

    with st.container(key="lv-hero"):
        text, art = st.columns([3, 2], vertical_alignment="center")
        with text:
            st.markdown(
                '<div class="lv-hero-eyebrow">Selamat datang, petualang</div>'
                f'<div class="lv-hero-title">Ahlan wa sahlan, <em>{first_name}</em>!</div>'
                '<div class="lv-hero-ar" lang="ar" dir="rtl">أَهْلًا وَسَهْلًا فِي أَكَادِيمِيَّةِ لُغَافِيرْس</div>'
                f'<p class="lv-hero-text">Jelajahi enam World, pahami materi, dan kuasai empat maharah '
                f'bahasa Arab bersama {char["nama"]}.</p>',
                unsafe_allow_html=True)
            b1, b2 = st.columns(2)
            if b1.button("Lanjutkan belajar", type="primary", icon=":material/play_arrow:", width="stretch"):
                nav.go("world", world_id=current["id"], world_tab=TAB_MATERI)
            if b2.button("Lihat Peta World", icon=":material/map:", width="stretch"):
                nav.go("peta")
        with art:
            st.markdown(ui.portrait(profile["character"]), unsafe_allow_html=True)

    ui.stat_grid([
        ui.stat_card("Level", str(level), f"{into} / {need} XP ke level {level + 1}", "trophy",
                     "gold", progress=into / need),
        ui.stat_card("XP", f"{profile['xp']:,}".replace(",", "."), "Poin pengalaman", "star", "emerald"),
        ui.stat_card("Dinar", f"{profile['dinar']:,}".replace(",", "."), "Koin hadiah belajar", "coins", "gold"),
        ui.stat_card("Streak", f"{streak} hari", "Belajar setiap hari", "flame", "fire"),
    ])
    if streak == 0:
        st.info("Kerjakan minimal satu latihan atau mini-game hari ini untuk memulai streak!",
                icon=":material/local_fire_department:")

    left, right = st.columns([3, 2])
    with left, st.container(border=True):
        acts = required_activity_ids(_world(current["id"]))
        score = g.world_score(acts, best)
        label, kind = STATUS_LABEL[statuses[current["id"]]]
        st.markdown(
            '<div class="lv-head-eyebrow">Lanjutkan dari sini</div>'
            f'<div class="lv-world-head" style="margin-top:.5rem"><span class="lv-world-num">'
            f'{current["id"]:02d}</span>{ui.badge(label, kind)}</div>'
            f'<div class="lv-world-ar" lang="ar" dir="rtl">{html.escape(current["judul_ar"])}</div>'
            f'<div class="lv-world-title">{html.escape(current["judul_id"])}</div>'
            f'<div class="lv-world-desc">{html.escape(current["kompetensi"])}</div>',
            unsafe_allow_html=True)
        st.progress(min(score / 100, 1.0), text=f"Nilai World {score:g} · lulus jika ≥ {g.WORLD_PASS_SCORE}")
        if st.button(f"Buka World {current['id']:02d}", type="primary", icon=":material/arrow_forward:",
                     width="stretch", key="home_world"):
            nav.go("world", world_id=current["id"], world_tab=TAB_MATERI)
    with right, st.container(border=True):
        st.markdown(
            '<div class="lv-head-eyebrow">Pengayaan harian</div>'
            f'<div class="lv-row" style="margin:.6rem 0 .4rem"><span class="lv-row-icon lv-tone-fire">'
            f'{ui.icon("gamepad")}</span><div><div class="lv-row-title">Mini-game harian</div>'
            '<div class="lv-row-sub">Kosakata, kartu memori, susun kalimat, dan mendengar.</div></div></div>',
            unsafe_allow_html=True)
        st.caption(f"XP mini-game dibatasi {g.MINIGAME_DAILY_XP_CAP} XP per hari. XP dan Dinar untuk "
                   "motivasi, bukan nilai akademik.")
        if st.button("Main sekarang", icon=":material/sports_esports:", width="stretch", key="home_game"):
            nav.go("minigame")


# ---------------------------------------------------------------- Peta World

def peta_world() -> None:
    profile = current_profile()
    ui.page_header("Peta World", f"Enam World dengan empat maharah. World berikutnya terbuka jika nilai "
                   f"World minimal {g.WORLD_PASS_SCORE}.", icon_name="map", eyebrow="Zona belajar")

    worlds = _worlds()
    statuses, best = world_status_map(profile["id"])

    for i, w in enumerate(worlds):
        # satu baris kolom untuk setiap 3 World: di HP kolom ditumpuk per baris, jadi urutan tetap 1–6
        if i % 3 == 0:
            cols = st.columns(3)
        status = statuses[w["id"]]
        label, kind = STATUS_LABEL[status]
        acts = required_activity_ids(_world(w["id"]))   # nilai World hanya dari latihan wajib
        score = g.world_score(acts, best)
        if status == "terbuka" and score > 0:
            label = "Sedang dipelajari"
        with cols[i % 3], st.container(border=True):
            locked = " lv-locked" if status == "terkunci" else ""
            st.markdown(
                f'<div class="{locked.strip()}"><div class="lv-world-head"><span class="lv-world-num">'
                f'{w["id"]:02d}</span>{ui.badge(label, kind)}</div>'
                f'<div class="lv-world-ar" lang="ar" dir="rtl">{html.escape(w["judul_ar"])}</div>'
                f'<div class="lv-world-title">{html.escape(w["judul_id"])}</div>'
                f'<div class="lv-world-desc">{html.escape(w["kompetensi"])}</div></div>',
                unsafe_allow_html=True)
            if not acts:
                st.caption("Materi segera hadir.")
            else:
                st.progress(min(score / 100, 1.0),
                            text=f"Nilai World {score:g} · lulus jika ≥ {g.WORLD_PASS_SCORE}")
                locked_now = status == "terkunci"
                if st.button("Terkunci" if locked_now else "Masuk",
                             key=f"world_{w['id']}", disabled=locked_now,
                             icon=":material/lock:" if locked_now else ":material/arrow_forward:",
                             type="secondary" if locked_now else "primary", width="stretch"):
                    nav.go("world", world_id=w["id"], world_tab=TAB_MATERI)


# ---------------------------------------------------------------- Jurnal

KIND_ICON = {"materi": ("book", "emerald"), "latihan": ("pen", "gold"), "kalam": ("mic", "fire"),
             "minigame": ("gamepad", "sky"), "naik_level": ("trophy", "gold"), "karakter": ("users", "emerald")}


def jurnal() -> None:
    profile = current_profile()
    ui.page_header("Jurnal Belajar", "Catatan semua aktivitasmu, dari yang terbaru.", icon_name="journal")

    rows = (user_client().table("activity_log")
            .select("kind, title, xp_delta, dinar_delta, created_at")
            .eq("student_id", profile["id"]).order("created_at", desc=True).limit(100).execute().data)
    if not rows:
        st.caption("Belum ada aktivitas. Mulai dari Peta World!")
        return

    by_day: dict[date, list] = {}
    for r in rows:
        stamp = datetime.fromisoformat(r["created_at"].replace("Z", "+00:00")).astimezone(g.WIB)
        by_day.setdefault(stamp.date(), []).append((stamp, r))
    for day, items in by_day.items():
        ui.section(day.strftime("%d-%m-%Y"))
        with st.container(border=True):
            for stamp, r in items:
                icon_name, tone = KIND_ICON.get(r["kind"], ("sparkle", "emerald"))
                reward = " ".join(x for x in (
                    ui.badge(f"+{r['xp_delta']} XP", "info") if r["xp_delta"] else "",
                    ui.badge(f"+{r['dinar_delta']} Dinar", "reward") if r["dinar_delta"] else "") if x)
                st.markdown(
                    f'<div class="lv-row" style="margin:.35rem 0"><span class="lv-row-icon lv-tone-{tone}">'
                    f'{ui.icon(icon_name)}</span><div style="min-width:0;flex:1"><div class="lv-row-title">'
                    f'{html.escape(r["title"])}</div><div class="lv-row-sub">{stamp.strftime("%H:%M")} WIB</div>'
                    f'</div><div>{reward}</div></div>',
                    unsafe_allow_html=True)


# ---------------------------------------------------------------- Kelas

def kelas() -> None:
    profile = current_profile()
    ui.page_header("Kelasku", "Gabung ke kelas memakai kode dari gurumu.", icon_name="users")

    with st.form("gabung_kelas", clear_on_submit=True):
        code = st.text_input("Kode kelas dari guru", max_chars=6, placeholder="mis. 7KQ2XA")
        if st.form_submit_button("Gabung", type="primary", icon=":material/group_add:"):
            if not code.strip():
                st.error("Masukkan kode kelas terlebih dahulu.")
            else:
                try:
                    user_client().rpc("join_class", {"p_code": code}).execute()
                    st.success("Berhasil bergabung ke kelas!")
                except Exception as exc:
                    st.error(_error_text(exc))

    rows = (user_client().table("class_members").select("joined_at, classes(name)")
            .eq("student_id", profile["id"]).execute().data)
    if not rows:
        st.caption("Kamu belum bergabung ke kelas mana pun.")
    for r in rows:
        with st.container(border=True):
            st.markdown(
                f'<div class="lv-row"><span class="lv-row-icon lv-tone-emerald">{ui.icon("school")}</span>'
                f'<div><div class="lv-row-title">{html.escape(r["classes"]["name"])}</div>'
                f'<div class="lv-row-sub">Bergabung {r["joined_at"][:10]}</div></div></div>',
                unsafe_allow_html=True)
