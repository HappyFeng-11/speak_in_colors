See CONTRIBUTING.md and the CI workflow for checks. The public configuration tests that withheld environmental values are absent. Source-only checks use frozen Census raw files when available.

Local V1.1 candidate, 2026-11-28. Ruff passed; 54 tests and 8 navigation subtests passed. Browser checks exercised independent map links, clipboard recovery, eight indicator downloads, five unchanged legacy packages, three viewport widths and independent reproduction of the downloaded research case. See V1.1_ACCEPTANCE_REPORT.md for commands, corrected failures, evidence and limits.

2026-11-28 · Public release preflight repeated candidate checks, including independent arithmetic, file and archive inspection and regression tests. The local candidate record is preserved in V1.1_ACCEPTANCE_REPORT.md.

## V1.1.1 scientific reliability update

Local audit validated both downloaded case archives, four same-year county footprints, Firefox and macOS WKWebView navigation, tile failure handling and scoped Chrome accessibility checks. WKWebView does not establish full Safari or physical-device compatibility. The unchanged v1.1.0 tag provides a rollback point. To roll back the production code while preserving public history, revert the patch integration commit on main and rerun CI before redeploying.
