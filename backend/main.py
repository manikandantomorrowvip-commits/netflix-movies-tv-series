"""Run preprocessing, analysis, visualizations, and dashboard-data export."""
from pathlib import Path
import shutil
import pandas as pd

from analysis.eda import build_eda_tables, load_cleaned_data, save_eda_tables
from analysis.statistical_analysis import build_statistical_tables, save_statistical_tables
from preprocessing.clean import save_preprocessed
from visualization.create_charts import create_all_charts
from visualization.export import build_dashboard_tables, export_dashboard_data


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SOURCE_PATH = PROJECT_ROOT / "dataset" / "netflix_titles.csv"
DATA_DIR = PROJECT_ROOT / "backend" / "data"
FRONTEND_ASSETS_DIR = PROJECT_ROOT / "frontend" / "assets"


def run_pipeline(source: Path = SOURCE_PATH) -> dict[str, object]:
    """Run all backend tasks and return paths to the generated outputs.

    The raw CSV is read only. Preprocessing retains every row and writes a
    separate cleaned dataset. EDA, statistics, charts, and dashboard JSON are
    generated from that cleaned dataset.

    Args:
        source: Optional path to a compatible Netflix titles CSV.

    Returns:
        A dictionary of the cleaned file, quality report, result directories,
        chart paths, and dashboard JSON path.
    """
    cleaned_path, quality_path = save_preprocessed(source, DATA_DIR)
    titles = load_cleaned_data(cleaned_path)

    eda_tables = build_eda_tables(titles)
    eda_paths = save_eda_tables(eda_tables, DATA_DIR / "eda")

    statistical_tables = build_statistical_tables(titles)
    statistics_paths = save_statistical_tables(statistical_tables, DATA_DIR / "statistics")

    chart_paths = create_all_charts(
        titles, PROJECT_ROOT / "backend" / "visualization" / "charts"
    )

    quality = pd.read_csv(quality_path, encoding="utf-8")
    dashboard_tables = build_dashboard_tables(titles, eda_tables, statistical_tables, quality)
    dashboard_path = export_dashboard_data(dashboard_tables, DATA_DIR)
    FRONTEND_ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    frontend_dashboard_path = FRONTEND_ASSETS_DIR / "dashboard_data.json"
    shutil.copyfile(dashboard_path, frontend_dashboard_path)

    return {
        "source": Path(source),
        "cleaned_dataset": cleaned_path,
        "data_quality": quality_path,
        "eda_tables": eda_paths,
        "statistical_tables": statistics_paths,
        "charts": chart_paths,
        "dashboard_data": dashboard_path,
        "frontend_dashboard_data": frontend_dashboard_path,
        "title_count": int(titles["show_id"].nunique()),
    }


def main() -> None:
    """Run the backend pipeline and print its main outputs."""
    outputs = run_pipeline()
    print(f"Backend pipeline completed for {outputs['title_count']:,} unique titles.")
    print(f"Cleaned dataset: {outputs['cleaned_dataset']}")
    print(f"Quality report: {outputs['data_quality']}")
    print(f"EDA tables: {DATA_DIR / 'eda'}")
    print(f"Statistical tables: {DATA_DIR / 'statistics'}")
    print(f"Charts: {PROJECT_ROOT / 'backend' / 'visualization' / 'charts'}")
    print(f"Dashboard JSON: {outputs['dashboard_data']}")
    print(f"Frontend data file: {outputs['frontend_dashboard_data']}")


if __name__ == "__main__":
    main()
