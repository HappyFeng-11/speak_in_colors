"""Check that homepage links reach registered pages without the animation."""
from html.parser import HTMLParser
from pathlib import Path

from streamlit.testing.v1 import AppTest

from src.homepage import ROOT, homepage


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.routes = set()
        self.ids = set()

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "a":
            self.routes.add(attrs["href"])
        if "id" in attrs:
            self.ids.add(attrs["id"])


def test_homepage_destinations():
    html = homepage()
    links = Links()
    links.feed(html)
    assert links.routes == {
        "./", "./explore", "./people", "./environment", "./opportunity", "./research", "./open_data", "./about", "#perspectives",
    }
    assert "perspectives" in links.ids
    for route in links.routes - {"./", "#perspectives"}:
        assert (ROOT / "views" / Path(route).with_suffix(".py")).is_file()
    app = AppTest.from_file(str(ROOT / "app.py")).run()
    assert not app.exception
    assert "Conceptual illustration" in html
