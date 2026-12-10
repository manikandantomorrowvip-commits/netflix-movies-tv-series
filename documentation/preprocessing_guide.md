# Milestone 3 — Data Cleaning and Preprocessing Guide

## Goal

Prepare a separate, analysis-ready copy of the Netflix titles dataset. The source CSV stays unchanged, and no title rows are deleted.

## Files

- Python functions: `backend/preprocessing/clean.py`
- Raw input: `dataset/netflix_titles.csv`
- Cleaned output: `backend/data/cleaned_titles.csv`
- Quality output: `backend/data/data_quality.csv`

## Run the preprocessing step

From the project root, run:

```powershell
python backend/preprocessing/clean.py
```

This runs only loading, quality profiling, cleaning, and separate CSV export. It does not run EDA, statistical analysis, chart generation, or the dashboard pipeline.

Expected console output names the two saved files. The cleaned CSV contains the original 8,807 rows and includes parsed date/year and duration columns. The quality CSV reports source missing values, cleaned missing values, invalid values, recovered values, and treatment notes.

## What the code does

1. Reads the source with pandas and checks that all 12 expected fields exist.
2. Records the source missing-value counts and retains the three original fields in `date_added_source`, `rating_source`, and `duration_source` for traceability.
3. Trims leading/trailing spaces. It also trims each comma-separated country, category, director, and cast item and standardizes the separator to comma plus one space. It preserves item order and capitalization.
4. Converts `release_year` to nullable integer and `date_added` to a pandas datetime. The 88 whitespace-prefixed dates parse after trimming; 10 blank dates remain missing.
5. Finds the three Movie records with runtime text (`74 min`, `84 min`, or `66 min`) in `rating` and no `duration`. It carries the runtime into cleaned `duration`, sets cleaned `rating` to missing, and records `duration_recovered_from_rating=True`. The original values remain in the source columns and no records are removed.
6. Parses `duration` into `duration_value`, `duration_unit`, `movie_minutes`, and `tv_seasons`. Minutes and seasons remain separate units.
7. Counts duplicate IDs in the quality report. It does not remove duplicates. The current source has no repeated `show_id` values.
8. Saves the cleaned rows and quality report as separate UTF-8 CSV files.

## Main reusable functions

- `load_and_clean(source)`: validates, profiles, and returns `(titles, quality)` DataFrames without writing files.
- `save_preprocessed(source, output_dir)`: calls `load_and_clean`, creates the output directory, and saves the two CSV files.
- `_clean_text(value)`: trims text and maps blank strings to pandas missing values.
- `_normalize_multi_value(value)`: trims comma-separated items and normalizes their separators.

## Record retention and filtering

All source rows are retained. The code uses a Movie/TV Show condition only to populate the appropriate duration measure; it does not filter records out of the cleaned dataset. Missing values remain missing except for the three documented duration recoveries. Grouping, aggregation, and statistical analysis are later milestones.

## Beginner notes

- `Path` builds file locations so the code works when the project folder moves.
- `pd.read_csv()` loads the CSV into a pandas DataFrame.
- `.str.strip()` behavior is applied through the reusable text-cleaning function.
- `pd.to_numeric(..., errors="coerce")` and `pd.to_datetime(..., errors="coerce")` convert valid values while marking invalid values missing for review.
- `.to_csv()` writes a new output file. It does not overwrite the source because the output path is under `backend/data/`.
