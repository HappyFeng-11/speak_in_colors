"""Rebuild the 2019–2023 San Francisco tract snapshot from public Census files."""
import argparse
import csv
import hashlib
import json
import os
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
from urllib.request import urlopen
import xml.etree.ElementTree as ET
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
TABLES = "https://www2.census.gov/programs-surveys/acs/summary_file/2023/table-based-SF/data/5YRData"
BOUNDARY = "https://www2.census.gov/geo/tiger/GENZ2023/kml/cb_2023_06_tract_500k.zip"
PREFIX = "1400000US06075"


def table_records(lines, fields):
    records = {}
    for row in csv.DictReader(lines, delimiter="|"):
        if not row["GEO_ID"].startswith(PREFIX):
            continue
        geoid = row["GEO_ID"][-11:]
        if geoid in records:
            raise ValueError(f"Duplicate ACS record {geoid}")
        values = {}
        for name, column in fields.items():
            raw = row[column]
            values[name] = int(raw) if raw.isdigit() else None
        records[geoid] = values
    return records


def geometries(archive):
    with ZipFile(archive) as z:
        with z.open(Path(archive).with_suffix(".kml").name) as kml:
            for _, place in ET.iterparse(kml, events=("end",)):
                if not place.tag.endswith("}Placemark"):
                    continue
                geoid = place.findtext(".//{*}SimpleData[@name='GEOID']")
                if geoid.startswith("06075"):
                    polygons = []
                    for polygon in place.findall(".//{*}Polygon"):
                        rings = []
                        for ring in polygon.findall(".//{*}LinearRing/{*}coordinates"):
                            rings.append([list(map(float, coord.split(",")[:2])) for coord in ring.text.split()])
                        polygons.append(rings)
                    if not polygons:
                        raise ValueError(f"Missing geometry for {geoid}")
                    yield geoid, {"type": "MultiPolygon", "coordinates": polygons}
                place.clear()


def assemble(ethnicity, nativity, boundaries):
    if not ethnicity or ethnicity.keys() != nativity.keys():
        raise ValueError("The two ACS tables must cover the same San Francisco tracts.")
    for geoid, row in ethnicity.items():
        if row["population"] != nativity[geoid]["nativity_total"]:
            raise ValueError(f"Population totals disagree for {geoid}")
    features = {}
    for geoid, geometry in boundaries:
        if geoid in features:
            raise ValueError(f"Duplicate boundary {geoid}")
        if geoid not in ethnicity:
            raise ValueError(f"Boundary without ACS estimates {geoid}")
        row = dict(ethnicity[geoid], **nativity[geoid])
        del row["nativity_total"]
        features[geoid] = {"type": "Feature", "id": geoid, "geometry": geometry,
                           "properties": dict(geoid=geoid, **row)}
    excluded = sorted(ethnicity.keys() - features.keys())
    if not features or any(ethnicity[g]["population"] != 0 for g in excluded):
        raise ValueError("A populated tract is missing from the boundary file.")
    return {"type": "FeatureCollection", "period": "2019–2023", "excluded_zero_population_geoids": excluded,
            "features": [features[g] for g in sorted(features)]}


ETHNICITY = {"population": "B03003_E001", "population_moe": "B03003_M001",
             "hispanic": "B03003_E003", "hispanic_moe": "B03003_M003"}
NATIVITY = {"nativity_total": "B05002_E001", "foreign_born": "B05002_E013", "foreign_born_moe": "B05002_M013"}


FILES = {
    "acsdt5y2023-b03003.dat": f"{TABLES}/acsdt5y2023-b03003.dat",
    "acsdt5y2023-b05002.dat": f"{TABLES}/acsdt5y2023-b05002.dat",
    "cb_2023_06_tract_500k.zip": BOUNDARY,
}


def digest(path):
    checksum = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            checksum.update(chunk)
    return checksum.hexdigest()


def refresh(offline=False, verify=False):
    data = ROOT / "data"
    raw = data / "raw"
    raw.mkdir(exist_ok=True)
    manifest = json.loads((data / "provenance.json").read_text())
    with TemporaryDirectory(dir=raw) as staging:
        stage = Path(staging)
        for filename, url in FILES.items():
            path = raw / filename if offline else stage / filename
            if not offline:
                with urlopen(url, timeout=120) as response, path.open("wb") as output:
                    shutil.copyfileobj(response, output)
            if digest(path) != manifest["inputs"][filename]["sha256"]:
                raise ValueError(f"Source checksum changed: {filename}. Review the new release.")
        source_dir = raw if offline else stage
        with (source_dir / "acsdt5y2023-b03003.dat").open(encoding="utf-8-sig") as source:
            ethnicity = table_records(source, ETHNICITY)
        with (source_dir / "acsdt5y2023-b05002.dat").open(encoding="utf-8-sig") as source:
            nativity = table_records(source, NATIVITY)
        collection = assemble(ethnicity, nativity, geometries(source_dir / "cb_2023_06_tract_500k.zip"))
        snapshot = stage / "tracts.geojson"
        snapshot.write_text(json.dumps(collection, separators=(",", ":"), allow_nan=False) + "\n")
        output_hash = digest(snapshot)
        if output_hash != manifest["output_sha256"]:
            raise ValueError("Rebuilt output differs from the reviewed release.")
        if verify and digest(data / snapshot.name) != output_hash:
            raise ValueError("Local snapshot differs from the rebuilt output.")
        if not offline:
            for filename in FILES:
                os.replace(stage / filename, raw / filename)
        if not verify:
            os.replace(snapshot, data / snapshot.name)
    print(f"Validated {len(collection['features'])} tracts. SHA-256 {output_hash}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--offline", action="store_true", help="Read the checksummed local raw files.")
    parser.add_argument("--verify", action="store_true", help="Compare with the current snapshot without replacing it.")
    args = parser.parse_args()
    refresh(args.offline, args.verify)
