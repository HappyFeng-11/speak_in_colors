import unittest

import pytest
from shapely.geometry import shape

from src.analysis import load_data


class SnapshotTests(unittest.TestCase):
    def test_coverage_and_identifiers(self):
        collection, frame = load_data()
        self.assertEqual(len(frame), 242)
        self.assertTrue(frame.index.is_unique)
        self.assertTrue(frame.geoid.str.fullmatch(r"06075\d{6}").all())
        self.assertEqual(collection["excluded_zero_population_geoids"], ["06075990100", "06075990200"])
        self.assertTrue(all(not shape(f["geometry"]).is_empty for f in collection["features"]))

    def test_estimates_and_denominators(self):
        _, frame = load_data()
        row = frame.loc["06075010101"]
        self.assertEqual((row.population, row.hispanic, row.foreign_born), (2004, 336, 946))
        for group in ["foreign_born", "hispanic"]:
            share = frame[group + "_pct"]
            self.assertTrue(share.dropna().between(0, 100).all())
            self.assertTrue(share[frame.population == 0].isna().all())


@pytest.mark.parametrize("theme,fill,outline", [
    ("People", "#F2B84B", "#85500C"),
    ("Environment", "#EF8D99", "#9A3650"),
    ("Opportunity", "#639DE5", "#28568D"),
])
def test_selected_polygon_color_and_clear(theme, fill, outline):
    from src.atlas_theme import SELECTION
    from folium import GeoJson
    from src.visualization import demographic_map, tract_name

    collection, frame = load_data()
    geoid = "06075010102"
    assert tract_name(geoid) == "Census Tract 101.02"
    for selected in (geoid, None):
        for opacity in (.1, 1):
            atlas, _, _ = demographic_map(collection, frame, "population", selected, opacity, selection=SELECTION[theme])
            layer = next(item for item in atlas._children.values() if isinstance(item, GeoJson))
            for feature in layer.data["features"]:
                style = layer.style_function(feature)
                if feature["id"] == selected:
                    assert (style["fillColor"], style["color"], style["fillOpacity"]) == (fill, outline, 1)
                else:
                    assert style["fillColor"] == feature["properties"]["color"]
                    assert style["fillOpacity"] == opacity
