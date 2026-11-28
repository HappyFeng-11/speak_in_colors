"""Registry and guarded analysis for the San Francisco research releases."""
from dataclasses import dataclass
from functools import lru_cache
from math import isfinite
import io
import json
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

import pandas as pd

from src.acquire import ROOT, digest


DATA = ROOT / "data"
PUBLIC_RELEASE = (DATA / "PUBLIC_RELEASE").is_file()
HELD_DATASETS = {"pollution", "exposure"}
GEOMETRY = "GENZ2023 cartographic tract polygons"


@dataclass(frozen=True)
class Dataset:
    title: str
    theme: str
    filename: str
    manifest: str
    geography: str
    files: tuple[str, ...] = ()
    city: str = "sf"


DATASETS = {
    "baseline": Dataset("Original People Atlas", "People", "tracts.geojson", "provenance.json", GEOMETRY),
    "acs": Dataset("ACS indicator supplement", "People", "acs_indicators.csv", "acs_indicators.json", GEOMETRY),
    "acs_v1": Dataset("ACS extended indicators", "People", "acs_extended.csv", "acs_extended.json", GEOMETRY),
    "historical": Dataset("Historical Census releases", "People", "acs_history.csv", "acs_history.json",
                          "Native tract vintage per release",
                          ("sf_tracts_2022.geojson", "sf_tracts_2023.geojson", "sf_tracts_2024.geojson")),
    "trees": Dataset("Street tree inventory", "Environment", "sf_trees_by_tract.csv",
                     "local_indicators.json", GEOMETRY),
    "pollution": Dataset("CalEnviroScreen 5.0", "Environment", "sf_pollution.csv", "local_indicators.json",
                         "2020 decennial census tracts"),
    "exposure": Dataset("Pollution concentrations and hazard percentiles", "Environment", "sf_exposure.csv",
                        "sf_exposure.json", "2020 decennial census tracts", ("sf_tracts_2020.geojson",)),
    "land": Dataset("Recreation and Parks properties", "Environment", "sf_land.csv", "sf_land.json", GEOMETRY),
    "canopy": Dataset("Historic mapped tree canopy", "Environment", "sf_canopy.csv", "sf_canopy.json", GEOMETRY),
    "facilities": Dataset("City facilities", "Opportunity", "sf_facilities_by_tract.csv",
                          "local_indicators.json", GEOMETRY, ("sf_facilities.csv",)),
    "facility_types": Dataset("City facilities by jurisdiction", "Opportunity", "sf_facility_types.csv",
                              "sf_facility_types.json", GEOMETRY),
    "workplaces": Dataset("LODES workplace jobs", "Opportunity", "sf_workplaces.csv", "sf_workplaces.json",
                          "2020 decennial census tracts", ("sf_tracts_2020.geojson",)),
    "transit": Dataset("Scheduled Muni stops", "Opportunity", "sf_transit.csv", "sf_transit.json", GEOMETRY,
                       ("sf_transit_stops.csv",)),
}
PACKAGES = {
    "Demographic diversity": ("baseline", "acs", "acs_v1"),
    "Socioeconomic conditions": ("acs", "acs_v1", "historical"),
    "Urban environment": ("trees", "pollution", "exposure", "land", "canopy"),
    "Public resources": ("facilities", "facility_types", "transit", "workplaces"),
    "Spatial equity reference": ("baseline", "acs", "trees", "facilities"),
}


if PUBLIC_RELEASE:
    PACKAGES["Urban environment"] = ("trees", "land", "canopy")


@lru_cache(maxsize=32)
def _metadata(path, modified):
    return json.loads(path.read_text())


def metadata(filename):
    path = DATA / filename
    return _metadata(path, file_revision(path))


@lru_cache(maxsize=64)
def _file_digest(path, revision):
    return digest(path)


def file_revision(path):
    stat = path.stat()
    return stat.st_mtime_ns, stat.st_ctime_ns, stat.st_size


def _matches_publication(ds, raw):
    hashes = raw.get("output_sha256")
    if isinstance(hashes, str):
        hashes = {ds.filename: hashes}
    if not isinstance(hashes, dict):
        return False
    for name in (ds.filename, *ds.files):
        if name == "sf_tracts_2020.geojson":
            expected = metadata("native_boundary.json")["output_sha256"][name]
        else:
            expected = hashes.get(name)
        path = DATA / name
        if not expected or _file_digest(path, file_revision(path)) != expected:
            return False
    return True


def available():
    verified = {}
    for key, ds in DATASETS.items():
        if PUBLIC_RELEASE and key in HELD_DATASETS:
            continue
        try:
            raw = metadata(ds.manifest)
            if isinstance(raw, dict) and _matches_publication(ds, raw):
                verified[key] = ds
        except (OSError, ValueError, KeyError, TypeError):
            continue
    return verified


def passport(key):
    if PUBLIC_RELEASE and key in HELD_DATASETS:
        raise KeyError(key)
    ds = DATASETS[key]
    raw = metadata(ds.manifest)
    descriptor = raw.get("datasets", {}).get(ds.filename, raw)
    sha = raw.get("output_sha256")
    sha = sha.get(ds.filename) if isinstance(sha, dict) else sha
    checked = _matches_publication(ds, raw)
    license_info = descriptor.get("license")
    if not license_info and key == "baseline":
        license_info = "U.S. Census Bureau, U.S. government public domain"
    return {"license": license_info, "validation_scope": "Checksums of the local publication files",
            "id": key, "title": ds.title, "theme": ds.theme, "geometry": ds.geography,
            "publication": ds.filename, "output_sha256": sha,
            "quality": "PASS" if checked else "FAIL", "research_review": "PENDING HUMAN REVIEW",
            "provenance": descriptor}


@lru_cache(maxsize=32)
def _csv(path, modified):
    return pd.read_csv(path, dtype={"geoid": str, "estimate_annotation": "string"})


def read_table(key):
    dataset = available()[key]
    path = DATA / dataset.filename
    if path.suffix != ".csv":
        raise ValueError("Use the original Atlas reader for GeoJSON.")
    return _csv(path, file_revision(path)).copy()


def compatibility(left, right):
    a, b = available()[left], available()[right]
    if left == "historical" or right == "historical" or a.geography != b.geography:
        return "FAIL", "Geographic definitions require explicit alignment before joining."
    if left != right and not {left, right} <= {"baseline", "acs", "acs_v1"}:
        return "WARNING", "Same mapped tract geometry, different observation periods and universes."
    return "PASS", "Geography check passed. Indicator universes, units and observation periods require separate verification."


def harmonize(left, right, left_values, right_values, *, acknowledge_warning=False):
    """Join two caller-selected tract series while retaining missing values."""
    level, reason = compatibility(left, right)
    if level == "FAIL" or (level == "WARNING" and not acknowledge_warning):
        raise ValueError(reason)
    dataset = DATASETS[left]
    boundary = "tracts.geojson" if dataset.geography == GEOMETRY else "sf_tracts_2020.geojson"
    domain = {f["id"] for f in metadata(boundary)["features"]}
    for series in (left_values, right_values):
        if not series.index.is_unique or not all(
                isinstance(g, str) and len(g) == 11 and g.startswith("06075") and g.isdecimal()
                for g in series.index):
            raise ValueError("Inputs require unique San Francisco tract GEOIDs.")
        if not domain.issuperset(series.index):
            raise ValueError("GEOID outside the declared native tract geometry.")
    return pd.concat([left_values.rename("left"), right_values.rename("right")], axis=1, join="outer")


def describe(series, *, additive=False):
    valid = series.dropna()
    return {"observed": len(valid), "missing": int(series.isna().sum()),
            "sum": float(valid.sum()) if additive and len(valid) else None,
            "mean": float(valid.mean()) if len(valid) else None,
            "median": float(valid.median()) if len(valid) else None,
            "quartiles": [float(v) for v in valid.quantile([.25, .5, .75])] if len(valid) else []}


def compare_share_methods(numerator, denominator):
    """Compare a resident-weighted share with the mean of tract shares."""
    if not numerator.index.is_unique or not denominator.index.is_unique:
        raise ValueError("Each tract must occur once per measure.")
    frame = pd.concat([numerator.rename("n"), denominator.rename("d")], axis=1).dropna()
    if not all(map(isfinite, frame.n)) or not all(map(isfinite, frame.d)):
        raise ValueError("Population counts must be finite.")
    if ((frame.n < 0) | (frame.d < 0) | (frame.n > frame.d)).any():
        raise ValueError("Invalid numerator or denominator.")
    valid = frame.loc[frame.d > 0]
    return {"valid_tracts": len(valid), "resident_weighted_pct": (
                100 * valid.n.sum() / valid.d.sum() if len(valid) else None),
            "mean_tract_pct": (100 * (valid.n / valid.d).mean() if len(valid) else None),
            "excluded_tracts": len(numerator.index.union(denominator.index)) - len(valid)}


def paired_statistics(frame):
    pairs = frame[["left", "right"]].dropna()
    coefficient = pairs["left"].corr(pairs["right"]) if len(pairs) > 1 and (
        pairs["left"].nunique() > 1 and pairs["right"].nunique() > 1) else None
    return {"paired_tracts": len(pairs), "excluded_tracts": len(frame) - len(pairs),
            "pearson_r": coefficient}


def package_revision(name):
    """Identify all publication inputs to a prepared session download."""
    files = set()
    for key in PACKAGES[name]:
        ds = DATASETS[key]
        files.update((ds.filename, ds.manifest, *ds.files))
    if "sf_tracts_2020.geojson" in files:
        files.add("native_boundary.json")
    revision = []
    for filename in sorted(files):
        try:
            stat = (DATA / filename).stat()
            revision.append((filename, stat.st_size, stat.st_mtime_ns, stat.st_ctime_ns))
        except FileNotFoundError:
            revision.append((filename, None, None))
    return name, tuple(revision)


def research_package(name):
    files = {}
    for key in PACKAGES[name]:
        if key not in available():
            raise ValueError(f"Required dataset unavailable: {key}")
        ds = DATASETS[key]
        manifest = passport(key)
        if manifest["quality"] != "PASS":
            raise ValueError(f"Invalid source publication for {ds.title}.")
        for filename in (ds.filename, *ds.files, ds.manifest):
            files[filename] = (DATA / filename).read_bytes()
        if "sf_tracts_2020.geojson" in ds.files:
            files["native_boundary.json"] = (DATA / "native_boundary.json").read_bytes()
        files[f"passport-{key}.json"] = json.dumps(manifest, ensure_ascii=False, indent=2).encode()
    files["README.txt"] = (
        f"{name}\nSan Francisco County. The package retains separate source datasets and their native "
        "periods and universes. Read the passports before joining. GEOIDs are text. Blank cells denote "
        "unavailable point values. Check estimate_annotation for open-ended medians. Research interpretation is pending owner review.\n"
    ).encode()
    output = io.BytesIO()
    with ZipFile(output, "w", ZIP_DEFLATED) as archive:
        for filename, payload in sorted(files.items()):
            archive.writestr(ZipInfo(filename), payload, compress_type=ZIP_DEFLATED)
    return output.getvalue()



def indicator_export(dataset_id, identifiers):
    """Export selected ACS series with definitions and period on every row."""
    if dataset_id not in ("acs", "acs_v1") or not identifiers:
        raise ValueError("Select at least one published ACS series.")
    ds = DATASETS[dataset_id]
    descriptor = metadata(ds.manifest)
    definitions = descriptor["indicators"]
    if set(identifiers) - definitions.keys():
        raise ValueError("Unknown ACS variable in selection.")
    source = read_table(dataset_id)
    rows = source.loc[source.indicator_id.isin(identifiers)].copy()
    rows["period"] = descriptor["period"]
    for field in ("label", "universe", "unit", "denominator_field", "moe_field"):
        rows[field] = rows.indicator_id.map({key: definitions[key][field] for key in identifiers})
    rows["missing_note"] = "Blank point estimate: see estimate_annotation and source codes for open intervals or exclusions."
    return rows
