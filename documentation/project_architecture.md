# Project Architecture

## 1. Overview

The project is a local data analysis workflow with a static interactive dashboard. Python and pandas handle data loading, preprocessing, analysis, chart generation, and JSON export. The browser displays generated results; it does not process the raw CSV.

```mermaid
flowchart LR
    A[dataset/netflix_titles.csv] --> B[Python + pandas: load and profile]
    B --> C[Preprocessing: validate, clean, transform]
    C --> D[Cleaned dataset and quality report]
    C --> E[Analysis: metrics and trends]
    E --> F[Python visualizations]
    E --> G[JSON dashboard data]
    F --> H[reports/ and backend visualization outputs]
    G --> I[HTML + CSS + JavaScript + Chart.js]
    I --> J[Interactive local dashboard]
```

## 2. Component responsibilities

| Component | Responsibility | Main inputs | Main outputs |
|---|---|---|---|
| Dataset | Preserve the supplied source file as the analysis input. | `dataset/netflix_titles.csv` | Original title metadata |
| Backend preprocessing | Validate schema, profile quality, parse types/dates/durations, and apply documented transformations. | Source CSV | Cleaned title dataset and quality profile |
| Backend analysis | Calculate catalog counts, shares, trends, distributions, and grouped results. | Cleaned dataset | Analysis tables and chart-ready aggregates |
| Backend visualization/export | Generate required Python charts and serialize frontend data. | Analysis tables | Chart image files and JSON data |
| Frontend | Display KPIs, charts, filters, labels, and data caveats. | Generated JSON | Interactive dashboard view |
| Documentation/reports | Explain business definitions, technical behavior, results, and limitations. | Requirements and generated results | Markdown documents and reports |

## 3. Planned folder layout

```text
Netflix-Data-Analysis/
├── dataset/
│   └── netflix_titles.csv
├── backend/
│   ├── data/                 # cleaned and generated data outputs
│   ├── preprocessing/        # loading, quality checks, cleaning, transforms
│   ├── analysis/             # reusable analysis functions
│   ├── visualization/        # Python charts and JSON export
│   └── main.py               # pipeline entry point
├── frontend/
│   ├── index.html
│   ├── css/style.css
│   ├── js/script.js
│   ├── vendor/                # local Chart.js bundle and license
│   └── assets/               # exported dashboard data and visual assets
├── documentation/
├── reports/
├── tests/                    # automated output and handoff checks
├── requirements.txt
└── README.md
```

The shared project workspace acts as the `Netflix-Data-Analysis` root. Raw data remains separate from generated data. The cleaned dataset is stored under `backend/data/` and is never written over the source. `frontend/vendor/` contains the pinned Chart.js browser bundle and its license; `tests/` contains the Milestone 10 output and handoff checks.

## 4. Data connectivity pattern

The Python pipeline exports dashboard-ready JSON to `backend/data/dashboard_data.json` and copies it to `frontend/assets/dashboard_data.json`. JavaScript fetches the frontend copy over a local HTTP server. This project uses static JSON; no API server or database is required.

## 5. Analysis definitions

- Use distinct `show_id` values for base title counts after checking for duplicates.
- Treat `release_year` and `date_added` as separate time dimensions.
- Split comma-separated country, category, and director values for value-level counts. These counts overlap across values.
- Keep movie runtime in minutes and TV duration in seasons; never combine these measures.
- Retain missing data as missing and report it. Do not remove records without documenting the reason and effect.
- Interpret all findings as descriptive catalog metadata. The source does not provide engagement or financial measures.

## 6. Operational flow

1. Keep the source CSV at the documented path.
2. Run the Python pipeline from the project root.
3. Review the quality output and generated analysis results.
4. Start a local HTTP server from the project root and open the frontend page.
5. Refresh the dashboard by rerunning the pipeline after a compatible source update.

Exact commands, function contracts, output schemas, and troubleshooting steps are documented in `documentation/user_guide.md`, `documentation/backend_pipeline_guide.md`, and `documentation/data_connectivity.md`.
