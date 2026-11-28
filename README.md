# Speak In Colors

**Mapping Diversity. Revealing Disparities.**

[Open the live atlas](https://speakincolors.streamlit.app/) · [v1.1.1 release](https://github.com/HappyFeng-11/speak_in_colors/releases/tag/v1.1.1) · November 28, 2026 (Los Angeles)

**An Open Geospatial Research Initiative by Speak In Colors.**

Speak In Colors is an open geospatial research project by Speak In Colors, a public-interest organization founded and led by Lanjun Feng. The organization uses open data, geographic research and public education to make urban geography accessible. Lanjun Feng is the founder, project lead and developer, and an undergraduate student in geography at the University of California, Berkeley. [Organization Website](https://speakincolors.wordpress.com/)

The initiative explores racial and ethnic diversity, urban environments, public resources and spatial equity. The project grew out of the work of finding, cleaning and matching data in a UC Berkeley CYPLAN 101 group project. San Francisco County is the first study area. Berkeley and Oakland are planned.

## Explore

Choose San Francisco in Explore, then enter People, Environment or Opportunity. Try CT 101.02 or GEOID `06075010102`. Select an indicator and compare the map, profile and distribution. Research illustrates the difference between population weighting and equal weighting of tracts. Open Data provides CSV, GeoJSON, metadata, passports and five research packages. Keep GEOIDs as text when importing data.


## Scientific data and methods

ACS estimates retain sampling uncertainty and the statistical universe of each variable. Adjacent five-year samples overlap. Native Census geography is preserved. Public environment layers cover tree inventory records, historical canopy and park property area. Public resources include municipal inventory, scheduled stop records and workplace jobs. Facility counts alone cannot establish access or operating status. The public edition links to OEHHA for CalEnviroScreen data. See the [catalog](docs/DATA_CATALOG.md), [release inventory](docs/audit/release-data.csv) and [photo credits](docs/CITY_COVERS.md).

## Installation, usage and tests

From the project directory, with Python 3.12:

~~~sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements-dev.txt
.venv/bin/python -m streamlit run app.py --server.address 127.0.0.1 --server.port 8525
~~~

Use the local URL printed by Streamlit. Visitors to a hosted instance only need a browser. app.py registers nine routes; views/ contains page renderers; src/ handles acquisition, validation, spatial operations and presentation. Streamlit reads reviewed publications from data/ on demand. Basemap tiles are fetched by the browser. See the [architecture](docs/WEBSITE_ARCHITECTURE.md).

~~~sh
.venv/bin/ruff check .
.venv/bin/python -m pytest -q
.venv/bin/python -m src.acquire --verify
.venv/bin/python -m src.acquire --offline --verify
~~~

The first reconstruction fetches official Census sources. The offline verification uses the retained input cache. The website itself does not require these downloads. Consult the [baseline definitions](docs/data.md) and per-release manifests for original sources, periods, exclusions and hashes. Native boundaries and individual source licenses limit comparisons and reuse.

## Contributing, citation and license

See [contributor guidelines](CONTRIBUTING.md) and [citation metadata](CITATION.cff). Version 1.1.1 is an early research website. Copyright © 2026 Lanjun Feng for original code that Lanjun Feng owns and has authority to license. That code is offered under [GNU AGPL v3.0 only](LICENSE). Third-party data, photographs, fonts, software and map services retain their respective terms. No trademark or logo rights are granted under this code license. Retain upstream notices. [Third-party terms](docs/THIRD_PARTY.md).

AI tools assisted with implementation, debugging, documentation and automated verification. Lanjun Feng defined the design, release boundaries and research direction. Scientific interpretation remains subject to independent review. [Contribution record](docs/AI_USAGE.md).

## Research usability in V1.1

Copy an Atlas link to reopen its indicator and tract in a separate session. Open **About this indicator** for definitions, the underlying dataset and either tract-specific or countywide tract records. **Two Ways to Measure a City** on Research includes the exact data and standalone calculation behind its chart. The production address above serves the approved public version.

[Map link format](docs/MAP_LINKS.md) · [Indicator definitions and extracts](docs/INDICATOR_LINKING.md) · [Reproduce the research demonstration](docs/RESEARCH_CASE_01.md)

[Scientific reliability changes and verification](CHANGELOG.md#111--scientific-reliability-update).
