"""Native-vintage Census history and an explicit tract geometry audit."""
import json

from shapely.geometry import shape

from src.acquire import TABLES, digest, geometries
from src.acs_release import ANNOTATION_FIELDS, ANNOTATION_NOTE, annotated_measure, source_rows
from src.analysis import SNAPSHOT
from src.local_release import csv_bytes
from src.v1_io import DATA, RAW, json_bytes, publish

SERIES = {"B03003": (1, 3), "B05002": (2, 13), "B19013": (1,)}
YEARS = (2022, 2023, 2024)


def geometry_audit(reference, other):
    shared = set(reference) & set(other)
    changed = [g for g in sorted(shared) if not shape(reference[g]).equals(shape(other[g]))]
    return {"shared_ids": len(shared), "exact_equal_geometry": len(shared) - len(changed),
            "changed_geometry_ids": changed, "reference_only": sorted(reference.keys() - other.keys()),
            "other_only": sorted(other.keys() - reference.keys())}


def vintage(year):
    name = f"cb_{year}_06_tract_500k.zip"
    path = DATA / "raw" / name if year == 2023 else RAW / name
    pairs = list(geometries(path))
    values = dict(pairs)
    if len(pairs) != len(values) or not values or any(not shape(geom).is_valid for geom in values.values()):
        raise ValueError(f"Unexpected Census geometry for {year}")
    return values, {"name": name, "sha256": digest(path),
                    "url": f"https://www2.census.gov/geo/tiger/GENZ{year}/kml/{name}"}


def run(verify=False):
    baseline = json.loads(SNAPSHOT.read_text())
    reference = {f["id"]: f["geometry"] for f in baseline["features"]}
    boundary_2020, boundary_source = vintage(2020)
    outputs = {}
    manifest = {"provider": "U.S. Census Bureau", "license": "U.S. government public domain",
                "crs": "CSV nonspatial; native GeoJSON in CRS84", "releases": {},
                "ces_2020_boundary": dict(boundary_source, comparison=geometry_audit(reference, boundary_2020)),
                "annotation_policy": ANNOTATION_NOTE,
                "limitations": "Five-year periods overlap. Nominal release-year income values are not adjusted to a common dollar year. "
                               "No cross-vintage tract change calculation or implicit crosswalk."}
    rows = []
    for year in YEARS:
        boundaries, source = vintage(year)
        descriptor = {"period": f"{year - 4}–{year}", "geography": f"GENZ{year}",
                      "boundary": source, "comparison_with_2023": geometry_audit(reference, boundaries),
                      "tables": {}}
        for table, columns in SERIES.items():
            name = f"acsdt5y{year}-{table.lower()}.dat"
            path = RAW / name if year != 2023 else DATA / "raw/acs2023" / name
            count, values = source_rows(path)
            if "06075" not in values or not boundaries.keys() <= values.keys():
                raise ValueError(f"Incomplete {year} {table} coverage.")
            root = TABLES.replace("/2023/", f"/{year}/")
            descriptor["tables"][table] = {"url": f"{root}/{name}", "sha256": digest(path),
                                           "source_rows": count, "county_tract_rows": len(values) - 1,
                                           "outside_native_boundary": sorted(values.keys() - boundaries.keys() - {"06075"})}
            for geoid, row in sorted(values.items()):
                for column in columns:
                    estimate, moe, note, e_code, m_code = annotated_measure(table, column, row)
                    rows.append((year, year - 4, geoid, geoid == "06075", geoid in boundaries,
                                 f"{table}_{column:03}E", estimate, moe,
                                 f"{year} inflation-adjusted USD" if table == "B19013" else "people", note, e_code, m_code))
        manifest["releases"][str(year)] = descriptor
        outputs[f"sf_tracts_{year}.geojson"] = json_bytes({"type": "FeatureCollection", "features": [
            {"type": "Feature", "id": g, "properties": {"geoid": g}, "geometry": geom}
            for g, geom in sorted(boundaries.items())]})
    outputs["acs_history.csv"] = csv_bytes(("end_year", "start_year", "geoid", "county",
                                           "has_native_polygon", "indicator_id", "estimate", "moe", "unit", *ANNOTATION_FIELDS), rows)
    publish("acs_history.json", outputs, manifest, verify)


if __name__ == "__main__":
    from argparse import ArgumentParser

    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--verify", action="store_true")
    run(parser.parse_args().verify)
