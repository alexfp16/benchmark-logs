"""Draw long-chat/long-chat.png from the CSV files in this folder: tokens written and context over the same 13 requests.

Usage: python chart.py     (needs matplotlib)
"""
import csv, os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INK, INK2, GRID, BASE = "#191919", "#666666", "#e7e7e7", "#c2c2c2"
RUNS = [("Qwen4 UD-Q4_K_XL", "qwen4-256k", "#c77700"), ("Nano IQ2_S", "nano-iq2s-256k", "#0a8f9c"), ("Nano Ultra", "nano-ultra-256k", "#3457d5")]
plt.rcParams["font.family"] = ["Segoe UI", "DejaVu Sans"]


def read(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return list(csv.DictReader(f))


summary = {r["model"]: r for r in read("long-chat/summary.csv") if r["window"] == "256K"}
fig, (a0, a1) = plt.subplots(2, 1, figsize=(14, 8.4), dpi=130, sharex=True, gridspec_kw={"hspace": 0.25})
fig.patch.set_facecolor("white")
fig.text(0.06, 0.955, "Same 13 requests in one Pi chat, 256K window, RTX 3060 12 GB", size=19, weight="bold", color=INK)
fig.text(0.06, 0.918, "One run per model, 26 and 27 December 2026. Each step is one reply from the model.", size=12.5, color=INK2)
for name, f, color in RUNS:
    s, rows = summary[name], read(f"long-chat/replies-{f}.csv")
    x, y, c = [0], [0], [0]
    for r in rows:
        x.append(float(r["minute_of_chat"]))
        y.append(y[-1] + int(r["tokens_written"]) / 1000)
        c.append(int(r["context"]) / 1000)
    assert round(y[-1] * 1000) == int(s["tokens_written"])
    for ax, v in ((a0, y), (a1, c)):
        ax.plot(x, v, color=color, lw=2.4, drawstyle="steps-post", solid_capstyle="round")
        ax.plot([x[-1]], [v[-1]], "o", color=color, ms=8)
    below = name == "Nano Ultra"
    a0.annotate(f"{name}: {y[-1]:.0f}K tokens, {s['minutes']} min, {float(s['avg_writing_tok_s']):.0f} tok/s", (x[-1], y[-1]), xytext=(-10 if name.startswith("Qwen4") else 12, 12 if name.startswith("Qwen4") else (-8 if below else -2)),
                textcoords="offset points", ha="right" if name.startswith("Qwen4") else "left", size=12.5, weight="bold", color=color)
a0.set_title("Tokens written so far (thousands)", loc="left", size=12.5, color=INK, pad=8)
a1.set_title("Tokens in the chat (thousands). The drop is Qwen4's one compaction.", loc="left", size=12.5, color=INK, pad=8)
for ax in (a0, a1):
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(BASE)
    ax.tick_params(colors=INK2, length=0, labelsize=11)
    ax.grid(axis="y", color=GRID, lw=1)
    ax.set_axisbelow(True)
    ax.set_xlim(0, 54)
a0.set_ylim(0, 190)
a1.set_ylim(0, 270)
a1.set_xlabel("Minutes since the first request", size=12, color=INK2, labelpad=8)
fig.subplots_adjust(left=0.06, right=0.98, top=0.86, bottom=0.08)
fig.savefig(os.path.join(ROOT, "long-chat", "long-chat.png"), facecolor="white")
