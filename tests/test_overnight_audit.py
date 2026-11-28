"""Synthetic statistical edge cases and unit checks for the public exports."""

import json

import pandas as pd
import pytest

from scripts.reproduce_case import reproduce
from src.analysis import load_data
from src.backend import compare_share_methods
from src.indicator_access import extract
from src.layers import registry


def test_duplicate_tract_changes_weight():
    with pytest.raises(ValueError):
        compare_share_methods(
            pd.Series([5, 5], index=["a", "a"]), pd.Series([10, 10], index=["a", "a"])
        )


@pytest.mark.parametrize(
    "n,d,expected",
    [
        ([1, 9], [10, 10], 50),
        ([1], [1], 100),
        ([0, 1], [0, 10000], 0.01),
        ([None, 2], [100, 10], 20),
        ([None], [10], None),
    ],
)
def test_share_eligibility(n, d, expected):
    assert (
        compare_share_methods(pd.Series(n), pd.Series(d))["resident_weighted_pct"]
        == expected
    )


def test_reproduction_rejects_nonfinite_results(tmp_path):
    (tmp_path / "inputs.csv").write_text(
        "geoid,numerator,denominator,included\n06075010102,4,10,True\n"
    )
    (tmp_path / "results.json").write_text(
        json.dumps(
            dict(resident_weighted_pct=float("nan"), mean_tract_pct=40, difference_pp=0)
        )
    )
    with pytest.raises(ValueError):
        reproduce(tmp_path)


def test_share_export_identifies_moe_unit():
    key = "C16001_003E_pct"
    layer = registry("People")[key]
    rows = extract("sf", key, layer, load_data()[1])
    assert rows.unit.eq("%").all() and rows.moe_unit.eq("people").all()
    assert rows.estimate_unit.eq("people").all()


def test_ambiguous_share_parameters():
    from streamlit.testing.v1 import AppTest
    from src.analysis import ROOT

    app = AppTest.from_file(str(ROOT / "app.py")).run()
    app.query_params.update({"indicator": ["foreign_born_pct", "population"]})
    app.switch_page("views/people.py").run()
    assert any("Repeated" in message.value for message in app.warning)
    assert not app.exception


def test_nonfinite_population_weight():
    with pytest.raises(ValueError):
        compare_share_methods(pd.Series([10]), pd.Series([float("inf")]))


def test_test_only_city_cannot_read_sf_layers(monkeypatch):
    from src.explore import CITIES, City
    from src.indicator_access import resolve

    monkeypatch.setitem(CITIES, "fixture", City("Fixture", "", ("People",)))
    assert not registry("People", "fixture")
    with pytest.raises(ValueError):
        resolve("People", {"city": "fixture", "indicator": "population"})


def test_export_rejects_mislabeled_city(monkeypatch):
    from src.explore import CITIES, City

    monkeypatch.setitem(CITIES, "fixture", City("Fixture", "", ("People",)))
    with pytest.raises(ValueError):
        extract(
            "fixture", "population", registry("People")["population"], load_data()[1]
        )


def test_research_package_reproducible_header():
    from io import BytesIO
    from zipfile import ZipFile
    from src.research_case import case_data, case_package

    rows, result = case_data("foreign_born")
    with ZipFile(BytesIO(case_package("foreign_born", rows, result))) as archive:
        assert all(
            entry.date_time == (1980, 1, 1, 0, 0, 0) for entry in archive.infolist()
        )


def test_prepared_package_key_tracks_member_revision(monkeypatch, tmp_path):
    from src import backend

    monkeypatch.setattr(backend, "DATA", tmp_path)
    monkeypatch.setitem(backend.PACKAGES, "fixture", ("workplaces",))
    dataset = backend.DATASETS["workplaces"]
    for name in (dataset.filename, dataset.manifest, *dataset.files, "native_boundary.json"):
        (tmp_path / name).write_text("fixture")
    initial = backend.package_revision("fixture")
    (tmp_path / "native_boundary.json").write_text("updated boundary metadata")
    assert backend.package_revision("fixture") != initial


@pytest.mark.parametrize("corruption", ["zero-row", "identifier", "coverage"])
def test_archived_case_rejects_inconsistent_evidence(tmp_path, corruption):
    from zipfile import ZipFile
    from src.analysis import ROOT

    with ZipFile(ROOT / "docs/audit/v11/foreign-born-case.zip") as archive:
        for name in ("inputs.csv", "results.json"):
            (tmp_path / name).write_bytes(archive.read(name))
    path = tmp_path / "inputs.csv"
    frame = pd.read_csv(path, dtype={"geoid": str})
    if corruption == "coverage":
        summary = tmp_path / "results.json"
        values = json.loads(summary.read_text())
        values["mapped_tracts"] -= 1
        summary.write_text(json.dumps(values))
    else:
        if corruption == "zero-row":
            frame.loc[frame.denominator.eq(0), "numerator"] = 1
        else:
            frame.loc[0, "geoid"] = "6075010101"
        frame.to_csv(path, index=False)
    with pytest.raises(ValueError):
        reproduce(tmp_path)
