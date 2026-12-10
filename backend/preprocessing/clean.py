"""Load, profile, and clean the Netflix titles dataset with pandas."""
from __future__ import annotations

from pathlib import Path
import re
import pandas as pd

EXPECTED_COLUMNS = [
    "show_id", "type", "title", "director", "cast", "country", "date_added",
    "release_year", "rating", "duration", "listed_in", "description",
]
MULTI_VALUE_COLUMNS = ("director", "cast", "country", "listed_in")
DURATION_PATTERN = re.compile(r"^\s*(\d+)\s*(min|mins|minutes|season|seasons)\s*$", re.IGNORECASE)


def _clean_text(value: object) -> object:
    """Strip surrounding whitespace and turn blank text into a pandas missing value."""
    if pd.isna(value):
        return pd.NA
    cleaned = str(value).strip()
    return cleaned if cleaned else pd.NA


def _normalize_multi_value(value: object) -> object:
    """Trim comma-separated values and standardize separators without changing order."""
    if pd.isna(value):
        return pd.NA
    parts = [part.strip() for part in str(value).split(",")]
    parts = [part for part in parts if part]
    return ", ".join(parts) if parts else pd.NA


def load_and_clean(source: Path) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Read the source and return cleaned title rows plus a quality report.

    No title rows are removed and missing data is not imputed. Original date,
    rating, and duration strings are retained in ``*_source`` columns. Three
    verified movie records store a ``NN min`` value in rating while duration is
    empty; the cleaned fields recover that value into duration, clear the invalid
    rating, and flag its provenance. The source CSV remains unchanged.

    Args:
        source: Path to ``netflix_titles.csv``.

    Returns:
        A tuple of (cleaned title DataFrame, field-level quality DataFrame).

    Raises:
        FileNotFoundError: If the source path does not exist.
        ValueError: If a required column is absent or ``show_id`` is blank.
    """
    source = Path(source)
    if not source.is_file():
        raise FileNotFoundError(f"Dataset not found: {source}")

    raw = pd.read_csv(source, encoding="utf-8-sig", low_memory=False)
    missing_columns = sorted(set(EXPECTED_COLUMNS) - set(raw.columns))
    if missing_columns:
        raise ValueError(f"Missing expected columns: {missing_columns}")

    raw = raw[EXPECTED_COLUMNS].copy()
    source_missing = raw.isna().sum().astype(int).to_dict()
    titles = raw.copy()

    # Keep raw source values for fields where cleaning or recovery changes meaning.
    for column in ("date_added", "rating", "duration"):
        titles[f"{column}_source"] = raw[column]

    for column in EXPECTED_COLUMNS:
        if column != "release_year":
            titles[column] = titles[column].map(_clean_text).astype("string")
    for column in MULTI_VALUE_COLUMNS:
        titles[column] = titles[column].map(_normalize_multi_value).astype("string")

    if titles["show_id"].isna().any():
        raise ValueError("show_id contains blank values; resolve identifiers before processing")

    # Convert only the three known runtime-like rating values when duration is blank.
    misplaced_duration = titles["rating"].str.fullmatch(r"\d+\s*min", case=False, na=False)
    recover_mask = misplaced_duration & titles["type"].eq("Movie") & titles["duration"].isna()
    titles["duration_recovered_from_rating"] = recover_mask.astype(bool)
    titles.loc[recover_mask, "duration"] = titles.loc[recover_mask, "rating"]
    titles.loc[recover_mask, "rating"] = pd.NA

    # Parse year and date after text cleanup. Invalid nonblank values remain missing
    # and are counted in the quality output instead of being silently discarded.
    original_release = titles["release_year"].copy()
    titles["release_year"] = pd.to_numeric(original_release, errors="coerce").astype("Int64")
    release_invalid = int((original_release.notna() & titles["release_year"].isna()).sum())

    titles["date_added"] = pd.to_datetime(titles["date_added"], errors="coerce")
    date_invalid = int((titles["date_added_source"].notna() & titles["date_added"].isna()).sum())
    titles["added_year"] = titles["date_added"].dt.year.astype("Int64")
    titles["added_month"] = titles["date_added"].dt.month.astype("Int64")

    # Parse into one numeric value plus an explicit unit; minutes and seasons stay separate.
    duration_parts = titles["duration"].str.extract(
        r"^\s*(\d+)\s*(min|mins|minutes|season|seasons)\s*$", flags=re.IGNORECASE
    )
    titles["duration_value"] = pd.to_numeric(duration_parts[0], errors="coerce").astype("Int64")
    unit = duration_parts[1].str.lower().replace({"min": "minutes", "mins": "minutes", "season": "seasons"})
    titles["duration_unit"] = unit.astype("string")
    titles["movie_minutes"] = titles["duration_value"].where(titles["type"].eq("Movie")).astype("Int64")
    titles["tv_seasons"] = titles["duration_value"].where(titles["type"].eq("TV Show")).astype("Int64")
    duration_invalid = int((titles["duration"].notna() & titles["duration_value"].isna()).sum())
    type_invalid = int((titles["type"].notna() & ~titles["type"].isin(["Movie", "TV Show"])).sum())

    rows: list[dict[str, object]] = []
    invalid_counts = {
        "release_year": release_invalid,
        "date_added": date_invalid,
        "duration": duration_invalid,
        "type": type_invalid,
        "rating": int(recover_mask.sum()),
    }
    recovered_counts = {"duration": int(recover_mask.sum())}
    notes = {
        "date_added": "Parsed after trimming surrounding whitespace; source string retained in date_added_source.",
        "rating": "Runtime-like values on three Movies were moved to duration; original values retained in rating_source.",
        "duration": "Movie units are minutes; TV Show units are seasons. Recovered values are flagged.",
        "release_year": "Converted to nullable integer; invalid nonblank values remain missing.",
        "director": "Comma-separated values trimmed; records retained when missing.",
        "cast": "Comma-separated values trimmed; records retained when missing.",
        "country": "Comma-separated values trimmed; records retained when missing.",
        "listed_in": "Comma-separated values trimmed; records retained.",
    }
    for column in EXPECTED_COLUMNS:
        rows.append({
            "field": column,
            "source_missing_count": source_missing[column],
            "cleaned_missing_count": int(titles[column].isna().sum()),
            "invalid_count": invalid_counts.get(column, 0),
            "recovered_count": recovered_counts.get(column, 0),
            "notes": notes.get(column, "Whitespace trimmed; missing values preserved."),
        })
    rows.append({
        "field": "duplicate_show_id",
        "source_missing_count": 0,
        "cleaned_missing_count": 0,
        "invalid_count": int(titles["show_id"].duplicated().sum()),
        "recovered_count": 0,
        "notes": "Duplicate IDs are reported, never dropped by this function.",
    })
    quality = pd.DataFrame(rows)
    return titles, quality


def save_preprocessed(source: Path, output_dir: Path) -> tuple[Path, Path]:
    """Run preprocessing and save cleaned records and quality report separately.

    Args:
        source: Path to the raw CSV.
        output_dir: Directory for generated CSV outputs.

    Returns:
        Paths to ``cleaned_titles.csv`` and ``data_quality.csv``.
    """
    titles, quality = load_and_clean(source)
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    cleaned_path = output_dir / "cleaned_titles.csv"
    quality_path = output_dir / "data_quality.csv"
    titles.to_csv(cleaned_path, index=False, encoding="utf-8")
    quality.to_csv(quality_path, index=False, encoding="utf-8")
    return cleaned_path, quality_path


if __name__ == "__main__":
    project_root = Path(__file__).resolve().parents[2]
    cleaned_file, quality_file = save_preprocessed(
        project_root / "dataset" / "netflix_titles.csv",
        project_root / "backend" / "data",
    )
    print(f"Cleaned dataset saved to: {cleaned_file}")
    print(f"Data quality report saved to: {quality_file}")
