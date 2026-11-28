"""Compare frozen SF tract unions with same-vintage Census 1:500,000 county KMLs."""

import argparse
import csv
import hashlib
import json
from pathlib import Path
import xml.etree.ElementTree as ET
from zipfile import ZipFile

from pyproj import Transformer
from shapely import transform, union_all
from shapely.geometry import Polygon, shape

DATA = Path(__file__).resolve().parents[1] / "data"


def county_geometry(archive):
    def ring(element):
        return [
            tuple(map(float, token.split(",")[:2])) for token in element.text.split()
        ]

    with ZipFile(archive) as z, z.open(archive.stem + ".kml") as stream:
        for _, place in ET.iterparse(stream):
            if not place.tag.endswith("}Placemark"):
                continue
            if place.findtext(".//{*}SimpleData[@name='GEOID']") == "06075":
                polygons = []
                for item in place.findall(".//{*}Polygon"):
                    shell = item.find("{*}outerBoundaryIs/{*}LinearRing/{*}coordinates")
                    holes = item.findall(
                        "{*}innerBoundaryIs/{*}LinearRing/{*}coordinates"
                    )
                    polygons.append(Polygon(ring(shell), [ring(h) for h in holes]))
                return union_all(polygons)
            place.clear()
    raise ValueError("SF county record missing")


def compare(directory):
    project = Transformer.from_crs("OGC:CRS84", 3310, always_xy=True).transform
    for year in (2020, 2022, 2023, 2024):
        path = directory / f"cb_{year}_us_county_500k.zip"
        county = county_geometry(path)
        tracts = json.loads((DATA / f"sf_tracts_{year}.geojson").read_text())[
            "features"
        ]
        footprint = union_all([shape(row["geometry"]) for row in tracts])
        assert county.is_valid and footprint.is_valid and not county.is_empty

        def area(geometry):
            return transform(geometry, project, interleaved=False).area

        yield dict(
            year=year,
            geoid="06075",
            tracts=len(tracts),
            equal=footprint.equals(county),
            county_m2=area(county),
            county_only_m2=area(county.difference(footprint)),
            tract_only_m2=area(footprint.difference(county)),
            url=f"https://www2.census.gov/geo/tiger/GENZ{year}/kml/{path.name}",
            sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive_dir", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    rows = list(compare(args.archive_dir))
    with args.output.open("w", newline="") as target:
        writer = csv.DictWriter(target, fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)
