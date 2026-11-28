import json

import pandas as pd
import pytest
from shapely.geometry import Point, shape

from src.acquire import digest
from src.acs_release import COUNTY, MANIFEST, OUTPUT, acs_value, read_indicators, source_rows
from src.analysis import load_data
from src.local_release import DATA
from src.local_release import MANIFEST as LOCAL_MANIFEST


def test_acs_release_counts_and_denominators():
    _, tract = load_data()
    release = json.loads(MANIFEST.read_text())
    assert digest(OUTPUT) == release["output_sha256"]
    data = read_indicators()
    assert not data.duplicated(["geoid", "indicator_id"]).any()
    assert set(data.geoid) == set(tract.index) | {COUNTY}
    assert set(data.indicator_id) == set(release["indicators"])
    for key, group in data.groupby("indicator_id"):
        assert len(group) == len(tract) + 1
        record = release["indicators"][key]
        if record["denominator_field"] is None:
            assert group.denominator.isna().all()
        else:
            lookup = data.loc[data.indicator_id == record["denominator_field"]].set_index("geoid").estimate
            pd.testing.assert_series_equal(group.set_index("geoid").denominator, lookup, check_names=False)
            positive = group.denominator.gt(0) & group.estimate.notna()
            assert group.loc[~positive, "share_pct"].isna().all()
            for row in group.loc[positive].itertuples():
                assert row.share_pct == pytest.approx(row.estimate / row.denominator * 100)
    county = data[data.geoid == COUNTY].set_index("indicator_id")
    assert county.at["B19013_001E", "estimate"] == 141446
    assert county.at["B25064_001E", "estimate"] == 2419
    assert county.at["C16001_021E", "denominator"] == 801042


def test_source_parser_preserves_zero_and_rejects_duplicate(tmp_path):
    assert acs_value("0") == 0
    assert acs_value("") is None
    assert acs_value("-666666666") is None
    raw = tmp_path / "synthetic.dat"
    raw.write_text("GEO_ID|value\n0500000US06075|0\n0500000US06075|0\n")
    with pytest.raises(ValueError, match="duplicate 06075"):
        source_rows(raw)


def test_local_release_geometry_and_counts():
    manifest = json.loads(LOCAL_MANIFEST.read_text())
    from src.backend import PUBLIC_RELEASE
    for filename, checksum in manifest["output_sha256"].items():
        if PUBLIC_RELEASE and filename == "sf_pollution.csv":
            assert not (DATA / filename).exists()
            continue
        assert digest(DATA / filename) == checksum
    collection, frame = load_data()
    polygons = {feature["id"]: shape(feature["geometry"]) for feature in collection["features"]}
    sites = pd.read_csv(DATA / "sf_facilities.csv", dtype={"geoid": str})
    assert not sites.facility_id.duplicated().any()
    for row in sites.itertuples():
        assert polygons[row.geoid].covers(Point(row.longitude, row.latitude))
    for name in ("sf_facilities_by_tract.csv", "sf_trees_by_tract.csv"):
        counts = pd.read_csv(DATA / name, dtype={"geoid": str}).set_index("geoid")["count"]
        meta = manifest["datasets"][name]
        assert list(counts.index) == list(frame.index)
        assert counts.sum() == meta["matched_points"]
        assert counts.sum() + sum(meta["excluded"].values()) == meta["source_rows"]
        if name == "sf_facilities_by_tract.csv":
            assert counts.to_dict() == sites.groupby("geoid").size().reindex(counts.index, fill_value=0).to_dict()
    if PUBLIC_RELEASE:
        assert not (DATA / "sf_exposure.csv").exists()
        return
    air = pd.read_csv(DATA / "sf_pollution.csv", dtype={"geoid": str}).set_index("geoid")
    assert air.index.is_unique
    assert set(frame.index) - set(air.index) == {"06075980401"}
    assert ((air >= 0) & (air <= 100)).all().all()
