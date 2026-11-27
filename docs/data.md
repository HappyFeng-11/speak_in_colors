## San Francisco tract dataset

The atlas uses the U.S. Census Bureau’s **2019–2023 American Community Survey five-year estimates** and **2023 California census tract cartographic boundaries** at 1:500,000 scale. The geography is San Francisco County, California (FIPS 06075). These official Census statistics and geographic files are public-domain U.S. government data. Credit the U.S. Census Bureau and identify the survey period when reusing them. [Census citation policy](https://www.census.gov/about/policies/citation.html)

### Indicators

| Field | Source | Meaning |
| --- | --- | --- |
| geoid | Census boundary GEOID | Eleven-character tract identifier. Retain the leading zero. |
| population | B03003_001E | Estimated resident population, in people. |
| hispanic | B03003_003E | Residents who identify as Hispanic or Latino, of any race. |
| foreign_born | B05002_013E | Residents who were not U.S. citizens at birth, including naturalized citizens. |
| population_moe, hispanic_moe, foreign_born_moe | Corresponding M variables | Published 90% margins of error, in people. |
| hispanic_pct, foreign_born_pct | Calculated in the app and CSV | Group estimate divided by the tract population, multiplied by 100. A zero or unavailable denominator yields a missing share. |

Hispanic origin and nativity can overlap. The native-born count in the tract chart equals total population minus foreign-born population. Percentages describe residents of each tract. [Hispanic origin table](https://api.census.gov/data/2023/acs/acs5/groups/B03003.html) · [Nativity table](https://api.census.gov/data/2023/acs/acs5/groups/B05002.html)

### Geography and uncertainty

The two source tables contain 244 San Francisco tract records. The cartographic boundary file includes 242 of them. The omitted tracts, 06075990100 and 06075990200, each have a population estimate of zero. The map, charts, CSV and GeoJSON cover the same 242 mapped tracts. Boundaries are generalized for small-scale thematic mapping and unsuitable for parcel-level analysis. [Census cartographic boundaries](https://www.census.gov/geographies/mapping-files/time-series/geo/cartographic-boundary.html)

ACS estimates pool five years of survey responses. Sampling uncertainty can be large in small tracts. Consult the count margins of error before interpreting differences. The application does not calculate percentage margins of error or test statistical significance. Tracts are statistical areas and can cross neighborhood boundaries. Area-level estimates do not describe individual residents or establish causation. [ACS accuracy and methodology](https://www.census.gov/programs-surveys/acs/methodology.html)

### Reproduce the snapshot

From the repository root, run `.venv/bin/python -m src.acquire` with internet access. The script reads tables B03003 and B05002, filters by county, and joins both to the boundary polygons by GEOID. It checks matching population totals and coverage before replacing the local GeoJSON. Previously downloaded snapshots remain available after a failed refresh. Downloaded inputs are cached under the git-ignored data/raw directory. Use --offline --verify to rebuild from that cache and compare the output checksum. [ACS source tables](https://www2.census.gov/programs-surveys/acs/summary_file/2023/table-based-SF/data/5YRData/) · [California boundary archive](https://www2.census.gov/geo/tiger/GENZ2023/kml/cb_2023_06_tract_500k.zip)

The excluded records have zero published estimates for both groups, each with a count MOE of 14. Including those two rows would add two observations to the zero-count histogram bin. The summed count estimates and population-weighted shares are unchanged. The mapped tract 06075980401 also has a zero population estimate. It stays in the count layer, appears gray in share layers, and has blank share cells in the CSV. Percentage histograms therefore use 241 observations.
