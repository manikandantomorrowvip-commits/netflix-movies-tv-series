"""Create the eight required static charts from the cleaned Netflix dataset."""
from __future__ import annotations

from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

COLORS = ["#E50914", "#F45B69", "#FF8A5B", "#FFB347", "#B56AF7", "#5E9BFF", "#4BC0A8", "#D7D7DC", "#8B8B95", "#64646E"]
BACKGROUND = "#101114"
PANEL = "#191A1F"
TEXT = "#F2F0ED"
MUTED = "#AAA9B0"
GRID = "#383940"


def load_cleaned_data(path: Path) -> pd.DataFrame:
    """Load the cleaned title data and ensure dates and plot values are usable."""
    path = Path(path)
    if not path.is_file():
        raise FileNotFoundError(f"Cleaned dataset not found: {path}. Run preprocessing first.")
    df = pd.read_csv(path, encoding="utf-8", low_memory=False)
    required = {"show_id", "type", "release_year", "date_added", "rating", "rating_source",
                "duration_recovered_from_rating", "movie_minutes", "tv_seasons", "country", "listed_in"}
    absent = sorted(required - set(df.columns))
    if absent:
        raise ValueError(f"Cleaned dataset is missing chart fields: {absent}")
    df["release_year"] = pd.to_numeric(df["release_year"], errors="coerce")
    df["date_added"] = pd.to_datetime(df["date_added"], errors="coerce")
    return df


def _style_axis(ax: plt.Axes) -> None:
    """Apply the project's dark dashboard palette to one Matplotlib axis."""
    ax.set_facecolor(PANEL)
    ax.tick_params(colors=MUTED, labelsize=9)
    ax.xaxis.label.set_color(MUTED)
    ax.yaxis.label.set_color(MUTED)
    ax.title.set_color(TEXT)
    ax.grid(axis="y", color=GRID, linewidth=.7, alpha=.75)
    for edge in ax.spines.values():
        edge.set_color(GRID)


def _finish(fig: plt.Figure, ax: plt.Axes, output: Path, title: str, subtitle: str) -> None:
    """Set common chart labels, styling, and output path."""
    fig.patch.set_facecolor(BACKGROUND)
    _style_axis(ax)
    ax.set_title(title, loc="left", fontsize=15, fontweight="bold", pad=26, color=TEXT)
    fig.text(.125, .91, subtitle, color=MUTED, fontsize=9)
    fig.tight_layout(rect=[0, 0, 1, .88])
    fig.savefig(output, dpi=180, bbox_inches="tight", facecolor=BACKGROUND)
    plt.close(fig)


def _explode_count(df: pd.DataFrame, column: str) -> pd.DataFrame:
    """Count unique title IDs for each value in a comma-separated column."""
    rows = df[["show_id", column]].dropna(subset=[column]).copy()
    rows[column] = rows[column].astype("string").str.split(",")
    rows = rows.explode(column)
    rows[column] = rows[column].astype("string").str.strip()
    rows = rows[rows[column].notna() & rows[column].ne("")]
    rows = rows.drop_duplicates(["show_id", column])
    return rows.groupby(column)["show_id"].nunique().sort_values(ascending=False).reset_index(name="title_count")


def chart_content_type(df: pd.DataFrame, output: Path) -> None:
    """Create a Movie vs TV Show title count bar chart."""
    counts = df.groupby("type")["show_id"].nunique().reindex(["Movie", "TV Show"])
    fig, ax = plt.subplots(figsize=(7.5, 4.6))
    bars = ax.bar(counts.index, counts.values, color=[COLORS[0], COLORS[2]], width=.58)
    ax.set_ylabel("Unique titles")
    ax.bar_label(bars, labels=[f"{int(v):,}" for v in counts.values], padding=5, color=TEXT, fontsize=11)
    ax.set_ylim(0, max(counts.values) * 1.16)
    _finish(fig, ax, output, "Movies vs TV Shows", "Catalog records by content type · unique show IDs")


def chart_country(df: pd.DataFrame, output: Path, top_n: int = 10) -> None:
    """Create a top-country title count bar chart."""
    counts = _explode_count(df, "country").head(top_n).sort_values("title_count")
    fig, ax = plt.subplots(figsize=(9, 6))
    bars = ax.barh(counts["country"], counts["title_count"], color=COLORS[0])
    ax.set_xlabel("Unique titles associated with country")
    ax.bar_label(bars, labels=[f"{int(v):,}" for v in counts.title_count], padding=4, color=TEXT, fontsize=9)
    ax.set_xlim(0, counts.title_count.max() * 1.2)
    _finish(fig, ax, output, "Top 10 Countries by Catalog Titles", "Country values can overlap when a title lists multiple countries")


def chart_release_year(df: pd.DataFrame, output: Path) -> None:
    """Create a line chart of catalog title counts by release year."""
    valid = df.dropna(subset=["release_year"])
    grouped = valid.groupby(valid["release_year"].astype(int))["show_id"].nunique()
    years = pd.Index(range(int(grouped.index.min()), int(grouped.index.max()) + 1), name="release_year")
    counts = grouped.reindex(years, fill_value=0)
    fig, ax = plt.subplots(figsize=(10, 4.8))
    ax.plot(counts.index, counts.values, color=COLORS[2], linewidth=2.2)
    ax.fill_between(counts.index, counts.values, color=COLORS[2], alpha=.12)
    peak_year = int(counts.idxmax())
    ax.scatter([peak_year], [counts.loc[peak_year]], color=COLORS[0], s=38, zorder=4)
    ax.annotate(f"Peak {peak_year}: {int(counts.loc[peak_year]):,}", (peak_year, counts.loc[peak_year]),
                xytext=(8, 10), textcoords="offset points", color=TEXT, fontsize=9)
    ax.set_xlabel("Release year")
    ax.set_ylabel("Unique titles")
    ax.set_xticks(list(range((int(counts.index.min()) // 10) * 10, int(counts.index.max()) + 1, 10)))
    _finish(fig, ax, output, "Catalog Titles by Release Year", "Release year is distinct from Netflix catalog addition year")


def _rating_counts(df: pd.DataFrame) -> pd.Series:
    """Build mutually exclusive rating slices, including source quality categories."""
    valid = df.loc[df["rating"].notna()].groupby("rating")["show_id"].nunique()
    source_missing = int(df["rating_source"].isna().sum())
    recovered = int(df["duration_recovered_from_rating"].fillna(False).astype(bool).sum())
    labels = valid.to_dict()
    if source_missing:
        labels["Missing in source"] = source_missing
    if recovered:
        labels["Runtime moved from rating"] = recovered
    return pd.Series(labels, dtype="int64").sort_values(ascending=False)


def chart_rating_pie(df: pd.DataFrame, output: Path) -> None:
    """Create a rating pie chart with top six labels and a combined remainder."""
    counts = _rating_counts(df)
    top = counts.head(6).copy()
    remainder = int(counts.iloc[6:].sum())
    if remainder:
        top.loc["Other labels and missing/corrected"] = remainder
    fig, ax = plt.subplots(figsize=(8.3, 5.4))
    wedges, _, _ = ax.pie(top.values, startangle=90, colors=COLORS[:len(top)],
                          autopct=lambda pct: f"{pct:.1f}%" if pct >= 4 else "",
                          textprops={"color": TEXT, "fontsize": 9},
                          wedgeprops={"linewidth": 1.2, "edgecolor": BACKGROUND})
    legend = ax.legend(wedges, [f"{name} · {count:,}" for name, count in top.items()],
                       title="Rating · title count", loc="center left", bbox_to_anchor=(1, .5),
                       frameon=False, labelcolor=TEXT, title_fontsize=9, fontsize=8)
    legend.get_title().set_color(TEXT)
    ax.set_title("Content Rating Distribution", loc="left", fontsize=15, fontweight="bold", pad=20, color=TEXT)
    fig.patch.set_facecolor(BACKGROUND)
    fig.text(.125, .91, "Top six rating labels; remaining labels, missing and corrected values are grouped", color=MUTED, fontsize=8.5)
    fig.tight_layout(rect=[0, 0, .82, .88])
    fig.savefig(output, dpi=180, bbox_inches="tight", facecolor=BACKGROUND)
    plt.close(fig)


def chart_top_genres(df: pd.DataFrame, output: Path, top_n: int = 10) -> None:
    """Create a top-category title count bar chart."""
    counts = _explode_count(df, "listed_in").head(top_n).sort_values("title_count")
    fig, ax = plt.subplots(figsize=(9, 6))
    bars = ax.barh(counts["listed_in"], counts["title_count"], color=COLORS[2])
    ax.set_xlabel("Unique titles assigned to category")
    ax.bar_label(bars, labels=[f"{int(v):,}" for v in counts.title_count], padding=4, color=TEXT, fontsize=9)
    ax.set_xlim(0, counts.title_count.max() * 1.2)
    _finish(fig, ax, output, "Top 10 Catalog Categories", "Category counts overlap because titles may have multiple listed categories")


def chart_movie_runtime(df: pd.DataFrame, output: Path) -> None:
    """Create a movie runtime histogram in minutes."""
    values = pd.to_numeric(df.loc[df["type"].eq("Movie"), "movie_minutes"], errors="coerce").dropna()
    fig, ax = plt.subplots(figsize=(9, 4.8))
    bins = np.arange(0, 331, 15)
    ax.hist(values, bins=bins, color=COLORS[0], edgecolor=BACKGROUND, linewidth=.8)
    ax.axvline(values.median(), color=COLORS[2], linewidth=2, linestyle="--", label=f"Median: {values.median():.0f} min")
    ax.set_xlabel("Movie runtime (minutes)")
    ax.set_ylabel("Number of titles")
    ax.legend(frameon=False, labelcolor=TEXT)
    _finish(fig, ax, output, "Movie Runtime Distribution", "Runtime values are analyzed only for Movies")


def chart_tv_seasons(df: pd.DataFrame, output: Path) -> None:
    """Create a TV-show count bar chart by season count."""
    values = pd.to_numeric(df.loc[df["type"].eq("TV Show"), "tv_seasons"], errors="coerce").dropna().astype(int)
    counts = values.value_counts().sort_index()
    fig, ax = plt.subplots(figsize=(9, 4.8))
    bars = ax.bar(counts.index.astype(str), counts.values, color=COLORS[4], width=.72)
    ax.set_xlabel("Number of seasons")
    ax.set_ylabel("Number of TV shows")
    ax.bar_label(bars, labels=[f"{int(v):,}" for v in counts.values], padding=3, color=TEXT, fontsize=8)
    ax.set_ylim(0, counts.max() * 1.18)
    _finish(fig, ax, output, "TV Shows by Season Count", "TV duration is measured in seasons, not episodes")


def chart_additions_area(df: pd.DataFrame, output: Path) -> None:
    """Create a stacked area chart of catalog additions by year and type."""
    valid = df.dropna(subset=["date_added"]).copy()
    valid["added_year"] = valid["date_added"].dt.year.astype(int)
    counts = valid.groupby(["added_year", "type"])["show_id"].nunique().unstack(fill_value=0)
    years = range(int(counts.index.min()), int(counts.index.max()) + 1)
    counts = counts.reindex(years, fill_value=0).reindex(columns=["Movie", "TV Show"], fill_value=0)
    fig, ax = plt.subplots(figsize=(10, 4.8))
    ax.stackplot(counts.index, counts["Movie"], counts["TV Show"], labels=["Movie", "TV Show"],
                 colors=[COLORS[0], COLORS[2]], alpha=.82)
    ax.set_xlabel("Year added to catalog")
    ax.set_ylabel("Titles added")
    ax.legend(loc="upper left", frameon=False, labelcolor=TEXT)
    _finish(fig, ax, output, "Titles Added to Catalog by Year", "Annual additions in this snapshot; removals are not available, so this is not net growth")


def create_all_charts(df: pd.DataFrame, output_dir: Path) -> list[Path]:
    """Generate the eight required charts and return their image paths."""
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    chart_functions = [
        ("movies_vs_tv_shows.png", chart_content_type),
        ("content_by_country.png", chart_country),
        ("content_by_release_year.png", chart_release_year),
        ("content_ratings_pie.png", chart_rating_pie),
        ("top_10_genres.png", chart_top_genres),
        ("movie_duration_histogram.png", chart_movie_runtime),
        ("tv_show_seasons.png", chart_tv_seasons),
        ("yearwise_content_additions_area.png", chart_additions_area),
    ]
    paths = []
    for filename, function in chart_functions:
        path = output_dir / filename
        function(df, path)
        paths.append(path)
    return paths


def main() -> None:
    """Create all required visualizations from the cleaned title dataset."""
    project_root = Path(__file__).resolve().parents[2]
    df = load_cleaned_data(project_root / "backend" / "data" / "cleaned_titles.csv")
    paths = create_all_charts(df, project_root / "backend" / "visualization" / "charts")
    print(f"Created {len(paths)} charts from {df['show_id'].nunique():,} unique titles:")
    for path in paths:
        print(f"- {path}")


if __name__ == "__main__":
    main()
