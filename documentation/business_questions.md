# Business Problems and Questions

## Purpose

This document translates catalog-planning concerns into analysis questions that can be answered with `dataset/netflix_titles.csv`. Each question identifies the business use, metric, suggested visualization, and interpretation limits.

## Business problems

1. **Catalog mix is not immediately visible.** Content teams need a concise view of how many movie and TV-show records the catalog contains.
2. **Geographic representation is difficult to compare.** The country field can contain multiple countries per title, so simple row counts can obscure how representation is attributed.
3. **Category coverage is hard to summarize.** Each title may have several listed categories, and catalog frequency can be mistaken for audience popularity.
4. **Different time concepts can be conflated.** A title's release year and the date it was added to Netflix represent separate events.
5. **Ratings and duration use distinct classifications and units.** Rating labels vary by content type; movie runtimes are in minutes while TV-show durations are in seasons.
6. **Creator and geographic diversity are not summarized.** Directors and countries can be associated with multiple titles or values, which requires explicit distinct-title counting rules.
7. **Metadata completeness affects comparisons.** Missing director, country, date, rating, and duration values may change the coverage of each chart.

## Detailed business questions

| ID | Business question | Business relevance | Metric and fields | Suggested visualization | Interpretation and caveats |
|---|---|---|---|---|---|
| BQ-01 | Which content type is more common in the catalog: Movies or TV Shows? | Understand the catalog's composition by format. | Distinct `show_id` count and share by `type`; share denominator is all distinct title IDs. | KPI cards and a bar or doughnut chart. | A larger catalog count does not mean greater viewership or preference. |
| BQ-02 | Which countries are associated with the most content? | Explore the geographic representation recorded in the catalog. | Distinct title count by each split value in `country`. | Ranked horizontal bar chart, with type filter. | A title listing multiple countries contributes to each country. Counts overlap and are not shares of a mutually exclusive total. Missing country is excluded and reported separately. |
| BQ-03 | Which content genres/categories appear most frequently in the catalog? | Identify the most represented categories for catalog review. | Distinct title count by each split value in `listed_in`. | Ranked horizontal bar chart, with type filter. | “Most frequent” means most catalog records tagged with the category. It is not audience popularity, viewing demand, or performance. Categories overlap. |
| BQ-04 | How has the Netflix catalog grown over time according to this snapshot? | See the timing pattern in the catalog metadata. | Distinct titles by parsed `date_added` year/month; split by `type`. | Year trend, optionally month trend when labels remain legible. | This shows recorded addition dates in the snapshot. It does not reveal net catalog growth, removals, or the full historical catalog at each point. Ten records have no `date_added`. |
| BQ-05 | Which release years have the highest number of titles in the catalog? | Understand the release-period composition of currently represented titles. | Distinct title count by `release_year`, split by `type`; rank years or show a trend. | Time-series line chart and a top-year table. | This is title release year, not Netflix addition year. Older titles may be present. |
| BQ-06 | How are content ratings distributed, overall and by content type? | Review the classification mix represented in title metadata. | Distinct title count by `rating` and `type`; include missing as a separate category. | Stacked bar chart or grouped horizontal bars. | Rating labels are source metadata. They do not measure quality, audience suitability in every region, or popularity. |
| BQ-07 | Which directors have the most titles in the catalog? | Identify directors with the largest recorded title counts for exploration. | Distinct title count per split value in `director`; optionally split by `type`. | Top-N ranked bar chart. | Director values may be missing and multiple directors may be listed for one title. A title counts once for each director listed. This measures catalog representation only. |
| BQ-08 | What is the distribution of movie durations? | Understand runtime characteristics of movie records. | Parsed movie runtime in minutes from `duration`; summarize count, median, quartiles, and range. | Histogram or box plot, with clear minute units. | Use only parseable movie durations; report excluded/missing values. Do not compare directly with TV-show seasons. |
| BQ-09 | How many TV shows have each season count? | Understand the season-length distribution of TV-show records. | Distinct title count by parsed season count from `duration`. | Column chart or frequency table. | Duration refers to seasons in this dataset; it does not provide episode count, episode length, or whether a series is complete. |
| BQ-10 | Which countries have the highest variety of genres/categories? | Explore the breadth of categories associated with each country. | For each split `country`, count distinct split `listed_in` values across titles attributed to that country. | Ranked bar chart and detail table. | A multi-country title is attributed to each listed country. This is a catalog metadata association, not a measure of cultural diversity or content origin. Countries with more titles may naturally accumulate more categories; show title count alongside category variety. |

## Metric definitions and processing rules

- **Catalog title count:** distinct non-missing `show_id` values after validating identifier duplication. For the supplied snapshot, the profiling found no repeated IDs.
- **Catalog share:** type count divided by all distinct title IDs, multiplied by 100.
- **Country, category, director, and country-category counts:** split comma-separated values, trim whitespace, remove duplicate values within a title, then count distinct title IDs for each value or pair.
- **Release trend:** group on `release_year`; do not substitute `date_added`.
- **Catalog addition trend:** parse `date_added` and group by year or month; missing dates are excluded from the time series and counted in data quality output.
- **Rating distribution:** preserve source rating labels; retain missing rating as an explicit missing category.
- **Movie duration:** parse the numeric value for records with `type = Movie`; unit is minutes.
- **TV-show duration:** parse the numeric value for records with `type = TV Show`; unit is seasons.
- **Country-category variety:** count distinct category labels per country across titles attributed to that country. Also report the number of associated titles to provide context.
- **Missing metadata:** retain as missing; do not replace with zero, “Unknown” as a source value, or inferred content.

## Dataset limitations and questions requiring more data

The CSV can answer how often catalog metadata values appear. It cannot determine which movies, shows, genres, countries, or directors are popular with viewers. That requires title-level views, watch time, completion, or another validated engagement measure. Revenue, cost, retention, regional availability, licensing, and causal-impact questions also require additional sources and documented join keys. Do not use catalog counts as a proxy for these outcomes.
