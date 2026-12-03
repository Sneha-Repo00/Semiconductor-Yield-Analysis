-- =====================================================================
-- 02_analysis_queries.sql
-- Database : skyworks_analytics      Table : semiconductor_yield
-- Data     : SYNTHETIC (not real Skyworks data)
--
-- HOW TO RUN EACH QUERY IN pgAdmin 4:
--   1. Click the database "skyworks_analytics" > Tools > Query Tool.
--   2. Open this file (folder icon) or paste it.
--   3. To run ONE query: highlight just that query with your mouse and press F5.
--      (If nothing is highlighted, pgAdmin runs the whole file and only shows
--       the result of the LAST query.)
--   4. Results appear in the "Data Output" tab at the bottom.
--
-- FORMULAS USED (never average row-level percentages!):
--   Yield %  = SUM(good_units)      / SUM(total_units) * 100
--   Defect % = SUM(defective_units) / SUM(total_units) * 100
-- NULLIF(x, 0) turns a zero denominator into NULL, which avoids
-- "division by zero" errors.
-- =====================================================================


-- ---------------------------------------------------------------------
-- Q1. Display all records
-- Does       : Shows every column and row (limited to 20 rows here).
-- Concepts   : SELECT, ORDER BY, LIMIT
-- Business Q : "What does our raw production data look like?"
-- Interpret  : Check the columns look sensible. Remove LIMIT to see all rows.
-- ---------------------------------------------------------------------
SELECT *
FROM semiconductor_yield
ORDER BY production_date, lot_id
LIMIT 20;


-- ---------------------------------------------------------------------
-- Q2. Count total records
-- Does       : Counts rows (one row = one production lot).
-- Concepts   : COUNT(*)
-- Business Q : "How many lots are we analysing?"
-- Interpret  : Should be 500 if the CSV imported correctly.
-- ---------------------------------------------------------------------
SELECT COUNT(*) AS total_lots
FROM semiconductor_yield;


-- ---------------------------------------------------------------------
-- Q3. Overall production
-- Does       : Adds up all units, good units and defective units.
-- Concepts   : SUM(), column aliases (AS)
-- Business Q : "How much did we produce, and how much of it was good?"
-- Interpret  : total_units = good_units + defective_units must hold.
-- ---------------------------------------------------------------------
SELECT
    SUM(total_units)     AS total_units,
    SUM(good_units)      AS good_units,
    SUM(defective_units) AS defective_units
FROM semiconductor_yield;


-- ---------------------------------------------------------------------
-- Q4. Overall yield percentage
-- Does       : Yield = total good units / total units * 100.
-- Concepts   : SUM, NULLIF, ROUND, decimal literal 100.0
-- Business Q : "What share of everything we made was usable?"
-- Interpret  : Higher is better. Using 100.0 (not 100) avoids integer division,
--              which would otherwise round the result down to a whole number.
-- ---------------------------------------------------------------------
SELECT
    ROUND(100.0 * SUM(good_units) / NULLIF(SUM(total_units), 0), 2) AS overall_yield_pct
FROM semiconductor_yield;


-- ---------------------------------------------------------------------
-- Q5. Overall defect percentage
-- Does       : Defect % = total defective units / total units * 100.
-- Concepts   : SUM, NULLIF, ROUND
-- Business Q : "What share of production was lost to defects?"
-- Interpret  : Yield % + Defect % = 100.
-- ---------------------------------------------------------------------
SELECT
    ROUND(100.0 * SUM(defective_units) / NULLIF(SUM(total_units), 0), 2) AS overall_defect_pct
FROM semiconductor_yield;


-- ---------------------------------------------------------------------
-- Q6. Yield by product
-- Does       : Calculates units and yield % for each product.
-- Concepts   : GROUP BY, aggregate functions, ORDER BY
-- Business Q : "Which products are easier or harder to manufacture?"
-- Interpret  : Compare yield_pct across products (best at the top).
-- ---------------------------------------------------------------------
SELECT
    product_id,
    COUNT(*)                                                         AS lots,
    SUM(total_units)                                                 AS total_units,
    SUM(good_units)                                                  AS good_units,
    SUM(defective_units)                                             AS defective_units,
    ROUND(100.0 * SUM(good_units) / NULLIF(SUM(total_units), 0), 2)  AS yield_pct
FROM semiconductor_yield
GROUP BY product_id
ORDER BY yield_pct DESC;


-- ---------------------------------------------------------------------
-- Q7. Highest-yield product(s)
-- Does       : Returns the single best product by yield.
-- Concepts   : Subquery in FROM, ORDER BY ... DESC, LIMIT
-- Business Q : "Which product is our best performer?"
-- Interpret  : Use as a benchmark for the other products.
-- ---------------------------------------------------------------------
SELECT product_id, yield_pct
FROM (
    SELECT
        product_id,
        ROUND(100.0 * SUM(good_units) / NULLIF(SUM(total_units), 0), 2) AS yield_pct
    FROM semiconductor_yield
    GROUP BY product_id
) AS product_yield
ORDER BY yield_pct DESC
LIMIT 1;


-- ---------------------------------------------------------------------
-- Q8. Lowest-yield product(s)
-- Does       : Returns the worst product by yield (same query, ASC order).
-- Concepts   : Subquery in FROM, ORDER BY ... ASC, LIMIT
-- Business Q : "Which product needs the most improvement attention?"
-- Interpret  : A low-yield product with high volume has the biggest impact.
-- ---------------------------------------------------------------------
SELECT product_id, yield_pct
FROM (
    SELECT
        product_id,
        ROUND(100.0 * SUM(good_units) / NULLIF(SUM(total_units), 0), 2) AS yield_pct
    FROM semiconductor_yield
    GROUP BY product_id
) AS product_yield
ORDER BY yield_pct ASC
LIMIT 1;


-- ---------------------------------------------------------------------
-- Q9. Yield by process stage
-- Does       : Yield % and defect % for each manufacturing stage.
-- Concepts   : GROUP BY, multiple aggregates
-- Business Q : "Where in the process do we lose the most units?"
-- Interpret  : Stages with lower yield are candidates for process review.
-- ---------------------------------------------------------------------
SELECT
    process_stage,
    COUNT(*)                                                              AS lots,
    SUM(total_units)                                                      AS total_units,
    ROUND(100.0 * SUM(good_units)      / NULLIF(SUM(total_units), 0), 2)  AS yield_pct,
    ROUND(100.0 * SUM(defective_units) / NULLIF(SUM(total_units), 0), 2)  AS defect_pct
FROM semiconductor_yield
GROUP BY process_stage
ORDER BY yield_pct ASC;


-- ---------------------------------------------------------------------
-- Q10. Defect type analysis
-- Does       : Counts defective units per defect category and shows each
--              category's share of ALL defective units.
-- Concepts   : GROUP BY, WHERE, window SUM() OVER () for a grand total
-- Business Q : "Which defect category causes the most loss?"
-- Interpret  : Pareto thinking - fix the largest categories first.
--              Rows with defect_type = 'None' have zero defects, so we exclude them.
-- Note       : defect_type is the lot's main recorded defect category.
-- ---------------------------------------------------------------------
SELECT
    defect_type,
    COUNT(*)                                                             AS lots_affected,
    SUM(defective_units)                                                 AS defective_units,
    ROUND(100.0 * SUM(defective_units) / NULLIF(SUM(SUM(defective_units)) OVER (), 0), 2)
                                                                         AS pct_of_all_defects
FROM semiconductor_yield
WHERE defect_type <> 'None'
GROUP BY defect_type
ORDER BY defective_units DESC;


-- ---------------------------------------------------------------------
-- Q11. Lots with the highest defect counts (Top 10)
-- Does       : Lists the 10 lots that produced the most defective units,
--              with each lot's own defect %.
-- Concepts   : ORDER BY, LIMIT, row-level calculation with NULLIF
-- Business Q : "Which individual lots should engineers investigate first?"
-- Interpret  : Look for patterns (same equipment / product / shift).
-- ---------------------------------------------------------------------
SELECT
    lot_id,
    product_id,
    production_date,
    process_stage,
    equipment_id,
    shift,
    defect_type,
    total_units,
    defective_units,
    ROUND(100.0 * defective_units / NULLIF(total_units, 0), 2) AS lot_defect_pct
FROM semiconductor_yield
ORDER BY defective_units DESC, lot_id
LIMIT 10;


-- ---------------------------------------------------------------------
-- Q12a. Daily yield trend
-- Does       : Yield % for each production date.
-- Concepts   : GROUP BY date, ORDER BY date
-- Business Q : "Is yield stable from day to day?"
-- Interpret  : Daily values are noisy (few lots per day); see Q12b for months.
-- ---------------------------------------------------------------------
SELECT
    production_date,
    COUNT(*)                                                         AS lots,
    SUM(total_units)                                                 AS total_units,
    ROUND(100.0 * SUM(good_units) / NULLIF(SUM(total_units), 0), 2)  AS yield_pct
FROM semiconductor_yield
GROUP BY production_date
ORDER BY production_date;


-- ---------------------------------------------------------------------
-- Q12b. Monthly yield trend (easier to read than daily)
-- Does       : Groups dates into months using DATE_TRUNC.
-- Concepts   : DATE_TRUNC, TO_CHAR, GROUP BY
-- Business Q : "Is yield improving or getting worse over the months?"
-- Interpret  : Look for steady upward or downward movement.
-- ---------------------------------------------------------------------
SELECT
    TO_CHAR(DATE_TRUNC('month', production_date), 'YYYY-MM')         AS production_month,
    COUNT(*)                                                         AS lots,
    SUM(total_units)                                                 AS total_units,
    ROUND(100.0 * SUM(good_units) / NULLIF(SUM(total_units), 0), 2)  AS yield_pct
FROM semiconductor_yield
GROUP BY DATE_TRUNC('month', production_date)
ORDER BY DATE_TRUNC('month', production_date);


-- ---------------------------------------------------------------------
-- Q13. Equipment performance
-- Does       : Yield % and defect % for each machine, worst first.
-- Concepts   : GROUP BY, ORDER BY
-- Business Q : "Which equipment may need maintenance or calibration?"
-- Interpret  : A low-yield machine is a SIGNAL to investigate, not proof
--              of a fault (product and stage mix also differ per machine).
-- ---------------------------------------------------------------------
SELECT
    equipment_id,
    COUNT(*)                                                              AS lots,
    SUM(total_units)                                                      AS total_units,
    ROUND(100.0 * SUM(good_units)      / NULLIF(SUM(total_units), 0), 2)  AS yield_pct,
    ROUND(100.0 * SUM(defective_units) / NULLIF(SUM(total_units), 0), 2)  AS defect_pct
FROM semiconductor_yield
GROUP BY equipment_id
ORDER BY yield_pct ASC;


-- ---------------------------------------------------------------------
-- Q14. Shift performance
-- Does       : Production volume and yield for shifts A, B and C.
-- Concepts   : GROUP BY, ORDER BY
-- Business Q : "Do some shifts have lower yield than others?"
-- Interpret  : Small differences may be random. Check the lot counts too.
-- ---------------------------------------------------------------------
SELECT
    shift,
    COUNT(*)                                                         AS lots,
    SUM(total_units)                                                 AS total_units,
    ROUND(100.0 * SUM(good_units) / NULLIF(SUM(total_units), 0), 2)  AS yield_pct
FROM semiconductor_yield
GROUP BY shift
ORDER BY shift;


-- ---------------------------------------------------------------------
-- Q15. Rank equipment by yield using RANK()  (WINDOW FUNCTION)
-- Does       : Gives rank 1 to the equipment with the best yield.
-- Concepts   : CTE (WITH ...), RANK() OVER (ORDER BY ...)
-- Business Q : "How do all 12 machines compare, best to worst?"
-- Interpret  : Rank 1 = best yield. Ties would share the same rank.
-- ---------------------------------------------------------------------
WITH equipment_yield AS (
    SELECT
        equipment_id,
        SUM(total_units)                                                 AS total_units,
        ROUND(100.0 * SUM(good_units) / NULLIF(SUM(total_units), 0), 2)  AS yield_pct
    FROM semiconductor_yield
    GROUP BY equipment_id
)
SELECT
    RANK() OVER (ORDER BY yield_pct DESC) AS yield_rank,
    equipment_id,
    total_units,
    yield_pct
FROM equipment_yield
ORDER BY yield_rank, equipment_id;


-- ---------------------------------------------------------------------
-- Q16. Rank equipment WITHIN each product (PARTITION BY)
-- Does       : Ranks machines separately for every product.
-- Concepts   : RANK() OVER (PARTITION BY ... ORDER BY ...), CTE
-- Business Q : "Is a machine weak across all products, or only for one?"
-- Interpret  : A machine that is rank 12 for every product is a stronger
--              signal than one that is low for a single product.
--              Some machine/product groups have few lots - interpret carefully.
-- ---------------------------------------------------------------------
WITH product_equipment_yield AS (
    SELECT
        product_id,
        equipment_id,
        COUNT(*)                                                         AS lots,
        ROUND(100.0 * SUM(good_units) / NULLIF(SUM(total_units), 0), 2)  AS yield_pct
    FROM semiconductor_yield
    GROUP BY product_id, equipment_id
)
SELECT
    product_id,
    equipment_id,
    lots,
    yield_pct,
    RANK() OVER (PARTITION BY product_id ORDER BY yield_pct DESC) AS rank_within_product
FROM product_equipment_yield
ORDER BY product_id, rank_within_product;


-- ---------------------------------------------------------------------
-- Q17. Product x defect type (which defects hit which product?)
-- Does       : Counts defective units for every product / defect pair.
-- Concepts   : GROUP BY two columns, WHERE
-- Business Q : "Does each product suffer from different defect problems?"
-- Interpret  : Compare the biggest defect type for each product.
-- ---------------------------------------------------------------------
SELECT
    product_id,
    defect_type,
    SUM(defective_units) AS defective_units
FROM semiconductor_yield
WHERE defect_type <> 'None'
GROUP BY product_id, defect_type
ORDER BY product_id, defective_units DESC;


-- ---------------------------------------------------------------------
-- Q18. Lots performing below the overall yield
-- Does       : Finds lots whose own yield is below the overall yield.
-- Concepts   : Scalar subquery, WHERE with a calculated value
-- Business Q : "How many lots performed worse than the plant average?"
-- Interpret  : Some lots will always sit below the average. The useful part
--              is HOW FAR below average the worst ones are (see Q11).
-- ---------------------------------------------------------------------
SELECT
    COUNT(*) AS lots_below_overall_yield
FROM semiconductor_yield
WHERE 100.0 * good_units / NULLIF(total_units, 0) <
      (SELECT 100.0 * SUM(good_units) / NULLIF(SUM(total_units), 0)
       FROM semiconductor_yield);
