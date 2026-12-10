"""Uji halaman Kelola Akun (admin) dengan Supabase tiruan."""

from streamlit.testing.v1 import AppTest


def _app(role: str = "admin", second_admin: bool = False):
    def script(role, second_admin):
        from types import SimpleNamespace

        import streamlit as st

        log = st.session_state.setdefault("log", [])
        profiles = [
            {"id": "a1", "full_name": "Pak Admin", "role": "admin", "xp": 0, "current_streak": 0,
             "last_active_date": None, "created_at": "2026-11-01T00:00:00+00:00"},
            {"id": "s2", "full_name": "Budi Santoso", "role": "siswa", "xp": 350, "current_streak": 2,
             "last_active_date": "2026-11-29", "created_at": "2026-11-20T00:00:00+00:00"},
            {"id": "g3", "full_name": "Bu Aminah", "role": "guru_menunggu", "xp": 0, "current_streak": 0,
             "last_active_date": None, "created_at": "2026-11-25T00:00:00+00:00"},
        ]
        if second_admin:
            profiles[1] = dict(profiles[1], role="admin")
        data = {"profiles": profiles, "classes": [
            {"name": "X-1", "join_code": "ABC123", "created_at": "2026-11-02T00:00:00+00:00",
             "teacher_id": "g3", "class_members": [{"count": 3}]}]}

        class Query:
            def __init__(self, table):
                self.table = table

            def __getattr__(self, name):
                return lambda *a, **k: self

            def update(self, values):
                log.append(("update", self.table, values))
                return self

            def execute(self):
                return SimpleNamespace(data=data.get(self.table, []))

        class Storage:
            def from_(self, bucket):
                return self

            def list(self, path):
                return [{"name": "rekaman1.ogg"}]

            def remove(self, paths):
                log.append(("remove", paths))

        class Admin:
            def list_users(self, page=None, per_page=None):
                return [SimpleNamespace(id="a1", email="admin@contoh.id"),
                        SimpleNamespace(id="s2", email="budi@contoh.id"),
                        SimpleNamespace(id="g3", email="aminah@contoh.id")]

            def update_user_by_id(self, uid, attrs):
                log.append(("password", uid, attrs))

            def delete_user(self, uid):
                log.append(("delete", uid))

        client = SimpleNamespace(table=Query, storage=Storage(), auth=SimpleNamespace(admin=Admin()))

        import views.admin as admin
        me = dict(profiles[0], role=role)
        admin.current_profile = lambda refresh=False: me
        admin.user_client = lambda: client
        admin.service_client = lambda: client
        admin.kelola_akun()

    return AppTest.from_function(script, args=(role, second_admin), default_timeout=30)


def test_lists_accounts_with_emails_and_counts():
    at = _app().run()
    assert not at.exception
    metrics = {m.label: m.value for m in at.metric}
    assert metrics["Total akun"] == "3" and metrics["Siswa"] == "1" and metrics["Super admin"] == "1"
    table = at.dataframe[0].value
    assert "budi@contoh.id" in list(table["Email"])
    assert "Guru (menunggu)" in list(table["Peran"])


def test_admin_cannot_modify_own_account():
    at = _app().run()
    box = next(s for s in at.selectbox if s.label == "Pilih akun untuk dikelola")
    box.set_value("a1").run()
    assert any("akun Anda sendiri" in i.value for i in at.info)
    assert not any(b.label == "Hapus akun permanen" for b in at.button)


def test_reset_password():
    at = _app().run()
    next(s for s in at.selectbox if s.label == "Pilih akun untuk dikelola").set_value("s2").run()
    at.text_input(key="pw_s2").set_value("pendek").run()
    at.button(key="save_pw_s2").click().run()
    assert any("minimal" in e.value for e in at.error)
    assert not any(x[0] == "password" for x in at.session_state["log"])
    at.text_input(key="pw_s2").set_value("rahasia123").run()
    at.button(key="save_pw_s2").click().run()
    assert ("password", "s2", {"password": "rahasia123"}) in at.session_state["log"]


def test_change_pending_teacher_to_guru_also_approves_request():
    at = _app().run()
    next(s for s in at.selectbox if s.label == "Pilih akun untuk dikelola").set_value("g3").run()
    at.button(key="save_role_g3").click().run()      # peran default yang dipilih: guru
    log = at.session_state["log"]
    assert ("update", "profiles", {"role": "guru"}) in log
    assert any(x[0] == "update" and x[1] == "teacher_requests" and x[2]["status"] == "disetujui" for x in log)


def test_delete_requires_typed_name_and_removes_recordings():
    at = _app().run()
    next(s for s in at.selectbox if s.label == "Pilih akun untuk dikelola").set_value("s2").run()
    assert at.button(key="do_del_s2").disabled
    at.text_input(key="del_s2").set_value("Budi Santoso").run()
    at.button(key="do_del_s2").click().run()
    log = at.session_state["log"]
    assert ("remove", ["s2/rekaman1.ogg"]) in log
    assert ("delete", "s2") in log


def test_non_admin_is_blocked():
    at = _app(role="guru").run()
    assert any("hanya untuk admin" in e.value for e in at.error)
    assert not at.dataframe


def test_super_admin_tab_promotes_account_after_confirmation():
    at = _app().run()
    assert any("Pak Admin" in m.value and "(Anda)" in m.value for m in at.markdown)
    add = next(b for b in at.button if "Jadikan super admin" in b.label)
    assert add.disabled                                        # belum memilih akun dan belum yakin
    at.selectbox(key="new_admin").set_value("s2")
    at.checkbox(key="new_admin_sure").check()
    at.run()
    next(b for b in at.button if "Jadikan super admin" in b.label).click().run()
    assert not at.exception
    assert ("update", "profiles", {"role": "admin"}) in at.session_state["log"]
    assert any("sekarang super admin" in s.value for s in at.success)


def test_super_admin_can_demote_another_admin_but_not_self():
    at = _app(second_admin=True).run()
    assert not at.exception
    assert [b.key for b in at.button if b.key and b.key.startswith("demote_")] == ["demote_s2"]
    at.selectbox(key="demote_role_s2").set_value("siswa")
    at.button(key="demote_s2").click().run()
    assert ("update", "profiles", {"role": "siswa"}) in at.session_state["log"]
