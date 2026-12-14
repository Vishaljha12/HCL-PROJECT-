# HCL Project Presentation Outline — Airline Delay and Cancellation Analysis

## Slide 1: Introduction
- **Project:** Airline Delay and Cancellation Analysis (Domain: Travel, Transportation, and Food)
- **Scale:** `5,819,079` real US domestic flights (2015)
- **Tech Stack:** Python (Pandas, NumPy, Matplotlib, Jupyter) -> Oracle SQL -> Power BI

## Slide 2: Problem Statement
- Aviation operations generate millions of records with complex edge cases: cancelled flights, negative (early) delays, overnight flights, and mixed airport code formats.
- Goal: Build an auditable, reproducible analytics pipeline that computes accurate KPIs without distorting data.

## Slide 3: Why Airline Delay Analysis Matters
- Reduces operational costs (crew overtime, fuel, gate congestion).
- Improves passenger satisfaction and route reliability.
- Helps airlines benchmark on-time performance (`81.39%` industry baseline in 2015).

## Slide 4: Dataset & Source
- **Source:** Kaggle `usdot/flight-delays` (U.S. DOT / Bureau of Transportation Statistics, CC0 Public Domain).
- **Files:** `flights.csv` (`5,819,079` × `31`, ~565 MB), `airlines.csv` (`14` × `2`), `airports.csv` (`322` × `7`).

## Slide 5: Python Data Cleaning (`data_cleaning.py`)
- Processed in `200,000`-row chunks (`0` rows dropped, `0` duplicates).
- Preserved `89,884` cancelled flights and `3.28M+` negative delays.
- Standardized ISO dates/timestamps with overnight & `2400` rollover logic.
- Flagged `486,165` October 2015 numeric airport IDs (`IS_NUMERIC_AIRPORT_CODE`).

## Slide 6: SQL Database Design (Star Schema)
- `FACT_FLIGHTS` (`5.82M` rows) + `DIM_AIRLINE` (`14`), `DIM_AIRPORT` (`322`), `DIM_DATE` (`365`).
- Enforced PKs/FKs on Airline & Date; used `LEFT JOIN` on Airport to preserve October 2015 flights.
- Indexed date, airline, origin, destination, status, and route columns.

## Slide 7: SQL Analysis & Views
- `16` analytical queries (`03_analysis_queries.sql`) using `GROUP BY`, `CASE WHEN`, CTEs, and `ROW_NUMBER()`/`RANK()`.
- `6` reusable Power BI views (`04_create_views.sql`).

## Slide 8: Power BI Dashboard (Planned Architecture)
- 4-page interactive report: Executive Overview, Airline Performance, Airport & Route Analysis, Monthly Trends.
- Consumes Star Schema / Oracle views (`.pbix` build pending Power BI Desktop).

## Slide 9: Key Business Insights
- **Overall:** `9.37` min avg departure delay, `4.41` min avg arrival delay, `1.54%` cancellation rate, `81.39%` on-time rate.
- **Airlines:** `NK` highest avg arrival delay (`14.47` min); `AS` (`-0.98` min) & `DL` (`0.19` min) best; `MQ` highest cancellations (`5.10%`).
- **Seasonality:** Feb worst cancellations (`4.78%`); June worst delays (`9.60` min); Sep/Oct best (`-0.77` / `-0.78` min).
- **Worst Route (`>= 1,000` flights):** `DFW -> TYS` (`18.50` min avg arrival delay).

## Slide 10: Testing & Validation
- `12/12` Phase 2 validation checks passed (`validation.py`).
- `10/10` Phase 5 QA tests passed (`test_validation.py`).
- Three-airline verification (`AA`, `DL`, `UA`) completed in Python; SQL & Power BI cross-check templates ready.

## Slide 11: Challenges Faced
- Handling a `565 MB` raw CSV (`1.54 GB` cleaned CSV) without running out of memory -> solved via `chunksize=200,000`.
- Discovering October 2015 5-digit numeric airport codes -> solved via non-destructive flagging + `LEFT JOIN`.
- Avoiding distortion from zeroing negative delays or keeping low-volume 2-flight routes.

## Slide 12: Future Improvements
- Map October 2015 numeric airport IDs with DOT `L_AIRPORT_ID.csv`.
- Add airport timezones, NOAA weather data, and ML delay prediction.
