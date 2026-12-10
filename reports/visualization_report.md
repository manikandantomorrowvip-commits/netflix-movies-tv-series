# Data Visualization Report

This report explains the eight charts generated from the cleaned dataset. All counts use unique `show_id` unless stated otherwise. Charts are static PNG files in `backend/visualization/charts/` and can be regenerated with `python backend/visualization/create_charts.py`.

## 1. Movies vs TV Shows — Bar Chart

![Movies vs TV Shows bar chart](../backend/visualization/charts/movies_vs_tv_shows.png)

- **Business question:** Which content type is more common in this catalog snapshot?
- **Columns used:** `show_id`, `type`.
- **Analysis:** Count distinct title IDs by content type.
- **Key findings:** 6,131 Movies (69.62%) and 2,676 TV Shows (30.38%).
- **Business insight:** The catalog metadata contains more movie records. This provides a format-mix baseline; it does not show which format audiences prefer or watch more.

## 2. Content by Country — Bar Chart

![Top countries by catalog title count](../backend/visualization/charts/content_by_country.png)

- **Business question:** Which countries are most represented in the country field?
- **Columns used:** `show_id`, `country`.
- **Analysis:** Split comma-separated country values, trim each value, count unique titles per country, and show the top ten.
- **Key findings:** United States 3,690; India 1,046; United Kingdom 806; Canada 445; France 393.
- **Business insight:** The chart can help explore the geographic mix recorded in the catalog. Titles can list multiple countries, so bar counts overlap and are not a country market share.

## 3. Content by Release Year — Line Chart

![Catalog titles by release year](../backend/visualization/charts/content_by_release_year.png)

- **Business question:** Which title release periods are most represented?
- **Columns used:** `show_id`, `release_year`.
- **Analysis:** Count distinct IDs by release year; years with no records in the observed range are plotted as zero. The peak year is annotated.
- **Key findings:** The highest count is 1,147 titles released in 2018. Other high years are 2017 (1,032), 2019 (1,030), and 2020 (953).
- **Business insight:** The chart shows the release-era profile of titles present in this file, not the dates when Netflix added them.

## 4. Content Ratings — Pie Chart

![Content rating distribution](../backend/visualization/charts/content_ratings_pie.png)

- **Business question:** How are the most frequent rating labels distributed?
- **Columns used:** `show_id`, `rating`, `rating_source`, `duration_recovered_from_rating`.
- **Analysis:** Count unique titles by cleaned rating. The pie shows the six most frequent labels separately and combines all remaining labels, source-missing ratings, and corrected runtime values into one visible remainder slice.
- **Key findings:** TV-MA has 3,207 titles (36.4%); TV-14 has 2,160 (24.5%); TV-PG has 863 (9.8%); R has 799 (9.1%). The remainder contains 954 titles.
- **Business insight:** The visualization summarizes supplied classification labels. It does not measure title quality or audience response. The grouped remainder should be opened in `backend/data/eda/rating_counts.csv` for detail.

## 5. Top 10 Genres — Bar Chart

![Top ten listed categories](../backend/visualization/charts/top_10_genres.png)

- **Business question:** Which listed categories are most frequent in the catalog?
- **Columns used:** `show_id`, `listed_in`.
- **Analysis:** Split the comma-separated category labels, trim values, and count unique titles by label; display the ten highest counts.
- **Key findings:** International Movies 2,752; Dramas 2,427; Comedies 1,674; International TV Shows 1,351; Documentaries 869.
- **Business insight:** These are the most common catalog tags. A title may have multiple tags; counts are not mutually exclusive and do not measure genre popularity among viewers.

## 6. Movie Duration Distribution — Histogram

![Movie runtime histogram](../backend/visualization/charts/movie_duration_histogram.png)

- **Business question:** How are movie runtimes distributed?
- **Columns used:** `show_id`, `type`, `movie_minutes`.
- **Analysis:** Plot movie durations in 15-minute bins and mark the median. Three runtimes misplaced in the source rating field were recovered and flagged during preprocessing.
- **Key findings:** 6,131 movie runtimes are represented; median is 98 minutes. The 90–119 minute band contains 3,092 titles; the full range is 3–312 minutes.
- **Business insight:** Runtime bands describe catalog characteristics and may help organize content exploration. Short and long values are retained; they are not removed as statistical outliers.

## 7. TV Show Seasons — Bar Chart

![TV shows by season count](../backend/visualization/charts/tv_show_seasons.png)

- **Business question:** How many TV-show records have each season count?
- **Columns used:** `show_id`, `type`, `tv_seasons`.
- **Analysis:** Count distinct TV-show IDs by season count and display observed season values.
- **Key findings:** One season: 1,793 shows; two seasons: 425; three seasons: 199; four seasons: 95. The range is 1–17 seasons.
- **Business insight:** Most listed TV shows have one or two seasons in this dataset. Season count does not reveal episode count, watch time, or whether a show is complete.

## 8. Year-wise Content Growth — Area Chart

![Titles added to catalog by year](../backend/visualization/charts/yearwise_content_additions_area.png)

- **Business question:** How many catalog titles were added in each recorded year, by type?
- **Columns used:** `show_id`, `type`, `date_added`.
- **Analysis:** Count unique IDs by the year in `date_added`, split by content type, and show stacked areas. Missing dates are excluded.
- **Key findings:** The largest total is 2,016 titles in 2019 (1,424 Movies and 592 TV Shows). Total additions were 1,879 in 2020 and 1,498 in 2021.
- **Business insight:** The chart shows additions represented in the snapshot. Since removals are not included, it cannot be interpreted as net catalog growth or as evidence of a business strategy's success.

## General limitations

The dataset has no viewership, customer, revenue, cost, licensing, or regional availability measures. All findings are descriptive metadata observations. Country/category counts overlap; release year and addition year are different fields; movie and TV durations use different units. Use the corresponding EDA and statistical tables for exact counts and definitions.
