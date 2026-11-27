# Data catalog

The CSV register drives this document and the Open Data page. VERIFIED entries have passed their stated checks. UNDER REVIEW means acquisition has started and validation is incomplete. PLANNED entries describe future work. DEPRECATED entries identify retired versions. 
Retrieval and processing dates use America/Los_Angeles. Input and output hashes are in [the release manifest](../data/provenance.json). The published tract download contains Census data only.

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

### Race, language and population change · PLANNED

Proposed extensions beyond the current ethnicity and nativity layers.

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
