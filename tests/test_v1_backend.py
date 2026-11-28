import io
from zipfile import ZipFile

import pandas as pd
import pytest

from src.analysis import load_data
from src.backend import (PACKAGES, available, compare_share_methods, compatibility, describe, harmonize,
                         paired_statistics, passport, read_table, research_package)
from src.layers import registry, values


def test_package_files_and_passports():
    for key in available():
        assert passport(key)["quality"] == "PASS"
    for name, keys in PACKAGES.items():
        with ZipFile(io.BytesIO(research_package(name))) as bundle:
            assert bundle.testzip() is None
            for key in keys:
                assert available()[key].filename in bundle.namelist()
                assert f"passport-{key}.json" in bundle.namelist()


def test_methods_and_guarded_join():
    a = pd.Series([1, 1, 0, None], index=["06075010101", "06075010102", "06075010201", "06075010300"])
    b = pd.Series([2, 8, 0, 2], index=a.index)
    methods = compare_share_methods(a, b)
    assert methods["resident_weighted_pct"] == 20
    assert methods["mean_tract_pct"] == 31.25
    assert methods["excluded_tracts"] == 2
    assert describe(a, additive=True)["sum"] == 2
    from src.backend import PUBLIC_RELEASE
    if PUBLIC_RELEASE:
        assert {"pollution", "exposure"}.isdisjoint(available())
        assert set(PACKAGES["Urban environment"]) == {"trees", "land", "canopy"}
        assert compatibility("workplaces", "trees")[0] == "FAIL"
    else:
        assert compatibility("pollution", "trees")[0] == "FAIL"
    with pytest.raises(ValueError):
        harmonize("trees", "acs", a, b)
    assert paired_statistics(harmonize("trees", "acs", a, b, acknowledge_warning=True))["paired_tracts"] == 3


def test_v1_spatial_and_temporal_invariants():
    land = read_table("land")
    assert land.polygon_share_pct.between(0, 100).all()
    transit = read_table("transit")
    assert transit.stop_count.sum() == passport("transit")["provenance"]["matched"]
    h = read_table("historical")
    assert not h.duplicated(["end_year", "geoid", "indicator_id"]).any()
    assert set(h.end_year) == {2022, 2023, 2024}
    _, frame = load_data()
    for module in ("People", "Environment", "Opportunity"):
        for key, info in registry(module).items():
            series = values(key, info, frame)
            assert series.index.equals(frame.index)
            assert len(series.dropna()) > 0


def test_selected_export_and_native_maps():
    from src.backend import indicator_export
    rows = indicator_export("acs_v1", ["B01002_001E"])
    assert len(rows) == 243 and rows.geoid.str.startswith("06075").all()
    assert rows.share_pct.isna().all()
    assert rows.unit.str.contains("years").all()
    assert rows.period.eq("2019–2023").all()
    with pytest.raises(ValueError):
        indicator_export("acs", ["not-a-census-variable"])
    assert compatibility("workplaces", "acs")[0] == "FAIL"
    assert read_table("canopy").polygon_share_pct.between(0, 100).all()
