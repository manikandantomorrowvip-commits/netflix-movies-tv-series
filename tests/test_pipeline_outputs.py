"""Milestone 10 checks for source-to-output reconciliation and frontend handoff."""
from __future__ import annotations

from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import hashlib
import json
import shutil
import struct
import subprocess
import threading
import unittest
from urllib.request import urlopen

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "dataset" / "netflix_titles.csv"
CLEANED = ROOT / "backend" / "data" / "cleaned_titles.csv"
QUALITY = ROOT / "backend" / "data" / "data_quality.csv"
BACKEND_JSON = ROOT / "backend" / "data" / "dashboard_data.json"
FRONTEND_JSON = ROOT / "frontend" / "assets" / "dashboard_data.json"


class QuietHandler(SimpleHTTPRequestHandler):
    """Keep the local HTTP handoff test output concise."""

    def log_message(self, _format: str, *_args: object) -> None:
        pass


class PipelineOutputTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.source = pd.read_csv(SOURCE, encoding="utf-8-sig", low_memory=False)
        cls.cleaned = pd.read_csv(CLEANED, encoding="utf-8", low_memory=False)
        cls.quality = pd.read_csv(QUALITY, encoding="utf-8")
        cls.dashboard = json.loads(BACKEND_JSON.read_text(encoding="utf-8"))
        cls.eda_dir = ROOT / "backend" / "data" / "eda"
        cls.statistics_dir = ROOT / "backend" / "data" / "statistics"

    def test_cleaned_output_retains_all_source_titles(self) -> None:
        self.assertEqual(len(self.source), 8807)
        self.assertEqual(len(self.cleaned), len(self.source))
        self.assertEqual(self.cleaned.show_id.nunique(), len(self.source))
        self.assertEqual(set(self.cleaned.show_id), set(self.source.show_id))
        self.assertEqual(int(self.cleaned.duration_recovered_from_rating.sum()), 3)
        self.assertEqual(int(self.cleaned.movie_minutes.notna().sum()), 6131)
        self.assertEqual(int(self.cleaned.tv_seasons.notna().sum()), 2676)

    def test_quality_report_records_missing_and_recovered_values(self) -> None:
        rows = self.quality.set_index("field")
        self.assertEqual(int(rows.loc["director", "source_missing_count"]), 2634)
        self.assertEqual(int(rows.loc["date_added", "source_missing_count"]), 10)
        self.assertEqual(int(rows.loc["date_added", "invalid_count"]), 0)
        self.assertEqual(int(rows.loc["rating", "source_missing_count"]), 4)
        self.assertEqual(int(rows.loc["rating", "invalid_count"]), 3)
        self.assertEqual(int(rows.loc["duration", "source_missing_count"]), 3)
        self.assertEqual(int(rows.loc["duration", "recovered_count"]), 3)
        self.assertEqual(int(rows.loc["duration", "cleaned_missing_count"]), 0)
        self.assertEqual(int(rows.loc["duplicate_show_id", "invalid_count"]), 0)

    def test_eda_and_statistical_outputs_reconcile(self) -> None:
        mix = pd.read_csv(self.eda_dir / "content_mix.csv")
        self.assertEqual(dict(zip(mix.type, mix.title_count)), {"Movie": 6131, "TV Show": 2676})
        countries = pd.read_csv(self.eda_dir / "country_counts_total.csv").set_index("country")
        genres = pd.read_csv(self.eda_dir / "genre_counts_total.csv").set_index("listed_in")
        self.assertEqual(int(countries.loc["United States", "title_count"]), 3690)
        self.assertEqual(int(genres.loc["International Movies", "title_count"]), 2752)
        releases = pd.read_csv(self.eda_dir / "release_year_total.csv")
        peak_release = releases.loc[releases.title_count.idxmax()]
        self.assertEqual((int(peak_release.release_year), int(peak_release.title_count)), (2018, 1147))
        additions = pd.read_csv(self.eda_dir / "added_year_total.csv")
        peak_addition = additions.loc[additions.title_count.idxmax()]
        self.assertEqual((int(peak_addition.added_year), int(peak_addition.title_count)), (2019, 2016))
        numeric = pd.read_csv(self.statistics_dir / "numeric_statistics.csv").set_index("measure")
        self.assertEqual(float(numeric.loc["movie_runtime", "median"]), 98.0)
        self.assertEqual(float(numeric.loc["tv_seasons", "median"]), 1.0)

    def test_chart_outputs_are_valid_png_files(self) -> None:
        chart_dir = ROOT / "backend" / "visualization" / "charts"
        charts = sorted(chart_dir.glob("*.png"))
        self.assertEqual(len(charts), 8)
        for chart in charts:
            content = chart.read_bytes()
            self.assertTrue(content.startswith(b"\x89PNG\r\n\x1a\n"), chart.name)
            width, height = struct.unpack(">II", content[16:24])
            self.assertGreater(width, 300, chart.name)
            self.assertGreater(height, 200, chart.name)

    def test_dashboard_json_schema_and_copies(self) -> None:
        self.assertEqual(BACKEND_JSON.read_bytes(), FRONTEND_JSON.read_bytes())
        expected = {"content_mix", "release_year", "added_year", "countries", "genres", "ratings",
                    "movie_runtime", "tv_seasons", "duration_summary", "data_quality"}
        self.assertTrue(expected.issubset(self.dashboard))
        self.assertEqual(int(self.dashboard["_meta"]["title_count"]), 8807)
        self.assertEqual(sum(row["title_count"] for row in self.dashboard["content_mix"]), 8807)
        self.assertEqual(len(self.dashboard["movie_runtime"]), 6131)
        self.assertEqual(len(self.dashboard["tv_seasons"]), 2676)

    def test_dashboard_json_is_served_from_frontend_path(self) -> None:
        handler = partial(QuietHandler, directory=str(ROOT))
        server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            url = f"http://127.0.0.1:{server.server_port}/frontend/assets/dashboard_data.json"
            with urlopen(url, timeout=5) as response:
                self.assertEqual(response.status, 200)
                served = json.loads(response.read().decode("utf-8"))
            self.assertEqual(served["_meta"]["title_count"], 8807)
        finally:
            server.shutdown()
            server.server_close()
            thread.join(timeout=3)

    def test_frontend_files_have_expected_hooks_and_syntax(self) -> None:
        html = (ROOT / "frontend" / "index.html").read_text(encoding="utf-8")
        script = ROOT / "frontend" / "js" / "script.js"
        js = script.read_text(encoding="utf-8")
        css = (ROOT / "frontend" / "css" / "style.css").read_text(encoding="utf-8")
        self.assertIn("vendor/chart.umd.min.js", html)
        self.assertTrue((ROOT / "frontend" / "vendor" / "chart.umd.min.js").is_file())
        self.assertIn("assets/dashboard_data.json", js)
        self.assertIn("REQUIRED_ARRAYS", js)
        self.assertIn("@media(max-width:850px)", css)
        self.assertIn("@media(max-width:520px)", css)
        node = shutil.which("node")
        self.assertIsNotNone(node, "Node.js is required for the frontend syntax check")
        result = subprocess.run([node, "--check", str(script)], capture_output=True, text=True, check=False)
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_raw_source_hash_matches_original_copy(self) -> None:
        original_copy = Path(r"C:\Users\manikandan.m\Downloads\archive (11)\netflix_titles.csv")
        if original_copy.exists():
            def digest(path: Path) -> str:
                value = hashlib.sha256()
                with path.open("rb") as file:
                    for chunk in iter(lambda: file.read(1024 * 1024), b""):
                        value.update(chunk)
                return value.hexdigest()
            self.assertEqual(digest(SOURCE), digest(original_copy))


if __name__ == "__main__":
    unittest.main()
