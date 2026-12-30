"""Build a self-contained HTML exploratory data analysis report."""
from __future__ import annotations

import html
from pathlib import Path

from .charts import bar_svg, heatmap_svg, histogram_svg
from .profile import insights, load_csv, profile

_CSS = """
* { box-sizing: border-box; }
body { margin: 0; font-family: -apple-system, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
       background: #f8fafc; color: #0f172a; line-height: 1.5; }
main { max-width: 980px; margin: 0 auto; padding: 32px 20px 64px; }
header h1 { margin: 0 0 4px; font-size: 28px; }
header p { margin: 0; color: #64748b; }
.cards { display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 12px; margin: 24px 0; }
.card { background: #fff; border: 1px solid #e2e8f0; border-radius: 12px; padding: 14px 16px; }
.card .value { font-size: 24px; font-weight: 700; }
.card .label { font-size: 12px; color: #64748b; text-transform: uppercase; letter-spacing: .04em; }
section { background: #fff; border: 1px solid #e2e8f0; border-radius: 12px; padding: 18px 20px; margin: 16px 0; }
section h2 { margin: 0 0 10px; font-size: 18px; }
section h3 { margin: 0 0 2px; font-size: 15px; }
.meta { color: #64748b; font-size: 13px; margin: 0 0 10px; }
.badge { display: inline-block; padding: 1px 8px; border-radius: 999px; font-size: 12px; font-weight: 600; margin-left: 6px; }
.badge.numeric { background: #e0e7ff; color: #3730a3; }
.badge.categorical { background: #e0f2fe; color: #075985; }
ul.insights { margin: 0; padding-left: 18px; }
table { border-collapse: collapse; width: 100%; font-size: 13px; margin-top: 8px; }
th, td { text-align: left; padding: 6px 8px; border-bottom: 1px solid #e2e8f0; }
th { color: #475569; font-weight: 600; }
.grid { display: grid; grid-template-columns: 1fr 1fr; gap: 14px; align-items: start; }
@media (max-width: 700px) { .grid { grid-template-columns: 1fr; } }
footer { color: #64748b; font-size: 12px; text-align: center; margin-top: 24px; }
"""


def _fmt(value: float) -> str:
    return f"{value:,.2f}"


def _column_section(column: dict) -> str:
    name = html.escape(column["name"])
    kind = column["type"]
    meta = f"{column['missing']} missing ({column['missing_pct']:.1%})"
    if kind == "numeric":
        stats = column["stats"]
        table = "<table><tr><th>mean</th><th>std</th><th>min</th><th>Q1</th><th>median</th><th>Q3</th><th>max</th></tr>"
        table += "<tr>" + "".join(f"<td>{_fmt(stats[key])}</td>" for key in ("mean", "std", "min", "q1", "median", "q3", "max")) + "</tr></table>"
        chart = histogram_svg(column["values"], title=f"Histogram of {column['name']}")
        return (
            f'<section><h3>{name}<span class="badge numeric">numeric</span></h3>'
            f'<p class="meta">{meta}</p><div class="grid"><div>{chart}</div><div>{table}</div></div></section>'
        )
    stats = column["stats"]
    top = stats["top"]
    labels = [label for label, _ in top]
    values = [count for _, count in top]
    chart = bar_svg(labels, values, title=f"Top values of {column['name']}")
    rows = "".join(f"<tr><td>{html.escape(label)}</td><td>{count}</td><td>{count / max(sum(values), 1):.1%}</td></tr>" for label, count in top)
    table = f"<table><tr><th>value</th><th>count</th><th>share</th></tr>{rows}</table>"
    return (
        f'<section><h3>{name}<span class="badge categorical">categorical</span></h3>'
        f'<p class="meta">{meta} &middot; {stats["unique"]} unique values</p>'
        f'<div class="grid"><div>{chart}</div><div>{table}</div></div></section>'
    )


def build_report(info: dict, title: str = "Exploratory data analysis") -> str:
    """Turn a profile dictionary into a complete HTML document."""
    columns = info["columns"]
    numeric = [c for c in columns if c["type"] == "numeric"]
    categorical = [c for c in columns if c["type"] == "categorical"]
    missing_cells = sum(c["missing"] for c in columns)
    cards = [
        (f"{info['n_rows']:,}", "rows"),
        (f"{info['n_columns']}", "columns"),
        (f"{len(numeric)}", "numeric"),
        (f"{len(categorical)}", "categorical"),
        (f"{missing_cells:,}", "missing cells"),
    ]
    cards_html = "".join(f'<div class="card"><div class="value">{value}</div><div class="label">{label}</div></div>' for value, label in cards)
    findings = insights(info)
    insights_html = "".join(f"<li>{html.escape(item).replace('`', '')}</li>" for item in findings)

    heatmap = heatmap_svg(info["correlation_names"], info["correlations"])
    heatmap_section = ""
    if heatmap:
        heatmap_section = (
            '<section><h2>Correlation heatmap</h2>'
            '<p class="meta">Positive values are blue, negative values are red. Strong colours mean a stronger linear link.</p>'
            f"{heatmap}</section>"
        )

    sections = "".join(_column_section(column) for column in columns)
    return (
        "<!DOCTYPE html>\n<html lang=\"en\">\n<head>\n<meta charset=\"utf-8\">\n"
        "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">\n"
        f"<title>{html.escape(title)}</title>\n<style>{_CSS}</style>\n</head>\n<body>\n<main>\n"
        f"<header><h1>{html.escape(title)}</h1><p>Automatic exploratory data analysis report</p></header>\n"
        f'<div class="cards">{cards_html}</div>\n'
        f'<section><h2>Key findings</h2><ul class="insights">{insights_html}</ul></section>\n'
        f"{heatmap_section}\n{sections}\n"
        "<footer>Generated by eda-autoreport</footer>\n</main>\n</body>\n</html>\n"
    )


def write_report(csv_path: str | Path, output_path: str | Path, title: str = "Exploratory data analysis", top: int = 5) -> Path:
    """Read a CSV file and write the HTML report. Returns the output path."""
    columns, rows = load_csv(csv_path)
    if not rows:
        raise ValueError(f"{csv_path} has no data rows")
    info = profile(columns, rows, top=top)
    html_text = build_report(info, title=title)
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(html_text, encoding="utf-8")
    return output
