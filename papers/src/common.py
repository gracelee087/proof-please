"""Helpers for the data.py scripts of the made-up studies. Every number they produce is invented for the game Proof, Please!

Use in a data.py:
    import sys; from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    from common import *
"""
import json
from math import sqrt
from pathlib import Path

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

DARK, ACCENT = "#333333", "#1f4e79"
SHADES = ["#1f4e79", "#5b84b1", "#a9c1dc", "#d9d9d9", "#8c8c8c", "#c0504d"]
plt.rcParams.update({"font.family": "serif", "font.size": 9, "axes.spines.top": False, "axes.spines.right": False,
                     "savefig.dpi": 200, "figure.dpi": 100})


def wilson(k, n, z=1.96):
    """Per cent with a 95% interval (Wilson score method): (per cent, low, high)."""
    p, d = k / n, 1 + z * z / n
    c, h = (p + z * z / (2 * n)) / d, z * sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return 100 * k / n, 100 * max(0.0, c - h), 100 * min(1.0, c + h)


def pct(k, n, digits=1):
    m, lo, hi = wilson(k, n)
    return f"{m:.{digits}f} ({lo:.{digits}f} to {hi:.{digits}f})"


def mean_ci(values, z=1.96):
    """Mean with a 95% interval from the normal approximation: (mean, low, high)."""
    v = np.asarray(values, dtype=float)
    m, se = v.mean(), v.std(ddof=1) / sqrt(len(v))
    return m, m - z * se, m + z * se


def diff_ci(a, b, z=1.96):
    """Difference of two means (a minus b) with a 95% interval: (difference, low, high)."""
    a, b = np.asarray(a, dtype=float), np.asarray(b, dtype=float)
    d = a.mean() - b.mean()
    se = sqrt(a.var(ddof=1) / len(a) + b.var(ddof=1) / len(b))
    return d, d - z * se, d + z * se


def table(caption, header, rows, note="", small=False, widths=None):
    t = {"caption": caption, "header": [str(h) for h in header], "rows": [[str(c) for c in r] for r in rows], "note": note}
    if small:
        t["small"] = True
    if widths:
        t["widths"] = widths
    return t


def save_tables(folder, tables):
    Path(folder, "tables.json").write_text(json.dumps(tables, indent=1, ensure_ascii=False), encoding="utf-8", newline="\n")


def save_figure(fig, folder, name):
    fig.tight_layout()
    fig.savefig(Path(folder, name))
    plt.close(fig)
