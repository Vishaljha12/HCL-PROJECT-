# Edge-Case Testing Report — Phase 5

All five domain edge cases were tested across all `5,819,079` rows in `python/test_validation.py`.

---

## A. Cancelled Flights
- **Test:** Verify cancelled flights (`89,884`) are preserved, missing arrival times (`89,884`) and missing departure times (`86,153`) do not cause errors, and `0` cancelled flights have a non-null `ARRIVAL_DELAY`.
- **Result:** **PASS** (`0` cancelled flights included in `AVG(ARRIVAL_DELAY)`).

## B. Negative Delays (Early Departures / Arrivals)
- **Test:** Verify all `3,277,948` negative departure delays and `3,500,899` negative arrival delays are preserved untouched, and measure the distortion if negative values were wrongly replaced with `0`.
- **Observed Distortion Proof:**
  - **Actual Avg Departure Delay (with negatives):** **`9.37` min** vs. if zeroed: **`12.11` min** (`+2.74` min error).
  - **Actual Avg Arrival Delay (with negatives):** **`4.41` min** vs. if zeroed: **`12.09` min** (`+7.68` min error — nearly 3× higher!).
- **Result:** **PASS** — Negative delays are preserved in both Python and SQL.

## C. Overnight Flights
- **Test:** Verify `183,474` scheduled overnight flights have `SCHEDULED_ARRIVAL_DT > SCHEDULED_DEPARTURE_DT` after date rollover, and `232,819` actual overnight flights have `ELAPSED_TIME > 0` (confirming that `ARRIVAL_TIME < DEPARTURE_TIME` by clock time is valid overnight travel, not a negative duration).
- **Result:** **PASS** (`0` invalid scheduled timestamp orders; `0` non-positive `ELAPSED_TIME` values).

## D. Missing Delay Values & Denominators
- **Test:** Verify `DEPARTURE_DELAY` denominator (`5,732,926`) and `ARRIVAL_DELAY` denominator (`5,714,008` completed flights) exclude `NULL`s rather than treating `NULL` as `0`.
- **Result:** **PASS** (`0` completed flights missing `ARRIVAL_DELAY`).

## E. Route Analysis (Minimum Volume Filter)
- **Test:** Compare Top 5 worst routes **without** a minimum flight count filter vs. **with** `>= 1,000` flights.
- **Observed Distortion Proof (Unfiltered):** Without a volume threshold, tiny 2–3 flight routes (`GJT -> ASE` with `3` flights, `FAR -> JMS` with `2` flights, `GSO -> ROA` with `2` flights) appear at the top with `NaN` arrival delays due to diversions.
- **Result:** **PASS** — Requiring `>= 1,000` flights produces meaningful, high-confidence worst routes (`DFW -> TYS`, `ORD -> DEN`, `RIC -> LGA`, `SBN -> ORD`, `RDU -> LGA`).
