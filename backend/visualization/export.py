"""Prepare and export dashboard-ready analysis data as UTF-8 JSON."""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
import pandas as pd


def build_dashboard_tables(
    titles: pd.DataFrame,
    eda_tables: dict[str, pd.DataFrame],
    statistical_tables: dict[str, pd.DataFrame],
    quality: pd.DataFrame,
) -> dict[str, pd.DataFrame]:
    """Map analysis outputs to a stable, frontend-friendly set of tables.

    This creates data only; it does not move or serve the JSON to the frontend.
    Frontend integration is handled in its own project milestone.
    """
    ratings = eda_tables["rating_counts"].rename(columns={"rating_label": "rating"})
    numeric = statistical_tables["numeric_statistics"]
    duration_rows = []
    for measure, content_type, unit in (
        ("movie_runtime", "Movie", "minutes"),
        ("tv_seasons", "TV Show", "seasons"),
    ):
        row = numeric.loc[numeric["measure"].eq(measure)].iloc[0]
        duration_rows.append({
            "type": content_type,
            "records_with_duration": int(row["n"]),
            "median_duration_value": row["median"],
            "min_duration_value": row["min"],
            "max_duration_value": row["max"],
            "duration_unit": unit,
        })
    quality_view = quality[["field", "cleaned_missing_count"]].rename(
        columns={"cleaned_missing_count": "missing_count"}
    )
    return {
        "content_mix": eda_tables["content_mix"],
        "release_year": eda_tables["release_year_by_type"],
        "added_year": eda_tables["added_year_by_type"],
        "countries": eda_tables["country_counts"],
        "genres": eda_tables["genre_counts"],
        "ratings": ratings,
        "movie_runtime": titles.loc[titles["type"].eq("Movie"), ["show_id", "movie_minutes"]].dropna(),
        "tv_seasons": titles.loc[titles["type"].eq("TV Show"), ["show_id", "tv_seasons"]].dropna(),
        "duration_summary": pd.DataFrame(duration_rows),
        "data_quality": quality_view,
    }


def export_dashboard_data(
    tables: dict[str, pd.DataFrame],
    destination: Path,
    metadata: dict[str, object] | None = None,
) -> Path:
    """Write record arrays to ``destination/dashboard_data.json``.

    Args:
        tables: Named pandas DataFrames produced for dashboard consumption.
        destination: Directory where the JSON file will be written.
        metadata: Optional source notes added under the ``_meta`` key.

    Returns:
        Path to the generated JSON file.
    """
    destination = Path(destination)
    destination.mkdir(parents=True, exist_ok=True)
    payload = {
        name: json.loads(frame.to_json(orient="records", date_format="iso"))
        for name, frame in tables.items()
    }
    title_count = int(tables["content_mix"]["title_count"].sum()) if "content_mix" in tables else None
    payload["_meta"] = {
        "schema_version": "1.0",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "source": "dataset/netflix_titles.csv",
        "title_count": title_count,
        **(metadata or {}),
    }
    output = destination / "dashboard_data.json"
    output.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    return output
