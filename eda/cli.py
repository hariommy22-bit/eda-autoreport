"""Command line interface: python -m eda data/sample.csv -o report.html."""
from __future__ import annotations

import argparse

from .report import write_report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="eda", description="Build a single-file HTML EDA report from a CSV file.")
    parser.add_argument("input", help="Path to the CSV file.")
    parser.add_argument("-o", "--output", default="report.html", help="Output HTML file (default: report.html).")
    parser.add_argument("--title", default="Exploratory data analysis", help="Report title.")
    parser.add_argument("--top", type=int, default=5, help="Number of top categories to show (default: 5).")
    args = parser.parse_args(argv)
    if args.top < 1:
        parser.error("--top must be 1 or more")
    try:
        output = write_report(args.input, args.output, title=args.title, top=args.top)
    except (OSError, ValueError) as exc:
        print(f"error: {exc}")
        return 2
    print(f"Report written to {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
