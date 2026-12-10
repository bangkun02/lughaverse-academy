from streamlit.testing.v1 import AppTest

from lughaverse import pengembang


def test_whatsapp_number_normalized():
    assert pengembang.whatsapp_number("0812-3456 7890") == "6281234567890"
    assert pengembang.whatsapp_number("+62 812 3456 7890") == "6281234567890"
    assert pengembang.whatsapp_link("0812345678").startswith("https://wa.me/62812345678?text=")
    assert pengembang.whatsapp_link("") is None


def test_instagram_handle_cleaned():
    assert pengembang.instagram_handle("@lughaverse.id") == "lughaverse.id"
    assert pengembang.instagram_handle("https://www.instagram.com/lughaverse_id/") == "lughaverse_id"
    assert pengembang.instagram_link("@lughaverse.id") == "https://instagram.com/lughaverse.id"
    assert pengembang.instagram_link("nama dengan spasi") is None
    assert pengembang.instagram_link("") is None


def test_load_hides_card_without_name(tmp_path):
    f = tmp_path / "p.yaml"
    f.write_text('nama: ""\nwhatsapp: "0812"\n', encoding="utf-8")
    assert pengembang.load(f) is None
    f.write_text('nama: "Fulan"\nwhatsapp: 6281234\n', encoding="utf-8")
    assert pengembang.load(f) == {"nama": "Fulan", "whatsapp": "6281234"}


def _login_app(yaml_text: str, tmp_path):
    f = tmp_path / "pengembang.yaml"
    f.write_text(yaml_text, encoding="utf-8")

    def script(path):
        from pathlib import Path

        from lughaverse import db, pengembang
        from views import auth_page
        db.schema_problem = lambda: None
        pengembang.PATH = Path(path)
        auth_page.render()

    return AppTest.from_function(script, args=(str(f),), default_timeout=30)


def test_login_page_shows_developer_profile(tmp_path):
    at = _login_app('nama: "Fulan bin Fulan"\nperan: "Pengembang"\nprofil: "Guru bahasa Arab."\n'
                    'whatsapp: "081234567890"\ninstagram: "@fulan"\n', tmp_path).run()
    assert not at.exception
    html = " ".join(m.value for m in at.markdown)
    assert "Fulan bin Fulan" in html and "Guru bahasa Arab." in html
    urls = [b.proto.url for b in at.get("link_button")]
    assert any(u.startswith("https://wa.me/6281234567890") for u in urls)
    assert "https://instagram.com/fulan" in urls


def test_login_page_without_developer_profile(tmp_path):
    at = _login_app('nama: ""\n', tmp_path).run()
    assert not at.exception
    assert "Profil pengembang" not in " ".join(m.value for m in at.markdown)
