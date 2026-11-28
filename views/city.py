import streamlit as st

from src.explore import CITIES, city_image, city_query

THEME_DESCRIPTIONS = {
    "People": "Explore population, cultural diversity, and socioeconomic conditions.",
    "Environment": "Discover urban greenery, pollution, and environmental conditions.",
    "Opportunity": "Explore public resources, transportation, and employment.",
}

key = st.query_params.get("city", "sf")
city = CITIES.get(key)
if city is None or not city.themes:
    st.info("This city does not yet have an available Atlas.")
    st.page_link("views/explore.py", label="Return to Explore")
    st.stop()

st.html(f'<nav class="city-crumb" aria-label="Breadcrumb"><a href="./explore" target="_self">Explore</a>'
        f' / {city.name}</nav><div class="city-banner" style="--position:{city.banner_position}">'
        f'{city_image(city)}</div><header class="city-intro"><h1>{city.name}</h1>'
        f'<p>{city.state}, {city.country}</p></header>')
query = city_query(key, st.query_params.get("tract"), st.query_params.get("boundary"))
links = []
for theme in city.themes:
    path = theme.lower()
    links.append(f'<a href="./{path}?{query}" target="_self" class="city-theme-{path}" aria-label="{theme}" aria-describedby="{path}-summary">'
                 f'<strong>{theme}</strong><span aria-hidden="true">→</span>'
                 f'<small id="{path}-summary">{THEME_DESCRIPTIONS[theme]}</small></a>')
st.html('<nav class="city-themes" aria-label="Research themes">' + "".join(links) + '</nav>')
