import streamlit as st
from src.analysis import SNAPSHOT
from src.atlas import atlas
from src.ui import MODULES, dataset

left, right = st.columns([1.05, 1], vertical_alignment="center", gap="large")
with left:
    st.html('<section class="hero"><div class="eyebrow">San Francisco · Geospatial research</div>'
            '<h1>Every community has a story. <em>Data helps us see it.</em></h1>'
            '<p>Explore how people, environments, and opportunities vary across San Francisco through public data and interactive maps.</p></section>')
    st.page_link("pages/people.py", label="Explore the demographic map →")
with right:
    if SNAPSHOT.exists():
        st.html(atlas(dataset()[0]))
    else:
        st.info("The study-area map will appear when the Census boundary snapshot is available.")
st.subheader("Research modules")
for column, (name, (color, description)) in zip(st.columns(3, gap="large"), MODULES.items()):
    with column:
        st.html(f'<section class="module" style="--accent:{color}"><h3>{name}</h3><p>{description}</p></section>')
        st.page_link(f"pages/{name.lower()}.py", label="Explore People →" if name == "People" else f"{name} · Under development")
