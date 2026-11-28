import json
from shutil import copyfile

import pytest

from src import backend
from src.indicator_access import resolve


def test_corrupt_publication_is_quarantined_and_recovers(tmp_path, monkeypatch):
    ds = backend.DATASETS["canopy"]
    for name in (ds.filename, ds.manifest):
        copyfile(backend.DATA / name, tmp_path / name)
    monkeypatch.setattr(backend, "DATA", tmp_path)
    assert "canopy" in backend.available()
    data = tmp_path / ds.filename
    original = data.read_bytes()
    data.write_bytes(original.replace(b"55457", b"55458", 1))
    assert backend.passport("canopy")["quality"] == "FAIL"
    assert "canopy" not in backend.available()
    with pytest.raises(ValueError):
        resolve("Environment", {"indicator": "canopy_share"})
    data.write_bytes(original)
    assert "canopy" in backend.available()
    (tmp_path / ds.manifest).write_text(json.dumps({"output_sha256": {}}))
    assert "canopy" not in backend.available()


def test_missing_optional_preview_keeps_library_available(monkeypatch):
    from src import editorial

    monkeypatch.setattr(editorial, "ROOT", editorial.ROOT / "nonexistent-fixture")
    assert "unavailable" in editorial.library_figure().lower()


def test_isolated_test_city_can_resolve_export_and_link(monkeypatch, tmp_path):
    """Fixture city only; its single fabricated count lives in the test directory."""
    import hashlib
    from dataclasses import replace
    from urllib.parse import parse_qsl, urlparse

    import pandas as pd
    from src.explore import CITIES, City
    from src.indicator_access import dataset_link, extract, map_state, selection
    from src.layers import registry

    city, geoid = "fixture", "06001400100"
    ds = replace(
        backend.DATASETS["facilities"],
        city=city,
        geography="Fixture tract vintage",
        filename="fixture.csv",
        manifest="fixture.json",
        files=(),
    )
    monkeypatch.setattr(backend, "DATA", tmp_path)
    monkeypatch.setitem(CITIES, city, City("Test city", "", ("Opportunity",)))
    monkeypatch.setitem(backend.DATASETS, "facilities", ds)
    payload = f"geoid,count\n{geoid},7\n".encode()
    (tmp_path / ds.filename).write_bytes(payload)
    (tmp_path / ds.manifest).write_text(
        json.dumps(
            dict(
                period="Fixture period",
                output_sha256={ds.filename: hashlib.sha256(payload).hexdigest()},
            )
        )
    )

    layer = registry("Opportunity", city)["asset_count"]
    assert not registry("Opportunity", "sf")
    state = map_state(city, "asset_count", layer, geoid)
    query = dict(parse_qsl(urlparse(dataset_link("Opportunity", state, layer)).query))
    assert resolve("Opportunity", query) == layer
    assert selection(query, layer, [geoid]) == (geoid, None)
    frame = pd.DataFrame(index=pd.Index([geoid], name="geoid"))
    row = extract(city, "asset_count", layer, frame).loc[geoid]
    assert row.value == 7 and "Test city" in row.geographic_name
    assert row.boundary == "Fixture tract vintage"


def test_rendered_map_allows_browser_magnification():
    from src.analysis import load_data
    from src.visualization import demographic_map

    collection, frame = load_data()
    atlas, _, _ = demographic_map(collection, frame, "population", None, 0.6)
    header = atlas.get_root().render().split("</head>")[0]
    assert "user-scalable=no" not in header
    assert "maximum-scale=1.0" not in header
