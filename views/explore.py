from html import escape

import streamlit as st

from src.explore import CITIES, city_image
from src.ui import mast

mast("Explore", "Different cities. Different stories.", "Discover the geography of our communities.")
cards = []
credits = []
for key, city in CITIES.items():
    body = (f'<div class="city-space">{city_image(city)}</div><div class="city-copy">'
            f'<small>{city.state}, {city.country} · {city.availability}</small>'
            f'<h2>{city.name}</h2></div>')
    if city.themes:
        body = (f'<a href="./city?city={key}" target="_self" aria-label="Explore {city.name}">'
                f'{body}<span class="city-arrow" aria-hidden="true">→</span></a>')
    cards.append(f'<article class="city-card">{body}</article>')
    if city.photo:
        credits.append(f'<li>{city.name} · <a href="{escape(city.photo.rights_page)}">'
                       f'{escape(city.photo.credit)}</a> · {escape(city.photo.license)}</li>')
st.html('<section class="city-grid" aria-label="Cities">' + "".join(cards) + '</section>'
        '<details class="photo-notes"><summary>Photo credits</summary><ul>' + "".join(credits)
        + '</ul></details>')
