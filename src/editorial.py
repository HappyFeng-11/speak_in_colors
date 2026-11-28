"""Visual elements for the research and data library pages."""
from base64 import b64encode
from io import BytesIO
from math import cos, radians

import pandas as pd
from PIL import Image, ImageDraw
import streamlit as st

from src.analysis import ROOT, load_data
from src.backend import available, file_revision
from src.homepage import THEMES, plane


def research_figure():
    layers = []
    for name, _, light, medium, primary in THEMES:
        layers.append(f'<div class="study-layer" style="color:{primary}">'
                      f'<img src="{plane(light, medium, primary)}" alt=""><strong>{name}</strong></div>')
    return ('<figure class="study-figure"><div class="study-stack">' + "".join(layers)
            + '</div><figcaption>Conceptual illustration · Three views of one geography</figcaption></figure>')


@st.cache_data(max_entries=1)
def preview_images(revision):
    collection, frame = load_data()
    previews = []
    for theme, field, palette in [
        ("People", "population", ("#ebe8f6", "#c6bce6", "#9986cb", "#6851ad")),
        ("Environment", "sf_trees_by_tract", ("#e0efe6", "#b3d8c3", "#77ad92", "#347b63")),
        ("Opportunity", "sf_facilities_by_tract", ("#fff1dc", "#f0d2a0", "#d6a054", "#a56a19")),
    ]:
        series = frame.population if field == "population" else pd.read_csv(
            ROOT / "data" / (field + ".csv"), dtype={"geoid": str}).set_index("geoid")["count"]
        breaks = series.quantile([.25, .5, .75]).tolist()
        canvas = Image.new("RGB", (640, 280), "#eef1ed")
        draw = ImageDraw.Draw(canvas)
        # Fixed mainland detail, north up. Use identical bounds and local aspect for all themes.
        scale = 4050
        for feature in collection["features"]:
            value = series.get(feature["properties"]["geoid"])
            fill = "#bcbab5" if pd.isna(value) else palette[sum(value > edge for edge in breaks)]
            geom = feature["geometry"]
            polygons = geom["coordinates"] if geom["type"] == "MultiPolygon" else [geom["coordinates"]]
            for polygon in polygons:
                for i, ring in enumerate(polygon):
                    points = [(320 + (lon + 122.442) * scale * cos(radians(37.76)),
                               140 - (lat - 37.761) * scale) for lon, lat in ring]
                    draw.polygon(points, fill=fill if i == 0 else "#eef1ed", outline="#faf9f6")
        buf = BytesIO()
        canvas.save(buf, format="PNG")
        previews.append(b64encode(buf.getvalue()).decode("ascii"))
    return previews


def library_figure():
    files = ("tracts.geojson", "sf_trees_by_tract.csv", "sf_facilities_by_tract.csv")
    if not {"baseline", "trees", "facilities"} <= available().keys() or not all(
            (ROOT / "data" / name).exists() for name in files):
        return '<p class="map-note">Map previews unavailable. Browse verified datasets below.</p>'
    revision = tuple(file_revision(ROOT / "data" / name) for name in files)
    pictures = preview_images(revision)
    names = ["Resident population", "Street tree inventory records", "Municipal facility records"]
    items = []
    for theme, image, name in zip(THEMES, pictures, names, strict=True):
        items.append(f'<figure><img src="data:image/png;base64,{image}" alt="{name} by census tract">'
                     f'<figcaption><b style="color:{theme[4]}">{theme[0]}</b> · {name}</figcaption></figure>')
    return ('<div class="library-maps">' + "".join(items) + '</div><p class="map-note">'
            'San Francisco mainland detail · Counts by tract · Darker shades indicate higher quartiles '
            'within each preview. Sources: U.S. Census Bureau and DataSF.</p>')
