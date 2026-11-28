"""Run with Python and pandas inside the extracted research case directory."""
import json
from math import isclose, isfinite
from pathlib import Path
import pandas as pd


def reproduce(directory):
    rows = pd.read_csv(directory / "inputs.csv", dtype={"geoid": str})
    valid = rows.numerator.notna() & rows.denominator.gt(0) & rows.denominator.notna()
    if not rows.geoid.is_unique or not valid.equals(rows.included) or not valid.any():
        raise ValueError("Invalid tract membership or no eligible observations.")
    if not rows.geoid.str.fullmatch(r"06075[0-9]{6}", na=False).all():
        raise ValueError("Expected eleven-digit San Francisco tract identifiers.")
    for counts in (rows.numerator, rows.denominator):
        observed = counts.dropna()
        if not all(map(isfinite, observed)) or (observed < 0).any():
            raise ValueError("Invalid population count.")
    if (rows.numerator > rows.denominator).any():
        raise ValueError("Invalid population subset.")
    use = rows[valid]
    resident = 100 * use.numerator.sum() / use.denominator.sum()
    tract = (100 * use.numerator / use.denominator).mean()
    result = dict(resident_weighted_pct=resident, mean_tract_pct=tract,
                  difference_pp=resident - tract)
    expected = json.loads((directory / "results.json").read_text())
    for field, value in result.items():
        if not isclose(value, expected[field], rel_tol=0, abs_tol=1e-8):
            raise ValueError(f"Reproduction mismatch: {field}")
        print(f"{field}: {value:.2f}")
    if rows.mapped.dtype != bool:
        raise ValueError("Invalid mapped flags.")
    counts = dict(source_tracts=len(rows), valid_tracts=len(use), excluded_tracts=len(rows)-len(use),
                  mapped_tracts=int(rows.mapped.sum()), unmatched=int((~rows.mapped).sum()),
                  zero_denominators=int(rows.denominator.eq(0).sum()),
                  missing=int(rows[["numerator", "denominator"]].isna().any(axis=1).sum()))
    for field, value in counts.items():
        if expected.get(field) != value:
            raise ValueError(f"Coverage mismatch: {field}")
    return result


if __name__ == "__main__":
    reproduce(Path(__file__).resolve().parent)
