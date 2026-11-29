"""Halaman untuk guru: status menunggu persetujuan dan kelola kelas."""

import streamlit as st

from lughaverse.auth import current_profile
from lughaverse.db import user_client


def menunggu() -> None:
    profile = current_profile()
    st.title("⏳ Menunggu persetujuan")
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
        if st.button("Cek ulang status"):
            current_profile(refresh=True)
            st.rerun()


def kelas() -> None:
    profile = current_profile()
    st.title("🏫 Kelas Saya")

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
