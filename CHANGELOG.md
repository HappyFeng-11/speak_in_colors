# Changelog

## 1.0.0 — Phase 1, local development

- Added the seven-page Streamlit application and the San Francisco People explorer.
- Added tract selection, switchable demographic layers, opacity, a linked distribution chart, and CSV and GeoJSON downloads.
- Reserved the Environment and Opportunity modules for the next two releases.
- Adopted Census tract GEOIDs as text keys for reproducible joins and future cross-module analysis.

## 1.0.1 — 2026-11-26

- Audited both ACS tables and the 2023 boundary archive. Recorded source and output checksums, row counts, excluded records and the retained tract with undefined shares.
- Added an offline-verifiable raw cache, a module-based catalog on Open Data and the repository catalog register.
- Added pytest release gates, Ruff, contributor review instructions and GitHub Actions checks for future pushes and pull requests.
- Replaced a broken Census citation link with the official data citation guidance.
