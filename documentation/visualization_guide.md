# Milestone 6 — Data Visualization Guide

## Goal

Create eight static charts in Python from the cleaned dataset. This phase uses Matplotlib; the later interactive website uses Chart.js.

## Run the charts

From the project root:

```powershell
python backend/visualization/create_charts.py
```

The script reads `backend/data/cleaned_titles.csv` and writes eight PNG charts under `backend/visualization/charts/`. It does not change the cleaned dataset.

## Function overview

- `load_cleaned_data(path)` loads the cleaned records and checks required chart fields.
- `_style_axis(ax)` applies the dark chart styling.
- `_finish(fig, ax, output, title, subtitle)` applies common labels and saves one chart.
- `_explode_count(df, column)` counts unique title IDs for each comma-separated value.
- `chart_content_type`, `chart_country`, `chart_release_year`, `chart_rating_pie`, `chart_top_genres`, `chart_movie_runtime`, `chart_tv_seasons`, and `chart_additions_area` each create one requested chart.
- `create_all_charts(df, output_dir)` calls all eight chart functions and returns their paths.
- `main()` loads the cleaned CSV and writes the PNG files.

## Expected chart files

`movies_vs_tv_shows.png`, `content_by_country.png`, `content_by_release_year.png`, `content_ratings_pie.png`, `top_10_genres.png`, `movie_duration_histogram.png`, `tv_show_seasons.png`, and `yearwise_content_additions_area.png`.

See `reports/visualization_report.md` for each chart's business question, fields, method, findings, and interpretation limits.
