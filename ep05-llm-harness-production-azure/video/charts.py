"""Charts for Episode 5 built from the real benchmark output (simulated Azure OpenAI backend)."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BG, FG, BLUE, CYAN, ORANGE, RED, GREEN = "#0b1530", "#e6edf7", "#0078d4", "#50e6ff", "#ffb900", "#ff5c5c", "#3ad29f"
plt.rcParams.update({"figure.facecolor": BG, "axes.facecolor": BG, "axes.edgecolor": "#2a3a66", "text.color": FG,
                     "axes.labelcolor": FG, "xtick.color": FG, "ytick.color": FG, "font.size": 15,
                     "axes.spines.top": False, "axes.spines.right": False})
HERE = Path(__file__).resolve().parent
out = HERE / "assets"
report = json.loads((HERE.parent / "results" / "benchmark.json").read_text())
base, opt = report

fig, ax = plt.subplots(figsize=(12, 5.6), dpi=110)
ax.hist(base["latencies"], bins=60, color=BLUE, alpha=0.9)
for key, color, label in (("avg", GREEN, "Average"), ("p95", ORANGE, "P95"), ("p99", RED, "P99")):
    ax.axvline(base[key], color=color, lw=3, ls="--")
    ax.text(base[key] + 0.08, ax.get_ylim()[1] * (0.9 if key != "p95" else 0.75), f"{label} {base[key]:.2f}s",
            color=color, fontsize=16, fontweight="bold")
ax.set_xlabel("Latency per request (seconds)")
ax.set_ylabel("Requests")
ax.set_title("400 requests to the baseline harness: the long tail", color=FG, fontsize=18)
fig.tight_layout(); fig.savefig(out / "latency_hist.png", transparent=False); plt.close(fig)

metrics = ["avg", "p50", "p90", "p95", "p99"]
fig, ax = plt.subplots(figsize=(12, 5.6), dpi=110)
x = range(len(metrics))
b1 = ax.bar([i - 0.2 for i in x], [base[m] for m in metrics], 0.38, color="#5a6b99", label="Baseline")
b2 = ax.bar([i + 0.2 for i in x], [opt[m] for m in metrics], 0.38, color=CYAN, label="Optimised harness")
for bars in (b1, b2):
    for b in bars:
        ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 0.08, f"{b.get_height():.2f}", ha="center", fontsize=13)
ax.set_xticks(list(x), [m.upper() for m in metrics])
ax.set_ylabel("Seconds")
ax.legend(frameon=False)
ax.set_title("Same load, optimised harness: cache + timeout + fallback + token cap", color=FG, fontsize=18)
fig.tight_layout(); fig.savefig(out / "before_after.png"); plt.close(fig)
print("charts ok")
