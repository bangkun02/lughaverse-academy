"""Halaman mini-game harian "Tantangan Kosakata" (opsional, menambah XP dan menjaga streak)."""

from datetime import datetime, time, timezone

import streamlit as st

from lughaverse import gamification as g
from lughaverse import minigame, ui
from lughaverse.auth import current_profile
from lughaverse.content import load_world, load_worlds
from lughaverse.db import service_client, user_client
from views.world import world_status_map

STATE = "minigame_state"


@st.cache_data
def _worlds_content() -> dict[int, dict]:
    return {w["id"]: load_world(w["id"]) for w in load_worlds()}


def _xp_today(student_id: str) -> int:
    """XP mini-game yang sudah didapat hari ini (WIB), untuk batas 50 XP per hari."""
    start = datetime.combine(g.today_wib(), time.min, tzinfo=g.WIB).astimezone(timezone.utc)
    rows = (user_client().table("activity_log").select("xp_delta")
            .eq("student_id", student_id).eq("kind", "minigame")
            .gte("created_at", start.isoformat()).execute().data)
    return sum(r["xp_delta"] for r in rows)


def _finish(profile: dict, state: dict) -> None:
    correct = sum(state["results"])
    xp = g.minigame_xp(correct, _xp_today(profile["id"]))
    dinar = g.dinar_for_xp(xp)
    service_client().rpc("record_activity", {
        "p_student": profile["id"], "p_kind": "minigame", "p_ref": f"kosakata-{state['day']}",
        "p_title": f"Tantangan Kosakata — {correct}/{len(state['questions'])} benar",
        "p_xp": xp, "p_dinar": dinar, "p_detail": {"benar": correct, "total": len(state["questions"])},
    }).execute()
    current_profile(refresh=True)
    state.update(finished=True, xp=xp, dinar=dinar)


def _play(profile: dict, state: dict) -> None:
    questions, i = state["questions"], state["index"]
    q = questions[i]
    st.progress(i / len(questions), text=f"Soal {i + 1} dari {len(questions)} · "
                                         f"✅ {sum(state['results'])} benar")

    with st.container(border=True):
        if q["jenis"] == "ar_id":
            st.caption("Apa arti kata ini?")
            ui.arabic(q["soal"], size="2.6rem", center=True)
        else:
            st.caption("Pilih kata Arab yang artinya:")
            st.markdown(f"<h2 style='text-align:center'>{q['soal']}</h2>", unsafe_allow_html=True)

    answered = state["answered"]
    with st.container(key="lv-game"):
        cols = st.columns(2)
        for n, option in enumerate(q["pilihan"]):
            label = option
            if answered is not None:
                if n == q["jawaban"]:
                    label = f"✅ {option}"
                elif n == answered:
                    label = f"❌ {option}"
            if cols[n % 2].button(label, key=f"opt_{i}_{n}", width="stretch",
                                  disabled=answered is not None):
                state["answered"] = n
                state["results"].append(n == q["jawaban"])
                st.rerun()

    if answered is not None:
        if answered == q["jawaban"]:
            st.success("Benar! 🎉")
        else:
            st.error("Belum tepat. Jawaban yang benar ditandai ✅.")
        last = i == len(questions) - 1
        if st.button("Lihat hasil" if last else "Lanjut →", type="primary", key=f"next_{i}"):
            if last:
                _finish(profile, state)
            else:
                state.update(index=i + 1, answered=None)
            st.rerun()


def render() -> None:
    profile = current_profile()
    st.title("🎮 Tantangan Kosakata Harian")
    st.caption("Opsional. Dapatkan 5 XP per jawaban benar (maksimal 50 XP per hari) dan jaga streak-mu!")

    statuses, _ = world_status_map(profile["id"])
    open_ids = [wid for wid, s in statuses.items() if s != "terkunci"]
    pool = minigame.vocab_pool(_worlds_content(), open_ids)
    today = g.today_wib()

    words = minigame.words_of_the_day(pool, today)
    if words:
        st.markdown("#### 🌟 Kosakata hari ini")
        cols = st.columns(len(words))
        for col, w in zip(cols, words):
            with col, st.container(border=True):
                ui.arabic(w["ar"], size="1.8rem", center=True)
                st.markdown(f"<div style='text-align:center'>{w['id']}</div>", unsafe_allow_html=True)

    questions = minigame.daily_questions(pool, profile["id"], today)
    if not questions:
        st.info("Kosakata belum cukup untuk bermain. Buka World yang sudah berisi materi terlebih dahulu.")
        return

    state = st.session_state.get(STATE)
    if state is None or state["day"] != today.isoformat():
        state = None

    if state is None:
        st.markdown("#### 🎯 Tantangan hari ini")
        st.write(f"{len(questions)} soal dari kosakata World yang sudah terbuka. Soal berganti setiap hari.")
        if st.button("Mulai", type="primary"):
            st.session_state[STATE] = {"day": today.isoformat(), "questions": questions, "index": 0,
                                       "answered": None, "results": [], "finished": False}
            st.rerun()
        return

    if state["finished"]:
        correct = sum(state["results"])
        st.metric("Hasil", f"{correct} / {len(state['questions'])} benar")
        if state["xp"]:
            st.success(f"+{state['xp']} XP · +{state['dinar']} Dinar")
        elif correct == 0:
            st.info("Belum ada jawaban yang benar. Pelajari kosakata di halaman World, lalu coba lagi!")
        else:
            st.info("Batas 50 XP mini-game hari ini sudah tercapai. Main lagi untuk latihan, ya!")
        if correct == len(state["questions"]):
            st.balloons()
        if st.button("Main lagi"):
            st.session_state.pop(STATE)
            st.rerun()
        return

    _play(profile, state)
