"""Halaman mini-game (opsional, menambah XP dan menjaga streak).

Permainan: Tantangan Harian, Arabic Connect, Kartu Memori, Susun Kalimat, Ketik Arab, Mendengar.
Kosakata berasal dari materi buku + bank kosakata (content/bank_kosakata.csv) untuk World yang
sudah terbuka. Semua permainan berbagi batas 50 XP per hari.
"""

import html
import json
import random
import uuid
from datetime import datetime, time, timezone

import streamlit as st

from lughaverse import bank, minigame, ui
from lughaverse import gamification as g
from lughaverse.arabic import same_text
from lughaverse.auth import current_profile
from lughaverse.content import load_world, load_worlds
from lughaverse.db import service_client, user_client
from views.world import world_status_map

STATE = "minigame_state"   # Tantangan Harian (nama lama dipertahankan)

GAMES = {
    "harian": (":material/today: Tantangan Harian", "10 soal kosakata yang berganti setiap hari."),
    "connect": (":material/link: Arabic Connect", "Klik kata Arab, lalu klik artinya yang cocok."),
    "memori": (":material/style: Kartu Memori", "Balik dua kartu untuk menemukan pasangan kata Arab dan artinya."),
    "susun": (":material/extension: Susun Kalimat", "Klik kata-kata sesuai urutan kalimat yang benar."),
    "ketik": (":material/keyboard: Ketik Arab", "Terjemahkan kata bahasa Indonesia ke bahasa Arab dengan mengetik."),
    "dengar": (":material/headphones: Mendengar", "Dengarkan ungkapan bahasa Arab, lalu pilih artinya."),
}


@st.cache_data
def _worlds_content() -> dict[int, dict]:
    return {w["id"]: load_world(w["id"]) for w in load_worlds()}


@st.cache_data
def _pools(open_ids: tuple[int, ...]) -> tuple[list[dict], list[dict]]:
    worlds = _worlds_content()
    return bank.words_pool(worlds, list(open_ids)), bank.sentences_pool(worlds, list(open_ids))


def _xp_today(student_id: str) -> int:
    """XP mini-game yang sudah didapat hari ini (WIB), untuk batas 50 XP per hari."""
    start = datetime.combine(g.today_wib(), time.min, tzinfo=g.WIB).astimezone(timezone.utc)
    rows = (user_client().table("activity_log").select("xp_delta")
            .eq("student_id", student_id).eq("kind", "minigame")
            .gte("created_at", start.isoformat()).execute().data)
    return sum(r["xp_delta"] for r in rows)


def _award(profile: dict, game: str, ref: str, correct: int, total: int) -> tuple[int, int]:
    """Catat satu ronde ke jurnal; XP dibatasi 50 per hari untuk semua mini-game."""
    xp = g.minigame_xp(correct, _xp_today(profile["id"]))
    dinar = g.dinar_for_xp(xp)
    service_client().rpc("record_activity", {
        "p_student": profile["id"], "p_kind": "minigame", "p_ref": ref,
        "p_title": f"{GAMES[game][0].split(' ', 1)[1]} — {correct}/{total} benar",
        "p_xp": xp, "p_dinar": dinar, "p_detail": {"permainan": game, "benar": correct, "total": total},
    }).execute()
    current_profile(refresh=True)
    return xp, dinar


def _result(state: dict, correct: int, total: int, key: str) -> bool:
    """Layar hasil ronde. Mengembalikan True jika siswa menekan 'Main lagi'."""
    st.metric("Hasil", f"{correct} / {total} benar")
    xp, dinar = state["awarded"]
    if xp:
        st.success(f"+{xp} XP · +{dinar} Dinar")
    elif correct == 0:
        st.info("Belum ada jawaban yang benar. Pelajari kosakata di halaman World, lalu coba lagi!")
    else:
        st.info("Batas 50 XP mini-game hari ini sudah tercapai. Main lagi untuk latihan, ya!")
    if total and correct == total:
        st.balloons()
    return st.button("Main lagi", key=f"again_{key}", type="primary")


def _new_state(game: str, **fields) -> dict:
    state = {"rid": uuid.uuid4().hex[:8], "awarded": None, **fields}
    st.session_state[f"mg_{game}"] = state
    return state


# ---------------------------------------------------------------- 1. Tantangan Harian

def _daily_finish(profile: dict, state: dict) -> None:
    correct = sum(state["results"])
    xp, dinar = _award(profile, "harian", f"kosakata-{state['day']}", correct, len(state["questions"]))
    state.update(finished=True, xp=xp, dinar=dinar)


def _daily_play(profile: dict, state: dict) -> None:
    questions, i = state["questions"], state["index"]
    q = questions[i]
    st.progress(i / len(questions), text=f"Soal {i + 1} dari {len(questions)} · "
                                         f"{sum(state['results'])} benar")
    with st.container(border=True):
        if q["jenis"] == "ar_id":
            st.caption("Apa arti kata ini?")
            ui.arabic(q["soal"], size="2.6rem", center=True)
        else:
            st.caption("Pilih kata Arab yang artinya:")
            st.markdown(f"<h2 style='text-align:center'>{html.escape(q['soal'])}</h2>", unsafe_allow_html=True)

    answered = state["answered"]
    with st.container(key="lv-game"):
        cols = st.columns(2)
        for n, option in enumerate(q["pilihan"]):
            label = option
            if answered is not None:
                label = f":material/check_circle: {option}" if n == q["jawaban"] else f":material/cancel: {option}" if n == answered else option
            if cols[n % 2].button(label, key=f"opt_{i}_{n}", width="stretch", disabled=answered is not None):
                state["answered"] = n
                state["results"].append(n == q["jawaban"])
                st.rerun()

    if answered is not None:
        (st.success("Benar!", icon=":material/celebration:") if answered == q["jawaban"]
         else st.error("Belum tepat. Jawaban yang benar ditandai tanda centang.", icon=":material/close:"))
        last = i == len(questions) - 1
        if st.button("Lihat hasil" if last else "Lanjut", type="primary", key=f"next_{i}"):
            if last:
                _daily_finish(profile, state)
            else:
                state.update(index=i + 1, answered=None)
            st.rerun()


def _game_daily(profile: dict, words: list[dict]) -> None:
    today = g.today_wib()
    todays = minigame.words_of_the_day(words, today)
    if todays:
        ui.section("Kosakata hari ini", "sparkle")
        cols = st.columns(len(todays))
        for col, w in zip(cols, todays):
            with col, st.container(border=True):
                ui.arabic(w["ar"], size="1.8rem", center=True)
                st.markdown(f"<div style='text-align:center'>{html.escape(w['id'])}</div>", unsafe_allow_html=True)

    questions = minigame.daily_questions(words, profile["id"], today)
    if not questions:
        st.info("Kosakata belum cukup untuk bermain. Buka World yang sudah berisi materi terlebih dahulu.")
        return

    state = st.session_state.get(STATE)
    if state is None or state["day"] != today.isoformat():
        ui.section("Tantangan hari ini", "target")
        st.write(f"{len(questions)} soal dari kosakata World yang sudah terbuka. Soal berganti setiap hari.")
        if st.button("Mulai", type="primary"):
            st.session_state[STATE] = {"day": today.isoformat(), "questions": questions, "index": 0,
                                       "answered": None, "results": [], "finished": False}
            st.rerun()
        return

    if state["finished"]:
        state["awarded"] = (state["xp"], state["dinar"])
        if _result(state, sum(state["results"]), len(state["questions"]), "harian"):
            st.session_state.pop(STATE)
            st.rerun()
        return
    _daily_play(profile, state)


# ---------------------------------------------------------------- 2. Arabic Connect

def _game_connect(profile: dict, words: list[dict]) -> None:
    state = st.session_state.get("mg_connect")
    if state is None:
        rnd = minigame.connect_round(words, random.Random())
        if len(rnd["pairs"]) < 3:
            st.info("Kosakata belum cukup untuk permainan ini.")
            return
        state = _new_state("connect", **rnd, matched=[], selected=None, mistakes=0)

    pairs, matched = state["pairs"], state["matched"]
    if state["awarded"]:
        if _result(state, max(0, len(pairs) - state["mistakes"]), len(pairs), "connect"):
            st.session_state.pop("mg_connect")
            st.rerun()
        return

    st.progress(len(matched) / len(pairs), text=f"{len(matched)} dari {len(pairs)} pasangan · "
                                                f"{state['mistakes']} salah")
    flash = state.pop("flash", None)
    if flash:
        st.error(flash)
    rid = state["rid"]
    with st.container(key="lv-game"):
        left, right = st.columns(2)
        left.caption("Kata Arab")
        right.caption("Arti")
        for i, p in enumerate(pairs):
            label = f":material/check_circle: {p['ar']}" if i in matched else p["ar"]
            if left.button(label, key=f"cl_{rid}_{i}", width="stretch", disabled=i in matched,
                           type="primary" if state["selected"] == i else "secondary"):
                state["selected"] = i
                st.rerun()
        for j in state["right"]:
            label = f":material/check_circle: {pairs[j]['id']}" if j in matched else pairs[j]["id"]
            if right.button(label, key=f"cr_{rid}_{j}", width="stretch", disabled=j in matched):
                if state["selected"] is None:
                    state["flash"] = "Pilih dulu kata Arab di kolom kiri."
                elif state["selected"] == j:
                    matched.append(j)
                else:
                    state["mistakes"] += 1
                    state["flash"] = "Belum cocok. Coba lagi!"
                state["selected"] = None
                if len(matched) == len(pairs):
                    correct = max(0, len(pairs) - state["mistakes"])
                    state["awarded"] = _award(profile, "connect", f"connect-{rid}", correct, len(pairs))
                st.rerun()


# ---------------------------------------------------------------- 3. Kartu Memori

def _game_memory(profile: dict, words: list[dict]) -> None:
    state = st.session_state.get("mg_memori")
    if state is None:
        cards = minigame.memory_round(words, random.Random())
        if len(cards) < 6:
            st.info("Kosakata belum cukup untuk permainan ini.")
            return
        state = _new_state("memori", cards=cards, matched=[], open=[], moves=0)

    cards, n_pairs = state["cards"], len(state["cards"]) // 2
    # nilai: penuh jika hanya butuh sedikit langkah; berkurang 1 untuk setiap 2 langkah berlebih
    correct = max(1, n_pairs - max(0, state["moves"] - (n_pairs + 2)) // 2)
    if state["awarded"]:
        st.caption(f"Selesai dalam {state['moves']} langkah.")
        if _result(state, correct, n_pairs, "memori"):
            st.session_state.pop("mg_memori")
            st.rerun()
        return

    st.progress(len(state["matched"]) / len(cards),
                text=f"{len(state['matched']) // 2} dari {n_pairs} pasangan · {state['moves']} langkah")
    if len(state["open"]) == 2:
        st.warning("Belum cocok. Klik kartu lain untuk menutup kedua kartu ini.")
    rid = state["rid"]
    with st.container(key="lv-memori"):   # kartu persegi, 4 per baris juga di HP (CSS di lughaverse/ui.py)
        for i, c in enumerate(cards):
            if i % 4 == 0:
                cols = st.columns(4)
            face_up = i in state["matched"] or i in state["open"]
            label = (":material/check_circle: " if i in state["matched"] else "") + c["text"] if face_up else "؟"
            if cols[i % 4].button(label, key=f"card_{rid}_{i}", width="stretch",
                                  disabled=i in state["matched"]):
                if len(state["open"]) == 2:
                    state["open"] = []
                if i not in state["open"]:
                    state["open"].append(i)
                if len(state["open"]) == 2:
                    state["moves"] += 1
                    a, b = (cards[k] for k in state["open"])
                    if a["pair"] == b["pair"] and a["side"] != b["side"]:
                        state["matched"] += state["open"]
                        state["open"] = []
                if len(state["matched"]) == len(cards):
                    done = max(1, n_pairs - max(0, state["moves"] - (n_pairs + 2)) // 2)
                    state["awarded"] = _award(profile, "memori", f"memori-{rid}", done, n_pairs)
                st.rerun()


# ---------------------------------------------------------------- 4. Susun Kalimat

def _game_sentences(profile: dict, sentences: list[dict]) -> None:
    state = st.session_state.get("mg_susun")
    if state is None:
        items = minigame.sentence_round(sentences, random.Random())
        if not items:
            st.info("Belum ada kalimat untuk World yang terbuka.")
            return
        state = _new_state("susun", items=items, idx=0, chosen=[], checked=None, results=[])

    items = state["items"]
    if state["awarded"]:
        if _result(state, sum(state["results"]), len(items), "susun"):
            st.session_state.pop("mg_susun")
            st.rerun()
        return

    item, rid = items[state["idx"]], state["rid"]
    st.progress(state["idx"] / len(items), text=f"Kalimat {state['idx'] + 1} dari {len(items)}")
    st.caption(f"Petunjuk: {item['id']}")
    words = item["kata"]
    answer = " ".join(words[k] for k in state["chosen"])
    with st.container(border=True):
        if answer:
            ui.arabic(answer, size="1.9rem", center=True)
        else:
            st.caption("Klik kata di bawah sesuai urutan yang benar…")

    with st.container(key="lv-game"):
        cols = st.columns(min(4, len(words)))
        for k, w in enumerate(words):
            if cols[k % len(cols)].button(w, key=f"w_{rid}_{state['idx']}_{k}", width="stretch",
                                          disabled=k in state["chosen"] or state["checked"] is not None):
                state["chosen"].append(k)
                st.rerun()

    if state["checked"] is None:
        c1, c2, c3 = st.columns(3)
        if c1.button("Hapus terakhir", icon=":material/undo:", key=f"undo_{rid}", disabled=not state["chosen"]):
            state["chosen"].pop()
            st.rerun()
        if c2.button("Ulangi", icon=":material/restart_alt:", key=f"reset_{rid}", disabled=not state["chosen"]):
            state["chosen"] = []
            st.rerun()
        if c3.button("Periksa", key=f"check_{rid}", type="primary",
                     disabled=len(state["chosen"]) < len(words)):
            state["checked"] = same_text(answer, item["ar"])
            state["results"].append(state["checked"])
            st.rerun()
    else:
        if state["checked"]:
            st.success("Benar!", icon=":material/celebration:")
        else:
            st.error("Belum tepat. Kalimat yang benar:")
            ui.arabic(item["ar"], size="1.6rem")
        last = state["idx"] == len(items) - 1
        if st.button("Lihat hasil" if last else "Lanjut", key=f"next_susun_{rid}", type="primary"):
            if last:
                state["awarded"] = _award(profile, "susun", f"susun-{rid}", sum(state["results"]), len(items))
            else:
                state.update(idx=state["idx"] + 1, chosen=[], checked=None)
            st.rerun()


# ---------------------------------------------------------------- 5. Ketik Arab

def _game_typing(profile: dict, words: list[dict]) -> None:
    state = st.session_state.get("mg_ketik")
    if state is None:
        items = minigame.typing_round(words, random.Random())
        if not items:
            st.info("Kosakata belum cukup untuk permainan ini.")
            return
        state = _new_state("ketik", items=items, idx=0, checked=None, results=[], hint=False)

    items = state["items"]
    if state["awarded"]:
        if _result(state, sum(state["results"]), len(items), "ketik"):
            st.session_state.pop("mg_ketik")
            st.rerun()
        return

    item, rid = items[state["idx"]], state["rid"]
    st.progress(state["idx"] / len(items), text=f"Kata {state['idx'] + 1} dari {len(items)}")
    with st.container(border=True):
        st.caption("Tulis dalam bahasa Arab:")
        st.markdown(f"<h2 style='text-align:center'>{html.escape(item['id'])}</h2>", unsafe_allow_html=True)
    typed = st.text_input("Jawaban (huruf Arab)", key=f"ketik_{rid}_{state['idx']}",
                          disabled=state["checked"] is not None)
    st.caption("Harakat tidak wajib. Di HP, ganti keyboard ke bahasa Arab; "
               "di laptop Windows, tambahkan keyboard Arab lalu tekan Win + Spasi untuk berpindah.")
    if state["hint"]:
        first = item["ar"].strip()[0]
        st.info(f"Petunjuk: diawali huruf {first} · kata Arabnya {len(item['ar'].split())} kata")

    if state["checked"] is None:
        c1, c2 = st.columns(2)
        if c1.button("Petunjuk", icon=":material/lightbulb:", key=f"hint_{rid}_{state['idx']}", disabled=state["hint"]):
            state["hint"] = True
            st.rerun()
        if c2.button("Periksa", key=f"check_ketik_{rid}", type="primary"):
            if not typed.strip():
                st.error("Tulis jawabanmu terlebih dahulu.")
            else:
                state["checked"] = minigame.check_typed(typed, item["diterima"])
                state["results"].append(state["checked"])
                st.rerun()
    else:
        if state["checked"]:
            st.success("Benar!", icon=":material/celebration:")
        else:
            st.error("Belum tepat. Jawaban yang benar:")
        ui.arabic(" / ".join(item["diterima"]), size="1.7rem")
        last = state["idx"] == len(items) - 1
        if st.button("Lihat hasil" if last else "Lanjut", key=f"next_ketik_{rid}", type="primary"):
            if last:
                state["awarded"] = _award(profile, "ketik", f"ketik-{rid}", sum(state["results"]), len(items))
            else:
                state.update(idx=state["idx"] + 1, checked=None, hint=False)
            st.rerun()


# ---------------------------------------------------------------- 6. Mendengar

def _speak_button(text: str, uid: str) -> None:
    """Tombol putar suara memakai suara bahasa Arab bawaan browser/HP (gratis, tanpa server)."""
    st.html(f"""
<div style="text-align:center;margin:.4rem 0 .8rem">
  <button id="lvs-{uid}" style="font:600 1.1rem Inter,system-ui,sans-serif;padding:.7rem 1.5rem;min-height:48px;
          border-radius:14px;border:1px solid #D4AF37;background:#0F4D3A;color:#fff;cursor:pointer;
          display:inline-flex;align-items:center;gap:.5rem">
    <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"
         stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M11 5 6 9H2v6h4l5 4z"/>
      <path d="M15.54 8.46a5 5 0 0 1 0 7.07"/><path d="M19.07 4.93a10 10 0 0 1 0 14.14"/></svg>
    Putar suara</button>
  <div id="lvs-msg-{uid}" style="font-size:.85rem;opacity:.75;margin-top:.4rem"></div>
</div>
<script>
(function () {{
  const text = {json.dumps(text)};
  const btn = document.getElementById("lvs-{uid}");
  const msg = document.getElementById("lvs-msg-{uid}");
  if (!btn) return;
  btn.addEventListener("click", function () {{
    if (!("speechSynthesis" in window)) {{
      msg.textContent = "Browser ini tidak bisa memutar suara. Pakai tombol 'Tampilkan tulisan'.";
      return;
    }}
    const u = new SpeechSynthesisUtterance(text);
    u.lang = "ar-SA";
    u.rate = 0.8;
    const voices = speechSynthesis.getVoices();
    const voice = voices.find(v => (v.lang || "").toLowerCase().startsWith("ar"));
    if (voice) {{ u.voice = voice; msg.textContent = ""; }}
    else if (voices.length) {{
      // daftar suara sudah termuat tetapi tidak ada bahasa Arab
      msg.textContent = "Suara bahasa Arab tidak ditemukan di perangkat ini. Jika tidak terdengar, pakai 'Tampilkan tulisan'.";
    }}
    speechSynthesis.cancel();
    speechSynthesis.speak(u);
  }});
}})();
</script>""", unsafe_allow_javascript=True)


def _game_listening(profile: dict, words: list[dict]) -> None:
    state = st.session_state.get("mg_dengar")
    if state is None:
        items = minigame.listening_round(words, random.Random())
        if not items:
            st.info("Kosakata belum cukup untuk permainan ini.")
            return
        state = _new_state("dengar", items=items, idx=0, answered=None, results=[], show_text=False)

    items = state["items"]
    if state["awarded"]:
        if _result(state, sum(state["results"]), len(items), "dengar"):
            st.session_state.pop("mg_dengar")
            st.rerun()
        return

    q, rid, i = items[state["idx"]], state["rid"], state["idx"]
    st.progress(i / len(items), text=f"Ungkapan {i + 1} dari {len(items)} · {sum(state['results'])} benar")
    with st.container(border=True):
        st.caption("Dengarkan, lalu pilih artinya.")
        _speak_button(q["soal"], f"{rid}{i}")
        if state["show_text"] or state["answered"] is not None:
            ui.arabic(q["soal"], size="2rem", center=True)
        elif st.button("Tampilkan tulisan", icon=":material/visibility:", key=f"show_{rid}_{i}"):
            state["show_text"] = True
            st.rerun()

    answered = state["answered"]
    with st.container(key="lv-game"):
        cols = st.columns(2)
        for n, option in enumerate(q["pilihan"]):
            label = option
            if answered is not None:
                label = f":material/check_circle: {option}" if n == q["jawaban"] else f":material/cancel: {option}" if n == answered else option
            if cols[n % 2].button(label, key=f"lopt_{rid}_{i}_{n}", width="stretch",
                                  disabled=answered is not None):
                state["answered"] = n
                state["results"].append(n == q["jawaban"])
                st.rerun()

    if answered is not None:
        (st.success("Benar!", icon=":material/celebration:") if answered == q["jawaban"]
         else st.error("Belum tepat. Jawaban yang benar ditandai tanda centang.", icon=":material/close:"))
        last = i == len(items) - 1
        if st.button("Lihat hasil" if last else "Lanjut", key=f"next_dengar_{rid}", type="primary"):
            if last:
                state["awarded"] = _award(profile, "dengar", f"dengar-{rid}", sum(state["results"]), len(items))
            else:
                state.update(idx=i + 1, answered=None, show_text=False)
            st.rerun()


# ---------------------------------------------------------------- halaman

def render() -> None:
    profile = current_profile()
    xp_today = _xp_today(profile["id"])
    ui.page_header("Mini-game", "Opsional. 5 XP per jawaban benar, maksimal "
                   f"{g.MINIGAME_DAILY_XP_CAP} XP per hari untuk semua mini-game (hari ini: {xp_today} XP). "
                   "Bermain juga menjaga streak-mu!", icon_name="gamepad", eyebrow="Pengayaan")

    statuses, _ = world_status_map(profile["id"])
    open_ids = tuple(wid for wid, s in statuses.items() if s != "terkunci")
    words, sentences = _pools(open_ids)

    game = st.segmented_control("Pilih permainan", list(GAMES), format_func=lambda k: GAMES[k][0],
                                default="harian", required=True, key="mg_game") or "harian"
    st.caption(GAMES[game][1])

    {"harian": lambda: _game_daily(profile, words),
     "connect": lambda: _game_connect(profile, words),
     "memori": lambda: _game_memory(profile, words),
     "susun": lambda: _game_sentences(profile, sentences),
     "ketik": lambda: _game_typing(profile, words),
     "dengar": lambda: _game_listening(profile, words)}[game]()
