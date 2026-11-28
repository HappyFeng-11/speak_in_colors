from dataclasses import replace
from hashlib import sha256

from PIL import Image
import pytest

from src.city_covers import Candidates, build
from src.explore import CITIES, COVER_DIR


@pytest.mark.parametrize("city", CITIES.values(), ids=CITIES.keys())
def test_cached_asset_and_unavailable_city(tmp_path, monkeypatch, city):
    original = COVER_DIR / "sources" / (city.photo.sha256 + ".jpg")
    assert sha256(original.read_bytes()).hexdigest() == city.photo.sha256
    with Image.open(COVER_DIR / city.cover_file) as cover:
        assert cover.size == (960, 540)
        assert cover.format == "WEBP"
        assert any(r != g for r, g, b in cover.resize((20, 10)).get_flattened_data())
    monkeypatch.setattr("src.city_covers.fetch", lambda *args: pytest.fail("Unexpected download"))
    assert build(city) == "Existing cover retained."
    missing = replace(city, photo=None)
    assert build(missing, root=tmp_path) == missing.fallback_reason
    assert not list(tmp_path.iterdir())


def test_changed_photo_cannot_replace_existing_art(tmp_path, monkeypatch):
    city = CITIES["sf"]
    saved = tmp_path / city.cover_file
    saved.write_bytes(b"previous cover")
    monkeypatch.setattr("src.city_covers.fetch", lambda *args: b"different source")
    with pytest.raises(ValueError, match="differs"):
        build(city, True, tmp_path)
    assert saved.read_bytes() == b"previous cover"
    with pytest.raises(ValueError, match="permission"):
        build(replace(city, photo=replace(city.photo, license="Unknown")), True, tmp_path)


def test_discovery_filters_and_limits_gallery_scope():
    candidates = Candidates("https://example.gov/")
    candidates.feed('<img src="/logo.svg"><img src="/fill-120x120.jpg">'
                    '<meta property="og:image" content="/bridge.jpg">'
                    '<a href="/photo-gallery">Photos</a><a href="https://other.gov/photo-gallery">External</a>')
    assert candidates.images == ["https://example.gov/bridge.jpg"]
    assert candidates.galleries == ["https://example.gov/photo-gallery"]
