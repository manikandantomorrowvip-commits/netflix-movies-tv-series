"""Descriptive statistics for the cleaned Netflix title catalog."""
from __future__ import annotations

from pathlib import Path
import pandas as pd


def load_cleaned_data(path: Path) -> pd.DataFrame:
    """Load the cleaned CSV and parse its date field for statistical grouping."""
    path = Path(path)
    if not path.is_file():
        raise FileNotFoundError(f"Cleaned dataset not found: {path}. Run preprocessing first.")
    df = pd.read_csv(path, encoding="utf-8", low_memory=False)
    required = {"show_id", "type", "release_year", "date_added", "rating", "rating_source",
                "duration_recovered_from_rating", "movie_minutes", "tv_seasons", "country", "listed_in"}
    absent = sorted(required - set(df.columns))
    if absent:
        raise ValueError(f"Cleaned dataset is missing required columns: {absent}")
    df["date_added"] = pd.to_datetime(df["date_added"], errors="coerce")
    return df


def _describe_measure(values: pd.Series, measure: str, unit: str) -> dict[str, object]:
    """Calculate a compact numeric summary and flag, but retain, IQR outliers."""
    numeric = pd.to_numeric(values, errors="coerce").dropna()
    if numeric.empty:
        return {"measure": measure, "unit": unit, "n": 0, "missing": int(values.isna().sum())}
    q1 = float(numeric.quantile(.25))
    median = float(numeric.median())
    q3 = float(numeric.quantile(.75))
    iqr = q3 - q1
    lower = q1 - 1.5 * iqr
    upper = q3 + 1.5 * iqr
    modes = numeric.mode().tolist()
    return {
        "measure": measure,
        "unit": unit,
        "n": int(numeric.size),
        "missing": int(values.isna().sum()),
        "mean": round(float(numeric.mean()), 2),
        "median": median,
        "mode": ", ".join(str(value) for value in modes),
        "std_dev_sample": round(float(numeric.std(ddof=1)), 2) if numeric.size > 1 else 0.0,
        "q1": q1,
        "q3": q3,
        "iqr": iqr,
        "min": float(numeric.min()),
        "max": float(numeric.max()),
        "iqr_lower_fence": round(lower, 2),
        "iqr_upper_fence": round(upper, 2),
        "below_fence_count": int((numeric < lower).sum()),
        "above_fence_count": int((numeric > upper).sum()),
    }


def calculate_numeric_statistics(df: pd.DataFrame) -> pd.DataFrame:
    """Summarize release year, movie minutes, and TV seasons separately."""
    measures = [
        _describe_measure(df["release_year"], "release_year", "calendar year"),
        _describe_measure(df.loc[df["type"].eq("Movie"), "movie_minutes"], "movie_runtime", "minutes"),
        _describe_measure(df.loc[df["type"].eq("TV Show"), "tv_seasons"], "tv_seasons", "seasons"),
    ]
    return pd.DataFrame(measures)


def calculate_rating_shares(df: pd.DataFrame) -> pd.DataFrame:
    """Count each rating by type and calculate share of that type's catalog."""
    records = df[["show_id", "type", "rating"]].copy()
    records["rating_label"] = records["rating"].fillna("Missing after cleaning")
    counts = (records.groupby(["type", "rating_label"], as_index=False)
              .agg(title_count=("show_id", "nunique")))
    type_totals = df.groupby("type")["show_id"].nunique()
    counts["type_total"] = counts["type"].map(type_totals)
    counts["share_of_type_percent"] = (counts["title_count"] / counts["type_total"] * 100).round(2)
    if "rating_source" in df:
        missing_source = df[df["rating_source"].isna()].groupby("type")["show_id"].nunique()
        recovered = (df[df["duration_recovered_from_rating"].fillna(False).astype(bool)]
                     .groupby("type")["show_id"].nunique())
        extra = []
        for content_type in sorted(df["type"].dropna().unique()):
            for label, group in (("Missing in source", missing_source), ("Runtime moved from rating", recovered)):
                count = int(group.get(content_type, 0))
                if count:
                    extra.append({"type": content_type, "rating_label": label, "title_count": count,
                                  "type_total": int(type_totals[content_type]),
                                  "share_of_type_percent": round(count / int(type_totals[content_type]) * 100, 2)})
        counts = counts[counts["rating_label"].ne("Missing after cleaning")]
        if extra:
            counts = pd.concat([counts, pd.DataFrame(extra)], ignore_index=True)
    return counts.sort_values(["type", "title_count"], ascending=[True, False])


def calculate_annual_statistics(df: pd.DataFrame) -> pd.DataFrame:
    """Summarize observed annual title counts by time field and content type."""
    records = []
    for year_column, label in (("release_year", "release year"), ("date_added", "addition year")):
        frame = df[["show_id", "type", year_column]].dropna(subset=[year_column]).copy()
        if year_column == "date_added":
            frame["year"] = frame[year_column].dt.year.astype(int)
        else:
            frame["year"] = pd.to_numeric(frame[year_column], errors="coerce").astype("Int64")
        annual = frame.groupby(["type", "year"], as_index=False).agg(title_count=("show_id", "nunique"))
        for content_type, group in annual.groupby("type"):
            counts = group["title_count"]
            peak = group.loc[group["title_count"].idxmax()]
            records.append({
                "time_measure": label,
                "type": content_type,
                "observed_years": int(group["year"].nunique()),
                "first_year_with_records": int(group["year"].min()),
                "last_year_with_records": int(group["year"].max()),
                "mean_titles_per_observed_year": round(float(counts.mean()), 2),
                "median_titles_per_observed_year": float(counts.median()),
                "std_dev_titles_per_observed_year": round(float(counts.std(ddof=1)), 2) if len(counts) > 1 else 0.0,
                "peak_year": int(peak["year"]),
                "peak_year_title_count": int(peak["title_count"]),
            })
    return pd.DataFrame(records)


def calculate_dimension_concentration(df: pd.DataFrame, top_n: int = 10) -> pd.DataFrame:
    """Summarize leading country/category assignments with explicit denominators."""
    total_titles = df["show_id"].nunique()
    outputs = []
    for column, dimension in (("country", "country"), ("listed_in", "category")):
        records = df[["show_id", column]].dropna().copy()
        records[column] = records[column].astype("string").str.split(",")
        records = records.explode(column)
        records[column] = records[column].astype("string").str.strip()
        records = records[records[column].notna() & records[column].ne("")]
        records = records.drop_duplicates(["show_id", column])
        totals = (records.groupby(column)["show_id"].nunique()
                  .sort_values(ascending=False).head(top_n))
        assignments = int(records["show_id"].nunique())
        for value, count in totals.items():
            outputs.append({
                "dimension": dimension,
                "value": value,
                "title_count": int(count),
                "percent_of_all_titles": round(int(count) / total_titles * 100, 2),
                "percent_of_titles_with_dimension": round(int(count) / assignments * 100, 2),
                "denominator_titles_with_dimension": assignments,
            })
    return pd.DataFrame(outputs)


def build_statistical_tables(df: pd.DataFrame) -> dict[str, pd.DataFrame]:
    """Create the statistical summary tables for Milestone 5."""
    mix = df.groupby("type", as_index=False).agg(title_count=("show_id", "nunique"))
    mix["share_percent"] = (mix["title_count"] / df["show_id"].nunique() * 100).round(2)
    return {
        "numeric_statistics": calculate_numeric_statistics(df),
        "content_type_shares": mix,
        "rating_shares_by_type": calculate_rating_shares(df),
        "annual_statistics": calculate_annual_statistics(df),
        "top_dimension_concentration": calculate_dimension_concentration(df),
    }


def save_statistical_tables(tables: dict[str, pd.DataFrame], output_dir: Path) -> list[Path]:
    """Save statistical tables to separate UTF-8 CSV files."""
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    paths = []
    for name, table in tables.items():
        path = output_dir / f"{name}.csv"
        table.to_csv(path, index=False, encoding="utf-8")
        paths.append(path)
    return paths


def main() -> None:
    """Run descriptive statistical analysis and save its tables."""
    project_root = Path(__file__).resolve().parents[2]
    df = load_cleaned_data(project_root / "backend" / "data" / "cleaned_titles.csv")
    tables = build_statistical_tables(df)
    paths = save_statistical_tables(tables, project_root / "backend" / "data" / "statistics")
    print(f"Calculated descriptive statistics for {df['show_id'].nunique():,} unique titles.")
    print(f"Saved {len(paths)} statistical tables to: {project_root / 'backend' / 'data' / 'statistics'}")
    print("\nNumeric statistics:")
    print(tables["numeric_statistics"].to_string(index=False))
    print("\nAnnual peak counts:")
    print(tables["annual_statistics"][["time_measure", "type", "peak_year", "peak_year_title_count"]].to_string(index=False))


if __name__ == "__main__":
    main()
