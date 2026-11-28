"""Exercise the normal navigation, selection, and chart entry points."""
import unittest

from streamlit.testing.v1 import AppTest

from src.analysis import ROOT, SNAPSHOT, display, load_data
from src.visualization import demographic_map, distribution


class ApplicationTests(unittest.TestCase):
    def setUp(self):
        self.app = AppTest.from_file(str(ROOT / "app.py"), default_timeout=30).run()

    def test_navigation(self):
        self.assertFalse(self.app.exception)
        for page in ("explore", "city", "people", "environment", "opportunity", "research", "open_data", "about"):
            with self.subTest(page=page):
                self.app.switch_page(f"views/{page}.py").run()
                self.assertFalse(self.app.exception)

    @unittest.skipUnless(SNAPSHOT.exists(), "A verified Census snapshot is required")
    def test_people_selection(self):
        collection, frame = load_data()
        tract = frame.index[frame.population > 0][0]
        people = self.app.switch_page("views/people.py").run()
        people.selectbox(key="atlas_indicator").set_value("foreign_born_pct")
        people.selectbox(key="tract").set_value(tract)
        people.slider[0].set_value(55).run()
        self.assertFalse(people.exception)
        self.assertEqual(people.metric[0].value, display(frame.at[tract, "population"], "population"))
        chart = distribution(frame, "foreign_born_pct", tract)
        self.assertAlmostEqual(chart.layout.shapes[0].x0, frame.at[tract, "foreign_born_pct"])
        m, _, _ = demographic_map(collection, frame, "foreign_born_pct", tract, .55)
        html = m.get_root().render()
        self.assertIn(tract, html)
        self.assertIn('"fillOpacity": 0.55', html)
