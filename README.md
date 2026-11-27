# Speak In Colors

Mapping Diversity. Revealing Disparities.

A local Streamlit research application exploring San Francisco through the People, Environment, and Opportunity modules. Phase 1 implements the People atlas.

## Launch locally

Run these commands from the repository root. The tested environment uses CPython 3.9 on macOS. On the prepared checkout, start with the last command.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -c constraints.txt -r requirements.txt
.venv/bin/python -m streamlit run app.py
```

Open the local address printed by Streamlit, normally http://127.0.0.1:8501. Use Ctrl+C to stop the server. The project configuration binds it to loopback. The basemap requests tiles from OpenStreetMap and displays the contributor attribution on the map.

## Work with the atlas

Open **People**, choose a layer and select a tract on the map or by its 11-digit GEOID. The outline, statistics and histogram marker identify the selection. Clear the tract field to return to the county distribution. **Open Data** provides the snapshot, definitions and downloads. When importing the CSV into GIS or a spreadsheet, set the GEOID column to text to preserve its leading zero.

## Maintain the project

- See [data sources and acquisition](docs/data.md) for vintage, fields, limitations and refresh instructions. Review changes in coverage, missing values, and geometry before accepting refreshed data.
- Run `.venv/bin/python -m pytest -q` from the root after changing code or data.
- `app.py` registers navigation. `pages/` contains public views. `src/` contains acquisition, analysis, cartography and shared interface code. `assets/` holds the visual styles and `data/` holds the processed snapshot.
- Use `notebooks/` for exploratory work, `models/` for future GeoAI and `lidar/` for point-cloud workflows. Install dependencies when their phase begins.
- Read [AGENTS.md](AGENTS.md) before extending the platform and record major changes in [CHANGELOG.md](CHANGELOG.md). Preserve year, geography, denominators and source identifiers for future joins.

## Quality and reproducibility

Install the QA tools alongside the application in the isolated environment. Constraints record all versions from the validated macOS environment. Platform-specific dependencies may differ on Linux. The CI job targets Python 3.11.

```sh
.venv/bin/python -m pip install -c constraints.txt -r requirements-dev.txt
.venv/bin/ruff check .
.venv/bin/python -m pytest -q
.venv/bin/python -m src.acquire --verify
.venv/bin/python -m src.acquire --offline --verify
```

The first rebuild retrieves the three official files into ignored `data/raw/`. The second reads that cache. Both compare SHA-256 values and rebuild the output before comparing it with the reviewed GeoJSON. To restore the reviewed output when the local copy is missing or damaged, omit `--verify`. For a new release, stage it separately and review raw checksums, coverage, analysis and licensing before updating the manifest, catalog and regression values.

Edit the [catalog CSV](data/data_catalog.csv) and run `.venv/bin/python -m src.catalog` to regenerate the [data catalog](docs/DATA_CATALOG.md). Use `.venv/bin/python scripts/check_links.py` for the opt-in online link check. The [QA report](docs/QA_REPORT.md) and [progress record](docs/PROGRESS.md) distinguish local evidence and remaining checks.

For the existing uv-created environment, install QA dependencies with `UV_CACHE_DIR=.uv-cache uv pip install -c constraints.txt -r requirements-dev.txt`. Run `.venv/bin/python scripts/check_advisories.py` to query release-specific PyPI advisory records. It exits nonzero if any installed reference version has a published advisory.
