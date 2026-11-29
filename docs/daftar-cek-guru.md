# Daftar Cek Guru — Materi Lughaverse Academy

> Dibuat otomatis oleh `scripts/buat_daftar_cek.py` dari folder `content/`.
> Jangan mengedit file ini langsung; edit file `content/worldXX.yaml`, lalu jalankan ulang skripnya.

Centang `[x]` setiap butir yang sudah diperiksa. Urutan prioritas: **A → B → C → D**.

## Ringkasan

| World | Latihan | Soal | A. Kunci perlu dicek | B. Soal tambahan |
|---|---|---|---|---|
| 01 Perkenalan | 6 | 31 | 8 soal | 2 soal |
| 02 Keluarga | 6 | 34 | 3 soal | 2 soal |
| 03 Sekolah | 7 | 39 | 0 soal | 3 soal |
| 04 Hobi | 7 | 39 | 4 soal | 1 soal |
| 05 Profesi | 6 | 41 | 0 soal | 5 soal |
| 06 Kehidupan sehari-hari | 6 | 36 | 5 soal | 3 soal |

## Cara memperbaiki

1. Buka file `content/worldXX.yaml` (di komputer atau langsung di GitHub dengan tombol ✏️ *Edit*).
2. Cari id latihan atau soal yang tertulis di daftar ini (misalnya `w01-istima-01`, lalu `q3`).
3. Ubah teks atau kuncinya:
   - **Pilihan ganda:** `jawaban` adalah **nomor urut pilihan dimulai dari 0**. Pilihan pertama = `0`, kedua = `1`, ketiga = `2`, keempat = `3`.
   - **Benar–salah:** `jawaban: true` (benar) atau `jawaban: false` (salah).
   - **Susun kata / isian:** tulis kalimat yang benar; boleh lebih dari satu dalam daftar.
4. Jika kunci sudah dicek, hapus baris `perlu_dicek: true` pada latihan itu.
5. Simpan, lalu push ke GitHub (atau *Commit changes* jika mengedit di GitHub).

Hati-hati dengan **spasi di awal baris** dan tanda kutip: file YAML peka terhadap keduanya. Jika ragu, kirimkan perubahan yang diinginkan dan minta dibantu mengeditkan.

---

## A. Kunci yang perlu dicek

Kunci di bawah **diduga** dari teks buku: untuk istimā', jawabannya hanya ada di audio; untuk susun kata, urutan lain mungkin juga benar. Dengarkan audionya (folder `assets/audio/istima/`), lalu cocokkan.

### World 01 · `w01-istima-01` — Lengkapi hiwār Maimūnah dan Maisarah

- Audio: `assets/audio/istima/w01_hal012_istima2.mp4` · Buku hal. 12

- [ ] **Soal 1** (`q1`): مَيْمُوْنَةُ: اِسْمِي مَيْمُوْنَةُ، (......)؟
    1. وَمَا اسْمُكِ ✅
    2. مِنْ أَيْنَ أَنْتِ
    3. أَهْلًا بِكِ
    4. إِلَى اللِّقَاءِ
    - Kunci: pilihan ke-1: **وَمَا اسْمُكِ**
- [ ] **Soal 2** (`q2`): مَيْسَرَةُ: اِسْمِي مَيْسَرَةُ، (......) أَنْتِ؟
    1. مِنْ أَيْنَ ✅
    2. كَمْ
    3. لِمَنْ
    4. مَتَى
    - Kunci: pilihan ke-1: **مِنْ أَيْنَ**
- [ ] **Soal 3** (`q3`): مَيْمُوْنَةُ: أَنَا مِنْ مَالَانْجْ، (......)؟
    1. وَأَنْتِ ✅
    2. وَهُوَ
    3. وَنَحْنُ
    4. وَهُمْ
    - Kunci: pilihan ke-1: **وَأَنْتِ**
- [ ] **Soal 4** (`q4`): مَيْمُوْنَةُ: (......) — مَيْسَرَةُ: أَهْلًا بِكِ
    1. أَهْلًا وَسَهْلًا ✅
    2. مَعَ السَّلَامَةِ
    3. صَبَاحُ النُّوْرِ
    4. وَعَلَيْكُمُ السَّلَامُ
    - Kunci: pilihan ke-1: **أَهْلًا وَسَهْلًا**
- [ ] **Soal 5** (`q5`): مَيْمُوْنَةُ: (......) — مَيْسَرَةُ: مَعَ السَّلَامَةِ
    1. إِلَى اللِّقَاءِ ✅
    2. أَهْلًا بِكِ
    3. اِسْمِي مَيْسَرَةُ
    4. مَسَاءُ النُّوْرِ
    - Kunci: pilihan ke-1: **إِلَى اللِّقَاءِ**

### World 01 · `w01-kitabah-02` — Susun kata menjadi kalimat (رَتِّبِ الْكَلِمَاتِ)

- Tanpa audio — periksa apakah ada urutan/jawaban lain yang juga benar · Buku hal. 24

- [ ] **Soal 1** (`q1`): أَنَا — اِسْمِي — مِنْ — مَاتَرَام — فَرْحَان
    - Kunci: **اِسْمِي فَرْحَان أَنَا مِنْ مَاتَرَام** / **أَنَا مِنْ مَاتَرَام اِسْمِي فَرْحَان**
- [ ] **Soal 2** (`q2`): بَيْتِي — الْمَدْرَسَةِ — السَّكَنِ — عَنِ — فِي — بَعِيْدٌ — أَنَا — أَسْكُنُ
    - Kunci: **بَيْتِي بَعِيْدٌ عَنِ الْمَدْرَسَةِ أَنَا أَسْكُنُ فِي السَّكَنِ** / **أَنَا أَسْكُنُ فِي السَّكَنِ بَيْتِي بَعِيْدٌ عَنِ الْمَدْرَسَةِ**
- [ ] **Soal 3** (`q3`): نَحْنُ — الْمَدْرَسَةِ — مِنْهَا — مَعًا — إِلَى — نَذْهَبُ — وَنَرْجِعُ — صَبَاحًا — نَهَارًا
    - Kunci: **نَحْنُ نَذْهَبُ إِلَى الْمَدْرَسَةِ صَبَاحًا وَنَرْجِعُ مِنْهَا نَهَارًا مَعًا**

### World 02 · `w02-istima-01` — Benar atau salah — rumahku

- Audio: `assets/audio/istima/w02_hal044_a.mp3` · Buku hal. 44

- [ ] **Soal 1** (`q1`): اَلْبَيْتُ صَغِيْرٌ وَجَمِيْلٌ
    - Kunci: **خَطَأٌ (Salah)**
- [ ] **Soal 2** (`q2`): أُخْتِي تَطْبُخُ الطَّعَامَ فِي الْمَطْبَخِ
    - Kunci: **خَطَأٌ (Salah)**
- [ ] **Soal 3** (`q3`): أَقْرَأُ الدَّرْسَ فِي غُرْفَةِ الْمَكْتَبِ
    - Kunci: **صَحِيْحٌ (Benar)**

### World 04 · `w04-istima-02` — Menyimak — hobi Saniyyah

- Audio: `assets/audio/istima/w04_hal124_b.mp3` · Buku hal. 124

- [ ] **Soal 1** (`q1`): مَا هِوَايَةُ سَنِيَّةَ؟
    1. طَبْخٌ ✅
    2. صِحَافَةٌ
    3. فُتُوْغْرَافِيَا
    4. رَسْمٌ
    - Kunci: pilihan ke-1: **طَبْخٌ**
- [ ] **Soal 2** (`q2`): فِي أَيَّةِ جَمْعِيَّةٍ تَشْتَرِكُ سَنِيَّةُ؟
    1. جَمْعِيَّةِ الطَّبْخِ ✅
    2. جَمْعِيَّةِ الصِّحَافَةِ
    3. جَمْعِيَّةِ الْخَطِّ الْعَرَبِيِّ
    4. جَمْعِيَّةِ الرِّيَاضَةِ
    - Kunci: pilihan ke-1: **جَمْعِيَّةِ الطَّبْخِ**
- [ ] **Soal 3** (`q3`): مَتَى تُمَارِسُ سَنِيَّةُ هِوَايَتَهَا؟
    1. يَوْمَ الثُّلَاثَاءِ بَعْدَ الدِّرَاسَةِ ✅
    2. يَوْمَ الْاِثْنَيْنِ وَالْخَمِيْسِ
    3. يَوْمَ السَّبْتِ صَبَاحًا
    4. كُلَّ يَوْمٍ
    - Kunci: pilihan ke-1: **يَوْمَ الثُّلَاثَاءِ بَعْدَ الدِّرَاسَةِ**
- [ ] **Soal 4** (`q4`): مَاذَا تَسْتَفِيْدُ سَنِيَّةُ مِنَ الْأَنْشِطَةِ الطَّبْخِيَّةِ؟
    1. تَعْرِفُ أَنْوَاعَ الطَّعَامِ وَكَيْفِيَّةَ طَبْخِهَا وَتَقْدِيْمِهَا ✅
    2. تَكْتُبُ الْأَخْبَارَ عَنِ الْمَدْرَسَةِ
    3. تَتَعَلَّمُ كِتَابَةَ الْأَحْرُفِ الْعَرَبِيَّةِ
    4. تَلْعَبُ مَعَ صَدِيْقَاتِهَا
    - Kunci: pilihan ke-1: **تَعْرِفُ أَنْوَاعَ الطَّعَامِ وَكَيْفِيَّةَ طَبْخِهَا وَتَقْدِيْمِهَا**

### World 06 · `w06-istima-02` — Menyimak teks — kegiatan harianku

- Audio: `assets/audio/istima/w06_hal179_hiwar2.mp3` · Buku hal. 180

- [ ] **Soal 1** (`q1`): فِي أَيَّةِ السَّاعَةِ أَسْتَيْقِظُ مِنَ النَّوْمِ؟
    1. فِي السَّاعَةِ الثَّالِثَةِ وَالنِّصْفِ ✅
    2. فِي السَّاعَةِ الْخَامِسَةِ
    3. فِي السَّاعَةِ السَّادِسَةِ
    4. فِي السَّاعَةِ الرَّابِعَةِ وَالنِّصْفِ
    - Kunci: pilihan ke-1: **فِي السَّاعَةِ الثَّالِثَةِ وَالنِّصْفِ**
- [ ] **Soal 2** (`q2`): مَعَ مَنْ أُصَلِّي الصُّبْحَ؟
    1. جَمَاعَةً فِي الْمَسْجِدِ ✅
    2. وَحْدِي فِي الْبَيْتِ
    3. مَعَ أُمِّي فِي الْمَطْبَخِ
    4. فِي الْمَدْرَسَةِ
    - Kunci: pilihan ke-1: **جَمَاعَةً فِي الْمَسْجِدِ**
- [ ] **Soal 3** (`q3`): مَاذَا أَفْعَلُ بَعْدَ صَلَاةِ الصُّبْحِ؟
    1. أَرْجِعُ إِلَى الْبَيْتِ ثُمَّ أَقْرَأُ الْقُرْآنَ ✅
    2. أَذْهَبُ إِلَى الْمَدْرَسَةِ
    3. أَنَامُ قَلِيْلًا
    4. أَلْعَبُ فِي الْمَلْعَبِ
    - Kunci: pilihan ke-1: **أَرْجِعُ إِلَى الْبَيْتِ ثُمَّ أَقْرَأُ الْقُرْآنَ**
- [ ] **Soal 4** (`q4`): مَاذَا تَفْعَلُ أُمِّي فِي الْمَطْبَخِ؟
    1. تُعِدُّ الْفَطُوْرَ ✅
    2. تَغْسِلُ الْمَلَابِسَ
    3. تُذَاكِرُ الدُّرُوْسَ
    4. تُشَاهِدُ التِّلْفَازَ
    - Kunci: pilihan ke-1: **تُعِدُّ الْفَطُوْرَ**
- [ ] **Soal 5** (`q5`): كَيْفَ أَذْهَبُ إِلَى الْمَدْرَسَةِ؟
    1. مَاشِيًا مَعَ أَصْدِقَائِي ✅
    2. بِالسَّيَّارَةِ مَعَ أَبِي
    3. بِالدَّرَّاجَةِ وَحْدِي
    4. بِالْحَافِلَةِ
    - Kunci: pilihan ke-1: **مَاشِيًا مَعَ أَصْدِقَائِي**

---

## B. Soal tambahan (tidak ada di buku)

Soal ini disusun dari teks buku agar latihan lebih seimbang. Periksa apakah soal dan kuncinya tepat, atau hapus jika tidak diperlukan.


### World 01 · `w01-qiraah-01` — Bacaan (أ) — Ahmad dan Agus

- [ ] **Soal 2** (`q2`): أَحْمَدُ يَذْهَبُ إِلَى الْمَدْرَسَةِ بِالدَّرَّاجَةِ
    - Kunci: **صَحِيْحٌ (Benar)**

### World 01 · `w01-qiraah-02` — Bacaan (ب) — Laila dan Yaya

- [ ] **Soal 3** (`q3`): بَيْتُ لَيْلَى قَرِيْبٌ مِنَ الْمَدْرَسَةِ
    - Kunci: **خَطَأٌ (Salah)**

### World 02 · `w02-qiraah-01` — Bacaan (1) — الْأُسْرَةُ السَّعِيْدَةُ

- [ ] **Soal 6** (`q6`): السَّيِّدَةُ مَرْيَمُ مُدَرِّسَةٌ بِالْمَدْرَسَةِ الثَّانَوِيَّةِ
    - Kunci: **خَطَأٌ (Salah)**
- [ ] **Soal 7** (`q7`): زَكَرِيَّا تِلْمِيْذٌ فِي الْمَدْرَسَةِ الِابْتِدَائِيَّةِ
    - Kunci: **خَطَأٌ (Salah)**

### World 03 · `w03-qiraah-01` — Bacaan (1) — فِي الْمَدْرَسَةِ

- [ ] **Soal 7** (`q7`): أَيْنَ يَتَدَرَّبُ الطُّلَّابُ عَلَى الِاسْتِمَاعِ وَالْكَلَامِ؟
    1. فِي مَعْمَلِ اللُّغَاتِ ✅
    2. فِي الْمَلْعَبِ
    3. فِي الْمَسْجِدِ
    4. فِي قَاعَةِ الِاجْتِمَاعِ
    - Kunci: pilihan ke-1: **فِي مَعْمَلِ اللُّغَاتِ**

### World 03 · `w03-qiraah-02` — Bacaan (2) — فِي الْفَصْلِ

- [ ] **Soal 1** (`q1`): عَدَدُ الطَّالِبَاتِ فِي فَصْلِ نَجْوَى أَكْثَرُ مِنْ عَدَدِ الطُّلَّابِ
    - Kunci: **صَحِيْحٌ (Benar)**
- [ ] **Soal 7** (`q7`): مَتَى تَصِلُ نَجْوَى إِلَى الْمَدْرَسَةِ؟
    1. فِي السَّاعَةِ السَّادِسَةِ وَالنِّصْفِ ✅
    2. فِي السَّاعَةِ السَّابِعَةِ
    3. فِي السَّاعَةِ السَّادِسَةِ
    4. فِي السَّاعَةِ الثَّامِنَةِ
    - Kunci: pilihan ke-1: **فِي السَّاعَةِ السَّادِسَةِ وَالنِّصْفِ**

### World 04 · `w04-qiraah-02` — Bacaan (2) — Yaqut dan lomba kaligrafi

- [ ] **Soal 5** (`q5`): مِنْ أَيْنَ عَرَفَ يَاقُوْتٌ الْخَطَّ أَوَّلَ مَرَّةٍ؟
    1. رَأَى أَخَاهُ الْكَبِيْرَ يَكْتُبُ فِي اللَّوْحَةِ ✅
    2. مِنَ الْمُدَرِّسِ فِي الْجَامِعَةِ
    3. مِنَ الشَّبَكَةِ الدَّوْلِيَّةِ
    4. مِنْ صَدِيْقِهِ فِي الْمَلْعَبِ
    - Kunci: pilihan ke-1: **رَأَى أَخَاهُ الْكَبِيْرَ يَكْتُبُ فِي اللَّوْحَةِ**

### World 05 · `w05-istima-01` — Menyimak hiwār — Berbagai profesi

- [ ] **Soal 1** (`q1`): مَا مِهْنَةُ عَلِيٍّ؟
    1. فَلَّاحٌ يَزْرَعُ الرُّزَّ ✅
    2. صَيَّادٌ يَصِيْدُ السَّمَكَ
    3. شُرْطِيٌّ
    4. مُحَامٍ
    - Kunci: pilihan ke-1: **فَلَّاحٌ يَزْرَعُ الرُّزَّ**
- [ ] **Soal 2** (`q2`): مَنِ الَّذِي يَصِيْدُ السَّمَكَ فِي الْبَحْرِ؟
    1. أَحْمَدُ ✅
    2. سَعِيْدٌ
    3. يُوْسُفُ
    4. سَامِي
    - Kunci: pilihan ke-1: **أَحْمَدُ**
- [ ] **Soal 3** (`q3`): مَاذَا يَعْمَلُ سَعِيْدٌ؟
    1. يُرَبِّي الْمَوَاشِيَ ✅
    2. يَحْمِي الْوَطَنَ
    3. يَحْفَظُ الْأَمْنَ
    4. يَزْرَعُ الرُّزَّ
    - Kunci: pilihan ke-1: **يُرَبِّي الْمَوَاشِيَ**
- [ ] **Soal 4** (`q4`): مَنِ الَّذِي يَحْفَظُ الْأَمْنَ وَالنِّظَامَ فِي الْمَدِيْنَةِ؟
    1. خَالِدٌ الشُّرْطِيُّ ✅
    2. يُوْسُفُ الْجُنْدِيُّ
    3. سَامِي الْمُحَامِي
    4. عَلِيٌّ الْفَلَّاحُ
    - Kunci: pilihan ke-1: **خَالِدٌ الشُّرْطِيُّ**
- [ ] **Soal 5** (`q5`): مَاذَا يَعْمَلُ سَامِي؟
    1. يُدَافِعُ عَنْ حُقُوْقِ النَّاسِ ✅
    2. يَحْمِي الْوَطَنَ
    3. يَصِيْدُ السَّمَكَ
    4. يُرَبِّي الْمَوَاشِيَ
    - Kunci: pilihan ke-1: **يُدَافِعُ عَنْ حُقُوْقِ النَّاسِ**

### World 06 · `w06-qiraah-01` — Bacaan — أَعْمَالِي الْيَوْمِيَّةُ

- [ ] **Soal 5** (`q5`): أُسَاعِدُ أُمِّي عَلَى إِعْدَادِ الْفَطُوْرِ
    - Kunci: **صَحِيْحٌ (Benar)**
- [ ] **Soal 6** (`q6`): أَذْهَبُ إِلَى الْمَدْرَسَةِ مَاشِيًا مَعَ أَصْدِقَائِي
    - Kunci: **صَحِيْحٌ (Benar)**

### World 06 · `w06-kitabah-02` — Pukul berapa?

- [ ] **Soal 7** (`q7`): 09:30
    1. السَّاعَةُ التَّاسِعَةُ وَالنِّصْفُ ✅
    2. السَّاعَةُ الْعَاشِرَةُ وَالنِّصْفُ
    3. السَّاعَةُ التَّاسِعَةُ وَالرُّبْعُ
    - Kunci: pilihan ke-1: **السَّاعَةُ التَّاسِعَةُ وَالنِّصْفُ**

---

## C. Harakat dan ketepatan teks Arab

Semua teks Arab disalin dari gambar halaman buku. Bandingkan dengan buku pada halaman yang tertulis.

### World 01 — التَّعَارُفُ (Perkenalan)

- [ ] Kosakata: Kosakata perkenalan — hal. 9–10 (20 kata)
- [ ] Hiwār: Hiwār 1 — التَّعْرِيفُ بِالنَّفْسِ (memperkenalkan diri) — hal. 12–13 (10 baris)
- [ ] Hiwār: Hiwār 2 — التَّعْرِيفُ بِالْغَيْرِ (memperkenalkan orang lain) — hal. 13 (15 baris)
- [ ] Tarākīb: أَدَوَاتُ الِاسْتِفْهَامِ (kata tanya) — hal. 17 (14 baris tabel)
- [ ] Tarākīb: الضَّمَائِرُ (kata ganti) — hal. 19 (10 baris tabel)
- [ ] Istimā': Lengkapi hiwār Maimūnah dan Maisarah — hal. 12 (5 soal)
- [ ] Kalām: Perkenalkan dirimu — hal. 14, 17 (1 soal)
- [ ] Qirā'ah: Bacaan (أ) — Ahmad dan Agus — hal. 20–21 (7 soal + teks bacaan)
- [ ] Qirā'ah: Bacaan (ب) — Laila dan Yaya — hal. 21–22 (5 soal + teks bacaan)
- [ ] Kitābah: Kata tanya yang tepat (أَدَوَاتُ الِاسْتِفْهَامِ) — hal. 18 (10 soal)
- [ ] Kitābah: Susun kata menjadi kalimat (رَتِّبِ الْكَلِمَاتِ) — hal. 24 (3 soal)

### World 02 — الْأُسْرَةُ (Keluarga)

- [ ] Kosakata: Kosakata anggota keluarga — hal. 37–38, 51 (20 kata)
- [ ] Kosakata: Kosakata rumah — hal. 39–40 (17 kata)
- [ ] Hiwār: Hiwār 1 — Foto keluarga Musa — hal. 36–37 (14 baris)
- [ ] Hiwār: Hiwār 2 — Rumah Mahmudah — hal. 37 (9 baris)
- [ ] Tarākīb: الْمُذَكَّرُ وَالْمُؤَنَّثُ وَاسْمُ الْإِشَارَةِ — hal. 51–52 (7 baris tabel)
- [ ] Tarākīb: حُرُوْفُ الْجَرِّ (kata depan) — hal. 53–54 (10 baris tabel)
- [ ] Istimā': Benar atau salah — rumahku — hal. 44 (3 soal)
- [ ] Kalām: Ceritakan keluargamu — hal. 50 (1 soal)
- [ ] Qirā'ah: Bacaan (1) — الْأُسْرَةُ السَّعِيْدَةُ — hal. 55–56 (7 soal + teks bacaan)
- [ ] Qirā'ah: Bacaan (2) — Keluarga Hafizh — hal. 56–57 (7 soal + teks bacaan)
- [ ] Kitābah: Isim isyarah dan ḍamīr yang tepat — hal. 52–53 (8 soal)
- [ ] Kitābah: Huruf jar yang tepat — hal. 53–55 (8 soal)

### World 03 — الْمَدْرَسَةُ (Sekolah)

- [ ] Kosakata: Kosakata tempat dan orang di sekolah — hal. 75–76 (20 kata)
- [ ] Kosakata: Kosakata mata pelajaran — hal. 75, 77 (12 kata)
- [ ] Hiwār: Hiwār 1 — فِي الْمَدْرَسَةِ — hal. 73 (12 baris)
- [ ] Hiwār: Hiwār 2 — Siapa yang tidak hadir? — hal. 74 (10 baris)
- [ ] Hiwār: Hiwār 3 — Jadwal hari Kamis — hal. 74–75 (6 baris)
- [ ] Tarākīb: الْمُفْرَدُ وَالْمُثَنَّى وَالْجَمْعُ — hal. 86–87 (6 baris tabel)
- [ ] Tarākīb: حُرُوْفُ الْعَطْفِ (kata sambung) — hal. 89–90 (8 baris tabel)
- [ ] Istimā': Menyimak hiwār 2 dan 3 — hal. 74–75 (5 soal)
- [ ] Kalām: Ceritakan kelas dan sekolahmu — hal. 97–98 (1 soal)
- [ ] Qirā'ah: Bacaan (1) — فِي الْمَدْرَسَةِ — hal. 91–92 (7 soal + teks bacaan)
- [ ] Qirā'ah: Bacaan (2) — فِي الْفَصْلِ — hal. 93–94 (7 soal + teks bacaan)
- [ ] Kitābah: Mufrad, mutsanna, dan jamak — hal. 87–88 (8 soal)
- [ ] Kitābah: Huruf athaf yang tepat — hal. 90–91 (8 soal)
- [ ] Kitābah: Susun kata menjadi kalimat — hal. 96 (3 soal)

### World 04 — الْهِوَايَةُ (Hobi)

- [ ] Kosakata: Kosakata hobi — hal. 114–116 (23 kata)
- [ ] Hiwār: Hiwār 1 — Hobi Syakur dan Ridwan — hal. 112 (17 baris)
- [ ] Hiwār: Hiwār 2 — Hobi Syafiyah dan Saniyyah — hal. 113 (18 baris)
- [ ] Hiwār: Hiwār 3 — Kaligrafi Fikri — hal. 114 (10 baris)
- [ ] Tarākīb: تَقْسِيْمُ الْكَلِمَةِ (isim, fi'il, huruf) — hal. 117–118 (3 baris tabel)
- [ ] Tarākīb: أَقْسَامُ الْفِعْلِ (madhi, mudhari', amr) — hal. 119–120 (5 baris tabel)
- [ ] Istimā': Menyimak hiwār 1 — Syakur dan Ridwan — hal. 112 (4 soal)
- [ ] Istimā': Menyimak — hobi Saniyyah — hal. 124 (4 soal)
- [ ] Kalām: Ceritakan hobimu — hal. 112–113, 125–126 (1 soal)
- [ ] Qirā'ah: Bacaan (1) — Hobi Didin — hal. 126–127 (7 soal + teks bacaan)
- [ ] Qirā'ah: Bacaan (2) — Yaqut dan lomba kaligrafi — hal. 127–128 (7 soal + teks bacaan)
- [ ] Kitābah: Isim dan fi'il yang tepat — hal. 118–119 (8 soal)
- [ ] Kitābah: Jenis kata dan jenis fi'il — hal. 117–120 (8 soal)

### World 05 — الْمِهْنَةُ (Profesi)

- [ ] Kosakata: Kosakata profesi — hal. 142–145 (27 kata)
- [ ] Hiwār: Hiwār — Berbagai profesi di masyarakat — hal. 141 (10 baris)
- [ ] Tarākīb: الْجُمْلَةُ الِاسْمِيَّةُ (mubtada' dan khabar) — hal. 147–148 (5 baris tabel)
- [ ] Tarākīb: الْجُمْلَةُ الْفِعْلِيَّةُ (fi'il, fa'il, maf'ul bih) — hal. 148 (5 baris tabel)
- [ ] Istimā': Menyimak hiwār — Berbagai profesi — hal. 141 (6 soal)
- [ ] Kalām: Ceritakan cita-cita profesimu — hal. 153–154 (1 soal)
- [ ] Qirā'ah: Bacaan — الْمِهْنَةُ — hal. 155–156 (8 soal + teks bacaan)
- [ ] Kitābah: Siapakah dia? (nama profesi) — hal. 143 (10 soal)
- [ ] Kitābah: Jumlah ismiyyah atau fi'liyah? — hal. 148, 164 (8 soal)
- [ ] Kitābah: Mubtada', khabar, fi'il, fa'il, maf'ul bih — hal. 149 (8 soal)

### World 06 — الْحَيَاةُ الْيَوْمِيَّةُ (Kehidupan sehari-hari)

- [ ] Kosakata: Kosakata kegiatan sehari-hari — hal. 177–178 (22 kata)
- [ ] Hiwār: Hiwār 1 — Ayah dan anak di pagi hari — hal. 175 (12 baris)
- [ ] Hiwār: Hiwār 2 — Ibu dan anak perempuan — hal. 175–176 (13 baris)
- [ ] Hiwār: Hiwār 3 — Luthfi terlambat — hal. 176 (12 baris)
- [ ] Tarākīb: الْعَدَدُ وَالْمَعْدُوْدُ (bilangan) — hal. 182–184 (16 baris tabel)
- [ ] Tarākīb: السَّاعَةُ (menyebut jam) — hal. 184–185 (9 baris tabel)
- [ ] Istimā': Menyimak hiwār 1–3 — hal. 175–176 (5 soal)
- [ ] Istimā': Menyimak teks — kegiatan harianku — hal. 180 (5 soal)
- [ ] Kalām: Ceritakan kegiatan harianmu — hal. 180–182, 192 (1 soal)
- [ ] Qirā'ah: Bacaan — أَعْمَالِي الْيَوْمِيَّةُ — hal. 187–188 (9 soal + teks bacaan)
- [ ] Kitābah: Bilangan dan ma'dud yang tepat — hal. 185 (8 soal)
- [ ] Kitābah: Pukul berapa? — hal. 184–185 (8 soal)

---

## D. Catatan khusus

- [ ] **World 06, kosakata:** buku menulis أَغْسِلُ فِي الْحَمَّامِ; aplikasi memakai أَغْتَسِلُ فِي الْحَمَّامِ (mandi). Tentukan mana yang dipakai.
- [ ] **World 06, bilangan:** kunci soal bilangan–ma'dud disusun dengan kaidah 'adad (bukan dari kunci buku). Periksa sekilas.
- [ ] **Kalām (semua World):** periksa perintah, konteks untuk AI, dan kosakata target. Setelah kunci Groq aktif, coba 5–10 rekaman dan bandingkan nilai AI dengan penilaian Anda.
- [ ] **Latihan yang tidak dimasukkan:** latihan bergambar, teka-teki silang, dan karangan bebas di buku tidak dimasukkan karena butuh gambar atau tidak bisa dinilai otomatis.
