# Test Results — Phase 5 Execution Report

**Test Script:** `python/test_validation.py`  
**Raw Input:** `data/raw/flights.csv` (`5,819,079` rows)  
**Cleaned Input:** `data/processed/cleaned_flights.csv` (`5,819,079` rows × `54` columns)  
**Results Artifact:** `data/metadata/phase5_qa_results.json`

---

## 1. Automated Python QA Test Suite (10 / 10 PASSED)

| Test ID | Test Description | Status | Observed Result |
|---|---|---|---|
| `T1_consistency_raw_vs_cleaned_rows` | Raw vs. cleaned row count match | **PASS** | `5,819,079 == 5,819,079` |
| `T2_consistency_cancelled_count` | Cancelled flights preserved | **PASS** | `89,884` (`1.54%`) |
| `T3_consistency_negative_dep_delays` | Negative departure delays preserved | **PASS** | `3,277,948` |
| `T4_consistency_negative_arr_delays` | Negative arrival delays preserved | **PASS** | `3,500,899` |
| `T5_edge_cancelled_excluded_from_arr_delay` | Cancelled flights have `NULL` arrival delay | **PASS** | `0` non-null among cancelled |
| `T6_edge_cancelled_missing_arr_time_all` | All cancelled flights missing `ARRIVAL_TIME` | **PASS** | `89,884 / 89,884` |
| `T7_edge_overnight_positive_elapsed_time` | Overnight flights have positive `ELAPSED_TIME` | **PASS** | `0` non-positive (`232,819` flights) |
| `T8_edge_overnight_sched_dt_rollover_valid` | Scheduled overnight timestamps roll to next day | **PASS** | `0` invalid (`183,474` flights) |
| `T9_edge_three_airlines_present` | Three verification airlines (`AA`, `DL`, `UA`) present | **PASS** | `3 / 3` present |
| `T10_kpi_on_time_pct_valid_range` | On-time percentage within `(0, 100)` | **PASS** | `81.39%` |

---

## 2. Verified Executive KPIs (Python Pandas — Full 5,819,079 Rows)

| KPI | Verified Python Value |
|---|---:|
| **Total Flights** | `5,819,079` |
| **Completed Flights** | `5,714,008` |
| **Cancelled Flights** | `89,884` |
| **Diverted Flights** | `15,187` |
| **Cancellation Rate (%)** | `1.54%` |
| **Average Departure Delay (min)** | `9.37` |
| **Average Arrival Delay (min)** | `4.41` |
| **On-Time Flights (`ARRIVAL_DELAY < 15`)** | `4,650,569` |
| **On-Time Percentage (%)** | `81.39%` |

---

## 3. Verified Monthly & Route Highlights (Python Pandas)
- **Highest Cancellation Month:** February (`20,517` cancelled / `429,191` flights = `4.78%`).
- **Lowest Cancellation Month:** September (`2,075` cancelled / `464,946` flights = `0.45%`).
- **Highest Avg Arrival Delay Month:** June (`9.60` min).
- **Top 5 Worst Routes (`>= 1,000` flights):**
  1. `DFW -> TYS` (`1,626` flights, `18.50` min avg arr delay)
  2. `ORD -> DEN` (`5,613` flights, `18.14` min avg arr delay)
  3. `RIC -> LGA` (`1,381` flights, `17.89` min avg arr delay)
  4. `SBN -> ORD` (`1,144` flights, `17.29` min avg arr delay)
  5. `RDU -> LGA` (`1,878` flights, `17.20` min avg arr delay)

---

## 4. Oracle SQL & Power BI Execution Status
- **Oracle SQL (`sql/05_validation_queries.sql`):** **NOT EXECUTED** (Oracle Database is not installed/running on this machine).
- **Power BI (`.pbix`):** **NOT EXECUTED** (Power BI Desktop / `.pbix` file not present on this machine). See `documentation/validation_summary.md` for the Power BI manual verification checklist.
