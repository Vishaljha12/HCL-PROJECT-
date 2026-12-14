# Phase 1 Summary — Dataset Collection and Understanding

## 1. Selected Dataset & Rationale
We selected the **2015 Flight Delays and Cancellations** dataset from Kaggle (`usdot/flight-delays`), originally published by the **U.S. Department of Transportation (DOT) / Bureau of Transportation Statistics (BTS)** under the **CC0: Public Domain** license.

**Why it was selected:**
- Contains **5,819,079** real US domestic flight records across all 12 months of 2015 (`2015-01-01` to `2015-12-31`).
- Includes supporting lookup tables (`airlines.csv` with 14 airlines and `airports.csv` with 322 airports).
- Contains every column required for Python, Oracle SQL, and Power BI analyses (delays, cancellations, airlines, airports, dates, times, and routes).

## 2. Does It Meet All Project Requirements?
**Yes — 100% feasible:**
- Average departure & arrival delay by airline (`AIRLINE`, `DEPARTURE_DELAY`, `ARRIVAL_DELAY`, `airlines.csv`)
- Average delay by origin & destination airport (`ORIGIN_AIRPORT`, `DESTINATION_AIRPORT`, `airports.csv`)
- Cancellation rates by airline, airport, and month (`CANCELLED`, `CANCELLATION_REASON`)
- Monthly delay and cancellation trends (`MONTH`, `YEAR`)
- Top 5 worst flight routes (`ORIGIN_AIRPORT` + `DESTINATION_AIRPORT`)

## 3. Key Limitations & Data Quirks Found
1. **October 2015 Numeric Airport IDs:** In October 2015, DOT used 5-digit numeric airport IDs (`306` origin codes, `307` destination codes) instead of 3-letter IATA codes. These do not join directly to `airports.csv` without mapping.
2. **Midnight `2400` & Overnight Rollover:** Time columns use `HHMM` integers including `2400` for midnight, and `183,474` scheduled / `232,819` actual flights cross midnight.
3. **Structural Missingness:** Cancelled (`89,884`) and diverted (`15,187`) flights account for 100% of missing `ARRIVAL_DELAY` values (`105,071`).

## 4. Plan for Phase 2 (Data Cleaning & Preparation)
1. Map October 2015 5-digit numeric airport IDs to standard 3-letter IATA codes (or handle unmapped codes cleanly).
2. Standardize `HHMM` time columns (e.g., handling `2400`) and build clean flight date/timestamp fields that respect overnight flights.
3. Preserve negative delays (early flights) and cancelled flights (for cancellation rate KPIs), while separating completed vs. cancelled/diverted flights appropriately for delay KPIs.
4. Export cleaned, analysis-ready datasets to `data/processed/` for Python verification, Oracle SQL loading, and Power BI modeling.
