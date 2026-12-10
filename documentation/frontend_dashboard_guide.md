# Milestone 8 — Frontend Dashboard Guide

## Goal

The responsive dashboard interface and Chart.js rendering logic are connected to the real backend JSON. The page does not invent or hard-code sample results.

## Files

- `frontend/index.html` — dashboard sections, navigation, filters, KPI cards, chart canvases, and data notes.
- `frontend/css/style.css` — dark Netflix-inspired colors, responsive layout, sidebar, charts, cards, and mobile navigation.
- `frontend/js/script.js` — Chart.js setup, filter behavior, chart drawing, empty/error states, and the future data interface.

## Chart library

Chart.js 4.6.3 is bundled locally at `frontend/vendor/chart.umd.min.js`, with its license at `frontend/vendor/LICENSE.chartjs.md`. This keeps chart rendering available without a runtime CDN request. The Chart.js documentation covers script-tag integration in its [installation guide](https://www.chartjs.org/docs/latest/getting-started/installation).

## Run the interface

From the project root, serve the site locally:

```powershell
python -m http.server 8000
```

Open `http://localhost:8000/frontend/`. The dashboard fetches generated results from `frontend/assets/dashboard_data.json`. The empty chart messages appear only while data loads, when loading fails, or when active filters return no rows.

## Dashboard interactions

- Sidebar links scroll to dashboard sections. On narrow screens, the menu button opens/closes the sidebar.
- Content type filters applicable charts to Movies, TV Shows, or all titles.
- Search filters country, category, and rating labels; it does not search title descriptions or names.
- Release-year from/to inputs filter the release-year trend. They do not change the addition-year trend because addition year and release year are different fields.
- Chart.js supplies hover tooltips, legends, and responsive chart sizing.
- The reset button clears type, search, and year controls.

## Data handoff

The normal flow fetches the generated JSON. For manual embedding or future alternate sources, provide the object to `window.setNetflixDashboardData(payload)` or dispatch a `netflix:dashboard-data` custom event with the payload in `event.detail`.

## Chart areas

The page provides sections for content mix, country, genre, release-year trend, catalog additions by year, ratings, movie runtime, and TV-show seasons. Data notes explain that counts are descriptive, country/category values overlap, and the dataset contains no audience or financial measures.
