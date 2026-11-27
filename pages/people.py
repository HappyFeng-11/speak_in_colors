from shapely.geometry import Point, shape

import pandas as pd
import streamlit as st
from streamlit_folium import st_folium

from src.analysis import LAYERS, display
from src.ui import dataset, mast
from src.visualization import COLORS, demographic_map, distribution, nativity_chart

mast("People / San Francisco", "Demographic atlas", "Explore tract-level population estimates. Select a tract on the map or search by its Census geographic identifier.")
collection, frame = dataset()
a, b, c = st.columns([1.4, 1.4, 1])
layer = a.selectbox("Map layer", list(LAYERS), format_func=LAYERS.get)
if "map_selection" in st.session_state:
    st.session_state.tract = st.session_state.pop("map_selection")
selected = b.selectbox("Census tract", frame.index.tolist(), index=None,
                       placeholder="All tracts", key="tract")
opacity = c.slider("Layer opacity (%)", 10, 100, 80, step=5)
m, low, high = demographic_map(collection, frame, layer, selected, opacity / 100)


event = st_folium(m, use_container_width=True, height=485, key="people_map",
                  returned_objects=["last_clicked", "last_object_clicked"])
clicked = event.get("last_object_clicked") or event.get("last_clicked")
if clicked and clicked != st.session_state.get("last_point"):
    st.session_state.last_point = clicked
    point = Point(clicked["lng"], clicked["lat"])
    for tract in collection["features"]:
        if shape(tract["geometry"]).covers(point):
            geoid = tract["properties"]["geoid"]
            if geoid != selected:
                st.session_state.map_selection = geoid
                st.rerun()
            break
elif not clicked:
    st.session_state.last_point = None

st.html(f'<div style="display:flex;align-items:center;gap:10px;font-size:.85rem">{low}'
        f'<span style="display:inline-block;width:12em;height:.7em;background:linear-gradient(to right,{",".join(COLORS)})"></span>'
        f'{high} &nbsp; · &nbsp; Gray = unavailable</div>')
st.caption("U.S. Census Bureau · ACS 2019–2023 five-year estimates · San Francisco County")
if selected:
    st.subheader(f"Tract {selected[5:]}")
    for col, (key, label) in zip(st.columns(3), LAYERS.items()):
        col.metric(label, display(frame.at[selected, key], key))
    if pd.notna(frame.at[selected, "foreign_born"]) and pd.notna(frame.at[selected, "population"]):
        st.subheader("Nativity in the selected tract")
        st.plotly_chart(nativity_chart(frame.loc[selected]), use_container_width=True)
st.subheader("Distribution across tracts")
st.plotly_chart(distribution(frame, layer, selected), use_container_width=True)
st.page_link("pages/open_data.py", label="Data definitions and downloads →")
