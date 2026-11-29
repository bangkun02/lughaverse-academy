"""Login, pendaftaran, logout, dan profil pengguna yang sedang login."""

import streamlit as st

from lughaverse.db import user_client
from lughaverse.notify import notify_admin_new_teacher

MIN_PASSWORD = 8


def _friendly_error(exc: Exception) -> str:
    text = str(exc).lower()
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
    for key in ("profile", "sb_client"):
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

    res = client.table("profiles").select("*").eq("id", session.user.id).limit(1).execute()
    profile = res.data[0] if res.data else None
    if profile is not None:
        profile["email"] = session.user.email
    st.session_state.profile = profile
    return profile
