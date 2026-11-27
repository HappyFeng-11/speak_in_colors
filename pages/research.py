import streamlit as st
from src.ui import mast

mast("Research", "Methods & roadmap", "The first study examines how population and demographic composition vary across census tracts in San Francisco County.")
st.subheader("How to read the atlas")
st.write("Each polygon represents a census tract. The People map joins survey estimates to tract boundaries using the 11-digit Census GEOID. Darker shading indicates a larger value for the selected measure. Each layer uses its own scale.")
st.write("The histogram gives each tract equal weight and omits unavailable values. Select a tract to locate its estimate within the distribution. Tracts differ in population and area, so a population count and a population share answer different questions.")
st.page_link("pages/open_data.py", label="Review sources and limitations →")
st.subheader("Development roadmap")
st.table({"Release":["1.0","1.1","1.2","2.0","3.0"],
          "Research focus":["People · Demographic mapping","Environment · Vegetation and surface temperature",
                            "Opportunity · Network accessibility","Integrated spatial analysis and GeoAI","LiDAR and 3D urban environments"]})
