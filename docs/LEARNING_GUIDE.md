# Learning the website through its data

| Lesson | File and entry point | Input → output | Independent exercise |
|---|---|---|---|
| Project structure | app.py, st.navigation | Page path → views/ renderer. src/ contains shared logic, data/ contains observations, tests/ checks behavior and docs/ records decisions. | Trace /people to render_atlas. |
| Acquisition | src/collect_v1.py, collect | Official URLs and SHA-256 manifest → verified raw cache. | Find the LODES URL and its checksum without downloading it. |
| Pandas | src/backend.py, read_table | CSV → dataframe with string GEOIDs. | Select one tract and compare its numerator and denominator. |
| Geographic data | src/spatial_release.py, areas | Source geometry → EPSG:3310 clipped and unioned area in square meters. The runtime uses Shapely and PyProj directly. GeoPandas represents similar geometries as a GeoDataFrame with a CRS. | Explain why longitude and latitude cannot directly give square meters. |
| Census identifiers | src/visualization.py, tract_name | 06 + 075 + 010102 → CT 101.02. | Load a CSV twice and see what an integer conversion does to the first zero. |
| Statistics | src/backend.py, compare_share_methods | Matched counts → ratio of sums and mean tract percentage. County medians are published county values. An MOE accompanies an estimate; blank values can indicate a missing or bounded estimate. | Compare the two results for 1/2 and 1/8, then inspect a bounded median. |
| Map rendering | src/visualization.py, demographic_map | Polygon plus indicator → color, tooltip and theme-specific selection. | Find where fill opacity for a selected polygon is set. |
| Streamlit | src/atlas_page.py, controls and interactive_map | Widget or map event → session state and rerender. | Trace how clearing a tract closes the popup. |
| Testing | tests/test_acceptance_repairs.py and tests/test_website.py | Published inputs and actions → assertions on exports and display. | Explain why the median interval tests check both label and blank numeric value. |
| Reproducibility | scripts/audit_frozen_data.py, acs_checks | Raw Summary Files → independent verification of published rows. | Compare the period, geography and checksum in a downloaded passport with its manifest. |

## Trace the final candidate

- **City navigation.** In src/explore.py follow CITIES, city_query and theme_links through views/explore.py and views/city.py. Exercise: identify why a photograph can appear for Oakland while its Atlas remains unavailable.
- **Atlas state.** In src/atlas_page.py trace controls → render_atlas → interactive_map. Follow the incoming boundary and GEOID to src/visualization.py and src/atlas_theme.py. The selected geometry, legend, marker and applicable comparison share a theme palette. Exercise: predict the state after switching from the facilities layer to the native 2020 jobs layer.
- **Standardization.** src/acquire.py assemble and src/spatial_release.py transit/areas match identifiers or geometry. src/acs_release.py acs_value handles Census sentinel values. A blank estimate and zero residents have different meanings.
- **Editorial views.** src/editorial.py library_figure builds cached publication previews; views/research.py draws the two statistics returned by compare_share_methods. Look up a numerator, denominator and geography before interpreting either value.
- **Startup and deployment.** app.py registers nine routes via st.navigation. Use WEBSITE_HANDOFF.md to reproduce the local launch, and WEBSITE_DEPLOYMENT.md to plan a controlled target-host test. Exercise: list which files a browser request reads and which upstream inputs belong only to reproduction.

## Reproduce a displayed result

In Research choose Foreign-born share, download the ZIP and open inputs.csv with the geoid column read as text. Run reproduce.py, then find the unmapped rows and the mapped row with zero population. Explain why each was excluded and why a missing polygon alone does not disqualify a populated tract. Compare the two unrounded percentages before rounding the difference. The relevant functions are case_data and case_package in src/research_case.py.
