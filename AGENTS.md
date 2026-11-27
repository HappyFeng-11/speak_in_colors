# Speak In Colors — Master Development Brief

## 1. Project Identity

- Name: Speak In Colors
- Tagline: Mapping Diversity. Revealing Disparities.
- Organization registration: 2025
- Official website: https://speakincolors.wordpress.com
- Initial study area: San Francisco, California
- Primary programming language: Python

Speak In Colors is an open geospatial information platform exploring the spatial relationships between people, environments, and opportunities through data, mapping, and computational technology.

## 2. Project Objectives

Build a professional, interactive, research-oriented geospatial platform that:

- Makes complex geographic and demographic information accessible to the public.
- Visualizes spatial differences across communities.
- Supports reproducible geospatial research.
- Demonstrates my developing technical capabilities in Python, GIScience, GeoAI, Remote Sensing, and LiDAR.
- Serves as a long-term independent research and technical portfolio.

## 3. Three Core Modules

### PEOPLE

- Race and ethnicity
- Cultural and linguistic diversity
- Immigration and foreign-born populations
- Population distribution
- Demographic changes over time

### ENVIRONMENT

- Urban heat islands
- Land surface temperature
- Air pollution
- Vegetation and tree canopy
- Environmental exposure
- LiDAR point clouds
- 3D urban environments

### OPPORTUNITY

- Education accessibility
- Public transportation
- Housing affordability
- Employment accessibility
- Public services
- Walking accessibility

The architecture must support future cross-module spatial analysis.

## 4. Technical Architecture

Use Python as the primary language.

- Pandas and NumPy: data processing
- GeoPandas and Shapely: spatial data processing
- Streamlit: interactive web application
- Folium and streamlit-folium: interactive mapping
- Plotly: interactive charts
- OSMnx and NetworkX: spatial network analysis
- PySAL: spatial statistics
- Rasterio: remote sensing
- Scikit-learn and PyTorch: future GeoAI development
- laspy, PDAL and Open3D: future LiDAR processing
- GitHub: version control and reproducible research

Only install dependencies required for the current development phase.

WordPress will serve as the organization's official website. This repository will provide the technical application and research infrastructure.

## 5. Visual Design

Create a professional research platform inspired by modern urban analytics dashboards and GIS applications.

Design principles:

- Clean, minimal, editorial visual style.
- Large interactive maps.
- Strong typography and clear information hierarchy.
- White or neutral backgrounds.
- Distinct but coordinated colors for each module.
- People: blue and purple.
- Environment: green.
- Opportunity: amber and orange.
- Responsive desktop and mobile layouts.
- Avoid generic AI-generated website aesthetics, excessive gradients, decorative cards, and unnecessary animations.

Homepage headline:

Every community has a story. Data helps us see it.

Navigation:

Home | People | Environment | Opportunity | Research | Open Data | About

## 6. Interactive Functions

The platform should eventually support:

- Geographic region selection.
- Map zooming and panning.
- Data layer selection.
- Year selection.
- Layer transparency controls.
- Clicking geographic features to view statistics.
- Interactive charts linked to geographic selections.
- Comparing two or more communities.
- Downloading permitted datasets.
- Viewing data sources and research methodologies.
- Cross-module spatial analysis.

All controls must perform their advertised functions.

## 7. Repository Structure

Create a modular project structure with:

- app.py
- pages/
- src/
- data/
- notebooks/
- models/
- lidar/
- tests/
- docs/
- assets/
- requirements.txt
- README.md
- AGENTS.md
- CHANGELOG.md
- .gitignore
- .streamlit/config.toml

Separate data acquisition, data processing, spatial analysis, visualization, and user interface logic.

Store these long-term project requirements in AGENTS.md so future development sessions maintain a consistent architecture and project direction.

## 8. Development Roadmap

- V1.0: People — demographic mapping using real Census data.
- V1.1: Environment — satellite imagery, vegetation and surface temperature.
- V1.2: Opportunity — urban resource accessibility and network analysis.
- V2.0: Integrated spatial analysis and GeoAI.
- V3.0: LiDAR and 3D urban intelligence.

## 9. Current Assignment — Phase 1

Begin development now.

1. Inspect the existing local repository.
2. Create the project structure and documentation.
3. Set up an isolated Python environment.
4. Build the homepage and navigation.
5. Establish a consistent visual design across all three modules.
6. Begin the People module using real public US Census ACS data and Census geographic boundaries for San Francisco.
7. Implement an initial interactive demographic map, geographic selection, layer switching, and statistical charts.
8. Clearly label Environment and Opportunity as under development.
9. Document data definitions, sources, years, licenses, and limitations.
10. Run the application locally and test its functionality.
11. Provide instructions for launching and maintaining the application.

If external data access fails, report the blocker rather than fabricating data.

## 10. Development Rules

- Never fabricate data, findings, organizational achievements, or historical activities.
- Use public aggregate demographic data rather than sensitive individual-level information.
- Keep code modular, readable, documented, and testable.
- Record major technical decisions and version changes.
- Explain important algorithms and code to me in Chinese.
- Use English for the public-facing website, code comments, and technical documentation.
- Never commit credentials, API keys, private records, or large raw datasets.
- Do not modify files outside the project directory without permission.
- Do not purchase services, publish the application publicly, or modify the existing WordPress website without my approval.
- Do not push changes to GitHub until I have reviewed them.

The goal is not merely to generate a website. The goal is to build a maintainable geospatial research platform that I can understand, extend, and use to demonstrate my own technical and research development.
## Continuous quality review

After every development task run Ruff and pytest, exercise the Streamlit pages and implemented controls, and review changes to sources, CRS, geometry, GEOIDs, joins, denominators, missing values, exports and uncertainty. Inspect links, security/privacy exposure, synthetic data boundaries and unfinished features. Keep routine tests offline. Use an explicit online source rebuild when inputs or acquisition change.

Record commands, results, failures, verification scope and limitations in docs/QA_REPORT.md. Update docs/PROGRESS.md and CHANGELOG.md. Distinguish automated checks, browser/manual evidence and untested work. Only mark tested behavior complete. Keep GitHub Actions checks active for pushes and pull requests.

Maintain data/data_catalog.csv by module and status. VERIFIED requires evidence; UNDER REVIEW means acquired but pending validation; PLANNED means proposed; DEPRECATED preserves retired provenance. Regenerate docs/DATA_CATALOG.md with python -m src.catalog. Document source URLs, versions, dates, CRS, counts, exclusions, hashes, licenses and reproduction instructions. Mark unknown metadata explicitly. Keep large source files in ignored data/raw and credentials outside version control.
