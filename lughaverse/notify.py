"""Email pemberitahuan pendaftaran guru lewat Gmail SMTP (lihat docs/rancangan-teknis.md bagian 3a).

Semua fungsi mengembalikan True jika email terkirim, False jika belum dikonfigurasi atau gagal.
Kegagalan email tidak pernah menghentikan proses pendaftaran atau persetujuan.
"""

import logging
import smtplib
import ssl
from email.message import EmailMessage

from lughaverse.db import secret

log = logging.getLogger(__name__)


def send_email(to: str, subject: str, body: str) -> bool:
    sender = secret("GMAIL_ADDRESS")
    password = secret("GMAIL_APP_PASSWORD")
    if not (sender and password and to):
        log.warning("Email tidak dikirim: GMAIL_ADDRESS / GMAIL_APP_PASSWORD / penerima belum diisi")
        return False

    msg = EmailMessage()
    msg["From"] = f"Lughaverse Academy <{sender}>"
    msg["To"] = to
    msg["Subject"] = subject
    msg.set_content(body)
    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465, context=ssl.create_default_context(), timeout=20) as smtp:
            smtp.login(sender, password.replace(" ", ""))
            smtp.send_message(msg)
        return True
    except (smtplib.SMTPException, OSError) as exc:
        log.warning("Email ke %s gagal: %s", to, exc)
        return False


def _app_url() -> str:
    return secret("APP_URL", "") or ""


def notify_admin_new_teacher(name: str, email: str, school: str | None, note: str | None) -> bool:
    body = (
        "Assalamu'alaikum,\n\n"
        "Ada pengajuan akun guru baru di Lughaverse Academy:\n\n"
        f"  Nama     : {name}\n"
        f"  Email    : {email}\n"
        f"  Madrasah : {school or '-'}\n"
        f"  Catatan  : {note or '-'}\n\n"
        "Silakan login sebagai admin dan buka menu Pengajuan Guru untuk menyetujui atau menolak.\n"
        f"{_app_url()}\n"
    )
    return send_email(secret("ADMIN_EMAIL"), f"[Lughaverse] Pengajuan guru baru: {name}", body)


def notify_teacher_result(to: str, name: str, approved: bool, note: str | None = None) -> bool:
    if approved:
        subject = "[Lughaverse] Akun guru Anda sudah aktif"
        body = (
            f"Assalamu'alaikum {name},\n\n"
            "Pengajuan akun guru Anda di Lughaverse Academy telah disetujui.\n"
            "Silakan login untuk mulai membuat kelas dan memantau perkembangan siswa.\n\n"
            f"{_app_url()}\n"
        )
    else:
        subject = "[Lughaverse] Pengajuan akun guru belum dapat disetujui"
        body = (
            f"Assalamu'alaikum {name},\n\n"
            "Mohon maaf, pengajuan akun guru Anda di Lughaverse Academy belum dapat disetujui.\n"
            + (f"\nAlasan: {note}\n" if note else "")
            + "\nSilakan hubungi admin jika ada pertanyaan.\n"
        )
    return send_email(to, subject, body)
