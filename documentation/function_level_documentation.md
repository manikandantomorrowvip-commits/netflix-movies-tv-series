# Function-Level Documentation

## `preprocessing.clean.load_and_clean(source)`

- **Purpose:** Load the CSV, validate required columns, profile missing values, normalize text, parse dates/years, recover three identified misplaced movie durations, and derive type-specific numeric duration columns.
- **Input:** `source: pathlib.Path`, the source CSV location.
- **Returns:** `(titles, quality)`, pandas DataFrames. `titles` contains all source rows and fields plus `date_added_source`, `rating_source`, `duration_source`, `duration_recovered_from_rating`, `added_year`, `added_month`, `duration_value`, `duration_unit`, `movie_minutes`, and `tv_seasons`. `quality` has `field`, `source_missing_count`, `cleaned_missing_count`, `invalid_count`, `recovered_count`, and `notes`.
- **Errors:** `FileNotFoundError` for absent input; `ValueError` for required columns missing or blank identifiers; pandas parsing errors are surfaced.
- **Side effects:** None; the raw source is not modified and no rows are removed.

## `preprocessing.clean.save_preprocessed(source, output_dir)`

- **Purpose:** Run preprocessing and save clean records and quality results separately.
- **Input:** Source CSV path and generated output directory path.
- **Returns:** Paths to `cleaned_titles.csv` and `data_quality.csv`.
- **Side effects:** Creates the output directory if needed and writes/replaces these generated outputs only.

## `preprocessing.clean._clean_text(value)`

- **Purpose:** Trim surrounding whitespace and map blank text values to pandas missing values.
- **Input/return:** One scalar source value; cleaned string or `pd.NA`.
- **Side effects:** None.

## `preprocessing.clean._normalize_multi_value(value)`

- **Purpose:** Trim comma-separated values and normalize separators while preserving order and capitalization.
- **Input/return:** One scalar multi-value string; normalized string or `pd.NA`.
- **Side effects:** None.

## `analysis.analyze._explode_counts(df, column, type_filter=None)`

- **Purpose:** Split a comma-separated dimension and count unique title IDs by value.
- **Input:** Clean title DataFrame, column name, optional content type.
- **Returns:** Sorted DataFrame with content `type`, dimension value, and `title_count` (up to 20 values per type in dashboard aggregates).
- **Caveat:** A title may contribute to multiple dimension values.

## `analysis.analyze.build_analysis(df)`

- **Purpose:** Construct named aggregate DataFrames for dashboard and reporting.
- **Input:** Clean title DataFrame.
- **Returns:** Dictionary keyed by `content_mix`, `release_year`, `added_year`, `countries`, `genres`, `ratings`, `movie_runtime`, `tv_seasons`, `duration_summary`, and `data_quality`.
- **Counting:** Distinct show IDs for categorical aggregates; duration values remain type-specific.

## `visualization.export.export_dashboard_data(analyses, destination)`

- **Purpose:** Serialize aggregate tables to `dashboard_data.json`.
- **Input:** Analysis dictionary and destination directory path.
- **Returns:** None.
- **Side effects:** Creates the destination directory and overwrites the generated JSON output.

## Frontend functions

- **`renderBars(target, rows, labelKey, countKey, limit)`:** Render proportional accessible-context bar rows from aggregate records.
- **`renderTrend(target, rows, yearKey, typeFilter)`:** Aggregate by year and draw an SVG trend with count gridlines and year labels.
- **`render()`:** Apply selected content type, update KPI cards, trends, rankings, rating and duration views.
- **`init()`:** Fetch generated JSON, register the filter event, render, and surface a readable load error.

Dashboard helpers do not mutate source data. `fetch()` requires the page to be served over HTTP locally.

## EDA functions in `analysis.eda`

- **`load_cleaned_data(path)`:** Loads the separate cleaned CSV, checks required fields, and prepares the addition date/year for grouping. Returns a pandas DataFrame.
- **`summarize_content_mix(df)`:** Counts distinct IDs and calculates each type's percentage of all distinct IDs. Returns a DataFrame.
- **`count_by_year(df, year_column)`:** Counts unique title IDs by the requested year field and content type. Missing years are excluded from that grouped result.
- **`explode_value_counts(df, column)`:** Splits comma-separated values, removes duplicate title/value pairs, and returns distinct title counts by type and value.
- **`summarize_ratings(df)`:** Groups cleaned rating labels and reports source-missing and recovered-runtime records as separate labels.
- **`summarize_durations(df)`:** Returns duration summary statistics, movie runtime bands, and TV season frequency counts with units kept separate.
- **`summarize_country_genre_variety(df)`:** Calculates the number of distinct listed categories and associated title count for each country.
- **`build_eda_tables(df)`:** Calls the EDA summaries and returns a dictionary of 17 named DataFrames.
- **`save_eda_tables(tables, output_dir)`:** Creates the destination directory and saves each DataFrame as UTF-8 CSV.
- **`main()`:** Loads the generated cleaned dataset, builds the EDA tables, writes them under `backend/data/eda/`, and prints a brief summary.

## Statistical functions in `analysis.statistical_analysis`

- **`load_cleaned_data(path)`:** Loads the cleaned dataset and parses its date column; raises a clear error for missing files or required columns.
- **`_describe_measure(values, measure, unit)`:** Calculates numeric summaries and IQR fences/outlier counts for one numeric series. Flags values but does not remove them.
- **`calculate_numeric_statistics(df)`:** Summarizes release year, movie minutes, and TV seasons as separate measures.
- **`calculate_rating_shares(df)`:** Counts rating labels by type and calculates shares using the full type count as denominator; keeps missing and recovered rating cases distinct.
- **`calculate_annual_statistics(df)`:** Calculates observed-year count summaries and peak years for release and addition timelines by type.
- **`calculate_dimension_concentration(df, top_n=10)`:** Counts leading country and category assignments and gives explicit denominators for the associated percentages.
- **`build_statistical_tables(df)`:** Returns the five named statistical output DataFrames.
- **`save_statistical_tables(tables, output_dir)`:** Creates a directory and saves each table as UTF-8 CSV.
- **`main()`:** Loads cleaned data, creates the statistical tables, writes them under `backend/data/statistics/`, and prints a brief summary.

## Visualization functions in `visualization.create_charts`

- **`load_cleaned_data(path)`:** Loads cleaned title records, checks fields used in the charts, and parses release/addition dates.
- **`_style_axis(ax)`:** Applies chart panel, text, grid, and tick styling.
- **`_finish(fig, ax, output, title, subtitle)`:** Applies the shared chart title/subtitle/layout and saves one PNG file.
- **`_explode_count(df, column)`:** Splits a comma-separated field and counts unique title IDs per listed value.
- **`chart_content_type(df, output)`:** Creates the Movie/TV Show count bar chart.
- **`chart_country(df, output, top_n=10)`:** Creates the top-country horizontal bar chart.
- **`chart_release_year(df, output)`:** Creates a release-year line chart with no-record years shown as zero.
- **`chart_rating_pie(df, output)`:** Creates a pie chart for the six leading rating labels and a grouped remainder slice.
- **`chart_top_genres(df, output, top_n=10)`:** Creates the top-category horizontal bar chart.
- **`chart_movie_runtime(df, output)`:** Creates a movie runtime histogram in minutes and marks the median.
- **`chart_tv_seasons(df, output)`:** Creates a TV-show count bar chart by number of seasons.
- **`chart_additions_area(df, output)`:** Creates a stacked area chart of titles added per year by type.
- **`create_all_charts(df, output_dir)`:** Calls all eight chart functions and returns their file paths.
- **`main()`:** Loads the cleaned dataset, creates the charts, and prints their paths.

## Backend orchestration in `backend.main`

- **`run_pipeline(source=SOURCE_PATH)`:** Runs preprocessing, EDA, descriptive statistics, chart generation, and dashboard JSON export in order. Returns generated paths and unique-title count. It does not modify raw input; it copies the generated JSON to the frontend assets path but does not launch a web server.
- **`main()`:** Calls `run_pipeline()` and prints output locations for beginner-friendly command-line feedback.

## Dashboard export functions in `visualization.export`

- **`build_dashboard_tables(titles, eda_tables, statistical_tables, quality)`:** Converts module outputs into named dataframes with stable dashboard keys and fields.
- **`export_dashboard_data(tables, destination)`:** Serializes the named tables as JSON record arrays and writes `dashboard_data.json` under the destination directory.

## Frontend functions in `frontend/js/script.js`

- **`setStatus(message, state)`:** Shows loading, connected, or error status text.
- **`baseOptions(settings)`:** Builds shared Chart.js options for axes, legends, stacking, and tooltips.
- **`drawChart(id, type, data, options, emptyMessage)`:** Creates a chart instance and handles empty results.
- **`filteredRows(rows, applyYear, yearKey)`:** Applies selected content type and optional year bounds.
- **`aggregateByValue(rows, valueKey)`:** Applies search/type filters and groups split-value counts for ranking charts.
- **`trendByYear(rows, yearKey)`:** Aggregates annual title counts for the selected type and release-year range.
- **`renderKpis()` and chart render functions:** Update summary cards and draw content type, country, genre, release, additions, ratings, movie runtime, and season charts.
- **`renderDashboard()`:** Refreshes the KPI cards and charts after data or filters change.
- **`connectDashboardData(payload)`:** Validates required arrays and renders a supplied backend object.
- **`loadDashboardData()`:** Fetches `assets/dashboard_data.json` without cache and displays loading or fetch/parse errors.
- **`initializeControls()`:** Registers filters, reset, mobile navigation, and sidebar interactions.
- **`initialize()`:** Connects controls, checks local Chart.js availability, then uses an injected payload or fetches the frontend JSON.
