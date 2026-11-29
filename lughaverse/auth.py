"""Login, pendaftaran, logout, dan profil pengguna yang sedang login."""

import streamlit as st

from lughaverse.db import user_client
from lughaverse.notify import notify_admin_new_teacher

MIN_PASSWORD = 8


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


def sign_in(email: str, password: str) -> str | None:
    """Mengembalikan pesan kesalahan, atau None jika berhasil."""
    try:
        user_client().auth.sign_in_with_password({"email": email.strip(), "password": password})
    except Exception as exc:
        return _friendly_error(exc)
    st.session_state.pop("profile", None)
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
    return None


def sign_out() -> None:
    try:
        user_client().auth.sign_out()
    except Exception:
        pass
    for key in ("profile", "sb_client", "profile_error", "auth_error_detail"):
        st.session_state.pop(key, None)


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
