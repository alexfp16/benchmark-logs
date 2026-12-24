"""Draw telemetry/main-run.png from the CSV files in this folder, and print how well telemetry and task times line up.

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
RESULT = {"solved": ("#0aac23", "✓"), "wrong answer": ("#dc3c3d", "✕"), "ran out of tokens": ("#fbb315", "…")}
plt.rcParams["font.family"] = ["Segoe UI", "Segoe UI Symbol", "DejaVu Sans"]


def ts(s):
    return datetime.strptime(s, "%Y-%m-%d %H:%M:%S")


def read(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return list(csv.DictReader(f))


tasks, retries = read("codebench/main-run.csv"), read("codebench/retries.csv")
tel = [r for r in read("telemetry/telemetry-2026-12-23.csv") if r["time"] < "2026-12-23 14:10:00"]
x, power, vram = [], [], []
for r in tel:
    t = ts(r["time"])
    if x and t - x[-1] > timedelta(seconds=20):         # leave a gap where the PC was off
        x.append(x[-1] + timedelta(seconds=1)); power.append(float("nan")); vram.append(float("nan"))
    x.append(t)
    power.append(float(r["gpu_power_w"] or "nan"))
    vram.append(float(r["model_server_vram_mb"]) / 1024)

spans = [(ts(r["started"]), ts(r["finished"])) for r in tasks + retries]
inside = [r for r in tel if any(a <= ts(r["time"]) <= b for a, b in spans)]
busy = sum(float(r["gpu_pct"] or 0) >= 90 for r in inside)
loaded = sum(float(r["model_server_vram_mb"]) > 9000 for r in inside)
print(f"telemetry rows during tasks: {len(inside)} | GPU load 90%+: {100 * busy / len(inside):.1f}% | model in VRAM: {100 * loaded / len(inside):.1f}%")

fig, (a0, a1, a2) = plt.subplots(3, 1, figsize=(16, 8.6), dpi=130, sharex=True, gridspec_kw={"height_ratios": [1.15, 2, 1.5], "hspace": 0.3})
fig.patch.set_facecolor("white")
fig.text(0.05, 0.955, "Muse Glimmer 1.5 30B on an RTX 3060: 55 coding tasks against the PC's own telemetry", size=19, weight="bold", color=INK)
fig.text(0.05, 0.92, "23 December 2026, local time. Telemetry was logged about once a second by a separate Raspberry Pi.", size=12.5, color=INK2)

gap = timedelta(seconds=24)                            # white gap between neighbouring tasks
for r, (a, b) in zip(tasks + retries, spans):
    color, mark = RESULT[r["result"]]
    a0.barh(0, b - a - gap, left=a, height=0.62, color=color)
    if r["result"] != "solved":
        a0.text(a + (b - a) / 2, 0.44, f"{mark} {r['task']}", ha="center", va="bottom", size=10, color=INK)
a0.set_ylim(-0.4, 1.35)
a0.set_yticks([])
a0.set_title("Tasks (numbers mark the ones not solved)", loc="left", size=12.5, color=INK, pad=22)
handles = [plt.Rectangle((0, 0), 1, 1, color=c) for c, _ in RESULT.values()]
a0.legend(handles, [f"{m} {n}" for n, (_, m) in RESULT.items()], loc="lower right", bbox_to_anchor=(1, 1.0), ncol=3, frameon=False, fontsize=11, labelcolor=INK)
for a, b, label in [("06:09:24", "11:28:16", "Main run, 55 tasks"), ("11:29:45", "12:12:57", "Retry, seed 2"),
                    ("12:14:56", "12:55:31", "Retry, 12K budget"), ("12:59:21", "13:56:01", "Retry, 32K cap")]:
    a, b = ts("2026-12-23 " + a), ts("2026-12-23 " + b)
    a0.plot([a, b], [0.98, 0.98], color=BASE, lw=1)
    a0.text(a + (b - a) / 2, 1.03, label, ha="center", va="bottom", size=10.5, color=INK2)

a1.plot(x, power, color=BLUE, lw=0.7)
a1.axhline(170, color=INK2, lw=1.5, dashes=(6, 4))
a1.text(x[-1], 173, "power limit 170 W", ha="right", va="bottom", size=10.5, color=INK2)
a1.set_ylim(0, 200); a1.set_yticks([0, 50, 100, 150])
a1.set_title("GPU power (watts)", loc="left", size=12.5, color=INK)
a2.plot(x, vram, color=BLUE, lw=2)
a2.set_ylim(0, 13); a2.set_yticks([0, 4, 8, 12])
a2.set_title("VRAM used by llama-server (GB)", loc="left", size=12.5, color=INK)
for a, b, label in [("06:30:53", "06:40:28", "drafter\nspeed tests"), ("06:46:02", "07:10:07", "power cut,\nrestart")]:
    a, b = ts("2026-12-23 " + a), ts("2026-12-23 " + b)
    for ax in (a1, a2):
        ax.axvspan(a, b, color="#f3f3f3", lw=0, zorder=0)
    a1.text(a + (b - a) / 2, 196, label, ha="center", va="top", size=9.5, color=INK2, linespacing=1.1)

for ax in (a0, a1, a2):
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(BASE)
    ax.tick_params(colors=INK2, length=0, labelsize=11)
for ax in (a1, a2):
    ax.grid(axis="y", color=GRID, lw=1)
    ax.set_axisbelow(True)
a2.xaxis.set_major_locator(md.HourLocator())
a2.xaxis.set_major_formatter(md.DateFormatter("%H:%M"))
a2.tick_params(axis="x", pad=9)
a2.set_xlim(ts("2026-12-23 06:00:00"), ts("2026-12-23 14:10:00"))
fig.subplots_adjust(left=0.05, right=0.98, top=0.83, bottom=0.06)
fig.savefig(os.path.join(ROOT, "telemetry", "main-run.png"), facecolor="white")
