# Final Project Report — Airline Delay and Cancellation Analysis

## 1. Executive Summary
This project analyzes **5,819,079** US domestic flights from 2015 (`usdot/flight-delays` on Kaggle) to measure airline delays, airport bottlenecks, cancellation rates, seasonal trends, and worst-performing routes. Using a chunked Python pipeline (`chunksize=200,000`), an Oracle SQL Star Schema design, and automated QA testing, the project delivers verified, reproducible KPIs while preserving critical aviation edge cases (cancelled flights, negative/early delays, and overnight flights).

## 2. Objectives
1. Compute average departure and arrival delays by airline (and verify 3 airlines: `AA`, `DL`, `UA`).
2. Analyze average delays by origin and destination airport.
3. Measure flight cancellation rates by airline, airport, and month.
4. Identify monthly delay and cancellation trends across 2015.
5. Determine the top 5 worst flight routes with deterministic tie-breaking.

## 3. Methodology & Architecture
1. **Collection & Profiling (Phase 1):** Verified Kaggle dataset (`flights.csv`, `airlines.csv`, `airports.csv`) and profiled 100% of records in `01_dataset_exploration.ipynb`.
2. **Cleaning & Preprocessing (Phase 2):** Standardized dates (`FLIGHT_DATE`), overnight/midnight timestamps (`*_DT`), airline names, and nullable `Int64` types into `data/processed/cleaned_flights.csv` (`0` rows dropped, `12/12` validation checks passed).
3. **Database & SQL (Phase 3):** Designed a 4-table Oracle Star Schema (`FACT_FLIGHTS`, `DIM_AIRLINE`, `DIM_AIRPORT`, `DIM_DATE`), 16 SQL queries, 6 Power BI views, and `sqlldr` loading instructions.
4. **QA & Validation (Phase 5):** Executed `test_validation.py` across all `5,819,079` rows (`10/10` tests passed).

## 4. Dataset Details
- **Source:** U.S. Department of Transportation (DOT) / Bureau of Transportation Statistics (BTS) via Kaggle (`CC0: Public Domain`).
- **Scope:** `2015-01-01` to `2015-12-31` (`14` airlines, `8,609` unique routes, `0` duplicate rows).

## 5. Results & Key Insights
- **Overall KPIs:** `5,819,079` total flights, `89,884` cancelled (`1.54%`), `15,187` diverted, `9.37` min avg departure delay, `4.41` min avg arrival delay, **`81.39%` on-time rate**.
- **Three-Airline Verification:** `AA` (`8.90` dep / `3.45` arr, `1.50%` cancel), `DL` (`7.37` dep / `0.19` arr, `0.44%` cancel), `UA` (`14.44` dep / `5.43` arr, `1.27%` cancel).
- **Best/Worst Airlines:** Alaska (`AS`) averaged `-0.98` min arrival delay; Spirit (`NK`) averaged `14.47` min; American Eagle (`MQ`) had the highest cancellation rate (`5.10%`).
- **Seasonality:** February had the highest cancellations (`4.78%`); June had the highest delays (`9.60` min avg arrival delay); September/October performed best.
- **Top 5 Worst Routes (`>= 1,000` flights):** `DFW -> TYS` (`18.50` min), `ORD -> DEN` (`18.14` min), `RIC -> LGA` (`17.89` min), `SBN -> ORD` (`17.29` min), `RDU -> LGA` (`17.20` min).

## 6. Validation & Limitations
- **Verified:** `12/12` cleaning validation checks + `10/10` Python QA checks passed on 100% of records.
- **Limitations:** October 2015 uses 5-digit numeric airport IDs (`486,165` rows, handled via `LEFT JOIN`); live Oracle DB execution and Power BI `.pbix` creation require local Oracle/Power BI Desktop installation.

## 7. Conclusion
The project demonstrates a production-grade, auditable data analytics workflow that handles 5.82M+ real-world records cleanly, preserves domain edge cases, and provides complete SQL and BI readiness for enterprise reporting.
