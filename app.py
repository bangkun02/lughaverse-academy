"""Lughaverse Academy — pintu masuk aplikasi Streamlit.

Jalankan di komputer:  streamlit run app.py
"""

import streamlit as st

st.set_page_config(page_title="Lughaverse Academy", page_icon=":material/auto_stories:", layout="wide")

from lughaverse import auth, db, nav, ui  # noqa: E402  (set_page_config harus dipanggil paling awal)
from views import admin, auth_page, guru, latihan, minigame, siswa, world  # noqa: E402

ROLE_LABEL = {"siswa": "Siswa", "guru_menunggu": "Guru (menunggu)", "guru": "Guru", "admin": "Super admin"}


def setup_needed(missing: list[str]) -> None:
    ui.page_header("Lughaverse Academy", icon_name="book")
    st.warning("Aplikasi belum terhubung ke Supabase.")
    st.write("Isi nilai berikut di `.streamlit/secrets.toml` (komputer sendiri) "
             "atau di **Settings → Secrets** (Streamlit Cloud):")
    st.code("\n".join(missing))
    st.caption("Panduan lengkap: docs/panduan-setup.md")


def pages_for(role: str) -> list:
    if role == "siswa":
        nav.PAGES.update(
            beranda=st.Page(siswa.beranda, title="Beranda", icon=":material/home:",
                            url_path="beranda", default=True),
            peta=st.Page(siswa.peta_world, title="Peta World", icon=":material/map:", url_path="peta"),
            minigame=st.Page(minigame.render, title="Mini-game", icon=":material/sports_esports:",
                             url_path="minigame"),
            jurnal=st.Page(siswa.jurnal, title="Jurnal", icon=":material/menu_book:", url_path="jurnal"),
            kelas=st.Page(siswa.kelas, title="Kelasku", icon=":material/groups:", url_path="kelas"),
            world=st.Page(world.render, title="World", url_path="world", visibility="hidden"),
            latihan=st.Page(latihan.render, title="Latihan", url_path="latihan", visibility="hidden"),
        )
        return list(nav.PAGES.values())
    if role == "guru":
        return [
            st.Page(guru.dashboard, title="Dashboard", icon=":material/monitoring:",
                    url_path="dashboard", default=True),
            st.Page(guru.kelas, title="Kelas Saya", icon=":material/groups:", url_path="kelas"),
        ]
    if role == "admin":
        return [
            st.Page(admin.pengajuan_guru, title="Pengajuan Guru", icon=":material/how_to_reg:",
                    url_path="pengajuan-guru", default=True),
            st.Page(admin.kelola_akun, title="Kelola Akun", icon=":material/manage_accounts:",
                    url_path="kelola-akun"),
        ]
    # guru_menunggu
    return [st.Page(guru.menunggu, title="Status Akun", icon=":material/hourglass_top:",
                    url_path="status", default=True)]


def sidebar(profile: dict) -> None:
    with st.sidebar:
        ui.user_card(profile, ROLE_LABEL.get(profile["role"], profile["role"]))
        if st.button("Keluar", icon=":material/logout:", width="stretch"):
            auth.sign_out()
            st.rerun()


def main() -> None:
    ui.setup()
    st.logo(str(ui.IMG_DIR / "logo_wide.svg"), size="large", icon_image=str(ui.IMG_DIR / "logo.svg"))

    missing = db.missing_secrets()
    if missing:
        setup_needed(missing)
        return

    session = auth.restore_session()        # pulihkan login dari cookie & perbarui token
    profile = auth.current_profile()
    auth.sync_cookie(session)               # simpan/hapus cookie login di browser
    if profile is None and st.session_state.get("profile_error"):
        ui.page_header("Lughaverse Academy", icon_name="book")
        st.error(st.session_state.profile_error)
        if st.button("Keluar dan coba lagi"):
            auth.sign_out()
            st.rerun()
        return
    if profile is None:
        st.navigation([st.Page(auth_page.render, title="Masuk", url_path="masuk")],
                      position="hidden").run()
        return

    sidebar(profile)
    st.navigation(pages_for(profile["role"])).run()


if __name__ == "__main__":   # Streamlit menjalankan file ini sebagai __main__
    main()
