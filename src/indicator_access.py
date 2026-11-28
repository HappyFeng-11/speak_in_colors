"""Resolve public map states and indicator extracts against the existing registries."""
import re
from urllib.parse import urlencode

import pandas as pd

from src.backend import DATA, DATASETS, HELD_DATASETS, available, metadata, read_table
from src.explore import CITIES
from src.layers import registry, values
from src.visualization import tract_name

RELEASE = (DATA / "PUBLIC_RELEASE").read_text().splitlines()[0]
BASE_FIELDS = {"population": ("population", "B03003_001E"), "hispanic_pct": ("hispanic", "B03003_003E"),
               "foreign_born_pct": ("foreign_born", "B05002_013E")}


def source_record(layer):
    ds = DATASETS[layer.dataset]
    raw = metadata(ds.manifest)
    return raw.get("datasets", {}).get(ds.filename, raw)


def observation_period(layer):
    info = source_record(layer)
    if layer.dataset == "baseline":
        return metadata("acs_indicators.json")["period"]
    if layer.dataset == "pollution":
        return info["indicators"][layer.field]["period"]
    if layer.dataset == "exposure":
        return info["definitions"][layer.field][2]
    dates = sorted(info.get("source_observation_dates", {}))
    if dates:
        return f"{dates[0]} to {dates[-1]}"
    period = info.get("period", info.get("release", "Period unavailable"))
    return ", ".join(sorted(period)) if isinstance(period, dict) else str(period)


def map_state(city, key, layer, selected=None):
    state = dict(city=city, indicator=key, boundary=DATASETS[layer.dataset].geography,
                 period=observation_period(layer), release=RELEASE)
    if selected:
        state["geoid"] = selected
    return state


def resolve(theme, query):
    city = CITIES.get(query.get("city", "sf"))
    if city is None or theme not in city.themes:
        raise ValueError("Atlas unavailable for this city.")
    layer = registry(theme, query.get("city", "sf")).get(query.get("indicator"))
    if layer is None or layer.dataset in HELD_DATASETS or layer.dataset not in available():
        raise ValueError("Indicator unavailable for this theme. Choose an available indicator.")
    expected = map_state(query.get("city", "sf"), query["indicator"], layer)
    for field in ("release", "period", "dataset"):
        valid = layer.dataset if field == "dataset" else expected[field]
        if field in query and query[field] != valid:
            raise ValueError(f"Requested {field} unavailable. Available {field}: {valid}.")
    return layer


def selection(query, layer, domain):
    selected = query.get("geoid", query.get("tract"))
    if query.get("boundary", DATASETS[layer.dataset].geography) != DATASETS[layer.dataset].geography:
        return None, "Boundary version changed. Select a tract on the new geography."
    if selected and DATASETS[layer.dataset].geography == DATASETS["workplaces"].geography:
        domain = set(domain).intersection(f["id"] for f in metadata("sf_tracts_2020.geojson")["features"])
    if selected is not None and selected not in domain:
        return None, "Tract unavailable on this boundary. Select another census tract."
    return selected, None


def dataset_link(theme, state, layer):
    return "./open_data?" + urlencode(dict(**state, theme=theme, dataset=layer.dataset))


def indicator_details(key, layer):
    info = source_record(layer)
    variable = key.removesuffix(":featured").removesuffix("_pct")
    acs = info.get("indicators", {}).get(variable, {})
    baseline = BASE_FIELDS.get(key)
    if baseline:
        variable = baseline[1]
    ratio = layer.unit == "%"
    numerator = acs.get("value_field") if ratio else None
    denominator = acs.get("denominator_field")
    if baseline and ratio:
        numerator, denominator = variable, "B03003_001E"
    if layer.field == "polygon_share_pct":
        numerator, denominator = "area_m2", "tract_polygon_m2"
    if layer.field == "per_1000_residents":
        numerator, denominator = "total", "population"
    table = acs.get("table") or (variable.split("_")[0] if baseline else None)
    method = info.get("method")
    if not method:
        method = "100 × numerator / denominator" if ratio else "Published ACS estimate" if acs or baseline else "Information unavailable"
    if acs or baseline:
        moe = "Published 90% MOE where available. For a share, the CSV estimate and MOE describe its numerator, in the underlying estimate unit."
    else:
        moe = "Information unavailable"
    return {"indicator_id": key, "name": layer.label, "definition": acs.get("label", layer.label),
            "universe": acs.get("universe", "Total population" if baseline else "Information unavailable"),
            "unit": layer.unit, "numerator": numerator, "denominator": denominator,
            "provider": info.get("provider", "U.S. Census Bureau" if baseline else layer.source),
            "source_table": table, "variable": variable if acs or baseline else layer.field,
            "period": observation_period(layer), "geographic_unit": "Census tract",
            "boundary": DATASETS[layer.dataset].geography, "dataset": layer.dataset, "release": RELEASE,
            "method": method, "estimate_unit": acs.get("unit", "people" if baseline else layer.unit),
            "moe": moe,
            "missing": "Blank point estimates are unavailable. Retain open-ended annotations separately.",
            "limitations": info.get("limitations", "ACS estimates have sampling uncertainty." if baseline else "Information unavailable"),
            "source": (info.get("tables", {}).get(table, {}).get("url") if acs else
                       info["inputs"][f"acsdt5y2023-{table.lower()}.dat"]["url"] if baseline else info.get("source")),
            "license": info.get("license", "U.S. government public domain" if baseline else "Information unavailable")}


def extract(city, key, layer, frame, selected=None):
    if layer.dataset in HELD_DATASETS or layer.dataset not in available():
        raise ValueError("Distribution unavailable.")
    if DATASETS[layer.dataset].city != city:
        raise ValueError("Dataset unavailable for this city.")
    rows = pd.DataFrame(index=frame.index)
    rows["geographic_name"] = [f"{tract_name(g)} — {CITIES[city].name}" for g in rows.index]
    if layer.dataset not in ("acs", "acs_v1"):
        rows["value"] = values(key, layer, frame)
    if layer.dataset in ("acs", "acs_v1"):
        records = read_table(layer.dataset)
        var = key.removesuffix(":featured").removesuffix("_pct")
        records = records.loc[records.indicator_id == var].set_index("geoid")
        rows["value"] = records[layer.field]
        for field in ("estimate", "moe", "estimate_annotation", "denominator"):
            rows[field] = records[field]
    elif layer.dataset == "baseline":
        raw, _ = BASE_FIELDS[key]
        rows["estimate"] = frame[raw]
        rows["moe"] = frame[raw + "_moe"]
        if layer.unit == "%":
            rows["denominator"] = frame.population
    elif layer.field in ("polygon_share_pct", "per_1000_residents"):
        base = read_table(layer.dataset).set_index("geoid")
        n, d = ("area_m2", "tract_polygon_m2") if layer.field == "polygon_share_pct" else ("total", "population")
        rows["numerator"], rows["denominator"] = base[n], base[d]
    if "moe" in rows:
        unit = indicator_details(key, layer)["estimate_unit"]
        rows = rows.assign(estimate_unit=unit, moe_unit=unit)
    rows = rows.assign(indicator_id=key, period=observation_period(layer),
                       boundary=DATASETS[layer.dataset].geography, unit=layer.unit, release=RELEASE)
    return rows.loc[[selected]] if selected else rows


def filename(city, key, layer, selected):
    parts = [city, key, observation_period(layer), DATASETS[layer.dataset].geography, selected or "all-tracts"]
    return "-".join(re.sub(r"[^A-Za-z0-9]+", "-", part).strip("-") for part in parts)
