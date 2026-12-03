# Semiconductor Yield Analysis Dashboard

A beginner-friendly data analytics project that analyses **synthetic** semiconductor manufacturing data to understand production **yield, defects, trends, product performance and equipment performance**, using SQL (PostgreSQL), Python (Pandas), Jupyter and Power BI.

> **Important:** every value in this project is **synthetic** (randomly generated for learning). It is **not** real Skyworks data, and it does not describe any real company's manufacturing process. This project was built to prepare for a Data Analytics internship.

**Start here:** follow [`EXECUTION_GUIDE.md`](EXECUTION_GUIDE.md) for the 19-step walkthrough, a verification checklist and interview tips. This README holds the reference details.

---

## 1. Project overview

500 production lots (Jan-Jun 2025) with units produced, good units, defective units, defect category, product, process stage, machine and shift. The project cleans and validates the data, loads it into PostgreSQL, answers business questions with SQL, explores it with Python, and presents it in a Power BI dashboard.

## 2. Business problem

A manufacturing quality team needs to know where units are being lost. Which products, process stages, machines or shifts have lower yield? Which defect types matter most? Is yield changing over time? Where should engineers look first?

## 3. Objectives

1. Calculate overall yield and defect rates correctly (sum of units, never an average of percentages).
2. Compare yield by product, process stage, equipment and shift.
3. Identify the most common defect categories and the lots with the highest defect counts.
4. Examine production volume and yield over time.
5. Build a clear Power BI dashboard and write up findings, separating **observations** from **hypotheses**.

## 4. Tools and technologies

PostgreSQL + pgAdmin 4 (SQL) | Python 3, Pandas, NumPy, Matplotlib | Jupyter Notebook (VS Code) | Power BI Desktop | Git and GitHub | VS Code on Windows

## 5. Dataset description

File: `data/semiconductor_yield_data.csv` - 500 rows, 10 columns, no missing or invalid values.

| Column | Description | Example |
|---|---|---|
| lot_id | Unique lot identifier | LOT-1001 |
| product_id | RF_Module_A, RF_Module_B, Power_Amplifier_C, Filter_D | Filter_D |
| production_date | Date (YYYY-MM-DD), 2025-01-01 to 2025-06-30 | 2025-03-14 |
| process_stage | Lithography, Etching, Deposition, Packaging, Testing | Etching |
| equipment_id | EQ-01 to EQ-12 | EQ-07 |
| total_units | Units in the lot (always > 0) | 1066 |
| good_units | Units that passed | 963 |
| defective_units | Units that failed | 103 |
| defect_type | Particle, Scratch, Alignment, Electrical, or `None` (no defects) | Particle |
| shift | A, B or C | C |

Rules that hold on every row: `good_units + defective_units = total_units`, no negative counts, valid dates.

Other data files:
- `data/semiconductor_yield_cleaned.csv` - output of the cleaning script (identical in content to the main file, because the main file is already valid).
- `data/semiconductor_yield_data_dirty.csv` - a copy with **deliberate** problems (missing values, duplicates, bad text, wrong totals, invalid date) to practise data cleaning. Not used for the SQL or the dashboard.

How the data was made: `python/generate_dataset.py` (fixed random seed 42) gives each product, stage, machine and shift a different underlying defect tendency, plus random lot-to-lot noise. **That means the differences you find were built in on purpose** - fine for practising analysis, but with real data you would have to *discover and validate* them. You do not need to run the generator; the CSV is included.

## 6. Folder structure

```
Semiconductor_Yield_Analysis/
|-- README.md                       <- this file
|-- EXECUTION_GUIDE.md              <- 19 steps, checklist, interview tips
|-- requirements.txt
|-- .gitignore
|-- data/
|   |-- semiconductor_yield_data.csv          (main dataset, 500 rows)
|   |-- semiconductor_yield_cleaned.csv       (created by data_cleaning.py)
|   `-- semiconductor_yield_data_dirty.csv    (practice file with problems)
|-- sql/
|   |-- 01_create_table.sql
|   `-- 02_analysis_queries.sql               (18 queries, all explained)
|-- python/
|   |-- generate_dataset.py                   (optional: how the data was made)
|   |-- data_cleaning.py
|   `-- exploratory_data_analysis.py
|-- notebooks/
|   `-- semiconductor_yield_analysis.ipynb
|-- visualizations/                           (5 charts + README)
|-- powerbi/
|   `-- README.md                             (dashboard build guide + DAX)
`-- reports/
    |-- project_summary.md                    (findings, observations vs hypotheses)
    `-- eda_results.txt                       (saved output of the EDA script)
```

## 7. Python setup (Windows PowerShell)

You need **Python 3.10 or newer** (check with `python --version`). Open the project folder in VS Code (**File > Open Folder**), then open a terminal (**Terminal > New Terminal**) and run:

```powershell
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

If PowerShell says "running scripts is disabled", run this once in that terminal and activate again:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
venv\Scripts\activate
```

You know it worked when `(venv)` appears at the start of the terminal line.

## 8. Database setup (PostgreSQL + pgAdmin 4)

### 8.1 Install PostgreSQL (skip if already installed)
1. Download the Windows installer from the PostgreSQL website (EDB installer).
2. Run it; keep all default components ticked (this includes **pgAdmin 4**).
3. When asked, choose a **password** for the `postgres` user and **write it down**. Keep the default port **5432**.
4. Finish the installer (you can skip Stack Builder).

### 8.2 Open pgAdmin and connect
1. Start menu > **pgAdmin 4**. (Set a master password if asked - this is only for pgAdmin itself.)
2. In the left tree expand **Servers**, then click **PostgreSQL 16** (your version number may differ).
3. Enter the `postgres` password from the installer. A green/active server means you are connected.

### 8.3 Create the database
1. Right-click **Databases** > **Create** > **Database...**
2. **Database:** `skyworks_analytics` > **Save**.
3. Expand **Databases** and confirm `skyworks_analytics` appears.

(SQL alternative: open Query Tool on the default `postgres` database and run `CREATE DATABASE skyworks_analytics;`)

### 8.4 Create the table
1. Click `skyworks_analytics` in the tree to select it.
2. **Tools > Query Tool** (or the SQL icon).
3. Click the **folder icon (Open File)** and open `sql/01_create_table.sql` (or paste its contents).
4. Press **F5** (or the Play button). You should see *Query returned successfully* and, at the bottom, a result with `rows_in_table = 0`.

### 8.5 Import the CSV with pgAdmin (very simple steps)
1. In the left tree: `skyworks_analytics` > **Schemas** > **public** > **Tables**. If you do not see `semiconductor_yield`, right-click **Tables** > **Refresh**.
2. Right-click **semiconductor_yield** > **Import/Export Data...**
3. Switch the toggle to **Import**.
4. **Filename:** click the **...** button, browse to `Semiconductor_Yield_Analysis\data\semiconductor_yield_data.csv`. (If the file is not shown, change the file-type filter at the bottom right to **All Files**.)
5. **Format:** `csv`. **Encoding:** `UTF8`.
6. Open the **Options** tab:
   - **Header:** switch **ON** (the first line contains column names - very important).
   - **Delimiter:** `,` (comma).
   - Leave the other options as they are.
7. Open the **Columns** tab and make sure all 10 columns are listed in the same order as the CSV (this is the default).
8. Click **OK**. A pop-up in the bottom-right says *Import/Export ... Successfully completed* (click **More details** if you want to see the row count).

**If the import fails:**
- `invalid input syntax for type integer: "total_units"` -> Header was OFF. Repeat with Header ON.
- `duplicate key value violates unique constraint` -> you already imported once. Re-run `01_create_table.sql` (it drops and recreates the empty table) and import again.
- `permission denied` / file not found -> use the pgAdmin Import dialog as above (not the SQL `COPY` command), and keep the project in a normal folder such as `Documents`.

### 8.6 Verify the import
Run each of these in the Query Tool (highlight one query at a time, press **F5**):

```sql
SELECT COUNT(*) FROM semiconductor_yield;                -- expect 500
SELECT SUM(total_units), SUM(good_units), SUM(defective_units)
FROM semiconductor_yield;                                -- expect 381004, 361635, 19369
SELECT MIN(production_date), MAX(production_date)
FROM semiconductor_yield;                                -- expect 2025-01-01, 2025-06-30
SELECT * FROM semiconductor_yield LIMIT 10;              -- eyeball a few rows
```

## 9. SQL analysis

1. With `skyworks_analytics` selected, open the **Query Tool** and open `sql/02_analysis_queries.sql`.
2. **Highlight one query** (from its first `SELECT`/`WITH` to the semicolon) and press **F5**. If nothing is highlighted, pgAdmin runs the whole file and only shows the last result.
3. Read the comment block above each query: it explains what it does, the SQL concepts used, the business question and how to interpret the result.

| Queries | Topic |
|---|---|
| Q1-Q3 | All records, record count, total production |
| Q4-Q5 | Overall yield % and defect % |
| Q6-Q8 | Yield by product, best and worst product |
| Q9 | Yield by process stage |
| Q10 | Defect types and their share |
| Q11 | Top-10 lots by defective units |
| Q12a/b | Daily and monthly yield trend |
| Q13-Q14 | Equipment and shift performance |
| Q15-Q16 | `RANK()` window functions (overall, and `PARTITION BY` product) |
| Q17-Q18 | Product x defect type; lots below overall yield |

Yield % = `SUM(good_units) / SUM(total_units) * 100` and `NULLIF` protects against division by zero. These queries were tested on PostgreSQL 16 and their results cross-checked against Pandas.

## 10. Python execution

With the virtual environment active, from the project folder:

```powershell
python python/data_cleaning.py
python python/exploratory_data_analysis.py
```

- `data_cleaning.py` reads the CSV, prints info, checks missing values / duplicates / invalid counts / totals / dates, fixes simple issues, and saves `data/semiconductor_yield_cleaned.csv`.
- `exploratory_data_analysis.py` prints the analysis (also saved to `reports/eda_results.txt`) and saves 5 PNG charts to `visualizations/`.
- Practice cleaning on the messy file: `python python/data_cleaning.py data/semiconductor_yield_data_dirty.csv` (502 rows in, 493 out, with every removal reported).

## 11. Jupyter Notebook

1. In VS Code install the **Python** and **Jupyter** extensions (Extensions icon, search, Install).
2. Open `notebooks/semiconductor_yield_analysis.ipynb`.
3. Top-right click **Select Kernel** > **Python Environments** > choose the one inside `venv`.
4. Click **Run All**. All cells should finish without errors and show tables and charts.

The notebook is a learning/presentation version of the scripts, with explanations, charts and a business-insights section that prints findings straight from the data.

## 12. Power BI dashboard

Follow [`powerbi/README.md`](powerbi/README.md): import the CSV, create 5 DAX measures, add 4 KPI cards, 5 charts and 4 slicers, format the page, and check the numbers against the verification table.

## 13. Key findings (from the actual data)

Full detail and caveats are in [`reports/project_summary.md`](reports/project_summary.md).

**Observations**
- Overall yield **94.92%** (361,635 good of 381,004 units); defect rate 5.08%.
- Products: Filter_D 97.70% > RF_Module_A 96.32% > RF_Module_B 94.60% > Power_Amplifier_C **91.41%**. Power_Amplifier_C is 24.6% of units but 41.6% of defective units.
- Lowest-yield process stage: Lithography (93.42%); highest: Testing (95.85%).
- Defect types: Particle 40.1%, Alignment 24.1%, Electrical 20.6%, Scratch 15.3% of defective units.
- Equipment: **EQ-07 (92.05%)** and **EQ-03 (93.19%)** are lowest; they are below the other machines on every product they ran, and do not run an unusually large share of the hardest product.
- Time: monthly yield stays between 94.48% and 95.21% - no clear trend.
- Shifts: A 95.64%, B 94.77%, C 94.26%.

**Hypotheses to test (not proven):** product complexity, equipment maintenance condition, a sensitive lithography step, contamination for particle defects, and shift/staffing or lot-mix effects.

## 14. Limitations

- Synthetic data with built-in differences - not evidence about any real factory.
- No statistical significance tests; small differences (e.g. between shifts) may be partly random.
- Product, stage, machine and shift effects are not separated from each other.
- One defect category per lot; no cost, cycle-time, wafer-level or sensor data.
- Only six months of data, so no seasonality can be judged.

## 15. Future improvements

- Add significance tests (proportion / chi-square) and control charts (SPC) for yield.
- Break results down by product x stage x machine; add a simple regression to separate effects.
- Add maintenance, process-parameter and cost data.
- Refresh Power BI directly from PostgreSQL on a schedule.
- Add automated data-quality checks and unit tests for the Python scripts.

## 16. Upload to GitHub

1. **Create the repository:** sign in at github.com > **+** (top right) > **New repository**. Name: `Semiconductor_Yield_Analysis`. Choose **Public**. **Do not** tick "Add a README" (you already have one). Click **Create repository** and keep the page open.
2. **Install Git** (if needed) from git-scm.com, then restart VS Code.
3. **Open the project folder in VS Code:** **File > Open Folder** > select `Semiconductor_Yield_Analysis`. Open a terminal (**Terminal > New Terminal**).
4. **One-time Git identity** (use your own details):

```powershell
git config --global user.name "Your Name"
git config --global user.email "you@example.com"
```

5. **Initialise, add, commit and push** (replace `YOUR-USERNAME`):

```powershell
git init
git add .
git commit -m "Add semiconductor yield analysis project"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/Semiconductor_Yield_Analysis.git
git push -u origin main
```

6. A browser window may ask you to sign in to GitHub the first time - approve it. Refresh your repository page to see the files.
7. The `.gitignore` keeps `venv/` and cache files out of the upload. Add your Power BI screenshot first (`visualizations/powerbi_dashboard.png`) and later changes with:

```powershell
git add .
git commit -m "Add Power BI dashboard screenshot"
git push
```

Keep the "synthetic data" statement visible in your GitHub repository description and README.
