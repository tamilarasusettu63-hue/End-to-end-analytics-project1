"""Builds charts/linkedin_summary.png (1200x627) from the outputs of analysis.py."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.patches import FancyBboxPatch

HERE = Path(__file__).resolve().parent
ins = json.loads((HERE / "outputs/insights.json").read_text())
ch = pd.read_csv(HERE / "outputs/kpi_by_channel.csv", index_col=0).sort_values("profit_per_order")
cat = pd.read_csv(HERE / "outputs/kpi_by_category.csv", index_col=0)
month = pd.read_csv(HERE / "outputs/kpi_by_month.csv", index_col=0)

BLUE, INK, INK2, GRID, SURF = "#257de0", "#191919", "#666666", "#e7e7e7", "#ffffff"
fig = plt.figure(figsize=(12, 6.27), dpi=100, facecolor=SURF)
fig.text(0.04, 0.92, "E-commerce Sales Analysis: where does the profit come from?", fontsize=21,
         fontweight="bold", color=INK, va="center")
fig.text(0.04, 0.855, "Ask → Prepare → Process → Analyse → Share and Act  |  5,963 orders, Jan-Nov 2026 (synthetic practice data)",
         fontsize=11, color=INK2, va="center")

tiles = [("Net revenue", f"{ins['net_revenue'] / 1000:,.0f}k", "after returns"),
         ("Profit margin", f"{ins['profit_margin']:.0%}", "after all costs"),
         ("Paid Ads", f"{ins['paid_ads_share_of_profit']:.0%}", f"of profit from {ins['paid_ads_share_of_orders']:.0%} of orders")]
for i, (label, val, sub) in enumerate(tiles):
    y = 0.62 - i * 0.2
    ax = fig.add_axes([0.04, y - 0.075, 0.27, 0.17]); ax.axis("off")
    ax.add_patch(FancyBboxPatch((0, 0), 1, 1, boxstyle="round,pad=0,rounding_size=0.08",
                                fc="#f4f8fe", ec=GRID, transform=ax.transAxes))
    ax.text(0.06, 0.78, label, fontsize=11, color=INK2, transform=ax.transAxes, va="center")
    ax.text(0.06, 0.36, val, fontsize=30, fontweight="bold", color=BLUE if i == 2 else INK,
            transform=ax.transAxes, va="center")
    ax.text(0.96, 0.36, sub, fontsize=9, color=INK2, transform=ax.transAxes, va="center", ha="right", wrap=True)

ax = fig.add_axes([0.47, 0.24, 0.49, 0.50])
bars = ax.barh(ch.index, ch["profit_per_order"], color=BLUE, height=0.55)
for b, v in zip(bars, ch["profit_per_order"]):
    ax.text(v + 0.4, b.get_y() + b.get_height() / 2, f"{v:.1f}", va="center", fontsize=11, color=INK)
ax.set_xlim(0, ch["profit_per_order"].max() * 1.15)
ax.set_title("Profit per order by channel (currency units)", loc="left", fontsize=12, color=INK, pad=14)
ax.xaxis.grid(True, color=GRID); ax.set_axisbelow(True)
for s in ("top", "right", "left"):
    ax.spines[s].set_visible(False)
ax.spines["bottom"].set_color("#c2c2c2"); ax.tick_params(length=0, colors=INK2, labelsize=10)

elec_share = cat.loc["Electronics", "net_revenue"] / cat["net_revenue"].sum()
fig.text(0.04, 0.115,
         f"Electronics is {elec_share:.0%} of revenue but only {cat.loc['Electronics', 'profit_margin']:.0%} margin. "
         f"Beauty earns {cat.loc['Beauty', 'profit_margin']:.0%}.",
         fontsize=11.5, color=INK, va="center")
fig.text(0.04, 0.06,
         f"New-customer orders fell from {int(month['new_orders'].iloc[0])} to {int(month['new_orders'].iloc[-1])} a month, "
         f"and revenue has been flat since August.",
         fontsize=11.5, color=INK, va="center")

out = HERE / "charts" / "linkedin_summary.png"
fig.savefig(out, dpi=100, facecolor=SURF)
print(out)
