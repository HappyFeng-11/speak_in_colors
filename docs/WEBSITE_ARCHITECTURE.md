# Website architecture

A visitor opens a URL. Streamlit runs app.py on the host, routes the request to views/, and maintains widget state for the browser session. The three Atlas pages call src/atlas_page.py. src/layers.py resolves each indicator to its dataset, measure, units and labels. src/backend.py reads versioned local files and caches tables and metadata by modification time.

Selecting CT 101.02 provides the text key 06075010102. The layer's native geometry determines which polygon collection to display. Folium supplies Leaflet geometry, scale and attribution. A map click returns coordinates through streamlit-folium. The page resolves the containing polygon and updates the same selector. The selected row supplies the popup, profile and Plotly distribution marker. Switching between incompatible vintages clears the selection.

Open Data builds downloads from data/ and its manifests. Research uses the same population table and method comparison as the Atlas. Building from upstream sources is a separate developer workflow. Raw files remain in ignored data/raw/. Routine browser visits require only the published files. See [the data catalog](DATA_CATALOG.md) for sources, CRS, exclusions and reproduction commands. Tests cover calculations, source contracts, page navigation and widget transitions.

The public city route is /city?city=sf. Explore and City Overview use the same keyed City record and cached photograph; CSS selects the card or banner crop. Atlas breadcrumbs link back to that record. The view modules live in views/ because a top-level pages/ directory activates Streamlit's legacy multipage bootstrap on first direct visits.

Final RC: Research draws a shared-axis chart from the existing compare_share_methods result. Open Data uses a single query for source catalog and indicator results, source-file modification times for thumbnail caching, and one prepared ZIP in session state. Changing package discards that selection's prepared payload. src/atlas_theme.py centralizes tract selection fill and outline for maps, legends and charts.

## V1.1 research flows

A changed Atlas URL initializes registered widgets, which then synchronize the URL as the visitor works. src/indicator_access.py resolves scoped layer IDs and prepares extracts. src/indicator_ui.py presents the same definitions and downloads in Atlas and Open Data. Geographic compatibility is checked before restoring selection. src/research_case.py pivots the historical release into the case input table; the chart and downloadable case both use that table.

2026-11-28 · Production follows main on Community Cloud. To roll back this release, restore the tracked tree from the preceding production revision 63d9d54 in a new forward commit, push after verifying the tree, and recheck anonymous access. Preserve both release tags.
