# Panduan Menyiapkan Layanan Gratis

Langkah-langkah ini **dilakukan sendiri oleh super admin**, karena membutuhkan akun pribadi.
Semua layanan di bawah ini gratis. Simpan setiap kunci di tempat aman, **jangan dibagikan** dan
**jangan ditempel ke chat, GitHub, atau dokumen lain** selain file `secrets.toml` / pengaturan Secrets Streamlit.

Urutan yang disarankan: Supabase → Groq → Gmail → GitHub → Streamlit.

---

## 1. Supabase (database, login, penyimpanan file)

1. Buka **supabase.com** → *Start your project* → masuk dengan akun GitHub atau email.
2. Klik **New project**:
   - Name: `lughaverse`
   - Database password: buat sandi yang kuat dan **simpan** (jarang dipakai, tetapi penting).
   - Region: **Southeast Asia (Singapore)** supaya cepat dari Indonesia.
   - Plan: **Free**.
3. Tunggu ±2 menit sampai proyek siap.
4. **Pasang skema database**
   - Menu kiri → **SQL Editor** → *New query*.
   - Buka file `supabase/schema.sql`, salin seluruh isinya, tempel, lalu klik **Run**.
   - Harus muncul "Success. No rows returned".
5. **Matikan konfirmasi email**
   - Menu kiri → **Authentication** → **Sign In / Providers** → **Email**.
   - Matikan **Confirm email** → **Save**.
6. **Ambil kunci**
   - Menu kiri → **Project Settings** → **API** (atau **API Keys**).
   - Catat: **Project URL**, kunci **anon / publishable**, dan kunci **service_role / secret**.
   - Kunci *service_role* sangat kuat (bisa membaca semua data). Hanya untuk Secrets Streamlit.

> Proyek gratis dijeda otomatis jika 1 minggu tidak ada aktivitas. Jika itu terjadi,
> buka dashboard Supabase dan klik **Restore project**.

## 2. Groq (suara → teks dan penilaian kalām)

1. Buka **console.groq.com** → masuk (bisa dengan akun Google).
2. Menu **API Keys** → **Create API Key** → beri nama `lughaverse` → salin kuncinya (hanya tampil sekali).
3. Buka **Settings → Limits** dan catat batas untuk `whisper-large-v3` dan `openai/gpt-oss-120b`.
   Angka ini dipakai untuk mengatur antrean penilaian kalām.

## 3. Gmail App Password (email pendaftaran guru)

1. Buka **myaccount.google.com** → **Keamanan** (Security).
2. Pastikan **Verifikasi 2 Langkah** sudah aktif. Jika belum, aktifkan dulu.
3. Cari **Sandi aplikasi** (App passwords) di kotak pencarian akun Google.
4. Beri nama `Lughaverse` → **Buat** → salin 16 huruf yang muncul (tanpa spasi).
5. Sandi ini bisa dicabut kapan saja dari halaman yang sama, dan **bukan** sandi Gmail Anda.

## 4. GitHub (tempat kode)

1. Buka **github.com** → buat akun jika belum ada.
2. **New repository** → nama `lughaverse-academy` → pilih **Private** atau Public → **Create**.
3. Kode akan diunggah ke repository ini (dibantu saat pembangunan).
   File rahasia dan media buku sudah dikecualikan lewat `.gitignore`.

## 5. Streamlit Community Cloud (hosting website)

Dilakukan setelah kode pertama ada di GitHub.

1. Buka **share.streamlit.io** → masuk dengan akun GitHub.
2. **Create app** → pilih repository `lughaverse-academy`, branch `main`, file `app.py`.
3. **Advanced settings → Secrets** → tempel isi seperti contoh di `.streamlit/secrets.toml.example`
   dengan kunci asli dari langkah 1–3.
4. **Deploy**. Website akan punya alamat seperti `https://lughaverse-academy.streamlit.app`.

## 5a. Unggah media buku ke Supabase (sekali saja)

Video dan audio buku (folder `assets/audio/istima/`, 31 file, ±89 MB) diunggah dengan skrip:

1. Di laptop, salin `.streamlit/secrets.toml.example` menjadi `.streamlit/secrets.toml`.
2. Isi `SUPABASE_URL` dan `SUPABASE_SERVICE_ROLE_KEY` (sama dengan isi Secrets di Streamlit Cloud).
   File ini tidak ikut ter-upload ke GitHub.
3. Dari folder proyek, lihat dulu rencananya:

   ```powershell
   python scripts/upload_media.py --cek
   ```

4. Jika sudah sesuai, unggah:

   ```powershell
   python scripts/upload_media.py
   ```

Skrip aman dijalankan berulang kali: file yang sudah ada dengan ukuran sama dilewati.

## 6. Admin pertama

Setelah website berjalan:

1. Daftar akun biasa (sebagai siswa) dengan email Anda.
2. Di Supabase → **SQL Editor**, jalankan (ganti dengan email Anda):

   ```sql
   update public.profiles set role = 'admin'
   where id = (select id from auth.users where email = 'email-anda@gmail.com');
   ```

3. Logout lalu login lagi. Menu admin akan muncul.

---

## Daftar periksa

- [ ] Proyek Supabase dibuat, `schema.sql` berhasil dijalankan
- [ ] "Confirm email" dimatikan
- [ ] Project URL, anon key, service_role key dicatat
- [ ] Groq API key dibuat dan batasnya dicatat
- [ ] Gmail App Password dibuat
- [ ] Repository GitHub dibuat
