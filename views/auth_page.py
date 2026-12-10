"""Halaman masuk dan daftar (untuk pengunjung yang belum login)."""

import streamlit as st

import html

from lughaverse import auth, db, pengembang, ui


def _show_error(message: str) -> None:
    st.error(message)
    detail = st.session_state.pop("auth_error_detail", None)
    if detail:
        with st.expander("Detail teknis (untuk admin)"):
            st.code(detail)


def _developer_card() -> None:
    """Kartu profil pengembang: foto, profil singkat, dan kontak (WhatsApp, Instagram)."""
    dev = pengembang.load()
    if dev is None:
        return
    foto = dev.get("foto", "")
    if foto and (ui.IMG_DIR / foto).is_file():
        photo = (f'<div class="lv-dev-photo" role="img" aria-label="Foto {html.escape(dev["nama"])}" '
                 f'style="background-image:url({ui.image_uri(foto)})"></div>')
    else:
        photo = ui.avatar(None, 84, dev["nama"])
    role = f'<div class="lv-dev-role">{html.escape(dev["peran"])}</div>' if dev.get("peran") else ""
    bio = f'<div class="lv-dev-bio">{html.escape(dev["profil"])}</div>' if dev.get("profil") else ""

    with st.container(border=True, key="lv-dev"):
        st.markdown('<div class="lv-head-eyebrow">Profil pengembang</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="lv-dev">{photo}<div><div class="lv-dev-name">{html.escape(dev["nama"])}</div>'
                    f'{role}{bio}</div></div>', unsafe_allow_html=True)
        wa = pengembang.whatsapp_link(dev.get("whatsapp", ""))
        ig = pengembang.instagram_link(dev.get("instagram", ""))
        links = [x for x in (("WhatsApp", wa, ":material/chat:"),
                             (f"Instagram @{pengembang.instagram_handle(dev.get('instagram', ''))}", ig,
                              ":material/photo_camera:")) if x[1]]
        if links:
            for col, (label, url, icon) in zip(st.columns(len(links)), links):
                col.link_button(label, url, icon=icon, width="stretch")


def render() -> None:
    art, mid = st.columns([1, 1.15], gap="large")
    with art:
        st.markdown(
            '<div class="lv-login-art">'
            f'<img src="{ui.image_uri("logo.svg")}" alt="" width="64" height="64" class="lv-login-logo">'
            '<div class="lv-login-brand">Lughaverse<br><span>Academy</span></div>'
            '<div class="lv-hero-ar" lang="ar" dir="rtl" style="text-align:center">اَللُّغَةُ الْعَرَبِيَّةُ</div>'
            f'<div class="lv-login-gate" role="img" aria-label="Ilustrasi gerbang akademi" '
            f'style="background-image:url({ui.image_uri("gerbang.webp")})"></div>'
            '<p>Belajar bahasa Arab kelas X MA dengan cara yang seru dan menantang.</p></div>',
            unsafe_allow_html=True)
    with mid:
        problem = db.schema_problem()
        if problem:
            st.error(problem)
        ui.page_header("Selamat datang", "Masuk atau buat akun untuk mulai belajar.",
                       icon_name="book", eyebrow="Ahlan wa sahlan")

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

    _developer_card()
