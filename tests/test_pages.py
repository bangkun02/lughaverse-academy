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
                self.log, self.table, self.inserted = log, table, None

            def __getattr__(self, name):          # select, eq, order, limit, neq, ...
                return lambda *a, **k: self

            def insert(self, row):
                self.log.append(("insert", self.table, row))
                self.inserted = dict(row, id=len(self.log))
                return self

            def update(self, values):
                self.log.append(("update", self.table, values))
                return self

            def execute(self):
                if self.inserted:
                    return Result([self.inserted])
                return Result(st.session_state.get("fake_data", {}).get(self.table, []))

        class Storage:
            def __init__(self, log):
                self.log = log

            def from_(self, bucket):
                self.bucket = bucket
                return self

            def upload(self, path, data, options):
                self.log.append(("upload", self.bucket, path, options))

            def create_signed_url(self, path, ttl):
                raise RuntimeError("belum diunggah")

        class FakeClient:
            def __init__(self):
                self.log = st.session_state.setdefault("fake_log", [])
                self.storage = Storage(self.log)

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
        import views.guru as guru
        import views.kalam as kalam
        import views.latihan as latihan
        import views.minigame as minigame
        import views.siswa as siswa
        import views.world as world
        auth.current_profile = lambda refresh=False: profile
        for mod in (world, latihan, siswa, kalam, guru, minigame):
            mod.current_profile = auth.current_profile
            mod.user_client = lambda: fake
        for mod in (latihan, kalam, minigame):
            mod.service_client = lambda: fake
        # Uji tidak boleh bergantung pada kunci Groq asli di laptop.
        import lughaverse.kalam_ai as kalam_ai_mod
        kalam_ai_mod.groq_ready = lambda: False

        st.session_state.setdefault("world_id", 1)
        if activity_id:
            st.session_state.setdefault("activity_id", activity_id)

        if page == "kalam_submit":
            # Kirim satu rekaman dengan penilai AI tiruan (sekali saja; st.rerun memicu run ulang)
            import io
            import wave

            import lughaverse.kalam_ai as kalam_ai
            kalam_ai.groq_ready = lambda: True
            kalam_ai.assess = lambda audio, name, q: kalam_ai.KalamResult(
                transcript="اسمي أحمد أنا من باندونج", scores={"isi": 4, "kosakata": 4,
                                                             "tarakib": 3, "kelengkapan": 3},
                total=87.5, feedback="Bagus!", corrections=[], sentence_count=6)
            if not st.session_state.get("sent"):
                st.session_state.sent = True
                buf = io.BytesIO()
                with wave.open(buf, "wb") as w:
                    w.setnchannels(1)
                    w.setsampwidth(2)
                    w.setframerate(16000)
                    w.writeframes(b"\x00\x01" * 16000 * 5)
                recording = type("Rec", (), {"getvalue": lambda s: buf.getvalue()})()
                act = latihan._find_activity(1, "w01-kalam-01")
                kalam._submit_recording(recording, act["soal"][0], act, 1, profile)
            return

        if page == "dashboard":
            st.session_state.fake_data = {
                "classes": [{"id": 7, "name": "X IPA 1", "join_code": "ABC123"}],
                "class_members": [{"student_id": "s1"}, {"student_id": "s2"}],
                "profiles": [
                    {"id": "s1", "full_name": "Budi", "xp": 350, "dinar": 35, "current_streak": 2,
                     "last_active_date": "2026-11-29"},
                    {"id": "s2", "full_name": "Aisyah", "xp": 40, "dinar": 4, "current_streak": 1,
                     "last_active_date": None},
                ],
                "attempts": [
                    {"student_id": "s1", "activity_id": "w01-kitabah-01", "world_id": 1,
                     "maharah": "kitabah", "score": 90, "completed_at": "2026-11-29T01:00:00+00:00"},
                    {"student_id": "s2", "activity_id": "w01-kitabah-01", "world_id": 1,
                     "maharah": "kitabah", "score": 40, "completed_at": "2026-11-28T01:00:00+00:00"},
                ],
                "kalam_submissions": [
                    {"id": 1, "activity_id": "w01-kalam-01", "audio_path": "s1/x.ogg",
                     "transcript": "اسمي بودي", "rubric_scores": {"skor": {"isi": 3}},
                     "total_score": 75, "feedback": "Bagus", "status": "dinilai",
                     "created_at": "2026-11-29T02:00:00+00:00"},
                ],
                "activity_log": [{"title": "Latihan", "xp_delta": 60,
                                  "created_at": "2026-11-29T01:00:00+00:00"}],
            }
            guru.dashboard()
            return

        if page.startswith("world02"):
            st.session_state.world_id = 2
            if page == "world02_unlocked":   # semua latihan World 01 sudah lulus
                from lughaverse.content import load_world
                st.session_state.fake_data = {"attempts": [
                    {"activity_id": a["id"], "score": 80} for a in load_world(1)["latihan"]]}
            world.render()
            return

        if page.startswith("minigame"):
            if page == "minigame_capped":   # sudah dapat 40 XP mini-game hari ini
                st.session_state.fake_data = {"activity_log": [{"xp_delta": 40}]}
            minigame.render()
            return

        {"world": world.render, "latihan": latihan.render, "jurnal": siswa.jurnal}[page]()

    return AppTest.from_function(script, args=(page, activity_id), default_timeout=30)


def test_world_page_shows_materials_and_exercises():
    at = _app("world").run()
    assert not at.exception
    titles = [e.label for e in at.expander]
    assert any("Kosakata" in t for t in titles)
    assert any("Hiwār 1" in t for t in titles)
    labels = [b.label for b in at.button]
    assert labels.count("Kerjakan") == 7          # 6 latihan wajib + 1 latihan tambahan
    assert any("latihan tambahan" in m.value for m in at.markdown)


def test_world02_locked_until_world01_done():
    at = _app("world02_locked").run()
    assert not at.exception
    assert any("terkunci" in w.value for w in at.warning)


def test_world02_opens_after_world01_and_shows_content():
    at = _app("world02_unlocked").run()
    assert not at.exception
    titles = [e.label for e in at.expander]
    assert any("anggota keluarga" in t for t in titles)
    assert any("حُرُوْفُ الْجَرِّ" in t for t in titles)
    assert [b.label for b in at.button].count("Kerjakan") == 9   # 6 wajib + 3 tambahan


def test_submitting_exercise_grades_and_saves():
    at = _app("latihan", "w01-kitabah-01").run()
    assert not at.exception
    assert len(at.radio) == 10
    # Urutan pilihan diacak, jadi jawaban dipilih berdasarkan teks:
    # soal 1–4 dijawab benar, soal 5–10 dijawab salah → 4/10.
    from lughaverse.content import load_world
    soal = next(a for a in load_world(1)["latihan"] if a["id"] == "w01-kitabah-01")["soal"]
    for i, (r, q) in enumerate(zip(at.radio, soal)):
        correct = q["pilihan"][q["jawaban"]]
        r.set_value(correct if i < 4 else next(o for o in r.options if o != correct))
    at.button[-1].click().run()  # tombol "Kirim jawaban"
    assert not at.exception

    log = at.session_state["fake_log"]
    inserts = [x for x in log if x[0] == "insert" and x[1] == "attempts"]
    rpcs = [x for x in log if x[0] == "rpc" and x[1] == "record_activity"]
    assert len(inserts) == 1 and len(rpcs) >= 1
    row = inserts[0][2]
    assert row["score"] == 40.0
    assert row["xp_earned"] == 60           # 4 × 10 + bonus 20 (percobaan pertama)
    assert row["dinar_earned"] == 6
    assert rpcs[0][2]["p_xp"] == 60
    assert any("Skor" in m.label for m in at.metric)


def test_choices_are_shuffled_and_scoped_per_activity():
    orders = set()
    for _ in range(5):
        at = _app("latihan", "w01-istima-01").run()
        assert not at.exception
        orders.add(tuple(at.radio[0].options))
        assert "order_w01-istima-01_q1" in at.session_state      # kunci memuat id latihan
        assert "order_q1" not in at.session_state
    assert len(orders) > 1          # urutan berbeda antar-sesi (jawaban tidak selalu di posisi pertama)


def test_unanswered_questions_are_reported():
    at = _app("latihan", "w01-qiraah-01").run()
    at.button[-1].click().run()
    assert any("belum dijawab" in e.value for e in at.error)
    assert "fake_log" not in at.session_state or not any(
        x[0] == "insert" for x in at.session_state["fake_log"])


def test_kalam_page_without_groq_key_still_allows_recording():
    at = _app("latihan", "w01-kalam-01").run()
    assert not at.exception
    assert any("belum aktif" in i.value for i in at.info)


def test_kalam_submission_uploads_grades_and_rewards():
    at = _app("kalam_submit").run()
    assert not at.exception
    log = at.session_state["fake_log"]

    upload = next(x for x in log if x[0] == "upload")
    assert upload[1] == "rekaman-kalam"
    assert upload[2].startswith("u1/w01-kalam-01_q1_")          # folder milik siswa sendiri

    sub = next(x for x in log if x[0] == "insert" and x[1] == "kalam_submissions")[2]
    assert sub["status"] == "diproses"

    attempt = next(x for x in log if x[0] == "insert" and x[1] == "attempts")[2]
    assert attempt["maharah"] == "kalam" and attempt["score"] == 87.5
    assert attempt["xp_earned"] == 44                           # round(87.5 / 2)

    graded = next(x for x in log if x[0] == "update" and x[1] == "kalam_submissions")[2]
    assert graded["status"] == "dinilai" and graded["total_score"] == 87.5

    rpc = next(x for x in log if x[0] == "rpc")[2]
    assert rpc["p_kind"] == "kalam" and rpc["p_xp"] == 44
    assert at.session_state["kalam_flash"][0] == "success"


def test_teacher_dashboard_shows_class_recap():
    at = _app("dashboard").run()
    assert not at.exception
    metrics = {m.label: m.value for m in at.metric}
    assert metrics["Jumlah siswa"] == "2"
    assert metrics["Rata-rata skor"] == "65.0"                    # (90 + 40) / 2
    table = at.dataframe[0].value
    assert list(table["Nama"]) == ["Aisyah", "Budi"]
    assert list(table["Kitābah"]) == [40.0, 90.0]
    assert len(at.get("download_button")) == 1
    assert any("Keluarkan" in b.label for b in at.button)       # detail siswa tampil


def _play_minigame(page: str, answer_correctly: bool):
    at = _app(page).run()
    assert not at.exception
    assert any("Kosakata hari ini" in m.value for m in at.markdown)
    at.button(key=next(b.key for b in at.button if b.label == "Mulai")).click().run()
    for i in range(10):
        q = at.session_state["minigame_state"]["questions"][i]
        choice = q["jawaban"] if answer_correctly else (q["jawaban"] + 1) % 4
        at.button(key=f"opt_{i}_{choice}").click().run()
        assert not at.exception
        at.button(key=f"next_{i}").click().run()
    return at


def test_minigame_full_round_awards_capped_xp():
    at = _play_minigame("minigame", answer_correctly=True)
    rpc = next(x for x in at.session_state["fake_log"] if x[0] == "rpc")[2]
    assert rpc["p_kind"] == "minigame"
    assert rpc["p_xp"] == 50 and rpc["p_dinar"] == 5          # 10 × 5 XP, batas harian 50
    assert any(m.value == "10 / 10 benar" for m in at.metric)


def test_minigame_respects_daily_cap():
    at = _play_minigame("minigame_capped", answer_correctly=True)
    rpc = next(x for x in at.session_state["fake_log"] if x[0] == "rpc")[2]
    assert rpc["p_xp"] == 10                                    # sisa kuota 50 − 40


def test_minigame_wrong_answers_give_no_xp():
    at = _play_minigame("minigame", answer_correctly=False)
    rpc = next(x for x in at.session_state["fake_log"] if x[0] == "rpc")[2]
    assert rpc["p_xp"] == 0
    infos = [i.value for i in at.info]
    assert any("Belum ada jawaban yang benar" in v for v in infos)
    assert not any("Batas 50 XP" in v for v in infos)


def test_journal_empty_state():
    at = _app("jurnal").run()
    assert not at.exception
