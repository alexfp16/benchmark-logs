"""Draw whole-programs/checks-passed.png from whole-programs/results.csv. Usage: python chart.py   (needs matplotlib)"""
import csv
import pathlib

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = pathlib.Path(__file__).resolve().parents[1]
INK, INK2, TRACK, GREY, BLUE = "#191919", "#666666", "#eeeeec", "#aab1ba", "#257de0"
plt.rcParams["font.family"] = ["Segoe UI", "DejaVu Sans"]
rows = list(csv.DictReader(open(ROOT / "whole-programs" / "results.csv", encoding="utf-8")))
models = ["Glimmer IQ3_XXS", "Nano IQ2_S", "Nano Ultra"]

fig, axes = plt.subplots(1, 3, figsize=(14, 6), dpi=130, sharey=True)
fig.text(0.04, 0.93, "Checks passed on three whole programs, two runs each", size=19, weight="bold", color=INK)
fig.text(0.04, 0.88, "Grey is the first try, blue is what one retry added. A full bar means the program passed every check.", size=12.5, color=INK2)
for ax, m in zip(axes, models):
    first = [r for r in rows if r["model"] == m and r["try"] == "first"]
    retry = {(r["program"], r["run"]): r for r in rows if r["model"] == m and r["try"] == "retry"}
    for y, r in enumerate(first):
        n, a = int(r["checks_total"]), int(r["checks_passed"])
        b = int(retry[r["program"], r["run"]]["checks_passed"]) if (r["program"], r["run"]) in retry else a
        ax.barh(y, 1, height=0.56, color=TRACK)
        ax.barh(y, b / n, height=0.56, color=BLUE)
        ax.barh(y, a / n, height=0.56, color=GREY)
        ax.text(1.03, y, f"{a} → {b} of {n}" if b != a or a < n else f"{a} of {n}", va="center", size=11.5, color=INK, weight="bold" if b == n else "normal")
    ax.set_title(m, size=14, weight="bold", color=INK, loc="left", pad=10)
    ax.set_yticks(range(6), [f"Program {r['program']}, run {r['run']}" for r in first], size=12, color=INK)
    ax.set_xlim(0, 1.48)
    ax.set_xticks([])
    ax.tick_params(length=0)
    for s in ax.spines.values():
        s.set_visible(False)
axes[0].invert_yaxis()
fig.subplots_adjust(left=0.125, right=0.99, top=0.77, bottom=0.04, wspace=0.06)
fig.savefig(ROOT / "whole-programs" / "checks-passed.png", facecolor="white")
