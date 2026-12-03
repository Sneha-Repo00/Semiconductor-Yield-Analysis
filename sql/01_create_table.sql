-- =====================================================================
-- 01_create_table.sql
-- Database : skyworks_analytics   (create it first in pgAdmin - see README)
-- Table    : semiconductor_yield
-- Data     : SYNTHETIC data. It is NOT real Skyworks data.
--
-- HOW TO RUN (pgAdmin 4):
--   1. In the left tree, click the database "skyworks_analytics".
--   2. Menu: Tools > Query Tool  (opens an empty SQL editor).
--   3. Paste this whole file, then press F5 (or the "Play" button).
--   4. You should see "Query returned successfully".
-- =====================================================================

-- Remove the old table if you are re-running this script.
-- (Careful: this deletes any rows already in the table.)
DROP TABLE IF EXISTS semiconductor_yield;

CREATE TABLE semiconductor_yield (
    lot_id           VARCHAR(20)  PRIMARY KEY,          -- unique lot name, e.g. LOT-1001
    product_id       VARCHAR(50)  NOT NULL,             -- e.g. RF_Module_A
    production_date  DATE         NOT NULL,             -- YYYY-MM-DD
    process_stage    VARCHAR(30)  NOT NULL,             -- Lithography, Etching, ...
    equipment_id     VARCHAR(10)  NOT NULL,             -- EQ-01 ... EQ-12
    total_units      INTEGER      NOT NULL,             -- units started in the lot
    good_units       INTEGER      NOT NULL,             -- units that passed
    defective_units  INTEGER      NOT NULL,             -- units that failed
    defect_type      VARCHAR(30)  NOT NULL,             -- Particle, Scratch, ... or 'None'
    shift            CHAR(1)      NOT NULL,             -- A, B or C

    -- Data-quality rules enforced by the database itself:
    CONSTRAINT chk_total_positive   CHECK (total_units > 0),
    CONSTRAINT chk_good_nonneg      CHECK (good_units >= 0),
    CONSTRAINT chk_defective_nonneg CHECK (defective_units >= 0),
    CONSTRAINT chk_units_add_up     CHECK (good_units + defective_units = total_units),
    CONSTRAINT chk_shift_valid      CHECK (shift IN ('A', 'B', 'C'))
);

-- Quick check: the table exists and is empty (0 rows) until you import the CSV.
SELECT COUNT(*) AS rows_in_table FROM semiconductor_yield;
