"""Membuat docs/daftar-cek-guru.md dari file materi di content/.

Jalankan ulang setiap kali file materi berubah:
    python scripts/buat_daftar_cek.py
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from lughaverse.content import load_world, load_worlds  # noqa: E402

OUT = ROOT / "docs" / "daftar-cek-guru.md"
MAHARAH = {"istima": "Istimā'", "kalam": "Kalām", "qiraah": "Qirā'ah", "kitabah": "Kitābah"}
JENIS = {"mufradat": "Kosakata", "hiwar": "Hiwār", "tarakib": "Tarākīb"}


def key_text(q: dict) -> str:
    t, key = q["tipe"], q.get("jawaban")
    if t == "pilihan_ganda":
        return f"pilihan ke-{key + 1}: **{q['pilihan'][key]}**"
    if t == "benar_salah":
        return "**صَحِيْحٌ (Benar)**" if key else "**خَطَأٌ (Salah)**"
    if isinstance(key, list):
        return " / ".join(f"**{k}**" for k in key)
    return f"**{key}**"


def question_block(q: dict, n: int) -> list[str]:
    lines = [f"- [ ] **Soal {n}** (`{q['id']}`): {q.get('pertanyaan') or ' — '.join(q.get('kata', []))}"]
    if q["tipe"] == "pilihan_ganda":
        for i, p in enumerate(q["pilihan"]):
            mark = " ✅" if i == q["jawaban"] else ""
            lines.append(f"    {i + 1}. {p}{mark}")
    lines.append(f"    - Kunci: {key_text(q)}")
    return lines


def main() -> None:
    worlds = [(w, load_world(w["id"])) for w in load_worlds()]
    worlds = [(w, data) for w, data in worlds if data]

    checked_acts = [(w, a) for w, d in worlds for a in d["latihan"] if a.get("perlu_dicek")]
    extra_qs = [(w, a, q) for w, d in worlds for a in d["latihan"] for q in a["soal"]
                if q.get("sumber") == "tambahan"]

    out: list[str] = []
    out += [
        "# Daftar Cek Guru — Materi Lughaverse Academy",
        "",
        "> Dibuat otomatis oleh `scripts/buat_daftar_cek.py` dari folder `content/`.",
        "> Jangan mengedit file ini langsung; edit file `content/worldXX.yaml`, lalu jalankan ulang skripnya.",
        "",
        "Centang `[x]` setiap butir yang sudah diperiksa. Urutan prioritas: **A → B → C → D**.",
        "",
        "## Ringkasan",
        "",
        "| World | Latihan | Soal | A. Kunci perlu dicek | B. Soal tambahan |",
        "|---|---|---|---|---|",
    ]
    for w, d in worlds:
        acts = d["latihan"]
        out.append(
            f"| {w['id']:02d} {w['judul_id']} | {len(acts)} | {sum(len(a['soal']) for a in acts)} | "
            f"{sum(len(a['soal']) for ww, a in checked_acts if ww['id'] == w['id'])} soal | "
            f"{sum(1 for ww, _, _ in extra_qs if ww['id'] == w['id'])} soal |"
        )

    out += [
        "",
        "## Cara memperbaiki",
        "",
        "1. Buka file `content/worldXX.yaml` (di komputer atau langsung di GitHub dengan tombol ✏️ *Edit*).",
        "2. Cari id latihan atau soal yang tertulis di daftar ini (misalnya `w01-istima-01`, lalu `q3`).",
        "3. Ubah teks atau kuncinya:",
        "   - **Pilihan ganda:** `jawaban` adalah **nomor urut pilihan dimulai dari 0**. "
        "Pilihan pertama = `0`, kedua = `1`, ketiga = `2`, keempat = `3`.",
        "   - **Benar–salah:** `jawaban: true` (benar) atau `jawaban: false` (salah).",
        "   - **Susun kata / isian:** tulis kalimat yang benar; boleh lebih dari satu dalam daftar.",
        "4. Jika kunci sudah dicek, hapus baris `perlu_dicek: true` pada latihan itu.",
        "5. Simpan, lalu push ke GitHub (atau *Commit changes* jika mengedit di GitHub).",
        "",
        "Hati-hati dengan **spasi di awal baris** dan tanda kutip: file YAML peka terhadap keduanya. "
        "Jika ragu, kirimkan perubahan yang diinginkan dan minta dibantu mengeditkan.",
        "",
        "---",
        "",
        "## A. Kunci yang perlu dicek",
        "",
        "Kunci di bawah **diduga** dari teks buku: untuk istimā', jawabannya hanya ada di audio; untuk susun "
        "kata, urutan lain mungkin juga benar. Dengarkan audionya (folder `assets/audio/istima/`), lalu cocokkan.",
        "",
    ]
    for w, a in checked_acts:
        source = (f"Audio: `assets/audio/istima/{a['media']}`" if a.get("media")
                  else "Tanpa audio — periksa apakah ada urutan/jawaban lain yang juga benar")
        out += [
            f"### World {w['id']:02d} · `{a['id']}` — {a['judul']}",
            "",
            f"- {source} · Buku hal. {a.get('halaman', '-')}",
            "",
        ]
        for n, q in enumerate(a["soal"], 1):
            out += question_block(q, n)
        out.append("")

    out += [
        "---",
        "",
        "## B. Soal tambahan (tidak ada di buku)",
        "",
        "Soal ini disusun dari teks buku agar latihan lebih seimbang. Periksa apakah soal dan kuncinya tepat, "
        "atau hapus jika tidak diperlukan.",
        "",
    ]
    current = None
    for w, a, q in extra_qs:
        if current != a["id"]:
            current = a["id"]
            out += ["", f"### World {w['id']:02d} · `{a['id']}` — {a['judul']}", ""]
        n = a["soal"].index(q) + 1
        out += question_block(q, n)

    out += [
        "",
        "---",
        "",
        "## C. Harakat dan ketepatan teks Arab",
        "",
        "Semua teks Arab disalin dari gambar halaman buku. Bandingkan dengan buku pada halaman yang tertulis.",
        "",
    ]
    for w, d in worlds:
        out += [f"### World {w['id']:02d} — {w['judul_ar']} ({w['judul_id']})", ""]
        for m in d.get("materi", []):
            size = (f"{len(m['kata'])} kata" if m["jenis"] == "mufradat"
                    else f"{len(m['baris'])} baris" if m["jenis"] == "hiwar"
                    else f"{len(m.get('tabel', {}).get('baris', []))} baris tabel")
            out.append(f"- [ ] {JENIS[m['jenis']]}: {m['judul']} — hal. {m.get('halaman', '-')} ({size})")
        for a in d["latihan"]:
            extra = " + teks bacaan" if a.get("teks") else ""
            out.append(f"- [ ] {MAHARAH[a['maharah']]}: {a['judul']} — hal. {a.get('halaman', '-')} "
                       f"({len(a['soal'])} soal{extra})")
        out.append("")

    out += [
        "---",
        "",
        "## D. Catatan khusus",
        "",
        "- [ ] **World 06, kosakata:** buku menulis أَغْسِلُ فِي الْحَمَّامِ; aplikasi memakai "
        "أَغْتَسِلُ فِي الْحَمَّامِ (mandi). Tentukan mana yang dipakai.",
        "- [ ] **World 06, bilangan:** kunci soal bilangan–ma'dud disusun dengan kaidah 'adad "
        "(bukan dari kunci buku). Periksa sekilas.",
        "- [ ] **Kalām (semua World):** periksa perintah, konteks untuk AI, dan kosakata target. "
        "Setelah kunci Groq aktif, coba 5–10 rekaman dan bandingkan nilai AI dengan penilaian Anda.",
        "- [ ] **Latihan yang tidak dimasukkan:** latihan bergambar, teka-teki silang, dan karangan bebas di buku "
        "tidak dimasukkan karena butuh gambar atau tidak bisa dinilai otomatis.",
        "",
    ]

    OUT.write_text("\n".join(out), encoding="utf-8")
    print(f"Ditulis: {OUT.relative_to(ROOT)} — A: {sum(len(a['soal']) for _, a in checked_acts)} soal, "
          f"B: {len(extra_qs)} soal")


if __name__ == "__main__":
    main()
