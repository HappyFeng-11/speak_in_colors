"""Render the repository's dataset register from its canonical CSV."""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MODULES = ("People", "Environment", "Opportunity")
STATUSES = ("VERIFIED", "UNDER REVIEW", "PLANNED", "DEPRECATED")


def entries():
    with (ROOT / "data/data_catalog.csv").open(encoding="utf-8", newline="") as source:
        return list(csv.DictReader(source))


def markdown():
    lines = ["# Data catalog", "", "The CSV register drives this document and the Open Data page. "
             "VERIFIED entries have passed their stated checks. UNDER REVIEW means acquisition has started and validation is incomplete. "
             "PLANNED entries describe future work. DEPRECATED entries identify retired versions. "
             "",
             "Retrieval and processing dates use America/Los_Angeles. Input and output hashes are in "
             "[the release manifest](../data/provenance.json). The published tract download contains Census data only.", ""]
    for module in MODULES:
        lines += [f"## {module}", ""]
        for row in entries():
            if row["module"] != module:
                continue
            lines += [f"### {row['dataset']} · {row['status']}", "", row["description"], ""]
            for field, value in row.items():
                if field not in {"module", "dataset", "status", "description"}:
                    if field == "source" and value.startswith("https://"):
                        value = f"[Official source]({value})"
                    lines.append(f"- **{field.replace('_', ' ').capitalize()}** {value}")
            lines.append("")
    return "\n".join(lines)


if __name__ == "__main__":
    (ROOT / "docs/DATA_CATALOG.md").write_text(markdown(), encoding="utf-8")
