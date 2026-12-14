"""
Phase 1 Dataset Profiler for Airline Delay and Cancellation Analysis.

Reads raw CSV files from data/raw/ in memory-efficient chunks (without modifying
any raw data) and computes exact full-dataset statistics, data quality metrics,
and edge-case examples, saving the results to data/metadata/phase1_profile_stats.json.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd


CHUNK_SIZE = 200_000

# Explicit dtypes for flights.csv to avoid mixed-type warnings on airport codes
FLIGHTS_DTYPES = {
    "YEAR": "int64",
    "MONTH": "int64",
    "DAY": "int64",
    "DAY_OF_WEEK": "int64",
    "AIRLINE": "string",
    "FLIGHT_NUMBER": "int64",
    "TAIL_NUMBER": "string",
    "ORIGIN_AIRPORT": "string",
    "DESTINATION_AIRPORT": "string",
    "SCHEDULED_DEPARTURE": "float64",
    "DEPARTURE_TIME": "float64",
    "DEPARTURE_DELAY": "float64",
    "TAXI_OUT": "float64",
    "WHEELS_OFF": "float64",
    "SCHEDULED_TIME": "float64",
    "ELAPSED_TIME": "float64",
    "AIR_TIME": "float64",
    "DISTANCE": "float64",
    "WHEELS_ON": "float64",
    "TAXI_IN": "float64",
    "SCHEDULED_ARRIVAL": "float64",
    "ARRIVAL_TIME": "float64",
    "ARRIVAL_DELAY": "float64",
    "DIVERTED": "int64",
    "CANCELLED": "int64",
    "CANCELLATION_REASON": "string",
    "AIR_SYSTEM_DELAY": "float64",
    "SECURITY_DELAY": "float64",
    "AIRLINE_DELAY": "float64",
    "LATE_AIRCRAFT_DELAY": "float64",
    "WEATHER_DELAY": "float64",
}

NUMERIC_SUMMARY_COLS = [
    "YEAR",
    "MONTH",
    "DAY",
    "DAY_OF_WEEK",
    "FLIGHT_NUMBER",
    "SCHEDULED_DEPARTURE",
    "DEPARTURE_TIME",
    "DEPARTURE_DELAY",
    "TAXI_OUT",
    "WHEELS_OFF",
    "SCHEDULED_TIME",
    "ELAPSED_TIME",
    "AIR_TIME",
    "DISTANCE",
    "WHEELS_ON",
    "TAXI_IN",
    "SCHEDULED_ARRIVAL",
    "ARRIVAL_TIME",
    "ARRIVAL_DELAY",
    "DIVERTED",
    "CANCELLED",
    "AIR_SYSTEM_DELAY",
    "SECURITY_DELAY",
    "AIRLINE_DELAY",
    "LATE_AIRCRAFT_DELAY",
    "WEATHER_DELAY",
]

TIME_HHMM_COLS = [
    "SCHEDULED_DEPARTURE",
    "DEPARTURE_TIME",
    "WHEELS_OFF",
    "WHEELS_ON",
    "SCHEDULED_ARRIVAL",
    "ARRIVAL_TIME",
]


def check_hhmm_invalid(series: pd.Series) -> dict[str, int]:
    """Count HHMM time values that fall outside valid clock ranges."""
    valid = series.dropna()
    lt_zero = int((valid < 0).sum())
    gt_2400 = int((valid > 2400).sum())
    eq_2400 = int((valid == 2400).sum())
    bad_minutes = int(((valid >= 0) & (valid <= 2400) & ((valid % 100) >= 60)).sum())
    return {
        "lt_0": lt_zero,
        "gt_2400": gt_2400,
        "eq_2400": eq_2400,
        "minutes_ge_60": bad_minutes,
    }


def profile_small_csv(path: Path) -> dict[str, Any]:
    """Profile a small lookup CSV file completely in memory."""
    df = pd.read_csv(path)
    missing = {col: int(df[col].isna().sum()) for col in df.columns}
    missing_pct = {
        col: round(float(cnt / len(df) * 100), 4) if len(df) else 0.0
        for col, cnt in missing.items()
    }
    return {
        "file_name": path.name,
        "file_size_bytes": path.stat().st_size,
        "rows": int(len(df)),
        "columns": int(len(df.columns)),
        "column_names": list(df.columns),
        "dtypes": {col: str(dt) for col, dt in df.dtypes.items()},
        "duplicate_rows": int(df.duplicated().sum()),
        "missing_counts": missing,
        "missing_pct": missing_pct,
        "first_10": df.head(10).where(pd.notna(df.head(10)), None).to_dict(orient="records"),
        "last_10": df.tail(10).where(pd.notna(df.tail(10)), None).to_dict(orient="records"),
    }


def profile_flights_csv(
    path: Path,
    airlines_df: pd.DataFrame,
    airports_df: pd.DataFrame,
    chunksize: int = CHUNK_SIZE,
) -> dict[str, Any]:
    """Profile flights.csv in chunks without loading the entire file into memory."""
    total_rows = 0
    missing_counts: dict[str, int] | None = None
    col_names: list[str] = []
    dtypes_map: dict[str, str] = {}

    # Accumulators for exact numeric summary
    num_count = {c: 0 for c in NUMERIC_SUMMARY_COLS}
    num_sum = {c: 0.0 for c in NUMERIC_SUMMARY_COLS}
    num_sum_sq = {c: 0.0 for c in NUMERIC_SUMMARY_COLS}
    num_min = {c: np.inf for c in NUMERIC_SUMMARY_COLS}
    num_max = {c: -np.inf for c in NUMERIC_SUMMARY_COLS}

    # Sets for exact uniqueness counts
    unique_airlines: set[str] = set()
    unique_origins: set[str] = set()
    unique_dests: set[str] = set()
    unique_routes: set[tuple[str, str]] = set()
    unique_months: set[tuple[int, int]] = set()
    min_date: tuple[int, int, int] | None = None
    max_date: tuple[int, int, int] | None = None

    # Hash-based exact duplicate detection across chunks
    seen_hashes: set[int] = set()
    duplicate_hash_count = 0

    # Quality & edge-case counters
    cancelled_count = 0
    diverted_count = 0
    neg_dep_delay = 0
    neg_arr_delay = 0
    cancelled_missing_dep_time = 0
    cancelled_missing_arr_time = 0
    cancelled_with_dep_time = 0
    cancelled_with_arr_time = 0
    diverted_missing_arr_delay = 0
    non_cancelled_non_diverted_missing_arr_delay = 0
    total_missing_arr_delay = 0
    overnight_scheduled_count = 0
    overnight_actual_count = 0
    large_dep_delay_300 = 0
    large_arr_delay_300 = 0
    same_origin_dest_count = 0
    non_positive_distance = 0
    non_positive_air_time = 0
    non_positive_elapsed_time = 0

    hhmm_issues = {
        c: {"lt_0": 0, "gt_2400": 0, "eq_2400": 0, "minutes_ge_60": 0}
        for c in TIME_HHMM_COLS
    }

    first_10: list[dict[str, Any]] = []
    last_10_df: pd.DataFrame | None = None

    # Sample collectors for edge-case examples (max 5 each)
    examples: dict[str, list[dict[str, Any]]] = {
        "cancelled_missing_times": [],
        "negative_delays": [],
        "overnight_flights": [],
        "missing_arrival_delay_diverted": [],
        "missing_arrival_delay_other": [],
        "large_delays": [],
    }

    def collect_examples(key: str, mask: pd.Series, chunk: pd.DataFrame, limit: int = 5) -> None:
        if len(examples[key]) >= limit:
            return
        subset = chunk.loc[mask].head(limit - len(examples[key]))
        if not subset.empty:
            cols = [
                "YEAR", "MONTH", "DAY", "AIRLINE", "FLIGHT_NUMBER",
                "ORIGIN_AIRPORT", "DESTINATION_AIRPORT",
                "SCHEDULED_DEPARTURE", "DEPARTURE_TIME", "DEPARTURE_DELAY",
                "SCHEDULED_ARRIVAL", "ARRIVAL_TIME", "ARRIVAL_DELAY",
                "CANCELLED", "CANCELLATION_REASON", "DIVERTED",
            ]
            clean = subset[cols].where(pd.notna(subset[cols]), None)
            examples[key].extend(clean.to_dict(orient="records"))

    reader = pd.read_csv(
        path,
        dtype=FLIGHTS_DTYPES,
        chunksize=chunksize,
        low_memory=False,
    )

    for chunk_idx, chunk in enumerate(reader):
        if chunk_idx == 0:
            col_names = list(chunk.columns)
            dtypes_map = {col: str(dt) for col, dt in chunk.dtypes.items()}
            missing_counts = {col: 0 for col in col_names}
            head_df = chunk.head(10)
            first_10 = head_df.where(pd.notna(head_df), None).to_dict(orient="records")

        total_rows += len(chunk)
        last_10_df = chunk.tail(10)

        # Missing counts
        chunk_na = chunk.isna().sum()
        for col in col_names:
            missing_counts[col] += int(chunk_na[col])

        # Exact numeric accumulators
        for col in NUMERIC_SUMMARY_COLS:
            vals = chunk[col].dropna().to_numpy(dtype=np.float64)
            if len(vals) > 0:
                num_count[col] += int(len(vals))
                num_sum[col] += float(vals.sum())
                num_sum_sq[col] += float(np.square(vals).sum())
                cmin = float(vals.min())
                cmax = float(vals.max())
                if cmin < num_min[col]:
                    num_min[col] = cmin
                if cmax > num_max[col]:
                    num_max[col] = cmax

        # Date range
        ym = chunk[["YEAR", "MONTH"]].drop_duplicates()
        for y, m in ym.itertuples(index=False, name=None):
            unique_months.add((int(y), int(m)))

        dates_int = chunk["YEAR"] * 10000 + chunk["MONTH"] * 100 + chunk["DAY"]
        c_min_d = int(dates_int.min())
        c_max_d = int(dates_int.max())
        c_min_tuple = (c_min_d // 10000, (c_min_d % 10000) // 100, c_min_d % 100)
        c_max_tuple = (c_max_d // 10000, (c_max_d % 10000) // 100, c_max_d % 100)
        if min_date is None or c_min_tuple < min_date:
            min_date = c_min_tuple
        if max_date is None or c_max_tuple > max_date:
            max_date = c_max_tuple

        # Uniqueness
        unique_airlines.update(chunk["AIRLINE"].dropna().unique().tolist())
        unique_origins.update(chunk["ORIGIN_AIRPORT"].dropna().unique().tolist())
        unique_dests.update(chunk["DESTINATION_AIRPORT"].dropna().unique().tolist())
        routes = chunk[["ORIGIN_AIRPORT", "DESTINATION_AIRPORT"]].dropna().drop_duplicates()
        unique_routes.update(routes.itertuples(index=False, name=None))

        # Duplicate check via 64-bit row hash
        row_hashes = pd.util.hash_pandas_object(chunk, index=False).tolist()
        for h in row_hashes:
            if h in seen_hashes:
                duplicate_hash_count += 1
            else:
                seen_hashes.add(h)

        # Core flags & delays
        is_cancelled = chunk["CANCELLED"] == 1
        is_diverted = chunk["DIVERTED"] == 1

        cancelled_count += int(is_cancelled.sum())
        diverted_count += int(is_diverted.sum())

        neg_dep_mask = chunk["DEPARTURE_DELAY"] < 0
        neg_arr_mask = chunk["ARRIVAL_DELAY"] < 0
        neg_dep_delay += int(neg_dep_mask.sum())
        neg_arr_delay += int(neg_arr_mask.sum())

        c_miss_dep = is_cancelled & chunk["DEPARTURE_TIME"].isna()
        c_miss_arr = is_cancelled & chunk["ARRIVAL_TIME"].isna()
        cancelled_missing_dep_time += int(c_miss_dep.sum())
        cancelled_missing_arr_time += int(c_miss_arr.sum())
        cancelled_with_dep_time += int((is_cancelled & chunk["DEPARTURE_TIME"].notna()).sum())
        cancelled_with_arr_time += int((is_cancelled & chunk["ARRIVAL_TIME"].notna()).sum())

        miss_arr_delay = chunk["ARRIVAL_DELAY"].isna()
        total_missing_arr_delay += int(miss_arr_delay.sum())
        diverted_missing_arr_delay += int((is_diverted & miss_arr_delay).sum())
        other_miss_arr = (~is_cancelled) & (~is_diverted) & miss_arr_delay
        non_cancelled_non_diverted_missing_arr_delay += int(other_miss_arr.sum())

        overnight_sched = (
            chunk["SCHEDULED_DEPARTURE"].notna()
            & chunk["SCHEDULED_ARRIVAL"].notna()
            & (chunk["SCHEDULED_ARRIVAL"] < chunk["SCHEDULED_DEPARTURE"])
        )
        overnight_act = (
            chunk["DEPARTURE_TIME"].notna()
            & chunk["ARRIVAL_TIME"].notna()
            & (chunk["ARRIVAL_TIME"] < chunk["DEPARTURE_TIME"])
        )
        overnight_scheduled_count += int(overnight_sched.sum())
        overnight_actual_count += int(overnight_act.sum())

        large_dep = chunk["DEPARTURE_DELAY"] >= 300
        large_arr = chunk["ARRIVAL_DELAY"] >= 300
        large_dep_delay_300 += int(large_dep.sum())
        large_arr_delay_300 += int(large_arr.sum())

        same_origin_dest_count += int(
            (chunk["ORIGIN_AIRPORT"] == chunk["DESTINATION_AIRPORT"]).sum()
        )
        non_positive_distance += int((chunk["DISTANCE"] <= 0).sum())
        non_positive_air_time += int((chunk["AIR_TIME"] <= 0).sum())
        non_positive_elapsed_time += int((chunk["ELAPSED_TIME"] <= 0).sum())

        for tcol in TIME_HHMM_COLS:
            res = check_hhmm_invalid(chunk[tcol])
            for k, v in res.items():
                hhmm_issues[tcol][k] += v

        # Collect edge-case examples
        collect_examples("cancelled_missing_times", c_miss_dep & c_miss_arr, chunk)
        collect_examples("negative_delays", neg_dep_mask & neg_arr_mask, chunk)
        collect_examples(
            "overnight_flights",
            (chunk["SCHEDULED_DEPARTURE"] >= 2100) & overnight_sched & (~is_cancelled),
            chunk,
        )
        collect_examples("missing_arrival_delay_diverted", is_diverted & miss_arr_delay, chunk)
        collect_examples("missing_arrival_delay_other", other_miss_arr, chunk)
        collect_examples("large_delays", large_arr, chunk)

    # Finalize numeric summary
    numeric_summary = {}
    for col in NUMERIC_SUMMARY_COLS:
        n = num_count[col]
        if n > 0:
            mean = num_sum[col] / n
            var = max(0.0, (num_sum_sq[col] / n) - (mean * mean))
            std = float(np.sqrt(var))
            numeric_summary[col] = {
                "count": n,
                "mean": round(mean, 4),
                "std": round(std, 4),
                "min": round(num_min[col], 4),
                "max": round(num_max[col], 4),
            }
        else:
            numeric_summary[col] = {"count": 0, "mean": None, "std": None, "min": None, "max": None}

    missing_pct = {
        col: round((cnt / total_rows) * 100, 4) if total_rows else 0.0
        for col, cnt in (missing_counts or {}).items()
    }

    # Check lookup coverage
    airline_lookup_codes = set(airlines_df["IATA_CODE"].dropna().astype(str))
    airport_lookup_codes = set(airports_df["IATA_CODE"].dropna().astype(str))

    numeric_origins = sorted([a for a in unique_origins if a.isdigit()])
    numeric_dests = sorted([a for a in unique_dests if a.isdigit()])

    last_10 = (
        last_10_df.where(pd.notna(last_10_df), None).to_dict(orient="records")
        if last_10_df is not None
        else []
    )

    return {
        "file_name": path.name,
        "file_size_bytes": path.stat().st_size,
        "rows": total_rows,
        "columns": len(col_names),
        "column_names": col_names,
        "dtypes": dtypes_map,
        "date_range": {
            "min_date": f"{min_date[0]:04d}-{min_date[1]:02d}-{min_date[2]:02d}" if min_date else None,
            "max_date": f"{max_date[0]:04d}-{max_date[1]:02d}-{max_date[2]:02d}" if max_date else None,
            "unique_months": sorted([f"{y:04d}-{m:02d}" for y, m in unique_months]),
        },
        "duplicate_rows_hash_check": duplicate_hash_count,
        "missing_counts": missing_counts,
        "missing_pct": missing_pct,
        "numeric_summary": numeric_summary,
        "cardinality": {
            "unique_airlines": len(unique_airlines),
            "airline_codes": sorted(unique_airlines),
            "unmatched_airline_codes": sorted(unique_airlines - airline_lookup_codes),
            "unique_origin_airports": len(unique_origins),
            "unique_destination_airports": len(unique_dests),
            "unique_routes": len(unique_routes),
            "numeric_origin_airport_codes_count": len(numeric_origins),
            "numeric_dest_airport_codes_count": len(numeric_dests),
            "unmatched_origin_airports_count": len(unique_origins - airport_lookup_codes),
            "unmatched_dest_airports_count": len(unique_dests - airport_lookup_codes),
        },
        "quality_and_edge_cases": {
            "cancelled_count": cancelled_count,
            "cancelled_pct": round((cancelled_count / total_rows) * 100, 4),
            "diverted_count": diverted_count,
            "diverted_pct": round((diverted_count / total_rows) * 100, 4),
            "negative_departure_delay_count": neg_dep_delay,
            "negative_arrival_delay_count": neg_arr_delay,
            "cancelled_missing_departure_time_count": cancelled_missing_dep_time,
            "cancelled_missing_arrival_time_count": cancelled_missing_arr_time,
            "cancelled_with_departure_time_count": cancelled_with_dep_time,
            "cancelled_with_arrival_time_count": cancelled_with_arr_time,
            "total_missing_arrival_delay_count": total_missing_arr_delay,
            "diverted_missing_arrival_delay_count": diverted_missing_arr_delay,
            "non_cancelled_non_diverted_missing_arrival_delay_count": non_cancelled_non_diverted_missing_arr_delay,
            "overnight_scheduled_count": overnight_scheduled_count,
            "overnight_actual_count": overnight_actual_count,
            "large_departure_delay_ge_300_count": large_dep_delay_300,
            "large_arrival_delay_ge_300_count": large_arr_delay_300,
            "same_origin_dest_count": same_origin_dest_count,
            "non_positive_distance_count": non_positive_distance,
            "non_positive_air_time_count": non_positive_air_time,
            "non_positive_elapsed_time_count": non_positive_elapsed_time,
            "hhmm_time_issues": hhmm_issues,
        },
        "first_10": first_10,
        "last_10": last_10,
        "edge_case_examples": examples,
    }


def main() -> None:
    project_root = Path(__file__).resolve().parent.parent
    raw_dir = project_root / "data" / "raw"
    meta_dir = project_root / "data" / "metadata"
    meta_dir.mkdir(parents=True, exist_ok=True)

    airlines_path = raw_dir / "airlines.csv"
    airports_path = raw_dir / "airports.csv"
    flights_path = raw_dir / "flights.csv"

    airlines_df = pd.read_csv(airlines_path)
    airports_df = pd.read_csv(airports_path)

    results = {
        "airlines": profile_small_csv(airlines_path),
        "airports": profile_small_csv(airports_path),
        "flights": profile_flights_csv(flights_path, airlines_df, airports_df),
    }

    out_path = meta_dir / "phase1_profile_stats.json"
    with out_path.open("w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)

    print(f"Saved full Phase 1 profile stats to: {out_path}")
    print(f"flights.csv rows: {results['flights']['rows']:,}, cols: {results['flights']['columns']}")
    print(f"airlines.csv rows: {results['airlines']['rows']:,}, cols: {results['airlines']['columns']}")
    print(f"airports.csv rows: {results['airports']['rows']:,}, cols: {results['airports']['columns']}")


if __name__ == "__main__":
    main()
