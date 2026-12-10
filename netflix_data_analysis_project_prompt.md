# Netflix Movies and TV Shows: Data Analysis Project Prompt

Use this prompt to plan and build a portfolio-ready data analysis project from the provided Netflix titles dataset.

## Project brief

Act as a data analyst and dashboard developer. Create a data analysis project for the **web series and streaming content domain** using the Netflix Movies and TV Shows dataset (`netflix_titles.csv`). The goal is to understand the catalog's composition, content trends, geographic reach, ratings, genres, and differences between movies and TV shows. Present descriptive findings about the dataset; do not make unsupported claims about Netflix's customers, viewing behavior, revenue, popularity, or business performance because those measures are not present in this file.

## Dataset context

The supplied CSV contains 8,807 records and these fields:

`show_id`, `type`, `title`, `director`, `cast`, `country`, `date_added`, `release_year`, `rating`, `duration`, `listed_in`, and `description`.

Initial inspection found 6,131 movies and 2,676 TV shows. Missing values are concentrated in `director` (2,634), `country` (831), and `cast` (825); `date_added` (10), `rating` (4), and `duration` (3) also contain missing entries. Recheck these figures against the exact input file during implementation. Preserve missingness meaningfully; do not silently treat missing fields as zero or invent values. The file contains text fields and comma-separated multi-value fields. Parse them with CSV-aware tooling and document any normalization assumptions.

## Business requirements document

Create `documentation/business_requirements.md` covering:

- Business context, intended users, project objective, scope, assumptions, constraints, and success criteria.
- The decisions this analysis can support, such as catalog planning, content mix review, and exploration of country, genre, and release-year coverage.
- A clear limitation: this catalog snapshot does not include views, watch time, users, costs, licensing status, or revenue, so it cannot establish audience demand, profitability, or causal effects.
- Definitions for every KPI, including numerator, denominator, treatment of missing values, and filters.

## Business problems and analysis questions

Create `documentation/business_questions.md`. Prioritize questions that the available columns can answer. Include at least:

1. How many catalog titles are movies versus TV shows, and what share does each represent?
2. How has the number of titles by release year changed over time, split by type?
3. How does the number of titles added to the catalog vary by year/month, and how does this differ from release-year trends?
4. Which countries have the most titles, and how does the country mix vary by type? Explain how multi-country records are counted.
5. Which listed genres/categories occur most often, overall and by type?
6. What is the distribution of movie runtimes and TV show season counts?
7. How do content ratings vary by type, and which records have missing or unrecognized ratings?
8. Which fields have the most missing data, and how does missingness affect interpretation?
9. What are the main data quality issues, duplicate risks, and date parsing concerns?

For each question record its business relevance, required fields, proposed metric/chart, and caveats. Separate answerable questions from future questions that require additional data (for example, views, watch-time, user cohorts, or revenue).

## Python analysis milestones

Create `documentation/milestones.md` with sequential milestones, deliverables, and completion checks:

1. **Scope and data inventory** — confirm source path, file encoding, shape, schema, data dictionary, and analysis questions.
2. **Data quality assessment** — profile missing values, duplicates, invalid dates, inconsistent categories, and multi-value columns; document decisions.
3. **Preprocessing pipeline** — implement repeatable pandas transformations, validation, and clean outputs.
4. **Exploratory analysis** — compute documented metrics and build a traceable analysis dataset for the dashboard.
5. **Dashboard implementation** — create the HTML/CSS/JavaScript dashboard, filters, charts, accessible labels, and responsive layout.
6. **Documentation and report** — complete function, connectivity, flow, and insights documents with limitations and source notes.
7. **Review and handoff** — provide run instructions, folder map, known limitations, and a final project summary.

Use realistic milestones and dependencies. Do not fabricate dates or claim work is complete until the deliverables exist.

## Required project structure

```text
netflix-content-analysis/
├── backend/
│   ├── data/                 # input reference or documented input location; avoid duplicate raw copies unless needed
│   ├── processed/            # generated clean data and aggregates
│   ├── src/                  # pandas profiling, cleaning, transformation, and export functions
│   └── README.md             # setup and pipeline run instructions
├── frontend/
│   ├── index.html
│   ├── css/
│   ├── js/
│   └── README.md             # dashboard run instructions and data contract
├── documentation/
│   ├── business_requirements.md
│   ├── business_questions.md
│   ├── milestones.md
│   ├── function_reference.md
│   ├── data_connectivity.md
│   ├── data_flow.md
│   └── visualization_insights_report.md
├── requirements.txt
└── README.md
```

Adjust the folder layout only when necessary and explain the change. Keep raw inputs read-only and avoid committing sensitive or unnecessary copies.

## Backend: Python and pandas

Build a reproducible pipeline that:

- Loads the CSV with explicit encoding/error handling and reports the input path and row count.
- Validates expected columns and types; handles `date_added`, `release_year`, `duration`, and whitespace consistently.
- Profiles missing values and duplicates before transforming data.
- Parses movie durations (minutes) and TV show durations (seasons) into appropriate separate numeric fields; do not combine unlike units.
- Splits `country`, `listed_in`, and optionally `cast` into analysis-friendly records while retaining a stable title key and documenting how multi-value counts are interpreted.
- Produces clean, dashboard-ready CSV/JSON aggregates with a documented schema.
- Keeps transformations modular, with clear function names, inputs, outputs, and error behavior.
- Makes processing repeatable and avoids overwriting the raw source.

## Frontend: HTML, CSS, and JavaScript

Create an accessible, responsive dashboard that reads only the generated backend outputs. Include suitable summary cards, charts, filters, definitions, and visible data freshness/source notes. Suggested views include catalog mix, release-year trends, additions over time, top countries, genre/category counts, movie runtime, TV season counts, ratings, and data completeness. Select chart forms that match the questions; ensure axes, units, titles, empty states, and filter behavior are clear. Do not imply any popularity or performance measure.

Document whether the frontend loads static JSON/CSV directly or uses a local API. Do not invent a backend API: the requested backend is a pandas preprocessing pipeline unless an API is explicitly added and documented.

## Technical documentation

Create these documents:

- `function_reference.md`: each processing and frontend data function, purpose, parameters, return values, side effects, validation, and example usage.
- `data_connectivity.md`: source CSV location/configuration, backend processing outputs, frontend loading mechanism, schemas, refresh steps, and troubleshooting.
- `data_flow.md`: a clear step-by-step flow from raw CSV through validation, cleaning, aggregation/export, dashboard filtering/rendering, and report conclusions. Include a Mermaid diagram if helpful.

## Visualization insights report

Create `documentation/visualization_insights_report.md` after computing the figures. For every finding, provide the metric, scope/filter, relevant time period, interpretation, and caveat. Include the principal charts and practical implications for catalog review. Cite the dataset as the source. Clearly label descriptive observations as such and do not present correlations or counts as causal explanations. Never invent results; if a calculation cannot be reproduced, omit it or label it as pending.

## Definition of done

- The requirements, business questions, milestone plan, function reference, connectivity guide, data-flow documentation, and visualization report are present.
- The pandas pipeline can be run from documented instructions and emits outputs matching the documented schema.
- The dashboard uses those outputs, explains metrics, and presents no unsupported business claims.
- Missing values, multi-value fields, date handling, and duration units are documented.
- The root README explains setup, execution order, output files, and limitations.

Work in the milestones' order. At each stage, summarize what was produced and any unresolved assumption before continuing to the next stage. Ask one concise clarification only if a decision materially blocks implementation; otherwise use a stated, conservative assumption and proceed.
