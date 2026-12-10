# Milestone 5 — Statistical Analysis Guide

## Goal

Summarize the cleaned catalog with descriptive statistics and clear denominators. These figures describe the supplied snapshot; they do not estimate audience demand or explain why a pattern occurred.

## Run the analysis

From the project root:

```powershell
python backend/analysis/statistical_analysis.py
```

The script reads `backend/data/cleaned_titles.csv` and writes five CSV tables to `backend/data/statistics/`. It does not modify the cleaned dataset.

## Tables produced

- `numeric_statistics.csv`: count, missing count, mean, median, mode, sample standard deviation, quartiles, IQR, range, 1.5-IQR fences, and values outside the fences for release year, movie minutes, and TV seasons.
- `content_type_shares.csv`: title counts and percentage by Movie/TV Show.
- `rating_shares_by_type.csv`: rating count and percentage of all titles of that type, with source-missing and recovered-runtime cases separated.
- `annual_statistics.csv`: observed years, average/median annual counts, sample standard deviation, and peak year/count for release and addition years by type.
- `top_dimension_concentration.csv`: top country/category title counts with denominators and two percentage definitions.

## Statistical terms in plain English

- **Mean:** arithmetic average.
- **Median:** middle value after sorting; less affected by extreme values than the mean.
- **Mode:** most frequent value.
- **Quartiles / IQR:** Q1 and Q3 mark the 25th and 75th percentiles; IQR is Q3 minus Q1.
- **IQR fence:** values below Q1 − 1.5 × IQR or above Q3 + 1.5 × IQR are flagged for review. They are not automatically errors and are not removed.
- **Sample standard deviation:** describes spread among the observed values; it is not used here to make population or causal claims.
- **Share of type:** rating count divided by all titles of that type, including source-missing and corrected-rating records as separate labels.

For countries and categories, title counts overlap because a title can list multiple values. Their percentages are coverage measures, not mutually exclusive market shares.
