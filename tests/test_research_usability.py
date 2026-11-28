from urllib.parse import parse_qsl, urlparse

import pytest

from src.analysis import load_data
from src.indicator_access import dataset_link, extract, indicator_details, map_state, resolve, selection
from src.layers import registry


@pytest.mark.parametrize("theme,key", [
    ("People", "population"), ("People", "hispanic_pct"), ("People", "B19013_001E"),
    ("Environment", "asset_count"), ("Environment", "park_area"),
    ("Opportunity", "asset_count"), ("Opportunity", "work_jobs"), ("People", "language")
])
def test_link_and_export(theme, key):
    if key == "language":
        key = next(k for k, v in registry(theme).items() if v.category == "Language" and v.unit == "%")
    layer = registry(theme)[key]
    _, frame = load_data()
    g = "06075010102"
    state = map_state("sf", key, layer, g)
    params = dict(parse_qsl(urlparse(dataset_link(theme, state, layer)).query))
    assert resolve(theme, params) == layer
    assert selection(params, layer, frame.index) == (g, None)
    assert resolve(theme, {**state, "dataset": layer.dataset}) == layer
    for field in ("city", "period", "release", "indicator", "dataset"):
        with pytest.raises(ValueError):
            resolve(theme, {**params, field: "../unregistered"})
    for field in ("boundary", "geoid"):
        assert selection({**state, field: "unknown"}, layer, frame.index)[0] is None
    data = extract("sf", key, layer, frame)
    assert len(data) == 242 and data.index.is_unique
    assert extract("sf", key, layer, frame, g).equals(data.loc[[g]])
    assert data.period.unique().tolist() == [params["period"]]
    assert indicator_details(key, layer)["unit"] == data.unit.iloc[0]
    if key == "B19013_001E":
        assert data.value[g] == 108417 and indicator_details(key, layer)["universe"] == "Households"
        assert data.loc[data.estimate_annotation.notna(), "value"].isna().all()
    if key == "asset_count":
        assert data.value[g] == (221 if theme == "Environment" else 1)
    if key == "work_jobs":
        assert data.value[g] == 713


def test_held_fields_unavailable():
    with pytest.raises(ValueError):
        resolve("Environment", {"indicator": "pmP"})


def test_case_from_downloaded_fields(tmp_path):
    import io
    import subprocess
    import sys
    from zipfile import ZipFile

    from src.research_case import case_data, case_package
    rows, result = case_data("foreign_born")
    assert len(rows) == 244 and result["mapped_tracts"] == 242 and result["valid_tracts"] == 241
    assert rows.loc[~rows.mapped, "denominator"].eq(0).all()
    assert rows.loc[rows.included, "numerator"].sum() == 286184
    assert rows.loc[rows.included, "denominator"].sum() == 836321
    with ZipFile(io.BytesIO(case_package("foreign_born", rows, result))) as archive:
        archive.extractall(tmp_path)
    report = subprocess.check_output([sys.executable, str(tmp_path / "reproduce.py")], text=True)
    assert "34.22" in report and "34.34" in report and "-0.13" in report


def test_missing_observation_and_unmapped_positive_record(monkeypatch):
    import numpy as np
    from src import research_case
    from src.backend import read_table
    records = read_table("historical")
    area = records.geoid.eq("06075990100") & records.end_year.eq(2023)
    records.loc[area & records.indicator_id.eq("B03003_001E"), "estimate"] = 100
    records.loc[area & records.indicator_id.eq("B05002_013E"), "estimate"] = 40
    records.loc[records.geoid.eq("06075010102") & records.indicator_id.eq("B05002_013E"), "estimate"] = np.nan
    monkeypatch.setattr(research_case, "read_table", lambda _: records)
    rows, result = research_case.case_data("foreign_born")
    assert rows.at["06075990100", "included"] and not rows.at["06075990100", "mapped"]
    assert rows.at["06075010102", "exclusion_reason"] == "Missing observation"
    assert result["missing"] == 1 and result["zero_denominators"] == 2


def test_independent_atlas_sessions_restore_different_indicators():
    from streamlit.testing.v1 import AppTest
    from src.analysis import ROOT

    def visit(key, geoid):
        app = AppTest.from_file(str(ROOT / "app.py")).run()
        app.query_params.update(map_state("sf", key, registry("People")[key], geoid))
        return app.switch_page("views/people.py").run()

    left = visit("B19013_001E", "06075010102")
    right = visit("population", "06075010101")
    for app, key, g in [(left, "B19013_001E", "06075010102"), (right, "population", "06075010101")]:
        assert not app.exception
        assert app.selectbox(key="atlas_indicator").value == key
        assert app.selectbox(key="tract").value == g
        assert app.query_params["geoid"] == g


def test_registry_period_and_export_name_for_all_layers():
    from src.indicator_access import filename
    for theme in ("People", "Environment", "Opportunity"):
        for key, layer in registry(theme).items():
            state = map_state("sf", key, layer)
            assert state["indicator"] == key and state["boundary"]
            details = indicator_details(key, layer)
            assert details["period"] == state["period"]
            assert len(filename("sf", key, layer, None).encode()) < 240
