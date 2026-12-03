"""
generate_dataset.py
-------------------
Creates the SYNTHETIC semiconductor production dataset used in this project.

IMPORTANT: All values are randomly generated. This is NOT real Skyworks data.

Outputs (inside the data/ folder):
    semiconductor_yield_data.csv        -> clean, valid dataset (500 rows) used for the project
    semiconductor_yield_data_dirty.csv  -> same data with deliberately injected quality
                                           problems, only for practising data cleaning

The random seed is fixed, so running this script again gives the same files.
You do NOT need to run this script - the CSV files are already included.
"""

from pathlib import Path

import numpy as np
import pandas as pd

SEED = 42
N_ROWS = 500

# Project root = parent of the "python" folder this file lives in
PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"

rng = np.random.default_rng(SEED)

# ---------------------------------------------------------------------------
# Settings that make the synthetic data behave "realistically"
# ---------------------------------------------------------------------------
# Base defect rate per product (lower = better yield)
PRODUCT_DEFECT_RATE = {
    "RF_Module_A": 0.035,
    "RF_Module_B": 0.055,
    "Power_Amplifier_C": 0.080,   # hardest product to make
    "Filter_D": 0.025,            # easiest product to make
}
PRODUCTS = list(PRODUCT_DEFECT_RATE)
PRODUCT_WEIGHTS = [0.30, 0.25, 0.25, 0.20]

# Defect-rate multiplier per process stage
STAGE_MULTIPLIER = {
    "Lithography": 1.20,
    "Etching": 1.10,
    "Deposition": 1.00,
    "Packaging": 0.85,
    "Testing": 0.75,
}
STAGES = list(STAGE_MULTIPLIER)

# Defect-rate multiplier per equipment (EQ-07 and EQ-03 are weaker, EQ-10 is strong)
EQUIPMENT_IDS = [f"EQ-{i:02d}" for i in range(1, 13)]
EQUIPMENT_MULTIPLIER = {eq: 1.0 for eq in EQUIPMENT_IDS}
EQUIPMENT_MULTIPLIER.update({"EQ-07": 1.80, "EQ-03": 1.40, "EQ-10": 0.70, "EQ-05": 0.85})

# Defect-rate multiplier per shift (night shift slightly worse)
SHIFT_MULTIPLIER = {"A": 0.95, "B": 1.00, "C": 1.15}
SHIFTS = list(SHIFT_MULTIPLIER)
SHIFT_WEIGHTS = [0.36, 0.34, 0.30]

# Chance that a lot has ZERO defective units (these lots get defect_type = "None").
# Easier products have more perfect lots.
PERFECT_LOT_CHANCE = {
    "RF_Module_A": 0.08,
    "RF_Module_B": 0.05,
    "Power_Amplifier_C": 0.02,
    "Filter_D": 0.12,
}

# How often each defect category appears (when a row has defects)
DEFECT_TYPES = ["Particle", "Scratch", "Alignment", "Electrical"]
DEFECT_WEIGHTS = [0.38, 0.17, 0.22, 0.23]

# ---------------------------------------------------------------------------
# Build the records
# ---------------------------------------------------------------------------
dates = pd.date_range("2025-01-01", "2025-06-30", freq="D")
# Weekdays are more likely than weekends
date_weights = np.array([0.4 if d.dayofweek >= 5 else 1.0 for d in dates])
date_weights = date_weights / date_weights.sum()
chosen_dates = np.sort(rng.choice(np.arange(len(dates)), size=N_ROWS, p=date_weights))

rows = []
for i in range(N_ROWS):
    product = str(rng.choice(PRODUCTS, p=PRODUCT_WEIGHTS))
    stage = str(rng.choice(STAGES))
    equipment = str(rng.choice(EQUIPMENT_IDS))
    shift = str(rng.choice(SHIFTS, p=SHIFT_WEIGHTS))
    total_units = int(rng.integers(300, 1201))

    rate = (
        PRODUCT_DEFECT_RATE[product]
        * STAGE_MULTIPLIER[stage]
        * EQUIPMENT_MULTIPLIER[equipment]
        * SHIFT_MULTIPLIER[shift]
        * rng.normal(1.0, 0.15)          # random lot-to-lot noise
    )
    rate = float(np.clip(rate, 0.002, 0.40))

    defective = int(rng.binomial(total_units, rate))
    if rng.random() < PERFECT_LOT_CHANCE[product]:
        defective = 0                     # a perfect lot
    good = total_units - defective

    if defective == 0:
        defect_type = "None"
    else:
        defect_type = str(rng.choice(DEFECT_TYPES, p=DEFECT_WEIGHTS))

    rows.append(
        {
            "lot_id": f"LOT-{1001 + i}",
            "product_id": product,
            "production_date": dates[chosen_dates[i]].strftime("%Y-%m-%d"),
            "process_stage": stage,
            "equipment_id": equipment,
            "total_units": total_units,
            "good_units": good,
            "defective_units": defective,
            "defect_type": defect_type,
            "shift": shift,
        }
    )

df = pd.DataFrame(rows)

# ---------------------------------------------------------------------------
# Safety checks on the clean dataset
# ---------------------------------------------------------------------------
assert len(df) == N_ROWS
assert (df["total_units"] > 0).all()
assert (df["good_units"] >= 0).all() and (df["defective_units"] >= 0).all()
assert (df["good_units"] + df["defective_units"] == df["total_units"]).all()
assert df["lot_id"].is_unique

DATA_DIR.mkdir(exist_ok=True)
df.to_csv(DATA_DIR / "semiconductor_yield_data.csv", index=False)
print(f"Saved clean dataset: {len(df)} rows")

# ---------------------------------------------------------------------------
# Dirty copy (for practising cleaning only)
# ---------------------------------------------------------------------------
dirty = df.copy().astype(object)

# 1. Missing values
dirty.loc[10, "equipment_id"] = np.nan
dirty.loc[25, "shift"] = np.nan
dirty.loc[40, "defect_type"] = np.nan
# 2. Inconsistent text (extra spaces / wrong case)
dirty.loc[55, "product_id"] = "rf_module_a "
dirty.loc[70, "process_stage"] = " etching"
dirty.loc[85, "shift"] = "b"
# 3. Count that does not add up
dirty.loc[100, "good_units"] = int(dirty.loc[100, "good_units"]) + 25
# 4. Negative count
dirty.loc[115, "defective_units"] = -5
# 5. Zero total units
dirty.loc[130, "total_units"] = 0
# 6. Invalid date text
dirty.loc[145, "production_date"] = "2025-13-45"
# 7. Duplicate rows (exact copies of two existing rows)
dirty = pd.concat([dirty, dirty.iloc[[160, 175]]], ignore_index=True)

dirty.to_csv(DATA_DIR / "semiconductor_yield_data_dirty.csv", index=False)
print(f"Saved dirty practice dataset: {len(dirty)} rows")
