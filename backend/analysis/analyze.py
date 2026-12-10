"""Build dashboard-ready descriptive aggregates from cleaned title records."""
import pandas as pd


def _explode_counts(df: pd.DataFrame, column: str, type_filter: str | None = None) -> pd.DataFrame:
    """Count comma-separated values by title, optionally for one content type."""
    rows = df if type_filter is None else df[df["type"].eq(type_filter)]
    out = rows[["show_id", "type", column]].dropna().copy()
    out[column] = out[column].str.split(",")
    out = out.explode(column)
    out[column] = out[column].str.strip()
    out = out[out[column].ne("")]
    counts = out.groupby(["type", column], as_index=False).agg(title_count=("show_id", "nunique"))
    return counts.sort_values("title_count", ascending=False).groupby("type", group_keys=False).head(20)


def build_analysis(df: pd.DataFrame) -> dict[str, pd.DataFrame]:
    """Return consistently named tables for dashboard charts and KPI cards."""
    mix = df.groupby("type", as_index=False).agg(title_count=("show_id", "nunique"))
    mix["share_percent"] = (mix["title_count"] / df["show_id"].nunique() * 100).round(2)
    release = df.dropna(subset=["release_year"]).groupby(["release_year", "type"], as_index=False).agg(
        title_count=("show_id", "nunique")
    ).sort_values("release_year")
    added = df.dropna(subset=["date_added"]).groupby(["added_year", "type"], as_index=False).agg(
        title_count=("show_id", "nunique")
    ).sort_values("added_year")
    duration = df.groupby("type").agg(
        records_with_duration=("duration_value", "count"),
        median_duration_value=("duration_value", "median"),
        min_duration_value=("duration_value", "min"),
        max_duration_value=("duration_value", "max"),
    ).reset_index()
    duration["duration_unit"] = duration["type"].map({"Movie": "minutes", "TV Show": "seasons"})
    return {
        "content_mix": mix,
        "release_year": release,
        "added_year": added,
        "countries": _explode_counts(df, "country").head(20),
        "genres": _explode_counts(df, "listed_in").head(20),
        "ratings": df.groupby(["type", "rating"], dropna=False, as_index=False).agg(title_count=("show_id", "nunique")),
        "movie_runtime": df[df["type"].eq("Movie")].dropna(subset=["movie_minutes"])[["show_id", "movie_minutes"]].drop_duplicates(),
        "tv_seasons": df[df["type"].eq("TV Show")].dropna(subset=["tv_seasons"])[["show_id", "tv_seasons"]].drop_duplicates(),
        "duration_summary": duration,
        "data_quality": pd.DataFrame({"field": df.columns, "missing_count": [int(df[c].isna().sum()) for c in df.columns]}),
    }
