# Statistical Analysis Report

## Purpose and approach

This report summarizes the cleaned Netflix catalog with descriptive statistics. The analysis covers 8,807 unique title IDs. It uses the complete supplied snapshot as the descriptive population for this project; no sampling inference, hypothesis tests, confidence intervals, or causal claims are made.

Movie runtimes and TV-show season counts are treated as separate measures. Standard deviation is the sample standard deviation (`ddof=1`). Potential outliers use the 1.5 × IQR rule and are flagged for review only. No statistical outliers are removed.

## Catalog composition

| Type | Titles | Share of all titles |
|---|---:|---:|
| Movie | 6,131 | 69.62% |
| TV Show | 2,676 | 30.38% |

## Numeric summaries

| Measure | N | Mean | Median | Mode | Sample SD | Q1 | Q3 | Min | Max |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Release year | 8,807 | 2014.18 | 2017 | 2018 | 8.82 | 2013 | 2019 | 1925 | 2021 |
| Movie runtime (minutes) | 6,131 | 99.56 | 98 | 90 | 28.29 | 87 | 114 | 3 | 312 |
| TV-show length (seasons) | 2,676 | 1.76 | 1 | 1 | 1.58 | 1 | 2 | 1 | 17 |

Movie runtime has a mean above its median, consistent with a longer-runtime tail. TV-show seasons are concentrated at one or two seasons, with a smaller number of longer-running shows. These are distributions in this catalog snapshot.

## IQR review flags

| Measure | Lower fence | Upper fence | Below lower fence | Above upper fence |
|---|---:|---:|---:|---:|
| Release year | 2004.00 | 2028.00 | 719 | 0 |
| Movie runtime (minutes) | 46.50 | 154.50 | 249 | 201 |
| TV-show seasons | -0.50 | 3.50 | 0 | 259 |

The low release-year flags represent older catalog titles, not necessarily erroneous dates. Runtime and season flags identify less common lengths; they are retained. IQR is a screening convention and does not establish that an observation is invalid.

## Annual count variation

The year with the largest title count by time measure and content type is:

| Time measure | Type | Peak year | Titles in peak year |
|---|---|---:|---:|
| Release year | Movie | 2017 | 767 |
| Release year | TV Show | 2020 | 436 |
| Catalog addition year | Movie | 2019 | 1,424 |
| Catalog addition year | TV Show | 2020 | 595 |

Annual mean and standard deviation are calculated only over years with at least one record for that type. They do not include zero-count years, so the observed-year count differs by type. Addition counts exclude the ten records with missing addition dates.

## Rating distribution

- TV-MA is the most common label overall: 3,207 titles (36.41% of all title IDs).
- TV-MA appears on 2,062 Movies (33.63% of all Movie titles) and 1,145 TV Shows (42.79% of all TV Show titles).
- TV-14 is next overall at 2,160 titles.
- Four records have a rating missing in the source. Three runtime-like strings were stored in the rating field; they were moved to duration in the cleaned dataset and are labeled separately in the rating table.

Percentages by rating use all titles of that content type as the denominator. The source rating labels are retained rather than harmonized into a new rating system.

## Country and category concentration

- **Country:** 3,690 titles are associated with the United States (41.90% of all titles; 46.26% of the 7,976 titles with country metadata). The percentage can overlap because titles may list multiple countries.
- **Category:** International Movies is assigned to 2,752 titles (31.25% of all titles). Category percentages also overlap because titles can have up to three listed categories.

## Interpretation limits

These statistics describe metadata counts and values. They cannot measure viewing, popularity, audience preference, title quality, revenue, costs, or licensing. Historical catalog additions do not measure net growth because removals are not present. No significance tests are appropriate for these descriptive questions without a defined sampling or causal framework and additional outcome data.

## Reproducibility

Run `python backend/analysis/statistical_analysis.py`. The script exports the calculation tables to `backend/data/statistics/`; the report values above are derived from those tables.
