from datetime import date, datetime, timezone

from lughaverse import gamification as g


def test_level_thresholds():
    assert [g.xp_for_level(n) for n in (1, 2, 3, 4, 5)] == [0, 100, 300, 600, 1000]
    assert g.level_from_xp(0) == 1
    assert g.level_from_xp(99) == 1
    assert g.level_from_xp(100) == 2
    assert g.level_from_xp(599) == 3
    assert g.level_from_xp(600) == 4


def test_level_progress():
    assert g.level_progress(150) == (2, 50, 200)


def test_rewards():
    assert g.activity_xp(3) == 50
    assert g.kalam_xp(100) == 50
    assert g.kalam_xp(75) == 38
    assert g.dinar_for_xp(55) == 5


def test_attempt_xp_prevents_farming():
    assert g.attempt_xp(4, None) == 60          # pertama kali: 4×10 + 20
    assert g.attempt_xp(4, 4) == 0              # mengulang dengan hasil sama
    assert g.attempt_xp(6, 4) == 20             # hanya selisih peningkatan
    assert g.attempt_xp(2, 4) == 0              # lebih buruk tidak mengurangi XP


def test_kalam_attempt_xp():
    assert g.kalam_attempt_xp(80, None) == 40
    assert g.kalam_attempt_xp(80, 80) == 0
    assert g.kalam_attempt_xp(100, 80) == 10
    assert g.kalam_attempt_xp(50, 80) == 0


def test_minigame_daily_cap():
    assert g.minigame_xp(4, 0) == 20
    assert g.minigame_xp(10, 40) == 10
    assert g.minigame_xp(10, 60) == 0


def test_today_wib_crosses_midnight():
    # 18:30 UTC = 01:30 WIB keesokan harinya
    assert g.today_wib(datetime(2026, 11, 29, 18, 30, tzinfo=timezone.utc)) == date(2026, 11, 30)


def test_displayed_streak():
    today = date(2026, 11, 29)
    assert g.displayed_streak(5, date(2026, 11, 29), today) == 5
    assert g.displayed_streak(5, date(2026, 11, 28), today) == 5
    assert g.displayed_streak(5, date(2026, 11, 27), today) == 0
    assert g.displayed_streak(0, None, today) == 0


def test_world_statuses_unlock_in_order():
    worlds = [1, 2, 3]
    acts = {1: ["w01-a", "w01-b"], 2: ["w02-a"], 3: ["w03-a"]}
    assert g.world_statuses(worlds, acts, {}) == {1: "terbuka", 2: "terkunci", 3: "terkunci"}
    # rata-rata (80 + 69) / 2 = 74.5 < 75 → belum selesai
    assert g.world_statuses(worlds, acts, {"w01-a": 80, "w01-b": 69}) == {
        1: "terbuka", 2: "terkunci", 3: "terkunci"}
    # rata-rata (90 + 60) / 2 = 75 → selesai, walaupun satu latihan di bawah 75
    assert g.world_statuses(worlds, acts, {"w01-a": 90, "w01-b": 60}) == {
        1: "selesai", 2: "terbuka", 3: "terkunci"}
    # latihan yang belum dikerjakan dihitung 0: (100 + 0) / 2 = 50
    assert g.world_statuses(worlds, acts, {"w01-a": 100})[1] == "terbuka"


def test_world_score():
    assert g.WORLD_PASS_SCORE == 75
    assert g.world_score(["a", "b", "c"], {"a": 90, "b": 75}) == 55.0
    assert g.world_score([], {"a": 90}) == 0.0


def test_world_without_activities_never_completes():
    assert g.world_statuses([1, 2], {}, {}) == {1: "terbuka", 2: "terkunci"}


def test_next_step_goes_to_next_unattempted_activity():
    acts = [{"id": "a"}, {"id": "x", "opsional": True}, {"id": "b"}, {"id": "c"}]
    assert g.next_step(acts, "a", {"a": 90}, False) == ("latihan", "b")
    assert g.next_step(acts, "c", {"c": 90}, False) == ("latihan", "a")       # berputar ke awal
    assert g.next_step(acts, "x", {}, False) == ("latihan", "a")              # dari latihan tambahan


def test_next_step_suggests_weakest_activity_then_menu():
    acts = [{"id": "a"}, {"id": "b"}, {"id": "c"}]
    assert g.next_step(acts, "a", {"a": 50, "b": 70, "c": 60}, False) == ("latihan", "c")
    assert g.next_step(acts, "a", {"a": 40, "b": 80, "c": 90}, False) == ("menu", None)


def test_next_step_opens_next_world_only_when_all_done_and_passed():
    acts = [{"id": "a"}, {"id": "b"}]
    assert g.next_step(acts, "b", {"a": 100, "b": 80}, True) == ("world", None)
    assert g.next_step(acts, "a", {"a": 100}, True) == ("latihan", "b")       # lulus tapi b belum dikerjakan
