# Netflix Movies and TV Shows — Final Data Analysis Report

## Executive summary

This project analyzes the supplied Netflix Movies and TV Shows catalog CSV and presents the results in a responsive interactive dashboard. The cleaned snapshot contains **8,807 unique title records**: **6,131 Movies (69.62%)** and **2,676 TV Shows (30.38%)**. The most represented release year is 2018, while the largest recorded catalog addition year is 2019. Movie runtime has a median of 98 minutes; TV-show duration has a median of one season.

The results describe catalog metadata only. The file contains no viewing, customer, revenue, cost, licensing, or availability measures, so the analysis does not establish popularity, audience demand, financial performance, or causal impact.

## 1. Project objectives

- Profile and clean the supplied CSV without modifying the raw source or silently deleting records.
- Describe catalog composition, release history, addition timing, geography, categories, ratings, and duration.
- Calculate reproducible descriptive statistics using explicit counting rules and denominators.
- Generate Python visualizations and connect actual analysis outputs to an interactive browser dashboard.
- Document the project workflow and communicate the limits of the source data.

## 2. Dataset description

| Item | Description |
|---|---|
| Dataset | Netflix Movies and TV Shows |
| File | `dataset/netflix_titles.csv` |
| Domain | OTT / entertainment catalog metadata |
| Source shape | 8,807 rows × 12 columns |
| Record grain | One title record per row |
| Identifier | `show_id` — unique for all 8,807 rows in this snapshot |
| Fields | `show_id`, `type`, `title`, `director`, `cast`, `country`, `date_added`, `release_year`, `rating`, `duration`, `listed_in`, `description` |
| Date coverage | `date_added` ranges from January 1, 2008 through September 25, 2021; 10 values are missing |
| Release coverage | `release_year` ranges from 1925 through 2021 |

The source file was retained unchanged. The cleaned dataset and generated outputs are stored separately under `backend/data/`.

## 3. Data preprocessing

The Python/pandas preprocessing pipeline validates the required fields, records source missingness, trims surrounding whitespace, normalizes comma-separated value separators, converts dates and release years, and derives separate numeric duration fields.

- The 88 populated `date_added` strings with leading spaces parse after trimming; 10 missing dates remain missing.
- Country, director, cast, and category values are comma-separated. Each item is trimmed without changing capitalization or order.
- Movie duration is represented as minutes; TV-show duration as seasons. The units are never combined.
- Three movie runtimes (`74 min`, `84 min`, and `66 min`) were found in the source `rating` field while `duration` was empty. The pipeline carries those values into cleaned duration fields, clears the invalid cleaned rating, records a recovery flag, and retains the original source values in trace columns.
- No title records were removed. Duplicate checking found zero repeated `show_id` values.

### Source completeness

| Source field | Missing records | Percent of source rows |
|---|---:|---:|
| `director` | 2,634 | 29.91% |
| `country` | 831 | 9.44% |
| `cast` | 825 | 9.37% |
| `date_added` | 10 | 0.11% |
| `rating` | 4 | 0.05% |
| `duration` | 3 | 0.03% |
| Other fields | 0 | 0.00% |

The three duration gaps are recovered from the misplaced rating values during cleaning. Missing values are not imputed.

## 4. Exploratory data analysis

### Catalog mix

| Type | Titles | Share |
|---|---:|---:|
| Movie | 6,131 | 69.62% |
| TV Show | 2,676 | 30.38% |

Movie entries form the larger share of records in this snapshot. This is a catalog composition observation, not a measure of viewing preference.

### Release and addition timelines

- Release-year counts peak in **2018 (1,147 titles)**, followed by 2017 (1,032), 2019 (1,030), 2020 (953), and 2016 (902).
- Catalog addition counts peak in **2019 (2,016 titles)**, followed by 2020 (1,879), 2018 (1,649), and 2021 (1,498).
- By type, the highest release-year counts are Movies in 2017 (767) and TV Shows in 2020 (436). Highest recorded addition counts are Movies in 2019 (1,424) and TV Shows in 2020 (595).
- The addition-date data ends on September 25, 2021, so 2021 is a partial year in this snapshot. Addition counts also do not include removals and therefore are not net catalog growth.

Release year and catalog addition year represent different events and should be read as separate timelines.

### Country and category coverage

| Rank | Country | Titles associated with country |
|---:|---|---:|
| 1 | United States | 3,690 |
| 2 | India | 1,046 |
| 3 | United Kingdom | 806 |
| 4 | Canada | 445 |
| 5 | France | 393 |

| Rank | Listed category | Titles assigned to category |
|---:|---|---:|
| 1 | International Movies | 2,752 |
| 2 | Dramas | 2,427 |
| 3 | Comedies | 1,674 |
| 4 | International TV Shows | 1,351 |
| 5 | Documentaries | 869 |

Country and category values overlap because titles can list more than one value. “Most frequent category” means most often assigned in the metadata, not most popular with viewers. Country/category variety is explored by counting distinct listed categories per country; the United States has 42 categories across 3,690 associated titles, followed by the United Kingdom and Canada with 37 each.

### Directors

The highest title counts by listed director are Rajiv Chilaka (22), Jan Suter (21), Raúl Campos (19), Marcus Raboy (16), and Suhas Kadav (16). A title listing multiple directors contributes once to each listed director. Director metadata is missing for 2,634 records.

### Ratings

The most frequent source rating labels are TV-MA (3,207), TV-14 (2,160), TV-PG (863), R (799), and PG-13 (490). TV-MA is 36.41% of all title records, 33.63% of Movies, and 42.79% of TV Shows. Rating shares by type use all titles of that type as the denominator; source-missing values and the three corrected runtime entries are labeled separately in the analysis output.

Rating labels describe supplied classification metadata. They are not quality scores or audience response measures.

### Duration

| Type | Records with usable duration | Median | Mean | Q1–Q3 | Range |
|---|---:|---:|---:|---:|---:|
| Movie | 6,131 | 98 minutes | 99.56 minutes | 87–114 minutes | 3–312 minutes |
| TV Show | 2,676 | 1 season | 1.76 seasons | 1–2 seasons | 1–17 seasons |

The most common movie runtime band is 90–119 minutes (3,092 titles). TV-show counts by seasons are: one season (1,793), two seasons (425), three seasons (199), and four seasons (95). Season count does not provide episode count, episode length, or completion status.

## 5. Statistical findings

Descriptive numeric summaries are calculated over the cleaned snapshot. Standard deviation is the sample standard deviation (`ddof=1`). No inferential tests or causal analysis were used.

| Measure | N | Mean | Median | Mode | Sample SD | IQR |
|---|---:|---:|---:|---:|---:|---:|
| Release year | 8,807 | 2014.18 | 2017 | 2018 | 8.82 | 6 years |
| Movie runtime | 6,131 | 99.56 min | 98 min | 90 min | 28.29 min | 27 min |
| TV-show seasons | 2,676 | 1.76 | 1 | 1 | 1.58 | 1 season |

The 1.5 × IQR rule flagged 719 release years below its lower fence, 249 short and 201 long movie runtimes, and 259 TV-show records above three seasons. These are review flags, not errors. Older release years and less common runtimes/seasons are retained.

## 6. Data visualizations

Eight charts were generated with Python/Matplotlib. Each chart’s question, columns, method, findings, and interpretation are documented in the [Visualization Report](visualization_report.md).

| Chart | Main result | File |
|---|---|---|
| Movies vs TV Shows — bar | 6,131 Movies; 2,676 TV Shows | [PNG](../backend/visualization/charts/movies_vs_tv_shows.png) |
| Content by Country — bar | United States leads with 3,690 associated titles | [PNG](../backend/visualization/charts/content_by_country.png) |
| Content by Release Year — line | Peak release year is 2018 with 1,147 titles | [PNG](../backend/visualization/charts/content_by_release_year.png) |
| Content Ratings — pie | TV-MA is the largest label group | [PNG](../backend/visualization/charts/content_ratings_pie.png) |
| Top 10 Genres — bar | International Movies is the most frequent listed category | [PNG](../backend/visualization/charts/top_10_genres.png) |
| Movie Duration — histogram | Median is 98 minutes; 90–119 minute band is largest | [PNG](../backend/visualization/charts/movie_duration_histogram.png) |
| TV Shows by Seasons — bar | One season is most common (1,793 shows) | [PNG](../backend/visualization/charts/tv_show_seasons.png) |
| Year-wise Content Additions — area | Recorded additions peak in 2019 at 2,016 | [PNG](../backend/visualization/charts/yearwise_content_additions_area.png) |

The local interactive dashboard uses Chart.js and the JSON generated by the pandas backend.

## 7. Business insights

1. The snapshot is more heavily represented by Movies than TV Shows; this is a useful format baseline for catalog review.
2. Release-year concentration peaks in 2017–2020, while catalog addition counts peak in 2019. These dates are not interchangeable.
3. Country and category metadata provide multiple associations per title, so rankings describe representation and not exclusive market shares.
4. Movie runtimes center near 98 minutes, while TV-show entries most often list one season. The measures use different units and should remain separate.
5. Missing director/country/cast fields and malformed rating entries affect the coverage and interpretation of their respective breakdowns.
6. These findings can guide further catalog exploration, but business performance decisions require additional outcome data.

## 8. Limitations

- The dataset is a catalog metadata snapshot; the addition-date range ends in September 2021.
- No customer, viewership, watch-time, engagement, subscription, revenue, cost, licensing, or regional availability fields are present.
- Counts cannot establish popularity, demand, profitability, or causal effects.
- Country, category, director, and cast values can be multi-valued; breakdown totals overlap.
- Missing metadata limits some comparisons.
- Rating labels are preserved as supplied; this report does not harmonize them across classification systems or regions.
- IQR flags indicate uncommon values, not invalid records.

## 9. Conclusion

The project delivers a reproducible pandas pipeline, cleaned dataset, EDA/statistical outputs, eight Python charts, and an interactive dashboard connected through generated JSON. The results provide a descriptive view of title mix, timing, countries, categories, ratings, and duration in the supplied file. They do not measure how titles performed with viewers or financially.

## 10. Future enhancements

- Add validated viewership, watch-time, customer, revenue, cost, licensing, and regional availability data if performance questions are required.
- Refresh the catalog source and report snapshot coverage before comparing time periods.
- Improve category and rating metadata harmonization with documented business rules.
- Add a country-category matrix and further dashboard controls for type and year.
- Automate narrative report generation from the current output tables so written findings refresh with the dataset.
- Conduct broader cross-browser and device testing before production deployment.

## Reproducibility

From the project root, run `python backend/main.py` to regenerate the cleaned dataset, quality report, EDA/statistical CSV outputs, chart PNGs, and dashboard JSON. Setup and interpretation instructions are in the [User Guide](../documentation/user_guide.md).
