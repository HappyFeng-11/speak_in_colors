"""Additional 2023 ACS tables, kept separate from the frozen baseline."""
from src.acs_release import build
from src.v1_io import DATA, RAW, publish

TABLES = {
    "B02001": ("Race & Ethnicity", "people", range(1, 11)),
    "B02015": ("Race & Ethnicity", "people", range(1, 26)),
    "B03001": ("Race & Ethnicity", "people", range(1, 29)),
    "B05006": ("Nativity", "people", range(1, 27)),
    "B05007": ("Nativity", "people", range(1, 22)),
    "B16002": ("Language", "households", range(1, 14)),
    "B01002": ("Population", "years (median)", range(1, 4)),
    "B11001": ("Population", "households", range(1, 10)),
    "B11016": ("Population", "households", range(1, 17)),
    "B19001": ("Income & Poverty", "households", range(1, 18)),
    "B19301": ("Income & Poverty", "2023 inflation-adjusted USD per capita", (1,)),
    "B23025": ("Employment", "people", range(1, 8)),
    "C24010": ("Employment", "people", (1, 2, 3, 10, 14, 22)),
    "B14001": ("Education", "people", range(1, 11)),
    "B25001": ("Housing", "housing units", (1,)),
    "B25002": ("Housing", "housing units", range(1, 4)),
    "B25014": ("Housing", "housing units", range(1, 14)),
    "B25034": ("Housing", "housing units", range(1, 12)),
    "B25070": ("Housing", "housing units", range(1, 12)),
    "B25077": ("Housing", "USD (median value)", (1,)),
    "B08201": ("Commuting", "households", range(1, 7)),
    "B28001": ("Digital Access", "households", range(1, 12)),
    "B28002": ("Digital Access", "households", range(1, 14)),
    "B18101": ("Health", "people", (1, 2, 3, 5, 21, 22, 24)),
    "B27001": ("Health", "people", (1, 2, 3, 4, 5, 30, 31)),
}


def run(verify=False):
    payload, manifest = build(RAW, TABLES, metadata_prefix="2023-")
    if not verify and (DATA / "acs_extended.json").exists():
        raise ValueError("Release already exists. Use --verify.")
    publish("acs_extended.json", {"acs_extended.csv": payload}, manifest, verify)


if __name__ == "__main__":
    from argparse import ArgumentParser

    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--verify", action="store_true")
    run(parser.parse_args().verify)
