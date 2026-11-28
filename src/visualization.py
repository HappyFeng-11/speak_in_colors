"""Cartography and statistical graphics for the People explorer."""
import re

import folium
from branca.element import Element
import pandas as pd
import plotly.graph_objects as go
from branca.colormap import LinearColormap
from folium.utilities import JsCode
from shapely.geometry import shape

from src.atlas_theme import SELECTION
from src.analysis import LAYERS, display

COLORS = ["#eceaf7", "#b7b9e2", "#8085c2", "#60549b", "#382359"]


class AtlasMap(folium.Map):
    def render(self, **kwargs):
        super().render(**kwargs)
        # The parent document or Streamlit component already provides a viewport.
        # Remove Folium's duplicate viewport that prevents browser magnification.
        header = self.get_root().header
        name = self.get_name()
        markup = header._children[name].render()
        header.add_child(Element(re.sub(r'<meta name="viewport"[^>]*>', "", markup)), name=name)


def tract_name(geoid):
    number = str(int(geoid[5:9]))
    suffix = geoid[9:]
    return f"Census Tract {number}" + (f".{suffix}" if suffix != "00" else "")


def demographic_map(collection, frame, layer, selected, opacity, *, labels=LAYERS, formatter=display, colors=COLORS,
                    selection=SELECTION["People"]):
    center = [37.765, -122.44]
    if selected:
        feature = next(f for f in collection["features"] if f["id"] == selected)
        point = shape(feature["geometry"]).representative_point()
        center = [point.y, point.x]
    m = AtlasMap(location=center, zoom_start=12, tiles=None,
                   control_scale=True, prefer_canvas=False)
    tiles = folium.TileLayer("OpenStreetMap").add_to(m)
    tiles.add_child(folium.map.EventHandler("tileerror", JsCode("""function(event) {
        const map = event.target._map;
        if (map && map.attributionControl) {
            map.attributionControl.addAttribution("Some street tiles are unavailable");
        }
    }"""), once=True))
    values = frame[layer].dropna()
    low, high = (values.min(), values.max()) if len(values) else (0, 1)
    scale = LinearColormap(colors, vmin=low, vmax=high if high > low else low + 1)
    display_features = []
    for feature in collection["features"]:
        geoid = feature["properties"]["geoid"]
        value = frame.at[geoid, layer]
        annotation = frame.at[geoid, "estimate_annotation"] if "estimate_annotation" in frame else None
        statistic = annotation if pd.notna(annotation) else formatter(value, layer)
        display_features.append(dict(feature, properties={
            "name": tract_name(geoid), "geoid": geoid, "statistic": statistic, "color": "#aaaaaa" if pd.isna(value) else scale(value)[:7]
        }))

    def style(feature):
        props = feature["properties"]
        active = props["geoid"] == selected
        return {"fillColor": selection.fill if active else props["color"], "fillOpacity": 1 if active else opacity,
                "color": selection.outline if active else "#686079", "weight": 3 if active else 0.7}

    folium.GeoJson({"type": "FeatureCollection", "features": display_features}, style_function=style,
                   highlight_function=lambda feature: {"weight": 3, "color": selection.outline if feature["properties"]["geoid"] == selected else "#211a32"},
                   tooltip=folium.GeoJsonTooltip(fields=["name", "geoid", "statistic"], aliases=["Area", "GEOID", labels[layer]])).add_to(m)
    return m, formatter(low, layer), formatter(high, layer)


def distribution(frame, layer, selected, *, labels=LAYERS, units=None, color="#817ab4", selection=SELECTION["People"]):
    chart = go.Figure(go.Histogram(x=frame[layer].dropna(), nbinsx=24, marker_color=color,
                                   hovertemplate="%{x}<br>%{y} tracts<extra></extra>"))
    if selected and pd.notna(frame.at[selected, layer]):
        chart.add_vline(x=frame.at[selected, layer], line_color=selection.fill, line_width=3,
                        annotation_text="Selected tract", annotation_bordercolor=selection.outline,
                        annotation_bgcolor=selection.fill, annotation_font_color="#24242b")
    chart.update_layout(xaxis_title=f"{labels[layer]} ({units or ('%' if layer.endswith('_pct') else 'people')})",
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
