# Cleaning Log — Phase 2 Data Cleaning and Preprocessing

**Source:** `data/raw/flights.csv` (`5,819,079` rows × `31` columns), `data/raw/airlines.csv` (`14` rows × `2` columns)  
**Target:** `data/processed/cleaned_flights.csv` (`5,819,079` rows × `54` columns, `1,655,103,636` bytes / ~1.54 GB)  
**Pipeline Script:** `python/data_cleaning.py` (chunked processing, `chunksize=200,000`)

---

## 1. Record Removal & Modification Summary

| Action | Record Count | Reason |
|---|---:|---|
| **Rows Removed** | **0** | `0` duplicate rows exist; all cancelled (`89,884`) and diverted (`15,187`) flights are preserved for accurate cancellation rates and operational reporting. |
| **Negative Delays Modified** | **0** | `3,277,948` negative departure delays and `3,500,899` negative arrival delays represent legitimate early departures/arrivals and were preserved untouched. |
| **Missing Delay Values Filled** | **0** | Missing `DEPARTURE_DELAY` (`86,153`) and `ARRIVAL_DELAY` (`105,071`) occur only on cancelled/diverted flights and were left as `NULL` (empty in CSV) so average delay metrics are not biased toward zero. |

---

## 2. Transformations Applied (All 5,819,079 Rows)

1. **Date Standardization (`FLIGHT_DATE`):**
   - Constructed ISO date `YYYY-MM-DD` from `YEAR`, `MONTH`, and `DAY` (`2015-01-01` to `2015-12-31`).
2. **Time & Overnight Rollover Standardization:**
   - Formatted `SCHEDULED_DEPARTURE`, `DEPARTURE_TIME`, `WHEELS_OFF`, `WHEELS_ON`, `SCHEDULED_ARRIVAL`, and `ARRIVAL_TIME` into `HH:MM` string columns (`*_STR`).
   - Built full ISO timestamps (`SCHEDULED_DEPARTURE_DT`, `SCHEDULED_ARRIVAL_DT`, `DEPARTURE_DT`, `ARRIVAL_DT`) in `YYYY-MM-DD HH:MM:SS` format, normalizing `2400` to `00:00` of the next day and rolling over dates for:
     - `183,474` scheduled overnight flights (`IS_OVERNIGHT_SCHEDULED = 1`)
     - `232,819` actual overnight flights (`IS_OVERNIGHT_ACTUAL = 1`)
     - Early pre-midnight departures (`-1` day offset) and late post-midnight departures (`+1` day offset)
3. **Non-Destructive Identifier Standardization:**
   - Preserved original `AIRLINE`, `ORIGIN_AIRPORT`, and `DESTINATION_AIRPORT`.
   - Added `AIRLINE_STD`, `ORIGIN_AIRPORT_STD`, `DESTINATION_AIRPORT_STD` (trimmed, uppercase).
   - Joined `AIRLINE_NAME` from `airlines.csv` (`100%` match rate, `0` missing).
   - Added `IS_NUMERIC_AIRPORT_CODE` (`1` for `486,165` October 2015 rows using 5-digit DOT airport IDs).
4. **Status & Edge-Case Flags:**
   - Added `FLIGHT_STATUS` (`COMPLETED`: `5,714,008`; `CANCELLED`: `89,884`; `DIVERTED`: `15,187`).
   - Added `CANCELLATION_REASON_DESC` (`A`=Airline/Carrier, `B`=Weather, `C`=National Air System, `D`=Security).
   - Added `IS_NEGATIVE_DEP_DELAY`, `IS_NEGATIVE_ARR_DELAY`, and `IS_EXTREME_DELAY` (`12,310` flights with delay `>= 300` min).
5. **Oracle SQL-Ready Data Types:**
   - Cast nullable numeric fields (`DEPARTURE_DELAY`, `ARRIVAL_DELAY`, `TAXI_OUT`, `TAXI_IN`, `ELAPSED_TIME`, `AIR_TIME`, `SCHEDULED_TIME`, `DISTANCE`, delay breakdown columns, and HHMM columns) to Pandas nullable `Int64` so CSV outputs clean integers without `.0` suffixes and empty strings for `NULL`.
