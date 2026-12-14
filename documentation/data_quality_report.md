# Data Quality Report — Phase 1 Investigation

All metrics below were computed across **100% of records** (`5,819,079` rows in `flights.csv`, `14` rows in `airlines.csv`, `322` rows in `airports.csv`) using chunked Python processing (`chunksize=200,000`). **No records were modified or deleted.**

---

## 1. Duplicate Records
- `flights.csv`: **0** exact duplicate rows (verified via full-row 64-bit hashing across all chunks).
- `airlines.csv`: **0** duplicate rows.
- `airports.csv`: **0** duplicate rows.

---

## 2. Missing Values (`flights.csv`)

| Column | Missing Count | Missing % | Why It Is Missing |
|---|---:|---:|---|
| `CANCELLATION_REASON` | 5,729,195 | 98.4554% | Only populated when `CANCELLED == 1` (`89,884` flights). |
| `AIR_SYSTEM_DELAY`, `SECURITY_DELAY`, `AIRLINE_DELAY`, `LATE_AIRCRAFT_DELAY`, `WEATHER_DELAY` | 4,755,640 | 81.7250% | Only populated when arrival delay is `>= 15` minutes (`1,063,439` flights). |
| `ARRIVAL_DELAY`, `ELAPSED_TIME`, `AIR_TIME` | 105,071 | 1.8056% | Exact sum of cancelled (`89,884`) + diverted (`15,187`) flights. **0** completed flights are missing `ARRIVAL_DELAY`. |
| `ARRIVAL_TIME`, `WHEELS_ON`, `TAXI_IN` | 92,513 | 1.5898% | Missing for cancelled flights (`89,884`) and some diverted flights (`2,629`). |
| `TAXI_OUT`, `WHEELS_OFF` | 89,047 | 1.5303% | Missing for cancelled flights that did not take off. |
| `DEPARTURE_TIME`, `DEPARTURE_DELAY` | 86,153 | 1.4805% | Missing for cancelled flights that never left the gate. |
| `TAIL_NUMBER` | 14,721 | 0.2530% | Missing for some cancelled flights where an aircraft was not assigned/logged. |
| `SCHEDULED_TIME` | 6 | 0.0001% | Minor source omission (6 flights out of 5.8M). |

In `airports.csv`, `LATITUDE` and `LONGITUDE` are missing for **3** airports (`0.9317%`), including `UST` (Northeast Florida Regional Airport).

---

## 3. Airport Code Format Anomaly (Important Discovery)
- `flights.csv` contains **628** unique `ORIGIN_AIRPORT` codes and **629** unique `DESTINATION_AIRPORT` codes.
- Of these, **306 origin codes** and **307 destination codes** are **5-digit numeric DOT airport IDs** (used in October 2015 instead of 3-letter IATA codes).
- These numeric codes do **not** match `airports.csv` (`IATA_CODE`), so they must be handled/mapped in Phase 2 before joining to `airports.csv`.

---

## 4. Time & Consistency Checks
- **HHMM Time Validity:** `0` values `< 0`, `0` values `> 2400`, `0` values with minutes `>= 60`.
- **`2400` Midnight Representation:** `DEPARTURE_TIME` (`513`), `WHEELS_OFF` (`727`), `WHEELS_ON` (`2,005`), `SCHEDULED_ARRIVAL` (`2`), `ARRIVAL_TIME` (`2,456`) use `2400` to represent midnight (`00:00`).
- **Same Origin & Destination:** `0` flights.
- **Non-Positive Distance / Air Time / Elapsed Time:** `0` flights.

---

## 5. Project-Specific Edge Cases

1. **Cancelled Flights with Missing Times:**
   - Total cancelled: **89,884** (`1.5446%`).
   - Missing `DEPARTURE_TIME`: **86,153**; present `DEPARTURE_TIME`: **3,731** (pushed back from gate before returning and cancelling).
   - Missing `ARRIVAL_TIME`: **89,884** (100% of cancelled flights).
   - *Conclusion:* Expected operational behavior, **not errors**. Do not delete them, as they are needed for cancellation rate calculations.

2. **Negative Delays (Early Departures / Arrivals):**
   - Negative `DEPARTURE_DELAY`: **3,277,948** flights (min `-82` min).
   - Negative `ARRIVAL_DELAY`: **3,500,899** flights (min `-87` min).
   - *Conclusion:* Valid flights that departed or arrived ahead of schedule. **Must be kept** for accurate average delay calculations.

3. **Overnight Flights:**
   - Scheduled overnight (`SCHEDULED_ARRIVAL < SCHEDULED_DEPARTURE`): **183,474** flights.
   - Actual overnight (`ARRIVAL_TIME < DEPARTURE_TIME`): **232,819** flights.
   - *Conclusion:* Normal red-eye or late-evening flights crossing midnight (e.g., scheduled `21:00`, arriving `05:10` next day). Phase 2 timestamp engineering must account for next-day rollover.

4. **Missing Arrival Delays:**
   - Total missing `ARRIVAL_DELAY`: **105,071** (`89,884` cancelled + `15,187` diverted; `0` among normal completed flights).
   - *Conclusion:* Structurally missing because cancelled/diverted flights did not complete their scheduled arrival.

5. **Unusually Large Delays:**
   - `DEPARTURE_DELAY >= 300` min (5+ hours): **11,401** flights (max `1,988` min).
   - `ARRIVAL_DELAY >= 300` min (5+ hours): **11,149** flights (max `1,971` min).
   - *Conclusion:* Extreme delays (e.g., severe weather, mechanical/overnight crew delays) are rare (`~0.19%`) but real; keep and analyze rather than blindly dropping.
