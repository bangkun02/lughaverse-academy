"""Halaman untuk siswa: beranda, peta World, jurnal, dan kelas."""

from datetime import date, datetime

import streamlit as st

from lughaverse import gamification as g
from lughaverse import nav, ui
from lughaverse.auth import current_profile
from lughaverse.content import load_world, load_worlds, required_activity_ids
from lughaverse.db import user_client
from views.world import world_status_map

STATUS_LABEL = {
    "selesai": ("✅", "Selesai"),
    "terbuka": ("🔓", "Terbuka"),
    "terkunci": ("🔒", "Terkunci"),
}


@st.cache_data
def _worlds() -> list[dict]:
    return load_worlds()


@st.cache_data
def _world(world_id: int) -> dict | None:
    return load_world(world_id)


def _error_text(exc: Exception) -> str:
    return getattr(exc, "message", None) or str(exc)


# ---------------------------------------------------------------- Beranda

def _pilih_karakter(profile: dict) -> None:
    st.title("Pilih karaktermu")
    st.write("Karakter ini akan menemanimu menjelajahi Lughaverse Academy.")
    cols = st.columns(2)
    for col, (key, c) in zip(cols, ui.CHARACTERS.items()):
        with col, st.container(border=True):
            st.markdown(f"<div style='font-size:5rem;text-align:center'>{c['ikon']}</div>",
                        unsafe_allow_html=True)
            ui.arabic(c["ar"], size="2rem", center=True)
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
    st.title(f"{char['ikon']} Ahlan wa sahlan, {profile['full_name']}!")

    last = profile.get("last_active_date")
    streak = g.displayed_streak(
        profile["current_streak"], date.fromisoformat(last) if last else None, g.today_wib()
    )
    level, into, need = g.level_progress(profile["xp"])

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Level", level)
    c2.metric("XP", profile["xp"])
    c3.metric("Dinar", profile["dinar"])
    c4.metric("Streak", f"{streak} hari")
    st.progress(into / need, text=f"{into} / {need} XP menuju level {level + 1}")

    if streak == 0:
        st.info("Kerjakan minimal satu latihan atau mini-game hari ini untuk memulai streak!")
    st.caption("Buka **Peta World** di menu untuk mulai belajar.")


# ---------------------------------------------------------------- Peta World

def peta_world() -> None:
    profile = current_profile()
    st.title("🗺️ Peta World")

    worlds = _worlds()
    statuses, best = world_status_map(profile["id"])

    for i, w in enumerate(worlds):
        # satu baris kolom untuk setiap 3 World: di HP kolom ditumpuk per baris, jadi urutan tetap 1–6
        if i % 3 == 0:
            cols = st.columns(3)
        status = statuses[w["id"]]
        icon, label = STATUS_LABEL[status]
        acts = required_activity_ids(_world(w["id"]))   # nilai World hanya dari latihan wajib
        score = g.world_score(acts, best)
        with cols[i % 3], st.container(border=True):
            st.caption(f"World {w['id']:02d} · {icon} {label}")
            ui.arabic(w["judul_ar"], size="1.9rem", center=True)
            st.markdown(f"**{w['judul_id']}**")
            st.markdown(f"<span class='lv-muted'>{w['kompetensi']}</span>", unsafe_allow_html=True)
            if not acts:
                st.caption("Materi segera hadir.")
            else:
                st.progress(min(score / 100, 1.0),
                            text=f"Nilai World {score:g} · lulus jika ≥ {g.WORLD_PASS_SCORE}")
                if st.button("Masuk", key=f"world_{w['id']}", disabled=status == "terkunci",
                             type="primary", width="stretch"):
                    nav.go("world", world_id=w["id"], world_tab="📚 Materi")


# ---------------------------------------------------------------- Jurnal

KIND_ICON = {"materi": "📚", "latihan": "📝", "kalam": "🗣️", "minigame": "🎮",
             "naik_level": "⭐", "karakter": "🧑"}


def jurnal() -> None:
    profile = current_profile()
    st.title("📔 Jurnal Belajar")

    rows = (user_client().table("activity_log")
            .select("kind, title, xp_delta, dinar_delta, created_at")
            .eq("student_id", profile["id"]).order("created_at", desc=True).limit(100).execute().data)
    if not rows:
        st.caption("Belum ada aktivitas. Mulai dari Peta World!")
        return

    current_day = None
    for r in rows:
        stamp = datetime.fromisoformat(r["created_at"].replace("Z", "+00:00")).astimezone(g.WIB)
        if stamp.date() != current_day:
            current_day = stamp.date()
            st.markdown(f"##### {current_day.strftime('%d-%m-%Y')}")
        reward = " · ".join(x for x in (
            f"+{r['xp_delta']} XP" if r["xp_delta"] else "",
            f"+{r['dinar_delta']} Dinar" if r["dinar_delta"] else "") if x)
        st.markdown(f"{KIND_ICON.get(r['kind'], '•')} {stamp.strftime('%H:%M')} — {r['title']}"
                    + (f"  \n<span class='lv-muted'>{reward}</span>" if reward else ""),
                    unsafe_allow_html=True)


# ---------------------------------------------------------------- Kelas

def kelas() -> None:
    profile = current_profile()
    st.title("🏫 Kelasku")

    with st.form("gabung_kelas", clear_on_submit=True):
        code = st.text_input("Kode kelas dari guru", max_chars=6, placeholder="mis. 7KQ2XA")
        if st.form_submit_button("Gabung", type="primary"):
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
        st.markdown(f"- **{r['classes']['name']}** · bergabung {r['joined_at'][:10]}")
