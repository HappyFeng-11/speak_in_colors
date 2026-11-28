"""Project, intersect and validate the local V1 area and service datasets."""
from collections import Counter
import csv
import json
from urllib.parse import urlencode

from pyproj import Transformer
from shapely import make_valid, union_all
from shapely.geometry import shape
from shapely.ops import transform
from shapely.strtree import STRtree

from src.acquire import digest
from src.analysis import SNAPSHOT
from src.local_release import csv_bytes
from src.v1_io import DATA, RAW, publish

FACILITY_TYPES = {
    "library": "Public Library",
    "school": "School District (Sfusd)",
    "health": "Public Health",
    "recreation": "Recreation And Parks",
}
PARKS = "gtr9-ntp6"
CANOPY = "ni2e-vpbg"
MUNI = "i28k-bkz6"


def source_metadata(label, key):
    path = RAW / f"{label}-metadata.json"
    doc = json.loads(path.read_text())
    if doc["id"] != key or "/pddl/" not in doc["license"]["termsLink"]:
        raise ValueError(f"Unverified dataset metadata or license: {label}")
    return {"source": f"https://data.sf.gov/d/{key}", "license": doc["license"],
            "metadata_endpoint": f"https://data.sf.gov/api/views/{key}.json",
            "metadata_sha256": digest(path), "rows_updated_epoch": doc["rowsUpdatedAt"]}


def tracts():
    features = json.loads(SNAPSHOT.read_text())["features"]
    return {feature["id"]: shape(feature["geometry"]) for feature in features}


def facilities(geoids, verify):
    path = DATA / "sf_facilities.csv"
    asc = DATA / "tracts.geojson"
    pop = {f["id"]: f["properties"]["population"] for f in json.loads(asc.read_text())["features"]}
    labels = {jurisdiction: code for code, jurisdiction in FACILITY_TYPES.items()}
    counts = Counter()
    seen = set()
    with path.open() as source:
        for row in csv.DictReader(source):
            key = row["facility_id"]
            if key in seen or row["geoid"] not in geoids:
                raise ValueError(f"Invalid facility publication: {key}")
            seen.add(key)
            counts[(row["geoid"], labels.get(row["jurisdiction"], "other"))] += 1
    rows = []
    for g in sorted(geoids):
        values = [counts[g, k] for k in (*FACILITY_TYPES, "other")]
        total = sum(values)
        rows.append((g, *values, total, pop[g], round(total * 1000 / pop[g], 8) if pop[g] > 0 else None))
    header = ("geoid", *FACILITY_TYPES, "other", "total", "population", "per_1000_residents")
    metadata = {"provider": "City and County of San Francisco; U.S. Census Bureau population denominator",
                "source": "https://data.sf.gov/d/nc68-ngbr", "license": "PDDL facility inventory; public domain ACS",
                "input_sha256": {path.name: digest(path), asc.name: digest(asc)}, "source_rows": len(seen),
                "period": "2026 facility inventory; 2019–2023 ACS denominator", "definitions": FACILITY_TYPES,
                "method": "Count by source jurisdiction and mapped tract. Divide total by residents and multiply by 1,000.",
                "limitations": "Jurisdiction is administrative. Operating status, actual branch or campus types, "
                               "capacity and accessibility require independent evidence. Facility and ACS periods differ."}
    publish("sf_facility_types.json", {"sf_facility_types.csv": csv_bytes(header, rows)}, metadata, verify)


def transit(geoids, verify):
    metadata = source_metadata("muni", MUNI)
    path = RAW / "muni.geojson"
    data = json.loads(path.read_text())["features"]
    if not data or len(data) >= 10000:
        raise ValueError("Incomplete Muni extract")
    index = STRtree(list(geoids.values()))
    keys = list(geoids)
    result = []
    seen = set()
    excluded = Counter()
    count = Counter()
    dates = Counter()
    for row in data:
        p = row["properties"]
        key = p["stopid"]
        if key in seen or not key:
            raise ValueError(f"Invalid Muni stop ID: {key}")
        seen.add(key)
        dates[p.get("data_as_of") or "Unknown"] += 1
        if row["geometry"] is None:
            excluded["missing_coordinates"] += 1
            continue
        point = shape(row["geometry"])
        if point.geom_type != "Point" or not point.is_valid or not (
                -180 <= point.x <= 180 and -90 <= point.y <= 90):
            raise ValueError(f"Invalid Muni stop geometry: {key}")
        hits = index.query(point, predicate="intersects")
        if len(hits) != 1:
            excluded["ambiguous_boundary" if len(hits) > 1 else "outside_atlas_geometry"] += 1
            continue
        geoid = keys[hits[0]]
        count[geoid] += 1
        result.append((key, p["stopname"], geoid, point.x, point.y))
    aggregates = csv_bytes(("geoid", "stop_count"), ((g, count[g]) for g in sorted(geoids)))
    stops = csv_bytes(("stop_id", "name", "geoid", "longitude", "latitude"), sorted(result))
    metadata.update(provider="SFMTA", url=f"https://data.sf.gov/resource/{MUNI}.geojson?$limit=10000",
                    input_sha256=digest(path), source_rows=len(seen), matched=len(result), exclusions=dict(excluded),
                    crs="Point CRS84; count CSV nonspatial", period=dict(dates),
                    method="Unique stop ID within one atlas polygon. Retain directional stops as source records.",
                    limitations="Stop records measure locations. Service frequency and parent stations are outside this source.")
    publish("sf_transit.json", {"sf_transit.csv": aggregates, "sf_transit_stops.csv": stops}, metadata, verify)


def areas(geoids, verify, canopy=False):
    label, key = ("canopy", CANOPY) if canopy else ("parks", PARKS)
    metadata = source_metadata(label, key)
    project = Transformer.from_crs("OGC:CRS84", "EPSG:3310", always_xy=True).transform
    if canopy:
        previous = DATA / "sf_canopy.json"
        count = (json.loads(previous.read_text())["source_rows"] if previous.exists() else
                 int(json.loads((RAW / "canopy-count.json").read_text())[0]["count"]))
        paths = [RAW / f"canopy-page-{offset}.geojson" for offset in range(0, count, 20000)]
    else:
        paths = [RAW / "parks.geojson"]
        count = None
    polygons, source_count, omissions, repairs = [], 0, 0, 0
    for path in paths:
        for feature in json.loads(path.read_text())["features"]:
            source_count += 1
            if feature["geometry"] is None:
                omissions += 1
                continue
            polygon = shape(feature["geometry"])
            if polygon.geom_type not in ("Polygon", "MultiPolygon"):
                raise ValueError(f"Unexpected geometry in {path.name}")
            polygon = transform(project, polygon)
            if not polygon.is_valid:
                polygon = make_valid(polygon)
                repairs += 1
            polygons.append(polygon)
    if (count is not None and source_count != count) or not polygons:
        raise ValueError(f"Incomplete {label} polygons")
    index = STRtree(polygons)
    rows = []
    for geoid, geom in sorted(geoids.items()):
        polygon = transform(project, geom)
        hits = index.query(polygon, predicate="intersects")
        clipped = [polygons[i].intersection(polygon) for i in hits]
        area = union_all(clipped).area
        if not 0 <= area <= polygon.area * 1.00000001:
            raise ValueError(f"Area outside expected range at {geoid}")
        area = min(area, polygon.area)
        rows.append((geoid, round(area, 4), round(polygon.area, 4), round(100 * area / polygon.area, 8)))
    url = f"https://data.sf.gov/resource/{key}.geojson"
    endpoints = ([url + "?" + urlencode({"$limit": 20000, "$offset": offset, "$order": ":id"})
                 for offset in range(0, count, 20000)] if canopy else [url + "?$limit=50000"])
    metadata.update(provider="San Francisco Planning" if canopy else "San Francisco Recreation and Parks Department",
                    type="Historical mapped tree canopy" if canopy else "Recreation and Parks property inventory",
                    period="June 2010 aerial imagery; historical study for the 2013 Urban Forest Plan" if canopy else "November 2026 extract",
                    urls=endpoints, input_sha256={p.name: digest(p) for p in paths}, source_rows=source_count,
                    missing_geometry=omissions, repaired_geometry=repairs, output_rows=len(rows),
                    boundary_sha256=digest(SNAPSHOT), crs="EPSG:3310 California Albers equal-area",
                    method="Project, clip per tract, and union overlaps before summing square meters.",
                    limitations="Area share uses the generalized cartographic tract polygon including any enclosed water. "
                                "Park properties include mixed land uses. Historical canopy is a mapped study snapshot.")
    if canopy:
        metadata["methodology_url"] = (
            "https://data.sf.gov/api/views/ni2e-vpbg/files/d936e6a5-e9f9-4bde-882e-cebf9470d784"
            "?download=true&filename=UTC_Methodology.docx")
    output = "sf_canopy" if canopy else "sf_land"
    publish(output + ".json", {output + ".csv": csv_bytes(
        ("geoid", "area_m2", "tract_polygon_m2", "polygon_share_pct"), rows)}, metadata, verify)


if __name__ == "__main__":
    from argparse import ArgumentParser

    parser = ArgumentParser(description=__doc__)
    parser.add_argument("dataset", choices=("parks", "canopy", "facilities", "transit"))
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    geometry = tracts()
    if args.dataset in ("parks", "canopy"):
        areas(geometry, args.verify, canopy=args.dataset == "canopy")
    elif args.dataset == "facilities":
        facilities(geometry, args.verify)
    else:
        transit(geometry, args.verify)
