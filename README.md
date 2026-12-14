# Airline Delay and Cancellation Analysis

## 1. Project Title
**Airline Delay and Cancellation Analysis (2015 US Domestic Flights)** — Industry-Oriented Data Analytics Project (Domain: Travel, Transportation & Food).

## 2. Project Overview
This project builds a complete, reproducible Data Analytics pipeline over **5,819,079** real US domestic flight records from 2015. It combines **Python** (chunked profiling, preprocessing, and automated QA), **Oracle SQL** (Star Schema design, 16 analytical queries, and 6 BI views), and **Power BI** (planned 4-page interactive dashboard).

## 3. Problem Statement
Raw aviation logs contain millions of records with complex operational edge cases: cancelled flights missing actual times, negative delays from early departures/arrivals, overnight flights crossing midnight, and inconsistent airport identifiers. Without careful data engineering, standard aggregations can silently drop data or distort average delays by nearly 3×.

## 4. Business Objectives
1. Measure average departure and arrival delays by **airline** (and verify 3 airlines: `AA`, `DL`, `UA`).
2. Analyze average delays by **origin and destination airport**.
3. Quantify **cancellation rates** by airline, airport, and month.
4. Track **monthly delay and cancellation trends** across 2015.
5. Identify the **top 5 worst flight routes** with deterministic tie-breaking.

## 5. Dataset Source & Description
- **Dataset:** [2015 Flight Delays and Cancellations](https://www.kaggle.com/datasets/usdot/flight-delays)
- **Author / Publisher:** U.S. Department of Transportation (DOT) / Bureau of Transportation Statistics (BTS)
- **License:** CC0: Public Domain
- **Date Range:** `2015-01-01` to `2015-12-31`
- **Raw Files (`data/raw/`):**
  - `flights.csv`: `5,819,079` rows × `31` columns (~565 MB)
  - `airlines.csv`: `14` rows × `2` columns
  - `airports.csv`: `322` rows × `7` columns

## 6. Technologies Used
- **Python 3.13:** `pandas 2.3.3`, `numpy 2.3.5`, `matplotlib 3.10.6`, `jupyter` (`notebook`, `nbconvert`, `nbformat`)
- **Database:** Oracle SQL (Star Schema, `SQL*Loader` `DIRECT=TRUE`, analytical views)
- **BI & Visualization:** Power BI Desktop (planned connection to Oracle views / `cleaned_flights.csv`)

## 7. Project Architecture

```mermaid
flowchart TD
    A["Kaggle Dataset (usdot/flight-delays)<br/>flights.csv (5.82M), airlines.csv (14), airports.csv (322)"] --> B["Python Data Exploration<br/>phase1_profiler.py & 01_dataset_exploration.ipynb"]
    B --> C["Python Data Cleaning<br/>data_cleaning.py (chunksize=200k) & 02_data_cleaning.ipynb"]
    C --> D["Cleaned CSV + QA Validation<br/>cleaned_flights.csv (5.82M x 54) & test_validation.py"]
    D --> E["Oracle Database (Star Schema)<br/>FACT_FLIGHTS, DIM_AIRLINE, DIM_AIRPORT, DIM_DATE"]
    E --> F["SQL Analysis & Views<br/>03_analysis_queries.sql & 04_create_views.sql (6 Views)"]
    F --> G["Power BI Dashboard<br/>Executive, Airline, Airport/Route & Monthly Pages"]
    G --> H["Business Insights & HCL Submission<br/>Verified KPIs, 3-Airline Check & Final Report"]
```

## 8. Folder Structure
```text
Airline-Delay-Analysis/
├── data/
│   ├── raw/                 # Original untouched Kaggle CSVs (git-ignored)
│   ├── processed/           # cleaned_flights.csv (git-ignored)
│   └── metadata/            # JSON profiling & QA verification stats
├── notebooks/
│   ├── 01_dataset_exploration.ipynb
│   └── 02_data_cleaning.ipynb
├── python/
│   ├── phase1_profiler.py
│   ├── data_cleaning.py
│   ├── validation.py
│   ├── test_validation.py
│   ├── build_notebook.py
│   └── build_phase2_notebook.py
├── sql/
│   ├── 01_create_tables.sql
│   ├── 02_load_data_instructions.md
│   ├── 03_analysis_queries.sql
│   ├── 04_create_views.sql
│   └── 05_validation_queries.sql
├── powerbi/                 # Power BI .pbix workspace (pending GUI build)
├── documentation/           # All project reports, ER diagram, viva Q&A, slides
├── .gitignore
├── requirements.txt
└── README.md
```

## 9. Data Cleaning Methodology
- **Chunked Processing (`chunksize=200,000`):** Processes 5.82M rows without exhausting RAM.
- **Zero Silent Drops:** Preserves all `5,819,079` rows (`89,884` cancelled, `15,187` diverted, `0` duplicates).
- **Preserves Negative Delays:** Keeps `3,277,948` negative departure delays and `3,500,899` negative arrival delays untouched.
- **Overnight & `2400` Rollover:** Normalizes `2400` to `00:00` next day and adjusts ISO timestamps (`*_DT`) for `183,474` scheduled / `232,819` actual overnight flights.
- **Non-Destructive Identifiers:** Keeps original codes while adding `*_STD`, `AIRLINE_NAME`, and `IS_NUMERIC_AIRPORT_CODE` (flagging `486,165` October 2015 numeric IDs).
- **SQL-Ready Types:** Casts nullable integers to Pandas `Int64` so CSV outputs clean integers and empty strings for SQL `NULL`s.

## 10. Database Design
Oracle Star Schema defined in `sql/01_create_tables.sql` (see `documentation/database_design.md` and `documentation/er_diagram.md`):
- **`FACT_FLIGHTS`:** `5,819,079` rows, surrogate `FLIGHT_ID` PK, 6 indexes, `FK_FLIGHTS_AIRLINE`, `FK_FLIGHTS_DATE`.
- **`DIM_AIRLINE`:** `14` rows (`PK: AIRLINE_CODE`).
- **`DIM_DATE`:** `365` rows covering 2015 (`PK: FLIGHT_DATE`).
- **`DIM_AIRPORT`:** `322` rows (`PK: AIRPORT_CODE`; joined via `LEFT JOIN` to preserve October 2015 numeric IDs).

## 11. SQL Analysis Performed
- `sql/03_analysis_queries.sql`: `16` queries covering total flights, airline/airport/monthly delays, cancellation counts/rates, on-time %, best airlines, problematic airports, and top 5 worst routes using `GROUP BY`, `JOIN`/`LEFT JOIN`, `CASE WHEN`, subqueries, CTEs, and `ROW_NUMBER()`/`RANK()`.
- `sql/04_create_views.sql`: `6` reusable Power BI views (`VW_EXECUTIVE_KPI_SUMMARY`, `VW_AIRLINE_PERFORMANCE`, `VW_ORIGIN_AIRPORT_PERFORMANCE`, `VW_DEST_AIRPORT_PERFORMANCE`, `VW_MONTHLY_TRENDS`, `VW_ROUTE_PERFORMANCE`).

## 12. Dashboard Features (Planned Power BI Design)
1. **Executive Overview:** KPI cards (`Total Flights`, `Avg Delays`, `Cancellation %`, `On-Time %`) + monthly trend combo chart.
2. **Airline Performance:** Carrier comparison bar charts & cancellation ranking.
3. **Airport & Route Analysis:** Origin/destination delay map + Top 5 Worst Routes table (`>= 1,000` flights).
4. **Interactive Slicers:** Month, Airline, Flight Status, and Airport filters (see `documentation/validation_summary.md` for manual checklist).

## 13. KPI Definitions
Defined mathematically in `documentation/kpi_definitions.md`:
- `Cancellation Rate (%) = (Cancelled Flights / Total Flights) × 100`
- `Average Departure/Arrival Delay = SUM(Delay) / COUNT(Non-Null Delay)` *(negative delays preserved; cancelled/diverted `NULL`s excluded)*
- `On-Time % = (Completed Flights with ARRIVAL_DELAY < 15 / Completed Flights) × 100`

## 14. Key Findings (Verified Full Dataset)
- **Executive KPIs:** `5,819,079` flights | `89,884` cancelled (`1.54%`) | `9.37` min avg dep delay | `4.41` min avg arr delay | `81.39%` on-time.
- **Three-Airline Verification:**
  - `AA` (American): `8.90` min dep / `3.45` min arr / `1.50%` cancel (`725,984` flights)
  - `DL` (Delta): `7.37` min dep / `0.19` min arr / `0.44%` cancel (`875,881` flights)
  - `UA` (United): `14.44` min dep / `5.43` min arr / `1.27%` cancel (`515,723` flights)
- **Seasonality:** February highest cancellations (`4.78%`); June highest delays (`9.60` min arr); September/October best (`-0.77` / `-0.78` min arr).
- **Top 5 Worst Routes (`>= 1,000` flights):** `DFW -> TYS` (`18.50` min), `ORD -> DEN` (`18.14` min), `RIC -> LGA` (`17.89` min), `SBN -> ORD` (`17.29` min), `RDU -> LGA` (`17.20` min).

## 15. Validation & Testing Results
- **Phase 2 (`python/validation.py`):** **12/12 PASSED** (row counts, zero duplicates, dates, edge cases, `100%` airline mapping).
- **Phase 5 (`python/test_validation.py`):** **10/10 PASSED** across all `5,819,079` rows.
- **Oracle SQL & Power BI:** Scripts and checklists ready; live execution pending local Oracle DB and Power BI Desktop installation.

## 16. Installation Instructions
```bash
git clone <your-repo-url>
cd Airline-Delay-Analysis
python -m venv .venv
# Activate .venv, then:
pip install -r requirements.txt
```
Download `flights.csv`, `airlines.csv`, and `airports.csv` from https://www.kaggle.com/datasets/usdot/flight-delays and place them in `data/raw/`.

## 17. How to Reproduce the Project
```bash
# Phase 1: Profile raw dataset & execute exploration notebook
python python/phase1_profiler.py
jupyter nbconvert --to notebook --execute --inplace notebooks/01_dataset_exploration.ipynb

# Phase 2: Clean dataset, validate & execute cleaning notebook
python python/data_cleaning.py
python python/validation.py
jupyter nbconvert --to notebook --execute --inplace notebooks/02_data_cleaning.ipynb

# Phase 5: Run full-dataset QA suite
python python/test_validation.py

# Phase 3: Load into Oracle Database (see sql/02_load_data_instructions.md)
```

## 18. Limitations & Future Improvements
- **Limitations:** October 2015 uses 5-digit numeric airport IDs (`486,165` rows, handled via `LEFT JOIN`); `3` airports lack coordinates; live Oracle DB and Power BI `.pbix` require local installation.
- **Future Improvements:** Map October 2015 numeric IDs via DOT `L_AIRPORT_ID.csv`, normalize timezones to UTC, integrate NOAA weather data, and add ML delay prediction.
