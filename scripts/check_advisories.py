"""Check pinned packages against public PyPI release-specific vulnerability records."""
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
from urllib.request import urlopen


def advisories(pin):
    name, version = pin.split("==")
    with urlopen(f"https://pypi.org/pypi/{name}/{version}/json", timeout=20) as response:
        data = json.load(response)
    return pin, [v["id"] for v in data.get("vulnerabilities", []) if not v.get("withdrawn")]


if __name__ == "__main__":
    pins = (Path(__file__).resolve().parents[1] / "constraints.txt").read_text().splitlines()
    with ThreadPoolExecutor(max_workers=5) as pool:
        results = list(pool.map(advisories, pins))
    for pin, issues in results:
        if issues:
            print(pin, ", ".join(issues))
    affected = sum(bool(issues) for _, issues in results)
    print(f"{len(results)} pinned releases checked; {affected} with published advisories.")
    raise SystemExit(bool(affected))
