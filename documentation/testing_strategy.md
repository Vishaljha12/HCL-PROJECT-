# Testing Strategy — Phase 5 QA & Validation

## 1. Objective
Verify that all dataset counts, edge-case rules, and business KPIs are accurate, reproducible, and consistent across **Python Pandas**, **Oracle SQL**, and **Power BI**.

## 2. Test Layers & Scope

| Layer | Scope | Tool / Script | Execution Status |
|---|---|---|---|
| **Layer 1: Dataset Consistency** | Raw vs. cleaned row counts, duplicates, missing values, cancellations, negative delays | `python/test_validation.py` | **Executed (PASS)** |
| **Layer 2: Three-Airline Verification** | Independent calculation of `AA`, `DL`, `UA` metrics in Python vs. Oracle SQL | `python/test_validation.py` & `sql/05_validation_queries.sql` | **Python Executed (PASS); Oracle Pending Live DB** |
| **Layer 3: Edge-Case Testing** | Cancelled flights, negative delays, overnight rollovers, NULL denominators, route volume thresholds | `python/test_validation.py` | **Executed (PASS)** |
| **Layer 4: KPI Verification** | All 16 project KPIs per `documentation/kpi_definitions.md` | `python/test_validation.py` & `sql/03_analysis_queries.sql` | **Python Executed (PASS); Oracle Pending Live DB** |
| **Layer 5: Power BI Verification** | DAX measures, relationships, slicers, page navigation, KPI card cross-check | Manual GUI Checklist | **Pending Power BI Desktop / `.pbix`** |

## 3. Numerical Tolerance Policy
- **Floating-Point Averages & Percentages:** `|Python - Oracle_SQL| <= 0.01` (minutes or percentage points), accounting for `ROUND(..., 2)` rounding differences.
- **Exact Integer Counts:** `0` tolerance (`Python == Oracle_SQL == Power_BI`) for `TOTAL_FLIGHTS`, `CANCELLED_FLIGHTS`, `DIVERTED_FLIGHTS`, and eligible delay counts.
