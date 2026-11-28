"""Recover pinned V1 source files, verifying the cache before making any requests."""
import argparse
import json
from pathlib import Path
import subprocess
from tempfile import NamedTemporaryFile

from src.acquire import digest
from src.v1_io import DATA, RAW


def inputs():
    manifest = json.loads((DATA / "acs_extended.json").read_text())
    for table, info in manifest["tables"].items():
        yield RAW / Path(info["url"]).name, info["url"], info["sha256"]
        yield RAW / f"2023-{table}.json", info["metadata_url"], info["metadata_sha256"]
    hist = json.loads((DATA / "acs_history.json").read_text())
    for year, info in hist["releases"].items():
        folder = RAW if year != "2023" else DATA / "raw"
        boundary = info["boundary"]
        yield folder / boundary["name"], boundary["url"], boundary["sha256"]
        for table in info["tables"].values():
            directory = folder if year != "2023" else folder / "acs2023"
            yield directory / Path(table["url"]).name, table["url"], table["sha256"]
    boundary = hist["ces_2020_boundary"]
    yield RAW / boundary["name"], boundary["url"], boundary["sha256"]
    for name, label in (("sf_land", "parks"), ("sf_canopy", "canopy"), ("sf_transit", "muni")):
        descriptor = json.loads((DATA / (name + ".json")).read_text())
        yield RAW / (label + "-metadata.json"), descriptor["metadata_endpoint"], descriptor["metadata_sha256"]
        if name == "sf_transit":
            yield RAW / "muni.geojson", descriptor["url"], descriptor["input_sha256"]
        else:
            for filename, url in zip(descriptor["input_sha256"], descriptor["urls"], strict=True):
                yield RAW / filename, url, descriptor["input_sha256"][filename]
    jobs = json.loads((DATA / "sf_workplaces.json").read_text())
    yield RAW / "workplaces.gz", jobs["url"], jobs["source_sha256"]


def collect(online=False):
    count = 0
    for path, url, expected in inputs():
        count += 1
        if path.exists():
            if digest(path) != expected:
                raise ValueError(f"Cached source differs: {path.name}")
            continue
        if not online:
            raise FileNotFoundError(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        with NamedTemporaryFile(dir=path.parent) as temporary:
            subprocess.run(["curl", "-fsSL", "--proto", "=https", "--max-time", "180",
                            "--output", temporary.name, url], check=True)
            staged = Path(temporary.name)
            if digest(staged) != expected:
                raise ValueError(f"Provider returned a different version of {path.name}.")
            import os
            os.link(staged, path)
    print(f"Verified {count} cached V1 inputs.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--online", action="store_true")
    collect(parser.parse_args().online)
