"""Halaman satu World: materi (mufradat, hiwār, tarākīb) dan daftar latihan per maharah."""

import html

import streamlit as st

from lughaverse import gamification as g
from lughaverse import nav, ui
from lughaverse.auth import current_profile
from lughaverse.content import load_world, load_worlds, required_activity_ids
from lughaverse.db import user_client

TAB_MATERI, TAB_LATIHAN = "📚 Materi", "📝 Latihan"

MAHARAH_ORDER = [
    ("istima", "🎧 Istimā'", "الِاسْتِمَاعُ"),
    ("kalam", "🗣️ Kalām", "الْكَلَامُ"),
    ("qiraah", "📖 Qirā'ah", "الْقِرَاءَةُ"),
    ("kitabah", "✍️ Kitābah", "الْكِتَابَةُ"),
]


@st.cache_data
def _worlds() -> list[dict]:
    return load_worlds()


@st.cache_data
def _world(world_id: int) -> dict | None:
    return load_world(world_id)


@st.cache_data(ttl=3000, show_spinner=False)
def _signed_media_url(path: str, _client_key: str) -> str | None:
    """Link sementara (1 jam) ke file di bucket media-buku; None jika file belum diunggah."""
    try:
        res = user_client().storage.from_("media-buku").create_signed_url(path, 3600)
    except Exception:
        return None
    return res.get("signedUrl") or res.get("signedURL")


def show_media(path: str | None) -> None:
    if not path:
        return
    url = _signed_media_url(path, st.session_state.get("profile", {}).get("id", ""))
    if url is None:
        st.caption(f"🎬 Media `{path}` belum diunggah ke Supabase Storage (bucket `media-buku`).")
    elif path.endswith(".mp3"):
        st.audio(url)
    else:
        st.video(url)


def best_scores(student_id: str) -> dict[str, float]:
    rows = (user_client().table("attempts").select("activity_id, score")
            .eq("student_id", student_id).execute().data)
    best: dict[str, float] = {}
    for r in rows:
        best[r["activity_id"]] = max(best.get(r["activity_id"], 0.0), float(r["score"]))
    return best


def next_world(world_id: int) -> dict | None:
    """World sesudah `world_id` di peta, atau None jika ini World terakhir."""
    ids = [w["id"] for w in _worlds()]
    i = ids.index(world_id) if world_id in ids else -1
    return _worlds()[i + 1] if 0 <= i < len(ids) - 1 else None


def next_world_button(world_id: int, key: str) -> None:
    """Tombol "Buka World berikutnya" (dipakai setelah World lulus)."""
    nxt = next_world(world_id)
    if nxt is None:
        st.success("🎓 Selamat! Kamu sudah menuntaskan semua World.")
        if st.button("🗺️ Ke Peta World", key=key, type="primary", width="stretch"):
            nav.go("peta")
    elif st.button(f"🚀 Buka World berikutnya: World {nxt['id']:02d} · {nxt['judul_id']}",
                   key=key, type="primary", width="stretch"):
        nav.go("world", world_id=nxt["id"], world_tab=TAB_MATERI)


def world_status_map(student_id: str) -> tuple[dict[int, str], dict[str, float]]:
    worlds = _worlds()
    activities = {w["id"]: required_activity_ids(_world(w["id"])) for w in worlds}
    best = best_scores(student_id)
    return g.world_statuses([w["id"] for w in worlds], activities, best), best


def next_action_button(world_id: int, activity_id: str, student_id: str, key: str) -> None:
    """Tombol sesudah latihan selesai: lanjut ke latihan berikutnya, atau buka World berikutnya
    jika semua latihan wajib sudah dikerjakan dan nilai World sudah lulus."""
    statuses, best = world_status_map(student_id)
    acts = (_world(world_id) or {}).get("latihan", [])
    kind, target = g.next_step(acts, activity_id, best, statuses.get(world_id) == "selesai")
    if kind == "world":
        next_world_button(world_id, key=key)
        return
    if kind == "latihan":
        act = next(a for a in acts if a["id"] == target)
        label = f"Lanjut: {act['judul']} →"
    else:
        label = "📝 Menu latihan"
    if st.button(label, key=key, type="primary", width="stretch"):
        st.session_state.pop("latihan_state", None)
        if kind == "latihan":
            nav.go("latihan", activity_id=target, world_id=world_id)
        nav.go("world", world_id=world_id, world_tab=TAB_LATIHAN)


# ---------------------------------------------------------------- materi

def _cell(text: str) -> str:
    """Sel tabel: teks Arab memakai font Arab, teks lain di-escape biasa."""
    return ui.arabic_inline(text) if ui.has_arabic(text) else html.escape(text)


def _render_materi(m: dict) -> None:
    show_media(m.get("media"))
    if m["jenis"] == "mufradat":
        for k in m["kata"]:
            left, right = st.columns([2, 3])
            left.markdown(k["id"])
            with right:
                ui.arabic(k["ar"], size="1.5rem")
    elif m["jenis"] == "hiwar":
        for b in m["baris"]:
            ui.hiwar_line(b["nama"], b["teks"])
    elif m["jenis"] == "tarakib":
        if m.get("penjelasan"):
            st.write(m["penjelasan"])
        tabel = m.get("tabel")
        if tabel:
            header = "".join(f"<th>{h}</th>" for h in tabel["kolom"])
            body = "".join(
                "<tr>" + "".join(f"<td>{_cell(c)}</td>" for c in row) + "</tr>"
                for row in tabel["baris"]
            )
            st.markdown(f"<table style='width:100%'><tr>{header}</tr>{body}</table>",
                        unsafe_allow_html=True)


# ---------------------------------------------------------------- halaman

def render() -> None:
    profile = current_profile()
    world_id = st.session_state.get("world_id")
    world_meta = next((w for w in _worlds() if w["id"] == world_id), None)
    if world_meta is None:
        st.info("Pilih World dari Peta World.")
        if st.button("Ke Peta World"):
            nav.go("peta")
        return

    statuses, best = world_status_map(profile["id"])
    if st.button("← Peta World"):
        nav.go("peta")

    ui.arabic(world_meta["judul_ar"], size="2.4rem", center=True)
    st.markdown(f"<h3 style='text-align:center;margin-top:0'>World {world_id:02d} · "
                f"{world_meta['judul_id']}</h3>", unsafe_allow_html=True)
    st.caption(f"🎯 Tujuan: {world_meta['kompetensi']}")

    if statuses.get(world_id) == "terkunci":
        st.warning("World ini masih terkunci. Capai nilai World minimal "
                   f"{g.WORLD_PASS_SCORE} di World sebelumnya (rata-rata skor terbaik semua latihan wajib).")
        return

    world = _world(world_id)
    if not world:
        st.info("Materi World ini sedang disiapkan.")
        return

    required = required_activity_ids(world)
    score = g.world_score(required, best)
    done_count = sum(1 for a in required if a in best)
    if statuses.get(world_id) == "selesai":
        st.success(f"🏆 Nilai World {score:g} — World ini sudah lulus (minimal {g.WORLD_PASS_SCORE}).")
        next_world_button(world_id, key="next_world_top")
    else:
        st.info(f"📊 Nilai World saat ini **{score:g}** dari minimal **{g.WORLD_PASS_SCORE}** · "
                f"{done_count}/{len(required)} latihan wajib sudah dikerjakan. "
                "Nilai World = rata-rata skor terbaik semua latihan wajib (yang belum dikerjakan dihitung 0). "
                "Ulangi latihan untuk menaikkan skor terbaikmu.")

    # Kembali dari halaman latihan langsung ke tab Latihan (lihat views/latihan.py).
    tab_materi, tab_latihan = st.tabs([TAB_MATERI, TAB_LATIHAN],
                                      default=st.session_state.get("world_tab", TAB_MATERI))

    with tab_materi:
        for m in world.get("materi", []):
            with st.expander(m["judul"]):
                _render_materi(m)

    with tab_latihan:
        acts = world.get("latihan", [])
        for key, label, label_ar in MAHARAH_ORDER:
            group = [a for a in acts if a["maharah"] == key]
            if not group:
                continue
            st.markdown(f"#### {label} · {ui.arabic_inline(label_ar, '1.2rem')}", unsafe_allow_html=True)
            for a in group:
                score = best.get(a["id"])
                with st.container(border=True):
                    left, mid, right = st.columns([4, 2, 1.4])
                    extra = " · ⭐ latihan tambahan (tidak wajib)" if a.get("opsional") else ""
                    left.markdown(f"**{a['judul']}**  \n<span class='lv-muted'>{len(a['soal'])} soal{extra}</span>",
                                  unsafe_allow_html=True)
                    if score is None:
                        mid.markdown("Belum dikerjakan")
                    else:
                        icon = "✅" if score >= g.UNLOCK_MIN_SCORE else "🔁"
                        mid.markdown(f"{icon} Skor terbaik **{score:g}**")
                    if right.button("Kerjakan" if score is None else "Ulangi",
                                    key=f"go_{a['id']}", type="primary" if score is None else "secondary",
                                    width="stretch"):
                        nav.go("latihan", activity_id=a["id"], world_id=world_id)
