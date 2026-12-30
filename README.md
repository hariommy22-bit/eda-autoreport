# eda-autoreport

![CI](https://github.com/hariommy22-bit/eda-autoreport/actions/workflows/ci.yml/badge.svg)

Turn any CSV file into one tidy HTML report: summary statistics, missing values,
inline charts, a correlation heatmap and plain-language findings. Pure Python,
no dependencies, works offline.

## Quickstart

Requires Python 3.10 or newer. Nothing to install.

```bash
python -m eda data/sample.csv -o report.html --title "Sales report"
```

Open `report.html` in any browser. The file is self-contained: styles and SVG
charts are inline, so you can email it or publish it as-is.

## What the report shows

- **Stat cards:** row count, column count, numeric and categorical columns, missing cells.
- **Key findings:** automatic notes about missing data, the strongest correlation and column spread.
- **Correlation heatmap:** Pearson correlation for every numeric column pair (blue = positive, red = negative).
- **Numeric columns:** histogram and a statistics table (mean, std, min, Q1, median, Q3, max).
- **Categorical columns:** top-value bar chart and a frequency table.

On the sample data (90 orders), the report finds 6 empty `satisfaction` cells and a
strong positive link between `unit_price` and `revenue` (r = 0.81).

## Use it as a library

```python
from eda import load_csv, profile, insights, build_report

columns, rows = load_csv("data/sample.csv")
info = profile(columns, rows, top=5)
print(insights(info))
open("report.html", "w", encoding="utf-8").write(build_report(info, title="My report"))
```

## Project layout

```
eda/
  profile.py   load CSV, infer types, statistics, correlations, insights
  charts.py    histogram, bar chart and heatmap as inline SVG
  report.py    HTML report builder
  cli.py       command line interface
data/          sample sales data (90 rows, with a few missing values)
tests/         unit tests
```

## License

MIT
