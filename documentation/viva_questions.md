# Viva Questions & Answers (42 Questions) — Airline Delay and Cancellation Analysis

---

## A. Python and Pandas (6 Questions)

**1. Why did we use Pandas for this project?**  
Pandas provides fast, expressive tabular data structures (`DataFrame` and `Series`) for inspecting schemas, computing aggregations (`groupby`), handling missing values (`NaN`), parsing dates/timestamps, and exporting SQL-ready CSVs.

**2. How did we handle a 565 MB CSV (`5.82M` rows) without crashing memory?**  
We used `pd.read_csv(..., chunksize=200_000)` in `phase1_profiler.py`, `data_cleaning.py`, `validation.py`, and `test_validation.py`. Each 200,000-row chunk is processed and aggregated incrementally, keeping RAM usage low.

**3. Why did we specify `dtype` explicitly when reading `flights.csv`?**  
In `flights.csv`, `ORIGIN_AIRPORT` and `DESTINATION_AIRPORT` contain 3-letter strings in 11 months and 5-digit numbers in October 2015. Explicit `dtype={"ORIGIN_AIRPORT": "string"}` prevents Pandas `DtypeWarning` and avoids type-inference bugs.

**4. What is the difference between `int64` and Pandas nullable `Int64`?**  
Standard NumPy `int64` cannot store `NaN`, so Pandas converts integer columns with missing values into `float64` (adding `.0` like `-11.0`). Nullable `Int64` preserves both exact integers (`-11`) and `<NA>` (empty string in CSV for SQL `NULL`).

**5. How did we check for duplicate rows across 5.82M rows in chunks?**  
We used `pd.util.hash_pandas_object(chunk, index=False)` to compute 64-bit row hashes per chunk and tracked seen hashes in a Python `set`, confirming `0` exact duplicate rows.

**6. Why did we use NumPy alongside Pandas?**  
NumPy powers vectorized conditional logic (`np.where` for `FLIGHT_STATUS`), fast array math (`np.square`, `np.floor`, `np.sqrt` for exact chunked standard deviations), and histogram binning.

---

## B. Data Cleaning (6 Questions)

**7. Why can delay values be negative, and how did we handle them?**  
A negative delay means a flight departed or arrived **earlier than scheduled** (e.g., `-11` minutes). We preserved all `3,277,948` negative departure delays and `3,500,899` negative arrival delays untouched. Replacing them with `0` would falsely inflate Avg Arrival Delay from `4.41` min to `12.09` min.

**8. How did we handle cancelled flights?**  
We preserved all `89,884` cancelled flights (`1.54%`) with `FLIGHT_STATUS = 'CANCELLED'` and left their missing actual departure/arrival times and `ARRIVAL_DELAY` as `NULL`. That keeps cancellation rates exact while excluding them from `AVG(ARRIVAL_DELAY)`.

**9. Why did we NOT fill missing delay values with zero?**  
Missing `ARRIVAL_DELAY` (`105,071` rows) occurs **exclusively** on cancelled (`89,884`) and diverted (`15,187`) flights. Filling them with `0` would falsely count cancelled flights as "on-time" and artificially lower average delays.

**10. How did we handle overnight flights and `2400` midnight times?**  
In `data_cleaning.py`, `2400` is normalized to `00:00` of the next day. When `SCHEDULED_ARRIVAL < SCHEDULED_DEPARTURE` (`183,474` flights) or `ARRIVAL_TIME < DEPARTURE_TIME` (`232,819` flights), we add `+1` day to the arrival timestamp; for early pre-midnight departures (`-1` day), we subtract `1` day.

**11. What airport code anomaly did we find in October 2015?**  
In Month 10 (`486,165` rows), DOT used 5-digit numeric airport IDs (`306` origin codes, `307` destination codes) instead of 3-letter IATA codes. We preserved the original columns and added `IS_NUMERIC_AIRPORT_CODE = 1` so those rows are never silently dropped.

**12. Why did we keep original columns alongside standardized (`*_STD`) columns?**  
Following non-destructive data engineering best practices, keeping original `AIRLINE`, `ORIGIN_AIRPORT`, and `DESTINATION_AIRPORT` guarantees full auditability back to the raw source.

---

## C. SQL and Oracle (6 Questions)

**13. Why use Oracle SQL after Python?**  
Python excels at chunked cleaning and data science, while Oracle SQL provides persistent relational storage, ACID integrity (PKs/FKs/CHECK constraints), indexed multi-user querying, and reusable views (`VW_*`) that BI tools like Power BI consume directly.

**14. What is `GROUP BY` and how did we use it?**  
`GROUP BY` groups rows sharing a key (e.g., `AIRLINE_STD` or `MONTH_NUM`) so aggregate functions like `COUNT(*)`, `SUM(...)`, and `AVG(...)` compute one summary row per group.

**15. What is the difference between `WHERE` and `HAVING`?**  
`WHERE` filters individual rows *before* grouping (e.g., `WHERE AIRLINE_STD IN ('AA', 'DL', 'UA')`), whereas `HAVING` filters aggregated groups *after* `GROUP BY` (e.g., `HAVING COUNT(*) >= 1000` for routes).

**16. Why did we use `CASE WHEN` inside `SUM()` for cancellation rate?**  
`SUM(CASE WHEN CANCELLED = 1 THEN 1 ELSE 0 END) / COUNT(*) * 100` counts cancelled flights cleanly in a single table scan without needing a separate subquery.

**17. What is a Common Table Expression (CTE), and why did we use it for Top 5 routes?**  
A CTE (`WITH ROUTE_METRICS AS (...)`) defines a readable temporary result set for a query. We used one CTE to compute per-route metrics and a second CTE with `ROW_NUMBER()` to rank and filter `WORST_RANK <= 5`.

**18. Why did we use `ROW_NUMBER()` instead of just `FETCH FIRST 5 ROWS`?**  
`ROW_NUMBER() OVER (ORDER BY AVG_ARR_DELAY_MIN DESC, AVG_DEP_DELAY_MIN DESC, CANCELLATION_RATE_PCT DESC, TOTAL_FLIGHTS DESC, ORIGIN_AIRPORT_STD ASC, DESTINATION_AIRPORT_STD ASC)` makes tie-breaking explicit and deterministic.

---

## D. Database Design (5 Questions)

**19. What is a primary key?**  
A Primary Key (`PK`) uniquely identifies each row in a table and cannot be `NULL` (e.g., `FLIGHT_ID` in `FACT_FLIGHTS`, `AIRLINE_CODE` in `DIM_AIRLINE`).

**20. Why did we use a surrogate key (`FLIGHT_ID`) for `FACT_FLIGHTS`?**  
No natural column combination is guaranteed unique without checking multi-leg or rescheduled flights, so `NUMBER(12) GENERATED ALWAYS AS IDENTITY` guarantees a clean, fast primary key.

**21. What is a star schema?**  
A Star Schema organizes data into one central **Fact table** (`FACT_FLIGHTS`) containing quantitative metrics (delays, distance, flags) surrounded by **Dimension tables** (`DIM_AIRLINE`, `DIM_AIRPORT`, `DIM_DATE`) containing descriptive attributes.

**22. Why did we enforce Foreign Keys on `DIM_AIRLINE` and `DIM_DATE`, but not `DIM_AIRPORT`?**  
`DIM_AIRLINE` and `DIM_DATE` have `100%` match rates, whereas `486,165` October 2015 flights use 5-digit numeric airport IDs absent from `airports.csv`. Using `LEFT JOIN` to `DIM_AIRPORT` avoids rejecting those 486k flights on import.

**23. Why did we create indexes on `FACT_FLIGHTS`?**  
With `5.82M` rows, indexes on `FLIGHT_DATE`, `AIRLINE_STD`, `ORIGIN_AIRPORT_STD`, `DESTINATION_AIRPORT_STD`, `FLIGHT_STATUS`, and `(ORIGIN_AIRPORT_STD, DESTINATION_AIRPORT_STD)` speed up `JOIN` and `GROUP BY` queries dramatically.

---

## E. Power BI and DAX (5 Questions)

**24. How does Power BI connect to Oracle Database?**  
Via Power BI Desktop's **Get Data -> Oracle Database** connector (using Oracle Client / ODAC or managed ODP.NET), importing or DirectQuerying our 6 `VW_*` views or Star Schema tables.

**25. Why connect Power BI to SQL views (`VW_*`) instead of raw CSVs?**  
SQL views pre-aggregate or standardize KPIs consistently in one place, reduce Power BI memory footprint, and ensure Python, SQL, and Power BI use identical business logic.

**26. How is Cancellation Rate written in DAX?**  
`Cancellation Rate % = DIVIDE(SUM(FACT_FLIGHTS[CANCELLED]), COUNTROWS(FACT_FLIGHTS), 0) * 100`.

**27. How does DAX `AVERAGE(FACT_FLIGHTS[ARRIVAL_DELAY])` handle `NULL`s?**  
Just like SQL `AVG()`, DAX `AVERAGE()` automatically ignores `BLANK()` (`NULL`) values, so cancelled and diverted flights are excluded from the denominator.

**28. How do Star Schema relationships work in Power BI?**  
`DIM_AIRLINE` and `DIM_DATE` connect to `FACT_FLIGHTS` with **One-to-Many (`1:*`)** single-direction filter relationships, so slicers on Month or Airline filter `FACT_FLIGHTS` cleanly.

---

## F. Data Visualization (4 Questions)

**29. Why use a dual-axis chart for Monthly Cancellation Rate and Avg Delay?**  
Cancellation rate is a percentage (`0.45%–4.78%`) while delay is in minutes (`-0.78–13.99`), so a dual-axis bar + line chart lets viewers compare both trends on one timeline without scale compression.

**30. Why did we color negative delay bars green in `02_data_cleaning.ipynb`?**  
Visualizing `< 0` delays in green highlights that early departures/arrivals make up more than half of all flights (`3.28M` / `3.50M`) and are normal operations.

**31. Why is a minimum flight threshold (`>= 1,000`) critical before plotting Top 5 Worst Routes?**  
Without it, 2–3 flight routes (`GJT -> ASE`, `FAR -> JMS`) distort rankings with extreme or `NaN` averages, misleading business stakeholders.

**32. Which chart types fit each KPI best?**  
KPI cards for headline metrics, horizontal bar charts for airline/route rankings, line/combo charts for monthly trends, and geographic maps (using `LATITUDE`/`LONGITUDE` from `DIM_AIRPORT`) for airport delays.

---

## G. Business Insights (5 Questions)

**33. How is cancellation rate calculated?**  
`Cancellation Rate (%) = (Cancelled Flights / Total Scheduled Flights) * 100`. For 2015: `(89,884 / 5,819,079) * 100 = 1.54%`.

**34. How is On-Time Performance calculated?**  
Per U.S. DOT standards, a completed flight arriving `< 15` minutes late is on-time: `(4,650,569 / 5,714,008) * 100 = 81.39%`.

**35. Which airline had the best and worst arrival delay in 2015?**  
**Best:** Alaska Airlines (`AS`) at `-0.98` min (early on average), followed by Delta (`DL`) at `0.19` min. **Worst:** Spirit Air Lines (`NK`) at `14.47` min.

**36. Which month had the highest cancellations vs. highest delays?**  
**February** had the highest cancellation rate (`4.78%`, winter storms), while **June** had the highest average arrival delay (`9.60` min, summer peak travel & thunderstorms).

**37. What was the worst high-volume route in 2015?**  
`DFW -> TYS` (`1,626` flights) had the highest average arrival delay at `18.50` minutes, followed by `ORD -> DEN` (`5,613` flights, `18.14` min).

---

## H. Project Architecture and Challenges (5 Questions)

**38. Explain the end-to-end architecture in simple terms.**  
Raw Kaggle CSVs -> Python (`phase1_profiler.py` & `data_cleaning.py`) cleans and standardizes into `cleaned_flights.csv` -> Oracle SQL (`01_create_tables.sql` + `sqlldr`) loads into a Star Schema and exposes 6 views -> Power BI visualizes the views -> QA (`test_validation.py`) verifies numbers end-to-end.

**39. How did we verify the average delay for three airlines?**  
In `python/test_validation.py`, we computed exact metrics for **`AA`** (`8.90` dep / `3.45` arr), **`DL`** (`7.37` dep / `0.19` arr), and **`UA`** (`14.44` dep / `5.43` arr), and created matching Query #7 in `sql/05_validation_queries.sql` with a `<= 0.01` tolerance rule.

**40. What happens if you reload `FACT_FLIGHTS` using `sqlldr`?**  
Our `load_flights.ctl` uses `TRUNCATE INTO TABLE FACT_FLIGHTS` (not `APPEND`), preventing duplicate imports on re-runs.

**41. What was the biggest data quality challenge in this dataset?**  
Discovering that October 2015 (`486,165` rows) switched airport codes to 5-digit numeric DOT IDs. Handling this non-destructively with `IS_NUMERIC_AIRPORT_CODE` and `LEFT JOIN` prevented silent data loss.

**42. Why is `data/raw/` never committed to GitHub or modified?**  
Raw data (`~565 MB`) is immutable source-of-truth evidence and exceeds GitHub's 100 MB file limit; `.gitignore` excludes raw/processed CSVs while `README.md` documents exact Kaggle download and reproduction steps.
