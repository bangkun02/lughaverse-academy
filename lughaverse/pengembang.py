"""Data profil pengembang (content/pengembang.yaml) dan tautan kontaknya."""

import re
from pathlib import Path
from urllib.parse import quote

import yaml

PATH = Path(__file__).resolve().parent.parent / "content" / "pengembang.yaml"
WA_GREETING = "Assalamu'alaikum, saya ingin bertanya tentang Lughaverse Academy."


def load(path: Path | None = None) -> dict | None:
    """Profil pengembang, atau None jika nama belum diisi (kartu tidak ditampilkan)."""
    path = path or PATH
    if not path.exists():
        return None
    with path.open(encoding="utf-8") as f:
        data = yaml.safe_load(f) or {}
    data = {k: str(v).strip() for k, v in data.items() if v is not None}
    return data if data.get("nama") else None


def whatsapp_number(raw: str) -> str:
    """Nomor WhatsApp dalam format internasional tanpa '+': 0812-3456 → 628123456."""
    digits = re.sub(r"\D", "", raw or "")
    if digits.startswith("0"):
        digits = "62" + digits[1:]
    return digits


def whatsapp_link(raw: str) -> str | None:
    number = whatsapp_number(raw)
    return f"https://wa.me/{number}?text={quote(WA_GREETING)}" if len(number) >= 9 else None


def instagram_handle(raw: str) -> str:
    handle = (raw or "").strip()
    handle = re.sub(r"^(https?://)?(www\.)?instagram\.com/", "", handle).strip("/@ ")
    return handle


def instagram_link(raw: str) -> str | None:
    handle = instagram_handle(raw)
    return f"https://instagram.com/{handle}" if re.fullmatch(r"[A-Za-z0-9._]{1,30}", handle) else None
