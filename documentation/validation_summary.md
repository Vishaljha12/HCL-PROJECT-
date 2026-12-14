# Validation Summary & Power BI Checklist — Phase 5

## 1. Overall Project Quality Assessment
- **Python Pipeline (Phases 1, 2, 5):** **100% Verified & Passing.** All `5,819,079` rows are accounted for (`0` duplicates, `0` silent drops, all edge cases preserved and tested). `10/10` QA tests in `python/test_validation.py` passed.
- **Oracle SQL (Phase 3):** **Scripts Complete; Live Execution Pending.** `01_create_tables.sql`, `02_load_data_instructions.md`, `03_analysis_queries.sql`, `04_create_views.sql`, and `05_validation_queries.sql` are ready, but Oracle Database is not installed/running on this machine.
- **Power BI (Phase 4):** **Pending `.pbix` Creation & GUI Verification.**

## 2. Errors Found & Fixes Applied Across Phases
1. **October 2015 Numeric Airport IDs (`486,165` rows):** Discovered in Phase 1; fixed in Phase 2 (`IS_NUMERIC_AIRPORT_CODE = 1` flag) and Phase 3 (`LEFT JOIN` to `DIM_AIRPORT` instead of strict FK) so October flights are never dropped.
2. **Midnight `2400` & Overnight Rollovers:** Fixed in Phase 2 `data_cleaning.py` by normalizing `2400` to `00:00` next day and computing `IS_OVERNIGHT_SCHEDULED` / `IS_OVERNIGHT_ACTUAL` timestamp offsets.
3. **Low-Volume Route Outliers:** Fixed in Phase 3 & Phase 5 by applying `HAVING COUNT(*) >= 1000` and deterministic `ROW_NUMBER()` tie-breaking.

---

## 3. Power BI Manual Verification Checklist (When Power BI Desktop Is Opened)
1. **Data Model & Relationships:**
   - Verify Star Schema links: `FACT_FLIGHTS[AIRLINE_STD] -> DIM_AIRLINE[AIRLINE_CODE]` (Many-to-One, Single) and `FACT_FLIGHTS[FLIGHT_DATE] -> DIM_DATE[FLIGHT_DATE]` (Many-to-One, Single).
2. **DAX Measures Cross-Check Against Python / SQL:**
   - `Total Flights` = `5,819,079`
   - `Cancellation Rate %` = `1.54%`
   - `Avg Departure Delay` = `9.37` min
   - `Avg Arrival Delay` = `4.41` min
   - `On-Time %` = `81.39%`
3. **Three-Airline Slicer Check (`AA`, `DL`, `UA`):**
   - Filter Airline slicer to `AA`, `DL`, `UA` and confirm Avg Arrival Delay cards show `3.45`, `0.19`, and `5.43` min respectively.
4. **Slicers & Navigation:**
   - Test Month, Airline, and Origin Airport slicers across all report pages and confirm no broken visuals or blank KPI cards.
