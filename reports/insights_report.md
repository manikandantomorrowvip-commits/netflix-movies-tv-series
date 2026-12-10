# Final Business Insights — Netflix Catalog Analysis

## Key observations

1. **Movie-led catalog mix:** Movies account for 6,131 titles (69.62%) and TV Shows for 2,676 (30.38%). This describes format representation, not viewing preference.
2. **Distinct release and addition peaks:** The most represented release year is 2018 (1,147 titles). The largest recorded catalog addition year is 2019 (2,016 titles). Release year and addition year answer different questions.
3. **Country associations overlap:** The United States is listed for 3,690 titles, followed by India (1,046) and the United Kingdom (806). One title can list multiple countries.
4. **International Movies is the most frequent category:** It is listed for 2,752 titles, followed by Dramas (2,427) and Comedies (1,674). Category counts overlap and do not measure audience popularity.
5. **Different content types have different length measures:** Movie runtime has a median of 98 minutes; TV-show duration has a median of one season. These units should not be combined.
6. **TV-show duration is concentrated at shorter season counts:** 1,793 shows list one season and 425 list two seasons. The source does not include episode counts or completion status.
7. **Metadata completeness varies:** Director is missing in 2,634 records; country in 831; cast in 825. Those gaps limit associated comparisons.
8. **Recorded additions peak before the snapshot ends:** Addition counts peak in 2019. The final observed date is September 25, 2021, and removal history is absent, so the counts do not represent net catalog growth.

## Business interpretation

The results provide catalog composition and metadata coverage for exploratory content planning. They can help analysts identify which periods, countries, categories, rating labels, and length ranges are most represented in the supplied snapshot. They cannot show what viewers preferred or which content generated engagement or financial value.

## Actions supported by this dataset

- Review format balance and catalog coverage across content metadata dimensions.
- Use separate release-year and addition-year views when discussing title history.
- Consider missing fields and multi-value counting rules when comparing countries, categories, and directors.
- Treat unusual runtime or season values as review candidates rather than deleting them automatically.

## Additional data needed for performance questions

To evaluate popularity, audience demand, retention, revenue, licensing, or regional availability, join this catalog to validated data at a documented grain with suitable title keys and time/region coverage. Those measures are not inferred from catalog counts in this report.

## Source and methodology

Source: `dataset/netflix_titles.csv`, 8,807 rows, processed with the documented Python/pandas pipeline. Counts use distinct `show_id`; country/category/director counts split comma-separated values and may overlap. The three runtime-like values mislocated in the rating field are recovered into cleaned duration data and flagged. See the [Final Data Analysis Report](analysis_report.md), [Visualization Report](visualization_report.md), and [Testing and Validation Report](../documentation/testing_validation_report.md) for calculation details and limitations.
