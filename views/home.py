import streamlit as st

from src.homepage import homepage

# All HTML and JavaScript originate in the repository.
st.html(homepage(), unsafe_allow_javascript=True)
