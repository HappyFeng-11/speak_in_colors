# Quality review · 2026-11-26

## Release decision

The local Phase 1 atlas and catalog have passed the checks below. The data rebuild is reproducible. Dependency security work remains open. Hosted CI has been configured and awaits its first authorized push or pull request. Environment, Opportunity, additional People indicators, longitudinal comparison and cross-module analysis remain on the roadmap.

## Source-to-output audit

The [catalog](DATA_CATALOG.md) documents exact endpoints, coverage, attribution and processing for both tables, the boundary file, the processed extract and the live OSM basemap. The [manifest](../data/provenance.json) records retrieval and processing dates, full source counts and SHA-256 digests. Acquisition uses public HTTPS file downloads. Census API group pages supply variable definitions; the app does not fetch observations from the API.

| Input | Original records | Selected San Francisco tracts | Mapped |
| --- | ---: | ---: | ---: |
| B03003, ACS 2019–2023 | 543,541 national summary-file rows | 244 | 242 |
| B05002, ACS 2019–2023 | 299,147 national summary-file rows | 244 | 242 |
| GENZ2023 California KML at 1:500,000 | 9,109 placemarks | 242 | 242 |

Both ACS ID sets are identical. There are zero duplicate tract keys, zero boundary-only keys and two ACS-only keys. The parser checked total-population agreement across all 244 pairs. The KML archive contains its ISO metadata. The geometry is KML longitude/latitude in WGS 84; the rendered tile grid uses Web Mercator. Geometry validity, axis order/range, ID alignment and nonempty multipolygons were checked. Matching 2023 boundary and ACS ending years support this release's GEOID join.

| ACS-only GEOID | Total ± MOE | Hispanic or Latino ± MOE | Foreign-born ± MOE | Boundary match |
| --- | ---: | ---: | ---: | --- |
| 06075990100 | 0 ± 14 | 0 ± 14 | 0 ± 14 | None in the 2023 county extract |
| 06075990200 | 0 ± 14 | 0 ± 14 | 0 ± 14 | None in the 2023 county extract |

These source records cannot be drawn with the selected cartographic file. Zero is an estimate with sampling uncertainty. The absence of geometry is directly observed; no specific cause for the cartographic omission was independently established. The exclusions leave the summed estimates at 836,321 total, 133,266 Hispanic or Latino and 286,184 foreign-born. Ratios of those sums are unchanged. Tract counts and unweighted count-based summaries depend on the universe; a histogram of all 244 ACS population estimates would gain two zero observations.

Tract 06075980401 has geometry and zero estimated residents. Its two percentage fields are missing by construction. All six count/MOE fields are present on all 242 features. The count histogram uses 242 values, and each share histogram uses 241. Both exports contain 242 unique GEOIDs. The CSV adds derived shares and leaves undefined values blank. The map shades unavailable shares gray. Every tract contributes one observation to a histogram irrespective of area or population. Nativity categories sum to the tract population; Hispanic origin overlaps nativity and should not be added to it. Published count MOEs reflect 90% confidence. Percentage MOEs, significance tests, causal claims and individual-level inferences are outside the implemented analysis.

## Automated verification

Commands ran from the repository root on macOS arm64, CPython 3.9.6. The existing virtual environment was retained.

| Command | Evidence |
| --- | --- |
| `UV_CACHE_DIR=.uv-cache uv pip install -r requirements-dev.txt` and `UV_CACHE_DIR=.uv-cache uv pip check` | QA dependencies installed; 49 installed packages compatible. Exact local versions in [constraints](../constraints.txt). |
| `.venv/bin/ruff check .` | All checks passed. |
| `.venv/bin/python -m pytest -q` | Nine tests cover all seven pages, three layers, tract selection and clearing, opacity, chart inputs, both download payloads, catalog filtering, documentation, key/integrity errors, geometry and release checksum. |
| `.venv/bin/python -m src.acquire --verify` | All three downloads matched the recorded raw hashes. Full rebuild matched the existing 140,786-byte snapshot byte for byte. |
| `.venv/bin/python -m src.acquire --offline --verify` | Same 242 features and SHA-256 `e06c389b326310ae3babda067cbfa243a39a9f904d158e81c988b0552d73c6b6`. |
| `.venv/bin/python scripts/check_links.py` | Online GET checks for source files, metadata, attribution and the official project website. The old Census copyright URL returned 404 and was replaced with the Bureau's citation guidance. |
| `curl -fsS http://127.0.0.1:8501/_stcore/health` | Local service returned `ok`. |
| `.venv/bin/python scripts/check_advisories.py` | Exit 1. PyPI listed advisories against 7 of 49 pinned releases. See security review below. |

Routine pytest does not require Census, map tiles, WordPress or the advisory service. The snapshot checks use real data. Synthetic cases in tests cover mismatched identifiers, inconsistent totals and duplicate records. The map event test uses a representative point inside an actual polygon. The download test inspects bytes at the Streamlit download widget boundary and compares every CSV field and the complete GeoJSON against the analytical data.

**Failures encountered.** The first package/link requests inside the network sandbox failed with DNS errors such as `[Errno 8] nodename nor servname provided, or not known`. Approved online retries succeeded. During test development the suite reported `2 failed, 7 passed`: the empty draft QA report triggered `AssertionError: assert ''` and a test spy attached to the module rather than the column download widget triggered `KeyError: 'sf-tract-statistics.csv'`. The report and test harness were corrected. Local pytest emits one urllib3 `NotOpenSSLWarning` because the system Python uses LibreSSL 2.8.3.

## Browser verification and limits

The live homepage displayed the tract plate. On Open Data, expanding the ethnicity entry showed the official file URL and 543,541 source rows; changing the module surfaced the corresponding PLANNED entry. The People page rendered OSM tiles with attribution. Zoom-in changed the displayed scale from 3 km to 1 km, dragging moved the viewport, and zoom-out restored the 3 km scale. A map click selected 06075020802 and displayed its tract statistics and nativity chart. Automated AppTest separately exercised selection, opacity and layer switching. The two export payloads were validated in memory; a browser save dialog, a full device/browser matrix, CDN outage behavior and GitHub-hosted Linux execution were not verified. Third-party chart toolbar actions are outside the automated regression suite.

## Security and privacy

Runtime inputs are public tract aggregates and geographic boundaries. The app exposes no individual records, upload control or credential entry. Source URLs are fixed, Streamlit binds to loopback, and usage telemetry is disabled. The release routine checks raw digests before parsing, avoids extracting untrusted ZIP paths and stages replacement of the validated snapshot on the same filesystem. The basemap provider receives ordinary tile requests including network information and viewport tiles. Its service is live, with no archival guarantee.

A working-tree scan for common private-key headers, AWS access IDs, GitHub tokens and API secret patterns found no matching files in project sources. `git check-ignore` confirmed coverage for raw files, .env, Streamlit secrets and the virtual environment. These checks do not establish absence of every secret or vulnerability.

PyPI returned active advisory records for Pillow 11.3.0, PyArrow 21.0.0, pytest 8.4.2, Requests 2.32.5, Streamlit 1.50.0, Tornado 6.5.10 and urllib3 2.6.3. Examples include Streamlit GHSA-7p48-42j8-8846 and PyArrow PYSEC-2026-113. The advisory command prints the complete IDs for each version. Exploitability in this local code path was not assessed. This review preserved the existing research runtime; treat a supported Python upgrade and dependency remediation as outstanding before public deployment.

## Technical decisions and maintenance

- Keep the stable processed file path. Store original input bytes in ignored `data/raw/` and review their manifest separately. Online rebuilds verify source identity, and offline checks provide deterministic analysis without tile requests.
- Use one CSV register for the public catalog and generated Markdown. Separate live cartographic context from research observations and proposed sources.
- Keep network-dependent checks opt-in. GitHub Actions installs dependencies, runs Ruff and pytest, and boots Streamlit with a loopback health check on Ubuntu/Python 3.11. No deployment step is present.
- Review changes to the catalog, hashes, date, exclusions, licenses, study universe, assumptions and links together for each new release.

**Files in this review.** Updated AGENTS.md, README.md, CHANGELOG.md, docs/data.md, src/acquire.py and pages/open_data.py. Added constraints.txt, requirements-dev.txt, data/provenance.json, data/data_catalog.csv, src/catalog.py, docs/DATA_CATALOG.md, docs/PROGRESS.md, docs/QA_REPORT.md, scripts/check_links.py, scripts/check_advisories.py, tests/test_governance.py and .github/workflows/ci.yml. Raw inputs and installed QA tools are local ignored files. The reviewed GeoJSON retained its original bytes.

**Next priorities.** First retest on a supported Python/OpenSSL stack and resolve dependency advisories. Next observe the first hosted CI run and add browser regression coverage for chart toolbars and download delivery. Then design percentage-uncertainty communication and select the first Environment data source with explicit licensing and spatial resolution.

**Learning topics.** Trace one GEOID from pipe-delimited input to GeoJSON, a pandas Series and a downloadable row. Compare a ratio of sums with an unweighted tract mean. Inspect why a zero denominator becomes missing. Distinguish feature coordinates from a tile display projection. Use a Shapely representative point to test polygon selection, SHA-256 to identify a release and pytest fixtures to isolate controlled faults.
