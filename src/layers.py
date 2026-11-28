"""Shared Atlas layer descriptors and values for all three themes."""
from dataclasses import dataclass

import pandas as pd

from src.acs_release import MAP_FIELDS
from src.environment_exposure import FIELDS
from src.analysis import LAYERS, display
from src.backend import DATASETS, available, metadata, read_table


@dataclass(frozen=True)
class Layer:
    label: str
    unit: str
    category: str
    source: str
    dataset: str
    field: str


LOCAL = {
    "Environment": {
        "exposure": tuple((k, k, definition[0], definition[1]) for k, definition in FIELDS.items()),
        "pollution": tuple((field, field, label + " · statewide percentile", "percentile") for field, label in
                           (("pmP", "PM2.5"), ("ozoneP", "Ozone"), ("dieselP", "Diesel PM"), ("trafficP", "Traffic"))),
        "trees": (("asset_count", "count", "Mapped street tree inventory records", "records"),),
        "land": (("park_area", "area_m2", "Recreation and Parks property area", "m²"),
                 ("park_share", "polygon_share_pct", "Recreation and Parks property share of tract polygon", "%")),
        "canopy": (("canopy_share", "polygon_share_pct", "Historical tree canopy share of tract polygon", "%"),),
    },
    "Opportunity": {
        "facilities": (("asset_count", "count", "Mapped city facility inventory records", "records"),),
        "facility_types": (
            ("library", "library", "Facilities under Public Library jurisdiction", "records"),
            ("school", "school", "Facilities under SFUSD jurisdiction", "records"),
            ("health", "health", "Facilities under Public Health jurisdiction", "records"),
            ("recreation", "recreation", "Facilities under Recreation and Parks jurisdiction", "records"),
            ("other", "other", "Facilities under other jurisdictions", "records"),
            ("facility_rate", "per_1000_residents", "Mapped city facilities per 1,000 residents", "per 1,000 residents"),
        ),
        "workplaces": (("work_jobs", "jobs", "Workplace jobs · 2023 LODES", "jobs"),),
        "transit": (("transit", "stop_count", "SFMTA scheduled stop locations", "stop records"),),
    },
}


def registry(module, city="sf"):
    datasets = {k: ds for k, ds in available().items() if ds.city == city}
    if module != "People":
        return {key: Layer(label, unit, module, datasets[dataset].title, dataset, field)
                for dataset, configs in LOCAL[module].items() if dataset in datasets
                for key, field, label, unit in configs}
    result = {key: Layer(label, "%" if key.endswith("_pct") else "people", "Featured",
                         "U.S. Census Bureau · ACS 2019–2023 · B03003 / B05002", "baseline", key)
              for key, label in LAYERS.items() if "baseline" in datasets}
    for key in ("acs", "acs_v1"):
        if key not in datasets:
            continue
        for var, info in metadata(DATASETS[key].manifest)["indicators"].items():
            if info["missing"]["estimates"] >= 242:
                continue
            share = bool(info["denominator_field"])
            name = var + ("_pct" if share else "")
            label = f"{info['label']} ({info['table']})"
            if label.startswith("Total: ("):
                label = f"{info['description']} · Total ({info['table']})"
            elif label.startswith("Total: › "):
                label = label.removeprefix("Total: › ")
            unit = "%" if share else info["unit"]
            result[name] = Layer(label, unit, info["category"], f"U.S. Census Bureau · ACS 2019–2023 · {info['table']}",
                                 key, "share_pct" if share else "estimate")
            if name in MAP_FIELDS:
                result[name + ":featured"] = Layer(MAP_FIELDS[name], unit, "Featured", result[name].source,
                                                    key, result[name].field)
    return result


def values(layer_id, descriptor, frame):
    if descriptor.dataset == "baseline":
        return frame[layer_id]
    records = read_table(descriptor.dataset)
    if descriptor.dataset in ("acs", "acs_v1"):
        variable = layer_id.removesuffix(":featured").removesuffix("_pct")
        records = records.loc[(records.indicator_id == variable) & (records.geography == "tract")]
    return records.set_index("geoid")[descriptor.field].reindex(frame.index)


def format_value(value, unit):
    if pd.isna(value):
        return "Unavailable"
    if unit == "%":
        return display(value, "share_pct")
    if unit == "ppm":
        return f"{value:.4f}"
    if unit in ("California statewide percentile", "µg/m³"):
        return f"{value:.2f}"
    if "USD" in unit:
        return f"${value:,.0f}"
    if unit in ("per 1,000 residents", "percentile"):
        return f"{value:,.2f}"
    if unit.startswith("years"):
        return f"{value:,.1f}"
    return display(value, "population")
