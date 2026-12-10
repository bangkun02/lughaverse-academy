"""Halaman untuk admin: meninjau pengajuan akun guru dan mengelola semua akun."""

from datetime import datetime, timezone

import pandas as pd
import streamlit as st

from lughaverse import gamification as g
from lughaverse import ui
from lughaverse.auth import MIN_PASSWORD, current_profile
from lughaverse.db import service_client, user_client
from lughaverse.notify import notify_teacher_result

ROLE_LABEL = {"siswa": "Siswa", "guru_menunggu": "Guru (menunggu)", "guru": "Guru", "admin": "Super admin"}
ASSIGNABLE_ROLES = ["siswa", "guru", "admin"]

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
    ui.page_header("Pengajuan Guru", "Setujui atau tolak pendaftaran akun guru.", icon_name="school", eyebrow="Super admin")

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


# ---------------------------------------------------------------- Kelola akun
# Semua perubahan di bawah memakai kunci service role (melewati RLS), jadi setiap aksi
# memeriksa ulang bahwa yang menjalankannya benar-benar admin.

def _require_admin() -> dict:
    me = current_profile()
    if not me or me.get("role") != "admin":
        st.error("Halaman ini hanya untuk admin.")
        st.stop()
    return me


@st.cache_data(ttl=60, show_spinner=False)
def _emails() -> dict[str, str]:
    """Email semua akun (tersimpan di Supabase Auth, tidak bisa dibaca lewat tabel biasa)."""
    emails: dict[str, str] = {}
    page = 1
    while True:
        users = service_client().auth.admin.list_users(page=page, per_page=1000)
        for u in users:
            emails[u.id] = u.email or ""
        if len(users) < 1000:
            return emails
        page += 1


def _set_role(me: dict, user: dict, role: str) -> None:
    _require_admin()
    service_client().table("profiles").update({"role": role}).eq("id", user["id"]).execute()
    if role == "guru":
        # pengajuan guru yang masih menunggu ikut dianggap disetujui
        (service_client().table("teacher_requests")
         .update({"status": "disetujui", "reviewed_by": me["id"],
                  "reviewed_at": datetime.now(timezone.utc).isoformat()})
         .eq("user_id", user["id"]).eq("status", "menunggu").execute())
    st.session_state.admin_flash = ("success", f"Peran {user['full_name']} diubah menjadi {ROLE_LABEL[role]}.")


def _reset_password(user: dict, password: str) -> None:
    _require_admin()
    service_client().auth.admin.update_user_by_id(user["id"], {"password": password})
    st.session_state.admin_flash = (
        "success", f"Kata sandi {user['full_name']} sudah diganti. Sampaikan kata sandi baru secara langsung "
                   "(jangan lewat grup), lalu minta pengguna menggantinya bila perlu.")


def _delete_account(user: dict) -> None:
    _require_admin()
    storage = service_client().storage.from_("rekaman-kalam")
    files = storage.list(user["id"]) or []
    if files:
        storage.remove([f"{user['id']}/{f['name']}" for f in files])
    # menghapus akun Auth otomatis menghapus profil, nilai, jurnal, dan keanggotaan kelas (cascade)
    service_client().auth.admin.delete_user(user["id"])
    _emails.clear()
    st.session_state.admin_flash = ("success", f"Akun {user['full_name']} beserta datanya sudah dihapus.")


def _account_actions(me: dict, user: dict) -> None:
    is_self = user["id"] == me["id"]
    st.markdown(f"#### {user['full_name']}")
    st.caption(f"{user['email'] or '-'} · {ROLE_LABEL.get(user['role'], user['role'])} · "
               f"terdaftar {user['created_at'][:10]}")
    if is_self:
        st.info("Ini akun Anda sendiri. Peran dan akun admin sendiri tidak bisa diubah atau dihapus di sini.")
        return

    with st.expander("Ubah peran"):
        current = user["role"] if user["role"] in ASSIGNABLE_ROLES else "guru"
        role = st.selectbox("Peran baru", ASSIGNABLE_ROLES, index=ASSIGNABLE_ROLES.index(current),
                            format_func=ROLE_LABEL.get, key=f"role_{user['id']}")
        if role == "admin":
            st.warning("Admin bisa melihat semua data dan mengubah semua akun. Berikan hanya kepada orang tepercaya.")
        if st.button("Simpan peran", key=f"save_role_{user['id']}", disabled=role == user["role"]):
            _set_role(me, user, role)
            st.rerun()

    with st.expander("Atur ulang kata sandi"):
        st.caption("Untuk pengguna yang lupa kata sandi. Kata sandi baru langsung berlaku.")
        pw = st.text_input(f"Kata sandi baru (minimal {MIN_PASSWORD} karakter)", type="password",
                           key=f"pw_{user['id']}")
        if st.button("Ganti kata sandi", key=f"save_pw_{user['id']}"):
            if len(pw) < MIN_PASSWORD:
                st.error(f"Kata sandi minimal {MIN_PASSWORD} karakter.")
            else:
                _reset_password(user, pw)
                st.rerun()

    with st.expander("Hapus akun"):
        st.error("Menghapus akun **tidak bisa dibatalkan**. Semua nilai, jurnal, rekaman kalām, dan "
                 "keanggotaan kelas pengguna ini ikut terhapus.")
        typed = st.text_input(f"Ketik nama lengkapnya untuk konfirmasi: {user['full_name']}",
                              key=f"del_{user['id']}")
        if st.button("Hapus akun permanen", key=f"do_del_{user['id']}", type="primary",
                     disabled=typed.strip() != user["full_name"].strip()):
            _delete_account(user)
            st.rerun()


def _super_admin_tab(me: dict, profiles: list[dict]) -> None:
    """Daftar super admin, menambah super admin baru, dan mencabut status super admin lain."""
    admins = [p for p in profiles if p["role"] == "admin"]
    others = [p for p in profiles if p["role"] != "admin"]

    ui.section("Super admin saat ini", "shield")
    st.caption("Semua super admin punya hak yang sama: menyetujui guru, mengubah peran, mengatur ulang "
               "kata sandi, dan menghapus akun. Status super admin milik akun Anda sendiri tidak bisa "
               "dicabut di sini, jadi selalu ada minimal satu super admin.")
    for a in admins:
        with st.container(border=True):
            left, right = st.columns([3, 2])
            you = " (Anda)" if a["id"] == me["id"] else ""
            left.markdown(f"**{a['full_name']}**{you} {ui.badge('Super admin', 'active')}<br>"
                          f"<span class='lv-muted'>{a['email'] or '-'}</span>",
                          unsafe_allow_html=True)
            if a["id"] == me["id"]:
                continue
            with right.popover("Cabut status super admin", width="stretch"):
                new_role = st.selectbox("Jadikan", ["guru", "siswa"], format_func=ROLE_LABEL.get,
                                        key=f"demote_role_{a['id']}")
                if st.button(f"Cabut dari {a['full_name']}", key=f"demote_{a['id']}", type="primary"):
                    _set_role(me, a, new_role)
                    st.rerun()

    ui.section("Tambah super admin", "shield")
    if not others:
        st.caption("Semua akun sudah menjadi super admin.")
        return
    st.caption("Akun harus sudah terdaftar di aplikasi. Minta orangnya mendaftar dulu (sebagai siswa), "
               "lalu pilih akunnya di sini.")
    by_id = {p["id"]: p for p in others}
    uid = st.selectbox(
        "Pilih akun", list(by_id), index=None, placeholder="Cari nama atau email...",
        format_func=lambda i: f"{by_id[i]['full_name']} — {by_id[i]['email'] or '-'} "
                              f"({ROLE_LABEL.get(by_id[i]['role'], by_id[i]['role'])})",
        key="new_admin")
    sure = st.checkbox("Saya yakin orang ini tepercaya untuk mengelola semua akun dan data.",
                       key="new_admin_sure")
    if st.button("Jadikan super admin", icon=":material/admin_panel_settings:", type="primary", disabled=uid is None or not sure):
        _set_role(me, by_id[uid], "admin")
        st.session_state.admin_flash = (
            "success", f"{by_id[uid]['full_name']} sekarang super admin. Minta dia keluar lalu masuk lagi "
                       "agar menu admin muncul.")
        st.rerun()


def kelola_akun() -> None:
    me = _require_admin()
    ui.page_header("Kelola Akun", "Atur peran akun, super admin, dan kelas.", icon_name="users", eyebrow="Super admin")

    flash = st.session_state.pop("admin_flash", None)
    if flash:
        getattr(st, flash[0])(flash[1])

    profiles = (user_client().table("profiles")
                .select("id, full_name, role, xp, current_streak, last_active_date, created_at")
                .order("created_at", desc=True).execute().data)
    emails = _emails()
    for p in profiles:
        p["email"] = emails.get(p["id"], "")

    counts = {r: sum(1 for p in profiles if p["role"] == r) for r in ROLE_LABEL}
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total akun", len(profiles))
    c2.metric("Siswa", counts["siswa"])
    c3.metric("Guru", counts["guru"], help=f"{counts['guru_menunggu']} menunggu persetujuan")
    c4.metric("Super admin", counts["admin"])

    tab_akun, tab_admin, tab_kelas = st.tabs([":material/manage_accounts: Akun", ":material/shield_person: Super admin", ":material/school: Semua kelas"])

    with tab_akun:
        f1, f2 = st.columns([1, 2])
        role_filter = f1.selectbox("Peran", ["semua", *ROLE_LABEL],
                                   format_func=lambda r: "Semua" if r == "semua" else ROLE_LABEL[r])
        query = f2.text_input("Cari nama atau email").strip().lower()
        shown = [p for p in profiles
                 if (role_filter == "semua" or p["role"] == role_filter)
                 and (not query or query in p["full_name"].lower() or query in p["email"].lower())]

        st.dataframe(pd.DataFrame([{
            "Nama": p["full_name"], "Email": p["email"], "Peran": ROLE_LABEL.get(p["role"], p["role"]),
            "Level": g.level_from_xp(p["xp"]), "XP": p["xp"],
            "Terakhir aktif": p.get("last_active_date") or "-", "Terdaftar": p["created_at"][:10],
        } for p in shown]), hide_index=True, width="stretch")

        if shown:
            by_id = {p["id"]: p for p in shown}
            uid = st.selectbox("Pilih akun untuk dikelola", list(by_id),
                               format_func=lambda i: f"{by_id[i]['full_name']} — {by_id[i]['email']}")
            with st.container(border=True):
                _account_actions(me, by_id[uid])
        else:
            st.caption("Tidak ada akun yang cocok.")

    with tab_admin:
        _super_admin_tab(me, profiles)

    with tab_kelas:
        try:
            classes = (user_client().table("classes")
                       .select("name, join_code, created_at, teacher_id, class_members(count)")
                       .order("created_at").execute().data)
        except Exception as exc:
            st.error("Daftar kelas tidak bisa dibaca. Jika detail di bawah menyebut "
                     "\"infinite recursion\", jalankan file supabase/003_perbaikan_kelas.sql "
                     "di Supabase → SQL Editor.")
            with st.expander("Detail teknis"):
                st.code(f"{type(exc).__name__}: {exc}")
            return
        names = {p["id"]: p["full_name"] for p in profiles}
        if not classes:
            st.caption("Belum ada kelas.")
        else:
            st.dataframe(pd.DataFrame([{
                "Kelas": c["name"], "Guru": names.get(c["teacher_id"], "-"), "Kode": c["join_code"],
                "Siswa": c["class_members"][0]["count"] if c.get("class_members") else 0,
                "Dibuat": c["created_at"][:10],
            } for c in classes]), hide_index=True, width="stretch")
