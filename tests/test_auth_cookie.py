"""Uji login tersimpan (cookie) memakai klien Supabase tiruan."""

from streamlit.testing.v1 import AppTest


def _app(scenario: str):
    def script(scenario):
        from types import SimpleNamespace

        import streamlit as st

        import lughaverse.auth as auth

        class FakeAuth:
            def __init__(self):
                self.session = st.session_state.get("fake_session")

            def refresh_session(self, token):
                if token == "token-dicabut":
                    raise RuntimeError("Invalid Refresh Token: Already Used")
                self.session = SimpleNamespace(refresh_token="token-baru", user=SimpleNamespace(id="u1"))
                st.session_state.fake_session = self.session
                return SimpleNamespace(session=self.session)

            def get_session(self):
                return st.session_state.get("fake_session")

            def sign_in_with_password(self, creds):
                st.session_state.fake_session = SimpleNamespace(
                    refresh_token="token-login", user=SimpleNamespace(id="u1"))

            def sign_out(self):
                st.session_state.fake_session = None

        client = SimpleNamespace(auth=FakeAuth())
        auth.user_client = lambda: client
        auth._read_cookie = lambda: {"cookie": "token-lama", "cookie_bad": "token-dicabut"}.get(scenario)
        written = st.session_state.setdefault("written", [])
        auth._write_cookie = lambda token: written.append(token)

        if scenario == "login_no_remember" and not st.session_state.get("done"):
            st.session_state.done = True
            auth.sign_in("a@b.c", "rahasia123", remember=False)
        if scenario == "logout" and not st.session_state.get("done"):
            st.session_state.done = True
            auth.sign_in("a@b.c", "rahasia123", remember=True)
            auth.sync_cookie(auth.restore_session())
            auth.sign_out()

        auth.sync_cookie(auth.restore_session())

    return AppTest.from_function(script, args=(scenario,), default_timeout=20)


def test_cookie_restores_session_and_saves_rotated_token():
    at = _app("cookie").run()
    assert not at.exception
    assert at.session_state["remember"] is True
    assert at.session_state["written"] == ["token-baru"]       # token lama sekali pakai, diganti baru
    at.run()                                                   # pemuatan berikutnya: tidak menulis ulang
    assert at.session_state["written"] == ["token-baru"]


def test_revoked_cookie_is_cleared():
    at = _app("cookie_bad").run()
    assert not at.exception
    assert at.session_state["written"] == [None]               # None = hapus cookie
    assert "remember" not in at.session_state


def test_login_without_remember_clears_old_cookie_and_saves_nothing():
    at = _app("login_no_remember").run()
    assert at.session_state["written"] == [None]


def test_logout_clears_cookie_and_does_not_restore():
    at = _app("logout").run()
    assert at.session_state["written"] == ["token-login", None]
    assert at.session_state["cookie_checked"] is True
