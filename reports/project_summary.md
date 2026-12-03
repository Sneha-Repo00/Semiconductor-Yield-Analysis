# Project Summary - Semiconductor Yield Analysis

> **Data note:** all data is **synthetic** (randomly generated for learning). It is **not** real Skyworks data, and nothing here describes any real manufacturing process.
> Every number below was produced by running the project's SQL queries and Python scripts on `data/semiconductor_yield_data.csv` (500 lots, 2025-01-01 to 2025-06-30). The SQL results were cross-checked against Pandas and they agree.

## 1. Scope

| Item | Value |
|---|---|
| Lots analysed | 500 |
| Total units | 381,004 |
| Good units | 361,635 |
| Defective units | 19,369 |
| **Overall yield** | **94.92%** |
| **Overall defect rate** | **5.08%** |

Yield % = SUM(good_units) / SUM(total_units) x 100. Grouped yields always add units first and then divide (never an average of lot percentages).

## 2. Data quality

The main dataset passed every check: no missing values, no duplicates, no negative counts, `total_units` always above zero, `good_units + defective_units = total_units` on every row, and all dates valid. 29 lots have zero defective units and `defect_type = None`.
A separate file, `semiconductor_yield_data_dirty.csv`, contains deliberate problems to practise cleaning: running the cleaning script on it takes 502 rows down to 493.

## 3. Observations (facts measured in the data)

**Products**

| Product | Lots | Yield % | Defect % |
|---|---|---|---|
| Filter_D | 106 | 97.70 | 2.30 |
| RF_Module_A | 139 | 96.32 | 3.68 |
| RF_Module_B | 134 | 94.60 | 5.40 |
| Power_Amplifier_C | 121 | 91.41 | 8.59 |

- Power_Amplifier_C makes up 24.6% of units but 41.6% of all defective units.

**Process stages (lowest yield first):** Lithography 93.42%, Etching 94.37%, Deposition 95.28%, Packaging 95.84%, Testing 95.85%.

**Defect types (share of defective units in lots with a recorded defect type):** Particle 40.1%, Alignment 24.1%, Electrical 20.6%, Scratch 15.3%. Particle and Alignment together account for 64.1% of the defective units.
Within Power_Amplifier_C, Particle (38.4%) and Alignment (28.1%) are also the largest categories.

**Equipment**

- EQ-07 has the lowest yield at 92.05% (35 lots), followed by EQ-03 at 93.19% (34 lots). The best is EQ-10 at 96.54% (39 lots).
- These two machines handle 14.1% of units but produce 20.6% of defective units.
- Both are below the yield of the other ten machines **for every product** they ran (e.g. on Power_Amplifier_C: EQ-07 82.86% and EQ-03 84.58%, versus 92.11% on the other ten machines).
- They do **not** run an unusually large share of the hardest product (Power_Amplifier_C is 13.1% of EQ-07's units and 16.3% of EQ-03's, versus 24.6% overall), so product mix alone does not explain their lower yield.

**Time:** monthly yield stays within a narrow band, from 94.48% (May) to 95.21% (March). Volume is highest in January (79,088 units) and lowest in February (52,783 units).
There is no clear upward or downward yield trend.

**Shifts**

| Shift | Total units | Yield % |
|---|---|---|
| A | 129,948 | 95.64 |
| B | 139,003 | 94.77 |
| C | 112,053 | 94.26 |

Shift C has the lowest yield, 1.4 percentage points below Shift A.

## 4. Hypotheses (ideas to test - NOT established by this data)

1. **Product complexity:** Power_Amplifier_C may be inherently harder to manufacture. Process-complexity and design data would be needed.
2. **Equipment condition:** EQ-07 and EQ-03 may need maintenance or recalibration. Maintenance logs, sensor data and downtime records would help confirm this.
3. **Lithography:** the lower yield at this stage may point to a sensitive process step. Stage-level parameters would be needed.
4. **Particle defects:** the largest category could be a contamination (cleanliness) issue. Cleanroom and particle-count data would test this.
5. **Shift C:** its lower yield could reflect staffing, handovers, environment or just lot mix. Comparing similar lots across shifts would be needed.

Correlation is not causation: a pattern here shows an association, not a cause.

## 5. Possible quality-improvement opportunities

1. Start a root-cause review for **Power_Amplifier_C**, the product with the largest share of lost units.
2. Inspect **EQ-07** and **EQ-03** first, since together they account for a disproportionate share (20.6%) of defective units.
3. Prioritise **Particle** defects, the biggest category (for example, contamination-control checks).
4. Review **Lithography** settings and monitoring.
5. Compare Shift C practices with Shift A, after controlling for product and stage mix.

## 6. Limitations

- **The data is synthetic.** The generator deliberately gave products, machines, stages and shifts different defect tendencies, so patterns like these are expected here. In real data they would need to be discovered and validated rather than assumed.
- **No statistical significance testing** was done; differences of about one percentage point (such as between shifts) might be partly random, especially with 27-52 lots per machine.
- Product, stage, machine and shift effects were **not separated** from each other (no multivariate analysis).
- Each lot records only **one defect category**, so lots with several defect causes are simplified.
- No cost, cycle-time, wafer-level or sensor data is included.
- A 6-month window is too short to judge seasonality.

## 7. Suggested next steps

Test the differences statistically (for example, chi-square or proportion tests), add a control chart for yield over time, break results down by product x stage x machine, and bring in maintenance and process-parameter data.
