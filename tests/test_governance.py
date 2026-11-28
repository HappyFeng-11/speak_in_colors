"""Offline release gates. Synthetic error cases stay inside the tests."""
import io
import json
import re
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from shapely.geometry import shape
from streamlit.delta_generator import DeltaGenerator
from streamlit.testing.v1 import AppTest

from src.acquire import FILES, assemble, digest, table_records
from src.analysis import LAYERS, ROOT, SNAPSHOT, load_data
from src.catalog import MODULES, STATUSES, entries, markdown
from src.visualization import distribution, nativity_chart


def test_verified_release():
    manifest = json.loads((ROOT / "data/provenance.json").read_text())
    assert manifest["output_sha256"] == digest(SNAPSHOT)
    assert {name: item["url"] for name, item in manifest["inputs"].items()} == FILES
    collection, frame = load_data()
    assert all(f["id"] == f["properties"]["geoid"] for f in collection["features"])
    for feature in collection["features"]:
        geom = shape(feature["geometry"])
        assert geom.is_valid and not geom.is_empty and geom.geom_type == "MultiPolygon"
        west, south, east, north = geom.bounds
        assert -124 < west < east < -122 and 37 < south < north < 39
    assert frame.filter(regex=r"(_moe|population|^foreign_born|^hispanic)$").notna().all().all()
    assert (frame.filter(like="_moe") >= 0).all().all()
    assert frame[["population", "hispanic", "foreign_born"]].sum().tolist() == [836321, 133266, 286184]
    assert list(frame.index[frame.population.eq(0)]) == ["06075980401"]
    for group in ["foreign_born", "hispanic"]:
        positive = frame.population > 0
        assert (frame[group] <= frame.population).all()
        np.testing.assert_allclose(frame.loc[positive, group + "_pct"],
                                   frame.loc[positive, group] / frame.loc[positive, "population"] * 100)
        assert frame.loc[~positive, group + "_pct"].isna().all()
    for key in LAYERS:
        series = distribution(frame, key, None).data[0].x
        np.testing.assert_allclose(series, frame[key].dropna())
    row = frame.iloc[0]
    assert sum(nativity_chart(row).data[0].x) == row.population


def test_join_rejects_bad_coverage():
    # Synthetic identifiers are scoped to this validation test.
    with pytest.raises(ValueError, match="same San Francisco tracts"):
        assemble({"a": {}}, {}, [])
    with pytest.raises(ValueError, match="totals disagree"):
        assemble({"a": {"population": 1}}, {"a": {"nativity_total": 0}}, [])
    with pytest.raises(ValueError, match="without ACS estimates"):
        assemble({"a": {"population": 1}}, {"a": {"nativity_total": 1}}, [("b", {})])
    with pytest.raises(ValueError, match="populated tract"):
        assemble({"a": {"population": 1}}, {"a": {"nativity_total": 1}}, [])
    with pytest.raises(ValueError, match="Duplicate ACS"):
        table_records(io.StringIO("GEO_ID|v\n1400000US06075000001|0\n1400000US06075000001|0\n"), {"v": "v"})


def test_catalog_and_documentation():
    assert (ROOT / "docs/DATA_CATALOG.md").read_text() == markdown()
    catalog = entries()
    assert {r["module"] for r in catalog} == set(MODULES)
    assert all(r["status"] in STATUSES and all(r.values()) for r in catalog)
    assert set(FILES.values()) <= {r["source"] for r in catalog if r["status"] == "VERIFIED"}
    for doc in ["AGENTS.md", "CHANGELOG.md", "README.md", "docs/PROGRESS.md", "docs/QA_REPORT.md",
                "docs/DATA_CATALOG.md", "docs/data.md"]:
        path = ROOT / doc
        content = path.read_text()
        assert content.strip()
        for ref in re.findall(r"\[[^\]]*\]\(([^ )]+)\)", content):
            if "://" not in ref and not ref.startswith("#"):
                assert (path.parent / Path(ref.split("#")[0])).exists(), (doc, ref)


def test_catalog_browsing_and_downloads(monkeypatch):
    payloads = {}
    original = DeltaGenerator.download_button

    def capture(widget, label, data, file_name, *args, **kwargs):
        payloads[file_name] = data
        return original(widget, label, data, file_name, *args, **kwargs)

    monkeypatch.setattr(DeltaGenerator, "download_button", capture)
    app = AppTest.from_file(str(ROOT / "app.py")).run().switch_page("views/open_data.py").run()
    assert not app.exception
    _, frame = load_data()
    exported = pd.read_csv(io.StringIO(payloads["sf-tract-statistics.csv"]), dtype={"geoid": str})
    pd.testing.assert_frame_equal(exported, frame.reset_index(drop=True))
    assert payloads["sf-tracts.geojson"] == SNAPSHOT.read_bytes()
    for module in ("Environment", "Opportunity", "People"):
        app.radio[0].set_value(module).run()
        assert not app.exception
        expected = [f"{r['dataset']} · {r['status']}" for r in entries() if r["module"] == module]
        assert [w.label for w in app.expander] == expected
        expected_files = {
            "People": ("acs_indicators.csv", "acs_indicators.json"),
            "Environment": ("sf_pollution.csv", "sf_trees_by_tract.csv", "local_indicators.json"),
            "Opportunity": ("sf_facilities.csv", "sf_facilities_by_tract.csv", "local_indicators.json"),
        }
        from src.backend import PUBLIC_RELEASE
        if PUBLIC_RELEASE and module == "Environment":
            assert "sf_pollution.csv" not in payloads
            expected_files[module] = ("sf_trees_by_tract.csv", "local_indicators.json")
        for filename in expected_files[module]:
            assert payloads[filename] == (ROOT / "data" / filename).read_bytes()


def test_linked_map_click_and_clear(monkeypatch):
    import streamlit_folium

    collection, frame = load_data()
    polygon = collection["features"][0]
    point = shape(polygon["geometry"]).representative_point()
    event = {"last_clicked": {"lat": point.y, "lng": point.x}}
    monkeypatch.setattr(streamlit_folium, "st_folium", lambda *args, **kwargs: event)
    app = AppTest.from_file(str(ROOT / "app.py")).run().switch_page("views/people.py").run()
    assert not app.exception
    assert app.selectbox(key="tract").value == polygon["id"]
    assert len(app.metric) == 3
    event.clear()
    for layer in LAYERS:
        app.selectbox(key="atlas_indicator").set_value(layer).run()
        assert not app.exception
    app.selectbox(key="tract").set_value(None).run()
    assert not app.metric
    assert len(frame) == 242
