<<<<<<< HEAD
# Netflix Movies and TV Shows — Data Analysis and Interactive Dashboard

An end-to-end descriptive analysis of the supplied Netflix catalog snapshot. The project uses Python/pandas for repeatable preprocessing and aggregation and a static HTML/CSS/JavaScript dashboard for exploration.

## Quick start

1. Use Python 3.10+ and install dependencies: `python -m pip install -r requirements.txt`.
2. Keep the source CSV at `dataset/netflix_titles.csv`.
3. From the repository root run `python backend/main.py` to create cleaned data, EDA/statistical tables, charts, and `backend/data/dashboard_data.json`.
4. Serve the repository root with `python -m http.server 8000`, then open `http://localhost:8000/frontend/`. The browser fetches generated JSON from the frontend assets folder; Chart.js is bundled locally.

Start with the [beginner user guide](documentation/user_guide.md). Read the [final analysis report](reports/analysis_report.md) for the findings and the [documentation index](documentation/README.md) for all project documents.

## Structure

- `dataset/`: read-only source CSV
- `backend/preprocessing/`: loading, validation, normalization, and cleaning
- `backend/analysis/`: metric and aggregate generation
- `backend/visualization/`: export functions for frontend assets
- `frontend/`: interactive static dashboard
- `documentation/` and `reports/`: requirements, guides, definitions, methodology, findings, and validation record

## Scope and limitations

This dataset describes titles, not customers or viewing activity. Findings are catalog counts and distributions. They cannot establish audience demand, popularity, revenue, profitability, licensing status, or causal effects. Multi-valued country and category fields are exploded for those breakdowns, so a title may contribute to more than one group. Full assumptions are documented in the project documents.
=======
# netflix-movies-tv-series
Netflix Movies and TV Shows analysis explores content trends, genres, ratings, and country-wise distribution using Python and interactive dashboards.
>>>>>>> 156c2f7ec02356cc0b4e8904801eda250b161ca5
