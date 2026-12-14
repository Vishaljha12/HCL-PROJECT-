# Oracle Database Design — Star Schema

## 1. Schema Overview
We use a **Star Schema** centered on `FACT_FLIGHTS` (one row per US domestic flight in 2015 = `5,819,079` rows), surrounded by three dimension tables:
- `DIM_AIRLINE` (`14` rows — from `data/raw/airlines.csv`)
- `DIM_AIRPORT` (`322` rows — from `data/raw/airports.csv`)
- `DIM_DATE` (`365` rows — generated for `2015-01-01` to `2015-12-31`)

This design avoids unnecessary joins, supports fast aggregations in Oracle SQL, and maps directly to a Power BI Star Schema in Phase 4.

---

## 2. Tables, Keys, and Constraints

### `DIM_AIRLINE`
- **Primary Key:** `AIRLINE_CODE VARCHAR2(10)`
- **Columns:** `AIRLINE_NAME VARCHAR2(100) NOT NULL`
- **Coverage:** 100% of `FACT_FLIGHTS.AIRLINE_STD` values match `DIM_AIRLINE.AIRLINE_CODE`, so `FK_FLIGHTS_AIRLINE` is enforced.

### `DIM_AIRPORT`
- **Primary Key:** `AIRPORT_CODE VARCHAR2(10)`
- **Columns:** `AIRPORT_NAME VARCHAR2(200) NOT NULL`, `CITY VARCHAR2(100) NOT NULL`, `STATE VARCHAR2(10) NOT NULL`, `COUNTRY VARCHAR2(50) NOT NULL`, `LATITUDE NUMBER(9,6)`, `LONGITUDE NUMBER(9,6)`
- **Documented Limitation (October 2015 Numeric IDs):** `airports.csv` contains 322 3-letter IATA codes (`LATITUDE`/`LONGITUDE` are `NULL` for 3 airports). In October 2015 (`486,165` rows), `flights.csv` uses 5-digit numeric DOT airport IDs (`306` origin codes, `307` destination codes). Because those numeric IDs are not in `airports.csv`, we **do not** enforce a strict foreign key constraint from `FACT_FLIGHTS` to `DIM_AIRPORT`—otherwise all 486,165 October 2015 rows would be rejected during import. Instead, analytical views use `LEFT JOIN` to `DIM_AIRPORT` and index `ORIGIN_AIRPORT_STD` and `DESTINATION_AIRPORT_STD`.

### `DIM_DATE`
- **Primary Key:** `FLIGHT_DATE DATE`
- **Columns:** `YEAR_NUM`, `MONTH_NUM`, `MONTH_NAME`, `DAY_NUM`, `DAY_OF_WEEK`, `DAY_NAME`, `QUARTER_NUM`, `IS_WEEKEND` (all `NOT NULL`).
- **Coverage:** 100% of `FACT_FLIGHTS.FLIGHT_DATE` values match `DIM_DATE.FLIGHT_DATE`, so `FK_FLIGHTS_DATE` is enforced.

### `FACT_FLIGHTS`
- **Primary Key:** `FLIGHT_ID NUMBER(12) GENERATED ALWAYS AS IDENTITY` (surrogate key ensuring uniqueness for all 5,819,079 flight records).
- **Foreign Keys:** `FK_FLIGHTS_AIRLINE` (`AIRLINE_STD` -> `DIM_AIRLINE`), `FK_FLIGHTS_DATE` (`FLIGHT_DATE` -> `DIM_DATE`).
- **Check Constraints:**
  - `CHK_FLIGHT_STATUS`: `FLIGHT_STATUS IN ('COMPLETED', 'CANCELLED', 'DIVERTED')`
  - `CHK_CANCELLED_FLAG`: `CANCELLED IN (0, 1)`
  - `CHK_DIVERTED_FLAG`: `DIVERTED IN (0, 1)`
- **Indexes (for fast aggregation & Power BI views):**
  - `IDX_FACT_FLIGHTS_DATE` (`FLIGHT_DATE`)
  - `IDX_FACT_FLIGHTS_AIRLINE` (`AIRLINE_STD`)
  - `IDX_FACT_FLIGHTS_ORIGIN` (`ORIGIN_AIRPORT_STD`)
  - `IDX_FACT_FLIGHTS_DEST` (`DESTINATION_AIRPORT_STD`)
  - `IDX_FACT_FLIGHTS_STATUS` (`FLIGHT_STATUS`)
  - `IDX_FACT_FLIGHTS_ROUTE` (`ORIGIN_AIRPORT_STD`, `DESTINATION_AIRPORT_STD`)
