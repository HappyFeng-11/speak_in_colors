"""Compact shared indicator definition, download and copy-link controls."""
from html import escape
import json
from urllib.parse import urlencode

import streamlit as st

from src.indicator_access import dataset_link, extract, filename, indicator_details


def ambiguous_link():
    fields = ("city", "theme", "dataset", "indicator", "period", "boundary", "release", "geoid", "tract")
    if any(len(st.query_params.get_all(field)) > 1 for field in fields):
        st.warning("Repeated map parameters. Open a link with one value per field.")
        return True
    return False


def share(theme, state):
    path = f"./{theme.lower()}?{urlencode(state)}"
    st.html(f'''<div class="map-share" data-path="{escape(path, quote=True)}">
<button type="button" style="cursor:pointer;background:transparent;color:inherit;border:1px solid #aaa;border-radius:5px;padding:.3em .7em">Copy map link</button>
<span role="status"></span><input aria-label="Copy this map URL" hidden readonly style="width:100%"></div>
<script>(()=>{{const el=document.querySelector('.map-share');if(!el)return;
el.querySelector('button').onclick=async()=>{{
const url=new URL(el.dataset.path,window.location.href);
if(url.hostname.endsWith('.streamlit.app'))url.pathname=url.pathname.replace(/^\\/~\\/\\+\\//,'/');
try{{await navigator.clipboard.writeText(url.href);el.querySelector('span').textContent=' Map link copied.'}}
catch{{const field=el.querySelector('input');field.value=url.href;field.hidden=false;field.select();el.querySelector('span').textContent=' Copy the link below.'}}
}}}})()</script>''', unsafe_allow_javascript=True)


def details(theme, state, layer, frame, *, library=False):
    key, city = state["indicator"], state["city"]
    info = indicator_details(key, layer)
    selected = state.get("geoid")
    with st.expander("About this indicator", expanded=library):
        st.markdown(f"**{layer.label}**")
        st.caption(f"{info['unit']} · {info['period']} · {info['provider']}")
        st.write(f"Statistical universe: {info['universe']}.")
        with st.popover("View definition and methodology"):
            st.write(info["definition"])
            for field in ("indicator_id", "source_table", "variable", "numerator", "denominator",
                          "estimate_unit", "method", "moe", "missing", "boundary", "limitations", "release"):
                value = info[field]
                st.caption(f"{field.replace('_', ' ').capitalize()}: {value if value is not None else 'Not applicable'}")
            if isinstance(info["source"], str) and info["source"].startswith("https://"):
                st.link_button("Official source", info["source"])
        if not library:
            st.html(f'<a href="{escape(dataset_link(theme, state, layer))}" target="_self">View dataset and passport →</a>')
        data = extract(city, key, layer, frame)
        for area in ([selected, None] if selected else [None]):
            label = "selected tract" if area else "all available tracts"
            st.download_button(f"Download {label} · CSV", (data.loc[[area]] if area else data).to_csv(),
                               filename(city, key, layer, area) + ".csv", "text/csv", on_click="ignore")
        st.download_button("Download indicator metadata", json.dumps(info, indent=2),
                           filename(city, key, layer, None) + "-metadata.json", "application/json", on_click="ignore")
