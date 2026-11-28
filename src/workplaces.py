"""Aggregate published LODES workplace job counts within native 2020 tract IDs."""
import argparse
from collections import Counter
import csv
import gzip

from src.acquire import digest
from src.local_release import csv_bytes
from src.v1_io import RAW, publish


def build(verify):
    path = RAW / "workplaces.gz"
    seen, counts, blocks = set(), Counter(), Counter()
    with gzip.open(path, "rt") as source:
        for total, row in enumerate(csv.DictReader(source), 1):
            key = row["w_geocode"]
            if not key.startswith("06075"):
                continue
            if key in seen or len(key) != 15 or not key.isdigit():
                raise ValueError("Invalid workplace block ID")
            seen.add(key)
            jobs = int(row["C000"])
            if jobs < 0 or sum(int(row[f"CA0{i}"]) for i in (1, 2, 3)) != jobs:
                raise ValueError("Age components disagree with total jobs")
            counts[key[:11]] += jobs
            blocks[key[:11]] += 1
    if not seen:
        raise ValueError("No county workplace blocks")
    info = {"provider": "U.S. Census Bureau LEHD", "period": "2023", "license": "U.S. government public domain",
            "url": "https://lehd.ces.census.gov/data/lodes/LODES8/ca/wac/ca_wac_S000_JT00_2023.csv.gz",
            "source_sha256": digest(path), "raw_rows": total, "matched_blocks": len(seen),
            "source": "https://lehd.ces.census.gov/data/", "geography": "2020 census block aggregated to tract",
            "unit": "jobs", "field": "C000, JT00, S000", "total_jobs": sum(counts.values()),
            "method": "Filter workplace block prefix 06075 and sum by first eleven digits.",
            "limitations": "Disclosure-protected job estimates. People may hold multiple jobs. Missing tract records remain unavailable."}
    publish("sf_workplaces.json", {"sf_workplaces.csv": csv_bytes(("geoid", "jobs", "reporting_blocks"),
            [(g, counts[g], blocks[g]) for g in sorted(counts)])}, info, verify)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify", action="store_true")
    build(parser.parse_args().verify)
