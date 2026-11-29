"""Membaca dan memeriksa file materi di folder content/."""

from pathlib import Path

import yaml

CONTENT_DIR = Path(__file__).resolve().parent.parent / "content"

MAHARAH = {"istima", "kalam", "qiraah", "kitabah"}
QUESTION_TYPES = {"pilihan_ganda", "benar_salah", "isian", "susun_kata", "jodohkan", "rekam_suara"}


def _read_yaml(path: Path):
    with path.open(encoding="utf-8") as f:
        return yaml.safe_load(f)


def load_worlds(content_dir: Path = CONTENT_DIR) -> list[dict]:
    """Daftar 6 World sesuai urutan buka-kunci."""
    return _read_yaml(content_dir / "worlds.yaml")


def load_world(world_id: int, content_dir: Path = CONTENT_DIR) -> dict | None:
    """Isi satu World (materi + latihan), atau None jika file belum dibuat."""
    path = content_dir / f"world{world_id:02d}.yaml"
    return _read_yaml(path) if path.exists() else None


def required_activity_ids(world: dict | None) -> list[str]:
    """Latihan wajib di satu World (yang menentukan buka-kunci World berikutnya).
    Latihan bertanda `opsional: true` adalah latihan tambahan: tetap memberi XP, tetapi tidak wajib."""
    return [a["id"] for a in ((world or {}).get("latihan") or []) if not a.get("opsional")]


def all_activities(content_dir: Path = CONTENT_DIR) -> list[dict]:
    """Semua latihan dari semua World: [{id, world_id, maharah, judul, opsional}] sesuai urutan World."""
    result = []
    for w in load_worlds(content_dir):
        world = load_world(w["id"], content_dir) or {}
        for act in world.get("latihan") or []:
            result.append({"id": act["id"], "world_id": w["id"], "maharah": act["maharah"],
                           "judul": act["judul"], "opsional": bool(act.get("opsional"))})
    return result


def validate_world(world: dict) -> list[str]:
    """Mengembalikan daftar masalah di file World. Daftar kosong = file siap dipakai."""
    errors: list[str] = []
    seen_ids: set[str] = set()

    def check_id(item_id: str | None, where: str) -> None:
        if not item_id:
            errors.append(f"{where}: tidak punya id")
        elif item_id in seen_ids:
            errors.append(f"{where}: id '{item_id}' dipakai lebih dari sekali")
        else:
            seen_ids.add(item_id)

    for i, m in enumerate(world.get("materi", []), 1):
        check_id(m.get("id"), f"materi ke-{i}")

    for i, act in enumerate(world.get("latihan", []), 1):
        where = f"latihan '{act.get('id', i)}'"
        check_id(act.get("id"), f"latihan ke-{i}")
        if act.get("maharah") not in MAHARAH:
            errors.append(f"{where}: maharah harus salah satu dari {sorted(MAHARAH)}")
        soal = act.get("soal") or []
        if not soal:
            errors.append(f"{where}: belum ada soal")
        q_ids: set[str] = set()
        for j, q in enumerate(soal, 1):
            qwhere = f"{where}, soal ke-{j}"
            qid = q.get("id")
            if not qid:
                errors.append(f"{qwhere}: tidak punya id")
            elif qid in q_ids:
                errors.append(f"{qwhere}: id soal '{qid}' ganda")
            else:
                q_ids.add(qid)

            qtype = q.get("tipe")
            if qtype not in QUESTION_TYPES:
                errors.append(f"{qwhere}: tipe '{qtype}' tidak dikenal")
                continue
            if qtype == "rekam_suara":
                if not q.get("perintah"):
                    errors.append(f"{qwhere}: soal kalām butuh 'perintah'")
                continue
            if "jawaban" not in q:
                errors.append(f"{qwhere}: belum ada kunci 'jawaban'")
                continue
            if qtype == "pilihan_ganda":
                pilihan = q.get("pilihan") or []
                if len(pilihan) < 2:
                    errors.append(f"{qwhere}: pilihan ganda butuh minimal 2 pilihan")
                elif not isinstance(q["jawaban"], int) or not 0 <= q["jawaban"] < len(pilihan):
                    errors.append(f"{qwhere}: 'jawaban' harus nomor urut pilihan (mulai dari 0)")
            if qtype == "jodohkan" and not isinstance(q["jawaban"], dict):
                errors.append(f"{qwhere}: kunci jodohkan harus berupa pasangan kiri: kanan")
    return errors
