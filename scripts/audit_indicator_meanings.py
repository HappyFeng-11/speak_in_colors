"""Infer measurement units from pinned Census group definitions and check public outputs."""

import argparse
import csv
import json
from pathlib import Path

from src.analysis import load_data
from src.backend import DATA
from src.indicator_access import extract
from src.layers import registry


def measurement(variable):
    concept, universe = variable["concept"], variable["universe"].lower()
    if concept == "Median Age by Sex":
        return "years (median)", False
    if concept.startswith("Median Household Income"):
        return "2023 inflation-adjusted USD", False
    if concept.startswith("Per Capita Income"):
        return "2023 inflation-adjusted USD per capita", False
    if concept == "Median Gross Rent (Dollars)":
        return "USD per month", False
    if concept == "Median Value (Dollars)":
        return "USD (median value)", False
    if "housing units" in universe:
        return "housing units", True
    if universe == "households":
        return "households", True
    if universe.startswith("workers "):
        return "workers", True
    if "population" in universe:
        return "people", True
    raise ValueError(f"Unclassified official universe: {universe}")


def inspect(raw):
    layers = registry("People")
    _, frame = load_data()
    for stem, folder, prefix in [
        ("acs_indicators", "acs2023", ""),
        ("acs_extended", "v1", "2023-"),
    ]:
        manifest = json.loads((DATA / (stem + ".json")).read_text())
        for table, source in manifest["tables"].items():
            group = json.loads((raw / folder / (prefix + table + ".json")).read_text())[
                "variables"
            ]
            for var, info in manifest["indicators"].items():
                if info["table"] != table:
                    continue
                official = group[var]
                unit, count = measurement(official)
                ratio = count and var != table + "_001E"
                denominator = table + "_001E" if ratio else None
                key = var + ("_pct" if ratio else "")
                layer = layers[key]
                rows = extract("sf", key, layer, frame)
                display_unit = "%" if ratio else unit
                assert (
                    info["unit"] == unit and info["denominator_field"] == denominator
                ), var
                assert (
                    rows.unit.eq(display_unit).all() and layer.unit == display_unit
                ), key
                assert (
                    rows.moe_unit.eq(unit).all() and rows.estimate_unit.eq(unit).all()
                ), key
                yield dict(
                    variable=var,
                    official_concept=official["concept"],
                    universe=official["universe"],
                    official_label=official["label"],
                    underlying_unit=unit,
                    map_unit=display_unit,
                    moe_unit=unit,
                    denominator=denominator,
                    source=source["metadata_url"],
                    exported_tracts=len(rows),
                    result="PASS",
                )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("raw", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    checks = list(inspect(args.raw))
    with args.out.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=checks[0])
        writer.writeheader()
        writer.writerows(checks)
