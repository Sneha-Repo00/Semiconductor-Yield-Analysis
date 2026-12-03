"""
exploratory_data_analysis.py
----------------------------
Exploratory Data Analysis (EDA) of the semiconductor yield dataset.

What this script does:
    - Prints a dataset overview and summary statistics
    - Analyses products, defects, production trend, equipment and shifts
    - Saves 5 charts (PNG files) into the  visualizations/  folder
    - Saves the printed results to  reports/eda_results.txt

How to run (from the project folder, with the virtual environment active):
    python python/exploratory_data_analysis.py

It uses data/semiconductor_yield_cleaned.csv. If that file does not exist yet,
run  python python/data_cleaning.py  first.

NOTE: The data is SYNTHETIC. It is not real Skyworks data.
"""

import io
from contextlib import redirect_stdout
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # draw charts straight to files (no pop-up windows)
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

# ---------------------------------------------------------------------------
# Folders
# ---------------------------------------------------------------------------
PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_FILE = PROJECT_ROOT / "data" / "semiconductor_yield_cleaned.csv"
CHART_DIR = PROJECT_ROOT / "visualizations"
REPORT_FILE = PROJECT_ROOT / "reports" / "eda_results.txt"

CHART_DIR.mkdir(exist_ok=True)
REPORT_FILE.parent.mkdir(exist_ok=True)

if not DATA_FILE.exists():
    raise SystemExit(
        f"Cleaned file not found: {DATA_FILE}\n"
        "Run this first:  python python/data_cleaning.py"
    )

BLUE = "#1f77b4"
RED = "#d62728"
GREY = "#7f7f7f"


# ---------------------------------------------------------------------------
# Helper: yield table for any grouping column
# ---------------------------------------------------------------------------
def yield_table(frame, group_column):
    """Return lots, units and yield/defect % for each value of group_column.

    Yield % = SUM(good_units) / SUM(total_units) * 100
    (We add up the units first - we do NOT average row-level percentages.)
    """
    table = frame.groupby(group_column).agg(
        lots=("lot_id", "count"),
        total_units=("total_units", "sum"),
        good_units=("good_units", "sum"),
        defective_units=("defective_units", "sum"),
    )
    table["yield_pct"] = (100 * table["good_units"] / table["total_units"]).round(2)
    table["defect_pct"] = (100 * table["defective_units"] / table["total_units"]).round(2)
    return table


def run_analysis():
    """All printing happens here so we can also save the text to a file."""
    df = pd.read_csv(DATA_FILE, keep_default_na=False, na_values=[""], parse_dates=["production_date"])

    # -----------------------------------------------------------------------
    # 1. DATASET OVERVIEW
    # -----------------------------------------------------------------------
    print("=" * 70)
    print("1. DATASET OVERVIEW")
    print("=" * 70)
    print(f"Rows: {len(df)}   Columns: {df.shape[1]}")
    print(f"Date range: {df['production_date'].min().date()} to {df['production_date'].max().date()}")
    print(f"Products: {df['product_id'].nunique()}   Equipment: {df['equipment_id'].nunique()}   "
          f"Stages: {df['process_stage'].nunique()}   Shifts: {df['shift'].nunique()}")

    total = df["total_units"].sum()
    good = df["good_units"].sum()
    bad = df["defective_units"].sum()
    print(f"\nTotal units     : {total:,}")
    print(f"Good units      : {good:,}")
    print(f"Defective units : {bad:,}")
    print(f"Overall yield   : {100 * good / total:.2f}%")
    print(f"Overall defects : {100 * bad / total:.2f}%")

    # -----------------------------------------------------------------------
    # 2. SUMMARY STATISTICS
    # -----------------------------------------------------------------------
    print("\n" + "=" * 70)
    print("2. SUMMARY STATISTICS")
    print("=" * 70)
    print(df[["total_units", "good_units", "defective_units"]].describe().round(2))

    # Lot-level yield spread (each lot's own yield %)
    df["lot_yield_pct"] = 100 * df["good_units"] / df["total_units"]
    print("\nLot-level yield %:")
    print(f"  mean   = {df['lot_yield_pct'].mean():.2f}")
    print(f"  median = {df['lot_yield_pct'].median():.2f}")
    print(f"  min    = {df['lot_yield_pct'].min():.2f}")
    print(f"  max    = {df['lot_yield_pct'].max():.2f}")
    print(f"  std    = {np.std(df['lot_yield_pct'], ddof=1):.2f}")
    print("  (The overall yield above is units-weighted, so it differs slightly "
          "from the simple mean of lot yields.)")

    # -----------------------------------------------------------------------
    # 3. PRODUCT ANALYSIS
    # -----------------------------------------------------------------------
    print("\n" + "=" * 70)
    print("3. PRODUCT ANALYSIS")
    print("=" * 70)
    product = yield_table(df, "product_id").sort_values("yield_pct", ascending=False)
    print(product)

    stage = yield_table(df, "process_stage").sort_values("yield_pct")
    print("\nYield by process stage (lowest first):")
    print(stage[["lots", "total_units", "yield_pct", "defect_pct"]])

    # -----------------------------------------------------------------------
    # 4. DEFECT ANALYSIS
    # -----------------------------------------------------------------------
    print("\n" + "=" * 70)
    print("4. DEFECT ANALYSIS")
    print("=" * 70)
    defects = (
        df[df["defect_type"] != "None"]
        .groupby("defect_type")
        .agg(lots=("lot_id", "count"), defective_units=("defective_units", "sum"))
        .sort_values("defective_units", ascending=False)
    )
    defects["pct_of_defects"] = (100 * defects["defective_units"] / defects["defective_units"].sum()).round(2)
    print(defects)
    print(f"\nLots with defect_type = 'None' (zero defects): {(df['defect_type'] == 'None').sum()}")

    print("\nDefective units by product and defect type:")
    with_defects = df[df["defect_type"] != "None"]
    print(pd.crosstab(with_defects["product_id"], with_defects["defect_type"],
                      values=with_defects["defective_units"], aggfunc="sum").fillna(0).astype(int))

    # -----------------------------------------------------------------------
    # 5. PRODUCTION TREND ANALYSIS
    # -----------------------------------------------------------------------
    print("\n" + "=" * 70)
    print("5. PRODUCTION TREND ANALYSIS (monthly)")
    print("=" * 70)
    df["month"] = df["production_date"].dt.to_period("M").astype(str)
    monthly = yield_table(df, "month")
    print(monthly[["lots", "total_units", "yield_pct"]])

    # -----------------------------------------------------------------------
    # 6. EQUIPMENT ANALYSIS
    # -----------------------------------------------------------------------
    print("\n" + "=" * 70)
    print("6. EQUIPMENT ANALYSIS")
    print("=" * 70)
    equipment = yield_table(df, "equipment_id").sort_values("yield_pct")
    print(equipment[["lots", "total_units", "yield_pct", "defect_pct"]])

    overall_yield = 100 * good / total
    below = equipment[equipment["yield_pct"] < overall_yield - 1.0]
    print(f"\nEquipment more than 1 percentage point below overall yield ({overall_yield:.2f}%):")
    print(list(below.index) if len(below) else "  none")

    # Does a weak machine simply run a harder product mix? Compare the share of
    # units that are Power_Amplifier_C (the lowest-yield product) per machine.
    pa_units = df[df["product_id"] == "Power_Amplifier_C"].groupby("equipment_id")["total_units"].sum()
    pa_share = (100 * pa_units / df.groupby("equipment_id")["total_units"].sum()).fillna(0).round(1)
    overall_pa_share = 100 * df.loc[df["product_id"] == "Power_Amplifier_C", "total_units"].sum() / total
    print(f"\nPower_Amplifier_C share of units (all equipment): {overall_pa_share:.1f}%")
    if len(below):
        print("Power_Amplifier_C share of units on the low-yield machines:")
        print(pa_share.loc[below.index].to_string())
    print("  (If a weak machine ran far more of the hard product, product mix could explain part of its low yield.)")

    # -----------------------------------------------------------------------
    # 7. SHIFT ANALYSIS
    # -----------------------------------------------------------------------
    print("\n" + "=" * 70)
    print("7. SHIFT ANALYSIS")
    print("=" * 70)
    shift = yield_table(df, "shift").sort_index()
    shift["share_of_units_pct"] = (100 * shift["total_units"] / shift["total_units"].sum()).round(2)
    print(shift[["lots", "total_units", "share_of_units_pct", "yield_pct", "defect_pct"]])

    return df, product, defects, monthly, equipment, shift


# ---------------------------------------------------------------------------
# RUN THE ANALYSIS (print to screen AND save a copy to reports/eda_results.txt)
# ---------------------------------------------------------------------------
buffer = io.StringIO()
with redirect_stdout(buffer):
    df, product, defects, monthly, equipment, shift = run_analysis()
text_output = buffer.getvalue()
print(text_output)
REPORT_FILE.write_text(text_output, encoding="utf-8")
print(f"Text results saved to: {REPORT_FILE}")

# ---------------------------------------------------------------------------
# CHARTS (saved as PNG files in the visualizations/ folder)
# ---------------------------------------------------------------------------
overall_yield = 100 * df["good_units"].sum() / df["total_units"].sum()

# Chart 1: Yield by product ---------------------------------------------------
fig, ax = plt.subplots(figsize=(8, 5))
product_sorted = product.sort_values("yield_pct")
bars = ax.bar(product_sorted.index, product_sorted["yield_pct"], color=BLUE)
ax.axhline(overall_yield, color=RED, linestyle="--", label=f"Overall yield {overall_yield:.2f}%")
ax.bar_label(bars, fmt="%.2f%%", padding=3)
ax.set_ylim(85, 100)  # axis starts at 85 so small differences are visible
ax.set_title("Yield % by Product")
ax.set_ylabel("Yield (%)  [axis starts at 85]")
ax.legend()
fig.tight_layout()
fig.savefig(CHART_DIR / "01_yield_by_product.png", dpi=150)
plt.close(fig)

# Chart 2: Defects by defect category ----------------------------------------
fig, ax = plt.subplots(figsize=(8, 5))
bars = ax.bar(defects.index, defects["defective_units"], color=RED)
ax.bar_label(bars, labels=[f"{v:,}\n({p:.1f}%)" for v, p in zip(defects["defective_units"], defects["pct_of_defects"])], padding=3)
ax.set_ylim(0, defects["defective_units"].max() * 1.2)
ax.set_title("Defective Units by Defect Type")
ax.set_ylabel("Defective units")
fig.tight_layout()
fig.savefig(CHART_DIR / "02_defects_by_type.png", dpi=150)
plt.close(fig)

# Chart 3: Production trend over time ----------------------------------------
fig, ax1 = plt.subplots(figsize=(9, 5))
ax1.plot(monthly.index, monthly["total_units"], marker="o", color=BLUE, label="Total units")
ax1.set_ylabel("Total units produced", color=BLUE)
ax1.set_ylim(0, monthly["total_units"].max() * 1.2)
ax2 = ax1.twinx()
ax2.plot(monthly.index, monthly["yield_pct"], marker="s", linestyle="--", color=GREY, label="Yield %")
ax2.set_ylabel("Yield (%)", color=GREY)
ax2.set_ylim(90, 100)
ax1.set_title("Monthly Production Volume and Yield")
ax1.set_xlabel("Month")
fig.tight_layout()
fig.savefig(CHART_DIR / "03_production_trend.png", dpi=150)
plt.close(fig)

# Chart 4: Yield by equipment -------------------------------------------------
fig, ax = plt.subplots(figsize=(10, 5))
equipment_sorted = equipment.sort_index()
colors = [RED if y < overall_yield - 1.0 else BLUE for y in equipment_sorted["yield_pct"]]
ax.bar(equipment_sorted.index, equipment_sorted["yield_pct"], color=colors)
ax.axhline(overall_yield, color="black", linestyle="--", label=f"Overall yield {overall_yield:.2f}%")
ax.set_ylim(85, 100)
ax.set_title("Yield % by Equipment (red = more than 1 point below overall)")
ax.set_ylabel("Yield (%)  [axis starts at 85]")
ax.set_xlabel("Equipment")
ax.legend()
plt.setp(ax.get_xticklabels(), rotation=45)
fig.tight_layout()
fig.savefig(CHART_DIR / "04_yield_by_equipment.png", dpi=150)
plt.close(fig)

# Chart 5: Production distribution by shift -----------------------------------
fig, ax = plt.subplots(figsize=(7, 5))
bars = ax.bar(shift.index, shift["total_units"], color=BLUE)
ax.bar_label(bars, labels=[f"{v:,}\n({p:.1f}%)" for v, p in zip(shift["total_units"], shift["share_of_units_pct"])], padding=3)
ax.set_ylim(0, shift["total_units"].max() * 1.2)
ax.set_title("Total Units Produced by Shift")
ax.set_xlabel("Shift")
ax.set_ylabel("Total units")
fig.tight_layout()
fig.savefig(CHART_DIR / "05_production_by_shift.png", dpi=150)
plt.close(fig)

print(f"5 charts saved in: {CHART_DIR}")
