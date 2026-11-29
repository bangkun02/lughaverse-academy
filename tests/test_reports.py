from datetime import date

from lughaverse import reports

TODAY = date(2026, 11, 29)
ACTS = [
    {"id": "w01-a", "world_id": 1, "maharah": "istima", "judul": "A"},
    {"id": "w01-b", "world_id": 1, "maharah": "kalam", "judul": "B"},
    {"id": "w02-a", "world_id": 2, "maharah": "qiraah", "judul": "C"},
]
STUDENTS = [
    {"id": "s1", "full_name": "Budi", "xp": 350, "current_streak": 3, "last_active_date": "2026-11-29"},
    {"id": "s2", "full_name": "aisyah", "xp": 0, "current_streak": 5, "last_active_date": "2026-11-20"},
]
ATTEMPTS = [
    {"student_id": "s1", "activity_id": "w01-a", "score": 50, "completed_at": "2026-11-28T08:00:00"},
    {"student_id": "s1", "activity_id": "w01-a", "score": 90, "completed_at": "2026-11-29T08:00:00"},
    {"student_id": "s1", "activity_id": "w01-b", "score": 70, "completed_at": "2026-11-29T09:00:00"},
    {"student_id": "s1", "activity_id": "lama-dihapus", "score": 10, "completed_at": "2026-11-01T09:00:00"},
]


def test_best_scores_keeps_maximum():
    assert reports.best_scores(ATTEMPTS)["s1"]["w01-a"] == 90


def test_student_rows():
    rows = reports.student_rows(STUDENTS, ATTEMPTS, ACTS, [1, 2], TODAY)
    assert [r["Nama"] for r in rows] == ["aisyah", "Budi"]          # urut abjad tanpa peduli huruf besar
    budi = rows[1]
    assert budi["Level"] == 3 and budi["Streak"] == 3
    assert budi["World selesai"] == 1                # rata-rata W01 (90 + 70) / 2 = 80 ≥ 75
    assert budi["Latihan selesai"] == 1              # hanya 90 yang ≥ 75
    assert budi["Nilai W01"] == 80.0 and budi["Nilai W02"] == 0.0
    assert budi["Rata-rata"] == 80.0                                 # latihan yang sudah dihapus diabaikan
    assert budi["Istimā'"] == 90.0 and budi["Kalām"] == 70.0 and budi["Qirā'ah"] is None
    assert budi["Terakhir latihan"] == "2026-11-29"
    aisyah = rows[0]
    assert aisyah["Streak"] == 0 and aisyah["Rata-rata"] is None and aisyah["Terakhir latihan"] == "-"


def test_optional_activities_do_not_block_world_completion():
    acts = ACTS + [{"id": "w01-x", "world_id": 1, "maharah": "istima", "judul": "X", "opsional": True}]
    rows = reports.student_rows(STUDENTS, ATTEMPTS, acts, [1, 2], TODAY)
    assert rows[1]["World selesai"] == 1                              # Budi tetap menyelesaikan World 01


def test_activity_rows():
    rows = reports.activity_rows(["s1", "s2"], ATTEMPTS, ACTS)
    a = rows[0]
    assert a["Sudah mengerjakan"] == 1 and a["Belum mengerjakan"] == 1 and a["Rata-rata"] == 90.0
    assert rows[2]["Rata-rata"] is None


def test_class_summary():
    rows = reports.student_rows(STUDENTS, ATTEMPTS, ACTS, [1, 2], TODAY)
    s = reports.class_summary(rows, TODAY, {x["id"]: x["last_active_date"] for x in STUDENTS})
    assert s == {"siswa": 2, "aktif_hari_ini": 1, "rata_rata": 80.0, "latihan_selesai": 0.5}
