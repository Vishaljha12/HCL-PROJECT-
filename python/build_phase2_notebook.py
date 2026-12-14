"""Build notebooks/02_data_cleaning.ipynb using nbformat."""

from pathlib import Path
import nbformat as nbf


def md(text: str):
    return nbf.v4.new_markdown_cell(text.strip())


def code(text: str):
    return nbf.v4.new_code_cell(text.strip())


def main() -> None:
    nb = nbf.v4.new_notebook()
    cells = [
        md("""
# Phase 2: Python Data Cleaning and Preprocessing
**Project:** Airline Delay and Cancellation Analysis  
**Input:** `data/raw/flights.csv`, `data/raw/airlines.csv` (untouched)  
**Output:** `data/processed/cleaned_flights.csv`  

This notebook documents our Phase 2 cleaning strategy, shows before-and-after comparisons, explains how we handled all domain edge cases (cancelled flights, negative delays, overnight flights, missing values, and October 2015 numeric airport codes), and verifies the cleaned dataset via `validation.py`.
"""),
        code("""
from pathlib import Path
import json
import pandas as pd
import matplotlib.pyplot as plt

PROJECT_ROOT = Path("..").resolve()
RAW_DIR = PROJECT_ROOT / "data" / "raw"
PROC_DIR = PROJECT_ROOT / "data" / "processed"
META_DIR = PROJECT_ROOT / "data" / "metadata"

pd.set_option("display.max_columns", 60)
pd.set_option("display.width", 140)
"""),
        md("""
## 1. Cleaning Strategy Summary
Based on our Phase 1 Data Quality Report (`5,819,079` rows, `0` duplicates):
1. **Preserve all 5,819,079 rows:** Cancelled flights (`89,884`) and diverted flights (`15,187`) are essential for cancellation rates and operational accuracy.
2. **Preserve legitimate negative delays:** Early departures (`3,277,948`) and early arrivals (`3,500,899`) are valid records—never replace them with zero.
3. **Do not impute structural missing delays:** Missing `DEPARTURE_DELAY` / `ARRIVAL_DELAY` on cancelled or diverted flights remain `NULL` (empty in CSV) so averages are never distorted.
4. **Standardize dates & overnight timestamps:** Build `FLIGHT_DATE` (`YYYY-MM-DD`), `HH:MM` strings, and full ISO timestamps (`SCHEDULED_DEPARTURE_DT`, `SCHEDULED_ARRIVAL_DT`, `DEPARTURE_DT`, `ARRIVAL_DT`) that roll over the calendar date for overnight and midnight (`2400`) flights.
5. **Standardize identifiers non-destructively:** Keep original `AIRLINE`, `ORIGIN_AIRPORT`, and `DESTINATION_AIRPORT` columns, add `*_STD` columns, join `AIRLINE_NAME` from `airlines.csv`, and flag October 2015 5-digit numeric airport codes (`IS_NUMERIC_AIRPORT_CODE`).
6. **Oracle SQL-ready types:** Cast nullable integer columns to Pandas `Int64` so CSV outputs clean integers (`-11`, `14`) without `.0` suffixes and empty strings for `NULL`.
"""),
        code("""
# Load exact Phase 1 (raw) and Phase 2 (cleaned & validated) metadata
with (META_DIR / "phase1_profile_stats.json").open("r", encoding="utf-8") as f:
    p1 = json.load(f)["flights"]

with (META_DIR / "phase2_cleaning_stats.json").open("r", encoding="utf-8") as f:
    p2_clean = json.load(f)

with (META_DIR / "phase2_validation_stats.json").open("r", encoding="utf-8") as f:
    p2_val = json.load(f)

comparison = pd.DataFrame([
    {
        "Stage": "Raw (flights.csv)",
        "Rows": f"{p1['rows']:,}",
        "Columns": p1["columns"],
        "File Size (MB)": round(p1["file_size_bytes"] / (1024 * 1024), 2),
        "Duplicates": p1["duplicate_rows_hash_check"],
        "Cancelled Flights": f"{p1['quality_and_edge_cases']['cancelled_count']:,}",
        "Negative Dep Delays": f"{p1['quality_and_edge_cases']['negative_departure_delay_count']:,}",
    },
    {
        "Stage": "Cleaned (cleaned_flights.csv)",
        "Rows": f"{p2_val['cleaned_rows']:,}",
        "Columns": p2_val["cleaned_columns"],
        "File Size (MB)": round(p2_clean["output_size_bytes"] / (1024 * 1024), 2),
        "Duplicates": p2_val["duplicate_rows"],
        "Cancelled Flights": f"{p2_val['status_counts']['CANCELLED']:,}",
        "Negative Dep Delays": f"{p2_val['negative_delays']['DEPARTURE_DELAY_lt_0']:,}",
    },
])
display(comparison)
"""),
        md("""
## 2. Before-and-After Record Inspection
Let's load the first 10 rows of `raw/flights.csv` and `processed/cleaned_flights.csv` side by side to see how dates, overnight timestamps, airline names, and nullable integer formats were standardized.
"""),
        code("""
raw_sample = pd.read_csv(RAW_DIR / "flights.csv", nrows=10, low_memory=False)
clean_sample = pd.read_csv(PROC_DIR / "cleaned_flights.csv", nrows=10, low_memory=False)

print("=== Raw Sample (Key Columns) ===")
display(raw_sample[[
    "YEAR", "MONTH", "DAY", "AIRLINE", "ORIGIN_AIRPORT", "DESTINATION_AIRPORT",
    "SCHEDULED_DEPARTURE", "DEPARTURE_TIME", "DEPARTURE_DELAY",
    "SCHEDULED_ARRIVAL", "ARRIVAL_TIME", "ARRIVAL_DELAY", "CANCELLED"
]].head(5))

print("=== Cleaned Sample (Standardized & Enriched Columns) ===")
display(clean_sample[[
    "FLIGHT_DATE", "AIRLINE_STD", "AIRLINE_NAME", "ORIGIN_AIRPORT_STD", "DESTINATION_AIRPORT_STD",
    "SCHEDULED_DEPARTURE_DT", "DEPARTURE_DT", "DEPARTURE_DELAY",
    "SCHEDULED_ARRIVAL_DT", "ARRIVAL_DT", "ARRIVAL_DELAY",
    "FLIGHT_STATUS", "IS_OVERNIGHT_SCHEDULED", "IS_NEGATIVE_DEP_DELAY"
]].head(5))
"""),
        md("""
Notice Row 0 (`AS` flight `98` from `ANC` to `SEA` on `2015-01-01`):
- Scheduled departure was `00:05` (`2015-01-01 00:05:00`), but actual departure was `23:54` (`-11` minutes early) — so `DEPARTURE_DT` is correctly placed on **`2014-12-31 23:54:00`**!
"""),
        md("""
## 3. Edge-Case Verification & Data Quality Visualizations
Let's visualize the flight status breakdown (`COMPLETED`, `CANCELLED`, `DIVERTED`) and the distribution of `DEPARTURE_DELAY` (showing that legitimate negative/early delays are preserved).
"""),
        code("""
status_counts = p2_val["status_counts"]
fig, axes = plt.subplots(1, 2, figsize=(12, 4.5))

# Plot 1: Flight Status Breakdown
labels = list(status_counts.keys())
values = list(status_counts.values())
axes[0].bar(labels, values, color=["#4C78A8", "#E45756", "#F58518"])
axes[0].set_title("Cleaned Dataset: Flight Status Breakdown (5.82M Flights)")
axes[0].set_ylabel("Number of Flights")
for i, v in enumerate(values):
    axes[0].text(i, v, f"{v:,}", ha="center", va="bottom", fontsize=9)

# Plot 2: Departure Delay Histogram (clipped to [-60, 180] min for readability, computed in chunks)
bins = list(range(-60, 185, 10))
hist_counts = None
for chunk in pd.read_csv(PROC_DIR / "cleaned_flights.csv", usecols=["DEPARTURE_DELAY"], chunksize=300_000):
    vals = chunk["DEPARTURE_DELAY"].dropna()
    vals = vals[(vals >= -60) & (vals <= 180)]
    counts, _ = pd.np.histogram(vals, bins=bins) if hasattr(pd, "np") else __import__("numpy").histogram(vals, bins=bins)
    hist_counts = counts if hist_counts is None else hist_counts + counts

centers = [(bins[i] + bins[i + 1]) / 2 for i in range(len(bins) - 1)]
colors = ["#54A24B" if c < 0 else "#4C78A8" for c in centers]
axes[1].bar(centers, hist_counts, width=9, color=colors)
axes[1].axvline(0, color="black", linestyle="--", linewidth=1)
axes[1].set_title("Departure Delay Distribution (-60 to 180 min, Full Dataset)")
axes[1].set_xlabel("Departure Delay (minutes; green = early/negative)")
axes[1].set_ylabel("Number of Flights")

plt.tight_layout()
plt.show()
"""),
        md("""
## 4. Automated Validation Results (`validation.py`)
Every automated check in `python/validation.py` must pass before moving to Phase 3 (Oracle SQL).
"""),
        code("""
val_checks_df = pd.DataFrame([
    {"Check": k, "Status": "PASS" if v else "FAIL"}
    for k, v in p2_val["checks"].items()
])
display(val_checks_df)
print("All Phase 2 Validation Checks Passed:", p2_val["all_checks_passed"])
print("Date Range:", p2_val["date_range"]["min_date"], "to", p2_val["date_range"]["max_date"])
"""),
    ]
    nb["cells"] = cells
    nb["metadata"] = {
        "kernelspec": {
            "display_name": "Python 3",
            "language": "python",
            "name": "python3",
        },
        "language_info": {
            "name": "python",
            "version": "3.13.9",
        },
    }

    out_path = Path(__file__).resolve().parent.parent / "notebooks" / "02_data_cleaning.ipynb"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", encoding="utf-8") as f:
        nbf.write(nb, f)
    print(f"Created notebook: {out_path}")


if __name__ == "__main__":
    main()
