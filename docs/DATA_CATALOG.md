# Data catalog

The CSV register drives this document and the Open Data page. VERIFIED entries have passed their stated checks. UNDER REVIEW means acquisition has started and validation is incomplete. PLANNED entries describe future work. DEPRECATED entries identify retired versions. 
Public distribution decisions are listed in [the release inventory](audit/release-data.csv).

Retrieval and processing dates use America/Los_Angeles. Input and output hashes are in [the baseline manifest](../data/provenance.json), [the ACS supplement manifest](../data/acs_indicators.json), and [the local datasets manifest](../data/local_indicators.json).

## People

### Hispanic or Latino origin · VERIFIED

Total resident population and Hispanic or Latino residents of any race.

- **Provider** U.S. Census Bureau
- **Source** [Official source](https://www2.census.gov/programs-surveys/acs/summary_file/2023/table-based-SF/data/5YRData/acsdt5y2023-b03003.dat)
- **Release** 2019–2023 ACS five-year detailed tables
- **Retrieved** 2026-11-26
- **Processed** 2026-11-26
- **Coverage** United States and Puerto Rico to San Francisco County, CA (06075)
- **Unit** Census tract in the county extract; nationwide source includes multiple geographic levels
- **Variables** B03003_001E/M, B03003_003E/M
- **Original** data/raw/acsdt5y2023-b03003.dat
- **Output** data/tracts.geojson
- **Format** Pipe-delimited DAT to GeoJSON properties
- **Crs** Tabular input; joined by GEOID to WGS 84 longitude/latitude
- **Records** 543,541 source rows → 244 county tract rows → 242 mapped.
- **Exclusions** Two zero-population records lack a cartographic polygon: 06075990100 and 06075990200.
- **License** U.S. government public-domain data. Cite U.S. Census Bureau, table, vintage and access date.
- **Method** Filter GEO_ID prefix 1400000US06075; verify unique GEOIDs and equal totals across both tables; attach estimates and published MOEs.
- **Limitations** Sampling uncertainty; count MOEs represent 90% confidence. Five-year period estimates.
- **Frequency** Annual release; this study pins the 2023 vintage.
- **Reproduce** .venv/bin/python -m src.acquire --verify

### Nativity and citizenship · VERIFIED

Foreign-born residents and a total-population cross-check.

- **Provider** U.S. Census Bureau
- **Source** [Official source](https://www2.census.gov/programs-surveys/acs/summary_file/2023/table-based-SF/data/5YRData/acsdt5y2023-b05002.dat)
- **Release** 2019–2023 ACS five-year detailed tables
- **Retrieved** 2026-11-26
- **Processed** 2026-11-26
- **Coverage** United States and Puerto Rico to San Francisco County, CA (06075)
- **Unit** Census tract in the county extract; nationwide source includes multiple geographic levels
- **Variables** B05002_001E, B05002_013E/M
- **Original** data/raw/acsdt5y2023-b05002.dat
- **Output** data/tracts.geojson
- **Format** Pipe-delimited DAT to GeoJSON properties
- **Crs** Tabular input; joined by GEOID to WGS 84 longitude/latitude
- **Records** 299,147 source rows → 244 county tract rows → 242 mapped.
- **Exclusions** Two zero-population records lack a cartographic polygon: 06075990100 and 06075990200.
- **License** U.S. government public-domain data. Cite U.S. Census Bureau, table, vintage and access date.
- **Method** Filter GEO_ID prefix 1400000US06075; verify unique GEOIDs and equal totals across both tables; attach estimates and published MOEs.
- **Limitations** Sampling uncertainty; count MOEs represent 90% confidence. Five-year period estimates.
- **Frequency** Annual release; this study pins the 2023 vintage.
- **Reproduce** .venv/bin/python -m src.acquire --verify

### California tract boundaries · VERIFIED

Generalized 2023 Census tract polygons for thematic mapping.

- **Provider** U.S. Census Bureau
- **Source** [Official source](https://www2.census.gov/geo/tiger/GENZ2023/kml/cb_2023_06_tract_500k.zip)
- **Release** GENZ2023, 1:500,000
- **Retrieved** 2026-11-26
- **Processed** 2026-11-26
- **Coverage** California to San Francisco County
- **Unit** Census tract, 1:500,000 cartographic scale
- **Variables** GEOID, KML polygon rings
- **Original** data/raw/cb_2023_06_tract_500k.zip
- **Output** data/tracts.geojson
- **Format** ZIP containing KML and ISO metadata to GeoJSON MultiPolygon
- **Crs** KML WGS 84 geographic longitude, latitude → GeoJSON longitude, latitude (OGC:CRS84)
- **Records** 9,109 California placemarks → 242 county polygons → 242 joined features.
- **Exclusions** Other California counties filtered; all 242 county polygons matched both tables.
- **License** Public-domain U.S. Census Bureau cartographic boundary file. Cite year and scale.
- **Method** Select 06075 prefix, retain polygon components and rings, drop altitude. No reprojection.
- **Limitations** Generalized coastlines and boundaries; unsuitable for parcel analysis.
- **Frequency** Annual release; this study pins the 2023 vintage.
- **Reproduce** .venv/bin/python -m src.acquire --verify

### San Francisco demographic atlas · VERIFIED

Processed tract features and downloadable statistics used by the People module.

- **Provider** Speak In Colors, derived from U.S. Census Bureau sources
- **Source** [Official source](https://www2.census.gov/programs-surveys/acs/summary_file/2023/table-based-SF/data/5YRData/acsdt5y2023-b03003.dat)
- **Release** Phase 1 / ACS 2019–2023 with GENZ2023
- **Retrieved** 2026-11-26
- **Processed** 2026-11-26
- **Coverage** San Francisco County
- **Unit** Census tract
- **Variables** B03003_001E/M, B03003_003E/M, B05002_001E, B05002_013E/M; calculated percentages
- **Original** Three Census inputs listed above
- **Output** data/tracts.geojson; CSV generated in memory on Open Data
- **Format** GeoJSON; UTF-8 CSV
- **Crs** GeoJSON WGS 84 longitude/latitude (OGC:CRS84); CSV nonspatial
- **Records** 244 ACS tract IDs + 242 boundary IDs → 242 features and CSV rows; 241 defined values per share.
- **Exclusions** Two zero-population records lack a cartographic polygon: 06075990100 and 06075990200.
- **License** U.S. government public-domain data. Cite U.S. Census Bureau, table, vintage and access date.
- **Method** One-to-one GEOID join. Group estimate / positive total × 100. Preserve missing shares; map all polygons and omit missing observations from the relevant histogram.
- **Limitations** One mapped zero-population tract. No percentage MOEs or significance tests. See source entries for all three upstream endpoints.
- **Frequency** Annual release; this study pins the 2023 vintage.
- **Reproduce** .venv/bin/python -m src.acquire --verify

### OpenStreetMap reference tiles · VERIFIED

Live street basemap beneath the tract overlay.

- **Provider** OpenStreetMap contributors / OpenStreetMap Foundation
- **Source** [Official source](https://tile.openstreetmap.org/{z}/{x}/{y}.png)
- **Release** Live standard raster tiles; exact revision unknown
- **Retrieved** On demand; exact individual tile timestamps unknown
- **Processed** Not processed
- **Coverage** Global, initially centered on San Francisco
- **Unit** 256-pixel web tiles by zoom/x/y
- **Variables** Not applicable
- **Original** Live tile endpoint; browser cache only
- **Output** Rendered basemap; no repository dataset
- **Format** PNG XYZ tiles
- **Crs** Web Mercator (EPSG:3857) tile grid; Leaflet projects overlay for display
- **Records** Viewport-dependent tile requests; fixed row count not applicable.
- **Exclusions** No tiles included in Census exports.
- **License** OSM database ODbL. Display © OpenStreetMap contributors with a copyright link; follow OSMF tile usage policy.
- **Method** Leaflet requests tiles as the user pans or zooms.
- **Limitations** Best-effort service; tiles and cartography may change independently of the frozen analytical data.
- **Frequency** Continuously updated; cache according to tile service headers.
- **Reproduce** Open People with network access. Historical tile rendering is not pinned.

### Race & Ethnicity · ACS B03002 · VERIFIED

Hispanic or Latino Origin by Race

- **Provider** U.S. Census Bureau
- **Source** [Official source](https://www2.census.gov/programs-surveys/acs/summary_file/2023/table-based-SF/data/5YRData/acsdt5y2023-b03002.dat)
- **Release** 2019–2023
- **Retrieved** 2026-11-27
- **Processed** 2026-11-27
- **Coverage** San Francisco County
- **Unit** Census tract and San Francisco County
- **Variables** B03002_001E, B03002_003E, B03002_004E, B03002_005E, B03002_006E, B03002_007E, B03002_008E, B03002_009E, B03002_012E
- **Original** data/raw/acs2023/acsdt5y2023-b03002.dat
- **Output** data/acs_indicators.csv, data/acs_indicators.json
- **Format** CSV and JSON
- **Crs** Nonspatial; tract IDs link to GENZ2023 CRS84
- **Records** 543,541 source rows → 243 published geographies.
- **Exclusions** Two zero-population water tracts excluded to match the atlas. See the manifest for missing values.
- **License** U.S. government public domain
- **Method** Join by GEOID and retain official county rows, estimates and 90% MOEs.
- **Limitations** Shares are descriptive. MOEs apply to published estimates, not derived shares.
- **Frequency** Annual; pinned to the 2023 five-year release.
- **Reproduce** .venv-next/bin/python -m src.acs_release --verify

### Nativity · ACS B05002 · VERIFIED

Place of Birth by Nativity and Citizenship Status

- **Provider** U.S. Census Bureau
- **Source** [Official source](https://www2.census.gov/programs-surveys/acs/summary_file/2023/table-based-SF/data/5YRData/acsdt5y2023-b05002.dat)
- **Release** 2019–2023
- **Retrieved** 2026-11-27
- **Processed** 2026-11-27
- **Coverage** San Francisco County
- **Unit** Census tract and San Francisco County
- **Variables** B05002_001E, B05002_002E, B05002_013E, B05002_014E, B05002_021E
- **Original** data/raw/acs2023/acsdt5y2023-b05002.dat
- **Output** data/acs_indicators.csv, data/acs_indicators.json
- **Format** CSV and JSON
- **Crs** Nonspatial; tract IDs link to GENZ2023 CRS84
- **Records** 299,147 source rows → 243 published geographies.
- **Exclusions** Two zero-population water tracts excluded to match the atlas. See the manifest for missing values.
- **License** U.S. government public domain
- **Method** Join by GEOID and retain official county rows, estimates and 90% MOEs.
- **Limitations** Shares are descriptive. MOEs apply to published estimates, not derived shares.
- **Frequency** Annual; pinned to the 2023 five-year release.
- **Reproduce** .venv-next/bin/python -m src.acs_release --verify

### Language · ACS C16001 · VERIFIED

Language Spoken at Home for the Population 5 Years and Over

- **Provider** U.S. Census Bureau
- **Source** [Official source](https://www2.census.gov/programs-surveys/acs/summary_file/2023/table-based-SF/data/5YRData/acsdt5y2023-c16001.dat)
- **Release** 2019–2023
- **Retrieved** 2026-11-27
- **Processed** 2026-11-27
- **Coverage** San Francisco County
- **Unit** Census tract and San Francisco County
- **Variables** C16001_001E, C16001_002E, C16001_003E, C16001_004E, C16001_005E, C16001_006E, C16001_007E, C16001_008E, C16001_009E, C16001_010E, C16001_011E, C16001_012E, C16001_013E, C16001_014E, C16001_015E, C16001_016E, C16001_017E, C16001_018E, C16001_019E, C16001_020E, C16001_021E, C16001_022E, C16001_023E, C16001_024E, C16001_025E, C16001_026E, C16001_027E, C16001_028E, C16001_029E, C16001_030E, C16001_031E, C16001_032E, C16001_033E, C16001_034E, C16001_035E, C16001_036E, C16001_037E, C16001_038E
- **Original** data/raw/acs2023/acsdt5y2023-c16001.dat
- **Output** data/acs_indicators.csv, data/acs_indicators.json
- **Format** CSV and JSON
- **Crs** Nonspatial; tract IDs link to GENZ2023 CRS84
- **Records** 299,147 source rows → 243 published geographies.
- **Exclusions** Two zero-population water tracts excluded to match the atlas. See the manifest for missing values.
- **License** U.S. government public domain
- **Method** Join by GEOID and retain official county rows, estimates and 90% MOEs.
- **Limitations** Shares are descriptive. MOEs apply to published estimates, not derived shares.
- **Frequency** Annual; pinned to the 2023 five-year release.
- **Reproduce** .venv-next/bin/python -m src.acs_release --verify

### Population · ACS B01001 · VERIFIED

Sex by Age

- **Provider** U.S. Census Bureau
- **Source** [Official source](https://www2.census.gov/programs-surveys/acs/summary_file/2023/table-based-SF/data/5YRData/acsdt5y2023-b01001.dat)
- **Release** 2019–2023
- **Retrieved** 2026-11-27
- **Processed** 2026-11-27
- **Coverage** San Francisco County
- **Unit** Census tract and San Francisco County
- **Variables** B01001_001E, B01001_002E, B01001_003E, B01001_004E, B01001_005E, B01001_006E, B01001_007E, B01001_008E, B01001_009E, B01001_010E, B01001_011E, B01001_012E, B01001_013E, B01001_014E, B01001_015E, B01001_016E, B01001_017E, B01001_018E, B01001_019E, B01001_020E, B01001_021E, B01001_022E, B01001_023E, B01001_024E, B01001_025E, B01001_026E, B01001_027E, B01001_028E, B01001_029E, B01001_030E, B01001_031E, B01001_032E, B01001_033E, B01001_034E, B01001_035E, B01001_036E, B01001_037E, B01001_038E, B01001_039E, B01001_040E, B01001_041E, B01001_042E, B01001_043E, B01001_044E, B01001_045E, B01001_046E, B01001_047E, B01001_048E, B01001_049E
- **Original** data/raw/acs2023/acsdt5y2023-b01001.dat
- **Output** data/acs_indicators.csv, data/acs_indicators.json
- **Format** CSV and JSON
- **Crs** Nonspatial; tract IDs link to GENZ2023 CRS84
- **Records** 616,634 source rows → 243 published geographies.
- **Exclusions** Two zero-population water tracts excluded to match the atlas. See the manifest for missing values.
- **License** U.S. government public domain
- **Method** Join by GEOID and retain official county rows, estimates and 90% MOEs.
- **Limitations** Shares are descriptive. MOEs apply to published estimates, not derived shares.
- **Frequency** Annual; pinned to the 2023 five-year release.
- **Reproduce** .venv-next/bin/python -m src.acs_release --verify

### Income & Poverty · ACS B19013 · VERIFIED

Median Household Income in the Past 12 Months (in 2023 Inflation-Adjusted Dollars)

- **Provider** U.S. Census Bureau
- **Source** [Official source](https://www2.census.gov/programs-surveys/acs/summary_file/2023/table-based-SF/data/5YRData/acsdt5y2023-b19013.dat)
- **Release** 2019–2023
- **Retrieved** 2026-11-27
- **Processed** 2026-11-27
- **Coverage** San Francisco County
- **Unit** Census tract and San Francisco County
- **Variables** B19013_001E
- **Original** data/raw/acs2023/acsdt5y2023-b19013.dat
- **Output** data/acs_indicators.csv, data/acs_indicators.json
- **Format** CSV and JSON
- **Crs** Nonspatial; tract IDs link to GENZ2023 CRS84
- **Records** 543,541 source rows → 243 published geographies.
- **Exclusions** Two zero-population water tracts excluded to match the atlas. See the manifest for missing values.
- **License** U.S. government public domain
- **Method** Join by GEOID and retain official county rows, estimates and 90% MOEs.
- **Limitations** Shares are descriptive. MOEs apply to published estimates, not derived shares.
- **Frequency** Annual; pinned to the 2023 five-year release.
- **Reproduce** .venv-next/bin/python -m src.acs_release --verify

### Income & Poverty · ACS B17001 · VERIFIED

Poverty Status in the Past 12 Months by Sex by Age

- **Provider** U.S. Census Bureau
- **Source** [Official source](https://www2.census.gov/programs-surveys/acs/summary_file/2023/table-based-SF/data/5YRData/acsdt5y2023-b17001.dat)
- **Release** 2019–2023
- **Retrieved** 2026-11-27
- **Processed** 2026-11-27
- **Coverage** San Francisco County
- **Unit** Census tract and San Francisco County
- **Variables** B17001_001E, B17001_002E
- **Original** data/raw/acs2023/acsdt5y2023-b17001.dat
- **Output** data/acs_indicators.csv, data/acs_indicators.json
- **Format** CSV and JSON
- **Crs** Nonspatial; tract IDs link to GENZ2023 CRS84
- **Records** 299,147 source rows → 243 published geographies.
- **Exclusions** Two zero-population water tracts excluded to match the atlas. See the manifest for missing values.
- **License** U.S. government public domain
- **Method** Join by GEOID and retain official county rows, estimates and 90% MOEs.
- **Limitations** Shares are descriptive. MOEs apply to published estimates, not derived shares.
- **Frequency** Annual; pinned to the 2023 five-year release.
- **Reproduce** .venv-next/bin/python -m src.acs_release --verify

### Education · ACS B15003 · VERIFIED

Educational Attainment for the Population 25 Years and Over

- **Provider** U.S. Census Bureau
- **Source** [Official source](https://www2.census.gov/programs-surveys/acs/summary_file/2023/table-based-SF/data/5YRData/acsdt5y2023-b15003.dat)
- **Release** 2019–2023
- **Retrieved** 2026-11-27
- **Processed** 2026-11-27
- **Coverage** San Francisco County
- **Unit** Census tract and San Francisco County
- **Variables** B15003_001E, B15003_016E, B15003_017E, B15003_018E, B15003_019E, B15003_020E, B15003_021E, B15003_022E, B15003_023E, B15003_024E, B15003_025E
- **Original** data/raw/acs2023/acsdt5y2023-b15003.dat
- **Output** data/acs_indicators.csv, data/acs_indicators.json
- **Format** CSV and JSON
- **Crs** Nonspatial; tract IDs link to GENZ2023 CRS84
- **Records** 543,541 source rows → 243 published geographies.
- **Exclusions** Two zero-population water tracts excluded to match the atlas. See the manifest for missing values.
- **License** U.S. government public domain
- **Method** Join by GEOID and retain official county rows, estimates and 90% MOEs.
- **Limitations** Shares are descriptive. MOEs apply to published estimates, not derived shares.
- **Frequency** Annual; pinned to the 2023 five-year release.
- **Reproduce** .venv-next/bin/python -m src.acs_release --verify

### Housing · ACS B25003 · VERIFIED

Tenure

- **Provider** U.S. Census Bureau
- **Source** [Official source](https://www2.census.gov/programs-surveys/acs/summary_file/2023/table-based-SF/data/5YRData/acsdt5y2023-b25003.dat)
- **Release** 2019–2023
- **Retrieved** 2026-11-27
- **Processed** 2026-11-27
- **Coverage** San Francisco County
- **Unit** Census tract and San Francisco County
- **Variables** B25003_001E, B25003_002E, B25003_003E
- **Original** data/raw/acs2023/acsdt5y2023-b25003.dat
- **Output** data/acs_indicators.csv, data/acs_indicators.json
- **Format** CSV and JSON
- **Crs** Nonspatial; tract IDs link to GENZ2023 CRS84
- **Records** 616,634 source rows → 243 published geographies.
- **Exclusions** Two zero-population water tracts excluded to match the atlas. See the manifest for missing values.
- **License** U.S. government public domain
- **Method** Join by GEOID and retain official county rows, estimates and 90% MOEs.
- **Limitations** Shares are descriptive. MOEs apply to published estimates, not derived shares.
- **Frequency** Annual; pinned to the 2023 five-year release.
- **Reproduce** .venv-next/bin/python -m src.acs_release --verify

### Housing · ACS B25064 · VERIFIED

Median Gross Rent (Dollars)

- **Provider** U.S. Census Bureau
- **Source** [Official source](https://www2.census.gov/programs-surveys/acs/summary_file/2023/table-based-SF/data/5YRData/acsdt5y2023-b25064.dat)
- **Release** 2019–2023
- **Retrieved** 2026-11-27
- **Processed** 2026-11-27
- **Coverage** San Francisco County
- **Unit** Census tract and San Francisco County
- **Variables** B25064_001E
- **Original** data/raw/acs2023/acsdt5y2023-b25064.dat
- **Output** data/acs_indicators.csv, data/acs_indicators.json
- **Format** CSV and JSON
- **Crs** Nonspatial; tract IDs link to GENZ2023 CRS84
- **Records** 543,541 source rows → 243 published geographies.
- **Exclusions** Two zero-population water tracts excluded to match the atlas. See the manifest for missing values.
- **License** U.S. government public domain
- **Method** Join by GEOID and retain official county rows, estimates and 90% MOEs.
- **Limitations** Shares are descriptive. MOEs apply to published estimates, not derived shares.
- **Frequency** Annual; pinned to the 2023 five-year release.
- **Reproduce** .venv-next/bin/python -m src.acs_release --verify

### Commuting · ACS B08301 · VERIFIED

Means of Transportation to Work

- **Provider** U.S. Census Bureau
- **Source** [Official source](https://www2.census.gov/programs-surveys/acs/summary_file/2023/table-based-SF/data/5YRData/acsdt5y2023-b08301.dat)
- **Release** 2019–2023
- **Retrieved** 2026-11-27
- **Processed** 2026-11-27
- **Coverage** San Francisco County
- **Unit** Census tract and San Francisco County
- **Variables** B08301_001E, B08301_003E, B08301_004E, B08301_010E, B08301_018E, B08301_019E, B08301_020E, B08301_021E
- **Original** data/raw/acs2023/acsdt5y2023-b08301.dat
- **Output** data/acs_indicators.csv, data/acs_indicators.json
- **Format** CSV and JSON
- **Crs** Nonspatial; tract IDs link to GENZ2023 CRS84
- **Records** 616,634 source rows → 243 published geographies.
- **Exclusions** Two zero-population water tracts excluded to match the atlas. See the manifest for missing values.
- **License** U.S. government public domain
- **Method** Join by GEOID and retain official county rows, estimates and 90% MOEs.
- **Limitations** Shares are descriptive. MOEs apply to published estimates, not derived shares.
- **Frequency** Annual; pinned to the 2023 five-year release.
- **Reproduce** .venv-next/bin/python -m src.acs_release --verify

### Commuting · ACS B08303 · VERIFIED

Travel Time to Work

- **Provider** U.S. Census Bureau
- **Source** [Official source](https://www2.census.gov/programs-surveys/acs/summary_file/2023/table-based-SF/data/5YRData/acsdt5y2023-b08303.dat)
- **Release** 2019–2023
- **Retrieved** 2026-11-27
- **Processed** 2026-11-27
- **Coverage** San Francisco County
- **Unit** Census tract and San Francisco County
- **Variables** B08303_001E, B08303_002E, B08303_003E, B08303_004E, B08303_005E, B08303_006E, B08303_007E, B08303_008E, B08303_009E, B08303_010E, B08303_011E, B08303_012E, B08303_013E
- **Original** data/raw/acs2023/acsdt5y2023-b08303.dat
- **Output** data/acs_indicators.csv, data/acs_indicators.json
- **Format** CSV and JSON
- **Crs** Nonspatial; tract IDs link to GENZ2023 CRS84
- **Records** 616,634 source rows → 243 published geographies.
- **Exclusions** Two zero-population water tracts excluded to match the atlas. See the manifest for missing values.
- **License** U.S. government public domain
- **Method** Join by GEOID and retain official county rows, estimates and 90% MOEs.
- **Limitations** Shares are descriptive. MOEs apply to published estimates, not derived shares.
- **Frequency** Annual; pinned to the 2023 five-year release.
- **Reproduce** .venv-next/bin/python -m src.acs_release --verify

### Race & Ethnicity · ACS B02001 · VERIFIED

Race

- **Provider** U.S. Census Bureau
- **Source** [Official source](https://www2.census.gov/programs-surveys/acs/summary_file/2023/table-based-SF/data/5YRData/acsdt5y2023-b02001.dat)
- **Release** 2019–2023
- **Retrieved** 2026-11-27
- **Processed** 2026-11-27
- **Coverage** San Francisco County
- **Unit** Census tract and San Francisco County
- **Variables** B02001_001E, B02001_002E, B02001_003E, B02001_004E, B02001_005E, B02001_006E, B02001_007E, B02001_008E, B02001_009E, B02001_010E
- **Original** data/raw/v1/acsdt5y2023-b02001.dat
- **Output** data/acs_extended.csv and data/acs_extended.json
- **Format** CSV and JSON
- **Crs** Nonspatial; tract IDs link to GENZ2023 CRS84
- **Records** 616634 source records; 243 output geographies.
- **Exclusions** Two zero-population water tracts excluded to match the atlas. See the manifest for missing values.
- **License** U.S. government public domain
- **Method** Join by GEOID and retain official county rows, estimates and 90% MOEs.
- **Limitations** Shares are descriptive. MOEs apply to published estimates, not derived shares.
- **Frequency** Annual; pinned to the 2023 five-year release.
- **Reproduce** .venv-next/bin/python -m src.extended_acs --verify

### Race & Ethnicity · ACS B02015 · VERIFIED

Asian Alone by Selected Groups

- **Provider** U.S. Census Bureau
- **Source** [Official source](https://www2.census.gov/programs-surveys/acs/summary_file/2023/table-based-SF/data/5YRData/acsdt5y2023-b02015.dat)
- **Release** 2019–2023
- **Retrieved** 2026-11-27
- **Processed** 2026-11-27
- **Coverage** San Francisco County
- **Unit** Census tract and San Francisco County
- **Variables** B02015_001E, B02015_002E, B02015_003E, B02015_004E, B02015_005E, B02015_006E, B02015_007E, B02015_008E, B02015_009E, B02015_010E, B02015_011E, B02015_012E, B02015_013E, B02015_014E, B02015_015E, B02015_016E, B02015_017E, B02015_018E, B02015_019E, B02015_020E, B02015_021E, B02015_022E, B02015_023E, B02015_024E, B02015_025E
- **Original** data/raw/v1/acsdt5y2023-b02015.dat
- **Output** data/acs_extended.csv and data/acs_extended.json
- **Format** CSV and JSON
- **Crs** Nonspatial; tract IDs link to GENZ2023 CRS84
- **Records** 299147 source records; 243 output geographies.
- **Exclusions** Two zero-population water tracts excluded to match the atlas. See the manifest for missing values.
- **License** U.S. government public domain
- **Method** Join by GEOID and retain official county rows, estimates and 90% MOEs.
- **Limitations** Shares are descriptive. MOEs apply to published estimates, not derived shares.
- **Frequency** Annual; pinned to the 2023 five-year release.
- **Reproduce** .venv-next/bin/python -m src.extended_acs --verify

### Race & Ethnicity · ACS B03001 · VERIFIED

Hispanic or Latino Origin by Specific Origin

- **Provider** U.S. Census Bureau
- **Source** [Official source](https://www2.census.gov/programs-surveys/acs/summary_file/2023/table-based-SF/data/5YRData/acsdt5y2023-b03001.dat)
- **Release** 2019–2023
- **Retrieved** 2026-11-27
- **Processed** 2026-11-27
- **Coverage** San Francisco County
- **Unit** Census tract and San Francisco County
- **Variables** B03001_001E, B03001_002E, B03001_003E, B03001_004E, B03001_005E, B03001_006E, B03001_007E, B03001_008E, B03001_009E, B03001_010E, B03001_011E, B03001_012E, B03001_013E, B03001_014E, B03001_015E, B03001_016E, B03001_017E, B03001_018E, B03001_019E, B03001_020E, B03001_021E, B03001_022E, B03001_023E, B03001_024E, B03001_025E, B03001_026E, B03001_027E, B03001_028E
- **Original** data/raw/v1/acsdt5y2023-b03001.dat
- **Output** data/acs_extended.csv and data/acs_extended.json
- **Format** CSV and JSON
- **Crs** Nonspatial; tract IDs link to GENZ2023 CRS84
- **Records** 299147 source records; 243 output geographies.
- **Exclusions** Two zero-population water tracts excluded to match the atlas. See the manifest for missing values.
- **License** U.S. government public domain
- **Method** Join by GEOID and retain official county rows, estimates and 90% MOEs.
- **Limitations** Shares are descriptive. MOEs apply to published estimates, not derived shares.
- **Frequency** Annual; pinned to the 2023 five-year release.
- **Reproduce** .venv-next/bin/python -m src.extended_acs --verify

### Nativity · ACS B05006 · VERIFIED

Place of Birth for the Foreign-Born Population in the United States

- **Provider** U.S. Census Bureau
- **Source** [Official source](https://www2.census.gov/programs-surveys/acs/summary_file/2023/table-based-SF/data/5YRData/acsdt5y2023-b05006.dat)
- **Release** 2019–2023
- **Retrieved** 2026-11-27
- **Processed** 2026-11-27
- **Coverage** San Francisco County
- **Unit** Census tract and San Francisco County
- **Variables** B05006_001E, B05006_002E, B05006_003E, B05006_004E, B05006_005E, B05006_006E, B05006_007E, B05006_008E, B05006_009E, B05006_010E, B05006_011E, B05006_012E, B05006_013E, B05006_014E, B05006_015E, B05006_016E, B05006_017E, B05006_018E, B05006_019E, B05006_020E, B05006_021E, B05006_022E, B05006_023E, B05006_024E, B05006_025E, B05006_026E
- **Original** data/raw/v1/acsdt5y2023-b05006.dat
- **Output** data/acs_extended.csv and data/acs_extended.json
- **Format** CSV and JSON
- **Crs** Nonspatial; tract IDs link to GENZ2023 CRS84
- **Records** 295436 source records; 243 output geographies.
- **Exclusions** Two zero-population water tracts excluded to match the atlas. See the manifest for missing values.
- **License** U.S. government public domain
- **Method** Join by GEOID and retain official county rows, estimates and 90% MOEs.
- **Limitations** Shares are descriptive. MOEs apply to published estimates, not derived shares.
- **Frequency** Annual; pinned to the 2023 five-year release.
- **Reproduce** .venv-next/bin/python -m src.extended_acs --verify

### Nativity · ACS B05007 · VERIFIED

Place of Birth by Year of Entry by Citizenship Status for the Foreign-Born Population

- **Provider** U.S. Census Bureau
- **Source** [Official source](https://www2.census.gov/programs-surveys/acs/summary_file/2023/table-based-SF/data/5YRData/acsdt5y2023-b05007.dat)
- **Release** 2019–2023
- **Retrieved** 2026-11-27
- **Processed** 2026-11-27
- **Coverage** San Francisco County
- **Unit** Census tract and San Francisco County
- **Variables** B05007_001E, B05007_002E, B05007_003E, B05007_004E, B05007_005E, B05007_006E, B05007_007E, B05007_008E, B05007_009E, B05007_010E, B05007_011E, B05007_012E, B05007_013E, B05007_014E, B05007_015E, B05007_016E, B05007_017E, B05007_018E, B05007_019E, B05007_020E, B05007_021E
- **Original** data/raw/v1/acsdt5y2023-b05007.dat
- **Output** data/acs_extended.csv and data/acs_extended.json
- **Format** CSV and JSON
- **Crs** Nonspatial; tract IDs link to GENZ2023 CRS84
- **Records** 299147 source records; 243 output geographies.
- **Exclusions** Two zero-population water tracts excluded to match the atlas. See the manifest for missing values.
- **License** U.S. government public domain
- **Method** Join by GEOID and retain official county rows, estimates and 90% MOEs.
- **Limitations** Shares are descriptive. MOEs apply to published estimates, not derived shares.
- **Frequency** Annual; pinned to the 2023 five-year release.
- **Reproduce** .venv-next/bin/python -m src.extended_acs --verify

### Language · ACS B16002 · VERIFIED

Detailed Household Language by Household Limited English Speaking Status

- **Provider** U.S. Census Bureau
- **Source** [Official source](https://www2.census.gov/programs-surveys/acs/summary_file/2023/table-based-SF/data/5YRData/acsdt5y2023-b16002.dat)
- **Release** 2019–2023
- **Retrieved** 2026-11-27
- **Processed** 2026-11-27
- **Coverage** San Francisco County
- **Unit** Census tract and San Francisco County
- **Variables** B16002_001E, B16002_002E, B16002_003E, B16002_004E, B16002_005E, B16002_006E, B16002_007E, B16002_008E, B16002_009E, B16002_010E, B16002_011E, B16002_012E, B16002_013E
- **Original** data/raw/v1/acsdt5y2023-b16002.dat
- **Output** data/acs_extended.csv and data/acs_extended.json
- **Format** CSV and JSON
- **Crs** Nonspatial; tract IDs link to GENZ2023 CRS84
- **Records** 299147 source records; 243 output geographies.
- **Exclusions** Two zero-population water tracts excluded to match the atlas. See the manifest for missing values.
- **License** U.S. government public domain
- **Method** Join by GEOID and retain official county rows, estimates and 90% MOEs.
- **Limitations** Shares are descriptive. MOEs apply to published estimates, not derived shares.
- **Frequency** Annual; pinned to the 2023 five-year release.
- **Reproduce** .venv-next/bin/python -m src.extended_acs --verify

### Population · ACS B01002 · VERIFIED

Median Age by Sex

- **Provider** U.S. Census Bureau
- **Source** [Official source](https://www2.census.gov/programs-surveys/acs/summary_file/2023/table-based-SF/data/5YRData/acsdt5y2023-b01002.dat)
- **Release** 2019–2023
- **Retrieved** 2026-11-27
- **Processed** 2026-11-27
- **Coverage** San Francisco County
- **Unit** Census tract and San Francisco County
- **Variables** B01002_001E, B01002_002E, B01002_003E
- **Original** data/raw/v1/acsdt5y2023-b01002.dat
- **Output** data/acs_extended.csv and data/acs_extended.json
- **Format** CSV and JSON
- **Crs** Nonspatial; tract IDs link to GENZ2023 CRS84
- **Records** 543541 source records; 243 output geographies.
- **Exclusions** Two zero-population water tracts excluded to match the atlas. See the manifest for missing values.
- **License** U.S. government public domain
- **Method** Join by GEOID and retain official county rows, estimates and 90% MOEs.
- **Limitations** Shares are descriptive. MOEs apply to published estimates, not derived shares.
- **Frequency** Annual; pinned to the 2023 five-year release.
- **Reproduce** .venv-next/bin/python -m src.extended_acs --verify

### Population · ACS B11001 · VERIFIED

Household Type (Including Living Alone)

- **Provider** U.S. Census Bureau
- **Source** [Official source](https://www2.census.gov/programs-surveys/acs/summary_file/2023/table-based-SF/data/5YRData/acsdt5y2023-b11001.dat)
- **Release** 2019–2023
- **Retrieved** 2026-11-27
- **Processed** 2026-11-27
- **Coverage** San Francisco County
- **Unit** Census tract and San Francisco County
- **Variables** B11001_001E, B11001_002E, B11001_003E, B11001_004E, B11001_005E, B11001_006E, B11001_007E, B11001_008E, B11001_009E
- **Original** data/raw/v1/acsdt5y2023-b11001.dat
- **Output** data/acs_extended.csv and data/acs_extended.json
- **Format** CSV and JSON
- **Crs** Nonspatial; tract IDs link to GENZ2023 CRS84
- **Records** 543541 source records; 243 output geographies.
- **Exclusions** Two zero-population water tracts excluded to match the atlas. See the manifest for missing values.
- **License** U.S. government public domain
- **Method** Join by GEOID and retain official county rows, estimates and 90% MOEs.
- **Limitations** Shares are descriptive. MOEs apply to published estimates, not derived shares.
- **Frequency** Annual; pinned to the 2023 five-year release.
- **Reproduce** .venv-next/bin/python -m src.extended_acs --verify

### Population · ACS B11016 · VERIFIED

Household Type by Household Size

- **Provider** U.S. Census Bureau
- **Source** [Official source](https://www2.census.gov/programs-surveys/acs/summary_file/2023/table-based-SF/data/5YRData/acsdt5y2023-b11016.dat)
- **Release** 2019–2023
- **Retrieved** 2026-11-27
- **Processed** 2026-11-27
- **Coverage** San Francisco County
- **Unit** Census tract and San Francisco County
- **Variables** B11016_001E, B11016_002E, B11016_003E, B11016_004E, B11016_005E, B11016_006E, B11016_007E, B11016_008E, B11016_009E, B11016_010E, B11016_011E, B11016_012E, B11016_013E, B11016_014E, B11016_015E, B11016_016E
- **Original** data/raw/v1/acsdt5y2023-b11016.dat
- **Output** data/acs_extended.csv and data/acs_extended.json
- **Format** CSV and JSON
- **Crs** Nonspatial; tract IDs link to GENZ2023 CRS84
- **Records** 543541 source records; 243 output geographies.
- **Exclusions** Two zero-population water tracts excluded to match the atlas. See the manifest for missing values.
- **License** U.S. government public domain
- **Method** Join by GEOID and retain official county rows, estimates and 90% MOEs.
- **Limitations** Shares are descriptive. MOEs apply to published estimates, not derived shares.
- **Frequency** Annual; pinned to the 2023 five-year release.
- **Reproduce** .venv-next/bin/python -m src.extended_acs --verify

### Income & Poverty · ACS B19001 · VERIFIED

Household Income in the Past 12 Months (in 2023 Inflation-Adjusted Dollars)

- **Provider** U.S. Census Bureau
- **Source** [Official source](https://www2.census.gov/programs-surveys/acs/summary_file/2023/table-based-SF/data/5YRData/acsdt5y2023-b19001.dat)
- **Release** 2019–2023
- **Retrieved** 2026-11-27
- **Processed** 2026-11-27
- **Coverage** San Francisco County
- **Unit** Census tract and San Francisco County
- **Variables** B19001_001E, B19001_002E, B19001_003E, B19001_004E, B19001_005E, B19001_006E, B19001_007E, B19001_008E, B19001_009E, B19001_010E, B19001_011E, B19001_012E, B19001_013E, B19001_014E, B19001_015E, B19001_016E, B19001_017E
- **Original** data/raw/v1/acsdt5y2023-b19001.dat
- **Output** data/acs_extended.csv and data/acs_extended.json
- **Format** CSV and JSON
- **Crs** Nonspatial; tract IDs link to GENZ2023 CRS84
- **Records** 543541 source records; 243 output geographies.
- **Exclusions** Two zero-population water tracts excluded to match the atlas. See the manifest for missing values.
- **License** U.S. government public domain
- **Method** Join by GEOID and retain official county rows, estimates and 90% MOEs.
- **Limitations** Shares are descriptive. MOEs apply to published estimates, not derived shares.
- **Frequency** Annual; pinned to the 2023 five-year release.
- **Reproduce** .venv-next/bin/python -m src.extended_acs --verify

### Income & Poverty · ACS B19301 · VERIFIED

Per Capita Income in the Past 12 Months (in 2023 Inflation-Adjusted Dollars)

- **Provider** U.S. Census Bureau
- **Source** [Official source](https://www2.census.gov/programs-surveys/acs/summary_file/2023/table-based-SF/data/5YRData/acsdt5y2023-b19301.dat)
- **Release** 2019–2023
- **Retrieved** 2026-11-27
- **Processed** 2026-11-27
- **Coverage** San Francisco County
- **Unit** Census tract and San Francisco County
- **Variables** B19301_001E
- **Original** data/raw/v1/acsdt5y2023-b19301.dat
- **Output** data/acs_extended.csv and data/acs_extended.json
- **Format** CSV and JSON
- **Crs** Nonspatial; tract IDs link to GENZ2023 CRS84
- **Records** 540563 source records; 243 output geographies.
- **Exclusions** Two zero-population water tracts excluded to match the atlas. See the manifest for missing values.
- **License** U.S. government public domain
- **Method** Join by GEOID and retain official county rows, estimates and 90% MOEs.
- **Limitations** Shares are descriptive. MOEs apply to published estimates, not derived shares.
- **Frequency** Annual; pinned to the 2023 five-year release.
- **Reproduce** .venv-next/bin/python -m src.extended_acs --verify

### Employment · ACS B23025 · VERIFIED

Employment Status for the Population 16 Years and Over

- **Provider** U.S. Census Bureau
- **Source** [Official source](https://www2.census.gov/programs-surveys/acs/summary_file/2023/table-based-SF/data/5YRData/acsdt5y2023-b23025.dat)
- **Release** 2019–2023
- **Retrieved** 2026-11-27
- **Processed** 2026-11-27
- **Coverage** San Francisco County
- **Unit** Census tract and San Francisco County
- **Variables** B23025_001E, B23025_002E, B23025_003E, B23025_004E, B23025_005E, B23025_006E, B23025_007E
- **Original** data/raw/v1/acsdt5y2023-b23025.dat
- **Output** data/acs_extended.csv and data/acs_extended.json
- **Format** CSV and JSON
- **Crs** Nonspatial; tract IDs link to GENZ2023 CRS84
- **Records** 543541 source records; 243 output geographies.
- **Exclusions** Two zero-population water tracts excluded to match the atlas. See the manifest for missing values.
- **License** U.S. government public domain
- **Method** Join by GEOID and retain official county rows, estimates and 90% MOEs.
- **Limitations** Shares are descriptive. MOEs apply to published estimates, not derived shares.
- **Frequency** Annual; pinned to the 2023 five-year release.
- **Reproduce** .venv-next/bin/python -m src.extended_acs --verify

### Employment · ACS C24010 · VERIFIED

Sex by Occupation for the Civilian Employed Population 16 Years and Over

- **Provider** U.S. Census Bureau
- **Source** [Official source](https://www2.census.gov/programs-surveys/acs/summary_file/2023/table-based-SF/data/5YRData/acsdt5y2023-c24010.dat)
- **Release** 2019–2023
- **Retrieved** 2026-11-27
- **Processed** 2026-11-27
- **Coverage** San Francisco County
- **Unit** Census tract and San Francisco County
- **Variables** C24010_001E, C24010_002E, C24010_003E, C24010_010E, C24010_014E, C24010_022E
- **Original** data/raw/v1/acsdt5y2023-c24010.dat
- **Output** data/acs_extended.csv and data/acs_extended.json
- **Format** CSV and JSON
- **Crs** Nonspatial; tract IDs link to GENZ2023 CRS84
- **Records** 543541 source records; 243 output geographies.
- **Exclusions** Two zero-population water tracts excluded to match the atlas. See the manifest for missing values.
- **License** U.S. government public domain
- **Method** Join by GEOID and retain official county rows, estimates and 90% MOEs.
- **Limitations** Shares are descriptive. MOEs apply to published estimates, not derived shares.
- **Frequency** Annual; pinned to the 2023 five-year release.
- **Reproduce** .venv-next/bin/python -m src.extended_acs --verify

### Education · ACS B14001 · VERIFIED

School Enrollment by Level of School for the Population 3 Years and Over

- **Provider** U.S. Census Bureau
- **Source** [Official source](https://www2.census.gov/programs-surveys/acs/summary_file/2023/table-based-SF/data/5YRData/acsdt5y2023-b14001.dat)
- **Release** 2019–2023
- **Retrieved** 2026-11-27
- **Processed** 2026-11-27
- **Coverage** San Francisco County
- **Unit** Census tract and San Francisco County
- **Variables** B14001_001E, B14001_002E, B14001_003E, B14001_004E, B14001_005E, B14001_006E, B14001_007E, B14001_008E, B14001_009E, B14001_010E
- **Original** data/raw/v1/acsdt5y2023-b14001.dat
- **Output** data/acs_extended.csv and data/acs_extended.json
- **Format** CSV and JSON
- **Crs** Nonspatial; tract IDs link to GENZ2023 CRS84
- **Records** 299147 source records; 243 output geographies.
- **Exclusions** Two zero-population water tracts excluded to match the atlas. See the manifest for missing values.
- **License** U.S. government public domain
- **Method** Join by GEOID and retain official county rows, estimates and 90% MOEs.
- **Limitations** Shares are descriptive. MOEs apply to published estimates, not derived shares.
- **Frequency** Annual; pinned to the 2023 five-year release.
- **Reproduce** .venv-next/bin/python -m src.extended_acs --verify

### Housing · ACS B25001 · VERIFIED

Housing Units

- **Provider** U.S. Census Bureau
- **Source** [Official source](https://www2.census.gov/programs-surveys/acs/summary_file/2023/table-based-SF/data/5YRData/acsdt5y2023-b25001.dat)
- **Release** 2019–2023
- **Retrieved** 2026-11-27
- **Processed** 2026-11-27
- **Coverage** San Francisco County
- **Unit** Census tract and San Francisco County
- **Variables** B25001_001E
- **Original** data/raw/v1/acsdt5y2023-b25001.dat
- **Output** data/acs_extended.csv and data/acs_extended.json
- **Format** CSV and JSON
- **Crs** Nonspatial; tract IDs link to GENZ2023 CRS84
- **Records** 616634 source records; 243 output geographies.
- **Exclusions** Two zero-population water tracts excluded to match the atlas. See the manifest for missing values.
- **License** U.S. government public domain
- **Method** Join by GEOID and retain official county rows, estimates and 90% MOEs.
- **Limitations** Shares are descriptive. MOEs apply to published estimates, not derived shares.
- **Frequency** Annual; pinned to the 2023 five-year release.
- **Reproduce** .venv-next/bin/python -m src.extended_acs --verify

### Housing · ACS B25002 · VERIFIED

Occupancy Status

- **Provider** U.S. Census Bureau
- **Source** [Official source](https://www2.census.gov/programs-surveys/acs/summary_file/2023/table-based-SF/data/5YRData/acsdt5y2023-b25002.dat)
- **Release** 2019–2023
- **Retrieved** 2026-11-27
- **Processed** 2026-11-27
- **Coverage** San Francisco County
- **Unit** Census tract and San Francisco County
- **Variables** B25002_001E, B25002_002E, B25002_003E
- **Original** data/raw/v1/acsdt5y2023-b25002.dat
- **Output** data/acs_extended.csv and data/acs_extended.json
- **Format** CSV and JSON
- **Crs** Nonspatial; tract IDs link to GENZ2023 CRS84
- **Records** 543541 source records; 243 output geographies.
- **Exclusions** Two zero-population water tracts excluded to match the atlas. See the manifest for missing values.
- **License** U.S. government public domain
- **Method** Join by GEOID and retain official county rows, estimates and 90% MOEs.
- **Limitations** Shares are descriptive. MOEs apply to published estimates, not derived shares.
- **Frequency** Annual; pinned to the 2023 five-year release.
- **Reproduce** .venv-next/bin/python -m src.extended_acs --verify

### Housing · ACS B25014 · VERIFIED

Tenure by Occupants per Room

- **Provider** U.S. Census Bureau
- **Source** [Official source](https://www2.census.gov/programs-surveys/acs/summary_file/2023/table-based-SF/data/5YRData/acsdt5y2023-b25014.dat)
- **Release** 2019–2023
- **Retrieved** 2026-11-27
- **Processed** 2026-11-27
- **Coverage** San Francisco County
- **Unit** Census tract and San Francisco County
- **Variables** B25014_001E, B25014_002E, B25014_003E, B25014_004E, B25014_005E, B25014_006E, B25014_007E, B25014_008E, B25014_009E, B25014_010E, B25014_011E, B25014_012E, B25014_013E
- **Original** data/raw/v1/acsdt5y2023-b25014.dat
- **Output** data/acs_extended.csv and data/acs_extended.json
- **Format** CSV and JSON
- **Crs** Nonspatial; tract IDs link to GENZ2023 CRS84
- **Records** 543541 source records; 243 output geographies.
- **Exclusions** Two zero-population water tracts excluded to match the atlas. See the manifest for missing values.
- **License** U.S. government public domain
- **Method** Join by GEOID and retain official county rows, estimates and 90% MOEs.
- **Limitations** Shares are descriptive. MOEs apply to published estimates, not derived shares.
- **Frequency** Annual; pinned to the 2023 five-year release.
- **Reproduce** .venv-next/bin/python -m src.extended_acs --verify

### Housing · ACS B25034 · VERIFIED

Year Structure Built

- **Provider** U.S. Census Bureau
- **Source** [Official source](https://www2.census.gov/programs-surveys/acs/summary_file/2023/table-based-SF/data/5YRData/acsdt5y2023-b25034.dat)
- **Release** 2019–2023
- **Retrieved** 2026-11-27
- **Processed** 2026-11-27
- **Coverage** San Francisco County
- **Unit** Census tract and San Francisco County
- **Variables** B25034_001E, B25034_002E, B25034_003E, B25034_004E, B25034_005E, B25034_006E, B25034_007E, B25034_008E, B25034_009E, B25034_010E, B25034_011E
- **Original** data/raw/v1/acsdt5y2023-b25034.dat
- **Output** data/acs_extended.csv and data/acs_extended.json
- **Format** CSV and JSON
- **Crs** Nonspatial; tract IDs link to GENZ2023 CRS84
- **Records** 543541 source records; 243 output geographies.
- **Exclusions** Two zero-population water tracts excluded to match the atlas. See the manifest for missing values.
- **License** U.S. government public domain
- **Method** Join by GEOID and retain official county rows, estimates and 90% MOEs.
- **Limitations** Shares are descriptive. MOEs apply to published estimates, not derived shares.
- **Frequency** Annual; pinned to the 2023 five-year release.
- **Reproduce** .venv-next/bin/python -m src.extended_acs --verify

### Housing · ACS B25070 · VERIFIED

Gross Rent as a Percentage of Household Income in the Past 12 Months

- **Provider** U.S. Census Bureau
- **Source** [Official source](https://www2.census.gov/programs-surveys/acs/summary_file/2023/table-based-SF/data/5YRData/acsdt5y2023-b25070.dat)
- **Release** 2019–2023
- **Retrieved** 2026-11-27
- **Processed** 2026-11-27
- **Coverage** San Francisco County
- **Unit** Census tract and San Francisco County
- **Variables** B25070_001E, B25070_002E, B25070_003E, B25070_004E, B25070_005E, B25070_006E, B25070_007E, B25070_008E, B25070_009E, B25070_010E, B25070_011E
- **Original** data/raw/v1/acsdt5y2023-b25070.dat
- **Output** data/acs_extended.csv and data/acs_extended.json
- **Format** CSV and JSON
- **Crs** Nonspatial; tract IDs link to GENZ2023 CRS84
- **Records** 543541 source records; 243 output geographies.
- **Exclusions** Two zero-population water tracts excluded to match the atlas. See the manifest for missing values.
- **License** U.S. government public domain
- **Method** Join by GEOID and retain official county rows, estimates and 90% MOEs.
- **Limitations** Shares are descriptive. MOEs apply to published estimates, not derived shares.
- **Frequency** Annual; pinned to the 2023 five-year release.
- **Reproduce** .venv-next/bin/python -m src.extended_acs --verify

### Housing · ACS B25077 · VERIFIED

Median Value (Dollars)

- **Provider** U.S. Census Bureau
- **Source** [Official source](https://www2.census.gov/programs-surveys/acs/summary_file/2023/table-based-SF/data/5YRData/acsdt5y2023-b25077.dat)
- **Release** 2019–2023
- **Retrieved** 2026-11-27
- **Processed** 2026-11-27
- **Coverage** San Francisco County
- **Unit** Census tract and San Francisco County
- **Variables** B25077_001E
- **Original** data/raw/v1/acsdt5y2023-b25077.dat
- **Output** data/acs_extended.csv and data/acs_extended.json
- **Format** CSV and JSON
- **Crs** Nonspatial; tract IDs link to GENZ2023 CRS84
- **Records** 543541 source records; 243 output geographies.
- **Exclusions** Two zero-population water tracts excluded to match the atlas. See the manifest for missing values.
- **License** U.S. government public domain
- **Method** Join by GEOID and retain official county rows, estimates and 90% MOEs.
- **Limitations** Shares are descriptive. MOEs apply to published estimates, not derived shares.
- **Frequency** Annual; pinned to the 2023 five-year release.
- **Reproduce** .venv-next/bin/python -m src.extended_acs --verify

### Commuting · ACS B08201 · VERIFIED

Household Size by Vehicles Available

- **Provider** U.S. Census Bureau
- **Source** [Official source](https://www2.census.gov/programs-surveys/acs/summary_file/2023/table-based-SF/data/5YRData/acsdt5y2023-b08201.dat)
- **Release** 2019–2023
- **Retrieved** 2026-11-27
- **Processed** 2026-11-27
- **Coverage** San Francisco County
- **Unit** Census tract and San Francisco County
- **Variables** B08201_001E, B08201_002E, B08201_003E, B08201_004E, B08201_005E, B08201_006E
- **Original** data/raw/v1/acsdt5y2023-b08201.dat
- **Output** data/acs_extended.csv and data/acs_extended.json
- **Format** CSV and JSON
- **Crs** Nonspatial; tract IDs link to GENZ2023 CRS84
- **Records** 299147 source records; 243 output geographies.
- **Exclusions** Two zero-population water tracts excluded to match the atlas. See the manifest for missing values.
- **License** U.S. government public domain
- **Method** Join by GEOID and retain official county rows, estimates and 90% MOEs.
- **Limitations** Shares are descriptive. MOEs apply to published estimates, not derived shares.
- **Frequency** Annual; pinned to the 2023 five-year release.
- **Reproduce** .venv-next/bin/python -m src.extended_acs --verify

### Digital Access · ACS B28001 · VERIFIED

Types of Computers in Household

- **Provider** U.S. Census Bureau
- **Source** [Official source](https://www2.census.gov/programs-surveys/acs/summary_file/2023/table-based-SF/data/5YRData/acsdt5y2023-b28001.dat)
- **Release** 2019–2023
- **Retrieved** 2026-11-27
- **Processed** 2026-11-27
- **Coverage** San Francisco County
- **Unit** Census tract and San Francisco County
- **Variables** B28001_001E, B28001_002E, B28001_003E, B28001_004E, B28001_005E, B28001_006E, B28001_007E, B28001_008E, B28001_009E, B28001_010E, B28001_011E
- **Original** data/raw/v1/acsdt5y2023-b28001.dat
- **Output** data/acs_extended.csv and data/acs_extended.json
- **Format** CSV and JSON
- **Crs** Nonspatial; tract IDs link to GENZ2023 CRS84
- **Records** 543541 source records; 243 output geographies.
- **Exclusions** Two zero-population water tracts excluded to match the atlas. See the manifest for missing values.
- **License** U.S. government public domain
- **Method** Join by GEOID and retain official county rows, estimates and 90% MOEs.
- **Limitations** Shares are descriptive. MOEs apply to published estimates, not derived shares.
- **Frequency** Annual; pinned to the 2023 five-year release.
- **Reproduce** .venv-next/bin/python -m src.extended_acs --verify

### Digital Access · ACS B28002 · VERIFIED

Presence and Types of Internet Subscriptions in Household

- **Provider** U.S. Census Bureau
- **Source** [Official source](https://www2.census.gov/programs-surveys/acs/summary_file/2023/table-based-SF/data/5YRData/acsdt5y2023-b28002.dat)
- **Release** 2019–2023
- **Retrieved** 2026-11-27
- **Processed** 2026-11-27
- **Coverage** San Francisco County
- **Unit** Census tract and San Francisco County
- **Variables** B28002_001E, B28002_002E, B28002_003E, B28002_004E, B28002_005E, B28002_006E, B28002_007E, B28002_008E, B28002_009E, B28002_010E, B28002_011E, B28002_012E, B28002_013E
- **Original** data/raw/v1/acsdt5y2023-b28002.dat
- **Output** data/acs_extended.csv and data/acs_extended.json
- **Format** CSV and JSON
- **Crs** Nonspatial; tract IDs link to GENZ2023 CRS84
- **Records** 543541 source records; 243 output geographies.
- **Exclusions** Two zero-population water tracts excluded to match the atlas. See the manifest for missing values.
- **License** U.S. government public domain
- **Method** Join by GEOID and retain official county rows, estimates and 90% MOEs.
- **Limitations** Shares are descriptive. MOEs apply to published estimates, not derived shares.
- **Frequency** Annual; pinned to the 2023 five-year release.
- **Reproduce** .venv-next/bin/python -m src.extended_acs --verify

### Health · ACS B18101 · VERIFIED

Sex by Age by Disability Status

- **Provider** U.S. Census Bureau
- **Source** [Official source](https://www2.census.gov/programs-surveys/acs/summary_file/2023/table-based-SF/data/5YRData/acsdt5y2023-b18101.dat)
- **Release** 2019–2023
- **Retrieved** 2026-11-27
- **Processed** 2026-11-27
- **Coverage** San Francisco County
- **Unit** Census tract and San Francisco County
- **Variables** B18101_001E, B18101_002E, B18101_003E, B18101_005E, B18101_021E, B18101_022E, B18101_024E
- **Original** data/raw/v1/acsdt5y2023-b18101.dat
- **Output** data/acs_extended.csv and data/acs_extended.json
- **Format** CSV and JSON
- **Crs** Nonspatial; tract IDs link to GENZ2023 CRS84
- **Records** 299147 source records; 243 output geographies.
- **Exclusions** Two zero-population water tracts excluded to match the atlas. See the manifest for missing values.
- **License** U.S. government public domain
- **Method** Join by GEOID and retain official county rows, estimates and 90% MOEs.
- **Limitations** Shares are descriptive. MOEs apply to published estimates, not derived shares.
- **Frequency** Annual; pinned to the 2023 five-year release.
- **Reproduce** .venv-next/bin/python -m src.extended_acs --verify

### Health · ACS B27001 · VERIFIED

Health Insurance Coverage Status by Sex by Age

- **Provider** U.S. Census Bureau
- **Source** [Official source](https://www2.census.gov/programs-surveys/acs/summary_file/2023/table-based-SF/data/5YRData/acsdt5y2023-b27001.dat)
- **Release** 2019–2023
- **Retrieved** 2026-11-27
- **Processed** 2026-11-27
- **Coverage** San Francisco County
- **Unit** Census tract and San Francisco County
- **Variables** B27001_001E, B27001_002E, B27001_003E, B27001_004E, B27001_005E, B27001_030E, B27001_031E
- **Original** data/raw/v1/acsdt5y2023-b27001.dat
- **Output** data/acs_extended.csv and data/acs_extended.json
- **Format** CSV and JSON
- **Crs** Nonspatial; tract IDs link to GENZ2023 CRS84
- **Records** 299147 source records; 243 output geographies.
- **Exclusions** Two zero-population water tracts excluded to match the atlas. See the manifest for missing values.
- **License** U.S. government public domain
- **Method** Join by GEOID and retain official county rows, estimates and 90% MOEs.
- **Limitations** Shares are descriptive. MOEs apply to published estimates, not derived shares.
- **Frequency** Annual; pinned to the 2023 five-year release.
- **Reproduce** .venv-next/bin/python -m src.extended_acs --verify

### Historical ACS releases · VERIFIED

Retain native geography and official county values for 2022, 2023 and 2024.

- **Provider** U.S. Census Bureau
- **Source** [Official source](https://www.census.gov/programs-surveys/acs/data/summary-file.html)
- **Release** See data/acs_history.json
- **Retrieved** 2026-11-27
- **Processed** 2026-11-27
- **Coverage** San Francisco County
- **Unit** County and native-vintage tract
- **Variables** end_year, start_year, geoid, county, has_native_polygon, indicator_id, estimate, moe, unit
- **Original** See data/acs_history.json
- **Output** data/acs_history.csv and data/acs_history.json
- **Format** CSV, JSON
- **Crs** See data/acs_history.json
- **Records** 3675 output rows
- **Exclusions** See data/acs_history.json
- **License** U.S. government public domain
- **Method** Retain native geography and official county values for 2022, 2023 and 2024.
- **Limitations** Five-year periods overlap. Nominal release-year income values are not adjusted to a common dollar year. No cross-vintage tract change calculation or implicit crosswalk.
- **Frequency** See data/acs_history.json
- **Reproduce** .venv-next/bin/python -m src.history --verify

## Environment

### Environmental exposure and LiDAR · PLANNED

Planned surface temperature, vegetation, air pollution, canopy and point-cloud studies.

- **Provider** To be selected
- **Source** To be verified
- **Release** Not selected
- **Retrieved** Not applicable before acquisition
- **Processed** Not applicable before acquisition
- **Coverage** Proposed San Francisco study area
- **Unit** Not applicable before acquisition
- **Variables** Not applicable before acquisition
- **Original** Not applicable before acquisition
- **Output** Not applicable before acquisition
- **Format** Not applicable before acquisition
- **Crs** Not applicable before acquisition
- **Records** No data acquired
- **Exclusions** Not applicable before acquisition
- **License** Not applicable before acquisition
- **Method** Not applicable before acquisition
- **Limitations** Not applicable before acquisition
- **Frequency** Not applicable before acquisition
- **Reproduce** Not applicable before acquisition

### CalEnviroScreen 5.0 pollution percentiles · VERIFIED

Published statewide percentiles for four pollution indicators. Observation periods vary by indicator.

- **Provider** California OEHHA
- **Source** [Official source](https://oehha.ca.gov/calenviroscreen/maps-data)
- **Release** 5.0 July 2026
- **Retrieved** 2026-11-27
- **Processed** 2026-11-27
- **Coverage** San Francisco County
- **Unit** 2020 decennial census tracts
- **Variables** Ozone, PM2.5 excluding detected wildfire smoke days, Diesel particulate matter emissions, Traffic impacts
- **Original** https://publish.data.ca.gov/dataset/72b28c84-ceac-4886-9f71-d422470d2223/resource/c4e277e0-cf23-4a8f-b07e-c8544c5d3d2b/download/calenviroscreen50_070126.csv
- **Output** sf_pollution.csv, local_indicators.json
- **Format** CSV and JSON
- **Crs** Nonspatial
- **Records** 9,106 source rows → 241 county tract records.
- **Exclusions** One atlas tract has no OEHHA record: 06075980401.
- **License** Public use unrestricted per data.ca.gov rights statement; named license unspecified.
- **Method** Filter by county and verify GEOID overlap. Retain source statewide percentiles.
- **Limitations** The GEOID match checks identifier coverage, without establishing geometric equivalence.
- **Frequency** Irregular.
- **Reproduce** .venv-next/bin/python -m src.local_release --verify

### San Francisco Street Tree Inventory · VERIFIED

Counts of inventory records with a unique atlas tract match.

- **Provider** San Francisco Public Works
- **Source** [Official source](https://data.sf.gov/d/tkzw-k3nq)
- **Release** Live extract received 2026-11-27
- **Retrieved** 2026-11-27
- **Processed** 2026-11-27
- **Coverage** San Francisco County
- **Unit** GENZ2023 atlas tracts
- **Variables** Street tree inventory records
- **Original** https://data.sf.gov/api/views/tkzw-k3nq/rows.csv?accessType=DOWNLOAD
- **Output** sf_trees_by_tract.csv, local_indicators.json
- **Format** CSV and JSON
- **Crs** Point longitude/latitude CRS84; output nonspatial
- **Records** 144,655 source records → 138,896 matched points.
- **Exclusions** missing_coordinates: 5754, outside_atlas_geometry: 2, ambiguous_boundary: 3
- **License** Open Data Commons Public Domain Dedication and License
- **Method** Unique asset IDs with one point intersection against atlas polygons. Count by GEOID.
- **Limitations** Inventory completeness and point precision vary. Unmatched includes shoreline and out-of-county points.
- **Frequency** Live source; this extract is pinned.
- **Reproduce** .venv-next/bin/python -m src.local_release --verify

### Recreation and Parks property intersections · VERIFIED

Clip and union projected polygons within each atlas tract.

- **Provider** San Francisco Recreation and Parks Department
- **Source** [Official source](https://data.sf.gov/d/gtr9-ntp6)
- **Release** November 2026 extract
- **Retrieved** 2026-11-27
- **Processed** 2026-11-27
- **Coverage** San Francisco County
- **Unit** Census tract
- **Variables** geoid, area_m2, tract_polygon_m2, polygon_share_pct
- **Original** See data/sf_land.json
- **Output** data/sf_land.csv and data/sf_land.json
- **Format** CSV, JSON
- **Crs** See data/sf_land.json
- **Records** 242 output rows
- **Exclusions** See data/sf_land.json
- **License** {'name': 'Open Data Commons Public Domain Dedication and License', 'termsLink': 'http://opendatacommons.org/licenses/pddl/1.0/'}
- **Method** Clip and union projected polygons within each atlas tract.
- **Limitations** Area share uses the generalized cartographic tract polygon including any enclosed water. Park properties include mixed land uses. Historical canopy is a mapped study snapshot.
- **Frequency** See data/sf_land.json
- **Reproduce** .venv-next/bin/python -m src.spatial_release parks --verify

### Historical mapped canopy intersections · VERIFIED

Clip and union historical mapped canopy. Divide area by generalized polygon area.

- **Provider** San Francisco Planning
- **Source** [Official source](https://data.sf.gov/d/ni2e-vpbg)
- **Release** June 2010 imagery for the 2013 Urban Forest Plan
- **Retrieved** 2026-11-27
- **Processed** 2026-11-27
- **Coverage** San Francisco County
- **Unit** Census tract
- **Variables** geoid, area_m2, tract_polygon_m2, polygon_share_pct
- **Original** See data/sf_canopy.json
- **Output** data/sf_canopy.csv and data/sf_canopy.json
- **Format** CSV, JSON
- **Crs** See data/sf_canopy.json
- **Records** 242 output rows
- **Exclusions** See data/sf_canopy.json
- **License** {'name': 'Open Data Commons Public Domain Dedication and License', 'termsLink': 'http://opendatacommons.org/licenses/pddl/1.0/'}
- **Method** Clip and union historical mapped canopy. Divide area by generalized polygon area.
- **Limitations** Area share uses the generalized cartographic tract polygon including any enclosed water. Park properties include mixed land uses. Historical canopy is a mapped study snapshot.
- **Frequency** See data/sf_canopy.json
- **Reproduce** .venv-next/bin/python -m src.spatial_release canopy --verify

### CalEnviroScreen concentrations and environmental hazard rankings · VERIFIED

Two concentration variables and four published statewide hazard percentiles.

- **Provider** California OEHHA
- **Source** [Official source](https://oehha.ca.gov/calenviroscreen/maps-data)
- **Release** 5.0 July 2026
- **Retrieved** 2026-11-27
- **Processed** 2026-11-27
- **Coverage** San Francisco County
- **Unit** 2020 decennial census tracts
- **Variables** pm, ozone, cleanupsP, gwthreatsP, hazP, drinkP
- **Original** https://publish.data.ca.gov/dataset/72b28c84-ceac-4886-9f71-d422470d2223/resource/c4e277e0-cf23-4a8f-b07e-c8544c5d3d2b/download/calenviroscreen50_070126.csv
- **Output** data/sf_exposure.csv and data/sf_exposure.json
- **Format** CSV and JSON
- **Crs** Nonspatial
- **Records** 9,106 source rows → 241 county tract records.
- **Exclusions** One atlas tract has no OEHHA record: 06075980401.
- **License** Public use unrestricted per data.ca.gov rights statement; named license unspecified.
- **Method** Select source columns, verify native 2020 tract IDs and preserve missing values.
- **Limitations** The GEOID match checks identifier coverage, without establishing geometric equivalence.
- **Frequency** Irregular.
- **Reproduce** .venv-next/bin/python -m src.environment_exposure --verify

## Opportunity

### Urban access and transportation · PLANNED

Planned transit, education, housing, employment, services and walkability studies.

- **Provider** To be selected
- **Source** To be verified
- **Release** Not selected
- **Retrieved** Not applicable before acquisition
- **Processed** Not applicable before acquisition
- **Coverage** Proposed San Francisco study area
- **Unit** Not applicable before acquisition
- **Variables** Not applicable before acquisition
- **Original** Not applicable before acquisition
- **Output** Not applicable before acquisition
- **Format** Not applicable before acquisition
- **Crs** Not applicable before acquisition
- **Records** No data acquired
- **Exclusions** Not applicable before acquisition
- **License** Not applicable before acquisition
- **Method** Not applicable before acquisition
- **Limitations** Not applicable before acquisition
- **Frequency** Not applicable before acquisition
- **Reproduce** Not applicable before acquisition

### City Facilities · VERIFIED

Counts of inventory records with a unique atlas tract match.

- **Provider** City and County of San Francisco
- **Source** [Official source](https://data.sf.gov/d/nc68-ngbr)
- **Release** Live extract received 2026-11-27
- **Retrieved** 2026-11-27
- **Processed** 2026-11-27
- **Coverage** San Francisco County
- **Unit** GENZ2023 atlas tracts
- **Variables** City facility inventory records
- **Original** https://data.sf.gov/api/views/nc68-ngbr/rows.csv?accessType=DOWNLOAD
- **Output** sf_facilities_by_tract.csv, sf_facilities.csv, local_indicators.json
- **Format** CSV and JSON
- **Crs** Point longitude/latitude CRS84; output nonspatial
- **Records** 1,734 source records → 1,350 matched points.
- **Exclusions** outside_atlas_geometry: 384
- **License** Open Data Commons Public Domain Dedication and License
- **Method** Unique asset IDs with one point intersection against atlas polygons. Count by GEOID.
- **Limitations** Inventory completeness and point precision vary. Unmatched includes shoreline and out-of-county points.
- **Frequency** Live source; this extract is pinned.
- **Reproduce** .venv-next/bin/python -m src.local_release --verify

### Administrative facility categories · VERIFIED

Group the published facility points by tract and jurisdiction.

- **Provider** City and County of San Francisco; U.S. Census Bureau population denominator
- **Source** [Official source](https://data.sf.gov/d/nc68-ngbr)
- **Release** 2026 facility inventory; 2019–2023 ACS denominator
- **Retrieved** 2026-11-27
- **Processed** 2026-11-27
- **Coverage** San Francisco County
- **Unit** Census tract
- **Variables** geoid, library, school, health, recreation, other, total, population, per_1000_residents
- **Original** See data/sf_facility_types.json
- **Output** data/sf_facility_types.csv and data/sf_facility_types.json
- **Format** CSV, JSON
- **Crs** See data/sf_facility_types.json
- **Records** 242 output rows
- **Exclusions** See data/sf_facility_types.json
- **License** PDDL facility inventory; public domain ACS
- **Method** Group the published facility points by tract and jurisdiction.
- **Limitations** Jurisdiction is administrative. Operating status, actual branch or campus types, capacity and accessibility require independent evidence. Facility and ACS periods differ.
- **Frequency** See data/sf_facility_types.json
- **Reproduce** .venv-next/bin/python -m src.spatial_release facilities --verify

### Muni stop inventory · VERIFIED

Intersect unique stop IDs with atlas polygons.

- **Provider** SFMTA
- **Source** [Official source](https://data.sf.gov/d/i28k-bkz6)
- **Release** {'2026-04-08T12:59:47.000': 3260}
- **Retrieved** 2026-11-27
- **Processed** 2026-11-27
- **Coverage** San Francisco County
- **Unit** Census tract
- **Variables** geoid, stop_count
- **Original** See data/sf_transit.json
- **Output** data/sf_transit.csv and data/sf_transit.json
- **Format** CSV, JSON
- **Crs** See data/sf_transit.json
- **Records** 242 output rows
- **Exclusions** See data/sf_transit.json
- **License** {'name': 'Open Data Commons Public Domain Dedication and License', 'termsLink': 'http://opendatacommons.org/licenses/pddl/1.0/'}
- **Method** Intersect unique stop IDs with atlas polygons.
- **Limitations** Stop records measure locations. Service frequency and parent stations are outside this source.
- **Frequency** See data/sf_transit.json
- **Reproduce** .venv-next/bin/python -m src.spatial_release transit --verify

### LODES workplace jobs · VERIFIED

Sum 2023 WAC JT00 C000 by native 2020 tract.

- **Provider** U.S. Census Bureau LEHD
- **Source** [Official source](https://lehd.ces.census.gov/data/)
- **Release** 2023
- **Retrieved** 2026-11-27
- **Processed** 2026-11-27
- **Coverage** San Francisco County
- **Unit** Census tract
- **Variables** geoid, jobs, reporting_blocks
- **Original** See data/sf_workplaces.json
- **Output** data/sf_workplaces.csv and data/sf_workplaces.json
- **Format** CSV, JSON
- **Crs** See data/sf_workplaces.json
- **Records** 242 output rows
- **Exclusions** See data/sf_workplaces.json
- **License** U.S. government public domain
- **Method** Sum 2023 WAC JT00 C000 by native 2020 tract.
- **Limitations** Disclosure-protected job estimates. People may hold multiple jobs. Missing tract records remain unavailable.
- **Frequency** See data/sf_workplaces.json
- **Reproduce** .venv-next/bin/python -m src.workplaces --verify
