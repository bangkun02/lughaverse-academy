"""Registri halaman, agar satu halaman bisa berpindah ke halaman lain (st.switch_page)
tanpa saling import dengan app.py."""

import streamlit as st

PAGES: dict[str, "st.Page"] = {}


def go(name: str, **state) -> None:
    """Simpan nilai ke session_state (mis. world_id), lalu pindah halaman."""
    for key, value in state.items():
        st.session_state[key] = value
    st.switch_page(PAGES[name])
