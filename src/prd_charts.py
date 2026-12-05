"""Charts for the PRD (docs/img/). python src/prd_charts.py"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from analyze import load  # noqa: E402

OUT = ROOT / "docs" / "img"
OUT.mkdir(parents=True, exist_ok=True)
INK, MUTED, GRID = "#2b2b2b", "#898781", "#e6e5df"
FD, UD, RED, GREY = "#2a78d6", "#eb6834", "#e34948", "#c3c2b7"
plt.rcParams.update({"font.family": "Segoe UI", "font.size": 11, "axes.edgecolor": GREY, "axes.labelcolor": MUTED,
                     "xtick.color": MUTED, "ytick.color": MUTED, "axes.spines.top": False, "axes.spines.right": False})
POST = ["delivery", "order_accuracy", "returns_refunds", "support_sales"]


def save(fig, name):
    fig.savefig(OUT / name, dpi=200, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("saved", name)


reviews, points = load("gemini-3.5-flash-lite")
journey = pd.read_csv(ROOT / "data" / "analysis" / "journey.csv")

# 1. journey: complaints per stage, both apps
stages = sorted(journey.stage.unique())
fig, ax = plt.subplots(figsize=(7.5, 3.4))
y = range(len(stages))
for off, app, col in [(-0.2, "Fairdeal", FD), (0.2, "udaan", UD)]:
    v = journey[journey.app == app].set_index("stage").reindex(stages).complaint_pct.fillna(0) * 100
    ax.barh([i + off for i in y], v.values, height=0.38, color=col, label=app)
    for i, x in zip(y, v.values):
        ax.text(x + 0.3, i + off, f"{x:.1f}%", va="center", fontsize=9, color=INK)
ax.set_yticks(list(y), stages)
ax.invert_yaxis()
ax.tick_params(axis="y", length=0, labelcolor=INK)
ax.set_xlabel("% of the app's reviews complaining about this stage")
ax.legend(frameon=False, loc="lower right")
ax.xaxis.grid(True, color=GRID); ax.set_axisbelow(True); ax.spines["left"].set_visible(False)
ax.set_title("Where retailers complain, stage by stage", loc="left", color=INK, fontsize=13, pad=12)
save(fig, "chart1_journey.png")

# 2. post-order problems -> leaving
rows = []
for app in ["Fairdeal", "udaan"]:
    R = reviews[reviews.app == app]
    ids = set(points[(points.app == app) & (points.type == "negative") & points.topic.isin(POST)].review_id)
    hit = R.review_id.isin(ids)
    rows += [(app, "Post-order problem", R[hit].churn_signal.mean() * 100),
             (app, "Everyone else", R[~hit].churn_signal.mean() * 100)]
d = pd.DataFrame(rows, columns=["app", "group", "pct"])
fig, ax = plt.subplots(figsize=(7.5, 3.0))
x = [0, 1, 3, 4]
cols = [RED, GREY, RED, GREY]
ax.bar(x, d.pct, color=cols, width=0.8)
for xi, v in zip(x, d.pct):
    ax.text(xi, v + 0.5, f"{v:.0f}%", ha="center", color=INK, fontsize=10)
ax.set_xticks(x, ["Post-order\nproblem", "Everyone\nelse"] * 2)
ax.text(0.5, -7.5, "Fairdeal", ha="center", color=FD, fontsize=11, fontweight="bold")
ax.text(3.5, -7.5, "udaan", ha="center", color=UD, fontsize=11, fontweight="bold")
ax.set_ylabel("% saying they'll stop ordering")
ax.yaxis.grid(True, color=GRID); ax.set_axisbelow(True)
ax.set_title("Retailers hit by a post-order problem are the ones who leave", loc="left", color=INK, fontsize=13, pad=12)
save(fig, "chart2_churn.png")

# 3. Fairdeal review volume per quarter
F = reviews[reviews.app == "Fairdeal"]
q = F.groupby(F.date.dt.to_period("Q")).size()
q = q.reindex(pd.period_range(q.index.min(), q.index.max(), freq="Q"), fill_value=0)
fig, ax = plt.subplots(figsize=(7.5, 3.0))
ax.bar(range(len(q)), q.values, color=FD, width=0.7)
for i, v in enumerate(q.values):
    if v:
        ax.text(i, v + 1.5, str(v), ha="center", fontsize=9, color=INK)
ax.set_xticks(range(len(q)), [f"Q{p.quarter}\n{p.year}" if p.quarter == 1 or i == 0 else f"Q{p.quarter}" for i, p in enumerate(q.index)],
              fontsize=9)
ax.set_ylabel("written reviews")
ax.yaxis.grid(True, color=GRID); ax.set_axisbelow(True)
ax.set_title("Fairdeal is scaling fast: written reviews per quarter", loc="left", color=INK, fontsize=13, pad=12)
save(fig, "chart3_growth.png")
