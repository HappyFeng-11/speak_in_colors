"""Build a county and tract supplement without replacing the original atlas."""
import argparse
import csv
from decimal import Decimal
from datetime import datetime
import io
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.request import urlopen
from zoneinfo import ZoneInfo

from src.acquire import PREFIX, ROOT, TABLES, digest
from src.analysis import SNAPSHOT

RAW = ROOT / "data/raw/acs2023"
OUTPUT = ROOT / "data/acs_indicators.csv"
MANIFEST = ROOT / "data/acs_indicators.json"
COUNTY = "06075"
YEAR = "2019–2023"
# Table, category, unit, estimate columns (and corresponding published MOEs).
TABLE_CONFIG = {
    "B03002": ("Race & Ethnicity", "people", (1, *range(3, 10), 12)),
    "B05002": ("Nativity", "people", (1, 2, 13, 14, 21)),
    "C16001": ("Language", "people", tuple(range(1, 39))),
    "B01001": ("Population", "people", tuple(range(1, 50))),
    "B19013": ("Income & Poverty", "2023 inflation-adjusted USD", (1,)),
    "B17001": ("Income & Poverty", "people", (1, 2)),
    "B15003": ("Education", "people", (1, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25)),
    "B25003": ("Housing", "housing units", (1, 2, 3)),
    "B25064": ("Housing", "USD per month", (1,)),
    "B08301": ("Commuting", "workers", (1, 3, 4, 10, 18, 19, 20, 21)),
    "B08303": ("Commuting", "workers", tuple(range(1, 14))),
}


def acs_value(raw):
    """Keep zero and preserve official negative sentinel values as missing."""
    if raw == "":
        return None
    value = Decimal(raw)
    if not value.is_finite():
        raise ValueError("Census estimate must be finite.")
    if value < 0:
        return None
    return int(value) if value == value.to_integral_value() else float(value)


def source_rows(path):
    count, rows = 0, {}
    with path.open(encoding="utf-8-sig", newline="") as source:
        for count, row in enumerate(csv.DictReader(source, delimiter="|"), start=1):
            source_id = row["GEO_ID"]
            if not (source_id.startswith(PREFIX) or source_id == "0500000US06075"):
                continue
            geoid = source_id.split("US", 1)[1]
            if geoid in rows:
                raise ValueError(f"{path.name}: duplicate {geoid}")
            rows[geoid] = row
    return count, rows


def measure(table, column, row):
    stem = f"{table}_"
    return tuple(acs_value(row[f"{stem}{suffix}{column:03}"]) for suffix in ("E", "M"))


def annotated_measure(table, column, row):
    """Separate a published open interval from a numeric point estimate."""
    raw_e = row[f"{table}_E{column:03}"]
    raw_m = row[f"{table}_M{column:03}"]
    estimate, moe = measure(table, column, row)
    annotation = None
    if raw_m == "-333333333":
        bounds = {("B19013", "250001"): "$250,000+", ("B25064", "3501"): "$3,500+",
                  ("B25077", "2000001"): "$2,000,000+"}
        annotation = bounds.get((table, raw_e))
        if annotation is None:
            raise ValueError(f"Unreviewed open-ended Census median: {table} {raw_e}")
        estimate = None
    return estimate, moe, annotation, raw_e if annotation or raw_e.startswith("-") else None, (
        raw_m if raw_m.startswith("-") else None)


ANNOTATION_FIELDS = ("estimate_annotation", "source_estimate_code", "source_moe_code")
ANNOTATION_NOTE = ("Numeric estimates exclude open-ended medians. The estimate_annotation column "
                   "retains their Census interval. Source code columns preserve exceptional values.")


def read_indicators():
    """Load frozen values with string GEOIDs and nullable numeric columns."""
    import pandas as pd

    return pd.read_csv(OUTPUT, dtype={"geoid": "string", "estimate": "Int64", "moe": "Int64",
                                      "denominator": "Int64", "share_pct": "Float64"})


# A compact map selection. The table download retains the full supplement.
MAP_FIELDS = {
    "B03002_003E_pct": "Non-Hispanic White alone share",
    "B03002_004E_pct": "Non-Hispanic Black alone share",
    "B03002_006E_pct": "Non-Hispanic Asian alone share",
    "C16001_021E_pct": "Speaks Chinese at home (age 5+)",
    "B17001_002E_pct": "Below poverty level (poverty-status universe)",
    "B25003_003E_pct": "Renter-occupied share (occupied units)",
    "B19013_001E": "Median household income",
    "B25064_001E": "Median gross rent",
}


def atlas_fields(indicators):
    """Return the curated map columns with the exact estimates from the supplement."""
    tracts = indicators.loc[indicators.geography == "tract"]
    estimates = tracts.pivot(index="geoid", columns="indicator_id", values="estimate")
    shares = tracts.pivot(index="geoid", columns="indicator_id", values="share_pct")
    return {key: shares[key.removesuffix("_pct")] if key.endswith("_pct") else estimates[key]
            for key in MAP_FIELDS}


def validate_totals(table, geoid, row, population, base):
    partitions = {
        "B01001": {1: (2, 26), 2: range(3, 26), 26: range(27, 50)},
        "B03002": {1: (*range(3, 10), 12)},
        "B05002": {1: (2, 13), 13: (14, 21)},
        "C16001": {1: (2, *range(3, 37, 3)), **{i: (i + 1, i + 2) for i in range(3, 37, 3)}},
        "B15003": {1: range(2, 26)},
        "B25003": {1: (2, 3)},
        "B08303": {1: range(2, 14)},
    }
    expected = [(measure(table, total, row)[0], parts)
                for total, parts in partitions.get(table, {}).items()]
    if table in ("B01001", "B03002", "B05002"):
        expected.append((population, (1,)))
    if table == "B03002":
        expected.append((base.get("hispanic"), (12,)))
    if table == "B05002":
        expected.append((base.get("foreign_born"), (13,)))
    for total, parts in expected:
        if total is not None:
            values = [measure(table, col, row)[0] for col in parts]
            if None in values or sum(values) != total:
                raise ValueError(f"{table}: component count mismatch at {geoid}")


def build(raw, config=TABLE_CONFIG, *, metadata_prefix=""):
    snapshot = json.loads(SNAPSHOT.read_text())
    mapped = {feature["id"]: feature["properties"] for feature in snapshot["features"]}
    excluded = sorted(snapshot["excluded_zero_population_geoids"])
    expected = set(mapped) | set(excluded) | {COUNTY}
    payload = io.StringIO(newline="")
    writer = csv.writer(payload, lineterminator="\n")
    writer.writerow(("geoid", "geography", "indicator_id", "estimate", "moe", "denominator", "share_pct", *ANNOTATION_FIELDS))
    manifest = {"period": YEAR, "theme": "People", "provider": "U.S. Census Bureau",
                "license": "U.S. government public domain", "crs": "Nonspatial; tract IDs link to GENZ2023 CRS84",
                "retrieval_timezone": "America/Los_Angeles", "boundary_sha256": digest(SNAPSHOT),
                "mapped_tracts": len(mapped), "excluded_tracts": excluded,
                "annotation_policy": ANNOTATION_NOTE,
                "limitations": "Shares are descriptive. MOEs apply to published estimates, not derived shares.",
                "tables": {}, "indicators": {}}
    for table, (category, unit, columns) in config.items():
        name = f"acsdt5y2023-{table.lower()}.dat"
        metadata = raw / f"{metadata_prefix}{table}.json"
        variables = json.loads(metadata.read_text())["variables"]
        count, rows = source_rows(raw / name)
        if rows.keys() != expected:
            raise ValueError(f"{table}: missing {sorted(expected - rows.keys())}; extra {sorted(rows.keys() - expected)}")
        manifest["tables"][table] = {
            "url": f"{TABLES}/{name}", "sha256": digest(raw / name), "source_rows": count,
            "county_tract_rows": len(expected) - 1, "processed_geographies": len(mapped) + 1,
            "metadata_url": f"https://api.census.gov/data/2023/acs/acs5/groups/{table}.json",
            "metadata_sha256": digest(metadata),
        }
        for column in columns:
            variable = f"{table}_{column:03}E"
            definition = variables[variable]
            nonadditive = unit.startswith(("USD", "2023", "years"))
            missing = {"estimates": 0, "moes": 0, "shares": 0, "zero_denominators": 0}
            for geoid in sorted(set(mapped) | {COUNTY}):
                row = rows[geoid]
                estimate, moe, annotation, e_code, m_code = annotated_measure(table, column, row)
                base = mapped.get(geoid, {})
                if column == 1:
                    validate_totals(table, geoid, row, base.get("population"), base)
                denominator = measure(table, 1, row)[0] if not nonadditive and column != 1 else None
                if denominator is not None and estimate is not None and estimate > denominator:
                    raise ValueError(f"{variable}: estimate exceeds universe at {geoid}")
                share = round(100 * estimate / denominator, 8) if denominator and estimate is not None else None
                missing["estimates"] += estimate is None
                missing["moes"] += moe is None
                missing["zero_denominators"] += denominator == 0
                missing["shares"] += not nonadditive and column != 1 and share is None
                writer.writerow((geoid, "county" if geoid == COUNTY else "tract", variable,
                                 estimate, moe, denominator, share, annotation, e_code, m_code))
            manifest["indicators"][variable] = {
                "table": table, "category": category, "description": definition["concept"],
                "label": definition["label"].removeprefix("Estimate!!").replace("!!", " › "),
                "universe": definition["universe"], "unit": unit, "value_field": variable,
                "moe_field": variable[:-1] + "M", "geography": ["tract", "county"], "status": "VERIFIED",
                "denominator_field": f"{table}_001E" if not nonadditive and column != 1 else None,
                "missing": missing,
            }
    return payload.getvalue().encode(), manifest


def rebuild(raw, verify, online):
    previous = json.loads(MANIFEST.read_text()) if MANIFEST.exists() else None
    with TemporaryDirectory(dir=OUTPUT.parent) as directory:
        stage = Path(directory)
        if online:
            if previous is None:
                raise ValueError("The online verifier requires a published manifest.")
            raw = stage
            for table, descriptor in previous["tables"].items():
                for filename, url in ((f"acsdt5y2023-{table.lower()}.dat", descriptor["url"]),
                                      (f"{table}.json", descriptor["metadata_url"])):
                    with urlopen(url, timeout=90) as response, (stage / filename).open("wb") as file:
                        while chunk := response.read(1024 * 1024):
                            file.write(chunk)
        payload, manifest = build(raw)
        candidate = stage / OUTPUT.name
        candidate.write_bytes(payload)
        manifest["output_sha256"] = digest(candidate)
        manifest["retrieval_date"] = (previous["retrieval_date"] if previous else
                                      datetime.now(ZoneInfo("America/Los_Angeles")).date().isoformat())
        if previous and manifest != previous:
            raise ValueError("Rebuilt supplement differs from the published manifest.")
        if verify:
            if previous is None or digest(OUTPUT) != manifest["output_sha256"]:
                raise ValueError("Local supplement differs from the rebuilt release.")
        else:
            candidate.replace(OUTPUT)
            candidate = stage / MANIFEST.name
            candidate.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n")
            candidate.replace(MANIFEST)
    print(f"Validated {len(manifest['indicators'])} indicators across {manifest['mapped_tracts']} tracts and one county.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw", type=Path, default=RAW)
    parser.add_argument("--verify", action="store_true")
    parser.add_argument("--online", action="store_true", help="Fetch the published inputs into temporary staging.")
    args = parser.parse_args()
    rebuild(args.raw, args.verify or args.online, args.online)
