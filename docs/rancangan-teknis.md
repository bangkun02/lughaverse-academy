# Rancangan Teknis Lughaverse Academy

Dokumen ini menjelaskan cara aplikasi dibangun: arsitektur, struktur folder, database,
format materi, aturan gamifikasi, dan penilaian kalām.
Skema database lengkap ada di [`supabase/schema.sql`](../supabase/schema.sql).

## 1. Arsitektur

```
Browser siswa/guru/admin
        │
        ▼
Aplikasi Streamlit (Python)  ← kode dari GitHub, berjalan di Streamlit Community Cloud
   │        │          │
   │        │          └──► Groq: Whisper (suara → teks) ──► Groq: gpt-oss-120b (penilaian kalām)
   │        │
   │        └──► Supabase Storage  (media buku, rekaman kalām)
   │
   └──► Supabase Database + Auth  (akun, kelas, nilai, XP, jurnal)
```

Prinsip utama:

- **Materi dan soal disimpan sebagai file YAML di GitHub** (folder `content/`), bukan di database.
  Dengan begitu teks Arab bisa diperiksa dan diperbaiki dengan mudah, dan setiap perubahan tercatat.
- **Database hanya menyimpan data pengguna**: akun, kelas, hasil latihan, nilai kalām, XP, dan jurnal.
- **Semua layanan memakai paket gratis**: GitHub, Streamlit Community Cloud, Supabase Free, dan Groq Free.
  Batasannya dijelaskan di bagian 9.
- **Semua kunci rahasia** (Supabase, Groq) disimpan di *Secrets* Streamlit,
  tidak pernah ditaruh di GitHub. Karena Streamlit berjalan di server, kunci tidak pernah sampai ke browser.

## 2. Struktur folder proyek

```
bahasa arab fuady/
├── app.py                     # pintu masuk: login, lalu arahkan sesuai peran
├── requirements.txt           # streamlit, supabase, groq, pyyaml
├── packages.txt               # ffmpeg (untuk mengompres rekaman kalām)
├── .streamlit/
│   ├── config.toml            # tema warna, font
│   └── secrets.toml           # kunci rahasia (TIDAK di-upload ke GitHub)
├── lughaverse/                # logika aplikasi
│   ├── db.py                  # koneksi Supabase
│   ├── auth.py                # login, daftar, logout, cek peran
│   ├── notify.py              # email pemberitahuan pendaftaran guru (Gmail SMTP)
│   ├── content.py             # membaca dan memeriksa file materi YAML
│   ├── arabic.py              # hapus harakat & normalisasi untuk mencocokkan jawaban
│   ├── grading.py             # menilai istimā', qirā'ah, kitābah dengan kunci jawaban
│   ├── kalam_ai.py            # speech-to-text + penilaian Claude
│   ├── gamification.py        # XP, level, Dinar, streak, buka-kunci World
│   └── ui.py                  # komponen tampilan: teks Arab RTL, kartu, pemutar audio
├── views/
│   ├── siswa/                 # beranda, pilih karakter, peta World, materi, latihan,
│   │                          # mini-game, jurnal
│   ├── guru/                  # dashboard, kelola kelas, detail progres siswa
│   └── admin/                 # pengajuan guru, kelola akun
├── content/
│   ├── worlds.yaml            # daftar 6 World + tujuan pembelajaran
│   ├── world01.yaml … world06.yaml   # materi & soal per World
│   └── rubrik_kalam.yaml      # rubrik penilaian kalām
├── supabase/
│   └── schema.sql             # skema database (dijalankan sekali di Supabase)
├── scripts/
│   └── upload_media.py        # mengunggah assets/ ke Supabase Storage
├── tests/                     # pengujian otomatis (jalankan: python -m pytest)
├── assets/                    # media buku (TIDAK di-upload ke GitHub, ±89 MB)
└── docs/                      # dokumen rancangan
```

## 3. Database

| Tabel | Isi | Siapa yang bisa melihat |
|---|---|---|
| `profiles` | Nama, peran, karakter, XP, Dinar, streak | Diri sendiri, guru kelasnya, admin |
| `teacher_requests` | Pengajuan akses guru | Pengaju sendiri, admin |
| `classes` | Kelas milik guru + kode kelas | Guru pemilik, anggota kelas, admin |
| `class_members` | Siswa yang tergabung di kelas | Siswa sendiri, guru kelasnya, admin |
| `attempts` | Hasil setiap latihan (skor, jawaban) | Siswa sendiri, guru kelasnya, admin |
| `kalam_submissions` | Rekaman, transkrip, skor rubrik, umpan balik AI | Siswa sendiri, guru kelasnya, admin |
| `activity_log` | Jurnal belajar + riwayat XP/Dinar | Siswa sendiri, guru kelasnya, admin |

Penyimpanan file:

| Bucket | Isi |
|---|---|
| `media-buku` | 31 video/audio dari buku Kemenag (hanya untuk pengguna yang login) |
| `rekaman-kalam` | Rekaman suara siswa, satu folder per siswa |

Aturan penting yang dijaga oleh database (bukan hanya oleh aplikasi):

- Siswa **tidak bisa** mengubah XP, Dinar, atau perannya sendiri. Nilai ini hanya diubah oleh server
  lewat fungsi `record_activity`.
- Siapa pun yang mendaftar sebagai guru berstatus `guru_menunggu` sampai admin menyetujui
  (alur lengkap di bagian 3a).
- Role admin tidak bisa didaftarkan dari aplikasi; admin pertama diatur manual (lihat akhir `schema.sql`).

## 3a. Pendaftaran siswa dan guru

**Fitur "Confirm email" bawaan Supabase dimatikan untuk semua akun.** Tidak ada email konfirmasi
yang dikirim ke siswa maupun guru, sehingga batas email Supabase tidak pernah tersentuh.

| | Siswa | Guru |
|---|---|---|
| Setelah daftar | Langsung bisa login dan belajar | Bisa login, tetapi hanya melihat halaman "Akun Anda menunggu persetujuan admin" |
| Persetujuan | Tidak perlu | **Wajib disetujui (ACC) oleh super admin** |
| Email | Tidak ada | Ke **super admin** saat guru mendaftar, dan ke **guru** saat pengajuannya disetujui atau ditolak |

Alur pendaftaran guru:

1. Guru mengisi formulir daftar: nama, email, kata sandi, nama madrasah, dan catatan (misalnya NIP atau kelas yang diajar).
2. Akun dibuat dengan status `guru_menunggu`, dan pengajuan tercatat di tabel `teacher_requests`.
3. Aplikasi mengirim **email pemberitahuan ke super admin**, berisi nama guru, email, madrasah, catatan,
   dan link ke halaman admin.
4. Super admin login, membuka menu **Pengajuan Guru** (ada penanda jumlah pengajuan baru), lalu menekan **Setujui** atau **Tolak**.
5. Setelah disetujui, status berubah menjadi `guru` dan guru langsung bisa memakai dashboard guru.
   Jika ditolak, guru melihat pesan bahwa pengajuannya ditolak.
6. Aplikasi mengirim **email ke guru** tersebut:
   - **Disetujui**: "Akun guru Anda di Lughaverse Academy sudah aktif", beserta link login.
   - **Ditolak**: pemberitahuan bahwa pengajuan belum dapat disetujui. Super admin bisa menulis
     alasan singkat (opsional) saat menekan Tolak, dan alasan itu ikut dikirim.

Jika pengiriman email gagal (misalnya App Password salah), persetujuan tetap berlaku. Admin melihat
peringatan "Email tidak terkirim" dan guru tetap bisa langsung login.

Pengiriman email memakai **Gmail milik super admin lewat SMTP** (gratis, hingga ±500 email per hari),
bukan email bawaan Supabase. Syaratnya:

- Akun Gmail memakai Verifikasi 2 Langkah.
- Buat **App Password** (Sandi Aplikasi) di pengaturan Akun Google, lalu simpan di Secrets Streamlit.
  Sandi Gmail asli tidak pernah dipakai.

Pendaftaran guru jarang terjadi, jadi batas Gmail ini jauh lebih dari cukup.

## 4. Format materi (YAML)

Setiap World punya satu file. Contoh potongan `content/world01.yaml`:

```yaml
id: 1
slug: taaruf
judul_ar: "التَّعَارُفُ"
judul_id: Perkenalan
kompetensi: Memperkenalkan diri, bertanya nama, asal, dan identitas
halaman_buku: "2–27"

materi:
  - id: w01-mufradat
    jenis: mufradat
    judul: Kosakata perkenalan
    video: media-buku/w01_hal009_link1.mp4
    kata:
      - ar: "أَهْلًا وَسَهْلًا"
        id: Selamat datang
      - ar: "إِلَى اللِّقَاءِ"
        id: Sampai jumpa
  - id: w01-tarakib
    jenis: tarakib
    judul: الضمائر dan أدوات الاستفهام
    penjelasan: |
      ...

latihan:
  - id: w01-istima-01
    maharah: istima
    judul: Menyimak hiwār 2
    audio: media-buku/w01_hal011_hiwar2.mp4
    soal:
      - id: q1
        tipe: pilihan_ganda
        pertanyaan: "مَنْ خَالِدٌ؟"
        pilihan: ["...", "...", "...", "..."]
        jawaban: 0

  - id: w01-kalam-01
    maharah: kalam
    judul: Perkenalkan dirimu
    soal:
      - id: q1
        tipe: rekam_suara
        perintah: "قَدِّمْ نَفْسَكَ فِي سِتِّ جُمَلٍ عَلَى الْأَقَلِّ"
        konteks_untuk_ai: Siswa memperkenalkan diri (nama, asal, alamat, sekolah).
        kosakata_target: ["اِسْمِي", "أَنَا مِنْ", "عُنْوَانِي", "أَسْكُنُ"]
        min_kalimat: 6

  - id: w01-kitabah-01
    maharah: kitabah
    soal:
      - id: q1
        tipe: susun_kata
        kata: ["أَنَا", "اِسْمِي", "مِنْ", "..."]
        jawaban: "..."
```

Tipe soal yang didukung:

| Tipe | Dipakai di | Cara menilai |
|---|---|---|
| `pilihan_ganda` | Istimā', Qirā'ah | Otomatis, kunci jawaban |
| `benar_salah` | Qirā'ah | Otomatis, kunci jawaban |
| `isian` | Kitābah, Istimā' | Otomatis; harakat diabaikan saat mencocokkan |
| `susun_kata` | Kitābah | Otomatis, urutan kata |
| `jodohkan` | Mufradat, mini-game | Otomatis |
| `rekam_suara` | Kalām | AI dengan rubrik, nilai final |

## 5. Aturan gamifikasi (nilai awal, bisa diubah)

| Aturan | Nilai awal |
|---|---|
| Jawaban benar | +10 XP |
| Menyelesaikan satu latihan | +20 XP bonus |
| Kalām | XP = skor kalām ÷ 2 (maksimal 50 XP) |
| Mini-game harian | +5 XP per jawaban benar, maksimal 50 XP per hari |
| Dinar | 1 Dinar per 10 XP yang didapat |
| Level | Level 2 di 100 XP, level 3 di 300 XP, level 4 di 600 XP, dan seterusnya (tiap level butuh 100 XP lebih banyak dari level sebelumnya) |
| Streak | Bertambah jika siswa menyelesaikan minimal 1 latihan, kalām, atau mini-game dalam satu hari (WIB). Kembali ke 1 jika ada hari yang terlewat |
| Buka World | World berikutnya terbuka jika **nilai World ≥ 75**: rata-rata skor terbaik semua latihan wajib di World sebelumnya (latihan yang belum dikerjakan = 0; latihan tambahan tidak dihitung). Diubah dari aturan lama "setiap latihan ≥ 60" pada 29 Nov 2026 |

XP dan Dinar **bukan nilai akademik**. Nilai akademik dilihat guru dari skor latihan dan kalām.

## 6. Penilaian kalām oleh AI

Alur:

1. Siswa merekam suara di browser (`st.audio_input`), maksimal 2 menit.
2. Rekaman dikompres menjadi audio kecil (mono 16 kHz, format OGG/Opus, ±0,1 MB per menit) supaya
   penyimpanan gratis 1 GB tidak cepat penuh. Lalu diunggah ke `rekaman-kalam/<id_siswa>/<waktu>.ogg`
   dan dibuat baris `kalam_submissions` berstatus `diproses`.
3. Server mengubah suara menjadi teks dengan **Groq Whisper** (`whisper-large-v3`, `language="ar"`).
4. Model AI di Groq (`openai/gpt-oss-120b`) menerima transkrip, perintah tugas, kosakata target, dan rubrik,
   lalu mengembalikan skor per aspek dan umpan balik dalam format JSON yang dikunci skemanya
   (*structured outputs* `strict: true`, sehingga jawabannya selalu bisa dibaca aplikasi).
5. Hasil disimpan (status `dinilai`), XP diberikan, dan umpan balik tampil ke siswa.
6. Jika Groq sedang penuh (batas per menit tercapai), aplikasi menunggu sebentar lalu mencoba lagi.
   Jika tetap gagal, status menjadi `gagal` dan siswa bisa menekan tombol "Nilai ulang" tanpa merekam ulang.

Rubrik awal (`content/rubrik_kalam.yaml`), setiap aspek diberi skor 1–4:

| Aspek | Yang dinilai |
|---|---|
| Kesesuaian isi | Jawaban sesuai dengan tugas dan tema World |
| Kosakata | Memakai kosakata World dengan tepat |
| Tarākīb | Susunan kalimat dan qawā'id World benar |
| Kelengkapan | Jumlah kalimat memenuhi target (misalnya minimal 6 kalimat) |

Skor akhir = jumlah skor ÷ 16 × 100.

Catatan: AI menilai dari **transkrip**, jadi ketepatan makhraj dan tajwid tidak ikut dinilai.
Jika transkrip kosong atau terlalu pendek, siswa diminta merekam ulang (tidak diberi nilai 0).

Layanan AI: **Groq paket gratis** untuk keduanya, cukup satu kunci API.

| Tugas | Model Groq | Alasan |
|---|---|---|
| Suara → teks | `whisper-large-v3` | Lebih akurat daripada versi turbo untuk bahasa Arab |
| Penilaian rubrik | `openai/gpt-oss-120b` | Model produksi terbesar di Groq yang mendukung JSON terkunci (`strict: true`) |

Catatan kualitas: model gratis ini cukup baik untuk menilai isi dan struktur kalimat sederhana,
tetapi tidak sekuat model berbayar seperti Claude. Sebelum dipakai di kelas, penilaiannya sebaiknya
diuji dengan 10–20 rekaman contoh dan dibandingkan dengan penilaian guru.

## 7. Kunci rahasia yang dibutuhkan (`.streamlit/secrets.toml`)

```toml
SUPABASE_URL = "https://xxxx.supabase.co"
SUPABASE_ANON_KEY = "..."          # untuk login dan baca data dengan aturan akses
SUPABASE_SERVICE_ROLE_KEY = "..."  # hanya untuk server: XP, penilaian kalām, urusan admin
GROQ_API_KEY = "..."               # gratis dari console.groq.com (Whisper + penilai)

# Email pemberitahuan pendaftaran guru (lihat bagian 3a)
ADMIN_EMAIL = "..."                # alamat super admin yang menerima pemberitahuan
GMAIL_ADDRESS = "..."              # akun Gmail pengirim
GMAIL_APP_PASSWORD = "..."         # App Password 16 huruf, BUKAN sandi Gmail asli
```

## 8. Keputusan tambahan (disetujui 29 November 2026)

1. **Akun siswa**: siswa mendaftar sendiri dengan email dan kata sandi, lalu bergabung ke kelas memakai **kode kelas** dari guru.
2. **Buka World**: berurutan, World berikutnya terbuka jika nilai World sebelumnya ≥ 75 (rata-rata latihan wajib).
3. **Streak**: minimal 1 latihan, kalām, atau mini-game per hari, dihitung dengan zona waktu WIB.
4. **Dinar**: untuk sementara hanya dikumpulkan. Kegunaannya (misalnya toko kostum karakter) ditentukan kemudian.
5. **Tugas kalām**: berbicara bebas berdasarkan gambar atau tema, mengikuti contoh di buku (hal 17 dan 26).

## 9. Batas layanan gratis dan cara mengatasinya

| Layanan | Batas paket gratis | Dampak | Cara mengatasi |
|---|---|---|---|
| **Groq Whisper** | Sekitar 20 permintaan/menit, 2.000/hari, 2 jam audio per jam, 8 jam audio per hari (dari tabel di docs Groq; cek angka pasti di console.groq.com/settings/limits) | Cukup untuk ratusan rekaman per hari. Rekaman di bawah 10 detik tetap dihitung 10 detik | Batasi rekaman maksimal 2 menit |
| **Groq penilai** (gpt-oss-120b) | Sekitar 30 permintaan/menit, 1.000/hari, **8.000 token/menit** | Satu penilaian memakai ±2.000 token, jadi hanya **±4 penilaian per menit**. Jika 30 siswa mengirim kalām bersamaan, sebagian harus menunggu | Antrean otomatis + coba lagi; siswa melihat status "sedang dinilai". Di kelas, tugas kalām bisa dikerjakan bergantian atau sebagai PR |
| **Supabase Storage** | 1 GB | Media buku memakai ±89 MB. Rekaman WAV mentah ±5 MB/menit akan cepat penuh | Kompres rekaman ke OGG ±0,1 MB/menit, jadi muat ±9.000 menit rekaman |
| **Supabase Database** | 500 MB | Data teks (nilai, jurnal) sangat kecil, aman untuk bertahun-tahun | — |
| **Supabase (proyek)** | Proyek gratis **dijeda otomatis jika tidak ada aktivitas selama 1 minggu** | Saat libur sekolah aplikasi bisa mati sampai dibangunkan | Buka dashboard Supabase dan klik "Restore", atau jadwalkan "ping" mingguan gratis (misalnya GitHub Actions) |
| **Supabase Auth (email)** | Pengiriman email bawaan sangat terbatas (hanya beberapa email per jam) | Jika setiap siswa harus konfirmasi email, pendaftaran satu kelas akan macet | "Confirm email" dimatikan untuk semua akun. Guru disaring lewat persetujuan super admin, dan email pemberitahuan dikirim lewat Gmail SMTP (bagian 3a) |
| **Gmail SMTP** | ±500 email per hari | Hanya dipakai untuk pendaftaran guru (2 email per guru) | — |
| **Streamlit Community Cloud** | Gratis; aplikasi "tidur" jika lama tidak dibuka; sumber daya terbatas | Pengunjung pertama setelah tidur menunggu ±30 detik | Wajar untuk paket gratis; tidak perlu tindakan |

Semua angka di atas bisa berubah sewaktu-waktu oleh penyedia layanan; cek ulang sebelum aplikasi dipakai di kelas.
