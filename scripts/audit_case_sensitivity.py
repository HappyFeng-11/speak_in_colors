"""Independent check using only Python's standard library and a downloaded case ZIP."""

import argparse
import csv
from fractions import Fraction
from io import TextIOWrapper
import json
from math import isclose
from statistics import median
from zipfile import ZipFile


def calculate(path):
    with ZipFile(path) as package:
        rows = list(
            csv.DictReader(TextIOWrapper(package.open("inputs.csv"), encoding="utf-8"))
        )
        expected = json.loads(package.read("results.json"))
    eligible = []
    seen = set()
    for row in rows:
        geoid = row["geoid"]
        if len(geoid) != 11 or not geoid.isdigit() or geoid in seen:
            raise ValueError("Invalid tract domain")
        seen.add(geoid)
        n, d = row["numerator"], row["denominator"]
        include = bool(n and d and Fraction(d) > 0)
        if (row["included"] == "True") != include:
            raise ValueError("Eligibility mismatch")
        if include:
            n, d = Fraction(n), Fraction(d)
            if not 0 <= n <= d:
                raise ValueError("Invalid subset")
            eligible.append((n, d, row["mapped"] == "True"))
    for scope, subset in [
        ("all eligible", eligible),
        ("mapped eligible", [x for x in eligible if x[2]]),
    ]:
        n, d = sum(x[0] for x in subset), sum(x[1] for x in subset)
        shares = [100 * a / b for a, b, _ in subset]
        p, t = 100 * n / d, sum(shares) / len(shares)
        result = dict(
            records=len(rows),
            included=len(subset),
            numerator=int(n),
            denominator=int(d),
            resident_weighted_pct=float(p),
            mean_tract_pct=float(t),
            median_tract_pct=float(median(shares)),
            difference_pp=float(p - t),
        )
        if scope == "all eligible":
            for k in ("resident_weighted_pct", "mean_tract_pct", "difference_pp"):
                if not isclose(result[k], expected[k], abs_tol=1e-8, rel_tol=0):
                    raise ValueError(f"Result mismatch: {k}")
        print(scope, json.dumps(result))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("zip")
    calculate(parser.parse_args().zip)
