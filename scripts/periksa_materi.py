"""Memeriksa semua file materi di content/ dan melaporkan masalah dalam bahasa Indonesia.

Jalankan:  python scripts/periksa_materi.py
Keluar dengan kode 1 jika ada masalah (dipakai oleh pengecekan otomatis GitHub Actions).
Di GitHub Actions, setiap masalah juga ditampilkan sebagai anotasi pada file dan barisnya.
"""

import os
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from lughaverse.content import CONTENT_DIR, validate_world  # noqa: E402

IN_GITHUB = os.environ.get("GITHUB_ACTIONS") == "true"


def report(path: Path, message: str, line: int | None = None) -> None:
    rel = path.relative_to(ROOT).as_posix()
    where = f"{rel}" + (f" baris {line}" if line else "")
    print(f"❌ {where}: {message}")
    if IN_GITHUB:
        loc = f"file={rel}" + (f",line={line}" if line else "")
        print(f"::error {loc}::{message}")


def check_file(path: Path) -> int:
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
    except yaml.YAMLError as exc:
        mark = getattr(exc, "problem_mark", None)
        problem = getattr(exc, "problem", None) or str(exc)
        report(path, f"format YAML rusak ({problem}). Periksa spasi di awal baris dan tanda kutip.",
               mark.line + 1 if mark else None)
        return 1

    if path.name == "worlds.yaml":
        if not isinstance(data, list) or not all(isinstance(w, dict) and "id" in w for w in data):
            report(path, "harus berisi daftar World, masing-masing dengan 'id'.")
            return 1
        return 0

    if not isinstance(data, dict):
        report(path, "isi file harus berupa satu World (id, materi, latihan).")
        return 1
    expected_id = int(path.stem.replace("world", ""))
    problems = []
    if data.get("id") != expected_id:
        problems.append(f"'id' harus {expected_id} (sesuai nama file).")
    problems += validate_world(data)
    for p in problems:
        report(path, p)
    return len(problems)


def main() -> int:
    files = sorted(CONTENT_DIR.glob("*.yaml"))
    errors = sum(check_file(f) for f in files if f.name != "rubrik_kalam.yaml")
    if errors:
        print(f"\nDitemukan {errors} masalah. Perbaiki file di atas, lalu simpan/push lagi.")
        return 1
    print(f"✅ {len(files)} file materi diperiksa, tidak ada masalah.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
