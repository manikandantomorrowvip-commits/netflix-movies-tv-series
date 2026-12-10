# Backend

Install the root `requirements.txt` and run `python backend/main.py` from the repository root. The pipeline reads `dataset/netflix_titles.csv`, writes cleaned title and quality CSVs, EDA tables, statistical tables, and `dashboard_data.json` under `backend/data/`, and generates eight PNG charts under `backend/visualization/charts/`.

Implementation is divided into `preprocessing/` (loading and cleaning), `analysis/` (EDA and descriptive statistics), and `visualization/` (charts and JSON export). The input file is not modified. Frontend transfer and browser connectivity are handled in Milestone 9.
