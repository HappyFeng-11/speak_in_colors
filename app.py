from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parent
st.set_page_config(page_title="Speak In Colors", page_icon="◉", layout="wide")
titles = ["Home", "People", "Environment", "Opportunity", "Research", "Open Data", "About"]
navigation = st.navigation([
    st.Page(f"pages/{title.lower().replace(' ', '_')}.py", title=title, default=title == "Home")
    for title in titles
], position="top")
st.html((ROOT / "assets/style.css").read_text())
st.html('<div class="wordmark"><i></i> Speak In Colors</div>')
navigation.run()
