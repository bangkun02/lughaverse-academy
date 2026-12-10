"""Latihan kalām: siswa merekam suara, rekaman disimpan di Supabase, lalu dinilai AI (nilai final)."""

from datetime import datetime, timezone

import streamlit as st

from lughaverse import gamification as g
from lughaverse import kalam_ai, ui
from lughaverse.auth import current_profile
from lughaverse.db import service_client, user_client
from views.world import next_action_button

BUCKET = "rekaman-kalam"
STATUS_LABEL = {"diproses": "Menunggu penilaian", "dinilai": "Sudah dinilai", "gagal": "Gagal dinilai"}


def _previous_best(student_id: str, activity_id: str) -> float | None:
    rows = (user_client().table("attempts").select("score")
            .eq("student_id", student_id).eq("activity_id", activity_id).execute().data)
    return max((float(r["score"]) for r in rows), default=None)


def _grade_submission(sub: dict, audio: bytes, filename: str, question: dict,
                      activity: dict, world_id: int, profile: dict) -> None:
    """Menilai satu rekaman dan menyimpan hasilnya. Kegagalan dicatat di kalam_submissions."""
    svc = service_client()
    try:
        with st.spinner("Mendengarkan dan menilai rekamanmu..."):
            result = kalam_ai.assess(audio, filename, question)
    except kalam_ai.KalamError as exc:
        svc.table("kalam_submissions").update(
            {"status": "gagal", "error_message": str(exc)}).eq("id", sub["id"]).execute()
        st.session_state.kalam_flash = ("error", str(exc))
        return

    previous = _previous_best(profile["id"], activity["id"])
    xp = g.kalam_attempt_xp(result.total, previous)
    dinar = g.dinar_for_xp(xp)

    attempt = user_client().table("attempts").insert({
        "student_id": profile["id"], "world_id": world_id, "activity_id": activity["id"],
        "maharah": "kalam", "score": result.total, "answers": {"kalam_submission_id": sub["id"]},
        "xp_earned": xp, "dinar_earned": dinar,
    }).execute().data[0]

    svc.table("kalam_submissions").update({
        "attempt_id": attempt["id"],
        "transcript": result.transcript,
        "rubric_scores": {"skor": result.scores, "koreksi": result.corrections,
                          "jumlah_kalimat": result.sentence_count},
        "total_score": result.total,
        "feedback": result.feedback,
        "stt_model": kalam_ai.STT_MODEL,
        "ai_model": kalam_ai.GRADER_MODEL,
        "status": "dinilai",
        "error_message": None,
        "graded_at": datetime.now(timezone.utc).isoformat(),
    }).eq("id", sub["id"]).execute()

    svc.rpc("record_activity", {
        "p_student": profile["id"], "p_kind": "kalam", "p_ref": activity["id"],
        "p_title": f"Kalām: {activity['judul']} — skor {result.total:g}",
        "p_xp": xp, "p_dinar": dinar, "p_detail": {"world_id": world_id, "score": result.total},
    }).execute()
    current_profile(refresh=True)
    reward = f" · +{xp} XP · +{dinar} Dinar" if xp else ""
    st.session_state.kalam_flash = ("success", f"Rekaman sudah dinilai: skor {result.total:g}{reward}")


def _submit_recording(recording, question: dict, activity: dict, world_id: int, profile: dict) -> None:
    raw = recording.getvalue()
    seconds = kalam_ai.wav_duration(raw)
    if seconds is not None and seconds < kalam_ai.MIN_SECONDS:
        st.error("Rekaman terlalu pendek. Coba rekam lagi.")
        return
    if seconds is not None and seconds > kalam_ai.MAX_SECONDS:
        st.error(f"Rekaman terlalu panjang ({seconds:.0f} detik). Maksimal "
                 f"{kalam_ai.MAX_SECONDS // 60} menit.")
        return

    audio, ext, content_type = kalam_ai.compress(raw)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S")
    path = f"{profile['id']}/{activity['id']}_{question['id']}_{stamp}.{ext}"
    try:
        user_client().storage.from_(BUCKET).upload(path, audio, {"content-type": content_type})
        sub = user_client().table("kalam_submissions").insert({
            "student_id": profile["id"], "activity_id": activity["id"],
            "question_id": question["id"], "audio_path": path, "status": "diproses",
        }).execute().data[0]
    except Exception as exc:
        st.error("Rekaman gagal disimpan. Periksa koneksi internet lalu coba lagi.")
        with st.expander("Detail teknis (untuk admin)"):
            st.code(f"{type(exc).__name__}: {exc}")
        return

    if kalam_ai.groq_ready():
        _grade_submission(sub, audio, path.rsplit("/", 1)[-1], question, activity, world_id, profile)
    else:
        st.session_state.kalam_flash = (
            "info", "Rekaman tersimpan. Penilaian AI belum aktif; rekamanmu akan dinilai setelah admin "
                    "mengaktifkannya.")
    st.session_state.pop(f"rec_{activity['id']}_{question['id']}", None)
    st.rerun()


def _show_history(question: dict, activity: dict, world_id: int, profile: dict) -> None:
    rows = (user_client().table("kalam_submissions")
            .select("id, audio_path, transcript, rubric_scores, total_score, feedback, status, "
                    "error_message, created_at")
            .eq("student_id", profile["id"]).eq("activity_id", activity["id"])
            .eq("question_id", question["id"]).order("created_at", desc=True).limit(10)
            .execute().data)
    if not rows:
        return

    aspects = {a["id"]: a["nama"] for a in kalam_ai.load_rubric()["aspek"]}
    ui.section("Riwayat rekaman", "mic")
    for i, r in enumerate(rows):
        when = datetime.fromisoformat(r["created_at"].replace("Z", "+00:00")).astimezone(g.WIB)
        title = f"{when.strftime('%d-%m-%Y %H:%M')} · {STATUS_LABEL[r['status']]}"
        if r["status"] == "dinilai":
            title += f" · skor {float(r['total_score']):g}"
        with st.expander(title, expanded=i == 0):
            try:
                url = user_client().storage.from_(BUCKET).create_signed_url(r["audio_path"], 3600)
                st.audio(url.get("signedUrl") or url.get("signedURL"))
            except Exception:
                st.caption("Rekaman tidak bisa diputar.")

            if r["status"] == "dinilai":
                rs = r.get("rubric_scores") or {}
                cols = st.columns(len(aspects))
                for col, (aid, nama) in zip(cols, aspects.items()):
                    col.metric(nama, f"{rs.get('skor', {}).get(aid, '-')}/4")
                st.info(r["feedback"])
                for k in rs.get("koreksi", []):
                    with st.container(border=True):
                        st.markdown(ui.badge("Ucapanmu", "locked"), unsafe_allow_html=True)
                        ui.arabic(k["salah"], size="1.3rem")
                        st.markdown(ui.badge("Seharusnya", "success"), unsafe_allow_html=True)
                        ui.arabic(k["benar"], size="1.3rem")
                        st.caption(k["penjelasan"])
                with st.expander("Transkrip (hasil suara → teks)"):
                    st.caption("Transkrip dibuat otomatis tanpa harakat. Harakat tidak ikut dinilai.")
                    ui.arabic(r.get("transcript") or "", size="1.3rem")
            else:
                if r["status"] == "gagal" and r.get("error_message"):
                    st.warning(r["error_message"])
                if kalam_ai.groq_ready() and st.button("Nilai sekarang", key=f"regrade_{r['id']}"):
                    try:
                        audio = user_client().storage.from_(BUCKET).download(r["audio_path"])
                    except Exception:
                        st.error("Rekaman tidak bisa diunduh untuk dinilai.")
                        continue
                    _grade_submission(r, audio, r["audio_path"].rsplit("/", 1)[-1],
                                      question, activity, world_id, profile)
                    st.rerun()


def render(activity: dict, world_id: int) -> None:
    profile = current_profile()
    flash = st.session_state.pop("kalam_flash", None)
    if flash:
        getattr(st, flash[0])(flash[1])

    if not kalam_ai.groq_ready():
        st.info("Penilaian AI belum aktif. Kamu tetap bisa merekam; rekaman akan dinilai "
                "setelah admin mengaktifkannya.")

    for q in activity["soal"]:
        if q["tipe"] != "rekam_suara":
            continue
        with st.container(border=True):
            ui.arabic(q.get("perintah", ""), size="1.6rem")
            st.write(q.get("perintah_id", ""))
            if q.get("kosakata_target"):
                st.markdown("Kosakata yang bisa dipakai: "
                            + " · ".join(ui.arabic_inline(k, "1.2rem") for k in q["kosakata_target"]),
                            unsafe_allow_html=True)
            st.caption(f"Rekam maksimal {kalam_ai.MAX_SECONDS // 60} menit. Bicaralah dengan jelas "
                       "di tempat yang tenang. Nilai dari AI adalah nilai final.")
            recording = st.audio_input("Tekan mikrofon untuk mulai merekam",
                                       key=f"rec_{activity['id']}_{q['id']}")
            if recording is not None and st.button("Kirim rekaman", type="primary",
                                                   key=f"send_{q['id']}"):
                _submit_recording(recording, q, activity, world_id, profile)

        _show_history(q, activity, world_id, profile)

    if _previous_best(profile["id"], activity["id"]) is not None:   # sudah ada rekaman yang dinilai
        next_action_button(world_id, activity["id"], profile["id"], key="next_after_kalam")
