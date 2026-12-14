# Methodology — End-to-End Analytics Workflow

## Phase 1: Dataset Collection & Understanding
- Verified and downloaded **2015 Flight Delays and Cancellations** (`usdot/flight-delays`) from Kaggle into `data/raw/`.
- Profiled `flights.csv` (`5,819,079` rows × `31` columns), `airlines.csv` (`14` rows), and `airports.csv` (`322` rows) in memory-efficient chunks (`chunksize=200,000`).
- Documented all 40 columns (`data_dictionary.csv`) and investigated 5 domain edge cases.

## Phase 2: Python Data Cleaning & Preprocessing
- Preserved all `5,819,079` rows (`0` duplicates, `0` silent drops).
- Built ISO `FLIGHT_DATE` (`YYYY-MM-DD`) and full ISO timestamps (`*_DT`) with overnight and `2400` midnight rollover logic.
- Added standardized identifiers (`*_STD`), `AIRLINE_NAME`, `FLIGHT_STATUS`, `CANCELLATION_REASON_DESC`, and `IS_NUMERIC_AIRPORT_CODE` (for `486,165` October 2015 rows).
- Cast nullable integers to Pandas `Int64` for clean Oracle SQL `NULL` import -> `data/processed/cleaned_flights.csv`.
- Passed `12/12` automated checks in `python/validation.py`.

## Phase 3: Oracle Database & SQL Analysis
- Designed a Star Schema (`FACT_FLIGHTS`, `DIM_AIRLINE`, `DIM_AIRPORT`, `DIM_DATE`) with indexes and constraints (`sql/01_create_tables.sql`).
- Prepared `sqlldr` (`DIRECT=TRUE`) loading instructions (`sql/02_load_data_instructions.md`), 16 business queries (`sql/03_analysis_queries.sql`), and 6 Power BI views (`sql/04_create_views.sql`).

## Phase 4: Power BI Dashboard (Pending `.pbix`)
- Planned 4-page dashboard (Executive Overview, Airline Performance, Airport & Route Analysis, Monthly Trends) consuming the Oracle SQL views / `cleaned_flights.csv`.

## Phase 5: Testing, Validation & QA
- Executed `python/test_validation.py` across all `5,819,079` rows (`10/10` tests passed).
- Verified 3-airline metrics (`AA`, `DL`, `UA`), all KPIs, and all 5 edge cases in Python; documented Oracle/Power BI verification checklists.
