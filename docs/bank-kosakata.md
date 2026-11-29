# Bank Kosakata Mini-game

File: [`content/bank_kosakata.csv`](../content/bank_kosakata.csv) — 2.100 entri untuk 6 World.

## Asal

Paket **LUGHAVERSE — BANK 2.100 ENTRI & MINI-GAME (PROPOSED)**, 28 November 2026.

| Jenis | Jumlah | Keterangan |
|---|---|---|
| Kosakata dari Word (`sumber=word`) | 301 | Tabel mufradat dari dokumen Word rekonstruksi materi |
| Usulan B1–B2 (`sumber=usulan`) | 600 | Kandidat kosakata/ungkapan tambahan |
| Usulan B3 — kosakata | 296 | Kandidat lema/frasa |
| Usulan B3 — kalimat (`jenis=kalimat`) | 903 | Contoh kalimat konstruksi editorial |

**Total 2.100 entri, bukan 2.100 kata unik.** Seluruh entri berstatus **usulan**: harakat, makna,
dan kesesuaian dengan kelas X belum ditinjau Tim Materi.

## Cara dipakai di aplikasi

- **Hanya untuk mini-game** (latihan opsional). Tidak dipakai di latihan wajib, buka-kunci World,
  maupun nilai akademik.
- Siswa hanya mendapat kata dari **World yang sudah terbuka**.
- Kata dari materi buku (`content/worldXX.yaml`) digabung dengan bank; entri dengan tulisan
  (tanpa harakat) **dan** arti yang sama hanya dipakai sekali.
- Dalam satu ronde, tidak ada dua kata dengan tulisan sama atau arti mirip, sehingga tidak ada dua
  jawaban benar.
- **Susun Kalimat** memakai kalimat 3–8 kata: kalimat bank + kalimat hiwār dan bacaan dari buku
  (751 kalimat bank yang hanya 2 kata tidak dipakai karena terlalu mudah).
- **Ketik Arab**: harakat tidak wajib; jawaban diterima jika sama dengan salah satu kata Arab di bank
  yang artinya persis sama.
- **Mendengar**: suara dibuat oleh suara bahasa Arab bawaan browser/HP (text-to-speech), bukan
  rekaman manusia. Jika perangkat tidak punya suara Arab, siswa dapat menampilkan tulisannya.

## Kolom

`id, world, jenis (kosakata/kalimat), arab, indonesia, kategori, batch, sumber (word/usulan)`

Untuk memperbaiki entri, edit baris di CSV (misalnya dengan Excel, simpan sebagai CSV UTF-8),
lalu push ke GitHub.
