# Sharing an Atlas view

Choose a city, theme, indicator and optionally a tract. **Copy map link** copies the current view. If the browser blocks clipboard access, select and copy the displayed URL. Links from a local development server work on that server only.

The route identifies the theme. The query string contains the city registry key, the theme-scoped indicator ID, the period, the geographic boundary label and the data release ID. GEOIDs are eleven-character strings. The optional geoid parameter selects a tract. Legacy tract/boundary links from the city overview are also supported. A compact example is /people?city=sf&indicator=B19013_001E&geoid=06075010102. The copy control includes the dataset period, boundary and release automatically.

On entry or browser history navigation, a changed URL initializes both the category and the indicator before rendering widgets. Within the same view, widget and map selections update the canonical query only when needed. An incompatible or unknown tract clears the selection with a notice. An unavailable indicator, period or data release offers navigation back to the registered atlas. URLs specify public research settings. Credentials, opacity, pan position and zoom are outside the state format.

The release parameter identifies the public data snapshot (currently 1.0.0), separately from the website code. Atlas routes serve the available snapshot. For an earlier snapshot, consult the corresponding Git release and its manifests. A link alone does not archive observations.
