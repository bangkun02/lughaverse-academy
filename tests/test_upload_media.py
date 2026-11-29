import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("upload_media", ROOT / "scripts" / "upload_media.py")
upload_media = importlib.util.module_from_spec(spec)
spec.loader.exec_module(upload_media)


def test_plan_skips_same_size_and_uploads_new_or_changed():
    local = {"a.mp4": 100, "b.mp3": 50, "c.mp4": 70}
    remote = {"a.mp4": 100, "b.mp3": 49}
    upload, skip = upload_media.plan_uploads(local, remote)
    assert upload == ["b.mp3", "c.mp4"]
    assert skip == ["a.mp4"]


def test_content_types():
    assert upload_media.content_type("x.mp3") == "audio/mpeg"
    assert upload_media.content_type("x.MP4") == "video/mp4"


def test_every_media_used_in_content_is_named_like_the_book_files():
    names = upload_media.referenced_media()
    assert len(names) >= 20
    assert all(n.startswith("w0") and n.endswith((".mp3", ".mp4")) for n in names)
