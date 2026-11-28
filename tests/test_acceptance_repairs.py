"""Regression cases found in the independent candidate review."""
import io
import json
from zipfile import ZipFile

import pandas as pd
import pytest

from src.acs_release import annotated_measure
from src.backend import harmonize, indicator_export, passport, read_table, research_package


@pytest.mark.parametrize("dataset,table,raw,label,count", [
    ("acs", "B19013", "250001", "$250,000+", 6),
    ("acs", "B25064", "3501", "$3,500+", 25),
    ("acs_v1", "B25077", "2000001", "$2,000,000+", 28),
])
def test_open_intervals_in_published_exports(dataset, table, raw, label, count):
    records = indicator_export(dataset, [table + "_001E"])
    bounded = records.loc[records.estimate_annotation.notna()]
    assert len(bounded) == count
    assert bounded.estimate.isna().all() and bounded.moe.isna().all()
    assert bounded.estimate_annotation.eq(label).all()
    assert bounded.source_estimate_code.eq(int(raw)).all()
    assert bounded.source_moe_code.eq(-333333333).all()


def test_unreviewed_interval_blocks_publication():
    with pytest.raises(ValueError, match="Unreviewed"):
        annotated_measure("B19013", 1, {"B19013_E001": "123", "B19013_M001": "-333333333"})


def test_historical_intervals_and_geoids():
    rows = read_table("historical").dropna(subset=["estimate_annotation"])
    assert rows.groupby("end_year").size().to_dict() == {2022: 8, 2023: 6, 2024: 10}
    assert rows.estimate.isna().all() and rows.estimate_annotation.eq("$250,000+").all()
    ghost = pd.Series([4], index=["06075999999"])
    with pytest.raises(ValueError, match="outside"):
        harmonize("baseline", "acs", ghost, ghost)


def test_workplace_native_boundary_and_license_in_package():
    with ZipFile(io.BytesIO(research_package("Public resources"))) as z:
        assert len(json.loads(z.read("sf_tracts_2020.geojson"))["features"]) == 242
        assert json.loads(z.read("native_boundary.json"))["vintage"] == 2020
    assert "public domain" in passport("baseline")["license"]


def test_place_of_birth_and_rent_universes():
    rows = indicator_export("acs_v1", ["B05006_001E", "B25070_001E"])
    universes = rows.groupby("indicator_id").universe.first().to_dict()
    assert universes == {"B05006_001E": "Foreign-born population excluding population born at sea",
                         "B25070_001E": "Renter-occupied housing units"}
