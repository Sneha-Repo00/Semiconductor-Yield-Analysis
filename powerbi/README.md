# Power BI Dashboard Guide (build it from scratch)

You will build a one-page dashboard in **Power BI Desktop** (free, Windows) from the project CSV. No coding is needed except **5 short DAX measures** and **1 calculated column** that you copy and paste exactly as shown.

> The data is **synthetic**. Put "Synthetic data" in the dashboard title or footer so nobody mistakes it for real company data.

**Final dashboard contains**
- 4 KPI cards: Total Units, Good Units, Defective Units, Overall Yield %
- 5 charts: Yield by Product, Defects by Defect Type, Production Trend, Yield by Equipment, Production by Shift
- 4 slicers (filters): Product, Process Stage, Production Date, Shift

---

## Part 0 - Install Power BI Desktop

1. Open the **Microsoft Store** on Windows and search for **Power BI Desktop**, then click **Get/Install**. (Alternative: download it from Microsoft's Power BI website.)
2. Open it. Close the welcome/sign-in pop-up (you do not need to sign in to build a report).

## Part 1 - Import the CSV

1. On the **Home** tab click **Get data** > **Text/CSV**.
2. Browse to `Semiconductor_Yield_Analysis\data\semiconductor_yield_data.csv` and click **Open**.
3. A preview appears. Check that you see 10 columns. Click **Transform Data** (not Load).
4. The **Power Query Editor** opens. Check the data types shown by the small icon in each column header:

   | Column | Type it should show |
   |---|---|
   | lot_id, product_id, process_stage, equipment_id, defect_type, shift | Text (ABC) |
   | production_date | Date (calendar icon). If it shows Text or Date/Time, click the icon > choose **Date** |
   | total_units, good_units, defective_units | Whole Number (123) |

5. Check `defect_type`: the value **None** must still show as the word "None" (not "null"). Power BI keeps it as text, which is what we want.
6. **Rename the table:** in the right-hand **Query Settings** pane, change **Name** from `semiconductor_yield_data` to `semiconductor_yield` (this matches the PostgreSQL table name and the DAX below).
7. Click **Home > Close & Apply**.

> Optional: you can instead use **Get data > PostgreSQL database** (server `localhost`, database `skyworks_analytics`) and load the `semiconductor_yield` table. The dashboard steps are identical.

## Part 2 - Create the measures (DAX)

A **measure** is a calculation Power BI recomputes for whatever is currently filtered or selected.

**How to create a measure:** in the **Data** pane (right side), right-click the table **semiconductor_yield** > **New measure**. A formula bar appears at the top. Delete any text there, paste the formula, and press **Enter**. Repeat for each one.

```DAX
Total Units = SUM(semiconductor_yield[total_units])
```
```DAX
Good Units = SUM(semiconductor_yield[good_units])
```
```DAX
Defective Units = SUM(semiconductor_yield[defective_units])
```
```DAX
Yield % = DIVIDE([Good Units], [Total Units], 0)
```
```DAX
Defect % = DIVIDE([Defective Units], [Total Units], 0)
```

**Why DIVIDE?** It returns the fallback value (0) instead of an error if the total is ever zero - the same idea as `NULLIF` in the SQL.
**Why not average the yield column?** Yield must be *sum of good units / sum of total units*. Averaging lot percentages would treat a 300-unit lot the same as a 1,200-unit lot. We never create a per-row yield column for reporting.

**Set the number formats:** click a measure in the Data pane, then on the **Measure tools** ribbon:
- `Total Units`, `Good Units`, `Defective Units`: Format = **Whole number**, click the **comma (,)** button for thousands separators.
- `Yield %`, `Defect %`: Format = **Percentage**, **2** decimal places.

**Create one calculated column for the monthly trend:** right-click the table > **New column**, paste, press Enter:

```DAX
Month Start = DATE(YEAR(semiconductor_yield[production_date]), MONTH(semiconductor_yield[production_date]), 1)
```
Click the new column, and on **Column tools** set **Format** to a date format such as **mmm yyyy** (for example "Jan 2025"; choose "Custom" and type `mmm yyyy` if needed). Make sure its **Data type** is **Date**.

## Part 3 - Page setup

1. Go to the **Report view** (the bar-chart icon at the top of the left strip).
2. **View > Page view > Fit to page.**
3. Click on the blank canvas, open the **Format** (paint-roller) pane > **Page background**: colour **light grey (#F3F4F6)**, transparency 0%.
4. Add a title: **Insert > Text box**, type `Semiconductor Yield Analysis Dashboard  |  Synthetic Data`, size 24, bold, colour dark navy (#1F3864). Stretch it across the top.

## Part 4 - Suggested layout (16:9 page)

```
+--------------------------------------------------------------------------+
|  Semiconductor Yield Analysis Dashboard  |  Synthetic Data               |
+----------+----------+----------+----------+------------------------------+
| Total    | Good     | Defective| Overall  |  SLICERS:                    |
| Units    | Units    | Units    | Yield %  |  Product | Process Stage     |
|          |          |          |          |  Shift   | Production Date   |
+----------+----------+----------+----------+------------------------------+
|  Yield by Product (bar)        |  Defects by Defect Type (bar)           |
+--------------------------------+-----------------------------------------+
|  Production Trend (line)       |  Yield by Equipment (bar)               |
+--------------------------------+-----------------------------------------+
|  Production by Shift (column)  |  (free space - notes / data source)     |
+--------------------------------+-----------------------------------------+
```
Tip: build each visual anywhere on the page, then drag and resize it into place. Use **View > Show gridlines / Snap to grid** (or the **Format > General > Properties** size boxes) to align them.

## Part 5 - KPI cards (4)

For **each** card:
1. Click on an empty part of the canvas (so nothing is selected).
2. In the **Visualizations** pane click the **Card** icon (a box showing "123"). If you see a "New card" icon, that works too.
3. From the **Data** pane drag the measure into the card's **Fields** well:

| Card | Measure to drag |
|---|---|
| Total Units Produced | `Total Units` |
| Good Units | `Good Units` |
| Defective Units | `Defective Units` |
| Overall Yield % | `Yield %` |

4. Format > **Callout value**: font size 28-32, bold. **Category label** (the small text): turn On and type the name e.g. "Total Units Produced" (or rename the field in the Fields well by double-clicking it). Turn **Title** On if you prefer a title instead.
5. Format > **General > Effects > Background**: On, white. Optionally add a thin border and rounded corners.
6. Suggested colours: Defective Units value in red (#C00000); the rest in navy (#1F3864).

## Part 6 - The 5 charts

### Chart 1: Yield by Product (bar chart)
1. Click empty canvas, then choose **Clustered bar chart** in Visualizations.
2. **Y-axis**: drag `product_id`.  **X-axis**: drag the measure `Yield %`.
3. Click the **...** (More options) at the visual's top-right > **Sort axis > Yield %** and **Sort descending**.
4. Format > **Visual > Data labels**: On (they show as percentages).
5. Format > **X-axis > Range**: Minimum `0.85`, Maximum `1` so differences are visible. *(Because the axis does not start at zero, mention it in the title: see next.)*
6. Format > **General > Title**: `Yield % by Product (axis starts at 85%)`.

### Chart 2: Defects by Defect Type (bar chart)
1. **Clustered bar chart**. **Y-axis**: `defect_type`. **X-axis**: measure `Defective Units`.
2. **Remove the "None" bar:** open the **Filters** pane (View > Filters if hidden). Find `defect_type` under *Filters on this visual*, tick **Select all**, then **untick None**. (Lots with `None` have zero defective units, so they add nothing to this chart.)
3. Sort descending by `Defective Units` (More options > Sort axis).
4. Data labels On. Bar colour red (#C00000) under Format > **Bars > Colors**.
5. Title: `Defective Units by Defect Type`.

### Chart 3: Production Trend (line chart)
1. **Line chart**. **X-axis**: drag the column `Month Start`.
   - **Important:** Power BI may show it as a *Date Hierarchy*. In the X-axis well, click the **down arrow** next to `Month Start` and choose **Month Start** (not "Date Hierarchy"), so you get one point per month.
2. **Y-axis**: measure `Total Units`.
3. Format > **X-axis > Type**: Categorical. Turn **Markers** On (Format > Visual > Markers).
4. Title: `Monthly Production Volume (Total Units)`.
5. *(Optional)* To show yield too, drag `Yield %` into **Secondary Y-axis** (the visual becomes a Line chart with two axes).

### Chart 4: Yield by Equipment (bar chart)
1. **Clustered bar chart**. **Y-axis**: `equipment_id`. **X-axis**: measure `Yield %`.
2. Sort ascending by `Yield %` (More options > Sort axis > Yield % > Sort ascending) so the weakest machines are at the top.
3. Data labels On. X-axis range min `0.85`, max `1`.
4. Title: `Yield % by Equipment (axis starts at 85%)`.
5. *(Optional)* Highlight low performers: Format > Bars > Colors > the **fx** button > Rules, e.g. colour red if `Yield %` is less than `0.93`.

### Chart 5: Production by Shift (column chart)
1. **Clustered column chart**. **X-axis**: `shift`. **Y-axis**: measure `Total Units`.
2. Data labels On. Title: `Total Units Produced by Shift`.

## Part 7 - Slicers (4 filters)

For each slicer: click empty canvas, click the **Slicer** icon in Visualizations, then drag the field in:

| Slicer | Field | Suggested style (Format > Slicer settings > Options > Style) |
|---|---|---|
| Product | `product_id` | **Tile** or **Vertical list** |
| Process Stage | `process_stage` | **Dropdown** |
| Shift | `shift` | **Tile** (A, B, C) |
| Production Date | `production_date` | **Between** (a date range slider) |

Give each slicer a title (Format > General > Title), e.g. "Product", "Process Stage", "Shift", "Production Date". Hold **Ctrl** and click to select several items. Click the **eraser** icon in a slicer's corner to clear it.

## Part 8 - Final formatting checklist

- Same font everywhere (Format pane > **Text**, e.g. **Segoe UI**).
- Titles: size 12-14, same colour on every visual.
- Bars: navy (#1F3864) for yield charts, red (#C00000) for defects.
- Turn the **Background** of every visual On with white and add a subtle **Shadow** or **Border**.
- Leave equal gaps between visuals and align edges.
- Remove clutter: turn off gridlines you do not need, and turn off X-axis titles that repeat the chart title.
- Add a small text box at the bottom: `Source: synthetic data/semiconductor_yield_data.csv`.
- Save: **File > Save as** `Semiconductor_Yield_Dashboard.pbix` inside the `powerbi` folder. Take a screenshot and save it as `visualizations/powerbi_dashboard.png` for your GitHub README.

## Part 9 - Verify that the dashboard is correct

With **no** slicer selected, your numbers must match the SQL and Python results exactly:

| Item | Expected value |
|---|---|
| Total Units | **381,004** |
| Good Units | **361,635** |
| Defective Units | **19,369** |
| Overall Yield % | **94.92%** |

Chart checks (no slicers selected):

| Chart | Expected |
|---|---|
| Yield by Product | Filter_D 97.70%, RF_Module_A 96.32%, RF_Module_B 94.60%, Power_Amplifier_C 91.41% |
| Defects by Defect Type | Particle 7,763; Alignment 4,661; Electrical 3,988; Scratch 2,957 |
| Yield by Equipment | Lowest EQ-07 92.05%, then EQ-03 93.19%; highest EQ-10 96.54% |
| Production by Shift | A 129,948; B 139,003; C 112,053 |
| Production Trend | 6 points: Jan 79,088; Feb 52,783; Mar 56,372; Apr 67,377; May 67,964; Jun 57,420 |

Slicer test: click **Power_Amplifier_C** in the Product slicer. Total Units should become **93,790** and Yield % **91.41%**. Clear the slicer afterwards.

## Troubleshooting

| Problem | Fix |
|---|---|
| Yield % card shows a huge number or 1 | Format the measure as **Percentage**; make sure the measure uses `DIVIDE([Good Units],[Total Units])` |
| `production_date` is Text | Power Query > click the column's type icon > **Date**, then Close & Apply |
| Line chart shows Year/Quarter/Month/Day | Use `Month Start` and pick it directly instead of *Date Hierarchy* (Chart 3, step 1) |
| Defect chart shows a "None" bar | Filters pane > untick **None** for `defect_type` on that visual |
| "Column cannot be found" in a measure | The table must be named `semiconductor_yield` (Part 1, step 6) |
| Totals do not match | Clear all slicers; confirm you loaded `semiconductor_yield_data.csv`, not the dirty file |
