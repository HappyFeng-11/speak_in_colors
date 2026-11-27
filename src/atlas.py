"""A vector plate of the study area using the actual tract polygons."""
import base64
import math


def atlas(collection):
    # Local equirectangular view of the peninsula. The SVG viewport clips offshore areas.
    def project(point):
        x = (point[0] + 122.525) * math.cos(math.radians(37.76)) * 4800
        y = (37.823 - point[1]) * 4800
        return f"{x:.1f},{y:.1f}"

    paths = []
    for feature in collection["features"]:
        geom = feature["geometry"]
        polygons = [geom["coordinates"]] if geom["type"] == "Polygon" else geom["coordinates"]
        for polygon in polygons:
            path = " ".join("M" + " L".join(map(project, ring)) + " Z" for ring in polygon)
            paths.append(f'<path d="{path}"/>')
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 575">'
           '<g fill="#464866" fill-rule="evenodd" stroke="#c1bddf" stroke-width="1.2">'
           + "".join(paths) + '</g></svg>')
    encoded = base64.b64encode(svg.encode()).decode()
    return ('<div class="atlas"><header><span>SAN FRANCISCO</span><span>TRACT BOUNDARIES</span></header>'
            f'<img src="data:image/svg+xml;base64,{encoded}" alt="Census tract outlines on the San Francisco peninsula">'
            '<footer><span>California</span><span>37.77° N &nbsp; 122.42° W</span></footer></div>')
