import json
import streamlit as st

from src.acs_release import MANIFEST as ACS_METADATA, OUTPUT as ACS_OUTPUT
from src.analysis import ROOT, SNAPSHOT
from src.backend import PACKAGES, PUBLIC_RELEASE, available, indicator_export, metadata, package_revision, passport, read_table, research_package
from src.editorial import library_figure
from src.layers import registry
from src.indicator_access import map_state, resolve, selection
from src.indicator_ui import ambiguous_link, details
from src.catalog import MODULES, entries
from src.local_release import MANIFEST as LOCAL_METADATA
from src.ui import dataset, mast

mast("Open Data", "Data for discovery.", "Find the geography, definitions and source files behind the San Francisco Atlas.")
if ambiguous_link():
    st.page_link("views/open_data.py", label="Browse the full data library")
    st.stop()
linked = st.query_params.to_dict()
if any(field in linked for field in ("dataset", "indicator", "theme", "period", "boundary", "release", "geoid")):
    theme = linked.get("theme")
    try:
        layer = resolve(theme, linked)
        _, linked_frame = dataset()
        selected, notice = selection(linked, layer, linked_frame.index)
        if notice:
            raise ValueError(notice)
    except ValueError as error:
        st.warning(str(error))
    else:
        state = map_state(linked.get("city", "sf"), linked["indicator"], layer, selected)
        ds = available()[layer.dataset]
        st.subheader(ds.title)
        st.caption(f"{theme} · {state['period']} · {ds.geography}")
        details(theme, state, layer, linked_frame, library=True)
        data_passport = passport(layer.dataset)
        with st.expander("Read the data passport"):
            st.json(data_passport, expanded=False)
        st.download_button("Download data passport", json.dumps(data_passport, indent=2),
                           layer.dataset + "-passport.json", "application/json", on_click="ignore")
    st.html('<a href="./open_data" target="_self">Browse the full data library →</a>')
else:
    st.html(library_figure())
    publications = available()
    manifests = [metadata(publications[key].manifest) for key in ("acs", "acs_v1") if key in publications]
    tables = set().union(*(m["tables"] for m in manifests))
    indicators = set().union(*(m["indicators"] for m in manifests))
    package_count = sum(all(k in publications for k in keys) for keys in PACKAGES.values())
    st.html('<div class="library-counts">' + "".join(
        f'<span><strong>{count}</strong> {label}</span>' for count, label in [
            (len(tables), "ACS tables"), (len(indicators), "ACS indicator series"), (package_count, "research packages")])
            + '</div>')
    module = st.radio("Research module", MODULES, horizontal=True)
    st.subheader("Source catalog", anchor="source-catalog")
    term = st.text_input("Search datasets, indicators, and variables")

    source_matches = [row for row in entries() if row["module"] == module and term.casefold() in " ".join(row.values()).casefold()]
    query = term.strip()
    if query:
        matches = [dict(indicator=key, label=info.label, category=info.category, unit=info.unit, source=info.source)
                   for key, info in registry(module).items()
                   if query.casefold() in f"{key} {info.label} {info.category} {info.unit} {info.source}".casefold()]
        if matches:
            st.dataframe(matches, hide_index=True)
        elif not source_matches:
            st.info("No matching sources or indicators. Try a table ID, category, year or shorter term.")

    for row in source_matches:
        with st.expander(f"{row['dataset']} · {row['status']}"):
            st.write(row["description"])
            st.caption(f"{row['provider']} · {row['release']}")
            for field in ("coverage", "unit", "format", "records", "method", "limitations", "license"):
                st.markdown(f"**{field.capitalize()}** — {row[field]}")
            url = row["source"]
            if "{" in url:
                st.code(url, language=None)
                st.link_button("OpenStreetMap attribution and license", "https://www.openstreetmap.org/copyright")
            elif url.startswith("https://"):
                st.link_button(f"Official source · {row['dataset']}", url)

    st.subheader("Downloads")
    if module == "People" and "baseline" not in publications:
        st.warning("The baseline map snapshot is unavailable. Other verified releases are listed below.")
    if module == "People" and "baseline" in publications:
        _, frame = dataset()
        a, b = st.columns(2)
        a.download_button("Download tract statistics · CSV", frame.to_csv(index=False), "sf-tract-statistics.csv", "text/csv")
        b.download_button("Download tract boundaries and counts · GeoJSON", SNAPSHOT.read_bytes(), "sf-tracts.geojson", "application/geo+json")
        with st.popover("Baseline data definitions"):
            st.markdown((ROOT / "docs/data.md").read_text())

    downloads = {
        "People": (("Supplemental ACS indicators", ACS_OUTPUT), ("ACS data dictionary and provenance", ACS_METADATA)),
        "Environment": (("CalEnviroScreen pollution percentiles", ROOT / "data/sf_pollution.csv"),
                        ("Street tree inventory counts by tract", ROOT / "data/sf_trees_by_tract.csv"),
                        ("Local data dictionary and provenance", LOCAL_METADATA)),
        "Opportunity": (("City facility locations", ROOT / "data/sf_facilities.csv"),
                        ("City facility inventory counts by tract", ROOT / "data/sf_facilities_by_tract.csv"),
                        ("Local data dictionary and provenance", LOCAL_METADATA)),
    }
    if PUBLIC_RELEASE and module == "Environment":
        st.caption("CalEnviroScreen files are available from the official provider. This edition omits their tract values.")
        st.link_button("CalEnviroScreen 5.0 at California Open Data", "https://publish.data.ca.gov/dataset/calenviroscreen-5-0")
    verified_files = {name for entry in publications.values() for name in (entry.filename, entry.manifest, *entry.files)}
    for label, path in downloads[module]:
        if PUBLIC_RELEASE and path.name == "sf_pollution.csv":
            continue
        if path.name in verified_files:
            st.container().download_button(label, path.read_bytes(), path.name,
                               "text/csv" if path.suffix == ".csv" else "application/json")


    st.subheader("Research library")
    options = [key for key, ds in publications.items() if ds.theme == module]
    if not options:
        st.info("No verified downloads are available for this theme.")
        st.stop()
    chosen = st.selectbox("Dataset", options, format_func=lambda key: publications[key].title)
    ds = publications[chosen]
    record = passport(chosen)
    with st.popover("Read the data passport"):
        st.write(ds.title)
        provenance = record["provenance"]
        for key in ("period", "release", "geography", "method", "limitations", "annotation_policy"):
            if isinstance(provenance.get(key), str):
                st.markdown(f"**{key.replace('_', ' ').capitalize()}** — {provenance[key]}")
        license_info = record["license"]
        st.caption(license_info.get("name") if isinstance(license_info, dict) else license_info)
        st.caption(f"Local file checksum: {record['quality']} · Scientific review pending")
    st.caption(ds.geography)
    st.download_button("Download dataset", (ROOT / "data" / ds.filename).read_bytes(), ds.filename)
    st.download_button("Download data passport", json.dumps(record, indent=2),
                       chosen + "-passport.json", "application/json")
    if chosen == "historical":
        releases = metadata(ds.manifest)["releases"]
        year = st.selectbox("ACS ending year", sorted(releases), index=len(releases) - 1)
        period = releases[year]["period"]
        st.caption(f"San Francisco County · ACS {period}. Adjacent five-year samples overlap. "
                   "Income uses each release’s dollar year.")
        history = read_table(chosen)
        county = history.loc[(history.geoid == "06075") & (history.end_year == int(year))]
        st.dataframe(county[["indicator_id", "estimate", "moe", "unit"]], hide_index=True)
        boundary = f"sf_tracts_{year}.geojson"
        st.download_button("Download selected year's tract boundaries", (ROOT / "data" / boundary).read_bytes(),
                           boundary, "application/geo+json")
    st.subheader("Research packages")
    package = st.selectbox("Research package", list(PACKAGES))
    package_uses = {
        "Demographic diversity": "Explore population, language and nativity across San Francisco census tracts.",
        "Socioeconomic conditions": "Study income, housing and employment within each ACS observation period.",
        "Urban environment": "Examine mapped tree inventories, historical canopy and park property areas.",
        "Public resources": "Compare facility, stop and workplace records using each source’s documented geography.",
        "Spatial equity reference": "Explore descriptive relationships among population, tree inventories and municipal facilities.",
    }
    st.write(package_uses[package])
    st.caption("San Francisco County · Includes " + ", ".join(publications[k].title for k in PACKAGES[package] if k in publications))
    for key in PACKAGES[package]:
        if key not in publications:
            continue
        member = publications[key]
        manifest = metadata(member.manifest)
        detail = manifest.get("datasets", {}).get(member.filename, manifest)
        dates = sorted(detail.get("source_observation_dates", {}))
        period = detail.get("period") or detail.get("release")
        if isinstance(period, dict):
            dates = sorted(period)
            period = None
        if not period and dates:
            period = f"{dates[0][:10]} to {dates[-1][:10]}"
        if key == "historical":
            period = ", ".join(v["period"] for v in detail["releases"].values())
        st.caption(f"{member.title} · {period or 'Periods vary by indicator; see source definitions'} · "
                   f"{member.filename.split('.')[-1].upper()}")
    st.caption("Each ZIP includes source manifests and passports. Read each dataset’s period and boundary version before joining.")
    revision = package_revision(package)
    if st.session_state.get("prepared_package", (None,))[0] != revision:
        st.session_state.pop("prepared_package", None)
    if st.button("Prepare research package"):
        try:
            st.session_state.prepared_package = (revision, research_package(package))
        except (OSError, ValueError, KeyError):
            st.session_state.pop("prepared_package", None)
            st.warning("This package is unavailable. Try an individual verified dataset.")
    if "prepared_package" in st.session_state:
        st.download_button("Download research ZIP", st.session_state.prepared_package[1],
                           package.lower().replace(" ", "-") + ".zip", "application/zip", on_click="ignore")


    if chosen in ("acs", "acs_v1"):
        definitions = metadata(ds.manifest)["indicators"]
        variables = st.multiselect("Select ACS variables to export", list(definitions),
                                   format_func=lambda key: f"{definitions[key]['category']} · {definitions[key]['label']} · {key}")
        if variables:
            st.download_button("Download selected estimates and definitions",
                               indicator_export(chosen, variables).to_csv(index=False), "selected-acs.csv", "text/csv")


