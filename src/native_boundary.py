"""Rebuild the native 2020 cartographic geography from the cached Census archive."""
import argparse
import json

from src.history import vintage
from src.v1_io import publish


def run(verify):
    boundary, source = vintage(2020)
    features = [{"type": "Feature", "id": key, "properties": {"geoid": key}, "geometry": geom}
                for key, geom in sorted(boundary.items())]
    payload = json.dumps({"type": "FeatureCollection", "features": features}, separators=(",", ":")) + "\n"
    publish("native_boundary.json", {"sf_tracts_2020.geojson": payload.encode()},
            dict(source, provider="U.S. Census Bureau", license="Public domain",
                 crs="OGC:CRS84", vintage=2020, mapped_tracts=len(features)), verify)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify", action="store_true")
    run(parser.parse_args().verify)
