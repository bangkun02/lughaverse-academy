"""Mengganti sandi satu akun Lughaverse dari laptop admin (mis. saat sandi admin terlupa).

Cara pakai (di folder proyek, PowerShell):
    py -3.13 scripts/reset_sandi.py --daftar-admin
    py -3.13 scripts/reset_sandi.py email@contoh.com

(`py -3.13` dipakai karena Streamlit dan Supabase terpasang di Python 3.13 laptop ini.)

Sandi baru diketik langsung di terminal dan tidak tampil di layar. Skrip ini memakai
SUPABASE_SERVICE_ROLE_KEY dari .streamlit/secrets.toml, jadi hanya bisa dijalankan di laptop
yang punya file itu. Jangan kirim sandi lewat chat atau email.
"""

import getpass
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from lughaverse.db import service_client  # noqa: E402

MIN_PANJANG = 8


def _semua_user(client) -> list:
    users, page = [], 1
    while True:
        batch = client.auth.admin.list_users(page=page, per_page=1000)
        users += batch
        if len(batch) < 1000:
            return users
        page += 1


def daftar_admin(client) -> None:
    admins = client.table("profiles").select("id, full_name").eq("role", "admin").execute().data
    emails = {u.id: u.email for u in _semua_user(client)}
    if not admins:
        print("Belum ada akun admin.")
    for a in admins:
        print(f"- {a['full_name']}  <{emails.get(a['id'], '-')}>")


def reset(client, email: str) -> int:
    user = next((u for u in _semua_user(client) if (u.email or "").lower() == email.lower()), None)
    if user is None:
        print(f"Akun dengan email {email} tidak ditemukan.")
        return 1
    profil = client.table("profiles").select("full_name, role").eq("id", user.id).execute().data
    nama, peran = (profil[0]["full_name"], profil[0]["role"]) if profil else ("-", "-")
    print(f"Akun: {nama} <{user.email}> · peran: {peran}")

    sandi = getpass.getpass(f"Sandi baru (minimal {MIN_PANJANG} karakter, tidak tampil saat diketik): ")
    if len(sandi) < MIN_PANJANG:
        print(f"Sandi terlalu pendek. Minimal {MIN_PANJANG} karakter. Tidak ada yang diubah.")
        return 1
    if getpass.getpass("Ketik ulang sandi baru: ") != sandi:
        print("Kedua sandi tidak sama. Tidak ada yang diubah.")
        return 1

    client.auth.admin.update_user_by_id(user.id, {"password": sandi})
    print("Sandi berhasil diganti. Silakan masuk ke aplikasi dengan sandi baru.")
    return 0


def main(args: list[str]) -> int:
    if not args or args[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    client = service_client()
    if args[0] == "--daftar-admin":
        daftar_admin(client)
        return 0
    return reset(client, args[0].strip())


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
