# Exploratory Data Analysis Report

## Executive summary

This EDA uses the cleaned copy of the supplied Netflix titles dataset. It contains 8,807 unique title records: 6,131 Movies (69.62%) and 2,676 TV Shows (30.38%). The release-year count is highest in 2018, while the largest recorded addition year is 2019. The most represented country is the United States, and the most frequently listed category is International Movies. These are catalog metadata counts, not audience popularity or financial performance.

## Objective and method

The purpose of this phase is to explore distributions and trends that answer the approved business questions before creating charts. The EDA code reads `backend/data/cleaned_titles.csv` with pandas and writes reusable CSV tables to `backend/data/eda/`.

- Base title counts use distinct `show_id` values.
- `release_year` and `date_added` year are analyzed separately.
- Country, category, and director values are split on commas, trimmed, and counted once per title/value.
- Country/category variety counts distinct category labels among titles attributed to each country. Multi-country titles contribute to each listed country.
- Rating values preserve source labels. Source-missing ratings and the three runtime-like values recovered from `rating` are reported separately.
- Movie runtime is measured in minutes; TV-show duration is measured in seasons.

## Findings by business question

### 1. Which content type is more common?

The data has 6,131 Movies (69.62%) and 2,676 TV Shows (30.38%). This describes record mix in the supplied snapshot only.

### 2. Which countries are most represented?

Top country counts are United States (3,690), India (1,046), United Kingdom (806), Canada (445), and France (393). A title associated with multiple countries contributes to each listed country, so these counts overlap.

### 3. Which genres/categories are most frequent?

Top categories are International Movies (2,752), Dramas (2,427), Comedies (1,674), International TV Shows (1,351), and Documentaries (869). The term “most frequent” refers to metadata tags in the catalog, not viewer popularity. Categories overlap.

### 4. How has content been added over time?

Among records with a usable addition date, the highest addition count is 2,016 in 2019, followed by 1,879 in 2020, 1,649 in 2018, and 1,498 in 2021. Ten source records lack `date_added`. These counts do not include catalog removals, so they are not a net-growth measure. The month table aggregates across years and should not be treated as a seasonality conclusion without considering unequal year coverage.

### 5. Which release years have the most catalog titles?

Release-year counts peak in 2018 (1,147), followed by 2017 (1,032), 2019 (1,030), 2020 (953), and 2016 (902). A title’s release year is distinct from the year it was added to Netflix.

### 6. What is the rating distribution?

The most frequent rating labels are TV-MA (3,207), TV-14 (2,160), TV-PG (863), R (799), and PG-13 (490). Four rating values are missing in the source. Three additional source values were runtimes incorrectly placed in the rating field; those records are identified as recovered rather than counted as a valid rating. Rating labels are metadata and should not be read as quality or audience response.

### 7. Which directors have the most titles?

Top director counts are Rajiv Chilaka (22), Jan Suter (21), Raúl Campos (19), Marcus Raboy (16), and Suhas Kadav (16). Titles listing multiple directors count once for each listed director. The source has no director value for 2,634 records, limiting this comparison.

### 8. What is the movie runtime distribution?

The median runtime is 98 minutes across all 6,131 Movie records after the three documented runtime recoveries. The interquartile range is 87–114 minutes, and the full range is 3–312 minutes. Runtime bands are: under 60 minutes (458), 60–89 (1,383), 90–119 (3,092), 120–149 (936), and 150 or more (262).

### 9. How many TV Shows have each season count?

There are 2,676 TV Show records. The most common duration is one season (1,793 titles), followed by two seasons (425), three seasons (199), and four seasons (95). Season count does not indicate episode count, episode length, or whether a show is complete.

### 10. Which countries show the widest category variety?

The United States has 42 distinct listed categories across 3,690 associated titles. The United Kingdom and Canada each have 37 categories (806 and 445 associated titles). Australia has 36 categories across 160 titles. Countries with more titles have more opportunity to accumulate categories, so the report includes title counts alongside category variety. This is a metadata association, not a measure of cultural diversity.

## Output tables

`backend/data/eda/` contains 17 generated tables: `content_mix`, `release_year_by_type`, `release_year_total`, `added_year_by_type`, `added_year_total`, `added_month_by_type`, `country_counts`, `country_counts_total`, `genre_counts`, `genre_counts_total`, `director_counts`, `director_counts_total`, `rating_counts`, `duration_summary`, `movie_runtime_bands`, `tv_season_counts`, and `country_genre_variety`.

## Limitations

- This is a metadata snapshot and contains no views, watch time, customers, revenue, costs, licensing, or availability by region.
- Catalog counts cannot establish popularity, demand, profitability, or causation.
- Country, category, and director groupings overlap because titles can list multiple values.
- Missing metadata affects the coverage of corresponding breakdowns.
- The month counts combine records across years; observed counts may reflect snapshot coverage rather than a recurring pattern.

## Conclusion

The EDA identifies a movie-heavy catalog mix, a peak of listed release years around 2017–2020, and high country/category representation in a small set of labels. Runtime and season distributions differ in both unit and shape. The results provide chart-ready evidence for the visualization phase while keeping catalog metadata separate from customer or business performance measures.
