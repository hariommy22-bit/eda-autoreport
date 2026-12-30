"""Small inline SVG charts. No JavaScript and no dependencies."""
from __future__ import annotations


def _escape(text) -> str:
    return str(text).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def histogram_svg(values, width: int = 420, height: int = 170, bins: int = 12, color: str = "#4f46e5", title: str = "") -> str:
    numbers = [v for v in values if v is not None]
    if not numbers:
        return ""
    low, high = min(numbers), max(numbers)
    if high == low:
        high = low + 1.0
    counts = [0] * bins
    for value in numbers:
        index = min(bins - 1, int((value - low) / (high - low) * bins))
        counts[index] += 1
    peak = max(counts) or 1
    pad_l, pad_r, pad_t, pad_b = 6, 6, 14, 20
    plot_w = width - pad_l - pad_r
    plot_h = height - pad_t - pad_b
    bar_w = plot_w / bins
    parts = [f'<svg viewBox="0 0 {width} {height}" width="100%" role="img" aria-label="{_escape(title)}">']
    for i, count in enumerate(counts):
        bar_h = count / peak * plot_h
        x = pad_l + i * bar_w
        y = pad_t + plot_h - bar_h
        bin_center = low + (i + 0.5) * (high - low) / bins
        parts.append(
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{max(bar_w - 2, 1):.1f}" height="{bar_h:.1f}" '
            f'rx="2" fill="{color}"><title>{bin_center:.2f}: {count}</title></rect>'
        )
    parts.append(f'<text x="{pad_l}" y="{height - 5}" font-size="10" fill="#64748b">{low:.2f}</text>')
    parts.append(f'<text x="{width - pad_r}" y="{height - 5}" font-size="10" fill="#64748b" text-anchor="end">{high:.2f}</text>')
    parts.append("</svg>")
    return "".join(parts)


def bar_svg(labels, values, width: int = 420, height: int = 190, color: str = "#0ea5e9", title: str = "") -> str:
    if not values:
        return ""
    peak = max(values) or 1
    pad_l, pad_r, pad_t, pad_b = 8, 8, 16, 48
    plot_h = height - pad_t - pad_b
    slot = (width - pad_l - pad_r) / len(values)
    bar_w = max(slot * 0.62, 4)
    parts = [f'<svg viewBox="0 0 {width} {height}" width="100%" role="img" aria-label="{_escape(title)}">']
    for i, (label, value) in enumerate(zip(labels, values)):
        bar_h = value / peak * plot_h
        x = pad_l + i * slot + (slot - bar_w) / 2
        y = pad_t + plot_h - bar_h
        parts.append(
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{bar_w:.1f}" height="{bar_h:.1f}" rx="2" fill="{color}">'
            f'<title>{_escape(label)}: {value}</title></rect>'
        )
        short = _escape(label) if len(str(label)) <= 10 else _escape(str(label)[:9]) + "..."
        cx = x + bar_w / 2
        parts.append(
            f'<text x="{cx:.1f}" y="{height - 10}" font-size="10" text-anchor="end" fill="#64748b" '
            f'transform="rotate(-30 {cx:.1f} {height - 10})">{short}</text>'
        )
    parts.append("</svg>")
    return "".join(parts)


def heatmap_svg(names, matrix, cell: int = 36) -> str:
    n = len(names)
    if n == 0:
        return ""
    pad = 78
    size = pad + cell * n + 8
    parts = [f'<svg viewBox="0 0 {size} {size}" width="100%" style="max-width:{size}px" role="img" aria-label="Correlation heatmap">']
    for i, name in enumerate(names):
        parts.append(
            f'<text x="{pad - 6}" y="{pad + i * cell + cell * 0.66:.0f}" font-size="10" '
            f'text-anchor="end" fill="#334155">{_escape(name)}</text>'
        )
        cx = pad + i * cell + cell / 2
        parts.append(
            f'<text x="{cx:.0f}" y="{pad - 6}" font-size="10" text-anchor="start" fill="#334155" '
            f'transform="rotate(-40 {cx:.0f} {pad - 6})">{_escape(name)}</text>'
        )
    for i in range(n):
        for j in range(n):
            r = matrix[i][j]
            if r is None:
                fill, label = "#e2e8f0", "-"
            else:
                strength = min(abs(r), 1.0)
                rgb = "79, 70, 229" if r >= 0 else "225, 29, 72"
                fill = f"rgba({rgb}, {0.08 + 0.85 * strength:.2f})"
                label = f"{r:.2f}"
            x, y = pad + j * cell, pad + i * cell
            parts.append(f'<rect x="{x}" y="{y}" width="{cell - 2}" height="{cell - 2}" rx="3" fill="{fill}"><title>{_escape(names[i])} vs {_escape(names[j])}: {label}</title></rect>')
            parts.append(
                f'<text x="{x + (cell - 2) / 2:.0f}" y="{y + cell / 2 + 3:.0f}" font-size="9" '
                f'text-anchor="middle" fill="#0f172a">{label}</text>'
            )
    parts.append("</svg>")
    return "".join(parts)
