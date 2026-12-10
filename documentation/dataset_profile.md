# Dataset Profile — Milestone 2

## 1. Source and method

| Item | Finding |
|---|---|
| Source file | `dataset/netflix_titles.csv` |
| File size | 3,399,671 bytes |
| Format | CSV with header row |
| Read method | `pandas.read_csv(..., encoding="utf-8-sig")` |
| Shape | 8,807 rows × 12 columns |
| Record grain | One catalog title record per row |
| Candidate identifier | `show_id` |
| Unique IDs | 8,807 |
| Repeated IDs | 0 |
| Exact duplicate rows | 0 |
| Environment used for this profile | Python 3.14.6, pandas 3.0.3 |

The profile describes the supplied file before cleaning. No rows were removed or modified for this milestone.

## 2. Schema and data dictionary

| Field | Inferred source type | Missing | Description / profiling notes |
|---|---|---:|---|
| `show_id` | String | 0 | Catalog identifier; unique across the 8,807 rows in this file. |
| `type` | String | 0 | Content type: Movie or TV Show. |
| `title` | String | 0 | Title name; one record has surrounding whitespace. |
| `director` | String | 2,634 | Director or directors in a comma-separated string; some records list multiple names. |
| `cast` | String | 825 | Cast names in a comma-separated string; some records list many names. |
| `country` | String | 831 | Country or countries in a comma-separated string. |
| `date_added` | String | 10 | Date added to catalog, represented as month name, day, and year. 88 populated values have leading whitespace. |
| `release_year` | Integer | 0 | Stated release year; range is 1925–2021. |
| `rating` | String | 4 | Content rating label. Three movie rows contain runtime-like values here instead of a rating. |
| `duration` | String | 3 | Mixed text units: movie minutes or TV-show seasons. Three movie rows are missing duration and have the minute value in `rating`. |
| `listed_in` | String | 0 | One or more comma-separated category/genre labels. |
| `description` | String | 0 | Short title description. |

## 3. Record counts and ranges

- Movies: **6,131** (69.62% of rows).
- TV Shows: **2,676** (30.38% of rows).
- Release years range from **1925 through 2021**. The highest release-year counts are 2018 (1,147), 2017 (1,032), 2019 (1,030), 2020 (953), and 2016 (902).
- `date_added` has **8,797 populated values** and 10 missing values. After trimming surrounding whitespace, all populated values parse, spanning **January 1, 2008 through September 25, 2021**.
- Movie duration parses for **6,128** rows; range is 3–312 minutes and median is 98 minutes.
- TV duration parses for **2,676** rows; range is 1–17 seasons and median is 1 season.

Release year and catalog addition date are distinct measures and must be analyzed separately.

## 4. Missing values

| Field | Missing count | Percent of rows |
|---|---:|---:|
| `director` | 2,634 | 29.91% |
| `country` | 831 | 9.44% |
| `cast` | 825 | 9.37% |
| `date_added` | 10 | 0.11% |
| `rating` | 4 | 0.05% |
| `duration` | 3 | 0.03% |
| All other fields | 0 | 0.00% |

Pandas inferred nulls for empty CSV cells; no zero-length strings remained in the source columns. Missing metadata must remain visible in quality outputs and must not be interpreted as a zero value.

## 5. Categorical and multi-value fields

| Field | Distinct split values | Rows with more than one listed value | Maximum values in one row |
|---|---:|---:|---:|
| `country` | 123 | 1,315 | 12 |
| `listed_in` | 42 | 6,787 | 3 |
| `director` | 4,993 | 614 | 13 |
| `cast` | 36,439 | 7,101 | 50 |

Counts by split value are overlapping: one title can contribute to several countries, categories, directors, or cast members. Values should be split and trimmed for those analyses, with duplicate values within the same row handled consistently.

## 6. Data quality observations for Milestone 3

1. **Whitespace:** 88 nonblank `date_added` values have leading whitespace, and one title value has surrounding whitespace. Trim text before parsing and grouping.
2. **Date parsing:** Parsing the raw date string without trimming fails on those 88 values. After trimming, all 8,797 populated dates parse. The 10 missing values remain missing.
3. **Rating/duration misplacement:** Three movie records have `rating` values `74 min`, `84 min`, and `66 min`, while `duration` is missing. They appear to encode runtimes in the wrong field. Preserve the source fields and decide/document a recovery rule during cleaning; do not discard these records.
4. **Duration is type-dependent:** The value contains a number and a unit label. Parse to separate numeric movie minutes and TV seasons; do not aggregate the units together.
5. **Multi-value dimensions:** Comma-separated values require trimming and deliberate one-to-many expansion for country, category, director, and cast analyses.
6. **No duplicate identifiers:** All `show_id` values are unique in this input. Repeat the duplicate check after future source refreshes.

## 7. Milestone 2 outcome

The row grain, schema, missingness, identifier uniqueness, date parsing behavior, duration patterns, and multi-value field behavior are documented. The source has not been cleaned or altered. Milestone 3 will implement preprocessing and record the treatment of the three misplaced duration values before proceeding to EDA.
