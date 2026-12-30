"""Profile a CSV table: types, summary statistics, missing values, correlations."""
from __future__ import annotations

import csv
import math
from collections import Counter
from pathlib import Path


def load_csv(path: str | Path) -> tuple[list[str], list[dict]]:
    with open(path, newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        return list(reader.fieldnames or []), [dict(row) for row in reader]


def _to_float(value):
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    return number if math.isfinite(number) else None


def is_numeric(values) -> bool:
    non_empty = [v for v in values if v not in ("", None)]
    return bool(non_empty) and all(_to_float(v) is not None for v in non_empty)


def quantile(sorted_values: list[float], q: float) -> float:
    """Linear-interpolated quantile of an already sorted list."""
    if not sorted_values:
        return float("nan")
    position = (len(sorted_values) - 1) * q
    low, high = math.floor(position), math.ceil(position)
    if low == high:
        return sorted_values[low]
    return sorted_values[low] + (sorted_values[high] - sorted_values[low]) * (position - low)


def numeric_summary(values) -> dict | None:
    numbers = sorted(v for v in (_to_float(x) for x in values) if v is not None)
    n = len(numbers)
    if n == 0:
        return None
    mean = sum(numbers) / n
    std = math.sqrt(sum((x - mean) ** 2 for x in numbers) / n) if n > 1 else 0.0
    return {
        "count": n, "mean": mean, "std": std, "min": numbers[0],
        "q1": quantile(numbers, 0.25), "median": quantile(numbers, 0.5),
        "q3": quantile(numbers, 0.75), "max": numbers[-1],
    }


def categorical_summary(values, top: int = 5) -> dict:
    counts = Counter(str(v) for v in values if v not in ("", None))
    return {"unique": len(counts), "top": counts.most_common(top)}


def pearson(xs, ys) -> float | None:
    pairs = [(a, b) for a, b in zip(xs, ys) if a is not None and b is not None]
    n = len(pairs)
    if n < 2:
        return None
    mean_x = sum(a for a, _ in pairs) / n
    mean_y = sum(b for _, b in pairs) / n
    cov = sum((a - mean_x) * (b - mean_y) for a, b in pairs)
    var_x = sum((a - mean_x) ** 2 for a, _ in pairs)
    var_y = sum((b - mean_y) ** 2 for _, b in pairs)
    if var_x == 0 or var_y == 0:
        return None
    return cov / math.sqrt(var_x * var_y)


def profile(columns: list[str], rows: list[dict], top: int = 5) -> dict:
    """Build a profile dictionary for a table."""
    n_rows = len(rows)
    info: dict = {"n_rows": n_rows, "n_columns": len(columns), "columns": []}
    numeric_values: dict[str, list[float | None]] = {}
    for name in columns:
        values = [row.get(name, "") for row in rows]
        missing = sum(1 for v in values if v in ("", None))
        entry: dict = {
            "name": name,
            "missing": missing,
            "missing_pct": (missing / n_rows) if n_rows else 0.0,
        }
        if is_numeric(values):
            entry["type"] = "numeric"
            entry["stats"] = numeric_summary(values)
            entry["values"] = [v for v in (_to_float(x) for x in values) if v is not None]
            numeric_values[name] = [_to_float(v) for v in values]
        else:
            entry["type"] = "categorical"
            entry["stats"] = categorical_summary(values, top=top)
        info["columns"].append(entry)
    names = list(numeric_values)
    info["correlation_names"] = names
    info["correlations"] = [
        [pearson(numeric_values[a], numeric_values[b]) for b in names] for a in names
    ]
    return info


def insights(info: dict) -> list[str]:
    """Plain-language findings for a profile."""
    findings = []
    total_missing = sum(c["missing"] for c in info["columns"])
    if total_missing:
        worst = max(info["columns"], key=lambda c: c["missing_pct"])
        findings.append(
            f"{total_missing} empty cells in total. `{worst['name']}` has the most "
            f"({worst['missing_pct']:.0%} empty)."
        )
    else:
        findings.append("No missing values in any column.")

    names = info["correlation_names"]
    pairs = []
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            r = info["correlations"][i][j]
            if r is not None:
                pairs.append((abs(r), r, names[i], names[j]))
    if pairs:
        pairs.sort(reverse=True)
        _, r, first, second = pairs[0]
        direction = "positive" if r > 0 else "negative"
        findings.append(f"Strongest {direction} correlation: `{first}` and `{second}` (r = {r:.2f}).")

    numeric = [c for c in info["columns"] if c["type"] == "numeric" and c["stats"]]
    if numeric:
        widest = max(
            numeric,
            key=lambda c: (c["stats"]["max"] - c["stats"]["min"]) / (abs(c["stats"]["mean"]) + 1e-9),
        )
        findings.append(
            f"`{widest['name']}` has the widest relative spread "
            f"(min {widest['stats']['min']:.2f}, max {widest['stats']['max']:.2f})."
        )

    categorical = [c for c in info["columns"] if c["type"] == "categorical"]
    if categorical:
        topcat = max(categorical, key=lambda c: c["stats"]["unique"])
        findings.append(f"`{topcat['name']}` has the most categories ({topcat['stats']['unique']}).")
    return findings
