"""Cartography and statistical graphics for the People explorer."""
import folium
import pandas as pd
import plotly.graph_objects as go
from branca.colormap import LinearColormap

from src.analysis import LAYERS, display

COLORS = ["#eceaf7", "#b7b9e2", "#8085c2", "#60549b", "#382359"]


def demographic_map(collection, frame, layer, selected, opacity):
    m = folium.Map(location=[37.765, -122.44], zoom_start=12, tiles="OpenStreetMap",
                   control_scale=True, prefer_canvas=False)
    values = frame[layer].dropna()
    low, high = (values.min(), values.max()) if len(values) else (0, 1)
    scale = LinearColormap(COLORS, vmin=low, vmax=high if high > low else low + 1)
    display_features = []
    for feature in collection["features"]:
        geoid = feature["properties"]["geoid"]
        value = frame.at[geoid, layer]
        display_features.append(dict(feature, properties={
            "geoid": geoid, "statistic": display(value, layer), "color": "#aaaaaa" if pd.isna(value) else scale(value)[:7]
        }))

    def style(feature):
        props = feature["properties"]
        active = props["geoid"] == selected
        return {"fillColor": props["color"], "fillOpacity": opacity,
                "color": "#1c172d" if active else "#686079", "weight": 3 if active else 0.7}

    folium.GeoJson({"type": "FeatureCollection", "features": display_features}, style_function=style,
                   highlight_function=lambda _: {"weight": 3, "color": "#211a32"},
                   tooltip=folium.GeoJsonTooltip(fields=["geoid", "statistic"], aliases=["Tract GEOID", LAYERS[layer]])).add_to(m)
    return m, display(low, layer), display(high, layer)


def distribution(frame, layer, selected):
    chart = go.Figure(go.Histogram(x=frame[layer].dropna(), nbinsx=24, marker_color="#817ab4",
                                   hovertemplate="%{x}<br>%{y} tracts<extra></extra>"))
    if selected and pd.notna(frame.at[selected, layer]):
        chart.add_vline(x=frame.at[selected, layer], line_color="#302351", line_width=3,
                        annotation_text="Selected tract")
    chart.update_layout(xaxis_title=LAYERS[layer] + (" (%)" if layer.endswith("_pct") else " (people)"),
                        yaxis_title="Number of tracts", height=300, bargap=.06,
                        margin=dict(l=5, r=15, t=30, b=5))
    return chart


def nativity_chart(row):
    """The two categories exhaust the population in ACS table B05002."""
    counts = [row["population"] - row["foreign_born"], row["foreign_born"]]
    chart = go.Figure(go.Bar(y=["Native-born", "Foreign-born"], x=counts, orientation="h",
                             marker_color=["#7775ab", "#4b3984"],
                             hovertemplate="%{y}: %{x:,} people<extra></extra>"))
    chart.update_layout(xaxis_title="Estimated residents", height=195,
                        margin=dict(l=5, r=10, t=5, b=5))
    return chart
