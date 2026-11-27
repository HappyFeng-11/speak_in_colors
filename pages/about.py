import streamlit as st
from src.ui import mast

mast("About", "Speak In Colors", "Mapping Diversity. Revealing Disparities.")
st.write("Speak In Colors is an independent, open geospatial information platform exploring the relationships between people, environments, and opportunities. The organization was registered in 2025. Its initial study area is San Francisco, California.")
st.write("This application provides the maps, research methods, and data downloads for the project.")
st.link_button("Visit the official website ↗", "https://speakincolors.wordpress.com")
