"""Shared vertical Atlas for registered People, Environment and Opportunity layers."""
from html import escape

import pandas as pd
import plotly.graph_objects as go
import streamlit as st
import streamlit_folium
from shapely.geometry import Point, shape

from src.indicator_access import dataset_link, map_state, observation_period, resolve, selection as restore_selection
from src.indicator_ui import ambiguous_link, details, share
from src.atlas_theme import SELECTION
from src.comparison import county_share
from src.acs_release import COUNTY
from src.backend import DATASETS, compare_share_methods, describe, metadata, read_table
from src.layers import format_value, registry, values
from src.analysis import LAYERS, display
from src.explore import CITIES, SUMMARIES, city_query, theme_links
from src.ui import dataset
from src.visualization import COLORS, demographic_map, distribution, nativity_chart, tract_name

PALETTES = {
    "People": COLORS,
    "Environment": ["#e7f2e8", "#a9cfb0", "#609977", "#39735e", "#214c3a"],
    "Opportunity": ["#f8edd9", "#e6c08b", "#ca9551", "#a66619", "#75430e"],
}


def short_name(geoid):
    return tract_name(geoid).replace("Census Tract", "CT")


def controls(frame, options, people):
    row = st.container(key="atlas_controls")
    if people:
        category_col, layers, tracts, appearance = row.columns([1, 1.4, 1.35, .85])
        categories = list(dict.fromkeys(layer.category for layer in options.values()))
        category = category_col.selectbox("Category", categories, key="atlas_category")
        options = {k: v for k, v in options.items() if v.category == category}
    else:
        layers, tracts, appearance = row.columns([1.5, 1.35, .85])
    labels = {key: desc.label for key, desc in options.items()}
    layer = layers.selectbox("Indicator", list(labels), format_func=labels.get, key="atlas_indicator")
    if "map_selection" in st.session_state:
        st.session_state.tract = st.session_state.pop("map_selection")
    st.html('<style>[role="option"] {white-space:pre-line} [role="option"] span {white-space:inherit;overflow:visible}</style>')
    selected = tracts.selectbox("Census tract", frame.index.tolist(), index=None,
                              format_func=lambda g: f"{short_name(g)} · SF\n{g}",
                              placeholder="Search tract number or GEOID", key="tract")
    opacity = appearance.slider("Layer opacity (%)", 10, 100, 80, step=5)
    tracts.caption("CT = Census Tract · SF = San Francisco")
    if selected:
        st.html(f"""<style>
        .st-key-tract [role="group"]:has(input[aria-expanded="false"]) {{position:relative}}
        .st-key-tract input[aria-expanded="false"] {{color:transparent}}
        .st-key-tract [role="group"]:has(input[aria-expanded="false"])::before {{
            content:"{short_name(selected)} · SF";position:absolute;left:.75rem;
            pointer-events:none;font-size:1rem;color:#302a38;
        }}
        </style>""")
    return layer, selected, opacity, labels


def supplemental_profile(geoid, layer, descriptor):
    variable = layer.removesuffix(":featured").removesuffix("_pct")
    indicators = read_table(descriptor.dataset)
    rows = indicators[indicators.indicator_id == variable].set_index("geoid")
    tract, county = rows.loc[geoid], rows.loc[COUNTY]
    info = metadata(DATASETS[descriptor.dataset].manifest)["indicators"][variable]
    st.markdown(f"**{descriptor.label}**")
    def value_label(row):
        if descriptor.field == "estimate" and pd.notna(row.estimate_annotation):
            return row.estimate_annotation
        return format_value(row[descriptor.field], descriptor.unit)

    st.caption(f"Selected Census Tract {value_label(tract)} · San Francisco County {value_label(county)}")
    st.caption(f"Universe: {info['universe']} · {variable}")
    if descriptor.field == "share_pct" and pd.notna(tract.denominator):
        numerator = format_value(tract.estimate, info["unit"])
        st.caption(f"Tract numerator {numerator} of {tract.denominator:,.0f} {info['unit']}.")
    if pd.notna(tract.moe):
        st.caption(f"Published 90% margin of error for the estimate "
                   f"±{format_value(tract.moe, info['unit'])} ({info['unit']}).")


def interactive_map(collection, frame, layer, selected, opacity, labels, colors, descriptor, selection):
    def formatter(value, _):
        return format_value(value, descriptor.unit)

    m, low, high = demographic_map(collection, frame, layer, selected, opacity / 100,
                                   labels=labels, formatter=formatter, colors=colors, selection=selection)

    with st.container(key="atlas_map"):
        event = streamlit_folium.st_folium(m, use_container_width=True, height=520, key="people_map", center=m.location if selected else None,
                                           returned_objects=["last_clicked", "last_object_clicked"])
        if selected:
            value = frame.at[selected, "estimate_annotation"] if "estimate_annotation" in frame else None
            if pd.isna(value):
                value = formatter(frame.at[selected, layer], layer)
            unit = "" if value == "Unavailable" or descriptor.unit == "%" else f" ({descriptor.unit})"
            st.html(f"""<style>
            .st-key-atlas_map {{position:relative}}
            .st-key-atlas_map [data-testid="stElementContainer"]:has(.atlas-popup) {{
            position:absolute;right:12px;top:12px;width:max-content;max-width:75%;z-index:2}}
            .atlas-popup {{background:#fffdf7;border:1px solid #d9d3c8;border-radius:9px;
            padding:8px 12px;font-size:.83rem;box-shadow:0 2px 8px #33221118}}
            </style><aside class="atlas-popup"><strong>{short_name(selected)} · San Francisco</strong>
            <br>{escape(labels[layer])} · {value}{escape(unit)}<br>{escape(observation_period(descriptor))}<br><a href="#area-profile" target="_self">View Area Profile ↓</a></aside>""")
    clicked = event.get("last_object_clicked") or event.get("last_clicked")
    if clicked and clicked != st.session_state.get("last_atlas_point"):
        st.session_state["last_atlas_point"] = clicked
        point = Point(clicked["lng"], clicked["lat"])
        for tract in collection["features"]:
            if shape(tract["geometry"]).covers(point):
                geoid = tract["properties"]["geoid"]
                if geoid != selected:
                    st.session_state.map_selection = geoid
                    st.rerun()
                break
    elif not clicked:
        st.session_state["last_atlas_point"] = None

    st.html(f'<div style="display:flex;align-items:center;gap:10px;font-size:.85rem">{low}'
            f'<span style="display:inline-block;width:12em;height:.7em;background:linear-gradient(to right,{",".join(colors)})"></span>'
            f'{high}</div><div class="studio-key"><i style="background:{selection.fill};border-color:{selection.outline}"></i> Selected tract · Gray = no point estimate</div>')
    st.caption(f"{descriptor.label} · {descriptor.unit} · Continuous scale · {observation_period(descriptor)} · {descriptor.source}")
    st.caption("Street tiles require an internet connection. Tract boundaries and values are loaded locally.")


def area_profile(frame, selected):
    if selected:
        row = frame.loc[selected]
        st.markdown(f"**{tract_name(selected)} — San Francisco**")
        st.caption(f"GEOID {selected} · San Francisco County, California")
        for field, label in [("population", "Total population"), ("hispanic", "Hispanic or Latino population"),
                             ("foreign_born", "Foreign-born population")]:
            st.metric(label, display(row[field], "population"))
            share = f" · {display(row[field + '_pct'], field + '_pct')} of residents" if field != "population" else ""
            st.caption(f"90% margin of error ±{row[field + '_moe']:,.0f} people{share}")
    else:
        st.info("Select a tract on the map or search its number to view the area profile.")


def comparison(frame, selected, selection):
    row = frame.loc[selected]
    for group in ("hispanic", "foreign_born"):
        layer = group + "_pct"
        local, county = row[layer], county_share(frame, group)
        values = [local, county]
        labels = ["Selected Census Tract", "San Francisco County"]
        chart = go.Figure(go.Bar(y=labels, x=values, orientation="h",
                                 marker_color=[selection.fill, "#6851AD"],
                                 marker_line=dict(color=[selection.outline, "#6851AD"], width=[1.5, 0]),
                                 hovertemplate="%{y}: %{x:.2f}%<extra></extra>"))
        chart.update_layout(height=135, xaxis=dict(range=[0, 100], ticksuffix="%"),
                            yaxis_autorange="reversed", margin=dict(l=0, r=15, t=4, b=0))
        st.markdown(f"**{LAYERS[layer]}**")
        difference = f"{local - county:+.2f} pp" if all(pd.notna(values)) else "Unavailable"
        st.caption(f"Selected Census Tract {display(local, layer)} · San Francisco County "
                   f"{display(county, layer)} · Difference {difference}")
        st.plotly_chart(chart, width="stretch", key=f"comparison_{group}")
    st.caption("Differences are descriptive percentage points. Sampling uncertainty applies to both estimates.")


def render_atlas(module):
    if ambiguous_link():
        st.page_link("views/explore.py", label="Explore a city")
        return
    people = module == "People"
    colors = PALETTES[module]
    selection = SELECTION[module]
    city_id = st.query_params.get("city", "sf")
    city = CITIES.get(city_id)
    if city is None or module not in city.themes:
        st.info("Atlas unavailable for this city.")
        st.page_link("views/explore.py", label="Explore a city")
        return
    layers = registry(module, city_id)
    live = bool(layers)
    color = f"var(--{module.lower()})"
    heading = st.empty()
    bar = st.empty()
    st.html(f'<style>.atlas-section {{color:{color};font-size:1.45rem;margin:.25rem 0}}</style>')
    selected = vintage = None
    if live:
        collection, frame = dataset()
        incoming = st.query_params.to_dict()
        marker = (module, tuple(sorted(incoming.items())))
        if marker != st.session_state.get("atlas_url"):
            requested = incoming.get("indicator")
            try:
                descriptor = resolve(module, incoming) if requested is not None else next(iter(layers.values()))
            except ValueError as error:
                st.warning(str(error))
                st.html(f'<a href="./{module.lower()}?city={city_id}" target="_self">Browse current indicators and periods</a>')
                return
            if requested is not None:
                st.session_state.atlas_indicator = requested
                if people:
                    st.session_state.atlas_category = descriptor.category
            elif any(k in incoming for k in ("period", "release", "geoid")):
                st.warning("An indicator is required for this map link.")
                st.html(f'<a href="./{module.lower()}" target="_self">Browse current indicators</a>')
                return
            restored, notice = restore_selection(incoming, descriptor, frame.index)
            st.session_state.map_selection = restored
            st.session_state.previous_geography = DATASETS[descriptor.dataset].geography
            if notice:
                st.info(notice)
            st.session_state.atlas_url = marker
        layer, selected, opacity, labels = controls(frame, layers, people)
        descriptor = layers[layer]
        vintage = DATASETS[descriptor.dataset].geography
        if selected and st.session_state.get("previous_geography", vintage) != vintage:
            st.session_state.map_selection = None
            st.session_state.geography_notice = True
            st.session_state.previous_geography = vintage
            st.rerun()
        st.session_state.previous_geography = vintage
        if st.session_state.pop("geography_notice", False):
            st.info("Boundary version changed. Select a tract on the new geography.")
        if descriptor.dataset in ("pollution", "exposure", "workplaces"):
            collection = metadata("sf_tracts_2020.geojson")
        if descriptor.dataset in ("acs", "acs_v1"):
            variable = layer.removesuffix(":featured").removesuffix("_pct")
            rows = read_table(descriptor.dataset)
            series = rows.loc[rows.indicator_id == variable].set_index("geoid")
            frame = frame.assign(estimate_annotation=series.estimate_annotation, **{layer: series[descriptor.field]})
        elif descriptor.dataset != "baseline":
            frame = frame.assign(**{layer: values(layer, descriptor, frame)})
        state = map_state(city_id, layer, descriptor, selected)
        if incoming != state:
            st.query_params.from_dict(state)
        st.session_state.atlas_url = (module, tuple(sorted(state.items())))
    else:
        st.caption("Planned · Data selection will open when verified layers are available.")
    query = city_query(city_id, selected, vintage)
    heading.html(f'''<div class="atlas-heading"><nav aria-label="Breadcrumb"><a href="./explore" target="_self">Explore</a>
        / <a href="./city?{query}" target="_self">{city.name}</a> / {module}</nav><h1 style="color:{color}">{module}</h1>
        <p>{SUMMARIES[module]}</p></div>''')
    city_list = "".join(
        f'<li>{entry.name} · {"Available" if entry.themes else "Planned"}</li>'
        for entry in CITIES.values()
    )
    bar.html('<div class="atlas-bar">' + theme_links(city_id, module, selected, vintage)
             + f'<details class="city-switch"><summary>City · {city.name}</summary>'
             + f'<div><ul>{city_list}</ul><a href="./explore" target="_self">Explore cities →</a></div></details></div>')
    for section in ("Interactive Map", "Area Profile", "City Comparison", "Composition",
                    "Distribution", "Data & Methodology", "Download"):
        anchor = section.lower().replace(" ", "-")
        st.html(f'<h2 class="atlas-section" id="{anchor}">{section}</h2>')
        if not live:
            st.caption("Planned · Verified data pending.")
            if section == "Interactive Map":
                st.caption("Legend and source · Planned")
        elif section == "Interactive Map":
            share(module, state)
            interactive_map(collection, frame, layer, selected, opacity, labels, colors, descriptor, selection)
        elif section == "Area Profile":
            details(module, state, descriptor, frame)
            st.caption(f"{DATASETS[descriptor.dataset].geography} · {observation_period(descriptor)}")
            if people:
                area_profile(frame, selected)
                if selected and descriptor.dataset != "baseline":
                    supplemental_profile(selected, layer, descriptor)
            elif selected:
                st.markdown(f"**{tract_name(selected)} — San Francisco**")
                st.caption(f"GEOID {selected} · San Francisco County, California")
                st.metric(labels[layer], format_value(frame.at[selected, layer], descriptor.unit))
            else:
                st.info("Select a census tract to see the inventory count.")
        elif section == "Composition" and selected and not people:
            composition_rows = []
            for key, info in layers.items():
                if DATASETS[info.dataset].geography == DATASETS[descriptor.dataset].geography:
                    value = values(key, info, frame).at[selected]
                    composition_rows.append({"Indicator": info.label, "Value": format_value(value, info.unit),
                                    "Unit": info.unit, "Observation period": observation_period(info)})
            st.dataframe(composition_rows, hide_index=True)
            st.caption("Only layers on the selected boundary version appear here. Observation periods vary.")
        elif section == "Composition" and selected and people:
            st.markdown("**Population by nativity**")
            st.plotly_chart(nativity_chart(frame.loc[selected]), width="stretch")
        elif section == "City Comparison" and selected and people:
            comparison(frame, selected, selection)
            if layer in ("hispanic_pct", "foreign_born_pct"):
                comparison_values = compare_share_methods(frame[layer.removesuffix("_pct")], frame.population)
                st.caption(f"Across {comparison_values['valid_tracts']} populated tracts, the population-weighted share "
                           f"is {comparison_values['resident_weighted_pct']:.2f}%. Giving each tract equal weight "
                           f"yields {comparison_values['mean_tract_pct']:.2f}%.")
        elif section in ("Composition", "City Comparison"):
            st.caption("Select a census tract to see estimates." if people else "Comparison unavailable for this layer.")
        elif section == "Distribution":
            st.caption(f"{descriptor.label} · {descriptor.unit} · {observation_period(descriptor)} · {descriptor.source}")
            stats = describe(frame[layer])
            st.caption(f"Tracts with estimates {stats['observed']} · Missing {stats['missing']} · "
                       f"Median {format_value(stats['median'], descriptor.unit)} ({descriptor.unit})")
            if "estimate_annotation" in frame and frame.estimate_annotation.notna().any():
                st.caption(f"{frame.estimate_annotation.notna().sum()} tracts have an open-ended Census median "
                           "and are excluded from the point-estimate distribution.")
            st.plotly_chart(distribution(frame, layer, selected, labels=labels, units=descriptor.unit,
                                         color=colors[-2], selection=selection), width="stretch")
        elif section == "Data & Methodology" and not people:
            source = metadata(DATASETS[descriptor.dataset].manifest)
            info = source.get("datasets", {}).get(DATASETS[descriptor.dataset].filename, source)
            st.caption(DATASETS[descriptor.dataset].geography)
            period = info.get("period")
            if isinstance(period, str):
                st.caption(period)
            elif isinstance(period, dict):
                st.caption("Source observation dates: " + ", ".join(sorted(period)))
            if descriptor.dataset == "exposure":
                st.caption(info["definitions"][descriptor.field][2])
            elif descriptor.dataset == "pollution":
                st.caption(info["indicators"][descriptor.field]["period"])
            dates = sorted(info.get("source_observation_dates", {}))
            if dates:
                st.caption(f"Source records dated {dates[0]} to {dates[-1]}.")
            for key in ("method", "limitations"):
                if info.get(key):
                    st.caption(info[key])
            if descriptor.dataset in ("facilities", "facility_types", "workplaces", "transit"):
                st.caption("These measurements do not establish resident access or service availability.")
        elif section == "Data & Methodology":
            st.caption("U.S. Census Bureau, 2019–2023 ACS five-year estimates. Open Data identifies each layer’s table and universe. "
                       "County shares divide summed counts by total residents. Shares with a zero denominator "
                       "or missing counts are unavailable. The 90% margins of error shown apply to counts.")
            st.caption("A census tract is a statistical subdivision of a county. Its 11-digit GEOID combines state, county and tract codes.")
        elif section == "Download":
            st.html(f'<a href="{escape(dataset_link(module, state, descriptor))}" target="_self">Data dictionary and downloads →</a>')
