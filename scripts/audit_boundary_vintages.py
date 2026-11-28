"""Compare the mapped domain with two supplied California TIGER/Line tract ZIPs.

Requires pyshp in the audit environment. The application does not require it.
"""
import argparse
import csv
import json
from pathlib import Path

import shapefile
import shapely
from pyproj import Transformer
from shapely.geometry import shape


DATA = Path(__file__).resolve().parents[1] / "data"


def detailed(path):
    with shapefile.Reader(str(path)) as reader:
        return {item.record.GEOID: shape(item.shape.__geo_interface__)
                for item in reader.iterShapeRecords() if item.record.GEOID.startswith("06075")}


def generalized(year):
    polygons = json.loads((DATA / f"sf_tracts_{year}.geojson").read_text())["features"]
    return {item["id"]: shape(item["geometry"]) for item in polygons}


def metrics(earlier, later, project):
    identical = earlier.equals(later)
    a, b = [shapely.transform(shapely.make_valid(item), project, interleaved=False)
            for item in (earlier, later)]
    return [identical, f"{a.intersection(b).area / a.union(b).area:.12f}",
            f"{a.symmetric_difference(b).area:.7f}", f"{b.area - a.area:.7f}"]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("tiger2020", type=Path)
    parser.add_argument("tiger2023", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    cart_a, cart_b = generalized(2020), generalized(2023)
    detail_a, detail_b = detailed(args.tiger2020), detailed(args.tiger2023)
    assert cart_a.keys() == cart_b.keys() and cart_a.keys() <= detail_a.keys() == detail_b.keys()
    methods = ("topologically_equal", "iou", "symmetric_difference_m2", "signed_area_change_m2")
    cart_project = Transformer.from_crs("OGC:CRS84", 3310, always_xy=True).transform
    detail_project = Transformer.from_crs(4269, 3310, always_xy=True).transform
    with args.output.open("w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["geoid", *(f"{kind}_{measure}" for kind in ("cartographic", "detailed")
                                    for measure in methods)])
        for g in sorted(cart_a):
            writer.writerow([g, *metrics(cart_a[g], cart_b[g], cart_project),
                             *metrics(detail_a[g], detail_b[g], detail_project)])
