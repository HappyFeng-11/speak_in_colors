"""Two perspectives on the same verified ACS tract estimates."""
import io
import json
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from src.analysis import ROOT
from src.backend import compare_share_methods, metadata, read_table
from src.indicator_access import RELEASE

VARIABLES = {"foreign_born": "B05002_013E", "hispanic": "B03003_003E"}
DENOMINATOR = "B03003_001E"
YEAR = 2023


def case_data(group):
    variable = VARIABLES[group]
    source = read_table("historical")
    release = metadata("acs_history.json")["releases"][str(YEAR)]
    tract = source.loc[(source.end_year == YEAR) & ~source.county]
    rows = tract.pivot(index="geoid", columns="indicator_id", values="estimate")[
        [variable, DENOMINATOR]].rename(columns={variable: "numerator", DENOMINATOR: "denominator"})
    rows.columns.name = None
    rows["mapped"] = tract.drop_duplicates("geoid").set_index("geoid").has_native_polygon
    missing = rows[["numerator", "denominator"]].isna().any(axis=1)
    zero = rows.denominator.eq(0)
    rows["included"] = ~missing & ~zero
    rows["exclusion_reason"] = ""
    rows.loc[zero, "exclusion_reason"] = "Zero denominator"
    rows.loc[missing, "exclusion_reason"] = "Missing observation"
    rows["tract_share_pct"] = 100 * rows.numerator / rows.denominator.where(rows.included)
    rows = rows.assign(indicator_id=group + "_pct", period=release["period"], boundary=release["geography"])
    result = compare_share_methods(rows.numerator, rows.denominator)
    if not result["valid_tracts"]:
        raise ValueError("Case unavailable: no eligible tract estimates.")
    result.update(difference_pp=result["resident_weighted_pct"] - result["mean_tract_pct"],
                  source_tracts=len(rows), mapped_tracts=int(rows.mapped.sum()), unmatched=int((~rows.mapped).sum()),
                  zero_denominators=int(zero.sum()), missing=int(missing.sum()))
    return rows, result


def case_package(group, rows, result):
    release = metadata("acs_history.json")["releases"][str(YEAR)]
    sources = {v.split("_")[0]: release["tables"][v.split("_")[0]] for v in [VARIABLES[group], DENOMINATOR]}
    dictionary = {
        "geoid": "11-digit tract identifier. Import as text.", "mapped": "Native cartographic polygon exists.",
        "numerator": VARIABLES[group], "denominator": DENOMINATOR + " (total residents)",
        "tract_share_pct": "100 × numerator / denominator for eligible tracts.",
        "included": "Both estimates present and denominator positive, independent of map coverage.",
        "exclusion_reason": "Blank for included records.", "period": "ACS five-year observation window.",
        "boundary": "Native Census boundary vintage.", "indicator_id": "People Atlas stable layer ID."
    }
    content = {
        "inputs.csv": rows.to_csv(), "results.json": json.dumps(result, indent=2),
        "dictionary.json": json.dumps(dictionary, indent=2),
        "sources.json": json.dumps(dict(release=RELEASE, tables=sources, boundary=release["boundary"],
                                        license=metadata("acs_history.json")["license"]), indent=2),
        "reproduce.py": (ROOT / "scripts/reproduce_case.py").read_text(),
        "README.txt": (
            "Two Ways to Measure a City — San Francisco County\nUnzip all members together. With pandas installed, "
            "run python reproduce.py. P = 100 * sum(numerator) / sum(denominator). T = mean(tract_share_pct). "
            "Difference in percentage points = P minus T. Use all eligible source tracts regardless of polygon "
            "availability. County summary rows would double-count residents and are omitted. Missing observations "
            "and zero denominators are excluded. See inputs.csv for exact membership. Totals describe residents; "
            "the equal-weighted statistic describes the average tract. Round only for display to two decimal places; "
            "the script checks full precision within 1e-8 percentage points. ACS sampling uncertainty applies. "
            "Different boundaries or periods can yield different results. The difference is descriptive; no "
            "significance test or causal inference is provided. Interactive research demonstration."
        )
    }
    output = io.BytesIO()
    with ZipFile(output, "w", ZIP_DEFLATED) as archive:
        for filename, data in content.items():
            archive.writestr(ZipInfo(filename), data, compress_type=ZIP_DEFLATED)
    return output.getvalue()
