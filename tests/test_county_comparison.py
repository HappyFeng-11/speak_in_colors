import csv

import pandas as pd
import pytest

from src.comparison import county_share
from src.analysis import ROOT, load_data


@pytest.mark.parametrize("group,table,column", [
    ("hispanic", "B03003", "003"), ("foreign_born", "B05002", "013"),
])
def test_against_published_county(group, table, column):
    _, frame = load_data()
    path = ROOT / f"data/raw/acsdt5y2023-{table.lower()}.dat"
    if not path.exists():
        path = ROOT / f"tests/fixtures/county-{table.lower()}.dat"
    with path.open() as source:
        county = next(r for r in csv.DictReader(source, delimiter="|")
                      if r["GEO_ID"] == "0500000US06075")
    numerator = int(county[f"{table}_E{column}"])
    denominator = int(county[f"{table}_E001"])
    assert frame[group].sum() == numerator
    assert frame.population.sum() == denominator
    assert county_share(frame, group) == pytest.approx(100 * numerator / denominator)


def test_incomplete_or_zero_population():
    for value, population in [(None, 5), (0, None), (0, 0)]:
        assert pd.isna(county_share(pd.DataFrame({"population": [population], "n": [value]}), "n"))
