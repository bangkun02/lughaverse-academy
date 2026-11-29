"""Halaman masuk dan daftar (untuk pengunjung yang belum login)."""

import streamlit as st

from lughaverse import auth, db, ui


def _show_error(message: str) -> None:
    st.error(message)
    detail = st.session_state.pop("auth_error_detail", None)
    if detail:
        with st.expander("Detail teknis (untuk admin)"):
            st.code(detail)


def render() -> None:
    _, mid, _ = st.columns([1, 2, 1])
    with mid:
        problem = db.schema_problem()
        if problem:
            st.error(problem)
        ui.arabic("اَللُّغَةُ الْعَرَبِيَّةُ", size="2rem", center=True)
        st.markdown("<h2 style='text-align:center;margin-top:0'>Lughaverse Academy</h2>",
                    unsafe_allow_html=True)
        st.caption("Belajar bahasa Arab kelas X MA dengan cara yang seru dan menantang.")

        masuk, daftar_siswa, daftar_guru = st.tabs(["Masuk", "Daftar sebagai siswa", "Daftar sebagai guru"])

        with masuk:
            with st.form("form_masuk"):
                email = st.text_input("Email")
                password = st.text_input("Kata sandi", type="password")
                remember = st.checkbox("Ingat saya di perangkat ini", value=True,
                                       help="Tetap masuk selama 30 hari walaupun halaman ditutup. "
                                            "Jangan dicentang di komputer bersama (lab, warnet).")
                if st.form_submit_button("Masuk", type="primary", width="stretch"):
                    error = auth.sign_in(email, password, remember=remember)
                    if error:
                        _show_error(error)
                    else:
                        st.rerun()

        with daftar_siswa:
            with st.form("form_daftar_siswa"):
                name = st.text_input("Nama lengkap")
                email = st.text_input("Email", key="email_siswa")
                password = st.text_input(f"Kata sandi (minimal {auth.MIN_PASSWORD} karakter)",
                                         type="password", key="pw_siswa")
                if st.form_submit_button("Daftar", type="primary", width="stretch"):
                    error = auth.sign_up(email, password, name, as_teacher=False)
                    if error:
                        _show_error(error)
                    else:
                        st.rerun()

        with daftar_guru:
            st.info("Akun guru perlu disetujui oleh admin sebelum bisa dipakai. "
                    "Anda akan menerima email setelah pengajuan diproses.")
            with st.form("form_daftar_guru"):
                name = st.text_input("Nama lengkap (beserta gelar)")
                email = st.text_input("Email", key="email_guru")
                password = st.text_input(f"Kata sandi (minimal {auth.MIN_PASSWORD} karakter)",
                                         type="password", key="pw_guru")
                school = st.text_input("Nama madrasah")
                note = st.text_area("Catatan untuk admin (misalnya NIP atau kelas yang diajar)")
                if st.form_submit_button("Ajukan akun guru", type="primary", width="stretch"):
                    if not school.strip():
                        st.error("Nama madrasah wajib diisi.")
                    else:
                        error = auth.sign_up(email, password, name, as_teacher=True,
                                             school_name=school, note=note)
                        if error:
                            _show_error(error)
                        else:
                            st.rerun()
