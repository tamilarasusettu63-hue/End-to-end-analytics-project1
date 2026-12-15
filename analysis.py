"""
E-commerce sales analysis - end-to-end project (Lesson 43)
Process: Ask -> Prepare -> Process -> Analyse -> Share and Act

NOTE: The data is SYNTHETIC (generated here with a fixed seed) so the project is
reproducible. To use real data, replace data/raw_orders.csv (same columns) and
re-run from the Process step.

Run:  python analysis.py
"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
DATA, CHARTS, OUT = HERE / "data", HERE / "charts", HERE / "outputs"
for d in (DATA, CHARTS, OUT):
    d.mkdir(exist_ok=True)

# ------------------------------------------------------------------ 1. ASK
# Question   : Revenue growth slowed in the second half of the year. Which
#              channels, categories and customers make real PROFIT, and where
#              should next quarter's marketing budget go?
# Metric     : Profit after discounts, returns and marketing (not just revenue).
# Stakeholder: Marketing lead and Finance manager.
MARKETING_COST_PER_ORDER = {  # ASSUMED cost to bring in one order, by channel
    "Paid Ads": 7.0, "Social": 4.5, "Email": 0.6, "Organic Search": 0.0, "Direct": 0.0}
RETURN_HANDLING_COST = 4.0   # ASSUMED cost of handling one returned order

# ------------------------------------------------------------------ 2. PREPARE
rng = np.random.default_rng(2026)
N = 6000
channels = ["Organic Search", "Paid Ads", "Email", "Social", "Direct"]
ch = rng.choice(channels, N, p=[0.28, 0.26, 0.16, 0.18, 0.12])
cats = ["Electronics", "Home", "Fashion", "Beauty", "Sports"]
cat = rng.choice(cats, N, p=[0.22, 0.22, 0.24, 0.16, 0.16])

month_w = np.array([60, 66, 72, 80, 88, 95, 96, 97, 98, 100, 112], float)  # Jan..Nov 2026
month = rng.choice(np.arange(1, 12), N, p=month_w / month_w.sum())
order_date = pd.to_datetime("2026-01-01") + pd.to_timedelta(
    (month - 1) * 30 + rng.integers(0, 30, N), unit="D")

list_price = pd.Series(cat).map({"Electronics": 180, "Home": 60, "Fashion": 45,
                                 "Beauty": 28, "Sports": 55}).to_numpy() * rng.lognormal(0, 0.25, N)
cost_ratio = pd.Series(cat).map({"Electronics": 0.82, "Home": 0.62, "Fashion": 0.55,
                                 "Beauty": 0.38, "Sports": 0.60}).to_numpy()
qty = np.where(cat == "Electronics", rng.choice([1, 2], N, p=[0.9, 0.1]), rng.choice([1, 2, 3], N, p=[0.6, 0.3, 0.1]))
disc_mean = pd.Series(ch).map({"Paid Ads": 0.18, "Social": 0.14, "Email": 0.08,
                               "Organic Search": 0.05, "Direct": 0.04}).to_numpy()
discount = np.clip(rng.normal(disc_mean, 0.05), 0, 0.5)
p_ret = pd.Series(cat).map({"Fashion": 0.22, "Electronics": 0.08, "Home": 0.07,
                            "Beauty": 0.05, "Sports": 0.10}).to_numpy() + np.where(ch == "Paid Ads", 0.03, 0)
returned = rng.random(N) < p_ret

raw = pd.DataFrame({
    "order_id": [f"ORD-{i:05d}" for i in range(1, N + 1)],
    "customer_id": [f"C{c:04d}" for c in rng.integers(1, 2201, N)],
    "order_date": order_date,
    "channel": ch, "category": cat,
    "quantity": qty,
    "list_price": np.round(list_price, 2),
    "unit_cost": np.round(list_price * cost_ratio, 2),
    "discount": np.round(discount, 3),
    "returned": returned,
})

# Inject realistic problems
raw["category"] = raw["category"].where(rng.random(N) > 0.06, raw["category"].str.upper())
raw["channel"] = raw["channel"].where(rng.random(N) > 0.05, " " + raw["channel"].str.lower() + " ")
raw.loc[rng.choice(N, 40, replace=False), "channel"] = np.nan
raw.loc[rng.choice(N, 15, replace=False), "quantity"] = -1
raw.loc[rng.choice(N, 12, replace=False), "discount"] = 1.4
raw.loc[rng.choice(N, 10, replace=False), "order_date"] = pd.NaT
raw = pd.concat([raw, raw.sample(90, random_state=3)], ignore_index=True)
raw = raw.sample(frac=1, random_state=5).reset_index(drop=True)
raw.to_csv(DATA / "raw_orders.csv", index=False)

# ------------------------------------------------------------------ 3. PROCESS
df = pd.read_csv(DATA / "raw_orders.csv", parse_dates=["order_date"])
log = [("Raw rows loaded", len(df), "")]

df["category"] = df["category"].str.strip().str.title()
df["channel"] = df["channel"].str.strip().str.title()
n_unknown = int(df["channel"].isna().sum())
df["channel"] = df["channel"].fillna("Unknown")
log.append(("Standardised category/channel text; blank channel set to 'Unknown'", len(df),
            f"{n_unknown} rows labelled Unknown"))

b = len(df); df = df.drop_duplicates(subset="order_id")
log.append(("Removed duplicate order_ids", len(df), f"-{b - len(df)} rows"))
b = len(df); df = df.dropna(subset=["order_date"])
log.append(("Dropped rows with no order date", len(df), f"-{b - len(df)} rows"))
b = len(df); df = df[df["quantity"] > 0]
log.append(("Dropped rows with zero/negative quantity", len(df), f"-{b - len(df)} rows"))
b = len(df); df = df[(df["discount"] >= 0) & (df["discount"] < 1)]
log.append(("Dropped rows with impossible discount (100% or more)", len(df), f"-{b - len(df)} rows"))

# Features
df["month"] = df["order_date"].dt.to_period("M").dt.to_timestamp()
df["gross_revenue"] = df["quantity"] * df["list_price"] * (1 - df["discount"])
df["goods_cost"] = df["quantity"] * df["unit_cost"]
df["marketing_cost"] = df["channel"].map(MARKETING_COST_PER_ORDER).fillna(0.0)
# Returned orders: no revenue kept, goods restocked, we pay handling + marketing
df["net_revenue"] = np.where(df["returned"], 0.0, df["gross_revenue"])
df["profit"] = np.where(df["returned"],
                        -(RETURN_HANDLING_COST + df["marketing_cost"]),
                        df["gross_revenue"] - df["goods_cost"] - df["marketing_cost"])
df = df.sort_values("order_date")
first_order = df.groupby("customer_id")["order_date"].transform("min")
df["customer_type"] = np.where(df["order_date"] == first_order, "New", "Returning")
df = df.sort_values("order_id")
df.to_csv(DATA / "clean_orders.csv", index=False)
pd.DataFrame(log, columns=["step", "rows_remaining", "note"]).to_csv(OUT / "cleaning_log.csv", index=False)

# ------------------------------------------------------------------ 4. ANALYSE
def kpis(g):
    return pd.Series({
        "orders": len(g),
        "net_revenue": g["net_revenue"].sum(),
        "profit": g["profit"].sum(),
        "profit_margin": g["profit"].sum() / g["net_revenue"].sum() if g["net_revenue"].sum() else np.nan,
        "profit_per_order": g["profit"].mean(),
        "return_rate": g["returned"].mean(),
        "avg_discount": g["discount"].mean(),
    })

monthly = df.groupby("month").apply(kpis, include_groups=False)
mix = df.pivot_table(index="month", columns="customer_type", values="order_id", aggfunc="count").fillna(0)
monthly = monthly.join(mix.rename(columns={"New": "new_orders", "Returning": "returning_orders"}))
monthly["revenue_growth_pct"] = monthly["net_revenue"].pct_change() * 100
by_channel = df.groupby("channel").apply(kpis, include_groups=False).sort_values("profit_per_order", ascending=False)
by_cat = df.groupby("category").apply(kpis, include_groups=False).sort_values("profit_margin", ascending=False)
by_cust = df.groupby("customer_type").apply(kpis, include_groups=False)
monthly.round(3).to_csv(OUT / "kpi_by_month.csv")
by_channel.round(3).to_csv(OUT / "kpi_by_channel.csv")
by_cat.round(3).to_csv(OUT / "kpi_by_category.csv")
by_cust.round(3).to_csv(OUT / "kpi_by_customer_type.csv")

h1 = monthly.loc[monthly.index.month <= 6]
h2 = monthly.loc[(monthly.index.month >= 7) & (monthly.index.month <= 10)]  # Jul-Oct (Nov is the sale peak)
def avg_growth(m):
    return float(m["revenue_growth_pct"].dropna().mean())

paid = df[df["channel"] == "Paid Ads"]
whatif_profit_gain = float((paid.loc[~paid["returned"], "quantity"] * paid.loc[~paid["returned"], "list_price"]).sum() * 0.05)

insights = {
    "orders": int(len(df)),
    "net_revenue": float(df["net_revenue"].sum()),
    "profit": float(df["profit"].sum()),
    "profit_margin": float(df["profit"].sum() / df["net_revenue"].sum()),
    "return_rate": float(df["returned"].mean()),
    "avg_monthly_revenue_growth_pct_Feb_Jun": avg_growth(h1),
    "avg_monthly_revenue_growth_pct_Jul_Oct": avg_growth(h2),
    "new_orders_share_Jan_Jun": float(h1["new_orders"].sum() / h1[["new_orders", "returning_orders"]].sum().sum()),
    "new_orders_share_Jul_Oct": float(h2["new_orders"].sum() / h2[["new_orders", "returning_orders"]].sum().sum()),
    "best_channel_by_profit_per_order": by_channel.index[0],
    "worst_channel_by_profit_per_order": by_channel.index[-1],
    "profit_per_order_by_channel": by_channel["profit_per_order"].round(2).to_dict(),
    "profit_margin_by_channel": by_channel["profit_margin"].round(3).to_dict(),
    "return_rate_by_channel": by_channel["return_rate"].round(3).to_dict(),
    "profit_margin_by_category": by_cat["profit_margin"].round(3).to_dict(),
    "return_rate_by_category": by_cat["return_rate"].round(3).to_dict(),
    "revenue_by_category": by_cat["net_revenue"].round(0).to_dict(),
    "profit_per_order_new_vs_returning": by_cust["profit_per_order"].round(2).to_dict(),
    "paid_ads_share_of_orders": float(len(paid) / len(df)),
    "paid_ads_share_of_profit": float(paid["profit"].sum() / df["profit"].sum()),
    "what_if_paid_discount_cut_5pts_profit_gain": whatif_profit_gain,
    "assumptions": {
        "marketing_cost_per_order": MARKETING_COST_PER_ORDER,
        "return_handling_cost": RETURN_HANDLING_COST,
        "what_if": "Cut Paid Ads discount by 5 points with NO change in order volume (optimistic).",
    },
    "data_is_synthetic": True,
}
(OUT / "insights.json").write_text(json.dumps(insights, indent=2, default=float))

# ------------------------------------------------------------------ 5. SHARE
BLUE, ORANGE, INK, INK2, GRID = "#257de0", "#f47230", "#191919", "#666666", "#e7e7e7"
plt.rcParams.update({"font.family": "DejaVu Sans", "axes.edgecolor": "#c2c2c2", "axes.labelcolor": INK2,
                     "xtick.color": INK2, "ytick.color": INK2, "text.color": INK})
def tidy(ax, grid="y"):
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.tick_params(length=0)
    (ax.yaxis if grid == "y" else ax.xaxis).grid(True, color=GRID); ax.set_axisbelow(True)

x = monthly.index.strftime("%b")
# Chart 1: monthly net revenue and profit
fig, ax = plt.subplots(figsize=(9, 4.8))
ax.plot(x, monthly["net_revenue"] / 1000, color=BLUE, lw=2.2, marker="o", ms=6)
ax.plot(x, monthly["profit"] / 1000, color=ORANGE, lw=2.2, marker="o", ms=6)
ax.text(len(x) - 0.85, monthly["net_revenue"].iloc[-1] / 1000, "Revenue", color=BLUE, fontweight="bold", va="center")
ax.text(len(x) - 0.85, monthly["profit"].iloc[-1] / 1000, "Profit", color=ORANGE, fontweight="bold", va="center")
ax.set_xlim(-0.3, len(x) + 0.5); ax.set_ylim(0, None)
ax.set_ylabel("Thousand per month (currency units)")
ax.set_title("Revenue peaked in August and has been flat since", loc="left", fontsize=12, fontweight="bold")
tidy(ax); fig.tight_layout(); fig.savefig(CHARTS / "1_monthly_revenue_profit.png", dpi=160); plt.close(fig)

# Chart 2: new vs returning orders (stacked)
fig, ax = plt.subplots(figsize=(9, 4.8))
ax.bar(x, monthly["returning_orders"], color=BLUE, width=0.65, label="Returning customers", edgecolor="white", linewidth=2)
ax.bar(x, monthly["new_orders"], bottom=monthly["returning_orders"], color=ORANGE, width=0.65,
       label="New customers", edgecolor="white", linewidth=2)
ax.set_ylabel("Orders per month"); ax.legend(frameon=False, loc="upper left")
ax.set_title(f"New-customer orders fell from {int(monthly['new_orders'].iloc[0])} to {int(monthly['new_orders'].iloc[-1])} a month; returning orders levelled off",
             loc="left", fontsize=11, fontweight="bold")
tidy(ax); fig.tight_layout(); fig.savefig(CHARTS / "2_new_vs_returning_orders.png", dpi=160); plt.close(fig)

# Chart 3: profit per order by channel
fig, ax = plt.subplots(figsize=(9, 4.8))
d = by_channel.sort_values("profit_per_order")
bars = ax.barh(d.index, d["profit_per_order"], color=BLUE, height=0.55)
for bar, v in zip(bars, d["profit_per_order"]):
    ax.text(v + 0.4, bar.get_y() + bar.get_height() / 2, f"{v:.1f}", va="center", fontsize=10)
ax.set_xlabel("Profit per order after discount, returns and marketing (currency units)")
ax.set_xlim(0, d["profit_per_order"].max() * 1.15)
ax.set_title("Organic Search and Direct earn the most per order; Paid Ads the least",
             loc="left", fontsize=12, fontweight="bold")
tidy(ax, "x"); fig.tight_layout(); fig.savefig(CHARTS / "3_profit_per_order_by_channel.png", dpi=160); plt.close(fig)

# Chart 4: margin by category
fig, ax = plt.subplots(figsize=(9, 4.8))
d = by_cat.sort_values("profit_margin")
bars = ax.barh(d.index, d["profit_margin"] * 100, color=BLUE, height=0.55)
for bar, v, r in zip(bars, d["profit_margin"], d["return_rate"]):
    ax.text(v * 100 + 0.6, bar.get_y() + bar.get_height() / 2, f"{v:.0%}  (returns {r:.0%})", va="center", fontsize=10)
ax.set_xlabel("Profit margin (% of kept revenue)"); ax.set_xlim(0, d["profit_margin"].max() * 100 * 1.4)
ax.set_title("Beauty has the best margin; Electronics sells a lot but keeps little",
             loc="left", fontsize=12, fontweight="bold")
tidy(ax, "x"); fig.tight_layout(); fig.savefig(CHARTS / "4_margin_by_category.png", dpi=160); plt.close(fig)

pd.set_option("display.width", 180); pd.set_option("display.max_columns", 20)
print("=== CLEANING LOG ===");  print(pd.DataFrame(log, columns=["step", "rows", "note"]).to_string(index=False))
print("\n=== MONTHLY ===");      print(monthly.round(2).to_string())
print("\n=== BY CHANNEL ===");   print(by_channel.round(3).to_string())
print("\n=== BY CATEGORY ===");  print(by_cat.round(3).to_string())
print("\n=== NEW vs RETURNING ===");  print(by_cust.round(3).to_string())
print("\n=== INSIGHTS ===");     print(json.dumps(insights, indent=2, default=float))
