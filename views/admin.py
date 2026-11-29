"""Halaman untuk admin: meninjau pengajuan akun guru."""

import streamlit as st

from lughaverse.db import user_client
from lughaverse.notify import notify_teacher_result

_REQUEST_COLUMNS = ("id, email, school_name, note, status, review_note, created_at, reviewed_at, "
                    "profiles!teacher_requests_user_id_fkey(full_name)")


def _review(req: dict, approve: bool, note: str) -> None:
    name = req["profiles"]["full_name"]
    try:
        user_client().rpc("review_teacher_request",
                          {"p_request_id": req["id"], "p_approve": approve, "p_note": note}).execute()
    except Exception as exc:
        st.error(getattr(exc, "message", None) or str(exc))
        return
    sent = notify_teacher_result(req["email"], name, approve, note or None)
    verb = "disetujui" if approve else "ditolak"
    st.session_state.admin_flash = (
        ("success", f"Pengajuan {name} {verb}. Email pemberitahuan terkirim.") if sent
        else ("warning", f"Pengajuan {name} {verb}, tetapi email tidak terkirim. "
                         "Periksa GMAIL_ADDRESS dan GMAIL_APP_PASSWORD di Secrets.")
    )
    st.rerun()


def pengajuan_guru() -> None:
    st.title("🧑‍🏫 Pengajuan Guru")

    flash = st.session_state.pop("admin_flash", None)
    if flash:
        getattr(st, flash[0])(flash[1])

    pending = (user_client().table("teacher_requests").select(_REQUEST_COLUMNS)
               .eq("status", "menunggu").order("created_at").execute().data)
    if not pending:
        st.success("Tidak ada pengajuan baru.")
    for req in pending:
        with st.container(border=True):
            st.markdown(f"**{req['profiles']['full_name']}** · {req['email']}")
            st.markdown(f"Madrasah: {req.get('school_name') or '-'}  \n"
                        f"Catatan: {req.get('note') or '-'}  \n"
                        f"Diajukan: {req['created_at'][:16].replace('T', ' ')}")
            note = st.text_input("Alasan jika ditolak (opsional)", key=f"note_{req['id']}")
            approve_col, reject_col, _ = st.columns([1, 1, 3])
            if approve_col.button("Setujui", key=f"ok_{req['id']}", type="primary"):
                _review(req, True, "")
            if reject_col.button("Tolak", key=f"no_{req['id']}"):
                _review(req, False, note)

    with st.expander("Riwayat pengajuan"):
        done = (user_client().table("teacher_requests").select(_REQUEST_COLUMNS)
                .neq("status", "menunggu").order("reviewed_at", desc=True).limit(50).execute().data)
        if not done:
            st.caption("Belum ada riwayat.")
        for r in done:
            st.markdown(f"- {r['profiles']['full_name']} ({r['email']}) — **{r['status']}**"
                        + (f" · {r['review_note']}" if r.get("review_note") else ""))
