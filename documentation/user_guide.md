# User Guide — Netflix Catalog Analysis

## 1. What this project does

This project reads the supplied Netflix titles CSV, prepares a separate cleaned copy, calculates catalog summaries, generates Python charts, exports dashboard JSON, and displays the results in a local browser dashboard.

The analysis describes catalog metadata. It does not show views, watch time, customer behavior, revenue, costs, title availability, or popularity.

## 2. What you need

- Windows PowerShell or another terminal.
- Python 3.10 or later.
- The project files and `dataset/netflix_titles.csv`.
- A modern browser. Chart.js is included in the project, so the charts do not require a CDN connection.

## 3. Install the Python packages

Open PowerShell in the project root. The project root is the folder containing `README.md` and `requirements.txt`.

```powershell
python -m pip install -r requirements.txt
```

This installs pandas for data processing and Matplotlib for the Python charts. If you use a virtual environment, activate it before installing packages and running the project.

## 4. Check the source file

Confirm that this file exists:

```text
dataset/netflix_titles.csv
```

The pipeline reads this source and does not overwrite it. It checks for the expected Netflix title columns. If you replace the file, use a CSV with the same schema or update the validation code and documents.

## 5. Run the complete pipeline

From the project root, run:

```powershell
python backend/main.py
```

The pipeline runs these steps in order:

1. Loads, profiles, and cleans the source CSV.
2. Saves cleaned title rows and a quality report separately.
3. Calculates EDA tables and descriptive statistics.
4. Generates the eight Python charts.
5. Exports dashboard JSON and copies it to the frontend assets folder.

The terminal prints the number of unique titles and the main output folders. With the supplied file, the completed run reported 8,807 unique titles. If your input changes, the number may differ.

## 6. View the dashboard

Keep the project root as the current folder and start a local web server:

```powershell
python -m http.server 8000
```

Leave that terminal open. In your browser open:

```text
http://localhost:8000/frontend/
```

The browser reads `frontend/assets/dashboard_data.json`. Opening `frontend/index.html` directly as a `file://` page may block the JSON request. To stop the server, return to PowerShell and press **Ctrl+C**.

## 7. Use the dashboard

- **Content type:** choose all titles, Movies, or TV Shows. This filters applicable charts.
- **Search categories:** search country, category/genre, or rating labels. It does not search title names or descriptions.
- **Release year:** enter a lower and/or upper release-year limit. This affects the release-year trend only; catalog addition year is a separate field.
- **Reset:** clears the filters.
- **Chart tooltips:** hover over chart marks to inspect values.

Country and category counts can overlap because one title can list multiple values. The dashboard displays those counts as catalog associations, not mutually exclusive shares.

## 8. Find generated outputs

| Output | Location | Purpose |
|---|---|---|
| Cleaned title rows | `backend/data/cleaned_titles.csv` | Separate processed copy; all source rows are retained |
| Data quality profile | `backend/data/data_quality.csv` | Source/cleaned missing values, invalid/recovered values, and notes |
| EDA tables | `backend/data/eda/` | Grouped title counts and distributions |
| Statistical tables | `backend/data/statistics/` | Numeric summaries, shares, annual summaries, and IQR review flags |
| Dashboard JSON | `backend/data/dashboard_data.json` | Backend archive of dashboard results |
| Frontend JSON | `frontend/assets/dashboard_data.json` | Data file fetched by the dashboard |
| Python charts | `backend/visualization/charts/` | Eight PNG chart files |

The written EDA, statistical, visualization, and validation reports are in `reports/` and `documentation/`. Those Markdown reports are not rewritten automatically when the CSV is replaced; review and regenerate the report findings after a source refresh.

## 9. Important data handling notes

- Missing values are retained rather than filled with invented values.
- The three source Movie records with runtime-like text in `rating` are recovered into cleaned duration fields and flagged; original values remain in trace columns.
- Movie durations are measured in minutes. TV durations are measured in seasons.
- Release year and catalog addition date describe different events.
- IQR outlier flags in statistical outputs are for review only. The pipeline does not remove outlier records.
- This dataset does not establish audience demand, popularity, revenue, profitability, or causal impact.

## 10. Troubleshooting

### `python` is not recognized

Install Python and open a new terminal. If you use a virtual environment, activate it before running commands.

### Missing dependency such as pandas or Matplotlib

From the project root run `python -m pip install -r requirements.txt` using the same Python installation that runs the pipeline.

### Dataset not found or required columns are missing

Confirm `dataset/netflix_titles.csv` exists in the project root. Check its header against `EXPECTED_COLUMNS` in `backend/preprocessing/clean.py`.

### Dashboard says it cannot load JSON

Run `python backend/main.py` again. Start the web server from the project root and open `/frontend/` over `http://localhost:8000/` rather than using `file://`.

### Dashboard reports Chart.js is missing

Confirm `frontend/vendor/chart.umd.min.js` exists. The pinned Chart.js license is next to it in `frontend/vendor/LICENSE.chartjs.md`.

### Results appear stale after changing the CSV

Run the full backend pipeline again, then reload the browser page. The Markdown reports in `reports/` need separate review because the pipeline does not rewrite narrative findings.
