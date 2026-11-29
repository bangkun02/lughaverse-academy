"""Uji halaman Streamlit (World, Latihan, Jurnal) memakai database tiruan, tanpa Supabase sungguhan."""

from streamlit.testing.v1 import AppTest


def _app(page: str, activity_id: str | None = None):
    """Membuat skrip uji: semua akses database diganti tiruan yang mencatat panggilan."""

    def script(page, activity_id):
        import streamlit as st

        class Result:
            def __init__(self, data):
                self.data = data

        class Query:
            def __init__(self, log, table):
                self.log, self.table = log, table

            def __getattr__(self, name):          # select, eq, order, limit, neq, ...
                return lambda *a, **k: self

            def insert(self, row):
                self.log.append(("insert", self.table, row))
                return self

            def execute(self):
                return Result([])

        class Storage:
            def from_(self, bucket):
                return self

            def create_signed_url(self, path, ttl):
                raise RuntimeError("belum diunggah")

        class FakeClient:
            def __init__(self):
                self.log = st.session_state.setdefault("fake_log", [])
                self.storage = Storage()

            def table(self, name):
                return Query(self.log, name)

            def rpc(self, name, params):
                self.log.append(("rpc", name, params))
                updated = {"id": "u1", "xp": params.get("p_xp", 0), "dinar": 0}

                class Call:
                    def execute(self):
                        return Result(updated)
                return Call()

        fake = FakeClient()
        profile = {"id": "u1", "full_name": "Uji", "role": "siswa", "character": "hasan",
                   "xp": 0, "dinar": 0, "current_streak": 0, "last_active_date": None}

        import lughaverse.auth as auth
        import views.latihan as latihan
        import views.siswa as siswa
        import views.world as world
        auth.current_profile = lambda refresh=False: profile
        for mod in (world, latihan, siswa):
            mod.current_profile = auth.current_profile
            mod.user_client = lambda: fake
        latihan.service_client = lambda: fake

        st.session_state.setdefault("world_id", 1)
        if activity_id:
            st.session_state.setdefault("activity_id", activity_id)
        {"world": world.render, "latihan": latihan.render, "jurnal": siswa.jurnal}[page]()

    return AppTest.from_function(script, args=(page, activity_id), default_timeout=30)


def test_world_page_shows_materials_and_exercises():
    at = _app("world").run()
    assert not at.exception
    titles = [e.label for e in at.expander]
    assert any("Kosakata" in t for t in titles)
    assert any("Hiwār 1" in t for t in titles)
    labels = [b.label for b in at.button]
    assert labels.count("Kerjakan") == 6


def test_submitting_exercise_grades_and_saves():
    at = _app("latihan", "w01-kitabah-01").run()
    assert not at.exception
    assert len(at.radio) == 10
    for r in at.radio:          # pilih opsi pertama di semua soal
        r.set_value(r.options[0])
    at.button[-1].click().run()  # tombol "Kirim jawaban"
    assert not at.exception

    log = at.session_state["fake_log"]
    inserts = [x for x in log if x[0] == "insert" and x[1] == "attempts"]
    rpcs = [x for x in log if x[0] == "rpc" and x[1] == "record_activity"]
    assert len(inserts) == 1 and len(rpcs) >= 1
    row = inserts[0][2]
    # Kunci w01-kitabah-01: pilihan pertama benar di soal 1, 5, 8, 10 → 4/10
    assert row["score"] == 40.0
    assert row["xp_earned"] == 60           # 4 × 10 + bonus 20 (percobaan pertama)
    assert row["dinar_earned"] == 6
    assert rpcs[0][2]["p_xp"] == 60
    assert any("Skor" in m.label for m in at.metric)


def test_unanswered_questions_are_reported():
    at = _app("latihan", "w01-qiraah-01").run()
    at.button[-1].click().run()
    assert any("belum dijawab" in e.value for e in at.error)
    assert "fake_log" not in at.session_state or not any(
        x[0] == "insert" for x in at.session_state["fake_log"])


def test_kalam_page_shows_coming_soon():
    at = _app("latihan", "w01-kalam-01").run()
    assert not at.exception
    assert any("sedang disiapkan" in i.value for i in at.info)


def test_journal_empty_state():
    at = _app("jurnal").run()
    assert not at.exception
