"""Prepare documented San Francisco pollution and city asset extracts."""
import argparse
from collections import Counter
import csv
import io
import json
import math
from pathlib import Path
from tempfile import TemporaryDirectory

from shapely.geometry import Point, shape
from shapely.strtree import STRtree

from src.acquire import ROOT, digest
from src.analysis import SNAPSHOT

DATA = ROOT / "data"
RAW = DATA / "raw"
MANIFEST = DATA / "local_indicators.json"
CES_URL = ("https://publish.data.ca.gov/dataset/72b28c84-ceac-4886-9f71-d422470d2223"
           "/resource/c4e277e0-cf23-4a8f-b07e-c8544c5d3d2b/download/calenviroscreen50_070126.csv")
DICTIONARY_URL = ("https://publish.data.ca.gov/dataset/72b28c84-ceac-4886-9f71-d422470d2223"
                  "/resource/31ddb21a-44bb-4cb0-81d8-6e2f80ee359d/download/final-calenviroscreen-5.0-data-dictionary.pdf")
POLLUTION = {
    "ozoneP": ("Ozone", "2022–2024"),
    "pmP": ("PM2.5 excluding detected wildfire smoke days", "2022–2024"),
    "dieselP": ("Diesel particulate matter emissions", "2021"),
    "trafficP": ("Traffic impacts", "2023"),
}
ASSETS = {
    "trees": ("tkzw-k3nq", "treeid", "Environment", "Street tree inventory records"),
    "facilities": ("nc68-ngbr", "facility_id", "Opportunity", "City facility inventory records"),
}


def csv_bytes(header, rows):
    output = io.StringIO(newline="")
    writer = csv.writer(output, lineterminator="\n")
    writer.writerow(header)
    writer.writerows(rows)
    return output.getvalue().encode()


def pollution(raw, geoids):
    path = raw / "ces50.csv"
    source_count, county = 0, {}
    with path.open(encoding="utf-8-sig", newline="") as source:
        for source_count, row in enumerate(csv.DictReader(source), 1):
            geoid = row["tract"].zfill(11)
            if not geoid.startswith("06075"):
                continue
            if geoid in county or geoid not in geoids or row["county"] != "San Francisco":
                raise ValueError(f"Unexpected CalEnviroScreen tract: {geoid}")
            values = tuple(float(row[key]) if row[key] not in ("", "NA") else None for key in POLLUTION)
            if any(v is not None and not 0 <= v <= 100 for v in values):
                raise ValueError(f"Invalid percentile at {geoid}")
            county[geoid] = values
    if not county:
        raise ValueError("No CalEnviroScreen rows matched")
    payload = csv_bytes(("geoid", *POLLUTION), ((g, *county[g]) for g in sorted(county)))
    metadata = {
        "provider": "California OEHHA", "theme": "Environment", "version": "5.0 July 2026",
        "source": "https://oehha.ca.gov/calenviroscreen/maps-data",
        "license": "Public use unrestricted per data.ca.gov rights statement; named license unspecified.",
        "url": CES_URL, "sha256": digest(path), "source_rows": source_count,
        "dictionary_url": DICTIONARY_URL, "dictionary_sha256": digest(raw / "ces50-dictionary.pdf"),
        "geography": "2020 decennial census tracts", "crs": "Nonspatial",
        "matched_tracts": len(county), "atlas_tracts_without_record": sorted(set(geoids) - county.keys()),
        "method": "Filter by county and verify GEOID overlap. Retain source statewide percentiles.",
        "limitations": "The GEOID match checks identifier coverage, without establishing geometric equivalence.",
        "indicators": {key: {"label": name, "period": period, "unit": "California statewide percentile",
                             "moe": None, "denominator": None, "status": "VERIFIED",
                             "missing": sum(v[i] is None for v in county.values())}
                       for i, (key, (name, period)) in enumerate(POLLUTION.items())},
    }
    return payload, metadata


def join_asset_points(path, key, geoids, index, facilities=False):
    counts, exclusions, matched, seen, dates = Counter(), Counter(), [], set(), Counter()
    with path.open(encoding="utf-8-sig", newline="") as source:
        for row in csv.DictReader(source):
            identity = row[key]
            if not identity or identity in seen:
                raise ValueError(f"{path.name}: missing or duplicate asset ID")
            seen.add(identity)
            dates[row["data_as_of"] or "Unknown"] += 1
            if not row["longitude"] or not row["latitude"]:
                exclusions["missing_coordinates"] += 1
                continue
            lon, lat = float(row["longitude"]), float(row["latitude"])
            if not (math.isfinite(lon) and math.isfinite(lat) and -180 <= lon <= 180 and -90 <= lat <= 90):
                raise ValueError(f"{path.name}: invalid coordinates at {identity}")
            hits = index.query(Point(lon, lat), predicate="intersects")
            if len(hits) != 1:
                exclusions["ambiguous_boundary" if len(hits) > 1 else "outside_atlas_geometry"] += 1
                continue
            geoid = geoids[hits[0]]
            counts[geoid] += 1
            if facilities:
                matched.append((identity, row["common_name"], row["jurisdiction"], geoid, lon, lat))
    return counts, exclusions, matched, len(seen), dates


def build_local(raw):
    snapshot = json.loads(SNAPSHOT.read_text())
    geoids = tuple(f["id"] for f in snapshot["features"])
    shapes = [shape(f["geometry"]) for f in snapshot["features"]]
    if any(not geom.is_valid or geom.is_empty or not (-180 <= geom.bounds[0] <= geom.bounds[2] <= 180
                                                      and -90 <= geom.bounds[1] <= geom.bounds[3] <= 90)
           for geom in shapes):
        raise ValueError("Atlas tract geometry invalid")
    index = STRtree(shapes)
    ces, ces_metadata = pollution(raw, geoids)
    outputs = {"sf_pollution.csv": ces}
    records = {"sf_pollution.csv": ces_metadata}
    for label, (dataset, key, theme, indicator) in ASSETS.items():
        path = raw / f"{label}.csv"
        metadata_path = raw / f"{label}-metadata.json"
        upstream = json.loads(metadata_path.read_text())
        if upstream["id"] != dataset or "/pddl/" not in upstream["license"]["termsLink"]:
            raise ValueError(f"Unexpected metadata or license for {label}")
        counts, excluded, matched, total, dates = join_asset_points(
            path, key, geoids, index, facilities=label == "facilities")
        filename = f"sf_{label}_by_tract.csv"
        outputs[filename] = csv_bytes(("geoid", "count"), ((g, counts[g]) for g in sorted(geoids)))
        domain = f"https://data.sf.gov/api/views/{dataset}"
        records[filename] = {
            "provider": upstream["attribution"], "theme": theme, "dataset": upstream["name"],
            "source": f"https://data.sf.gov/d/{dataset}", "url": domain + "/rows.csv?accessType=DOWNLOAD",
            "metadata_url": domain + ".json", "metadata_sha256": digest(metadata_path),
            "license": upstream["license"], "sha256": digest(path), "source_rows": total,
            "source_metadata_updated_epoch_utc": upstream["rowsUpdatedAt"],
            "source_observation_dates": dict(sorted(dates.items())),
            "geography": "GENZ2023 atlas tracts", "crs": "Point longitude/latitude CRS84; output nonspatial",
            "matched_points": sum(counts.values()), "output_rows": len(geoids), "excluded": dict(excluded),
            "method": "Unique asset IDs with one point intersection against atlas polygons. Count by GEOID.",
            "limitations": "Inventory completeness and point precision vary. Unmatched includes shoreline and out-of-county points.",
            "indicators": {"count": {"label": indicator, "unit": "records", "missing": 0, "status": "VERIFIED",
                                     "denominator": None, "moe": None}},
        }
        if matched:
            name = "sf_facilities.csv"
            outputs[name] = csv_bytes(("facility_id", "name", "jurisdiction", "geoid", "longitude", "latitude"),
                                      sorted(matched))
            records[filename]["point_output"] = name
            records[filename]["public_library_jurisdiction"] = sum(row[2] == "Public Library" for row in matched)
    return outputs, records


def release(raw, verify):
    outputs, descriptions = build_local(raw)
    manifest = {"retrieval_date": "2026-11-27", "retrieval_timezone": "America/Los_Angeles",
                "coverage": "San Francisco County", "boundary_sha256": digest(SNAPSHOT), "datasets": descriptions}
    with TemporaryDirectory(dir=DATA) as directory:
        stage = Path(directory)
        hashes = {}
        for filename, payload in outputs.items():
            path = stage / filename
            path.write_bytes(payload)
            hashes[filename] = digest(path)
        manifest["output_sha256"] = hashes
        if MANIFEST.exists() and json.loads(MANIFEST.read_text()) != manifest:
            raise ValueError("Inputs or output changed. Review the new release before replacing it.")
        if verify:
            if not MANIFEST.exists() or any(digest(DATA / name) != sha for name, sha in hashes.items()):
                raise ValueError("Local release differs from rebuilt outputs.")
        else:
            for filename in outputs:
                (stage / filename).replace(DATA / filename)
            path = stage / MANIFEST.name
            path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n")
            path.replace(MANIFEST)
    for filename, record in descriptions.items():
        print(filename, record.get("matched_points", record.get("matched_tracts")), record.get("excluded", {}))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw", type=Path, default=RAW)
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    release(args.raw, args.verify)
