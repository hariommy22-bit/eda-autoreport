import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from eda.charts import bar_svg, heatmap_svg, histogram_svg
from eda.cli import main
from eda.profile import insights, is_numeric, load_csv, numeric_summary, pearson, profile, quantile
from eda.report import build_report, write_report

TABLE = {
    "columns": ["name", "score", "age", "group"],
    "rows": [
        {"name": "a", "score": "1", "age": "20", "group": "x"},
        {"name": "b", "score": "2", "age": "25", "group": "x"},
        {"name": "c", "score": "3", "age": "30", "group": "y"},
        {"name": "d", "score": "4", "age": "35", "group": "y"},
        {"name": "e", "score": "", "age": "40", "group": ""},
    ],
}


class ProfileTest(unittest.TestCase):
    def test_is_numeric(self):
        self.assertTrue(is_numeric(["1", "2.5", ""]))
        self.assertFalse(is_numeric(["a", "b"]))
        self.assertFalse(is_numeric(["", ""]))

    def test_quantile(self):
        self.assertEqual(quantile([1, 2, 3, 4], 0.5), 2.5)
        self.assertEqual(quantile([10], 0.25), 10)

    def test_numeric_summary(self):
        stats = numeric_summary(["1", "2", "3", "4"])
        self.assertAlmostEqual(stats["mean"], 2.5)
        self.assertEqual(stats["min"], 1.0)
        self.assertEqual(stats["max"], 4.0)
        self.assertAlmostEqual(stats["median"], 2.5)

    def test_pearson(self):
        self.assertAlmostEqual(pearson([1, 2, 3], [2, 4, 6]), 1.0)
        self.assertAlmostEqual(pearson([1, 2, 3], [6, 4, 2]), -1.0)
        self.assertIsNone(pearson([1, 1, 1], [1, 2, 3]))

    def test_profile_and_insights(self):
        info = profile(TABLE["columns"], TABLE["rows"])
        by_name = {c["name"]: c for c in info["columns"]}
        self.assertEqual(by_name["score"]["type"], "numeric")
        self.assertEqual(by_name["group"]["type"], "categorical")
        self.assertEqual(by_name["score"]["missing"], 1)
        self.assertEqual(by_name["group"]["stats"]["top"], [("x", 2), ("y", 2)])
        findings = insights(info)
        self.assertTrue(any("empty cells" in item for item in findings))
        self.assertTrue(any("correlation" in item for item in findings))


class ReportTest(unittest.TestCase):
    def test_build_report_contains_charts_and_columns(self):
        info = profile(TABLE["columns"], TABLE["rows"])
        html_text = build_report(info, title="Demo title")
        self.assertIn("<title>Demo title</title>", html_text)
        self.assertIn("<svg", html_text)
        self.assertIn("score", html_text)
        self.assertIn("Key findings", html_text)

    def test_chart_helpers(self):
        self.assertIn("<svg", histogram_svg([1, 2, 2, 3, 5]))
        self.assertIn("<svg", bar_svg(["a", "b"], [1, 3]))
        self.assertIn("<svg", heatmap_svg(["a", "b"], [[1.0, -0.5], [-0.5, 1.0]]))
        self.assertEqual(histogram_svg([]), "")

    def test_write_report_cli(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            source = tmp / "data.csv"
            source.write_text("name,score,group\na,1,x\nb,2,y\nc,3,y\n", encoding="utf-8")
            output = tmp / "out" / "report.html"
            self.assertEqual(main([str(source), "-o", str(output), "--title", "My data"]), 0)
            self.assertTrue(output.exists())
            text = output.read_text(encoding="utf-8")
            self.assertIn("My data", text)
            self.assertLess(write_report(source, tmp / "second.html").name, "z")

    def test_missing_input(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(main([str(Path(tmp) / "nope.csv"), "-o", str(Path(tmp) / "r.html")]), 2)


if __name__ == "__main__":
    unittest.main()
