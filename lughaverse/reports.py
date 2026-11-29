"""Rekap nilai dan progres untuk dashboard guru (fungsi murni, mudah diuji)."""

from datetime import date
from statistics import mean

from lughaverse import gamification as g

MAHARAH = ["istima", "kalam", "qiraah", "kitabah"]
MAHARAH_LABEL = {"istima": "Istimā'", "kalam": "Kalām", "qiraah": "Qirā'ah", "kitabah": "Kitābah"}


def best_scores(attempts: list[dict]) -> dict[str, dict[str, float]]:
    """{id_siswa: {id_latihan: skor terbaik}}."""
    best: dict[str, dict[str, float]] = {}
    for a in attempts:
        per_student = best.setdefault(a["student_id"], {})
        score = float(a["score"])
        per_student[a["activity_id"]] = max(per_student.get(a["activity_id"], 0.0), score)
    return best


def _avg(values: list[float]) -> float | None:
    return round(mean(values), 1) if values else None


def student_rows(
    students: list[dict],
    attempts: list[dict],
    activities: list[dict],
    world_ids: list[int],
    today: date,
) -> list[dict]:
    """Satu baris per siswa. `activities`: [{id, world_id, maharah, judul}] dari file konten."""
    best = best_scores(attempts)
    by_world: dict[int, list[str]] = {}
    for act in activities:
        if not act.get("opsional"):   # latihan tambahan tidak menentukan World selesai
            by_world.setdefault(act["world_id"], []).append(act["id"])
    maharah_of = {act["id"]: act["maharah"] for act in activities}
    last_attempt: dict[str, str] = {}
    for a in attempts:
        if a["completed_at"] > last_attempt.get(a["student_id"], ""):
            last_attempt[a["student_id"]] = a["completed_at"]

    rows = []
    for s in students:
        sb = {aid: sc for aid, sc in best.get(s["id"], {}).items() if aid in maharah_of}
        statuses = g.world_statuses(world_ids, by_world, sb)
        last = s.get("last_active_date")
        row = {
            "id": s["id"],
            "Nama": s["full_name"],
            "Level": g.level_from_xp(s["xp"]),
            "XP": s["xp"],
            "Streak": g.displayed_streak(s["current_streak"],
                                         date.fromisoformat(last) if last else None, today),
            "Terakhir latihan": last_attempt.get(s["id"], "")[:10] or "-",
            "World selesai": sum(1 for st in statuses.values() if st == "selesai"),
            "Latihan selesai": sum(1 for sc in sb.values() if sc >= g.UNLOCK_MIN_SCORE),
            "Rata-rata": _avg(list(sb.values())),
        }
        for m in MAHARAH:
            row[MAHARAH_LABEL[m]] = _avg([sc for aid, sc in sb.items() if maharah_of[aid] == m])
        for wid in world_ids:   # nilai World = rata-rata skor terbaik latihan wajib (yang belum = 0)
            if by_world.get(wid):
                row[f"Nilai W{wid:02d}"] = g.world_score(by_world[wid], sb)
        rows.append(row)
    return sorted(rows, key=lambda r: r["Nama"].lower())


def activity_rows(student_ids: list[str], attempts: list[dict], activities: list[dict]) -> list[dict]:
    """Satu baris per latihan: berapa siswa sudah mengerjakan, rata-rata, dan yang belum lulus."""
    best = best_scores([a for a in attempts if a["student_id"] in set(student_ids)])
    rows = []
    for act in activities:
        scores = [best[sid][act["id"]] for sid in student_ids if act["id"] in best.get(sid, {})]
        rows.append({
            "World": act["world_id"],
            "Maharah": MAHARAH_LABEL[act["maharah"]],
            "Latihan": act["judul"],
            "Sudah mengerjakan": len(scores),
            "Belum mengerjakan": len(student_ids) - len(scores),
            "Rata-rata": _avg(scores),
            f"Skor < {g.UNLOCK_MIN_SCORE}": sum(1 for sc in scores if sc < g.UNLOCK_MIN_SCORE),
        })
    return rows


def class_summary(rows: list[dict], today: date, last_active: dict[str, str | None]) -> dict:
    averages = [r["Rata-rata"] for r in rows if r["Rata-rata"] is not None]
    return {
        "siswa": len(rows),
        "aktif_hari_ini": sum(1 for r in rows if last_active.get(r["id"]) == today.isoformat()),
        "rata_rata": _avg(averages),
        "latihan_selesai": _avg([r["Latihan selesai"] for r in rows]),
    }
