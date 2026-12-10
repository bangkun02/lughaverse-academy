# Panduan Transfer: Menyalin Lughaverse Academy ke GitHub Baru

Panduan ini dipakai untuk membuat **aplikasi baru** dari Lughaverse Academy, dengan **soal dan materi
yang sama**, di repository GitHub baru. Bagian akhir berisi **peta pengetahuan** (transfer of knowledge)
untuk pengelola aplikasi baru.

Waktu yang dibutuhkan: ±1 jam. Semua layanan tetap gratis.

---

## Ringkasan: apa yang ikut, apa yang dibuat baru

| Bagian | Ikut tersalin? | Keterangan |
|---|---|---|
| Kode aplikasi (`app.py`, `lughaverse/`, `views/`) | ✅ Ya, lewat GitHub | |
| **Soal dan materi** (`content/world01–06.yaml`, `bank_kosakata.csv`, `rubrik_kalam.yaml`) | ✅ Ya, lewat GitHub | Sama persis dengan aplikasi lama |
| Tampilan, logo, gambar karakter (`lughaverse/img/`, `.streamlit/config.toml`) | ✅ Ya, lewat GitHub | |
| Skema database (`supabase/schema.sql`) | ✅ Ya, lewat GitHub | Dijalankan sekali di Supabase baru |
| Uji otomatis (`tests/`, `.github/workflows/`) | ✅ Ya, lewat GitHub | Langsung berjalan di tab *Actions* repo baru |
| Dokumentasi (`docs/`) | ✅ Ya, lewat GitHub | |
| **Media buku** (`assets/`, 31 file audio/video, ±89 MB) | ⚠️ Tidak lewat GitHub | Disalin di komputer (`-SalinMedia`), lalu diunggah ke Supabase baru |
| **Kunci rahasia** (`.streamlit/secrets.toml`) | ❌ Tidak | Dibuat baru untuk Supabase baru |
| Akun siswa/guru, nilai, XP, rekaman kalām | ❌ Tidak | Tersimpan di Supabase lama. Aplikasi baru mulai kosong |

> **Supabase baru atau tetap memakai yang lama?**
> Disarankan **Supabase baru**: aplikasi baru punya akun dan data nilai sendiri, terpisah dari aplikasi lama.
> Jika aplikasi baru memakai Supabase lama, keduanya akan berbagi akun dan nilai yang sama (seperti dua
> pintu ke satu sekolah). Untuk pilihan itu, lewati langkah 3–4 dan pakai kunci Supabase lama di langkah 5.

---

## Yang perlu disiapkan

- Komputer dengan folder proyek ini dan **Git** (cek: `git --version`). Pasang dari git-scm.com jika belum.
- Python 3.13 (cek: `py -3.13 --version`), untuk mengunggah media.
- Akun **GitHub** pemilik aplikasi baru.
- Akun **Supabase**, **Groq**, dan **Gmail** (boleh akun yang sama dengan aplikasi lama).
- Akun **Streamlit Community Cloud** (masuk dengan akun GitHub pemilik repo baru).

Jangan pernah menempel kunci rahasia (Supabase, Groq, sandi Gmail) ke chat, GitHub, atau dokumen.
Kunci hanya diisi di `.streamlit/secrets.toml` (komputer) dan di menu **Secrets** Streamlit Cloud.

---

## Langkah 1 — Buat repository GitHub baru (masih kosong)

1. Buka **github.com** → tombol **+** → **New repository**.
2. Isi nama, misalnya `lughaverse-academy-2`. Pilih **Private** atau **Public**.
3. **Jangan** centang *Add a README*, *.gitignore*, atau *license*. Repository harus benar-benar kosong.
4. Klik **Create repository**, lalu salin alamatnya, misalnya
   `https://github.com/akun-baru/lughaverse-academy-2.git`.

## Langkah 2 — Salin kode dan soal ke repository baru

Pastikan semua perubahan di aplikasi lama sudah di-commit. Buka PowerShell di folder proyek ini, lalu jalankan
(ganti alamat repository dengan milik Anda):

```powershell
powershell -ExecutionPolicy Bypass -File scripts\salin_ke_github_baru.ps1 -RepoBaru https://github.com/akun-baru/lughaverse-academy-2.git -SalinMedia
```

Skrip ini:

1. Memeriksa bahwa tidak ada perubahan yang belum di-commit dan tidak ada file rahasia yang tercatat di git.
2. Menyalin seluruh proyek ke folder baru di sebelah folder ini (nama folder = nama repository baru).
3. Membuat `.streamlit\secrets.toml` kosong di folder baru, untuk diisi kunci baru. File ini tidak ke GitHub.
4. Dengan `-SalinMedia`, menyalin folder `assets\` (media buku) ke folder baru. Media tetap tidak ke GitHub.
5. Mengunggah ke repository baru. Jika muncul jendela login GitHub, masuk dengan **akun pemilik repository baru**.

Pilihan tambahan:

| Pilihan | Fungsi |
|---|---|
| `-TanpaRiwayat` | Repository baru dimulai dengan 1 commit, tanpa riwayat perubahan aplikasi lama |
| `-FolderBaru D:\proyek\nama` | Memilih sendiri lokasi folder baru |
| `-TanpaPush` | Hanya menyiapkan folder, belum diunggah (unggah nanti dengan `git push -u origin main`) |

Setelah selesai, buka halaman repository baru di GitHub. Semua file harus terlihat, dan tab **Actions**
menjalankan "Uji otomatis" (tanda ✅ hijau berarti aman).

> **Pengelola baru memakai komputer lain?** Jalankan skrip di komputer ini seperti biasa, lalu serahkan
> folder `assets\` (media buku) lewat flashdisk atau Google Drive. Di komputer pengelola baru:
> `git clone <alamat repo baru>`, taruh folder `assets\` di dalam folder hasil clone, lalu salin
> `.streamlit\secrets.toml.example` menjadi `.streamlit\secrets.toml` untuk diisi di langkah 5.
> Jika di komputer itu hanya ada satu versi Python, ganti `py -3.13` dengan `python` pada perintah-perintah di bawah.

## Langkah 3 — Buat proyek Supabase baru

1. Buka **supabase.com** → **New project**.
   - Name: misalnya `lughaverse-2`
   - Database password: buat sandi kuat dan simpan.
   - Region: **Southeast Asia (Singapore)**. Plan: **Free**.
2. Tunggu ±2 menit sampai proyek siap.
3. **SQL Editor** → *New query* → buka `supabase/schema.sql` dari folder baru, salin **seluruh** isinya,
   tempel, lalu **Run**. Harus muncul "Success. No rows returned".
   File ini sudah memuat perbaikan 002 dan 003, jadi kedua file itu **tidak perlu** dijalankan lagi.
4. **Authentication** → **Sign In / Providers** → **Email** → matikan **Confirm email** → **Save**.
5. **Project Settings** → **API Keys**: catat **Project URL**, kunci **anon/publishable**, dan kunci
   **service_role/secret**.

## Langkah 4 — Kunci Groq dan Gmail

- **Groq** (penilaian kalām): boleh memakai kunci lama, tetapi kuota gratisnya akan dibagi dua aplikasi.
  Lebih baik buat kunci baru di **console.groq.com → API Keys → Create API Key**.
- **Gmail App Password** (email pendaftaran guru): boleh memakai yang lama, atau buat baru di
  **myaccount.google.com → Keamanan → Sandi aplikasi**.

## Langkah 5 — Isi kunci di komputer, lalu unggah media buku

1. Buka `.streamlit\secrets.toml` di **folder baru**, lalu isi:

   | Kunci | Isi |
   |---|---|
   | `SUPABASE_URL` | Project URL Supabase baru |
   | `SUPABASE_ANON_KEY` | kunci anon/publishable Supabase baru |
   | `SUPABASE_SERVICE_ROLE_KEY` | kunci service_role/secret Supabase baru |
   | `GROQ_API_KEY` | kunci Groq |
   | `ADMIN_EMAIL` | email super admin yang menerima pemberitahuan pendaftaran guru |
   | `GMAIL_ADDRESS` / `GMAIL_APP_PASSWORD` | akun Gmail pengirim dan sandi aplikasinya |
   | `APP_URL` | alamat aplikasi baru (diisi setelah langkah 6, misalnya `https://lughaverse-2.streamlit.app`) |

2. Unggah media buku ke Supabase baru. Dari folder baru:

   ```powershell
   py -3.13 scripts\upload_media.py --cek
   ```

   Jika rencananya sesuai (31 file), jalankan tanpa `--cek`:

   ```powershell
   py -3.13 scripts\upload_media.py
   ```

   Jika muncul *No module named ...*, pasang paketnya dulu: `py -3.13 -m pip install -r requirements.txt`.

## Langkah 6 — Terbitkan aplikasi baru di Streamlit Cloud

1. Buka **share.streamlit.io** → masuk dengan akun GitHub pemilik repository baru.
2. **Create app** → pilih repository baru, branch `main`, file `app.py`.
   Di *App URL*, pilih alamat yang belum dipakai, misalnya `lughaverse-2`.
3. **Advanced settings → Secrets** → tempel seluruh isi `.streamlit\secrets.toml` dari folder baru.
   Isi `APP_URL` dengan alamat aplikasi baru.
4. **Deploy**. Tunggu beberapa menit sampai halaman masuk muncul.

## Langkah 7 — Super admin pertama

1. Di aplikasi baru, **Daftar sebagai siswa** dengan email calon super admin.
2. Di Supabase baru → **SQL Editor**, jalankan (ganti email):

   ```sql
   update public.profiles set role = 'admin'
   where id = (select id from auth.users where email = 'email-super-admin@gmail.com');
   ```

3. Keluar lalu masuk lagi. Menu **Pengajuan Guru** dan **Kelola Akun** akan muncul.
   Super admin berikutnya bisa ditambahkan dari **Kelola Akun → Super admin**, tanpa SQL.

Lupa sandi super admin? Dari folder baru: `py -3.13 scripts\reset_sandi.py --daftar-admin`, lalu
`py -3.13 scripts\reset_sandi.py email@anda.com`.

## Langkah 8 — Penyesuaian (opsional)

- **Profil pengembang** di halaman masuk: isi `content/pengembang.yaml` dan taruh foto di `lughaverse/img/`.
- **Nama aplikasi**: judul tab ada di `app.py` (`page_title=`), tulisan logo di `lughaverse/img/logo_wide.svg`,
  dan judul halaman masuk di `views/auth_page.py`.
- **Warna**: `.streamlit/config.toml` (warna dasar) dan bagian `:root` di `lughaverse/ui.py`.

Setelah mengubah file, unggah dengan `git add -A`, `git commit -m "..."`, lalu `git push`. Streamlit Cloud
memperbarui aplikasi otomatis.

## Daftar periksa

- [ ] Repository GitHub baru dibuat (kosong), skrip salin berhasil, tab *Actions* ✅
- [ ] Proyek Supabase baru dibuat, `schema.sql` berhasil, *Confirm email* dimatikan
- [ ] `.streamlit\secrets.toml` di folder baru terisi kunci baru
- [ ] Media buku terunggah (31 file) ke bucket `media-buku` Supabase baru
- [ ] Aplikasi Streamlit baru berjalan dan Secrets terisi (termasuk `APP_URL`)
- [ ] Super admin pertama bisa masuk dan melihat menu admin
- [ ] Coba sebagai siswa: buka World 01, putar media, kerjakan 1 latihan, rekam 1 kalām

## Masalah yang sering terjadi

| Gejala | Penyebab dan solusi |
|---|---|
| Skrip berhenti: "masih ada perubahan yang belum di-commit" | Commit dulu di folder lama, atau tambahkan `-Paksa` jika perubahan itu memang tidak perlu ikut |
| Skrip gagal saat mengunggah | Repository baru belum kosong (ada README) atau login dengan akun yang salah. Buat ulang repo kosong, lalu `git -C <folder baru> push -u origin main` |
| Skrip tidak mau berjalan ("running scripts is disabled") | Jalankan persis dengan awalan `powershell -ExecutionPolicy Bypass -File ...` |
| Aplikasi: "permission denied for table" (42501) | `schema.sql` belum dijalankan lengkap. Jalankan ulang seluruh isinya |
| Media "belum diunggah ke Supabase Storage" | Langkah 5 bagian unggah media belum dijalankan untuk Supabase **baru** |
| Penilaian kalām tidak berjalan | `GROQ_API_KEY` belum diisi di Secrets Streamlit, atau kuota Groq habis |
| Aplikasi tidak bisa dibuka setelah lama tidak dipakai | Proyek Supabase gratis dijeda setelah 1 minggu tanpa aktivitas. Buka dashboard Supabase → **Restore project** |

---

# Peta Pengetahuan untuk Pengelola Baru

## Cara kerja singkat

```
Siswa/guru (browser HP/laptop)
        │
        ▼
Streamlit Community Cloud ── menjalankan app.py (Python)
        │                         │
        │                         ├── content/*.yaml  → soal & materi (dibaca dari repo)
        ▼                         └── Groq API        → suara → teks (Whisper) dan penilaian kalām (AI)
Supabase
  ├── Auth      → akun & sandi
  ├── Database  → profil, nilai latihan, XP/Dinar, kelas, pengajuan guru, rekaman kalām
  └── Storage   → media-buku (audio/video buku), rekaman-kalam (suara siswa)
```

Setiap `git push` ke GitHub otomatis: (1) menjalankan uji di tab *Actions*, dan (2) memperbarui aplikasi di
Streamlit Cloud.

## Di mana letak apa

| Ingin mengubah… | Buka file |
|---|---|
| Soal, materi, kosakata per World | `content/world01.yaml` … `content/world06.yaml` (format: `docs/rancangan-teknis.md` bagian 4) |
| Judul dan urutan World | `content/worlds.yaml` |
| Bank kosakata mini-game | `content/bank_kosakata.csv` (lihat `docs/bank-kosakata.md`) |
| Rubrik penilaian kalām | `content/rubrik_kalam.yaml` |
| Nilai lulus World (75), XP, Dinar, level | `lughaverse/gamification.py` |
| Cara AI menilai kalām | `lughaverse/kalam_ai.py` |
| Tampilan (warna, kartu, tombol) | `lughaverse/ui.py` dan `.streamlit/config.toml` |
| Halaman siswa / guru / admin / masuk | `views/siswa.py`, `views/world.py`, `views/latihan.py`, `views/kalam.py`, `views/minigame.py`, `views/guru.py`, `views/admin.py`, `views/auth_page.py` |
| Struktur database dan hak akses | `supabase/schema.sql` |

## Aturan penting aplikasi

- **6 World × 4 maharah** (istimā', kalām, qirā'ah, kitābah), mengikuti buku Bahasa Arab Kemenag 2025 kelas X MA
  (pemetaan: `docs/pemetaan-buku-kemenag.md`).
- **Nilai World** = rata-rata skor terbaik semua latihan wajib di World itu (yang belum dikerjakan = 0).
  World berikutnya terbuka jika nilai World **≥ 75**. Latihan bertanda *tambahan* tidak dihitung.
- **Kalām** dinilai AI dan nilainya final. Harakat tidak dinilai.
- **XP, Dinar, Level, Streak** hanya untuk motivasi, bukan nilai akademik. XP mini-game dibatasi 50 per hari.
- **Peran akun**: siswa (daftar sendiri), guru (daftar lalu disetujui super admin), super admin.

## Alat bantu (folder `scripts/`)

| Perintah | Fungsi |
|---|---|
| `py -3.13 scripts\periksa_materi.py` | Memeriksa semua file soal sebelum di-push |
| `py -3.13 scripts\upload_media.py` | Mengunggah media buku ke Supabase |
| `py -3.13 scripts\reset_sandi.py` | Mengganti sandi akun yang lupa (misalnya super admin) |
| `py -3.13 scripts\buat_daftar_cek.py` | Membuat ulang `docs/daftar-cek-guru.md` untuk pemeriksaan soal oleh guru |
| `py -3.13 -m pytest -q` | Menjalankan semua uji otomatis di komputer |
| `scripts\salin_ke_github_baru.ps1` | Menyalin aplikasi ke repository GitHub baru (panduan ini) |

## Dokumen lain

- `docs/panduan-setup.md` — menyiapkan layanan gratis dari nol
- `docs/rancangan-teknis.md` — arsitektur, database, format YAML, aturan gamifikasi, batas layanan gratis
- `docs/daftar-cek-guru.md` — soal yang perlu dicek guru
- `docs/pemetaan-buku-kemenag.md` — pemetaan bab buku ke World
- `docs/bank-kosakata.md` — sumber dan format bank kosakata
