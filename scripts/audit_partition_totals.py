"""Test documented mutually exclusive ACS partitions across tracts and the county."""

from pathlib import Path
import pandas as pd

DATA = Path(__file__).resolve().parents[1] / "data"
# Each unit is an estimate; never add MOEs. Source labels determine each partition.
PARTITIONS = [
    ("B02001", 1, range(2, 9), "Race alone categories and two or more races"),
    (
        "B02001",
        8,
        [9, 10],
        "Two races including Some Other Race versus all other multiracial responses",
    ),
    ("B05002", 1, [2, 13], "Native and foreign born"),
    ("B05002", 13, [14, 21], "Foreign born by citizenship"),
    ("B01001", 1, [2, 26], "Male and female"),
    ("B01001", 2, range(3, 26), "Male age bands"),
    ("B01001", 26, range(27, 50), "Female age bands"),
    (
        "B03002",
        1,
        [3, 4, 5, 6, 7, 8, 9, 12],
        "Non-Hispanic race categories and Hispanic of any race",
    ),
    ("B19001", 1, range(2, 18), "Household income bands"),
    ("B25002", 1, [2, 3], "Occupied and vacant units"),
    ("B23025", 1, [2, 7], "In and out of labor force"),
    ("B23025", 2, [3, 6], "Civilian labor force and armed forces"),
    ("B23025", 3, [4, 5], "Civilian employed and unemployed"),
    ("B28001", 1, [2, 11], "Households with and without computers"),
]


def audit():
    records = pd.concat(
        pd.read_csv(
            DATA / (name + ".csv"),
            dtype={"geoid": str},
            usecols=["geoid", "indicator_id", "estimate"],
        )
        for name in ("acs_indicators", "acs_extended")
    )
    counts = records.pivot(index="geoid", columns="indicator_id", values="estimate")
    for table, parent, children, label in PARTITIONS:
        columns = [f"{table}_{i:03}E" for i in children]
        child_sum = counts[columns].sum(axis=1, min_count=len(columns))
        difference = (counts[f"{table}_{parent:03}E"] - child_sum).dropna()
        yield dict(
            table=table,
            parent=parent,
            children=",".join(map(str, children)),
            partition=label,
            eligible=len(difference),
            missing=len(counts) - len(difference),
            discrepancies=int(difference.ne(0).sum()),
            max_absolute_difference=difference.abs().max(),
        )


if __name__ == "__main__":
    print(pd.DataFrame(audit()).to_csv(index=False), end="")
