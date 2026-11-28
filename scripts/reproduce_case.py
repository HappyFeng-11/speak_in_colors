"""Run with Python and pandas inside the extracted research case directory."""
import json
from pathlib import Path
import pandas as pd


def reproduce(directory):
    rows = pd.read_csv(directory / "inputs.csv", dtype={"geoid": str})
    valid = rows.numerator.notna() & rows.denominator.gt(0) & rows.denominator.notna()
    assert valid.equals(rows.included)
    use = rows[valid]
    resident = 100 * use.numerator.sum() / use.denominator.sum()
    tract = (100 * use.numerator / use.denominator).mean()
    result = dict(resident_weighted_pct=resident, mean_tract_pct=tract,
                  difference_pp=resident - tract)
    expected = json.loads((directory / "results.json").read_text())
    for field, value in result.items():
        if abs(value - expected[field]) > 1e-8:
            raise ValueError(f"Reproduction mismatch: {field}")
        print(f"{field}: {value:.2f}")
    return result


if __name__ == "__main__":
    reproduce(Path(__file__).resolve().parent)
