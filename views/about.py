import streamlit as st
from src.explore import CITIES, city_image

city = CITIES["sf"]
st.html('<header class="editor-spread about-spread"><div><small>An Open Geospatial Research Initiative by Speak In Colors.</small>'
        '<h1>Mapping Diversity.<br><em>Revealing Disparities.</em></h1></div>'
        '<figure>' + city_image(city) + '<figcaption>Golden Gate Bridge · '
        f'<a href="{city.photo.rights_page}">{city.photo.credit}</a> · {city.photo.license}'
        '</figcaption></figure></header>')
st.html('''<section class="about-sections"><article><h2>Our story</h2>
<p>A UC Berkeley CYPLAN 101 group project began with a familiar task: find data for a map.
Comparing sources meant cleaning files, tracing dates and matching boundaries.
Speak In Colors grew out of that work.</p></article>
<article><h2>Our mission</h2><p>Speak In Colors, a public-interest organization founded by Lanjun Feng, develops this initiative to make urban geospatial data easier to find, inspect and reuse.
Each map leads back to its definitions, sources and limitations.</p></article>
<article><h2>Our research focus</h2><p>Explore racial and ethnic diversity, urban environments
and public resources in San Francisco, with attention to communities of color and the full population
as a reference for spatial equity research.</p></article></section>''')
st.subheader("Our approach")
st.write("Follow a mapped estimate back to its source, inspect its geographic boundary and download "
         "the observations with a data passport. The Research page shows how a change in weighting affects a result.")
st.page_link("views/research.py", label="Explore the research methods →")
st.page_link("views/open_data.py", label="Browse the data library →")
st.subheader("Founder & Project Lead")
st.markdown("**Lanjun Feng**  \nFounder of Speak In Colors · Project Lead & Developer  \n"
            "Undergraduate Student in Geography, University of California, Berkeley")
st.link_button("Organization Website", "https://speakincolors.wordpress.com/")
st.subheader("Project status", anchor="project-status")
st.write("This research initiative currently covers San Francisco County. "
         "Python and pandas prepare the tables. Shapely and PyProj handle geometry, Folium renders maps, "
         "and Plotly draws charts in the Streamlit website. AI assisted with implementation and testing. "
         "Automated checks and source documentation accompany the data. Scientific review remains pending.")
