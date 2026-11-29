"""Halaman untuk siswa: beranda, peta World, dan kelas."""

from datetime import date

import streamlit as st

from lughaverse import gamification as g
from lughaverse import ui
from lughaverse.auth import current_profile
from lughaverse.content import load_world, load_worlds
from lughaverse.db import user_client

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
    activities = {
        w["id"]: [a["id"] for a in ((_world(w["id"]) or {}).get("latihan") or [])]
        for w in worlds
    }
    rows = (user_client().table("attempts").select("activity_id, score")
            .eq("student_id", profile["id"]).execute().data)
    best: dict[str, float] = {}
    for r in rows:
        best[r["activity_id"]] = max(best.get(r["activity_id"], 0), float(r["score"]))

    statuses = g.world_statuses([w["id"] for w in worlds], activities, best)

    cols = st.columns(3)
    for i, w in enumerate(worlds):
        icon, label = STATUS_LABEL[statuses[w["id"]]]
        with cols[i % 3], st.container(border=True):
            st.caption(f"World {w['id']:02d} · {icon} {label}")
            ui.arabic(w["judul_ar"], size="1.9rem", center=True)
            st.markdown(f"**{w['judul_id']}**")
            st.markdown(f"<span class='lv-muted'>{w['kompetensi']}</span>", unsafe_allow_html=True)
            if not activities[w["id"]]:
                st.caption("Materi segera hadir.")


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
