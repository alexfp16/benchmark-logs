"""Draw speed/speed-64-vs-32.png from speed/results.csv. Usage: python chart.py   (needs matplotlib)"""
import csv
import pathlib

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = pathlib.Path(__file__).resolve().parents[1]
INK, INK2, BASE, GREY, BLUE = "#191919", "#666666", "#c2c2c2", "#b4bac2", "#257de0"
plt.rcParams["font.family"] = ["Segoe UI", "DejaVu Sans"]
rows = [r for r in csv.DictReader(open(ROOT / "speed" / "results.csv", encoding="utf-8")) if r["test"].startswith("short")]


def speeds(model, ram):
    out = []
    for run in ("1", "2"):
        g = [r for r in rows if (r["model"], r["ram_gb"], r["run"]) == (model, ram, run)]
        if g:
            out.append(round(sum(int(r["generated"]) - 1 for r in g) / sum(float(r["writing_s"]) for r in g), 1))
    return out


models = list(dict.fromkeys(r["model"] for r in rows))
fig, ax = plt.subplots(figsize=(14, 6.6), dpi=130)
fig.text(0.04, 0.94, "Writing speed with 64 GB and with Windows capped at 32 GB", size=19, weight="bold", color=INK)
fig.text(0.04, 0.895, "RTX 3060 12 GB, short answers, tokens per second. Bars are averages, dots are single runs.", size=12.5, color=INK2)
for i, m in enumerate(models):
    for ram, dy, colour, ink in (("64", -0.19, GREY, INK2), ("32", 0.19, BLUE, INK)):
        s = speeds(m, ram)
        mean = int(sum(round(v * 10) for v in s) / len(s) + 0.5) / 10  # round half up
        ax.barh(i + dy, mean, height=0.34, color=colour)
        ax.plot(s, [i + dy] * len(s), "o", color=INK, ms=4.5)
        ax.text(max(s) + 2.5, i + dy, f"{mean:.1f}  with {ram} GB", va="center", size=12, color=ink, weight="bold" if ram == "32" else "normal")
ax.set_yticks(range(len(models)), models, size=13, color=INK)
ax.invert_yaxis()
ax.set_xlim(0, 160)
ax.set_xticks([])
for s in ("top", "right", "bottom"):
    ax.spines[s].set_visible(False)
ax.spines["left"].set_color(BASE)
ax.tick_params(length=0)
fig.subplots_adjust(left=0.15, right=0.98, top=0.85, bottom=0.04)
fig.savefig(ROOT / "speed" / "speed-64-vs-32.png", facecolor="white")
