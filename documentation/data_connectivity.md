# Data Connectivity

## 1. Connection design

The backend and frontend use a generated static JSON file. There is no Python API server, database, or API endpoint in this project. Python/pandas creates the result; the browser reads the JSON over HTTP using JavaScript `fetch()`.

## 2. Source and backend processing

- Source: `dataset/netflix_titles.csv`
- Configured path: `PROJECT_ROOT / "dataset" / "netflix_titles.csv"` in `backend/main.py`
- Run command from the project root: `python backend/main.py`

The backend validates and cleans the source, calculates EDA/statistical summaries, creates Python charts, assembles dashboard tables, and exports the same JSON file to both:

- `backend/data/dashboard_data.json` — backend archive/output.
- `frontend/assets/dashboard_data.json` — static file requested by the dashboard.

The raw CSV is not overwritten. Re-running the command refreshes both JSON copies and the other generated outputs.

## 3. Browser URL and transfer sequence

When the project root is served locally with `python -m http.server 8000`, the browser opens `http://localhost:8000/frontend/`. The JavaScript fetches `assets/dashboard_data.json` relative to the frontend page, which resolves to:

```text
http://localhost:8000/frontend/assets/dashboard_data.json
```

The transfer sequence is:

1. Run `python backend/main.py`.
2. Python writes the backend JSON and copies it to the frontend asset path.
3. Serve the project root over HTTP.
4. `frontend/js/script.js` fetches the JSON with `cache: "no-store"`.
5. JavaScript checks that the required top-level arrays exist and passes the object to the chart renderers.

Direct `file://` use is not supported because browser fetch restrictions can block the JSON request.

## 4. JSON structure

The file contains a `_meta` object and these record arrays:

| Key | Main fields | Meaning |
|---|---|---|
| `_meta` | `schema_version`, `generated_at_utc`, `source`, `title_count` | Export version, refresh time, source, and title count |
| `content_mix` | `type`, `title_count`, `share_percent` | Catalog count and share by type |
| `release_year` | `release_year`, `type`, `title_count` | Titles grouped by release year and type |
| `added_year` | `added_year`, `type`, `title_count` | Titles grouped by catalog addition year and type |
| `countries` | `type`, `country`, `title_count` | Unique titles per listed country and type |
| `genres` | `type`, `listed_in`, `title_count` | Unique titles per listed category and type |
| `ratings` | `type`, `rating`, `title_count` | Rating counts, including explicit missing/correction labels |
| `movie_runtime` | `show_id`, `movie_minutes` | Movie-level minute values for histogram binning |
| `tv_seasons` | `show_id`, `tv_seasons` | TV-show-level season values for frequency counts |
| `duration_summary` | `type`, `records_with_duration`, `median_duration_value`, `min_duration_value`, `max_duration_value`, `duration_unit` | Type-specific duration summary |
| `data_quality` | `field`, `missing_count` | Cleaned missing-field counts |

Country/category values overlap because a title may list more than one value. Duration units are separate: movie minutes and TV seasons.

## 5. Frontend filtering and behavior

- Content type filters applicable charts and breakdowns.
- Search filters country, category, and rating labels; it does not search title descriptions or names.
- Release-year bounds filter the release-year chart only. They do not filter the addition-year chart because these fields describe different events.
- `_meta.generated_at_utc` is shown as the dashboard refresh time.
- Chart.js provides tooltips, legends, and chart rendering. Version 4.6.3 is bundled at `frontend/vendor/chart.umd.min.js`, so runtime chart rendering does not require a CDN connection. The accompanying license is `frontend/vendor/LICENSE.chartjs.md`.

## 6. Error handling

- HTTP 404 or network failure: the page shows the failing JSON path and instructs the user to rerun the backend and use a local web server.
- Invalid JSON: the fetch handler displays the browser error and an empty state.
- Missing expected arrays: JavaScript reports an unsupported/incomplete data structure.
- Chart.js unavailable: the page reports that the local vendor script did not load; confirm `frontend/vendor/chart.umd.min.js` exists.
- Empty filtered results: the affected chart shows a message to adjust filters.

## 7. Refresh and troubleshooting

After replacing the input CSV with a compatible version, run `python backend/main.py` again. This regenerates cleaned data, quality reports, EDA/statistical tables, Python charts, and both dashboard JSON copies. Reload the dashboard page; the request disables browser caching.

If the JSON is missing under `frontend/assets/`, confirm that the backend command completed. If the page is opened from `file://`, start the server from the repository root and browse to `/frontend/`. If a schema validation error appears, compare the export keys in `backend/visualization/export.py` with `REQUIRED_ARRAYS` in `frontend/js/script.js`.
