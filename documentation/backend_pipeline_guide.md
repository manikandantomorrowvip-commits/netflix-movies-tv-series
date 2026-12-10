# Milestone 7 — Backend Pipeline Guide

## Purpose

Run the project's pandas preprocessing, EDA, descriptive statistics, Python visualizations, and JSON export from one command. The pipeline also refreshes the frontend JSON asset used by the dashboard.

## Run the pipeline

From the project root, install the listed packages once and run:

```powershell
python -m pip install -r requirements.txt
python backend/main.py
```

The script prints the number of unique titles processed and the output locations. Re-running it replaces generated outputs with results from the current CSV. The raw input is never changed.

## Pipeline order

1. `preprocessing.clean.save_preprocessed()` validates and cleans the source, then saves `cleaned_titles.csv` and `data_quality.csv`.
2. `analysis.eda.build_eda_tables()` calculates catalog mix, timelines, countries, categories, directors, ratings, duration distributions, and country-category variety.
3. `analysis.statistical_analysis.build_statistical_tables()` calculates descriptive summaries, rating shares, annual summaries, and IQR flags.
4. `visualization.create_charts.create_all_charts()` creates the eight requested PNG charts.
5. `visualization.export.build_dashboard_tables()` maps these results to a stable JSON contract.
6. `visualization.export.export_dashboard_data()` writes `backend/data/dashboard_data.json`; `backend/main.py` copies it to `frontend/assets/dashboard_data.json`.

## Output locations

- `backend/data/cleaned_titles.csv`
- `backend/data/data_quality.csv`
- `backend/data/eda/*.csv`
- `backend/data/statistics/*.csv`
- `backend/data/dashboard_data.json`
- `frontend/assets/dashboard_data.json` — identical copy requested by the browser
- `backend/visualization/charts/*.png`

## Python functions

`backend/main.py` provides `run_pipeline(source=SOURCE_PATH)`, which can be imported and called with another compatible CSV path. It returns a dictionary of generated file paths and the processed unique-title count. `main()` is the command-line entry point.

The pipeline has no database and exposes no API. It exports static JSON for the frontend. Every stage reads generated output from the preceding stage, and errors such as missing source files or required columns are surfaced to the terminal.
