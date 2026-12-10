# Business Requirements Document (BRD)

## Document control

| Item | Description |
|---|---|
| Project | Netflix Movies and TV Shows – Data Analysis and Interactive Dashboard |
| Document type | Business Requirements Document |
| Version | 1.0 |
| Status | Project baseline |
| Primary data source | `dataset/netflix_titles.csv` |
| Domain | OTT platform / entertainment |

## 1. Project introduction

This project develops a descriptive data analysis and interactive dashboard using the Netflix Movies and TV Shows catalog dataset. The source contains title metadata such as content type, title, country, release year, Netflix addition date, rating, duration, categories, cast, and director.

The project will prepare the source data with Python and pandas, calculate documented summary measures, and present the results through a browser-based dashboard built with HTML, CSS, and JavaScript. The intended result is a clear way to explore catalog composition, metadata coverage, and changes over time.

The dataset describes catalog records only. It does not contain customer activity, views, watch time, subscriptions, costs, revenue, or title availability by region. The analysis therefore supports catalog review and exploration, but cannot measure popularity, audience demand, financial performance, or causal impact.

## 2. Project objectives

1. Establish a repeatable process for loading, profiling, cleaning, and transforming the supplied CSV.
2. Describe the balance of movies and TV shows and how titles are distributed across release years.
3. Distinguish title release year from the date Netflix added a title to the catalog.
4. Explore country, category, rating, and duration patterns using transparent counting rules.
5. Make missing values and relevant data quality limitations visible.
6. Present the analysis in an interactive, accessible, responsive web dashboard.
7. Document business definitions, functions, data connections, data flow, and findings so another analyst can reproduce the work.

## 3. Business requirements

| ID | Requirement | Acceptance measure |
|---|---|---|
| BR-01 | The project shall use the supplied `netflix_titles.csv` as its primary source. | Source path and expected schema are documented; source data is not modified. |
| BR-02 | The project shall provide a clear catalog summary by content type. | Movie and TV-show counts and shares are shown with a defined denominator. |
| BR-03 | The project shall provide separate views of title release years and catalog addition dates. | Dashboard labels clearly distinguish `release_year` from `date_added`. |
| BR-04 | The project shall support exploration of country and category coverage. | Rankings use documented treatment of comma-separated values and missing fields. |
| BR-05 | The project shall describe ratings and duration by content type. | Duration is reported in minutes for movies and seasons for TV shows; rating counts are labeled as catalog counts. |
| BR-06 | The project shall disclose source data completeness and quality issues. | Missing-value counts and duplicate ID checks are included in generated outputs or documentation. |
| BR-07 | Every reported insight shall be traceable to a metric, filter, field, and counting rule. | Reports describe the metric and caveat; figures are derived from the source data. |
| BR-08 | The solution shall not infer customer or financial performance from catalog metadata. | Dashboard and reports contain no unsupported claims about viewing, demand, popularity, revenue, or causation. |
| BR-09 | The project shall be refreshable when the source CSV is replaced with a compatible dataset. | A documented pipeline command regenerates clean outputs and dashboard data. |

## 4. Stakeholders

| Stakeholder | Interest / responsibility |
|---|---|
| Business sponsor / project owner | Sets the project purpose, reviews scope, and accepts the deliverables. |
| Content or catalog planner | Uses descriptive catalog coverage to support exploratory catalog review. |
| Data analyst | Profiles the data, defines measures, performs analysis, and documents limitations. |
| Python developer | Implements the pandas preprocessing, validation, and aggregation pipeline. |
| Frontend developer | Implements dashboard layout, interactions, data loading, and accessibility. |
| Dashboard viewer | Explores the published charts and interprets metrics using the provided definitions. |

For this project, roles may be fulfilled by the same person. Stakeholder roles identify the needs represented in the deliverables; they do not imply that Netflix has reviewed or approved this analysis.

## 5. Scope of the project

### In scope

- Inspect the CSV schema, row grain, missingness, duplicate identifiers, and parsing concerns.
- Preprocess the source with Python and pandas without changing the raw file.
- Derive addition year/month and type-specific duration values where parsing is valid.
- Calculate descriptive counts and distributions for content type, release year, addition year, country, category, rating, duration, and data completeness.
- Export dashboard-ready data in a documented format.
- Build a static interactive dashboard using HTML, CSS, and JavaScript.
- Provide requirements, functional requirements, function-level documentation, connectivity and flow documentation, and analysis/insights reports.
- Provide setup, execution, refresh, and interpretation guidance.

### Out of scope

- User-level analysis, segmentation, recommendations, or personalization.
- Views, watch time, completion, engagement, subscriptions, retention, or popularity analysis.
- Revenue, cost, licensing, profitability, or return-on-investment analysis.
- Regional availability or current catalog verification.
- Predictive, causal, or experimental analysis.
- A production API, database, authentication, or cloud deployment.

### Assumptions and constraints

- The supplied CSV is the authoritative input for this project snapshot.
- `show_id` is the title identifier. Duplicate checks are repeated when the source is refreshed.
- Empty source fields remain missing; the project does not invent or impute values.
- `country` and `listed_in` may contain multiple comma-separated values. A title can count once in each listed value, so breakdown totals are not additive.
- `release_year` describes the title release year. `date_added` describes catalog addition and may be missing.
- Movie duration and TV-show duration use different units and are analyzed separately.
- The dashboard is a static frontend that reads outputs produced by the local pandas pipeline.

## 6. Functional requirements

| ID | Requirement |
|---|---|
| FR-01 | Load the CSV from the documented dataset path and verify required columns. |
| FR-02 | Profile missing values and repeated `show_id` values before analysis. |
| FR-03 | Normalize surrounding whitespace and parse dates, years, and durations with invalid values retained as missing and surfaced in quality outputs. |
| FR-04 | Preserve movie runtime in minutes and TV-show length in seasons as separate numeric measures. |
| FR-05 | Generate summary data for content mix, release-year trend, addition-year trend, country, category, rating, duration, and data quality. |
| FR-06 | Count base catalog titles using unique `show_id`; document when breakdowns are multi-valued. |
| FR-07 | Export clean records, quality information, and dashboard data in the documented output locations. |
| FR-08 | Display summary measures and charts with clear titles, units, labels, and source notes. |
| FR-09 | Provide a content-type filter for applicable dashboard views. |
| FR-10 | Display readable loading and data-fetch error states and explain how to generate or load the dashboard data. |
| FR-11 | Provide reports that state the filters, definitions, source, and limitations behind reported findings. |

## 7. Non-functional requirements

| ID | Requirement |
|---|---|
| NFR-01 — Reproducibility | The documented pipeline shall regenerate outputs from the source using the specified Python dependencies. |
| NFR-02 — Data integrity | Raw input shall remain unchanged; transformations and exclusions shall be documented. |
| NFR-03 — Usability | Dashboard navigation, filter labels, units, empty states, and source notes shall be understandable without reading the source code. |
| NFR-04 — Accessibility | Use semantic HTML, keyboard-operable native controls, readable contrast, responsive sizing, and text labels that communicate chart meaning. |
| NFR-05 — Compatibility | The frontend shall use standard HTML, CSS, and JavaScript and work in current mainstream desktop browsers when served over HTTP. |
| NFR-06 — Maintainability | Preprocessing, analysis, export, and frontend rendering responsibilities shall remain separated and documented. |
| NFR-07 — Performance | The dashboard shall load pre-aggregated JSON rather than process the raw CSV in the browser. |
| NFR-08 — Privacy and security | The project shall not collect user data or require external credentials. The source file shall be treated as a local project asset. |
| NFR-09 — Interpretability | Charts and measures shall avoid misleading comparisons, particularly across duration units and overlapping categories. |
| NFR-10 — Portability | Project setup and execution shall be documented for a local Python environment without reliance on machine-specific absolute paths. |

## 8. Expected outcomes

- A documented, repeatable pandas pipeline that validates and prepares the provided catalog dataset.
- Clean title-level data and a data quality profile generated by the pipeline.
- Dashboard-ready aggregates and an interactive dashboard for catalog exploration.
- A set of reproducible descriptive insights about title mix, time trends, geography, categories, ratings, durations, and metadata completeness.
- Business, functional, technical, and data-flow documentation that explains definitions and connections.
- Clear communication of what the dataset can and cannot support, preventing catalog counts from being presented as audience or financial measures.

## 9. Acceptance criteria

The BRD is satisfied when the documented source and field definitions match the implementation; the pipeline produces the documented outputs; dashboard measures reconcile to the source under the stated counting rules; filtering and labels behave as described; and reports contain no unsupported performance or causal claims.
