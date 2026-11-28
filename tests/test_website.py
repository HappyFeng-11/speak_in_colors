from streamlit.testing.v1 import AppTest

from src.analysis import ROOT
from src.layers import registry
from src.atlas_page import observation_period


def test_every_layer_has_readable_period():
    for module in ("People", "Environment", "Opportunity"):
        for descriptor in registry(module).values():
            assert observation_period(descriptor) not in ("", "Period unavailable")


def test_research_comparison_switches():
    page = AppTest.from_file(str(ROOT / "app.py")).run().switch_page("views/research.py").run()
    assert page.metric[0].value == "15.93%"
    page.selectbox[0].set_value("foreign_born").run()
    assert page.metric[0].value == "34.22%"


def test_planned_city_cannot_open_atlas():
    app = AppTest.from_file(str(ROOT / "app.py")).run()
    app.query_params["city"] = "oakland"
    app.switch_page("views/people.py").run()
    assert any("Atlas unavailable" in message.value for message in app.info)
    assert not app.selectbox


def test_planned_city_cannot_open_overview():
    app = AppTest.from_file(str(ROOT / "app.py")).run()
    app.query_params["city"] = "berkeley"
    app.switch_page("views/city.py").run()
    assert any("does not yet have an available Atlas" in message.value for message in app.info)


def test_city_round_trip_preserves_tract_and_boundary():
    from html import unescape
    from urllib.parse import parse_qs, urlsplit
    import re

    app = AppTest.from_file(str(ROOT / "app.py")).run().switch_page("views/people.py").run()
    app.selectbox(key="tract").set_value("06075010102").run()
    markup = "".join(element.proto.body for element in app.get("html"))
    href = re.search(r'href="(\./city\?[^"]+)"', markup).group(1)
    params = parse_qs(urlsplit(unescape(href)).query)
    assert params["tract"] == ["06075010102"]
    assert params["city"] == ["sf"]
    assert params["boundary"][0]
    app.query_params.update(params)
    app.switch_page("views/city.py").run()
    markup = "".join(element.proto.body for element in app.get("html"))
    for theme in ("people", "environment", "opportunity"):
        target = re.search(rf'href="(\./{theme}\?[^"]+)"', markup).group(1)
        assert parse_qs(urlsplit(unescape(target)).query) == params


def test_library_search_and_preview_counts():
    import re

    app = AppTest.from_file(str(ROOT / "app.py")).run().switch_page("views/open_data.py").run()
    app.text_input[0].set_value("B19013").run()
    assert not app.exception
    assert any("B19013" in str(table.value.to_dict()) for table in app.dataframe)
    markup = "".join(element.proto.body for element in app.get("html"))
    assert markup.count("data:image/png;base64,") == 3
    assert re.search(r"\d+</strong> ACS indicator series", markup)
