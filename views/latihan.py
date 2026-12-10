"""Halaman mengerjakan satu latihan: tampilkan soal, nilai otomatis, simpan skor, beri XP & Dinar."""

import random

import streamlit as st

from lughaverse import gamification as g
from lughaverse import nav, ui
from lughaverse.auth import current_profile
from lughaverse.content import load_world
from lughaverse.db import service_client, user_client
from lughaverse.grading import grade_activity
from views import kalam
from views.world import TAB_LATIHAN, next_action_button, show_media

BENAR_SALAH = ["صَحِيْحٌ (Benar)", "خَطَأٌ (Salah)"]


@st.cache_data
def _world(world_id: int) -> dict | None:
    return load_world(world_id)


def _find_activity(world_id: int, activity_id: str) -> dict | None:
    world = _world(world_id) or {}
    return next((a for a in world.get("latihan", []) if a["id"] == activity_id), None)


def _previous_best_correct(student_id: str, activity_id: str, total: int) -> int | None:
    rows = (user_client().table("attempts").select("score")
            .eq("student_id", student_id).eq("activity_id", activity_id).execute().data)
    if not rows:
        return None
    return round(max(float(r["score"]) for r in rows) / 100 * total)


# ---------------------------------------------------------------- input soal

def _qkey(prefix: str, activity_id: str, q: dict) -> str:
    """Kunci session_state per soal; memuat id latihan karena banyak latihan memiliki soal q1, q2, ..."""
    return f"{prefix}{activity_id}_{q['id']}"


def _question_input(q: dict, n: int, activity_id: str):
    """Menampilkan satu soal dan mengembalikan jawaban siswa."""
    key = _qkey("ans_", activity_id, q)
    qtype = q["tipe"]
    if q.get("pertanyaan"):
        ui.arabic(q["pertanyaan"], size="1.5rem")

    if qtype == "pilihan_ganda":
        # Urutan pilihan diacak sekali per sesi: di file materi jawaban sering ditulis di urutan
        # pertama, jadi tanpa pengacakan siswa bisa menebak polanya.
        order_key = _qkey("order_", activity_id, q)
        if order_key not in st.session_state:
            shuffled = list(q["pilihan"])
            random.shuffle(shuffled)
            st.session_state[order_key] = shuffled
        choice = st.radio(f"Soal {n}", st.session_state[order_key], index=None, key=key)
        return None if choice is None else q["pilihan"].index(choice)

    if qtype == "benar_salah":
        choice = st.radio(f"Soal {n}", BENAR_SALAH, index=None, key=key, horizontal=True)
        return None if choice is None else choice == BENAR_SALAH[0]

    if qtype == "isian":
        return st.text_input(f"Soal {n} — jawaban", key=key)

    if qtype == "susun_kata":
        # urutan kata diacak sekali per sesi, supaya tidak berubah saat halaman dimuat ulang
        shuffle_key = _qkey("shuffle_", activity_id, q)
        if shuffle_key not in st.session_state:
            words = list(q["kata"])
            random.shuffle(words)
            st.session_state[shuffle_key] = words
        # wadah "lv-susun": kata yang dipilih tersusun dari kanan (lihat CSS di lughaverse/ui.py)
        with st.container(key=_qkey("lv-susun-", activity_id, q)):
            return st.multiselect(f"Soal {n} — klik kata sesuai urutan yang benar (mulai dari kanan)",
                                  st.session_state[shuffle_key], key=key)

    if qtype == "jodohkan":
        right_options = sorted(q["jawaban"].values())
        answer = {}
        for left in q["jawaban"]:
            answer[left] = st.selectbox(left, right_options, index=None, key=f"{key}_{left}")
        return answer

    return None


def _correct_text(q: dict) -> str:
    key = q["jawaban"]
    if q["tipe"] == "pilihan_ganda":
        return q["pilihan"][key]
    if q["tipe"] == "benar_salah":
        return BENAR_SALAH[0] if key else BENAR_SALAH[1]
    if isinstance(key, list):
        return key[0]
    if isinstance(key, dict):
        return "، ".join(f"{a} = {b}" for a, b in key.items())
    return str(key)


# ---------------------------------------------------------------- simpan hasil

def _save_result(profile: dict, world_id: int, activity: dict, answers: dict, result) -> dict:
    prev_best_correct = _previous_best_correct(profile["id"], activity["id"], result.total)
    xp = g.attempt_xp(result.correct, prev_best_correct)
    dinar = g.dinar_for_xp(xp)

    user_client().table("attempts").insert({
        "student_id": profile["id"],
        "world_id": world_id,
        "activity_id": activity["id"],
        "maharah": activity["maharah"],
        "score": result.score,
        "answers": answers,
        "xp_earned": xp,
        "dinar_earned": dinar,
    }).execute()

    level_before = g.level_from_xp(profile["xp"])
    updated = service_client().rpc("record_activity", {
        "p_student": profile["id"],
        "p_kind": "latihan",
        "p_ref": activity["id"],
        "p_title": f"{activity['judul']} — skor {result.score:g}",
        "p_xp": xp,
        "p_dinar": dinar,
        "p_detail": {"world_id": world_id, "score": result.score},
    }).execute().data
    if isinstance(updated, list):  # PostgREST bisa mengembalikan objek atau daftar berisi satu objek
        updated = updated[0]
    level_after = g.level_from_xp(updated["xp"])
    if level_after > level_before:
        service_client().rpc("record_activity", {
            "p_student": profile["id"], "p_kind": "naik_level", "p_ref": None,
            "p_title": f"Naik ke level {level_after}!", "p_xp": 0, "p_dinar": 0,
            "p_detail": {"level": level_after},
        }).execute()
    current_profile(refresh=True)
    return {"xp": xp, "dinar": dinar, "level_up": level_after if level_after > level_before else None,
            "first_time": prev_best_correct is None}


# ---------------------------------------------------------------- halaman

def _show_result(activity: dict, state: dict) -> None:
    result, rewards = state["result"], state["rewards"]
    if rewards.get("level_up"):
        st.balloons()
        st.success(f"Selamat! Kamu naik ke **level {rewards['level_up']}**!", icon=":material/celebration:")
    passed = result.score >= g.WORLD_PASS_SCORE
    ui.stat_grid([
        ui.stat_card("Skor", f"{result.score:g}", f"{result.correct} dari {result.total} soal benar penuh",
                     "target", "emerald" if passed else "gold", progress=result.score / 100),
        ui.stat_card("Hadiah", f"+{rewards['xp']} XP", f"+{rewards['dinar']} Dinar", "coins", "gold"),
    ])
    if rewards["xp"]:
        st.success(f"+{rewards['xp']} XP · +{rewards['dinar']} Dinar", icon=":material/stars:")
    elif not rewards["first_time"]:
        st.info("Tidak ada XP tambahan karena skor belum melampaui rekor sebelumnya.")
    if activity.get("opsional"):
        st.caption("Latihan tambahan: tidak memengaruhi nilai World.")
    elif result.score >= g.WORLD_PASS_SCORE:
        st.caption(f"Skor ≥ {g.WORLD_PASS_SCORE}. Skor terbaik latihan ini ikut dihitung dalam nilai World.")
    else:
        st.caption(f"World berikutnya terbuka jika rata-rata skor semua latihan wajib di World ini ≥ "
                   f"{g.WORLD_PASS_SCORE}. Ulangi latihan ini untuk menaikkan skor terbaikmu.")

    with st.expander("Lihat pembahasan", expanded=True):
        for n, q in enumerate(activity["soal"], 1):
            if q["id"] not in result.per_question:
                continue
            ok = result.per_question[q["id"]] == 1.0
            st.markdown(ui.badge(f"Soal {n} · benar", "success") if ok else
                        '<span class="lv-badge" style="color:#B42318;background:#FDECEA;border-color:#F4B4AE">'
                        f'{ui.icon("target", 14)}Soal {n} · belum tepat</span>', unsafe_allow_html=True)
            if not ok:
                st.markdown("Jawaban yang benar:")
                ui.arabic(_correct_text(q), size="1.35rem")

    left, right = st.columns(2)
    if left.button("Ulangi latihan", icon=":material/replay:", width="stretch"):
        for q in activity["soal"]:
            for prefix in ("ans_", "shuffle_", "order_"):
                st.session_state.pop(_qkey(prefix, activity["id"], q), None)
        st.session_state.pop("latihan_state", None)
        st.rerun()
    with right:
        next_action_button(st.session_state["world_id"], activity["id"], current_profile()["id"],
                           key="next_after_result")


def render() -> None:
    profile = current_profile()
    world_id = st.session_state.get("world_id")
    activity_id = st.session_state.get("activity_id")
    activity = _find_activity(world_id, activity_id) if world_id and activity_id else None
    if activity is None:
        st.info("Pilih latihan dari halaman World.")
        if st.button("Ke Peta World", icon=":material/map:"):
            nav.go("peta")
        return

    if st.button("Menu latihan", icon=":material/arrow_back:"):
        st.session_state.pop("latihan_state", None)
        nav.go("world", world_tab=TAB_LATIHAN)

    ui.page_header(activity["judul"], icon_name=ui.MAHARAH_ICON[activity["maharah"]][0],
                   eyebrow=f"World {world_id:02d} · {activity['maharah'].capitalize()}")
    if activity.get("perintah"):
        ui.arabic(activity["perintah"], size="1.5rem")
    if activity.get("perintah_id"):
        st.caption(activity["perintah_id"])
    show_media(activity.get("media"))
    if activity.get("teks"):
        with st.container(border=True):
            ui.arabic(activity["teks"], size="1.45rem")

    if activity["maharah"] == "kalam":
        kalam.render(activity, world_id)
        return

    state = st.session_state.get("latihan_state")
    if state and state["activity_id"] == activity["id"]:
        _show_result(activity, state)
        return

    with st.form(f"form_{activity['id']}"), st.container(key="lv-soal"):
        answers = {}
        for n, q in enumerate(activity["soal"], 1):
            with st.container(border=True):
                answers[q["id"]] = _question_input(q, n, activity["id"])
        submitted = st.form_submit_button("Kirim jawaban", type="primary", width="stretch")

    if submitted:
        empty = [n for n, q in enumerate(activity["soal"], 1)
                 if answers.get(q["id"]) in (None, "", [], {})
                 or (isinstance(answers.get(q["id"]), dict) and None in answers[q["id"]].values())]
        if empty:
            st.error(f"Masih ada soal yang belum dijawab: nomor {', '.join(map(str, empty))}.")
            return
        result = grade_activity(activity, answers)
        try:
            rewards = _save_result(profile, world_id, activity, answers, result)
        except Exception as exc:
            st.error("Jawaban sudah dinilai, tetapi gagal disimpan. Coba kirim lagi.")
            with st.expander("Detail teknis (untuk admin)"):
                st.code(f"{type(exc).__name__}: {exc}")
            return
        st.session_state.latihan_state = {"activity_id": activity["id"], "result": result,
                                          "rewards": rewards}
        st.rerun()
