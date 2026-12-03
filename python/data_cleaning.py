"""
data_cleaning.py
----------------
Checks and cleans the semiconductor yield dataset using Pandas.

What this script does:
    1. Reads the CSV file
    2. Shows dataset information
    3. Checks missing values, duplicates, invalid counts and bad dates
    4. Fixes simple problems (extra spaces, wrong letter case)
    5. Removes rows that cannot be trusted
    6. Saves the result to data/semiconductor_yield_cleaned.csv

How to run (from the project folder, with the virtual environment active):
    python python/data_cleaning.py
        -> cleans data/semiconductor_yield_data.csv  (the main dataset)

    python python/data_cleaning.py data/semiconductor_yield_data_dirty.csv
        -> practice run on the dataset that has deliberate problems
           (saves data/semiconductor_yield_data_dirty_cleaned.csv)

NOTE: The data is SYNTHETIC. It is not real Skyworks data.
"""

import sys
from pathlib import Path

import pandas as pd

# ---------------------------------------------------------------------------
# File locations (built from this file's location, so they work on any PC)
# ---------------------------------------------------------------------------
PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_INPUT = PROJECT_ROOT / "data" / "semiconductor_yield_data.csv"

# If the user passes a file name on the command line, use it
if len(sys.argv) > 1:
    input_file = Path(sys.argv[1])
    if not input_file.is_absolute():
        input_file = PROJECT_ROOT / input_file
    # Practice runs save to their own file so the main cleaned file is not overwritten
    OUTPUT_FILE = PROJECT_ROOT / "data" / f"{input_file.stem}_cleaned.csv"
else:
    input_file = DEFAULT_INPUT
    OUTPUT_FILE = PROJECT_ROOT / "data" / "semiconductor_yield_cleaned.csv"

VALID_PRODUCTS = ["RF_Module_A", "RF_Module_B", "Power_Amplifier_C", "Filter_D"]
VALID_STAGES = ["Lithography", "Etching", "Deposition", "Packaging", "Testing"]
VALID_DEFECTS = ["Particle", "Scratch", "Alignment", "Electrical", "None"]
VALID_SHIFTS = ["A", "B", "C"]
COUNT_COLUMNS = ["total_units", "good_units", "defective_units"]


def section(title):
    """Print a heading so the output is easy to read."""
    print("\n" + "=" * 70)
    print(title)
    print("=" * 70)


# ---------------------------------------------------------------------------
# 1. READ THE CSV
# ---------------------------------------------------------------------------
section("1. READING THE DATA")
print(f"Input file : {input_file}")

# IMPORTANT: keep_default_na=False stops Pandas from turning the TEXT "None"
# (a valid defect_type) into a missing value. Only truly empty cells are missing.
df = pd.read_csv(input_file, keep_default_na=False, na_values=[""])
rows_at_start = len(df)
print(f"Rows read  : {rows_at_start}")

# ---------------------------------------------------------------------------
# 2. DATASET INFORMATION
# ---------------------------------------------------------------------------
section("2. DATASET INFORMATION")
print(df.head())
print("\nShape (rows, columns):", df.shape)
print("\nColumn types:")
print(df.dtypes)

# ---------------------------------------------------------------------------
# 3. QUALITY CHECKS (BEFORE CLEANING)
# ---------------------------------------------------------------------------
section("3. DATA QUALITY CHECKS (before cleaning)")

# 3a. Missing values
missing = df.isna().sum()
print("Missing values per column:")
print(missing[missing > 0] if missing.sum() > 0 else "  none")

# 3b. Duplicate rows
duplicate_rows = df.duplicated().sum()
duplicate_lots = df["lot_id"].duplicated().sum()
print(f"\nExact duplicate rows : {duplicate_rows}")
print(f"Repeated lot_id      : {duplicate_lots}")

# 3c. Count columns must be numbers
for col in COUNT_COLUMNS:
    df[col] = pd.to_numeric(df[col], errors="coerce")  # bad text becomes NaN
bad_numbers = df[COUNT_COLUMNS].isna().any(axis=1).sum()
print(f"\nRows with non-numeric counts : {bad_numbers}")

# 3d. Production count validation
negative_counts = (df[COUNT_COLUMNS] < 0).any(axis=1).sum()
zero_total = (df["total_units"] == 0).sum()
mismatch = (df["good_units"] + df["defective_units"] != df["total_units"]).sum()
print(f"Rows with negative counts    : {negative_counts}")
print(f"Rows with total_units = 0    : {zero_total}")
print(f"Rows where good + defective != total : {mismatch}")

# 3e. Dates
parsed_dates = pd.to_datetime(df["production_date"], format="%Y-%m-%d", errors="coerce")
bad_dates = parsed_dates.isna() & df["production_date"].notna()
print(f"Rows with invalid dates      : {bad_dates.sum()}")

# ---------------------------------------------------------------------------
# 4. SIMPLE CLEANING (fix what can safely be fixed)
# ---------------------------------------------------------------------------
section("4. CLEANING")

# 4a. Remove extra spaces from all text columns
text_columns = ["lot_id", "product_id", "process_stage", "equipment_id", "defect_type", "shift"]
for col in text_columns:
    df[col] = df[col].str.strip()

# 4b. Fix letter case using the list of valid names
#     Example: "rf_module_a " -> "RF_Module_A"
def standardise(series, valid_values):
    lookup = {value.lower(): value for value in valid_values}
    return series.str.lower().map(lookup).fillna(series)  # unknown names stay as they are

df["product_id"] = standardise(df["product_id"], VALID_PRODUCTS)
df["process_stage"] = standardise(df["process_stage"], VALID_STAGES)
df["defect_type"] = standardise(df["defect_type"], VALID_DEFECTS)
df["shift"] = df["shift"].str.upper()
df["equipment_id"] = df["equipment_id"].str.upper()

# 4c. Convert production_date to a real date type
df["production_date"] = pd.to_datetime(df["production_date"], format="%Y-%m-%d", errors="coerce")

# ---------------------------------------------------------------------------
# 5. REMOVE ROWS THAT CANNOT BE TRUSTED
# ---------------------------------------------------------------------------
# Each step removes some rows and we print how many, so nothing happens silently.
removal_log = []


def remove_rows(bad_mask, reason):
    """Drop rows where bad_mask is True and record how many were dropped."""
    global df
    count = int(bad_mask.sum())
    removal_log.append((reason, count))
    df = df[~bad_mask]


remove_rows(df.duplicated(), "exact duplicate rows")
remove_rows(df.isna().any(axis=1), "rows with missing or invalid values (incl. bad dates)")
remove_rows((df[COUNT_COLUMNS] < 0).any(axis=1), "rows with negative counts")
remove_rows(df["total_units"] <= 0, "rows with total_units <= 0")
remove_rows(df["good_units"] + df["defective_units"] != df["total_units"],
            "rows where good + defective != total")
remove_rows(~df["product_id"].isin(VALID_PRODUCTS), "rows with unknown product")
remove_rows(~df["process_stage"].isin(VALID_STAGES), "rows with unknown process stage")
remove_rows(~df["defect_type"].isin(VALID_DEFECTS), "rows with unknown defect type")
remove_rows(~df["shift"].isin(VALID_SHIFTS), "rows with unknown shift")
remove_rows(df["lot_id"].duplicated(), "rows with a repeated lot_id")

# A lot with zero defective units should say defect_type = "None"
inconsistent_none = ((df["defective_units"] == 0) & (df["defect_type"] != "None")) | \
                    ((df["defective_units"] > 0) & (df["defect_type"] == "None"))
remove_rows(inconsistent_none, "rows where defect_type disagrees with defective_units")

for reason, count in removal_log:
    print(f"  Removed {count:>3}  {reason}")

# Whole-number columns should be integers again after cleaning
for col in COUNT_COLUMNS:
    df[col] = df[col].astype(int)

df = df.sort_values(["production_date", "lot_id"]).reset_index(drop=True)

# ---------------------------------------------------------------------------
# 6. CHECK AGAIN AND SAVE
# ---------------------------------------------------------------------------
section("5. FINAL CHECK")
assert df.isna().sum().sum() == 0, "There are still missing values"
assert (df["total_units"] > 0).all(), "total_units must be > 0"
assert (df["good_units"] + df["defective_units"] == df["total_units"]).all()
print("All checks passed.")
print(f"Rows at start : {rows_at_start}")
print(f"Rows at end   : {len(df)}")
print(f"Rows removed  : {rows_at_start - len(df)}")
print(f"Date range    : {df['production_date'].min().date()}  to  {df['production_date'].max().date()}")

# Save dates as plain YYYY-MM-DD text so PostgreSQL and Power BI read them easily
df.to_csv(OUTPUT_FILE, index=False, date_format="%Y-%m-%d")
print(f"\nCleaned data saved to: {OUTPUT_FILE}")
