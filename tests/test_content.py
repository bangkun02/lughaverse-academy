from lughaverse.content import load_world, load_worlds, validate_world


def test_worlds_file_has_six_worlds_in_order():
    worlds = load_worlds()
    assert [w["id"] for w in worlds] == [1, 2, 3, 4, 5, 6]
    for w in worlds:
        assert w["judul_ar"] and w["judul_id"] and w["kompetensi"]


def test_every_existing_world_file_is_valid():
    for w in load_worlds():
        world = load_world(w["id"])
        if world is not None:
            assert validate_world(world) == [], f"world{w['id']:02d}.yaml"


def test_validate_world_reports_problems():
    bad = {
        "latihan": [
            {"id": "x", "maharah": "nahwu", "soal": [
                {"id": "q1", "tipe": "pilihan_ganda", "pilihan": ["a", "b"], "jawaban": 5},
                {"id": "q1", "tipe": "isian"},
            ]},
            {"id": "x", "maharah": "kalam", "soal": [{"id": "k", "tipe": "rekam_suara"}]},
        ]
    }
    errors = "\n".join(validate_world(bad))
    assert "maharah" in errors
    assert "nomor urut pilihan" in errors
    assert "ganda" in errors
    assert "kunci 'jawaban'" in errors
    assert "dipakai lebih dari sekali" in errors
    assert "perintah" in errors
