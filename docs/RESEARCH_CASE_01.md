# Two Ways to Measure a City

Interactive Research Demonstration, San Francisco County, 2019–2023 ACS five-year estimates. Open Research, choose Foreign-born share and download the case ZIP. The existing Hispanic or Latino option uses the same workflow.

For nativity, the numerator is B05002_013E, the estimated foreign-born population. B03003_001E supplies the total resident denominator in the baseline Atlas. The archived five-year release provides source records for all county tracts, including records with no cartographic polygon. County summary rows are kept separate from the tract calculation.

The population-weighted question concerns residents. Divide summed eligible numerator counts by summed denominators. The tract-weighted question concerns geographic units. Give each eligible tract share equal weight. Multiply both by 100. The reported difference is resident-weighted minus tract-weighted, in percentage points. Missing observations and zero denominators are excluded. Geometry is recorded independently. ACS sampling uncertainty, overlapping observation windows and geographic differences limit interpretation.

Unzip all members together and run python reproduce.py in an environment with pandas. It reads only the downloaded inputs and results, computes both perspectives independently of the app, and checks unrounded values within 1e-8 percentage points. Display uses two decimal places. Inputs, geographic identifiers, the data dictionary, source records and release information travel with the example. This demonstration has not received independent human scientific review.
