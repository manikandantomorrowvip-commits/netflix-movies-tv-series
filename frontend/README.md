# Frontend Dashboard

The dashboard layout and Chart.js rendering logic are implemented in `index.html`, `css/style.css`, and `js/script.js`. The page loads the real generated JSON from `assets/dashboard_data.json`; the backend pipeline refreshes this file.

## Chart.js dependency

Chart.js 4.6.3 is bundled locally at `vendor/chart.umd.min.js` and is loaded by `index.html`. This avoids a runtime CDN dependency. The original package license is included at `vendor/LICENSE.chartjs.md`. Chart.js supports script-tag integration as documented in its [installation guide](https://www.chartjs.org/docs/latest/getting-started/installation).

## Data interface

The dashboard fetches `assets/dashboard_data.json` on page load and checks its required top-level arrays. The same data can also be passed to `window.setNetflixDashboardData(payload)` or emitted in a `netflix:dashboard-data` event.

The filters include content type, label search, and release-year limits. Country, genre, and rating search works over those labels; the year range filters the release-year trend. Chart hover tooltips and legends are provided by Chart.js. A local HTTP server is required for `fetch()`.
