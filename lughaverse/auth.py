"""Login, pendaftaran, logout, profil pengguna, dan login yang tetap tersimpan (cookie).

Login tersimpan: setelah masuk dengan "Ingat saya", refresh token Supabase disimpan di cookie
browser selama 30 hari. Saat halaman dibuka ulang, token itu dipakai untuk memulihkan sesi.
Refresh token Supabase sekali pakai, jadi setiap kali token diperbarui, cookie ikut diperbarui.
"""

import re

import streamlit as st

from lughaverse.db import user_client
from lughaverse.notify import notify_admin_new_teacher

MIN_PASSWORD = 8
COOKIE_NAME = "lv_rt"
COOKIE_MAX_AGE = 30 * 24 * 3600
_SAFE_TOKEN = re.compile(r"^[A-Za-z0-9_\-.]{4,1024}$")


# ---------------------------------------------------------------- cookie & sesi

def _write_cookie(token: str | None) -> None:
    """Menulis (atau menghapus, jika token None) cookie login lewat JavaScript di browser."""
    if token is not None and not _SAFE_TOKEN.match(token):
        return
    value, max_age = (token, COOKIE_MAX_AGE) if token else ("", 0)
    st.html(
        f"<script>document.cookie = '{COOKIE_NAME}={value}; Max-Age={max_age}; Path=/; "
        "SameSite=Lax; Secure';</script>",
        unsafe_allow_javascript=True,
    )


def _read_cookie() -> str | None:
    return st.context.cookies.get(COOKIE_NAME)


def restore_session():
    """Dipanggil di awal setiap pemuatan halaman.

    - Pemuatan pertama di tab ini: pulihkan login dari cookie (jika ada).
    - Setiap pemuatan: perbarui token jika hampir kedaluwarsa (token berlaku ±1 jam).
    Mengembalikan sesi Supabase, atau None jika tidak login.
    """
    client = user_client()
    if not st.session_state.get("cookie_checked"):
        st.session_state.cookie_checked = True
        token = _read_cookie()
        if token:
            try:
                res = client.auth.refresh_session(token)
                if res.session is not None:
                    st.session_state.remember = True
                else:
                    st.session_state.cookie_action = "clear"
            except Exception:
                # token sudah dipakai, kedaluwarsa, atau akun keluar dari perangkat lain
                st.session_state.cookie_action = "clear"

    try:
        session = client.auth.get_session()
    except Exception:
        session = None
    if session is None:
        st.session_state.pop("profile", None)
    return session


def sync_cookie(session) -> None:
    """Dipanggil setelah restore_session(): simpan refresh token terbaru, atau hapus cookie."""
    if st.session_state.pop("cookie_action", None) == "clear":
        _write_cookie(None)
        st.session_state.pop("rt_written", None)
        return
    if (session is not None and st.session_state.get("remember")
            and session.refresh_token != st.session_state.get("rt_written")):
        _write_cookie(session.refresh_token)
        st.session_state.rt_written = session.refresh_token


def _friendly_error(exc: Exception) -> str:
    """Pesan untuk pengguna. Pesan asli disimpan agar bisa dilihat di 'Detail teknis'."""
    st.session_state.auth_error_detail = f"{type(exc).__name__}: {exc}"
    text = str(exc).lower()
    if "email not confirmed" in text:
        return ("Email belum dikonfirmasi. Admin perlu mematikan 'Confirm email' di Supabase "
                "(Authentication → Sign In / Providers → Email).")
    if "database error saving new user" in text:
        return ("Database belum siap menerima akun baru. Pastikan seluruh supabase/schema.sql "
                "sudah dijalankan di Supabase → SQL Editor.")
    if "signups not allowed" in text or "signup is disabled" in text or "signups are disabled" in text:
        return "Pendaftaran dinonaktifkan di Supabase. Aktifkan 'Allow new users to sign up' di pengaturan Authentication."
    if "invalid api key" in text:
        return "Kunci Supabase salah. Periksa SUPABASE_ANON_KEY di Secrets."
    if "invalid login credentials" in text:
        return "Email atau kata sandi salah."
    if "already registered" in text or "already been registered" in text:
        return "Email ini sudah terdaftar. Silakan masuk."
    if "password" in text and ("short" in text or "least" in text or "weak" in text):
        return f"Kata sandi terlalu lemah. Gunakan minimal {MIN_PASSWORD} karakter."
    if "email" in text and "invalid" in text:
        return "Format email tidak valid."
    if "rate limit" in text or "too many" in text:
        return "Terlalu banyak percobaan. Tunggu beberapa menit lalu coba lagi."
    return "Terjadi kesalahan. Coba lagi beberapa saat lagi."


def sign_in(email: str, password: str, remember: bool = True) -> str | None:
    """Mengembalikan pesan kesalahan, atau None jika berhasil."""
    try:
        user_client().auth.sign_in_with_password({"email": email.strip(), "password": password})
    except Exception as exc:
        return _friendly_error(exc)
    st.session_state.pop("profile", None)
    st.session_state.remember = remember
    if not remember:
        st.session_state.cookie_action = "clear"   # hapus login tersimpan lama di perangkat ini
    return None


def sign_up(
    email: str,
    password: str,
    full_name: str,
    as_teacher: bool,
    school_name: str = "",
    note: str = "",
) -> str | None:
    """Mendaftarkan akun baru. "Confirm email" di Supabase harus dimatikan,
    sehingga pengguna langsung login setelah daftar."""
    if len(password) < MIN_PASSWORD:
        return f"Kata sandi minimal {MIN_PASSWORD} karakter."
    if not full_name.strip():
        return "Nama lengkap wajib diisi."

    data = {"full_name": full_name.strip(), "role": "guru" if as_teacher else "siswa"}
    if as_teacher:
        data |= {"school_name": school_name.strip(), "note": note.strip()}
    try:
        res = user_client().auth.sign_up(
            {"email": email.strip(), "password": password, "options": {"data": data}}
        )
    except Exception as exc:
        return _friendly_error(exc)

    if res.session is None:
        return ("Akun dibuat, tetapi belum bisa langsung masuk. "
                "Admin perlu mematikan 'Confirm email' di pengaturan Supabase.")

    if as_teacher:
        notify_admin_new_teacher(full_name.strip(), email.strip(), school_name, note)
    st.session_state.pop("profile", None)
    st.session_state.remember = True
    return None


def sign_out() -> None:
    """Keluar: sesi dicabut di Supabase dan cookie login di perangkat ini dihapus."""
    try:
        user_client().auth.sign_out()
    except Exception:
        pass
    for key in ("profile", "sb_client", "profile_error", "auth_error_detail", "remember", "rt_written"):
        st.session_state.pop(key, None)
    st.session_state.cookie_checked = True        # jangan pulihkan dari cookie lama
    st.session_state.cookie_action = "clear"


def current_profile(refresh: bool = False) -> dict | None:
    """Profil pengguna yang login (disimpan per sesi), atau None jika belum login."""
    if not refresh and "profile" in st.session_state:
        return st.session_state.profile

    client = user_client()
    try:
        session = client.auth.get_session()
    except Exception:
        session = None
    if session is None:
        st.session_state.pop("profile", None)
        return None

    try:
        res = client.table("profiles").select("*").eq("id", session.user.id).limit(1).execute()
    except Exception as exc:
        st.session_state.profile_error = f"Gagal membaca profil: {exc}"
        return None
    profile = res.data[0] if res.data else None
    if profile is None:
        # Login berhasil tetapi baris profil tidak ada: biasanya akun dibuat
        # sebelum schema.sql dijalankan, sehingga trigger pembuat profil belum ada.
        st.session_state.profile_error = (
            "Login berhasil, tetapi profil akun ini tidak ditemukan di database. "
            "Biasanya karena akun dibuat sebelum supabase/schema.sql dijalankan. "
            "Hapus akun ini di Supabase → Authentication → Users, lalu daftar ulang."
        )
        return None
    st.session_state.pop("profile_error", None)
    profile["email"] = session.user.email
    st.session_state.profile = profile
    return profile
