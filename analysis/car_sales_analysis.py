"""Car sales analysis: what sells, and what holds its value.

Reads data/Car_sales.csv, prints the headline figures and saves the charts
used in the README to charts/. Run from the repository root:

    python analysis/car_sales_analysis.py
"""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "Car_sales.csv"
CHARTS = ROOT / "charts"
CHARTS.mkdir(exist_ok=True)

PASSENGER, TRUCK = "#2f6db5", "#d9822b"
SEGMENT = {"Passenger": "Passenger cars", "Car": "Trucks, SUVs & vans"}
COLOR = {"Passenger": PASSENGER, "Car": TRUCK}

plt.rcParams.update({
    "figure.dpi": 150,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.titleweight": "bold",
    "axes.titlesize": 12,
    "font.size": 10,
})


# ---------------------------------------------------------------- load & clean
df = pd.read_csv(DATA)
df = df.rename(columns={"__year_resale_value": "Resale_value"})
df["Latest_Launch"] = pd.to_datetime(df["Latest_Launch"], format="%m/%d/%Y")
# A spreadsheet turned Saab's 9-5 and 9-3 into dates; restore the real names.
df["Model"] = df["Model"].replace({"5-Sep": "9-5", "3-Sep": "9-3"})
# Vehicle_type "Car" holds pickups, SUVs and minivans (F-Series, Explorer, Caravan...).
df["Segment"] = df["Vehicle_type"].map(SEGMENT)
df["Retention"] = df["Resale_value"] / df["Price_in_thousands"]

print("Data quality")
print(f"  rows: {len(df)}, manufacturers: {df.Manufacturer.nunique()}")
print(f"  duplicate maker+model rows: {df.duplicated(['Manufacturer', 'Model']).sum()}")
print("  missing values per column:")
for col, n in df.isna().sum().items():
    if n:
        print(f"    {col}: {n}")


# ---------------------------------------------------------------- headline figures
total = df.Sales_in_thousands.sum()
makers = (df.groupby("Manufacturer")
            .agg(models=("Model", "count"),
                 sales_k=("Sales_in_thousands", "sum"),
                 median_price_k=("Price_in_thousands", "median"),
                 median_retention=("Retention", "median"),
                 retention_models=("Retention", "count"))
            .sort_values("sales_k", ascending=False))
makers["share_pct"] = makers.sales_k / total * 100

segments = (df.groupby("Segment")
              .agg(models=("Model", "count"),
                   sales_k=("Sales_in_thousands", "sum"),
                   median_sales_k=("Sales_in_thousands", "median"),
                   median_price_k=("Price_in_thousands", "median"),
                   median_mpg=("Fuel_efficiency", "median"),
                   median_retention=("Retention", "median")))
segments["share_pct"] = segments.sales_k / total * 100


def corr(x, y):
    pair = df[[x, y]].dropna()
    return pair[x].corr(pair[y])


log_price_sales = np.log(df.Price_in_thousands).corr(np.log(df.Sales_in_thousands))

print("\nHeadline figures")
print(f"  units sold: {total:,.1f}k across {len(df)} models")
print(f"  median price: ${df.Price_in_thousands.median():.1f}k")
print(f"  median resale value: {df.Retention.median():.1%} of new price")
top = df.loc[df.Sales_in_thousands.idxmax()]
print(f"  best seller: {top.Manufacturer} {top.Model} ({top.Sales_in_thousands:,.1f}k)")
print(f"  top maker: {makers.index[0]} ({makers.share_pct.iloc[0]:.1f}% of units)")
print(f"  corr(log price, log sales): {log_price_sales:.2f}")
print(f"  corr(horsepower, mpg): {corr('Horsepower', 'Fuel_efficiency'):.2f}")
print(f"  corr(curb weight, mpg): {corr('Curb_weight', 'Fuel_efficiency'):.2f}")
print(f"  corr(price, horsepower): {corr('Price_in_thousands', 'Horsepower'):.2f}")
print("\nBy segment")
print(segments.round(2).to_string())


# ---------------------------------------------------------------- charts
def hbar(ax, labels, values, colors, fmt):
    y = np.arange(len(values))[::-1]
    ax.barh(y, values, color=colors, height=0.7)
    ax.set_yticks(y, labels)
    ax.tick_params(axis="y", length=0)
    ax.spines["left"].set_visible(False)
    for yi, v in zip(y, values):
        ax.text(v, yi, " " + fmt(v), va="center", fontsize=9)
    ax.set_xlim(0, max(values) * 1.18)


# 1. Top ten models
top10 = df.nlargest(10, "Sales_in_thousands")
fig, ax = plt.subplots(figsize=(8, 4.6))
hbar(ax, top10.Manufacturer + " " + top10.Model, top10.Sales_in_thousands,
     top10.Vehicle_type.map(COLOR), lambda v: f"{v:,.0f}k")
ax.set_title("Ten best-selling models (units sold, thousands)", loc="left")
ax.legend(handles=[plt.Rectangle((0, 0), 1, 1, color=c) for c in (PASSENGER, TRUCK)],
          labels=list(SEGMENT.values()), frameon=False, loc="lower right")
fig.tight_layout()
fig.savefig(CHARTS / "top_models.png")
plt.close(fig)

# 2. Manufacturers
top12 = makers.head(12)
fig, ax = plt.subplots(figsize=(8, 4.8))
hbar(ax, top12.index, top12.sales_k, PASSENGER,
     lambda v: f"{v:,.0f}k · {v / total * 100:.1f}%")
ax.set_title("Units sold by manufacturer, top 12 of 30 (thousands)", loc="left")
fig.tight_layout()
fig.savefig(CHARTS / "manufacturers.png")
plt.close(fig)

# 3. Price vs sales
fig, ax = plt.subplots(figsize=(8, 5))
for vt, g in df.dropna(subset=["Price_in_thousands"]).groupby("Vehicle_type"):
    ax.scatter(g.Price_in_thousands, g.Sales_in_thousands, s=28, alpha=0.75,
               color=COLOR[vt], label=SEGMENT[vt], edgecolor="white", linewidth=0.5)
ax.set_yscale("log")
ax.set_yticks([0.1, 1, 10, 100, 500], ["0.1k", "1k", "10k", "100k", "500k"])
ax.set_xlabel("Price ($ thousands)")
ax.set_ylabel("Units sold (thousands, log scale)")
ax.set_title(f"Cheaper models sell more (log-log correlation {log_price_sales:.2f})", loc="left")
ax.legend(frameon=False)
fig.tight_layout()
fig.savefig(CHARTS / "price_vs_sales.png")
plt.close(fig)

# 4. Horsepower vs fuel efficiency
fig, ax = plt.subplots(figsize=(8, 5))
for vt, g in df.dropna(subset=["Horsepower", "Fuel_efficiency"]).groupby("Vehicle_type"):
    ax.scatter(g.Horsepower, g.Fuel_efficiency, s=28, alpha=0.75,
               color=COLOR[vt], label=SEGMENT[vt], edgecolor="white", linewidth=0.5)
ax.set_xlabel("Horsepower")
ax.set_ylabel("Fuel efficiency (mpg)")
ax.set_title(f"More power costs fuel efficiency (correlation {corr('Horsepower', 'Fuel_efficiency'):.2f})", loc="left")
ax.legend(frameon=False)
fig.tight_layout()
fig.savefig(CHARTS / "horsepower_vs_mpg.png")
plt.close(fig)

# 5. Resale retention by maker (makers with >= 3 models that have a resale value)
ret = makers[makers.retention_models >= 3].sort_values("median_retention", ascending=False)
fig, ax = plt.subplots(figsize=(8, 6.4))
hbar(ax, ret.index, ret.median_retention * 100, PASSENGER, lambda v: f"{v:.0f}%")
ax.set_title("Median resale value as % of new price\n(makers with resale values for 3+ models)", loc="left")
fig.tight_layout()
fig.savefig(CHARTS / "resale_retention.png")
plt.close(fig)

print(f"\nCharts saved to {CHARTS.relative_to(ROOT)}/")
