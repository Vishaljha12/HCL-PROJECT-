# KPI Definitions — Airline Delay and Cancellation Analysis

All KPIs below follow aviation analytics standards and **preserve negative delays** (early departures/arrivals).

---

## 1. Total Flights
$$\text{Total Flights} = \text{COUNT}(*)$$
Includes all scheduled US domestic flights in `FACT_FLIGHTS` (`COMPLETED`, `CANCELLED`, and `DIVERTED`).

## 2. Cancellation Rate (%)
$$\text{Cancellation Rate (\%)} = \left(\frac{\text{SUM(CASE WHEN CANCELLED = 1 THEN 1 ELSE 0 END)}}{\text{COUNT}(*)}\right) \times 100$$
- **Scope:** All scheduled flights (`CANCELLED = 1` divided by total flights).

## 3. Average Departure Delay (Minutes)
$$\text{Average Departure Delay} = \frac{\text{SUM(DEPARTURE\_DELAY)}}{\text{COUNT(DEPARTURE\_DELAY)}}$$
- **Included:** Flights with non-null `DEPARTURE_DELAY` (`COMPLETED` + `DIVERTED` + `3,731` cancelled flights that pushed back from the gate before cancelling). Negative values (early departures) are **preserved**.
- **Excluded:** Cancelled flights that never left the gate (`DEPARTURE_DELAY IS NULL`, `86,153` flights) because they have no departure time; filling them with `0` would artificially lower the average delay.

## 4. Average Arrival Delay (Minutes)
$$\text{Average Arrival Delay} = \frac{\text{SUM(ARRIVAL\_DELAY)}}{\text{COUNT(ARRIVAL\_DELAY)}}$$
- **Included:** Completed flights (`FLIGHT_STATUS = 'COMPLETED'`, where `ARRIVAL_DELAY IS NOT NULL`). Negative values (early arrivals) are **preserved**.
- **Excluded:** Cancelled (`89,884`) and diverted (`15,187`) flights because they never arrived at their scheduled destination (`ARRIVAL_DELAY IS NULL`).

## 5. On-Time Flight Percentage (%)
Following the U.S. DOT / BTS standard, a flight is considered **On-Time** if it **completed** its flight and arrived **less than 15 minutes late** (`ARRIVAL_DELAY < 15`, which includes early/negative arrival delays and `0` to `14` minute delays):
$$\text{On-Time Percentage (\%)} = \left(\frac{\text{COUNT(CASE WHEN FLIGHT\_STATUS = 'COMPLETED' AND ARRIVAL\_DELAY < 15 THEN 1 END)}}{\text{COUNT(CASE WHEN FLIGHT\_STATUS = 'COMPLETED' THEN 1 END)}}\right) \times 100$$

## 6. Top 5 Worst Flight Routes (Tie-Breaking & Minimum Volume)
- **Route Definition:** Directed pair `(ORIGIN_AIRPORT_STD, DESTINATION_AIRPORT_STD)` (e.g., `ORD -> LGA`).
- **Minimum Volume Filter:** Routes with at least `1,000` flights in 2015 (`HAVING COUNT(*) >= 1000`) to avoid single-flight outliers dominating the ranking.
- **Ranking Metric:** Highest `AVG(ARRIVAL_DELAY)` (descending).
- **Tie-Breaking Rule:**
  1. Higher `AVG(DEPARTURE_DELAY)` (descending)
  2. Higher `CANCELLATION_RATE_PCT` (descending)
  3. Higher `TOTAL_FLIGHTS` (descending)
  4. Alphabetical `ORIGIN_AIRPORT_STD`, `DESTINATION_AIRPORT_STD` (ascending)
  Implemented deterministically using `ROW_NUMBER() OVER (...)` (or `DENSE_RANK()` when displaying ties).
