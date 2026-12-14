# Phase 2 Summary — Python Data Cleaning and Preprocessing

## 1. What Was Cleaned & Standardized
- **Dates & Overnight Timestamps:** Converted `YEAR`/`MONTH`/`DAY` into ISO `FLIGHT_DATE` (`YYYY-MM-DD`) and created full `YYYY-MM-DD HH:MM:SS` timestamps (`SCHEDULED_DEPARTURE_DT`, `SCHEDULED_ARRIVAL_DT`, `DEPARTURE_DT`, `ARRIVAL_DT`) that properly handle `2400` midnight values and next-day/previous-day rollovers.
- **Identifiers:** Standardized airline and airport codes (`*_STD`) without destroying original columns, enriched every row with `AIRLINE_NAME` from `airlines.csv`, and flagged October 2015 5-digit numeric airport codes (`IS_NUMERIC_AIRPORT_CODE`).
- **Data Types for Oracle SQL:** Cast nullable numeric/integer columns to Pandas `Int64` so `cleaned_flights.csv` has clean integer formatting and empty strings for SQL `NULL`s.
- **Status & Categorization:** Added `FLIGHT_STATUS` (`COMPLETED`, `CANCELLED`, `DIVERTED`) and `CANCELLATION_REASON_DESC`.

## 2. What Was Preserved
- **All `5,819,079` raw rows** (`0` duplicates existed; `0` rows removed).
- **Cancelled flights (`89,884`):** Preserved with `NULL` actual departure/arrival times so cancellation rates remain exact.
- **Diverted flights (`15,187`):** Preserved with `NULL` arrival delay.
- **Negative delays (`3,277,948` departure; `3,500,899` arrival):** Preserved untouched as valid early departures/arrivals.
- **Extreme delays (`12,310` flights `>= 300` min):** Preserved and flagged (`IS_EXTREME_DELAY = 1`).

## 3. Validation Results (`python/validation.py`)
All **12/12** automated validation checks **PASSED**:
- Raw vs. cleaned row count match (`5,819,079 == 5,819,079`)
- Zero duplicate rows
- Valid `FLIGHT_DATE` across `2015-01-01` to `2015-12-31`
- Exact preservation of cancellations, diversions, and negative delays
- `100%` airline name mapping
- `0` completed flights missing `ARRIVAL_DELAY`
- `0` scheduled arrival timestamps earlier than scheduled departure timestamps

## 4. Remaining Limitations & Readiness for Phase 3 (Oracle SQL)
- **October 2015 Numeric Airport IDs (`486,165` rows):** Marked with `IS_NUMERIC_AIRPORT_CODE = 1`. Because `airports.csv` only contains 3-letter IATA codes, in Oracle SQL (Phase 3) we should use `LEFT JOIN` to `airports.csv` so October 2015 flights are never silently dropped, or load an official DOT `L_AIRPORT_ID` lookup table if available.
- **Readiness:** **Ready for Phase 3 (Oracle SQL).** `data/processed/cleaned_flights.csv` has clean ISO dates/timestamps, clean integer formatting, and standard `NULL` representation.
