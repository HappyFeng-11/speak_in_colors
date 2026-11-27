import streamlit as st

from src.analysis import ROOT, SNAPSHOT
from src.catalog import MODULES, entries
from src.ui import dataset, mast

mast("Open data", "Sources & downloads", "Browse the research catalog and download the tract records used in the People atlas.")
module = st.radio("Research module", MODULES, horizontal=True)
for row in entries():
    if row["module"] != module:
        continue
    with st.expander(f"{row['dataset']} · {row['status']}"):
        st.write(row["description"])
        st.caption(f"{row['provider']} · {row['release']}")
        for field in ("coverage", "unit", "records", "method", "limitations", "license"):
            st.markdown(f"**{field.capitalize()}** — {row[field]}")
        url = row["source"]
        if "{" in url:
            st.code(url, language=None)
            st.link_button("OpenStreetMap attribution and license", "https://www.openstreetmap.org/copyright")
        elif url.startswith("https://"):
            st.link_button(f"Official source · {row['dataset']}", url)
if module == "People":
    if not SNAPSHOT.exists():
        st.markdown((ROOT / "docs/data.md").read_text())
    _, frame = dataset()
    a, b = st.columns(2)
    a.download_button("Download tract statistics · CSV", frame.to_csv(index=False), "sf-tract-statistics.csv", "text/csv")
    b.download_button("Download tract boundaries and counts · GeoJSON", SNAPSHOT.read_bytes(), "sf-tracts.geojson", "application/geo+json")
    st.markdown((ROOT / "docs/data.md").read_text())
