# Lughaverse Academy

Aplikasi belajar bahasa Arab bergaya permainan untuk kelas X MA, berdasarkan buku Bahasa Arab Kemenag 2025.
Siswa menjelajahi 6 World dengan 4 maharah (istimā', kalām, qirā'ah, kitābah), mengumpulkan XP dan Dinar,
dan rekaman kalām dinilai oleh AI. Guru memantau kemajuan kelas, super admin mengelola akun.

Dibangun dengan Streamlit (tampilan), Supabase (akun, database, penyimpanan file), dan Groq (penilaian kalām).

## Dokumen

| Untuk | Baca |
|---|---|
| Menyiapkan layanan dari nol | [docs/panduan-setup.md](docs/panduan-setup.md) |
| Menyalin aplikasi ke GitHub baru + peta pengetahuan pengelola | [docs/panduan-transfer.md](docs/panduan-transfer.md) |
| Arsitektur, database, format soal (YAML), aturan gamifikasi | [docs/rancangan-teknis.md](docs/rancangan-teknis.md) |
| Pemeriksaan soal oleh guru | [docs/daftar-cek-guru.md](docs/daftar-cek-guru.md) |

## Menjalankan di komputer

```powershell
py -3.13 -m pip install -r requirements.txt
py -3.13 -m streamlit run app.py
```

Kunci rahasia diisi di `.streamlit/secrets.toml` (contoh: `.streamlit/secrets.toml.example`). File itu dan folder
`assets/` (media buku) sengaja tidak di-upload ke GitHub.

## Uji

```powershell
py -3.13 scripts/periksa_materi.py
py -3.13 -m pytest -q
```

Uji yang sama berjalan otomatis di tab **Actions** setiap kali ada perubahan yang di-push.
