from pathlib import Path

import streamlit as st

from src.explore import primary_nav

ROOT = Path(__file__).resolve().parent
st.set_page_config(page_title="Speak In Colors", page_icon="◉", layout="wide")
titles = ["Home", "Explore", "City", "People", "Environment", "Opportunity", "Research", "Open Data", "About"]
navigation = st.navigation([
    st.Page(f"views/{title.lower().replace(' ', '_')}.py", title=title, default=title == "Home")
    for title in titles
], position="hidden")
st.html((ROOT / "assets/style.css").read_text())
if navigation.url_path:
    active = "explore" if navigation.url_path in ("city", "people", "environment", "opportunity") else navigation.url_path
    st.html('<div class="home-nav site-nav"><a class="home-brand" href="./" target="_self">Speak In Colors</a>'
            + primary_nav(active) + "</div>")
try:
    navigation.run()
except (OSError, ValueError, KeyError):
    import logging
    logging.getLogger(__name__).exception("Unable to load website resource")
    st.error("This resource could not be loaded. Refresh the page or choose another dataset.")
st.html("""<footer class="sic-footer editorial-footer"><div class="footer-head">
<div><a class="footer-brand" href="./" target="_self"><i aria-hidden="true"></i>Speak In Colors</a>
<p>Mapping Diversity. Revealing Disparities.</p></div>
<nav aria-label="Footer"><a href="./explore" target="_self">Explore</a>
<a href="./research" target="_self">Research</a><a href="./open_data" target="_self">Open Data</a>
<a href="./about" target="_self">About</a></nav></div>
<div class="footer-meta"><span><a href="./about#project-status" target="_self">Website V1.1.1</a> · Founded and led by Lanjun Feng · <a href="https://github.com/HappyFeng-11/speak_in_colors/tree/v1.1.1">Source Code · AGPL-3.0</a></span>
<span>U.S. Census Bureau · DataSF · California OEHHA ·
<a href="./open_data#source-catalog" target="_self">Data sources and credits</a></span></div></footer>""")
