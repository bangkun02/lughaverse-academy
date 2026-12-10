"""Aturan gamifikasi: XP, level, Dinar, streak, dan buka-kunci World.

Angka-angka di bawah mengikuti docs/rancangan-teknis.md bagian 5.
XP dan Dinar hanya untuk motivasi, bukan nilai akademik.
"""

from datetime import date, datetime, timedelta, timezone

XP_PER_CORRECT = 10
XP_COMPLETION_BONUS = 20
KALAM_MAX_XP = 50
MINIGAME_XP_PER_CORRECT = 5
MINIGAME_DAILY_XP_CAP = 50
XP_PER_DINAR = 10
LEVEL_STEP = 100
WORLD_PASS_SCORE = 75    # nilai World minimal (rata-rata latihan wajib) untuk membuka World berikutnya
UNLOCK_MIN_SCORE = WORLD_PASS_SCORE   # batas "tuntas" per latihan (penanda ✅), disamakan agar tidak membingungkan

WIB = timezone(timedelta(hours=7))  # Indonesia tidak memakai jam musim panas


def today_wib(now: datetime | None = None) -> date:
    """Tanggal hari ini menurut WIB (dipakai untuk streak)."""
    now = now or datetime.now(timezone.utc)
    return now.astimezone(WIB).date()


# ---------- Level ----------

def xp_for_level(level: int) -> int:
    """XP minimum untuk mencapai `level`. Level 1 = 0, 2 = 100, 3 = 300, 4 = 600, ..."""
    if level < 1:
        raise ValueError("Level dimulai dari 1")
    return LEVEL_STEP * (level - 1) * level // 2


def level_from_xp(xp: int) -> int:
    level = 1
    while xp >= xp_for_level(level + 1):
        level += 1
    return level


def level_progress(xp: int) -> tuple[int, int, int]:
    """(level, XP yang sudah terkumpul di level ini, XP yang dibutuhkan untuk naik level)."""
    level = level_from_xp(xp)
    start = xp_for_level(level)
    return level, xp - start, xp_for_level(level + 1) - start


# ---------- XP dan Dinar ----------

def activity_xp(correct: int) -> int:
    """XP untuk menyelesaikan satu latihan otomatis."""
    return max(correct, 0) * XP_PER_CORRECT + XP_COMPLETION_BONUS


def attempt_xp(correct: int, previous_best_correct: int | None) -> int:
    """XP untuk satu percobaan latihan, supaya XP tidak bisa 'dipanen' dengan mengulang soal yang sama.

    - Percobaan pertama: XP penuh (benar × 10 + bonus 20).
    - Percobaan ulang: hanya XP untuk jawaban benar yang MELEBIHI rekor sebelumnya, tanpa bonus.
    """
    if previous_best_correct is None:
        return activity_xp(correct)
    return max(0, correct - previous_best_correct) * XP_PER_CORRECT


def kalam_xp(score: float) -> int:
    """XP kalām = skor ÷ 2, maksimal 50."""
    return min(KALAM_MAX_XP, max(0, round(score / 2)))


def kalam_attempt_xp(score: float, previous_best_score: float | None) -> int:
    """XP kalām: penuh pada penilaian pertama, lalu hanya selisih jika rekor skor terlampaui."""
    if previous_best_score is None:
        return kalam_xp(score)
    return max(0, kalam_xp(score) - kalam_xp(previous_best_score))


def minigame_xp(correct: int, xp_already_today: int) -> int:
    """XP mini-game, dibatasi 50 XP per hari."""
    remaining = max(0, MINIGAME_DAILY_XP_CAP - xp_already_today)
    return min(max(correct, 0) * MINIGAME_XP_PER_CORRECT, remaining)


def dinar_for_xp(xp: int) -> int:
    """1 Dinar untuk setiap 10 XP yang didapat dari satu aktivitas."""
    return max(xp, 0) // XP_PER_DINAR


# ---------- Streak ----------

def displayed_streak(current_streak: int, last_active: date | None, today: date) -> int:
    """Streak yang ditampilkan. Database hanya memperbarui streak saat siswa beraktivitas,
    jadi jika kemarin dan hari ini tidak ada aktivitas, streak dianggap sudah putus (0)."""
    if last_active is None:
        return 0
    if last_active >= today - timedelta(days=1):
        return current_streak
    return 0


# ---------- Buka-kunci World ----------

def world_score(activity_ids: list[str], best_scores: dict[str, float]) -> float:
    """Nilai World = rata-rata skor terbaik semua latihan wajib; latihan belum dikerjakan = 0."""
    if not activity_ids:
        return 0.0
    return round(sum(best_scores.get(aid, 0) for aid in activity_ids) / len(activity_ids), 1)


def world_statuses(
    world_ids: list[int],
    activities_by_world: dict[int, list[str]],
    best_scores: dict[str, float],
) -> dict[int, str]:
    """Status tiap World: 'selesai', 'terbuka', atau 'terkunci'.

    - World pertama selalu terbuka.
    - World selesai jika nilai World (rata-rata skor terbaik semua latihan wajib) ≥ 75.
    - World berikutnya terbuka hanya jika World sebelumnya selesai.
    - World tanpa latihan (materi belum diisi) tidak pernah dianggap selesai.
    """
    statuses: dict[int, str] = {}
    previous_done = True
    for wid in world_ids:
        activities = activities_by_world.get(wid, [])
        done = bool(activities) and world_score(activities, best_scores) >= WORLD_PASS_SCORE
        if not previous_done:
            statuses[wid] = "terkunci"
        else:
            statuses[wid] = "selesai" if done else "terbuka"
        previous_done = previous_done and done
    return statuses


def next_step(
    activities: list[dict],
    current_id: str,
    best_scores: dict[str, float],
    world_passed: bool,
) -> tuple[str, str | None]:
    """Tujuan tombol "lanjut" setelah satu latihan selesai.

    `activities`: latihan World ini sesuai urutan di file materi ({id, opsional?}).
    Hasil:
      ("world", None)    — semua latihan wajib sudah dikerjakan dan nilai World lulus → buka World berikutnya
      ("latihan", id)    — latihan berikutnya: latihan wajib sesudah latihan ini yang belum dikerjakan,
                           lalu (dari awal) yang belum dikerjakan, lalu yang skornya < 75 (terendah dulu)
      ("menu", None)     — tidak ada saran lain (mis. tinggal latihan ini yang perlu diulang)
    """
    required = [a["id"] for a in activities if not a.get("opsional")]
    if world_passed and all(aid in best_scores for aid in required):
        return "world", None
    pos = next((i for i, aid in enumerate(required) if aid == current_id), -1)
    ordered = required[pos + 1:] + required[:pos + 1] if pos >= 0 else required
    for aid in ordered:
        if aid != current_id and aid not in best_scores:
            return "latihan", aid
    weak = sorted((best_scores[aid], i) for i, aid in enumerate(ordered)
                  if aid != current_id and best_scores[aid] < UNLOCK_MIN_SCORE)
    if weak:
        return "latihan", ordered[weak[0][1]]
    return "menu", None
