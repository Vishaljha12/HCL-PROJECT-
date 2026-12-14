# Project Limitations

1. **October 2015 Numeric Airport IDs (`486,165` rows):**
   - In October 2015, the U.S. DOT switched `ORIGIN_AIRPORT` and `DESTINATION_AIRPORT` from 3-letter IATA codes to 5-digit numeric airport IDs (`306` origin IDs, `307` destination IDs). Because `airports.csv` only contains 3-letter IATA codes, October flights are flagged (`IS_NUMERIC_AIRPORT_CODE = 1`) and joined via `LEFT JOIN` in SQL rather than a strict foreign key.
2. **Missing Coordinates in `airports.csv`:**
   - `3` of `322` airports (`0.93%`, including `UST`) lack `LATITUDE` and `LONGITUDE`.
3. **Local-Time Duration vs. Elapsed Time:**
   - `DEPARTURE_TIME` and `ARRIVAL_TIME` are recorded in each airport's local time zone, so `ARRIVAL_DT - DEPARTURE_DT` differs from `ELAPSED_TIME` on cross-timezone flights.
4. **Delay Cause Breakdown Scope:**
   - `AIR_SYSTEM_DELAY`, `SECURITY_DELAY`, `AIRLINE_DELAY`, `LATE_AIRCRAFT_DELAY`, and `WEATHER_DELAY` are populated only for flights delayed `>= 15` minutes (`1,063,439` rows, `18.27%`).
5. **Environment Items Pending Manual Execution:**
   - Oracle Database is not installed locally, so `sql/01`–`05` scripts have not been executed against a live Oracle instance.
   - Power BI Desktop `.pbix` file has not been created yet.
