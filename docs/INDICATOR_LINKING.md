# From map to data

The keys of src/layers.py registry identify map indicators within a city and theme. For example, asset_count refers to the tree inventory in Environment and the municipal facility inventory in Opportunity. Each descriptor points to one registered dataset and field. The same keys feed the map, profile, data definition and CSV download.

About this indicator summarizes the unit, period and population. View definition and methodology reads the underlying manifest. View dataset and passport opens a focused Open Data view with the same city, theme, dataset, indicator, period, boundary, release and optional GEOID. Invalid combinations display a notice and a library link. Only registered public files are eligible.

CSV value is the plotted point estimate. In ACS files, estimate is the underlying published count or statistic; moe applies to that estimate in its own units, including when value is a derived percentage. The estimate_annotation column retains an open-ended interval such as $250,000+ alongside a blank numeric value. Import geoid as text. Blank values mean unavailable. Scope is explicit in each button and filename. The metadata JSON and dataset passport document definitions, units, source, limitations and licensing. The full library remains accessible separately.
