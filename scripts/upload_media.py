"""Mengunggah media buku (assets/audio/istima/) ke Supabase Storage, bucket `media-buku`.

Cara pakai (di laptop, dari folder proyek):
    python scripts/upload_media.py            # unggah file yang belum ada / ukurannya berbeda
    python scripts/upload_media.py --cek      # hanya menampilkan rencana, tanpa mengunggah

Membutuhkan `.streamlit/secrets.toml` berisi SUPABASE_URL dan SUPABASE_SERVICE_ROLE_KEY.
Aman dijalankan berulang kali: file yang sudah ada dengan ukuran sama dilewati.
"""

import argparse
import mimetypes
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from lughaverse.content import load_world, load_worlds  # noqa: E402

MEDIA_DIR = ROOT / "assets" / "audio" / "istima"
SECRETS = ROOT / ".streamlit" / "secrets.toml"
BUCKET = "media-buku"
MAX_BYTES = 50 * 1024 * 1024   # batas ukuran per file di paket gratis Supabase
CONTENT_TYPES = {".mp3": "audio/mpeg", ".mp4": "video/mp4", ".ogg": "audio/ogg", ".wav": "audio/wav"}


def referenced_media() -> set[str]:
    """Nama file media yang dipakai di materi dan latihan semua World."""
    names = set()
    for w in load_worlds():
        data = load_world(w["id"]) or {}
        for item in [*data.get("materi", []), *data.get("latihan", [])]:
            if item.get("media"):
                names.add(item["media"])
    return names


def plan_uploads(local: dict[str, int], remote: dict[str, int]) -> tuple[list[str], list[str]]:
    """(file yang perlu diunggah, file yang dilewati karena sudah ada dengan ukuran sama)."""
    upload = sorted(name for name, size in local.items() if remote.get(name) != size)
    skip = sorted(name for name, size in local.items() if remote.get(name) == size)
    return upload, skip


def content_type(name: str) -> str:
    return CONTENT_TYPES.get(Path(name).suffix.lower()) or mimetypes.guess_type(name)[0] or "application/octet-stream"


def _client():
    if not SECRETS.exists():
        sys.exit(f"❌ {SECRETS.relative_to(ROOT)} belum ada. Salin dari secrets.toml.example lalu isi kuncinya.")
    secrets = tomllib.loads(SECRETS.read_text(encoding="utf-8"))
    missing = [k for k in ("SUPABASE_URL", "SUPABASE_SERVICE_ROLE_KEY") if not secrets.get(k)]
    if missing:
        sys.exit(f"❌ Isi dulu di secrets.toml: {', '.join(missing)}")

    from supabase import ClientOptions, create_client
    url = secrets["SUPABASE_URL"].strip().rstrip("/").removesuffix("/rest/v1")
    return create_client(url, secrets["SUPABASE_SERVICE_ROLE_KEY"].strip(),
                         options=ClientOptions(storage_client_timeout=300))


def remote_files(storage) -> dict[str, int]:
    files = storage.list(None, {"limit": 1000}) or []
    return {f["name"]: int((f.get("metadata") or {}).get("size") or -1) for f in files}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--cek", action="store_true", help="hanya tampilkan rencana, tanpa mengunggah")
    args = parser.parse_args()

    local = {p.name: p.stat().st_size for p in sorted(MEDIA_DIR.glob("*")) if p.is_file()}
    if not local:
        sys.exit(f"❌ Tidak ada file di {MEDIA_DIR.relative_to(ROOT)}")

    missing = sorted(referenced_media() - set(local))
    if missing:
        print("⚠️  Dipakai di materi tetapi tidak ada di folder assets:", ", ".join(missing))
    too_big = [n for n, s in local.items() if s > MAX_BYTES]
    if too_big:
        sys.exit(f"❌ Melebihi 50 MB (batas paket gratis): {', '.join(too_big)}")

    storage = _client().storage.from_(BUCKET)
    try:
        remote = remote_files(storage)
    except Exception as exc:
        sys.exit(f"❌ Tidak bisa membaca bucket '{BUCKET}'. Sudahkah schema.sql dijalankan? ({exc})")

    upload, skip = plan_uploads(local, remote)
    total_mb = sum(local[n] for n in upload) / 1024 / 1024
    print(f"📦 {len(local)} file lokal · {len(skip)} sudah ada · {len(upload)} akan diunggah ({total_mb:.1f} MB)")
    if args.cek or not upload:
        for name in upload:
            print(f"   - {name} ({local[name] / 1024 / 1024:.1f} MB)")
        print("✅ Semua media sudah ada di Supabase." if not upload else "(mode --cek: tidak ada yang diunggah)")
        return 0

    failed = []
    for i, name in enumerate(upload, 1):
        print(f"[{i}/{len(upload)}] {name} ({local[name] / 1024 / 1024:.1f} MB) ... ", end="", flush=True)
        try:
            storage.upload(name, (MEDIA_DIR / name).read_bytes(),
                           {"content-type": content_type(name), "upsert": "true"})
            print("✅")
        except Exception as exc:
            failed.append(name)
            print(f"❌ {exc}")

    if failed:
        print(f"\n{len(failed)} file gagal. Jalankan ulang skrip ini; file yang sudah berhasil akan dilewati.")
        return 1
    print(f"\n✅ Selesai. {len(upload)} file diunggah ke bucket '{BUCKET}'.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
