"""Indicator definitions and tract-level calculations shared by maps and charts."""

import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SNAPSHOT = ROOT / "data/tracts.geojson"
LAYERS = {"population": "Population", "hispanic_pct": "Hispanic or Latino share",
          "foreign_born_pct": "Foreign-born share"}


def load_data():
    collection = json.loads(SNAPSHOT.read_text())
    frame = pd.DataFrame(feature["properties"] for feature in collection["features"])
    denominator = frame.population.where(frame.population > 0)
    for column in ["foreign_born", "hispanic"]:
        frame[column + "_pct"] = 100 * frame[column] / denominator
    return collection, frame.set_index("geoid", drop=False).sort_index()


def display(value, layer):
    if pd.isna(value):
        return "Unavailable"
    return f"{value:,.0f}" if layer == "population" else f"{value:.1f}%"
