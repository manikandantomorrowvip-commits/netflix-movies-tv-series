"""Exploratory analysis functions for the cleaned Netflix catalog."""
from __future__ import annotations

from pathlib import Path
import pandas as pd


def load_cleaned_data(path: Path) -> pd.DataFrame:
    """Read the cleaned title CSV and check key columns needed for EDA."""
    path = Path(path)
    if not path.is_file():
        raise FileNotFoundError(f"Cleaned dataset not found: {path}. Run preprocessing first.")
    df = pd.read_csv(path, encoding="utf-8", low_memory=False)
    required = {"show_id", "type", "release_year", "date_added", "rating", "duration_value", "country", "listed_in", "director"}
    absent = sorted(required - set(df.columns))
    if absent:
        raise ValueError(f"Cleaned dataset is missing required EDA columns: {absent}")
    df["date_added"] = pd.to_datetime(df["date_added"], errors="coerce")
    if "added_year" not in df:
        df["added_year"] = df["date_added"].dt.year
    else:
        df["added_year"] = pd.to_numeric(df["added_year"], errors="coerce")
    return df


def summarize_content_mix(df: pd.DataFrame) -> pd.DataFrame:
    """Count unique title IDs and their share by content type."""
    total = df["show_id"].nunique()
    result = df.groupby("type", as_index=False).agg(title_count=("show_id", "nunique"))
    result["share_percent"] = (result["title_count"] / total * 100).round(2)
    return result.sort_values("title_count", ascending=False)


def count_by_year(df: pd.DataFrame, year_column: str) -> pd.DataFrame:
    """Count distinct titles by a year column and content type."""
    return (df.dropna(subset=[year_column])
            .groupby([year_column, "type"], as_index=False)
            .agg(title_count=("show_id", "nunique"))
            .sort_values([year_column, "type"]))


def explode_value_counts(df: pd.DataFrame, column: str) -> pd.DataFrame:
    """Count unique titles by each comma-separated value and content type."""
    records = df[["show_id", "type", column]].dropna(subset=[column]).copy()
    records[column] = records[column].astype("string").str.split(",")
    records = records.explode(column)
    records[column] = records[column].astype("string").str.strip()
    records = records[records[column].notna() & records[column].ne("")]
    records = records.drop_duplicates(["show_id", "type", column])
    return (records.groupby(["type", column], as_index=False)
            .agg(title_count=("show_id", "nunique"))
            .sort_values(["title_count", column], ascending=[False, True]))


def summarize_ratings(df: pd.DataFrame) -> pd.DataFrame:
    """Count ratings by type and keep source-missing and corrected values distinct."""
    records = df[["show_id", "type", "rating"]].copy()
    records["rating_label"] = records["rating"].fillna("Missing after cleaning")
    valid = (records.groupby(["type", "rating_label"], as_index=False)
             .agg(title_count=("show_id", "nunique")))
    if "rating_source" in df:
        source_missing = df[df["rating_source"].isna()].groupby("type")["show_id"].nunique()
        if "duration_recovered_from_rating" in df:
            recovered_rows = df[df["duration_recovered_from_rating"].fillna(False).astype(bool)]
        else:
            recovered_rows = df.iloc[0:0]
        recovered = recovered_rows.groupby("type")["show_id"].nunique()
        extra = []
        for content_type in sorted(df["type"].dropna().unique()):
            missing_count = int(source_missing.get(content_type, 0))
            recovered_count = int(recovered.get(content_type, 0))
            if missing_count:
                extra.append({"type": content_type, "rating_label": "Missing in source", "title_count": missing_count})
            if recovered_count:
                extra.append({"type": content_type, "rating_label": "Runtime moved from rating", "title_count": recovered_count})
        valid = valid[valid["rating_label"].ne("Missing after cleaning")]
        if extra:
            valid = pd.concat([valid, pd.DataFrame(extra)], ignore_index=True)
    return valid.sort_values(["type", "title_count"], ascending=[True, False])


def summarize_durations(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Return numeric duration summaries, movie runtime bands, and TV season counts."""
    summaries = []
    for content_type, column, unit in (
        ("Movie", "movie_minutes", "minutes"),
        ("TV Show", "tv_seasons", "seasons"),
    ):
        if column not in df:
            column = "duration_value"
        values = pd.to_numeric(df.loc[df["type"].eq(content_type), column], errors="coerce").dropna()
        summaries.append({
            "type": content_type,
            "unit": unit,
            "records": int(values.size),
            "minimum": float(values.min()) if not values.empty else None,
            "q1": float(values.quantile(.25)) if not values.empty else None,
            "median": float(values.median()) if not values.empty else None,
            "mean": round(float(values.mean()), 2) if not values.empty else None,
            "q3": float(values.quantile(.75)) if not values.empty else None,
            "maximum": float(values.max()) if not values.empty else None,
        })
    movie = pd.to_numeric(df.loc[df["type"].eq("Movie"), "movie_minutes"], errors="coerce").dropna()
    runtime_bins = pd.cut(movie, bins=[0, 60, 90, 120, 150, float("inf")],
                          labels=["Under 60 min", "60–89 min", "90–119 min", "120–149 min", "150+ min"],
                          right=False, include_lowest=True)
    movie_distribution = runtime_bins.value_counts(sort=False).rename_axis("runtime_band").reset_index(name="title_count")
    seasons = df.loc[df["type"].eq("TV Show"), "tv_seasons"]
    tv_distribution = (pd.to_numeric(seasons, errors="coerce").dropna().astype(int)
                       .value_counts().sort_index().rename_axis("season_count")
                       .reset_index(name="title_count"))
    return pd.DataFrame(summaries), movie_distribution, tv_distribution


def summarize_country_genre_variety(df: pd.DataFrame) -> pd.DataFrame:
    """Count distinct genres and associated titles for each country."""
    pairs = df[["show_id", "country", "listed_in"]].dropna(subset=["country", "listed_in"]).copy()
    pairs["country"] = pairs["country"].astype("string").str.split(",")
    pairs["listed_in"] = pairs["listed_in"].astype("string").str.split(",")
    pairs = pairs.explode("country").explode("listed_in")
    pairs["country"] = pairs["country"].astype("string").str.strip()
    pairs["listed_in"] = pairs["listed_in"].astype("string").str.strip()
    pairs = pairs.drop_duplicates(["show_id", "country", "listed_in"])
    return (pairs.groupby("country", as_index=False)
            .agg(genre_variety=("listed_in", "nunique"), title_count=("show_id", "nunique"))
            .sort_values(["genre_variety", "title_count", "country"], ascending=[False, False, True]))


def build_eda_tables(df: pd.DataFrame) -> dict[str, pd.DataFrame]:
    """Create all Milestone 4 EDA tables from cleaned title records."""
    release = count_by_year(df, "release_year")
    added = count_by_year(df, "added_year")
    country_counts = explode_value_counts(df, "country")
    genre_counts = explode_value_counts(df, "listed_in")
    director_counts = explode_value_counts(df, "director")
    def total_counts(table: pd.DataFrame, value_column: str) -> pd.DataFrame:
        return (table.groupby(value_column, as_index=False)
                .agg(title_count=("title_count", "sum"))
                .sort_values("title_count", ascending=False))
    duration_summary, movie_bands, tv_seasons = summarize_durations(df)
    return {
        "content_mix": summarize_content_mix(df),
        "release_year_by_type": release,
        "release_year_total": release.groupby("release_year", as_index=False).agg(title_count=("title_count", "sum")),
        "added_year_by_type": added,
        "added_year_total": added.groupby("added_year", as_index=False).agg(title_count=("title_count", "sum")),
        "added_month_by_type": (df.dropna(subset=["date_added"])
                                 .assign(added_month_num=lambda x: x["date_added"].dt.month)
                                 .groupby(["added_month_num", "type"], as_index=False)
                                 .agg(title_count=("show_id", "nunique"))
                                 .sort_values(["added_month_num", "type"])),
        "country_counts": country_counts,
        "country_counts_total": total_counts(country_counts, "country"),
        "genre_counts": genre_counts,
        "genre_counts_total": total_counts(genre_counts, "listed_in"),
        "director_counts": director_counts,
        "director_counts_total": total_counts(director_counts, "director"),
        "rating_counts": summarize_ratings(df),
        "duration_summary": duration_summary,
        "movie_runtime_bands": movie_bands,
        "tv_season_counts": tv_seasons,
        "country_genre_variety": summarize_country_genre_variety(df),
    }


def save_eda_tables(tables: dict[str, pd.DataFrame], output_dir: Path) -> list[Path]:
    """Save each EDA result table as UTF-8 CSV and return the created paths."""
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    paths = []
    for name, table in tables.items():
        path = output_dir / f"{name}.csv"
        table.to_csv(path, index=False, encoding="utf-8")
        paths.append(path)
    return paths


def main() -> None:
    """Run EDA against the cleaned dataset and save result tables."""
    project_root = Path(__file__).resolve().parents[2]
    df = load_cleaned_data(project_root / "backend" / "data" / "cleaned_titles.csv")
    tables = build_eda_tables(df)
    outputs = save_eda_tables(tables, project_root / "backend" / "data" / "eda")
    print(f"Analyzed {df['show_id'].nunique():,} unique titles from the cleaned dataset.")
    print(f"Saved {len(outputs)} EDA tables to: {project_root / 'backend' / 'data' / 'eda'}")
    for name in ("content_mix", "duration_summary"):
        print(f"\n{name.replace('_', ' ').title()}:")
        print(tables[name].to_string(index=False))


if __name__ == "__main__":
    main()
