#!/usr/bin/env python
"""Plot cold execution times from euler_notebook_timings.csv.

Reads euler_notebook_timings.csv (produced by tools/time_notebooks.py) and writes
euler_execution_times.png at the repo root: headline totals, the per-notebook time
distribution against the 1 s performance bar, and the cumulative-time curve.
"""
import csv
import re
import pathlib

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = pathlib.Path(__file__).resolve().parent.parent
CSV_PATH = ROOT / "euler_notebook_timings.csv"
OUT = ROOT / "euler_execution_times.png"
BAR = 1.0  # performance bar in seconds

rows = list(csv.DictReader(CSV_PATH.open()))


def prob_num(p):
    m = re.search(r"problem (\d+)\.ipynb$", p)
    return int(m.group(1)) if m else 10**9


rows.sort(key=lambda r: prob_num(r["path"]))
times = np.array([float(r["seconds"]) for r in rows])
n = len(rows)
total = times.sum()
over = int((times > BAR).sum())
failing = sum(1 for r in rows if r["status"] != "ok")

# palette (dataviz reference, light mode)
SURFACE, INK, INK2, MUTED, GRID = "#fcfcfb", "#0b0b0b", "#52514e", "#898781", "#e1e0d9"
BLUE, BLUE_FILL, GOOD, SERIOUS, CRIT = "#2a78d6", "#9ec5f4", "#0ca30c", "#ec835a", "#d03b3b"

plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Helvetica Neue", "Helvetica", "Arial", "DejaVu Sans"],
    "figure.facecolor": SURFACE, "axes.facecolor": SURFACE,
    "text.color": INK, "axes.labelcolor": INK2, "axes.edgecolor": GRID,
    "xtick.color": MUTED, "ytick.color": MUTED,
    "axes.spines.top": False, "axes.spines.right": False,
})

fig = plt.figure(figsize=(13, 8.4), dpi=150)
gs = fig.add_gridspec(2, 2, height_ratios=[0.9, 1.35], hspace=0.42, wspace=0.22,
                      left=0.075, right=0.965, top=0.86, bottom=0.09)

fig.text(0.075, 0.955, "Project Euler notebooks: cold execution time",
         fontsize=20, fontweight="bold", color=INK)
fig.text(0.075, 0.915,
         f"{n} notebooks, each run from a fresh kernel top-to-bottom, sequentially",
         fontsize=12, color=INK2)

ax_stats = fig.add_subplot(gs[0, :]); ax_stats.axis("off")
def tile(x, big, small, color=INK):
    ax_stats.text(x, 0.62, big, fontsize=30, fontweight="bold", color=color,
                  transform=ax_stats.transAxes, ha="left", va="center")
    ax_stats.text(x, 0.18, small, fontsize=11.5, color=INK2,
                  transform=ax_stats.transAxes, ha="left", va="center")
over_color = GOOD if over == 0 else CRIT
tile(0.00, f"{total/60:.1f} min", f"total execution time  ({total:.0f} s)", BLUE)
tile(0.27, f"{n}", f"notebooks  ({failing} failing)", GOOD if failing == 0 else CRIT)
tile(0.53, f"{np.median(times):.2f} s", "median per notebook", INK)
tile(0.78, f"{times.max():.2f} s", f"slowest  ({over} over the {BAR:.0f} s bar)", over_color)

# histogram
ax_h = fig.add_subplot(gs[1, 0])
top = max(BAR + 0.25, times.max() + 0.25)
bins = np.arange(0, top + 0.05, 0.05)
ax_h.hist(times, bins=bins, color=BLUE_FILL, edgecolor=BLUE, linewidth=1.0)
ymax = ax_h.get_ylim()[1]
ax_h.axvline(BAR, color=SERIOUS, linewidth=2, linestyle=(0, (4, 3)))
ax_h.text(BAR - 0.05, ymax * 0.93, f"{BAR:.0f} s bar", color=SERIOUS,
          ha="right", va="top", fontsize=10.5, fontweight="bold")
ax_h.axvline(np.median(times), color=INK, linewidth=1.4)
ax_h.text(np.median(times) + 0.02, ymax * 0.78, f"median {np.median(times):.2f}s",
          color=INK, va="top", fontsize=10)
ax_h.set_xlim(0, top)
ax_h.set_xlabel("execution time per notebook (s)")
ax_h.set_ylabel("number of notebooks")
ax_h.set_title("Distribution of per-notebook times", fontsize=13,
               fontweight="bold", color=INK, loc="left", pad=8)
ax_h.grid(axis="y", color=GRID, linewidth=0.8); ax_h.set_axisbelow(True)

# cumulative
ax_c = fig.add_subplot(gs[1, 1])
cum = np.cumsum(times) / 60.0
idx = np.arange(1, n + 1)
ax_c.plot(idx, cum, color=BLUE, linewidth=2)
ax_c.fill_between(idx, 0, cum, color=BLUE_FILL, alpha=0.35)
ax_c.scatter([n], [cum[-1]], color=BLUE, s=45, zorder=5)
ax_c.annotate(f"{total/60:.1f} min", xy=(n, cum[-1]), xytext=(-10, -6),
              textcoords="offset points", ha="right", va="top",
              fontsize=12, fontweight="bold", color=BLUE)
ax_c.set_xlim(0, n * 1.02); ax_c.set_ylim(0, cum[-1] * 1.08)
ax_c.set_xlabel("notebooks executed (in problem-number order)")
ax_c.set_ylabel("cumulative time (min)")
ax_c.set_title("Cumulative execution time", fontsize=13,
               fontweight="bold", color=INK, loc="left", pad=8)
ax_c.grid(color=GRID, linewidth=0.8); ax_c.set_axisbelow(True)

fig.savefig(OUT, dpi=150, facecolor=SURFACE)
print(f"wrote {OUT.name}: total {total:.1f}s ({total/60:.2f} min), "
      f"n={n}, slowest {times.max():.2f}s, {over} over {BAR:.0f}s, {failing} failing")
