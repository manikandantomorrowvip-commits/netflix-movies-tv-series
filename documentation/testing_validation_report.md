# Testing and Validation Report — Milestone 10

## Summary

Validation completed against the supplied source and generated project outputs. The backend-to-frontend data path and desktop/mobile dashboard rendering were reviewed. Eight automated checks passed. No source records were removed.

## Checks performed

| Check | Result | Evidence |
|---|---|---|
| Source and cleaned row reconciliation | Pass | 8,807 source rows and 8,807 cleaned rows; all `show_id` values retained and unique. |
| Missing-value/recovery rules | Pass | Quality report matches source missing counts; three runtime-like rating values are recovered and flagged. |
| EDA/statistical key values | Pass | Movie/TV counts, top country/category, peak release/addition years, and duration medians reconcile. |
| Chart artifacts | Pass | Eight PNG files have valid signatures and dimensions. |
| Dashboard JSON structure | Pass | Required arrays and metadata present; 8,807 title count; 6,131 movie runtimes and 2,676 TV season values. |
| Backend/frontend JSON equality | Pass | Both generated JSON copies are byte-identical. |
| Static HTTP route | Pass | `/frontend/assets/dashboard_data.json` returned HTTP 200 from the local server and parsed as JSON. |
| Frontend script and responsive breakpoints | Pass | Node syntax check passed; HTML includes local Chart.js; mobile/tablet CSS breakpoints are present. |
| Browser rendering and filters | Pass | Headless Chrome loaded actual KPIs/charts; type, country search, release-year range, and reset interactions updated charts. |
| Raw input integrity | Pass | SHA-256 of workspace source matches the originally supplied download. |

Automated suite: `python -m unittest discover -s tests -v` — **8 tests passed**.

## Issue found and resolved

The initial rendered review showed the browser could not reach the external Chart.js CDN in this environment. Chart.js 4.6.3 is now bundled locally at `frontend/vendor/chart.umd.min.js`, with its license at `frontend/vendor/LICENSE.chartjs.md`. The dashboard renders without a runtime CDN request.

## Browser review artifacts

- [Desktop dashboard screenshot](../backend/validation/dashboard-desktop.png)
- [Mobile dashboard screenshot](../backend/validation/dashboard-mobile.png)

Headless Chrome 158 was used for the rendered review. The browser confirmed 8,807 titles, 6,131 Movies, 2,676 TV Shows, and 42 category labels. The local HTTP server delivered the frontend JSON successfully.

## Limitations

Rendered validation used headless Chrome on this machine; Safari and Firefox were not available for cross-browser review. The browser tests verify the provided viewport sizes and chart interactions, but do not replace broader device/browser testing before a production deployment.
