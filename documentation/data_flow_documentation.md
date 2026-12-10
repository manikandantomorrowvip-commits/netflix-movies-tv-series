# Data Flow Documentation

```mermaid
flowchart LR
    A[dataset/netflix_titles.csv] --> B[load_and_clean: pandas]
    B --> C[Schema, missingness, duplicate profile]
    B --> D[Clean titles with parsed date and duration units]
    D --> E[Pandas EDA and statistical analyses]
    E --> F[cleaned_titles.csv and data_quality.csv]
    E --> G[backend/data/dashboard_data.json]
    G --> H[frontend/assets/dashboard_data.json]
    H --> I[HTML / CSS / JavaScript dashboard]
    I --> J[Filtered charts and KPI cards]
    E --> K[Insights report]
```

## Processing steps

1. Read the CSV from the repository dataset directory with pandas.
2. Validate required columns, trim text whitespace, and preserve empty values as missing.
3. Parse `release_year`, `date_added`, and duration. Derive addition year/month and type-specific numeric duration (minutes for movies; seasons for TV shows).
4. Profile missing values and duplicate `show_id` values.
5. Aggregate distinct title counts by type, year, category, country, rating, and duration.
6. Export cleaned records, quality metrics, EDA/statistical tables, chart PNGs, and backend JSON output.
7. Copy the generated JSON to the frontend assets folder. The browser fetches it over HTTP, checks required arrays, applies filters, and renders interactive charts.
8. Reports interpret reproducible descriptive metrics and state the data limitations.

Country and category fields are exploded into one row per value for their rankings. These are many-to-many breakdowns; their totals may exceed the number of distinct catalog titles.
