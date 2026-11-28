"""Shared publication rules for the V1 datasets."""
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from src.acquire import ROOT

DATA = ROOT / "data"
RAW = DATA / "raw/v1"
RETRIEVED = "2026-11-27"


def json_bytes(value):
    return (json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + "\n").encode()


def publish(manifest_name, outputs, manifest, verify):
    hashes = {name: hashlib.sha256(content).hexdigest() for name, content in outputs.items()}
    manifest = dict(manifest, retrieval_date=RETRIEVED, output_sha256=hashes)
    target = DATA / manifest_name
    if target.exists() and json.loads(target.read_text()) != manifest:
        raise ValueError(f"{manifest_name} differs. Review changed inputs before publishing.")
    if verify:
        if not target.exists() or any((DATA / name).read_bytes() != content for name, content in outputs.items()):
            raise ValueError(f"{manifest_name} does not match published files.")
    else:
        with TemporaryDirectory(dir=DATA) as directory:
            stage = Path(directory)
            for name, content in {**outputs, manifest_name: json_bytes(manifest)}.items():
                (stage / name).write_bytes(content)
            for name in (*outputs, manifest_name):
                (stage / name).replace(DATA / name)
    print(manifest_name, ", ".join(hashes))
