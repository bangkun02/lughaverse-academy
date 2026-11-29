"""Koneksi ke Supabase.

- `user_client()`  : satu klien per sesi browser; memakai login pengguna sehingga aturan akses (RLS) berlaku.
- `service_client()`: klien server dengan kunci service role; hanya untuk XP, penilaian kalām, dan urusan admin.
"""

import streamlit as st
from supabase import Client, ClientOptions, create_client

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


def supabase_url() -> str:
    """Project URL yang dirapikan. Sering tersalin dengan akhiran /rest/v1 atau garis miring."""
    url = (secret("SUPABASE_URL") or "").strip().rstrip("/")
    for suffix in ("/rest/v1", "/auth/v1"):
        if url.endswith(suffix):
            url = url[: -len(suffix)]
    return url


def user_client() -> Client:
    if "sb_client" not in st.session_state:
        # Token TIDAK diperbarui otomatis di latar belakang: pembaruan terjadi saat halaman
        # berjalan, sehingga refresh token baru langsung bisa disimpan ke cookie (lihat auth.py).
        st.session_state.sb_client = create_client(
            supabase_url(), secret("SUPABASE_ANON_KEY").strip(),
            options=ClientOptions(auto_refresh_token=False, persist_session=False),
        )
    return st.session_state.sb_client


@st.cache_resource
def service_client() -> Client:
    return create_client(supabase_url(), secret("SUPABASE_SERVICE_ROLE_KEY").strip())


@st.cache_data(ttl=60, show_spinner=False)
def schema_problem() -> str | None:
    """Memeriksa apakah tabel database sudah dibuat (schema.sql sudah dijalankan).
    Mengembalikan pesan masalah, atau None jika siap."""
    try:
        create_client(supabase_url(), secret("SUPABASE_ANON_KEY").strip()) \
            .table("profiles").select("id").limit(1).execute()
    except Exception as exc:
        text = str(exc)
        if "profiles" in text and ("does not exist" in text or "Could not find" in text
                                   or "PGRST205" in text or "42P01" in text):
            return ("Database belum disiapkan: tabel `profiles` tidak ditemukan. "
                    "Jalankan seluruh isi `supabase/schema.sql` di Supabase → SQL Editor.")
        if "Invalid API key" in text or "401" in text:
            return "Kunci SUPABASE_ANON_KEY tidak cocok dengan proyek di SUPABASE_URL. Periksa Secrets."
        return f"Tidak bisa terhubung ke Supabase. Periksa SUPABASE_URL di Secrets. ({text[:200]})"
    return None
