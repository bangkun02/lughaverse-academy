"""Koneksi ke Supabase.

- `user_client()`  : satu klien per sesi browser; memakai login pengguna sehingga aturan akses (RLS) berlaku.
- `service_client()`: klien server dengan kunci service role; hanya untuk XP, penilaian kalām, dan urusan admin.
"""

import streamlit as st
from supabase import Client, create_client

REQUIRED_SECRETS = ("SUPABASE_URL", "SUPABASE_ANON_KEY", "SUPABASE_SERVICE_ROLE_KEY")


def secret(name: str, default: str | None = None) -> str | None:
    """Membaca satu nilai dari Secrets Streamlit; None jika file/nilai belum ada."""
    try:
        value = st.secrets.get(name, default)
    except Exception:  # file secrets.toml belum dibuat
        return default
    return value or default


def missing_secrets() -> list[str]:
    return [name for name in REQUIRED_SECRETS if not secret(name)]


def user_client() -> Client:
    if "sb_client" not in st.session_state:
        st.session_state.sb_client = create_client(
            secret("SUPABASE_URL"), secret("SUPABASE_ANON_KEY")
        )
    return st.session_state.sb_client


@st.cache_resource
def service_client() -> Client:
    return create_client(secret("SUPABASE_URL"), secret("SUPABASE_SERVICE_ROLE_KEY"))
