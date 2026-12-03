# Visualizations

This folder holds the 5 charts that `python/exploratory_data_analysis.py` creates (PNG images).

| File | What it shows |
|---|---|
| `01_yield_by_product.png` | Yield % for each product, with the overall yield as a dashed line |
| `02_defects_by_type.png` | Defective units by defect category (with % of all defective units) |
| `03_production_trend.png` | Monthly production volume (line) and yield % (dashed line) |
| `04_yield_by_equipment.png` | Yield % for EQ-01 to EQ-12; red bars are more than 1 percentage point below overall yield |
| `05_production_by_shift.png` | Total units produced by shift A, B and C |

## How to recreate the charts

From the project folder, with the virtual environment active:

```powershell
python python/exploratory_data_analysis.py
```

The charts are overwritten each time the script runs.

Note: the bar charts for yield start the vertical axis at 85% so that small differences are visible. The axis label says so. Always look at the axis when reading a chart.

All charts are based on **synthetic** data (not real Skyworks data). The Power BI dashboard screenshot can be saved in this folder too (for example `powerbi_dashboard.png`).
