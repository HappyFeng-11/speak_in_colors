import streamlit as st

from src.analysis import SNAPSHOT, load_data

MODULES = {
    "People": ("#6455a3", "Population, ethnicity, and migration across San Francisco census tracts."),
    "Environment": ("#39735e", "Urban heat, vegetation, and environmental exposure."),
    "Opportunity": ("#a66619", "Access to education, transportation, housing, and public services."),
}


@st.cache_data
def cached_data(modified):
    return load_data()


def dataset():
    if not SNAPSHOT.exists():
        st.warning("The verified Census snapshot is unavailable. See Open Data for acquisition instructions.")
        st.stop()
    return cached_data(SNAPSHOT.stat().st_mtime_ns)


def mast(section, title, description):
    st.html(f'<section class="mast"><div class="eyebrow">{section}</div><h1>{title}</h1><p>{description}</p></section>')


def planned(name, detail):
    color, summary = MODULES[name]
    mast("Research modules", name, summary)
    st.html(f'<section class="module" style="--accent:{color}"><h3>Under development</h3><p>{detail}</p></section>')
    st.page_link("pages/research.py", label="View research roadmap →")
