"""Retain directly published exposure values and hazard percentiles on native 2020 tracts."""
import argparse
import csv
import json
import math

from src.acquire import digest
from src.local_release import CES_URL, DICTIONARY_URL, csv_bytes
from src.v1_io import DATA, publish

FIELDS = {
    "pm": ("PM2.5 annual mean excluding detected wildfire smoke days", "µg/m³", "2022–2024"),
    "ozone": ("Warm-season mean daily maximum eight-hour ozone", "ppm", "2022–2024"),
    "cleanupsP": ("Cleanup sites", "California statewide percentile", 'March 2026'),
    "gwthreatsP": ("Groundwater threats", "California statewide percentile", 'GeoTracker April 2026 and CIWQS March 2026'),
    "hazP": ("Hazardous waste generators and facilities", "California statewide percentile", 'Generators 2023–2025, permits March 2026 and chrome plating sites April 2026'),
    "drinkP": ("Drinking water contaminants", "California statewide percentile", '2014–2022'),
}


def run(verify):
    path = DATA / "raw/ces50.csv"
    source_manifest = json.loads((DATA / "local_indicators.json").read_text())["datasets"]["sf_pollution.csv"]
    if digest(path) != source_manifest["sha256"]:
        raise ValueError("Unreviewed pollution source.")
    rows = {}
    with path.open() as f:
        for record in csv.DictReader(f):
            if record["county"] != "San Francisco":
                continue
            g = record["tract"].zfill(11)
            if g in rows or not g.startswith("06075"):
                raise ValueError("Invalid county tract ID")
            cells = []
            for key in FIELDS:
                raw = record[key]
                value = None if raw in ("", "NA") else float(raw)
                if value is not None and (not math.isfinite(value) or value < 0 or (key.endswith("P") and value > 100)):
                    raise ValueError(f"Invalid {key} at {g}")
                cells.append(value)
            rows[g] = cells
    historical = json.loads((DATA / "sf_tracts_2020.geojson").read_text())
    geoids = {f["id"] for f in historical["features"]}
    if set(rows) - geoids:
        raise ValueError("Pollution geography does not match native vintage")
    info = dict(provider="California OEHHA", license=source_manifest["license"], source=source_manifest["source"],
                url=CES_URL, dictionary=DICTIONARY_URL, sha256=source_manifest["sha256"],
                source_rows=source_manifest["source_rows"], processed_rows=len(rows), missing_geoid=sorted(geoids-rows.keys()),
                geography="2020 decennial tracts", crs="CSV nonspatial", version="CalEnviroScreen 5.0",
                definitions={key: list(details) for key, details in FIELDS.items()}, missing={k:sum(row[i] is None for row in rows.values()) for i,k in enumerate(FIELDS)},
                technical_report="https://oehha.ca.gov/sites/default/files/media/2026-06/calenviroscreen50reportf2026.pdf",
                limitations="Hazard percentiles rank tract-level burdens statewide. Component sources can have different observation periods.")
    publish("sf_exposure.json", {"sf_exposure.csv": csv_bytes(("geoid", *FIELDS), ((g,*v) for g,v in sorted(rows.items())))},info,verify)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify", action="store_true")
    run(parser.parse_args().verify)
