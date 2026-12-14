# Dataset Profile — 2015 Flight Delays and Cancellations

## 1. Dataset Metadata
- **Dataset Title:** 2015 Flight Delays and Cancellations
- **Kaggle URL:** https://www.kaggle.com/datasets/usdot/flight-delays
- **Author / Source:** U.S. Department of Transportation (DOT) — Bureau of Transportation Statistics (BTS)
- **License:** CC0: Public Domain
- **Download Date:** 2026-12-14
- **Date Range Covered:** `2015-01-01` to `2015-12-31` (all 12 months of 2015)
- **Raw Data Location:** `data/raw/` (untouched original CSV files)

## 2. File Inventory

| File Name | Size (Bytes) | Size (MB) | Rows | Columns | Purpose |
|---|---:|---:|---:|---:|---|
| `flights.csv` | 592,406,591 | 564.96 | 5,819,079 | 31 | Main US domestic flight records (delays, cancellations, times) |
| `airlines.csv` | 359 | < 0.01 | 14 | 2 | Lookup table mapping IATA airline codes to airline names |
| `airports.csv` | 23,867 | 0.02 | 322 | 7 | Lookup table mapping IATA airport codes to names, cities, states, coordinates |

## 3. High-Level Cardinality (Exact Full-Dataset Counts)
- **Unique Airlines:** 14 (`AA`, `AS`, `B6`, `DL`, `EV`, `F9`, `HA`, `MQ`, `NK`, `OO`, `UA`, `US`, `VX`, `WN`) — 100% match with `airlines.csv`.
- **Unique Origin Airports:** 628 (includes 322 standard 3-letter IATA codes + 306 5-digit numeric DOT airport IDs from October 2015).
- **Unique Destination Airports:** 629 (includes 322 standard 3-letter IATA codes + 307 5-digit numeric DOT airport IDs from October 2015).
- **Unique Routes (`ORIGIN_AIRPORT -> DESTINATION_AIRPORT`):** 8,609.

## 4. Numeric Summary (`flights.csv` — Full 5,819,079-Row Exact Statistics)

| Column | Non-Null Count | Mean | Std Dev | Min | Max |
|---|---:|---:|---:|---:|---:|
| `DEPARTURE_DELAY` (min) | 5,732,926 | 9.37 | 37.08 | -82.0 | 1,988.0 |
| `ARRIVAL_DELAY` (min) | 5,714,008 | 4.41 | 39.27 | -87.0 | 1,971.0 |
| `DISTANCE` (miles) | 5,819,079 | 822.36 | 607.78 | 21.0 | 4,983.0 |
| `SCHEDULED_TIME` (min) | 5,819,073 | 141.69 | 75.21 | 18.0 | 718.0 |
| `ELAPSED_TIME` (min) | 5,714,008 | 137.01 | 74.21 | 14.0 | 766.0 |
| `AIR_TIME` (min) | 5,714,008 | 113.51 | 72.23 | 7.0 | 690.0 |
| `CANCELLED` | 5,819,079 | 0.0154 | 0.1233 | 0.0 | 1.0 |
| `DIVERTED` | 5,819,079 | 0.0026 | 0.0510 | 0.0 | 1.0 |
