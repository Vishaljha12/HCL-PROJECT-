# Oracle Database Setup & Data Loading Instructions

> [!IMPORTANT]
> **Environment Check:** Oracle Database (`sqlplus`, `sqlldr`, Oracle Windows services, and `oracledb`/`cx_Oracle`) is **not currently installed** on this machine. Follow the steps below to install Oracle Database locally (or via Docker) and load the cleaned dataset.

---

## Step 1: Install Oracle Database (Choose One Option)

### Option A — Docker (Fastest, Recommended since `docker.exe` is installed)
```powershell
docker run -d --name oracle-airline -p 1521:1521 -e ORACLE_PASSWORD=YourStrongPassword123 gvenzl/oracle-free:23-slim
```
### Option B — Native Windows Installation
Download **Oracle Database 23ai Free** or **Oracle Database 21c XE** from Oracle's official website and install it with port `1521`.

---

## Step 2: Create a Project User / Schema & Run DDL

Connect as `SYSDBA` (or `SYSTEM`) in SQL*Plus or SQL Developer:
```sql
ALTER SESSION SET CONTAINER = FREEPDB1; -- (or XEPDB1 for XE)
CREATE USER airline_analytics IDENTIFIED BY YourPassword123
  DEFAULT TABLESPACE USERS QUOTA UNLIMITED ON USERS;
GRANT CONNECT, RESOURCE, CREATE VIEW TO airline_analytics;
```
Then connect as `airline_analytics` and run `sql/01_create_tables.sql`:
```sql
@sql/01_create_tables.sql
```

---

## Step 3: Load Dimension & Fact Tables Using SQL*Loader (`sqlldr`)

**Why SQL*Loader?** `cleaned_flights.csv` has `5,819,079` rows (~1.54 GB). `sqlldr` with `DIRECT=TRUE` loads millions of rows in ~1–2 minutes while preserving `NULL`s cleanly.

### 3A. Control File for `DIM_AIRLINE` (`load_airlines.ctl`)
```text
OPTIONS (SKIP=1)
LOAD DATA
INFILE 'data/raw/airlines.csv'
TRUNCATE INTO TABLE DIM_AIRLINE
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
TRAILING NULLCOLS
(
    AIRLINE_CODE,
    AIRLINE_NAME
)
```

### 3B. Control File for `DIM_AIRPORT` (`load_airports.ctl`)
```text
OPTIONS (SKIP=1)
LOAD DATA
INFILE 'data/raw/airports.csv'
TRUNCATE INTO TABLE DIM_AIRPORT
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
TRAILING NULLCOLS
(
    AIRPORT_CODE,
    AIRPORT_NAME,
    CITY,
    STATE,
    COUNTRY,
    LATITUDE,
    LONGITUDE
)
```

### 3C. Control File for `FACT_FLIGHTS` (`load_flights.ctl`)
> Use `TRUNCATE` (not `APPEND`) on initial load so re-running never creates duplicate imports.

```text
OPTIONS (SKIP=1, DIRECT=TRUE, ERRORS=0)
LOAD DATA
INFILE 'data/processed/cleaned_flights.csv'
TRUNCATE INTO TABLE FACT_FLIGHTS
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
TRAILING NULLCOLS
(
    YEAR, MONTH, DAY, DAY_OF_WEEK, AIRLINE, FLIGHT_NUMBER, TAIL_NUMBER,
    ORIGIN_AIRPORT, DESTINATION_AIRPORT,
    SCHEDULED_DEPARTURE, DEPARTURE_TIME, DEPARTURE_DELAY, TAXI_OUT, WHEELS_OFF,
    SCHEDULED_TIME, ELAPSED_TIME, AIR_TIME, DISTANCE, WHEELS_ON, TAXI_IN,
    SCHEDULED_ARRIVAL, ARRIVAL_TIME, ARRIVAL_DELAY, DIVERTED, CANCELLED,
    CANCELLATION_REASON, AIR_SYSTEM_DELAY, SECURITY_DELAY, AIRLINE_DELAY,
    LATE_AIRCRAFT_DELAY, WEATHER_DELAY,
    AIRLINE_STD, AIRLINE_NAME, ORIGIN_AIRPORT_STD, DESTINATION_AIRPORT_STD,
    IS_NUMERIC_AIRPORT_CODE,
    FLIGHT_DATE DATE "YYYY-MM-DD",
    SCHEDULED_DEPARTURE_STR, DEPARTURE_TIME_STR, WHEELS_OFF_STR, WHEELS_ON_STR,
    SCHEDULED_ARRIVAL_STR, ARRIVAL_TIME_STR,
    IS_OVERNIGHT_SCHEDULED, IS_OVERNIGHT_ACTUAL,
    SCHEDULED_DEPARTURE_DT TIMESTAMP "YYYY-MM-DD HH24:MI:SS",
    SCHEDULED_ARRIVAL_DT   TIMESTAMP "YYYY-MM-DD HH24:MI:SS",
    DEPARTURE_DT           TIMESTAMP "YYYY-MM-DD HH24:MI:SS",
    ARRIVAL_DT             TIMESTAMP "YYYY-MM-DD HH24:MI:SS",
    FLIGHT_STATUS, CANCELLATION_REASON_DESC,
    IS_NEGATIVE_DEP_DELAY, IS_NEGATIVE_ARR_DELAY, IS_EXTREME_DELAY
)
```

Run `sqlldr` in order (`DIM_AIRLINE` -> `DIM_AIRPORT` -> `FACT_FLIGHTS`):
```bash
sqlldr userid=airline_analytics/YourPassword123@localhost:1521/FREEPDB1 control=load_airlines.ctl
sqlldr userid=airline_analytics/YourPassword123@localhost:1521/FREEPDB1 control=load_airports.ctl
sqlldr userid=airline_analytics/YourPassword123@localhost:1521/FREEPDB1 control=load_flights.ctl
```

---

## Step 4: Create Views & Run Verification
```sql
@sql/04_create_views.sql
@sql/05_validation_queries.sql
@sql/03_analysis_queries.sql
```
