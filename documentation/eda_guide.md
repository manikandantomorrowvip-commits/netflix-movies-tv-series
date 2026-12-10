# Milestone 4 — Exploratory Data Analysis Guide

## Goal

Use pandas to answer the approved catalog questions from the cleaned dataset. This phase produces summary tables and a written EDA report. It does not create charts or a dashboard yet.

## Run the EDA

From the project root, run:

```powershell
python backend/analysis/eda.py
```

The script reads `backend/data/cleaned_titles.csv`, checks that the required columns exist, calculates the summary tables, and saves CSV files into `backend/data/eda/`.

## What the functions do

- `load_cleaned_data(path)` loads the cleaned CSV and checks the required EDA columns.
- `summarize_content_mix(df)` counts unique title IDs and share by Movie/TV Show.
- `count_by_year(df, year_column)` calculates title counts by year and type.
- `explode_value_counts(df, column)` splits comma-separated values and counts distinct titles for each value.
- `summarize_ratings(df)` counts rating labels and distinguishes source-missing values from corrected runtime values.
- `summarize_durations(df)` calculates movie runtime and TV season summaries and their frequency tables.
- `summarize_country_genre_variety(df)` counts category variety and associated titles per country.
- `build_eda_tables(df)` creates all tables used in this milestone.
- `save_eda_tables(tables, output_dir)` writes the tables as CSV.

## How to read the results

- `*_total.csv` files rank all content types together. `*_by_type.csv` files separate Movies and TV Shows.
- Country, category, and director counts can overlap because one title may list multiple values.
- `added_year` comes from Netflix catalog addition date; `release_year` comes from the title’s stated release year.
- `movie_runtime_bands.csv` is in minutes. `tv_season_counts.csv` uses number of seasons.
- `rating_counts.csv` contains explicit rows for missing source ratings and runtime values moved from the rating field.
- See `reports/eda_report.md` for the business interpretation and limitations of each finding.
