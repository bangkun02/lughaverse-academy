# Daftar Cek Guru — Materi Lughaverse Academy

> Dibuat otomatis oleh `scripts/buat_daftar_cek.py` dari folder `content/`.
> Jangan mengedit file ini langsung; edit file `content/worldXX.yaml`, lalu jalankan ulang skripnya.

Centang `[x]` setiap butir yang sudah diperiksa. Urutan prioritas: **A → B → C → D**.

## Ringkasan

| World | Latihan | Soal | A. Kunci perlu dicek | B. Soal tambahan |
|---|---|---|---|---|
| 01 Perkenalan | 7 | 35 | 3 soal | 6 soal |
| 02 Keluarga | 9 | 51 | 0 soal | 18 soal |
| 03 Sekolah | 10 | 53 | 0 soal | 12 soal |
| 04 Hobi | 8 | 44 | 0 soal | 1 soal |
| 05 Profesi | 6 | 41 | 0 soal | 5 soal |
| 06 Kehidupan sehari-hari | 7 | 40 | 0 soal | 7 soal |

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

### World 01 · `w01-kitabah-02` — Susun kata menjadi kalimat (رَتِّبِ الْكَلِمَاتِ)

- Tanpa audio — periksa apakah ada urutan/jawaban lain yang juga benar · Buku hal. 24

- [ ] **Soal 1** (`q1`): أَنَا — اِسْمِي — مِنْ — مَاتَرَام — فَرْحَان
    - Kunci: **اِسْمِي فَرْحَان أَنَا مِنْ مَاتَرَام** / **أَنَا مِنْ مَاتَرَام اِسْمِي فَرْحَان**
- [ ] **Soal 2** (`q2`): بَيْتِي — الْمَدْرَسَةِ — السَّكَنِ — عَنِ — فِي — بَعِيْدٌ — أَنَا — أَسْكُنُ
    - Kunci: **بَيْتِي بَعِيْدٌ عَنِ الْمَدْرَسَةِ أَنَا أَسْكُنُ فِي السَّكَنِ** / **أَنَا أَسْكُنُ فِي السَّكَنِ بَيْتِي بَعِيْدٌ عَنِ الْمَدْرَسَةِ**
- [ ] **Soal 3** (`q3`): نَحْنُ — الْمَدْرَسَةِ — مِنْهَا — مَعًا — إِلَى — نَذْهَبُ — وَنَرْجِعُ — صَبَاحًا — نَهَارًا
    - Kunci: **نَحْنُ نَذْهَبُ إِلَى الْمَدْرَسَةِ صَبَاحًا وَنَرْجِعُ مِنْهَا نَهَارًا مَعًا**

---

## B. Soal tambahan (tidak ada di buku)

Soal ini disusun dari teks buku agar latihan lebih seimbang. Periksa apakah soal dan kuncinya tepat, atau hapus jika tidak diperlukan.


### World 01 · `w01-istima-02` — Ahmad dan siswa baru

- [ ] **Soal 1** (`q1`): مِنْ أَيْنَ أَحْمَدُ؟
    1. مِنْ مَدِيْنَةِ مَاكَاسَرْ ✅
    2. مِنْ سُوْرَابَايَا
    3. مِنْ جُمْبَانْجْ
    4. مِنْ مَالَانْجْ
    - Kunci: pilihan ke-1: **مِنْ مَدِيْنَةِ مَاكَاسَرْ**
- [ ] **Soal 2** (`q2`): مَا اسْمُ الطَّالِبِ الْجَدِيْدِ؟
    1. أَغُوسْ ✅
    2. أَحْمَدُ
    3. خَالِدٌ
    4. سَالِمٌ
    - Kunci: pilihan ke-1: **أَغُوسْ**
- [ ] **Soal 3** (`q3`): مِنْ أَيْنَ الطَّالِبُ الْجَدِيْدُ؟
    1. مِنْ سُوْرَابَايَا ✅
    2. مِنْ مَاكَاسَرْ
    3. مِنْ بَانْدُوْنْج
    4. مِنْ جَاكَرْتَا
    - Kunci: pilihan ke-1: **مِنْ سُوْرَابَايَا**
- [ ] **Soal 4** (`q4`): مَتَى الْتَقَى أَحْمَدُ بِالطَّالِبِ الْجَدِيْدِ؟
    1. الْيَوْمَ ✅
    2. أَمْسِ
    3. غَدًا
    4. يَوْمَ الْجُمُعَةِ
    - Kunci: pilihan ke-1: **الْيَوْمَ**

### World 01 · `w01-qiraah-01` — Bacaan (أ) — Ahmad dan Agus

- [ ] **Soal 2** (`q2`): أَحْمَدُ يَذْهَبُ إِلَى الْمَدْرَسَةِ بِالدَّرَّاجَةِ
    - Kunci: **صَحِيْحٌ (Benar)**

### World 01 · `w01-qiraah-02` — Bacaan (ب) — Laila dan Yaya

- [ ] **Soal 3** (`q3`): بَيْتُ لَيْلَى قَرِيْبٌ مِنَ الْمَدْرَسَةِ
    - Kunci: **خَطَأٌ (Salah)**

### World 02 · `w02-istima-02` — Anggota keluarga Farhan

- [ ] **Soal 1** (`q1`): مَنْ عَبْدُ اللّٰهِ؟
    1. جَدُّ فَرْحَانَ، مُحَاضِرٌ مُجِدٌّ ✅
    2. أَبُو فَرْحَانَ، طَبِيْبٌ
    3. أَخُو فَرْحَانَ، طَالِبٌ
    4. عَمُّ فَرْحَانَ، مُدَرِّسٌ
    - Kunci: pilihan ke-1: **جَدُّ فَرْحَانَ، مُحَاضِرٌ مُجِدٌّ**
- [ ] **Soal 2** (`q2`): مَاذَا تُحِبُّ الْجَدَّةُ زَيْنَبُ؟
    1. الرَّسْمَ ✅
    2. الطَّبْخَ
    3. الْقِرَاءَةَ
    4. الرِّيَاضَةَ
    - Kunci: pilihan ke-1: **الرَّسْمَ**
- [ ] **Soal 3** (`q3`): أَيْنَ يَعْمَلُ الْأَبُ إِلْهَامُ؟
    1. فِي مُسْتَشْفَى الْحُكُوْمَةِ ✅
    2. فِي الْجَامِعَةِ
    3. فِي الْمَدْرَسَةِ
    4. فِي الْبَيْتِ
    - Kunci: pilihan ke-1: **فِي مُسْتَشْفَى الْحُكُوْمَةِ**
- [ ] **Soal 4** (`q4`): مَنْ رَبَّةُ الْبَيْتِ؟
    1. الْأُمُّ زَهْرَةُ ✅
    2. الْجَدَّةُ زَيْنَبُ
    3. الْأُخْتُ فَرِيْحَةُ
    4. الْعَمَّةُ
    - Kunci: pilihan ke-1: **الْأُمُّ زَهْرَةُ**
- [ ] **Soal 5** (`q5`): مَاذَا تُحِبُّ فَرِيْحَةُ؟
    1. كِتَابَةَ الْقِصَّةِ ✅
    2. كُرَةَ الْقَدَمِ
    3. الطَّبْخَ
    4. الرَّسْمَ
    - Kunci: pilihan ke-1: **كِتَابَةَ الْقِصَّةِ**
- [ ] **Soal 6** (`q6`): مَاذَا يُحِبُّ فَرْحَانُ؟
    1. كُرَةَ الْقَدَمِ ✅
    2. الْقِرَاءَةَ
    3. كِتَابَةَ الْقِصَّةِ
    4. الرِّيَاضَةَ الْبَدَنِيَّةَ
    - Kunci: pilihan ke-1: **كُرَةَ الْقَدَمِ**

### World 02 · `w02-istima-03` — Di mana mereka?

- [ ] **Soal 1** (`q1`): أَيْنَ يَقْرَأُ أَخِي الْقُرْآنَ؟
    1. فِي غُرْفَةِ الْمَكْتَبِ ✅
    2. فِي غُرْفَةِ النَّوْمِ
    3. فِي الْمَطْبَخِ
    4. فِي الْحَدِيْقَةِ
    - Kunci: pilihan ke-1: **فِي غُرْفَةِ الْمَكْتَبِ**
- [ ] **Soal 2** (`q2`): أَيْنَ يَأْكُلُ جَدِّي الرُّزَّ؟
    1. فِي غُرْفَةِ الْأَكْلِ ✅
    2. فِي غُرْفَةِ الْجُلُوْسِ
    3. فِي الْحَمَّامِ
    4. فِي غُرْفَةِ الِاسْتِقْبَالِ
    - Kunci: pilihan ke-1: **فِي غُرْفَةِ الْأَكْلِ**
- [ ] **Soal 3** (`q3`): أَيْنَ تُشَاهِدُ جَدَّتِي التِّلْفَازَ؟
    1. فِي غُرْفَةِ الْجُلُوْسِ ✅
    2. فِي الْمَطْبَخِ
    3. فِي غُرْفَةِ الْمَكْتَبِ
    4. فِي الْحَدِيْقَةِ
    - Kunci: pilihan ke-1: **فِي غُرْفَةِ الْجُلُوْسِ**
- [ ] **Soal 4** (`q4`): أَيْنَ تَقْرَأُ أُخْتِي الْقِصَّةَ؟
    1. فِي الْحَدِيْقَةِ ✅
    2. فِي غُرْفَةِ النَّوْمِ
    3. فِي غُرْفَةِ الْأَكْلِ
    4. فِي الْمَطْبَخِ
    - Kunci: pilihan ke-1: **فِي الْحَدِيْقَةِ**
- [ ] **Soal 5** (`q5`): مَاذَا يَفْعَلُ أَبِي؟
    1. يَكْتُبُ عَلَى الْحَاسُوْبِ ✅
    2. يَطْبُخُ الطَّعَامَ
    3. يُشَاهِدُ التِّلْفَازَ
    4. يَقْرَأُ الْقِصَّةَ
    - Kunci: pilihan ke-1: **يَكْتُبُ عَلَى الْحَاسُوْبِ**

### World 02 · `w02-istima-04` — Fī al-bait — rumah dan kamarku

- [ ] **Soal 1** (`q1`): كَيْفَ الْبَيْتُ؟
    1. كَبِيْرٌ وَجَمِيْلٌ وَنَظِيْفٌ ✅
    2. صَغِيْرٌ وَقَدِيْمٌ
    3. كَبِيْرٌ وَلٰكِنْ قَدِيْمٌ
    4. صَغِيْرٌ وَنَظِيْفٌ
    - Kunci: pilihan ke-1: **كَبِيْرٌ وَجَمِيْلٌ وَنَظِيْفٌ**
- [ ] **Soal 2** (`q2`): مَاذَا أَمَامَ الْبَيْتِ؟
    1. حَدِيْقَةٌ جَمِيْلَةٌ ✅
    2. مَسْجِدٌ كَبِيْرٌ
    3. مَدْرَسَةٌ
    4. مَطْبَخٌ
    - Kunci: pilihan ke-1: **حَدِيْقَةٌ جَمِيْلَةٌ**
- [ ] **Soal 3** (`q3`): مَا عَمَلُ الْأُمِّ؟
    1. طَبِيْبَةٌ ✅
    2. مُعَلِّمَةٌ
    3. طَالِبَةٌ
    4. رَبَّةُ الْبَيْتِ
    - Kunci: pilihan ke-1: **طَبِيْبَةٌ**
- [ ] **Soal 4** (`q4`): الْكُرْسِيُّ فِي غُرْفَتِي جَدِيْدٌ
    - Kunci: **خَطَأٌ (Salah)**
- [ ] **Soal 5** (`q5`): فِي غُرْفَتِي جِهَازُ تِلْفِزْيُوْنٍ جَدِيْدٌ
    - Kunci: **صَحِيْحٌ (Benar)**

### World 02 · `w02-qiraah-01` — Bacaan (1) — الْأُسْرَةُ السَّعِيْدَةُ

- [ ] **Soal 6** (`q6`): السَّيِّدَةُ مَرْيَمُ مُدَرِّسَةٌ بِالْمَدْرَسَةِ الثَّانَوِيَّةِ
    - Kunci: **خَطَأٌ (Salah)**
- [ ] **Soal 7** (`q7`): زَكَرِيَّا تِلْمِيْذٌ فِي الْمَدْرَسَةِ الِابْتِدَائِيَّةِ
    - Kunci: **خَطَأٌ (Salah)**

### World 03 · `w03-istima-02` — Waktu istirahat

- [ ] **Soal 1** (`q1`): مَتَى يَجْرِي هٰذَا الْحِوَارُ؟
    1. فِي وَقْتِ الِاسْتِرَاحَةِ ✅
    2. قَبْلَ الدَّرْسِ
    3. بَعْدَ صَلَاةِ الظُّهْرِ
    4. فِي الْبَيْتِ مَسَاءً
    - Kunci: pilihan ke-1: **فِي وَقْتِ الِاسْتِرَاحَةِ**
- [ ] **Soal 2** (`q2`): إِلَى أَيْنَ تَذْهَبُ الطَّالِبَةُ الْأُوْلَى؟
    1. إِلَى الْمَكْتَبَةِ ✅
    2. إِلَى الْمَقْصِفِ
    3. إِلَى الْمَسْجِدِ
    4. إِلَى الْمَلْعَبِ
    - Kunci: pilihan ke-1: **إِلَى الْمَكْتَبَةِ**
- [ ] **Soal 3** (`q3`): لِمَاذَا تَذْهَبُ الطَّالِبَةُ الثَّانِيَةُ إِلَى الْمَقْصِفِ؟
    1. لِتَشْتَرِيَ طَعَامًا وَشَرَابًا ✅
    2. لِتَقْرَأَ الْكُتُبَ
    3. لِتُصَلِّيَ الضُّحَى
    4. لِتَلْعَبَ مَعَ صَدِيْقَاتِهَا
    - Kunci: pilihan ke-1: **لِتَشْتَرِيَ طَعَامًا وَشَرَابًا**
- [ ] **Soal 4** (`q4`): أَيُّ كِتَابٍ تُفَضِّلُهُ الطَّالِبَةُ الْأُوْلَى؟
    1. كِتَابُ الْقِصَّةِ ✅
    2. كِتَابُ الرِّيَاضِيَّاتِ
    3. كِتَابُ التَّارِيْخِ
    4. كِتَابُ الْفِقْهِ
    - Kunci: pilihan ke-1: **كِتَابُ الْقِصَّةِ**

### World 03 · `w03-istima-03` — Inilah sekolahku

- [ ] **Soal 1** (`q1`): أَيْنَ تَقَعُ الْمَدْرَسَةُ؟
    1. فِي وَسَطِ الْمَدِيْنَةِ ✅
    2. فِي الْقَرْيَةِ
    3. بِجَانِبِ الْبَحْرِ
    4. أَمَامَ الْمُسْتَشْفَى
    - Kunci: pilihan ke-1: **فِي وَسَطِ الْمَدِيْنَةِ**
- [ ] **Soal 2** (`q2`): مَنْ مُدِيْرُ الْمَدْرَسَةِ؟
    1. الْأُسْتَاذُ الدُّكْتُوْرُ الزَّمْرَانِي ✅
    2. الْأُسْتَاذُ إِلْيَاسُ
    3. الْأُسْتَاذُ عَلِيٌّ
    4. الْأُسْتَاذَةُ فِطْرِيَّةُ
    - Kunci: pilihan ke-1: **الْأُسْتَاذُ الدُّكْتُوْرُ الزَّمْرَانِي**
- [ ] **Soal 3** (`q3`): أَيْنَ الْأُسْتَاذُ إِلْيَاسُ مُدَرِّسُ اللُّغَةِ الْعَرَبِيَّةِ؟
    1. فِي مَكْتَبِ هَيْئَةِ التَّدْرِيْسِ ✅
    2. فِي الْمَعْمَلِ
    3. فِي الْمَقْصِفِ
    4. فِي مَكْتَبِ الشُّؤُوْنِ الْإِدَارِيَّةِ
    - Kunci: pilihan ke-1: **فِي مَكْتَبِ هَيْئَةِ التَّدْرِيْسِ**
- [ ] **Soal 4** (`q4`): مَنِ الْأُسْتَاذُ عَلِيٌّ؟
    1. مُدَرِّسُ الْفِيْزِيَاءِ ✅
    2. مُدِيْرُ الْمَدْرَسَةِ
    3. مُوَظَّفٌ إِدَارِيٌّ
    4. مُدَرِّسُ اللُّغَةِ الْعَرَبِيَّةِ
    - Kunci: pilihan ke-1: **مُدَرِّسُ الْفِيْزِيَاءِ**
- [ ] **Soal 5** (`q5`): مَاذَا يَفْعَلُ بَعْضُ الطُّلَّابِ فِي الْمَسْجِدِ؟
    1. يُصَلُّوْنَ الضُّحَى ✅
    2. يَأْكُلُوْنَ
    3. يَلْعَبُوْنَ
    4. يَدْرُسُوْنَ الْفِيْزِيَاءَ
    - Kunci: pilihan ke-1: **يُصَلُّوْنَ الضُّحَى**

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

### World 06 · `w06-istima-03` — Menyimak dialog Mahmud dan Bagus

- [ ] **Soal 1** (`q1`): كَمِ السَّاعَةُ الْآنَ؟
    1. السَّاعَةُ الثَّامِنَةُ ✅
    2. السَّاعَةُ السَّابِعَةُ
    3. السَّاعَةُ الْعَاشِرَةُ
    4. السَّاعَةُ الثَّالِثَةُ
    - Kunci: pilihan ke-1: **السَّاعَةُ الثَّامِنَةُ**
- [ ] **Soal 2** (`q2`): أَيُّ حِصَّةٍ الْآنَ؟
    1. الْحِصَّةُ الثَّالِثَةُ ✅
    2. الْحِصَّةُ الْأُوْلَى
    3. الْحِصَّةُ الثَّامِنَةُ
    4. الْحِصَّةُ الْخَامِسَةُ
    - Kunci: pilihan ke-1: **الْحِصَّةُ الثَّالِثَةُ**
- [ ] **Soal 3** (`q3`): أَيُّ دَرْسٍ فِي هٰذِهِ الْحِصَّةِ؟
    1. الرِّيَاضِيَّاتُ ✅
    2. اللُّغَةُ الْعَرَبِيَّةُ
    3. الْفِقْهُ
    4. التَّارِيْخُ
    - Kunci: pilihan ke-1: **الرِّيَاضِيَّاتُ**
- [ ] **Soal 4** (`q4`): مَحْمُوْدٌ وَبَاغُوْسْ قَدْ عَمِلَا الْوَاجِبَ
    - Kunci: **صَحِيْحٌ (Benar)**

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
- [ ] Istimā': Ahmad dan siswa baru — hal. 11–12 (4 soal)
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
- [ ] Istimā': Benar atau salah — rumahku — hal. 44 (4 soal)
- [ ] Istimā': Anggota keluarga Farhan — hal. 43 (6 soal)
- [ ] Istimā': Di mana mereka? — hal. 40 (5 soal)
- [ ] Istimā': Fī al-bait — rumah dan kamarku — hal. 43–44 (5 soal)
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
- [ ] Istimā': Waktu istirahat — hal. 82 (4 soal)
- [ ] Istimā': Inilah sekolahku — hal. 83 (5 soal)
- [ ] Istimā': Pelajaran olahraga — hal. 83 (5 soal)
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
- [ ] Istimā': Hobi Ahmad Mujahid — hal. 124 (5 soal)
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
- [ ] Istimā': Menyimak hiwār 1 dan 3 — hal. 175–176 (5 soal)
- [ ] Istimā': Menyimak teks — kegiatan harianku — hal. 180 (5 soal)
- [ ] Istimā': Menyimak dialog Mahmud dan Bagus — hal. 178–179 (4 soal)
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
