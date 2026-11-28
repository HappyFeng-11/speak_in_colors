"""Independently reconcile the frozen SF releases. Run from any directory with the raw cache present."""
import csv
import gzip
import json
import math
from collections import Counter
from pathlib import Path

from shapely import STRtree
from shapely.geometry import Point, shape


DATA = Path(__file__).resolve().parents[1] / "data"
RAW = DATA / "raw"
COUNTY = "06075"
BOUNDS = {"250001": "$250,000+", "3501": "$3,500+", "2000001": "$2,000,000+"}


def document(path):
    return json.loads(path.read_text())


def csv_rows(path):
    with path.open(newline="") as handle:
        return list(csv.DictReader(handle))


def point_value(raw):
    return float(raw) if raw and float(raw) >= 0 else None


def verify_measure(source, table, field, published):
    number = field.split("_")[1][:3]
    e, m = (source[f"{table}_{prefix}{number}"] for prefix in "EM")
    bounded = m == "-333333333"
    annotation = BOUNDS[e] if bounded else ""
    assert published["estimate_annotation"] == annotation
    assert published["source_estimate_code"] == (e if bounded or e.startswith("-") else "")
    assert published["source_moe_code"] == (m if m.startswith("-") else "")
    assert point_value(published["estimate"]) == (None if bounded else point_value(e))
    assert point_value(published["moe"]) == point_value(m)
    return point_value(published["estimate"])


def source_rows(path):
    with path.open() as handle:
        for line in handle:
            if line.startswith("GEO_ID|"):
                columns = line.rstrip().split("|")
            elif line.startswith(("1400000US06075", "0500000US06075|")):
                row = dict(zip(columns, line.rstrip("\r\n").split("|"), strict=True))
                yield row["GEO_ID"].split("US")[1], row


def acs_checks(tract_ids):
    for name in ("acs_indicators", "acs_extended"):
        release = document(DATA / f"{name}.json")
        rows = csv_rows(DATA / f"{name}.csv")
        lookup = {(r["geoid"], r["indicator_id"]): r for r in rows}
        assert len(lookup) == len(rows) == 243 * len(release["indicators"])
        folder = RAW / ("acs2023" if name == "acs_indicators" else "v1")
        checked = 0
        for table in release["tables"]:
            prefix = "" if name == "acs_indicators" else "2023-"
            variables = document(folder / f"{prefix}{table}.json")["variables"]
            fields = {k: v for k, v in release["indicators"].items() if v["table"] == table}
            for k, definition in fields.items():
                assert definition["universe"] == variables[k]["universe"]
                assert definition["moe_field"] in variables
            seen = set()
            for g, raw_row in source_rows(folder / f"acsdt5y2023-{table.lower()}.dat"):
                if g not in tract_ids and g != COUNTY:
                    assert g in {"06075990100", "06075990200"}
                    continue
                assert g not in seen
                seen.add(g)
                for field, definition in fields.items():
                    published = lookup[g, field]
                    estimate = verify_measure(raw_row, table, field, published)
                    denominator = point_value(raw_row[table + "_E001"]) if definition["denominator_field"] else None
                    assert point_value(published["denominator"]) == denominator
                    if denominator and estimate is not None:
                        assert abs(float(published["share_pct"]) - 100 * estimate / denominator) < 0.00000001
                    else:
                        assert published["share_pct"] == ""
                    checked += 1
            assert seen == tract_ids | {COUNTY}
        assert checked == len(rows)
        print(name, len(release["tables"]), "tables,", checked, "verified rows")

    rows = csv_rows(DATA / "acs_history.csv")
    historical = {(r["end_year"], r["geoid"], r["indicator_id"]): r for r in rows}
    checked = 0
    for year in (2022, 2023, 2024):
        folder = RAW / ("acs2023" if year == 2023 else "v1")
        for table, indices in {"B03003": [1, 3], "B05002": [2, 13], "B19013": [1]}.items():
            for g, source in source_rows(folder / f"acsdt5y{year}-{table.lower()}.dat"):
                for idx in indices:
                    field = f"{table}_{idx:03}E"
                    row = historical[str(year), g, field]
                    verify_measure(source, table, field, row)
                    assert int(row["start_year"]) == year - 4
                    checked += 1
    assert checked == len(rows) == len(historical)
    print("Historical observations", checked)


def inventory_checks(features):
    geoids = [f["id"] for f in features]
    index = STRtree([shape(f["geometry"]) for f in features])
    facilities = Counter()
    for name, id_field in [("trees", "treeid"), ("facilities", "facility_id"), ("muni", "stopid")]:
        if name == "muni":
            records = [(f["properties"][id_field], shape(f["geometry"]), None)
                       for f in document(RAW / "v1/muni.geojson")["features"]]
        else:
            records = [(r[id_field], Point(float(r["longitude"]), float(r["latitude"]))
                        if r["longitude"] and r["latitude"] else None, r.get("jurisdiction"))
                       for r in csv_rows(RAW / f"{name}.csv")]
        assert len({key for key, _, _ in records}) == len(records)
        counts = Counter()
        for _, pt, jurisdiction in records:
            hits = index.query(pt, predicate="intersects")
            if len(hits) == 1:
                g = geoids[hits[0]]
                counts[g] += 1
                if name == "facilities":
                    facilities[g, jurisdiction] += 1
        filename = "sf_transit.csv" if name == "muni" else f"sf_{name}_by_tract.csv"
        rows = csv_rows(DATA / filename)
        assert len(rows) == len(geoids)
        for r in rows:
            assert int(r["stop_count" if name == "muni" else "count"]) == counts[r["geoid"]]
        print(name, len(records), "unique inputs,", sum(counts.values()), "geocoded", counts["06075010102"], "in CT 101.02")
    types = {"library": "Public Library", "health": "Public Health", "school": "School District (Sfusd)",
             "recreation": "Recreation And Parks"}
    population = {f["id"]: f["properties"]["population"] for f in features}
    for r in csv_rows(DATA / "sf_facility_types.csv"):
        g = r["geoid"]
        assert all(int(r[k]) == facilities[g, label] for k, label in types.items())
        assert int(r["total"]) == sum(int(r[k]) for k in [*types, "other"])
        if population[g]:
            assert abs(float(r["per_1000_residents"]) - 1000 * int(r["total"]) / population[g]) < 1e-8
        else:
            assert not r["per_1000_residents"]

    jobs = Counter()
    with gzip.open(RAW / "v1/workplaces.gz", "rt") as handle:
        for r in csv.DictReader(handle):
            if r["w_geocode"].startswith(COUNTY):
                jobs[r["w_geocode"][:11]] += int(r["C000"])
    assert sum(jobs.values()) == 747999
    assert jobs == {r["geoid"]: int(r["jobs"]) for r in csv_rows(DATA / "sf_workplaces.csv")}
    source = {r["tract"].zfill(11): r for r in csv_rows(RAW / "ces50.csv") if r["county"] == "San Francisco"}
    for name in ("sf_pollution", "sf_exposure"):
        rows = csv_rows(DATA / (name + ".csv"))
        assert len(rows) == len(source) == 241
        for r in rows:
            for k, value in r.items():
                if k != "geoid":
                    raw = source[r["geoid"]][k]
                    assert (not value and raw in ("NA", "")) or math.isclose(float(value), float(raw), rel_tol=1e-12)
    print("LODES", sum(jobs.values()), "jobs; all 10 OEHHA fields checked")


if __name__ == "__main__":
    features = document(DATA / "tracts.geojson")["features"]
    ids = {f["id"] for f in features}
    assert len(features) == len(ids) == 242
    acs_checks(ids)
    inventory_checks(features)
