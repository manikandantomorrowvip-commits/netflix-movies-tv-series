# Functional Requirements

1. `backend/main.py` runs the end-to-end pipeline from the repository root using the configured source path.
2. Input validation checks required columns and raises actionable errors.
3. Preprocessing retains raw values, strips surrounding whitespace, parses dates and years, and separates duration into numeric values and units.
4. Quality output reports missing counts and duplicate show IDs.
5. Analysis output contains content mix, release trends, addition trends, country/category counts, ratings, duration summaries, and quality counts.
6. JSON output is UTF-8 and uses record arrays with stable documented names.
7. The dashboard loads generated JSON from `frontend/assets/`, includes a type filter, and clearly shows labels and caveats.
8. The project does not require a database, external API, or runtime backend server.
9. Setup and run steps are documented in the root and component README files.
10. The backend pipeline shall write the same dashboard JSON to `backend/data/` and `frontend/assets/`.
11. The frontend shall load JSON over HTTP, validate required data arrays, and show loading, empty-result, and error states.
12. The dashboard shall display the JSON refresh timestamp when metadata is available.
13. Chart.js shall be served locally with the frontend so chart rendering does not depend on a runtime CDN request.
