"""Build the homepage's conceptual maps from one shared axonometric grid."""
import base64
from html import escape
from pathlib import Path

from src.explore import primary_nav

ROOT = Path(__file__).resolve().parents[1]
HEADLINE = "Every community has a story."
HEADLINE_ACCENT = "Data helps us see it."
ALTERNATE_HEADLINE = "Let Geography Speak in Colors."

THEMES = [
    ("People", "Population, ethnicity and community diversity.", "#EAE6F8", "#A99AD8", "#6851AD"),
    ("Environment", "Urban heat, vegetation and environmental exposure.", "#E3F1E8", "#91C4A8", "#347B63"),
    ("Opportunity", "Public resources, transportation and accessibility.", "#FFF0D9", "#EAC080", "#B77B29"),
]
PATTERN = ("001000", "020001", "010002", "200100", "012001", "001020")


def image_uri(svg):
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode()).decode()


def plane(light, medium, primary):
    def point(u, v):
        return f"{260 + 300*u - 250*v:.2f},{4 + 112*u + 94*v:.2f}"

    colors = (light, medium, primary)
    cells = []
    for i, row in enumerate(PATTERN):
        for j, index in enumerate(row):
            u, v = i / 6, j / 6
            U, V = (i + 1) / 6, (j + 1) / 6
            corners = " ".join((point(u, v), point(U, v), point(U, V), point(u, V)))
            cells.append(f'<polygon points="{corners}" fill="{colors[int(index)]}"/>')
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 568 232">'
        f'<path fill="{medium}" d="M10 98 310 210 560 116v14L310 224 10 112z"/>'
        f'<path fill="{primary}" opacity=".36" d="M310 210 560 116v14L310 224z"/>'
        '<g stroke="#F8F7F3" stroke-width="2">' + "".join(cells) + '</g>'
        f'<path fill="none" stroke="{medium}" d="M10 98 260 4 560 116 310 210z"/></svg>'
    )
    return image_uri(svg)


def homepage():
    background = image_uri((ROOT / "assets/hero-map.svg").read_text())
    layers = []
    for order, (name, detail, light, medium, primary) in enumerate(THEMES):
        layers.append(
            f'<a class="home-layer" style="--order:{order};--layer-color:{primary}" href="./{name.lower()}">'
            f'<img src="{plane(light, medium, primary)}" alt="" width="568" height="232">'
            f'<span class="layer-caption"><strong>{name}</strong><small>{detail}</small></span></a>'
        )
    script = (ROOT / "assets/home.js").read_text()
    return f"""
    <div class="sic-home">
      <section class="home-hero" style="background-image:url({background})">
        <div class="home-nav">
          <a class="home-brand" href="./">Speak In Colors</a>
          {primary_nav()}
        </div>
        <div class="home-copy">
          <h1>{escape(HEADLINE)}<em>{escape(HEADLINE_ACCENT)}</em></h1>
          <a class="home-cta" href="./explore" target="_self">Explore the Atlas <span aria-hidden="true">→</span></a>
        </div>
        <a class="home-scroll" href="#perspectives">↓ <span>Scroll to explore</span></a>
      </section>
      <section class="home-perspectives" id="perspectives" aria-labelledby="perspectives-title">
        <div class="home-stage">
          <h2 id="perspectives-title">One City, Three Perspectives</h2>
          <div class="home-planes">{"".join(layers)}</div>
          <p class="home-note">Conceptual illustration</p>
        </div>
      </section>
      <section class="home-research">
        <h2>Mapping Diversity. Revealing Disparities.</h2>
        <p>Speak In Colors grew out of the work of finding and matching public datasets for an urban planning class. Explore San Francisco through tract maps, then inspect the sources, dates and definitions behind each observation.</p>
        <div><a href="./research">Research methods →</a><a href="./open_data">Open Data →</a></div>
      </section>
      <section class="home-research"><h2>Explore the data</h2><div>
        <a href="./people">People · Census estimates</a>
        <a href="./environment">Environment · Canopy and exposure</a>
        <a href="./opportunity">Opportunity · Facilities and jobs</a></div></section>
    </div>
    <script>{script}</script>
    """
