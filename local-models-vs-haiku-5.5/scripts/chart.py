"""Draw telemetry/hard-8.png from the CSV files in this folder: the eight hard tasks per local model against GPU power.

Usage: python chart.py     (needs matplotlib)
"""
import csv, os
from datetime import datetime, timedelta

import matplotlib
matplotlib.use("Agg")
import matplotlib.dates as md
import matplotlib.pyplot as plt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INK, INK2, GRID, BASE, BLUE = "#191919", "#666666", "#e7e7e7", "#c2c2c2", "#257de0"
SHADE = {0: "#dc3c3d", 1: "#f08a5d", 2: "#fbb315", 3: "#0aac23"}
plt.rcParams["font.family"] = ["Segoe UI", "Segoe UI Symbol", "DejaVu Sans"]


def ts(s):
    return datetime.strptime(s, "%Y-%m-%d %H:%M:%S")


def read(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return list(csv.DictReader(f))


order = ["NemoChonk Ultra", "Muse Glimmer 1.5 30B", "Qwen4 35B-A3B"]
tasks = [r for r in read("plantbench/hard-8.csv") if r["model"] in order]
tel = [r for r in read("telemetry/telemetry-2026-12-25.csv") if "2026-12-25 08:26:00" <= r["time"] < "2026-12-25 11:01:00"]
inside = [r for r in tel if any(ts(t["started"]) <= ts(r["time"]) <= ts(t["finished"]) for t in tasks)]
print(f"telemetry rows during tasks: {len(inside)} | model in VRAM: {100 * sum(float(r['model_server_vram_mb']) > 2500 for r in inside) / len(inside):.1f}%")

fig, (a0, a1, a2) = plt.subplots(3, 1, figsize=(16, 8.2), dpi=130, sharex=True, gridspec_kw={"height_ratios": [1.1, 2, 1.5], "hspace": 0.32})
fig.patch.set_facecolor("white")
fig.text(0.05, 0.955, "Plantbench hard 8 on an RTX 3060: three local models against the PC's own telemetry", size=19, weight="bold", color=INK)
fig.text(0.05, 0.918, "25 December 2026, local time. Telemetry was logged about once a second by a separate Raspberry Pi.", size=12.5, color=INK2)
gap = timedelta(seconds=14)
for t in tasks:
    a, b, n = ts(t["started"]), ts(t["finished"]), int(t["bugs_fixed"])
    a0.barh(0, b - a - gap, left=a, height=0.62, color=SHADE[n])
    a0.text(a + (b - a) / 2, 0, f"{n}✓" if t["result"] == "solved" else str(n), ha="center", va="center", size=11, weight="bold", color="white" if n in (0, 3) else INK)
for m in order:
    g = [t for t in tasks if t["model"] == m]
    a, b = ts(g[0]["started"]), ts(g[-1]["finished"])
    a0.plot([a, b], [0.62, 0.62], color=BASE, lw=1)
    a0.text(a + (b - a) / 2, 0.7, f"{m}: {sum(int(t['bugs_fixed']) for t in g)} of 24 bugs, {sum(t['result'] == 'solved' for t in g)} solved", ha="center", va="bottom", size=10.5, color=INK2)
a0.set_ylim(-0.4, 1.15)
a0.set_yticks([])
a0.set_title("Bugs fixed per task, out of 3 (✓ = task solved)", loc="left", size=12.5, color=INK, pad=10)
x = [ts(r["time"]) for r in tel]
a1.plot(x, [float(r["gpu_power_w"] or "nan") for r in tel], color=BLUE, lw=0.7)
a1.axhline(170, color=INK2, lw=1.5, dashes=(6, 4))
a1.text(x[-1], 173, "power limit 170 W", ha="right", va="bottom", size=10.5, color=INK2)
a1.set_ylim(0, 200); a1.set_yticks([0, 50, 100, 150])
a1.set_title("GPU power (watts)", loc="left", size=12.5, color=INK)
a2.plot(x, [float(r["model_server_vram_mb"]) / 1024 for r in tel], color=BLUE, lw=2)
a2.set_ylim(0, 13); a2.set_yticks([0, 4, 8, 12])
a2.set_title("VRAM used by the model server (GB)", loc="left", size=12.5, color=INK)
for ax in (a0, a1, a2):
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(BASE)
    ax.tick_params(colors=INK2, length=0, labelsize=11)
for ax in (a1, a2):
    ax.grid(axis="y", color=GRID, lw=1)
    ax.set_axisbelow(True)
a2.xaxis.set_major_locator(md.MinuteLocator(byminute=(0, 30)))
a2.xaxis.set_major_formatter(md.DateFormatter("%H:%M"))
a2.tick_params(axis="x", pad=9)
a2.set_xlim(x[0], x[-1])
fig.subplots_adjust(left=0.05, right=0.98, top=0.85, bottom=0.06)
fig.savefig(os.path.join(ROOT, "telemetry", "hard-8.png"), facecolor="white")
