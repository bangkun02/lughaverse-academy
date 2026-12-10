"""Halaman untuk guru: status menunggu persetujuan, dashboard progres, dan kelola kelas."""

from datetime import datetime

import pandas as pd
import streamlit as st

from lughaverse import gamification as g
from lughaverse import reports, ui
from lughaverse.auth import current_profile
from lughaverse.content import all_activities, load_worlds
from lughaverse.db import user_client

STATUS_KALAM = {"diproses": "Menunggu penilaian", "dinilai": "Dinilai", "gagal": "Gagal dinilai"}


@st.cache_data
def _activities() -> list[dict]:
    return all_activities()


@st.cache_data
def _world_ids() -> list[int]:
    return [w["id"] for w in load_worlds()]


def _wib(ts: str) -> str:
    return datetime.fromisoformat(ts.replace("Z", "+00:00")).astimezone(g.WIB).strftime("%d-%m-%Y %H:%M")


# ---------------------------------------------------------------- Dashboard

def _load_class(class_id: int) -> tuple[list[dict], list[dict]]:
    members = (user_client().table("class_members").select("student_id")
               .eq("class_id", class_id).execute().data)
    ids = [m["student_id"] for m in members]
    if not ids:
        return [], []
    students = (user_client().table("profiles")
                .select("id, full_name, xp, dinar, current_streak, last_active_date")
                .in_("id", ids).execute().data)
    attempts = (user_client().table("attempts")
                .select("student_id, activity_id, world_id, maharah, score, completed_at")
                .in_("student_id", ids).execute().data)
    return students, attempts


def _student_detail(student: dict, attempts: list[dict], class_id: int) -> None:
    sid = student["id"]
    acts = _activities()
    best = reports.best_scores(attempts).get(sid, {})
    level, into, need = g.level_progress(student["xp"])

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Level", level)
    c2.metric("XP", student["xp"])
    c3.metric("Dinar", student["dinar"])
    last = student.get("last_active_date")
    c4.metric("Streak", f"{g.displayed_streak(student['current_streak'], datetime.fromisoformat(last).date() if last else None, g.today_wib())} hari")

    ui.section("Skor terbaik per latihan", "chart")
    st.dataframe(pd.DataFrame([{
        "World": a["world_id"], "Maharah": reports.MAHARAH_LABEL[a["maharah"]], "Latihan": a["judul"],
        "Skor terbaik": best.get(a["id"]),
        "Status": ("Lulus" if best.get(a["id"], -1) >= g.UNLOCK_MIN_SCORE
                   else "Belum lulus" if a["id"] in best else "Belum dikerjakan"),
    } for a in acts]), hide_index=True, width="stretch")

    ui.section("Rekaman kalām", "mic")
    subs = (user_client().table("kalam_submissions")
            .select("id, activity_id, audio_path, transcript, rubric_scores, total_score, feedback, "
                    "status, created_at")
            .eq("student_id", sid).order("created_at", desc=True).limit(10).execute().data)
    if not subs:
        st.caption("Belum ada rekaman kalām.")
    titles = {a["id"]: a["judul"] for a in acts}
    for r in subs:
        label = f"{_wib(r['created_at'])} · {titles.get(r['activity_id'], r['activity_id'])} · {STATUS_KALAM[r['status']]}"
        if r["status"] == "dinilai":
            label += f" · skor {float(r['total_score']):g}"
        with st.expander(label):
            try:
                url = user_client().storage.from_("rekaman-kalam").create_signed_url(r["audio_path"], 3600)
                st.audio(url.get("signedUrl") or url.get("signedURL"))
            except Exception:
                st.caption("Rekaman tidak bisa diputar.")
            if r["status"] == "dinilai":
                skor = (r.get("rubric_scores") or {}).get("skor", {})
                st.write(" · ".join(f"{k}: {v}/4" for k, v in skor.items()))
                st.info(r["feedback"])
                ui.arabic(r.get("transcript") or "", size="1.25rem")

    ui.section("Jurnal terakhir", "journal")
    log = (user_client().table("activity_log").select("title, xp_delta, created_at")
           .eq("student_id", sid).order("created_at", desc=True).limit(20).execute().data)
    for item in log:
        st.markdown(f"- {_wib(item['created_at'])} — {item['title']}"
                    + (f" (+{item['xp_delta']} XP)" if item["xp_delta"] else ""))
    if not log:
        st.caption("Belum ada aktivitas.")

    with st.expander("Keluarkan siswa dari kelas"):
        st.caption("Data belajar siswa tidak terhapus; siswa hanya tidak lagi tampil di kelas ini.")
        if st.button(f"Keluarkan {student['full_name']}", key=f"kick_{sid}"):
            (user_client().table("class_members").delete()
             .eq("class_id", class_id).eq("student_id", sid).execute())
            st.success(f"{student['full_name']} dikeluarkan dari kelas.")
            st.rerun()


def dashboard() -> None:
    profile = current_profile()
    ui.page_header("Dashboard Guru", "Pantau kemajuan siswa per kelas.", icon_name="chart", eyebrow="Guru")

    classes = (user_client().table("classes").select("id, name, join_code")
               .eq("teacher_id", profile["id"]).order("created_at").execute().data)
    if not classes:
        st.info("Belum ada kelas. Buat kelas di menu **Kelas Saya**, lalu bagikan kodenya ke siswa.")
        return

    names = {c["id"]: f"{c['name']} (kode {c['join_code']})" for c in classes}
    class_id = st.selectbox("Kelas", list(names), format_func=names.get)
    students, attempts = _load_class(class_id)
    if not students:
        st.info("Belum ada siswa di kelas ini. Bagikan kode kelas agar siswa bisa bergabung.")
        return

    today = g.today_wib()
    acts = _activities()
    rows = reports.student_rows(students, attempts, acts, _world_ids(), today)
    summary = reports.class_summary(rows, today, {s["id"]: s.get("last_active_date") for s in students})

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Jumlah siswa", summary["siswa"])
    c2.metric("Aktif hari ini", summary["aktif_hari_ini"])
    c3.metric("Rata-rata skor", "-" if summary["rata_rata"] is None else summary["rata_rata"])
    c4.metric("Rata-rata latihan selesai", f"{summary['latihan_selesai']} / {len(acts)}")

    tab_siswa, tab_latihan, tab_detail = st.tabs([":material/group: Siswa", ":material/edit_note: Per latihan", ":material/person_search: Detail siswa"])

    with tab_siswa:
        df = pd.DataFrame(rows).drop(columns=["id"])
        st.dataframe(
            df, hide_index=True, width="stretch",
            column_config={
                "Latihan selesai": st.column_config.ProgressColumn(
                    "Latihan selesai", min_value=0, max_value=max(len(acts), 1), format="%d"),
                "Rata-rata": st.column_config.NumberColumn(format="%.1f"),
            },
        )
        st.caption(f"Nilai W01–W06 = rata-rata skor terbaik semua latihan wajib di World itu (belum dikerjakan = 0); "
                   f"World berikutnya terbuka jika nilai World ≥ {g.WORLD_PASS_SCORE}. "
                   f"Latihan selesai = latihan dengan skor terbaik ≥ {g.WORLD_PASS_SCORE}. "
                   "XP dan level hanya untuk motivasi, bukan nilai akademik.")
        st.download_button("Unduh rekap (CSV)", icon=":material/download:", data= df.to_csv(index=False).encode("utf-8-sig"),
                           file_name=f"rekap_{names[class_id].split(' (')[0]}.csv", mime="text/csv")

    with tab_latihan:
        st.dataframe(pd.DataFrame(reports.activity_rows([s["id"] for s in students], attempts, acts)),
                     hide_index=True, width="stretch")

    with tab_detail:
        by_name = {s["id"]: s for s in sorted(students, key=lambda s: s["full_name"].lower())}
        sid = st.selectbox("Pilih siswa", list(by_name), format_func=lambda i: by_name[i]["full_name"])
        _student_detail(by_name[sid], attempts, class_id)


def menunggu() -> None:
    profile = current_profile()
    ui.page_header("Menunggu persetujuan", icon_name="hourglass", eyebrow="Akun guru")
    rows = (user_client().table("teacher_requests").select("status, review_note, created_at")
            .eq("user_id", profile["id"]).order("created_at", desc=True).limit(1).execute().data)
    req = rows[0] if rows else None

    if req and req["status"] == "ditolak":
        st.error("Mohon maaf, pengajuan akun guru Anda belum dapat disetujui.")
        if req.get("review_note"):
            st.write(f"**Alasan:** {req['review_note']}")
        st.caption("Silakan hubungi admin jika ada pertanyaan.")
    else:
        st.info(f"Assalamu'alaikum, {profile['full_name']}. Pengajuan akun guru Anda sedang "
                "ditinjau oleh admin. Anda akan menerima email setelah pengajuan disetujui.")
        if st.button("Cek ulang status", icon=":material/refresh:"):
            current_profile(refresh=True)
            st.rerun()


def kelas() -> None:
    profile = current_profile()
    ui.page_header("Kelas Saya", "Buat kelas dan bagikan kodenya ke siswa.", icon_name="school", eyebrow="Guru")

    with st.form("buat_kelas", clear_on_submit=True):
        name = st.text_input("Nama kelas baru", placeholder="mis. X IPA 1")
        if st.form_submit_button("Buat kelas", type="primary"):
            if not name.strip():
                st.error("Nama kelas wajib diisi.")
            else:
                user_client().table("classes").insert(
                    {"name": name.strip(), "teacher_id": profile["id"]}).execute()
                st.success(f"Kelas '{name.strip()}' dibuat.")

    rows = (user_client().table("classes")
            .select("id, name, join_code, created_at, class_members(count)")
            .eq("teacher_id", profile["id"]).order("created_at").execute().data)
    if not rows:
        st.caption("Belum ada kelas. Buat kelas lalu bagikan kodenya kepada siswa.")
    for c in rows:
        members = c["class_members"][0]["count"] if c.get("class_members") else 0
        with st.container(border=True):
            left, right = st.columns([3, 1])
            left.markdown(f"**{c['name']}** · {members} siswa")
            right.markdown(f"Kode: `{c['join_code']}`")
