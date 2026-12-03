# Execution Guide - from download to GitHub (19 steps)

> All data is **synthetic**. It is not real Skyworks data. Detailed reference steps (pgAdmin screens, CSV import options, GitHub commands) are in `README.md`; Power BI steps are in `powerbi/README.md`.

**Time needed:** about 3-4 hours the first time (Power BI is the longest part).
**You need:** Windows PC, VS Code, Python 3.10+, PostgreSQL with pgAdmin 4, Power BI Desktop, Git.

---

### STEP 1 - Download and extract the project
Download `Semiconductor_Yield_Analysis.zip`. Right-click it > **Extract All...** and choose a simple location such as `C:\Users\<you>\Documents\`. You should now have a folder `Semiconductor_Yield_Analysis` that contains `README.md`, `data`, `sql`, `python`, and so on.

### STEP 2 - Open the project folder in VS Code
Open VS Code > **File > Open Folder...** > select `Semiconductor_Yield_Analysis` (the folder that directly contains `README.md`). Click **Yes, I trust the authors** if asked. Open the terminal with **Terminal > New Terminal** (it should show PowerShell and the project path).

### STEP 3 - Create and activate a virtual environment
A virtual environment keeps this project's Python packages separate from everything else.

```powershell
python -m venv venv
venv\Scripts\activate
```
`(venv)` should appear at the start of the line. If PowerShell blocks the script, run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` and activate again. If `python` is not found, reinstall Python from python.org and tick **Add python.exe to PATH**.

### STEP 4 - Install dependencies
```powershell
pip install -r requirements.txt
```
This installs pandas, numpy, matplotlib and ipykernel (for the notebook).

### STEP 5 - Inspect the dataset
In VS Code's Explorer open `data/semiconductor_yield_data.csv`. Look at the 10 columns and about 500 rows. Note the formula `good_units + defective_units = total_units`, and that `defect_type` can be `None` (a lot with zero defects). Optionally open `semiconductor_yield_data_dirty.csv` to see what bad data looks like.

### STEP 6 - Open PostgreSQL and pgAdmin
Start menu > **pgAdmin 4**. Expand **Servers > PostgreSQL**, enter your `postgres` password. If PostgreSQL is not installed, follow README section 8.1.

### STEP 7 - Create the `skyworks_analytics` database
Right-click **Databases > Create > Database...**, name it `skyworks_analytics`, click **Save**. (README 8.3.)

### STEP 8 - Create the `semiconductor_yield` table
Select the database > **Tools > Query Tool** > open `sql/01_create_table.sql` > press **F5**. You should see `rows_in_table = 0`. (README 8.4.)

### STEP 9 - Import the CSV into PostgreSQL
Right-click the table `semiconductor_yield` > **Import/Export Data...** > **Import** > pick `data/semiconductor_yield_data.csv` > Format `csv` > Options tab **Header = ON**, Delimiter `,` > **OK**. (README 8.5, including fixes for common errors.)

### STEP 10 - Verify the imported records
In the Query Tool run:
```sql
SELECT COUNT(*) FROM semiconductor_yield;   -- 500
SELECT SUM(total_units), SUM(good_units), SUM(defective_units) FROM semiconductor_yield;  -- 381004, 361635, 19369
```

### STEP 11 - Execute the SQL analysis queries
Open `sql/02_analysis_queries.sql`. Highlight one query at a time and press **F5**. Read the comments above each query (purpose, concepts, business question, how to interpret). Write down 3-4 results you find interesting (e.g. lowest-yield product, lowest-yield machines). They should match the Python results in Step 13.

### STEP 12 - Run the Python data-cleaning script
```powershell
python python/data_cleaning.py
```
Expected: all quality checks show 0 problems, "Rows at end: 500", and `data/semiconductor_yield_cleaned.csv` is saved. Then try the practice file:
```powershell
python python/data_cleaning.py data/semiconductor_yield_data_dirty.csv
```
Expected: 502 rows in, 493 out, with each removal reason listed.

### STEP 13 - Run the exploratory data analysis script
```powershell
python python/exploratory_data_analysis.py
```
Expected: printed analysis (overall yield 94.92%), 5 PNG charts in `visualizations/`, and `reports/eda_results.txt`. Open the PNG files in VS Code to see them.

### STEP 14 - Run the Jupyter Notebook
Open `notebooks/semiconductor_yield_analysis.ipynb` > **Select Kernel** (top right) > choose the `venv` Python > **Run All**. Every cell should succeed. Install the **Jupyter** extension if VS Code asks. Read the markdown text between the cells - it explains each step.

### STEP 15 - Import the dataset into Power BI
Open Power BI Desktop and follow `powerbi/README.md`, Parts 0-1: **Get data > Text/CSV > Transform Data**, check data types, rename the table to `semiconductor_yield`, **Close & Apply**.

### STEP 16 - Build the dashboard
Follow `powerbi/README.md`, Parts 2-8: 5 measures, 1 calculated column, 4 KPI cards, 5 charts, 4 slicers, formatting. Save as `powerbi/Semiconductor_Yield_Dashboard.pbix` and save a screenshot as `visualizations/powerbi_dashboard.png`.

### STEP 17 - Interpret the results
Check your dashboard against `powerbi/README.md` Part 9 (e.g. Total Units 381,004; Yield 94.92%). Then read `reports/project_summary.md` and practise explaining, in your own words:
- what you **observed** (facts in the data), and
- what you only **hypothesise** (ideas to investigate, not proven).

Remember that this data is synthetic and its differences were built in, so say "the dashboard would let an engineer *start* looking at..." rather than "I discovered the cause of...".

### STEP 18 - Document the project
Add your Power BI screenshot, your name, and a one-line description to `README.md` if you want. Add your own 3-5 bullet "What I learned" list. Keep the **synthetic data** statement.

### STEP 19 - Upload the project to GitHub
Follow `README.md` section 16 (create repository, `git init`, `git add .`, `git commit`, `git remote add origin`, `git push`).

---

## Final verification checklist

Tick each box when it works.

**Setup**
- [ ] Project folder opens in VS Code and `README.md` is at the top level
- [ ] `(venv)` shows in the terminal and `pip install -r requirements.txt` finished without errors

**PostgreSQL**
- [ ] Database `skyworks_analytics` exists
- [ ] Table `semiconductor_yield` exists and `SELECT COUNT(*)` returns **500**
- [ ] Totals are **381,004 / 361,635 / 19,369**
- [ ] SQL Q4 returns overall yield **94.92** and Q5 returns defect **5.08**
- [ ] Q6 shows Filter_D 97.70 (best) and Power_Amplifier_C 91.41 (lowest)
- [ ] Q15 ranks EQ-10 first (96.54) and EQ-07 last (92.05)

**Python**
- [ ] `data_cleaning.py` ends with "All checks passed." and creates `semiconductor_yield_cleaned.csv`
- [ ] The dirty-file run goes 502 -> 493 rows
- [ ] `exploratory_data_analysis.py` creates 5 PNG files and `reports/eda_results.txt`
- [ ] Python and SQL show the **same** yields

**Notebook**
- [ ] "Run All" completes with no red error messages and shows 5 charts

**Power BI**
- [ ] 4 cards, 5 charts and 4 slicers are on the page
- [ ] Card values match the checklist table in `powerbi/README.md` Part 9
- [ ] Selecting Power_Amplifier_C in the Product slicer gives 93,790 units and 91.41% yield

**Documentation / GitHub**
- [ ] `reports/project_summary.md` reviewed; you can explain observation vs hypothesis
- [ ] Repository is on GitHub and files are visible; the repo says the data is synthetic

---

## How to present this project in an interview

### 30-second pitch
"I built an end-to-end analytics project on synthetic semiconductor manufacturing data - 500 production lots across four products, twelve machines and three shifts. I cleaned and validated the data in Python, loaded it into PostgreSQL, wrote 18 SQL queries including window functions, did exploratory analysis in Pandas, and built a Power BI dashboard with KPIs, slicers and five charts. The aim was to practise how a data analyst would find where a factory is losing yield and what to investigate first. The data is synthetic, so I treated the findings as practice, not real conclusions."

### 2-minute walkthrough (follow the pipeline)
1. **Problem:** where are we losing good units - by product, stage, machine, shift, defect type?
2. **Data:** 10 columns, one row per lot; checked totals add up, no negatives, valid dates; built a dirty copy to practise cleaning.
3. **SQL:** yield by product/stage/machine/shift; `RANK()` to rank machines, including `PARTITION BY product`.
4. **Python:** cleaning script plus EDA with 5 charts; cross-checked Pandas against SQL.
5. **Power BI:** KPI cards, charts, slicers, and DAX measures; verified the dashboard against SQL totals.
6. **Insights:** lowest-yield product and machines, biggest defect category - stated as observations, with hypotheses clearly labelled.
7. **Limitations / next steps:** synthetic data, no significance tests, effects not separated.

### Questions you may be asked (with short answers)
- **Why `SUM(good)/SUM(total)` and not the average of lot yields?** Averaging percentages gives a 300-unit lot the same weight as a 1,200-unit lot. Summing units first weights each lot by size. In this data the two differ slightly (94.92% units-weighted vs 94.98% simple lot average).
- **What does `RANK()` do and how is it different from `ROW_NUMBER()`?** `RANK()` gives tied values the same rank and skips the next numbers; `ROW_NUMBER()` always gives unique numbers. `PARTITION BY` restarts the ranking for each group.
- **How did you check data quality?** Missing values, duplicates, negative or zero counts, `good + defective = total`, invalid dates, inconsistent text. The database also enforces rules with `CHECK` constraints.
- **Does the lowest-yield machine have a problem?** It is a *signal*, not proof. I checked it was lower across all products it ran and that it was not just running the hardest product, but I would still look at maintenance logs and test statistical significance.
- **Is correlation causation?** No - shift or machine differences might come from lot mix or chance; I labelled them hypotheses.
- **What would you do with real data?** Confirm definitions with engineers, add process parameters and maintenance data, run significance tests, build control charts, and automate refresh from the database.
- **Be honest about the data:** "It is synthetic with differences built in, so the exercise shows my method, not discoveries about a real fab." Interviewers value this honesty.

### Resume bullets (adjust to what you did)
- Built an end-to-end semiconductor yield analytics project (PostgreSQL, SQL, Python/Pandas, Power BI) on a 500-lot synthetic manufacturing dataset.
- Wrote 18 analytical SQL queries (aggregation, CTEs, `RANK()` window functions) and validated results against Pandas.
- Developed a data-validation and cleaning pipeline; designed a Power BI dashboard with KPI cards, DAX measures and slicers.
