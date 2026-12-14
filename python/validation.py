"""
Phase 2 Validation Script for Airline Delay and Cancellation Analysis.

Validates data/processed/cleaned_flights.csv in memory-efficient chunks against
raw dataset invariants and Phase 2 data quality requirements, saving results to
data/metadata/phase2_validation_stats.json.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pandas as pd


CHUNK_SIZE = 200_000

CLEANED_DTYPES = {
    "YEAR": "int64",
    "MONTH": "int64",
    "DAY": "int64",
    "DAY_OF_WEEK": "int64",
    "AIRLINE": "string",
    "FLIGHT_NUMBER": "int64",
    "TAIL_NUMBER": "string",
    "ORIGIN_AIRPORT": "string",
    "DESTINATION_AIRPORT": "string",
    "SCHEDULED_DEPARTURE": "Int64",
    "DEPARTURE_TIME": "Int64",
    "DEPARTURE_DELAY": "Int64",
    "TAXI_OUT": "Int64",
    "WHEELS_OFF": "Int64",
    "SCHEDULED_TIME": "Int64",
    "ELAPSED_TIME": "Int64",
    "AIR_TIME": "Int64",
    "DISTANCE": "Int64",
    "WHEELS_ON": "Int64",
    "TAXI_IN": "Int64",
    "SCHEDULED_ARRIVAL": "Int64",
    "ARRIVAL_TIME": "Int64",
    "ARRIVAL_DELAY": "Int64",
    "DIVERTED": "int64",
    "CANCELLED": "int64",
    "CANCELLATION_REASON": "string",
    "AIR_SYSTEM_DELAY": "Int64",
    "SECURITY_DELAY": "Int64",
    "AIRLINE_DELAY": "Int64",
    "LATE_AIRCRAFT_DELAY": "Int64",
    "WEATHER_DELAY": "Int64",
    "AIRLINE_STD": "string",
    "AIRLINE_NAME": "string",
    "ORIGIN_AIRPORT_STD": "string",
    "DESTINATION_AIRPORT_STD": "string",
    "IS_NUMERIC_AIRPORT_CODE": "int64",
    "FLIGHT_DATE": "string",
    "SCHEDULED_DEPARTURE_STR": "string",
    "DEPARTURE_TIME_STR": "string",
    "WHEELS_OFF_STR": "string",
    "WHEELS_ON_STR": "string",
    "SCHEDULED_ARRIVAL_STR": "string",
    "ARRIVAL_TIME_STR": "string",
    "IS_OVERNIGHT_SCHEDULED": "int64",
    "IS_OVERNIGHT_ACTUAL": "int64",
    "SCHEDULED_DEPARTURE_DT": "string",
    "SCHEDULED_ARRIVAL_DT": "string",
    "DEPARTURE_DT": "string",
    "ARRIVAL_DT": "string",
    "FLIGHT_STATUS": "string",
    "CANCELLATION_REASON_DESC": "string",
    "IS_NEGATIVE_DEP_DELAY": "int64",
    "IS_NEGATIVE_ARR_DELAY": "int64",
    "IS_EXTREME_DELAY": "int64",
}


def run_validation(chunksize: int = CHUNK_SIZE) -> dict[str, Any]:
    """Validate cleaned_flights.csv and compare against Phase 1 raw stats."""
    project_root = Path(__file__).resolve().parent.parent
    cleaned_path = project_root / "data" / "processed" / "cleaned_flights.csv"
    meta_dir = project_root / "data" / "metadata"

    with (meta_dir / "phase1_profile_stats.json").open("r", encoding="utf-8") as f:
        phase1 = json.load(f)["flights"]

    total_rows = 0
    missing_counts: dict[str, int] | None = None
    col_names: list[str] = []
    dtypes_map: dict[str, str] = {}

    seen_hashes: set[int] = set()
    duplicate_rows = 0

    min_date: str | None = None
    max_date: str | None = None

    cancelled_count = 0
    diverted_count = 0
    completed_count = 0
    neg_dep_count = 0
    neg_arr_count = 0
    unmatched_airline_name = 0
    completed_missing_arr_delay = 0
    invalid_sched_overnight_order = 0
    invalid_distance = 0
    invalid_year = 0
    invalid_month = 0
    invalid_dow = 0
    invalid_flight_date = 0

    reader = pd.read_csv(
        cleaned_path,
        dtype=CLEANED_DTYPES,
        chunksize=chunksize,
        low_memory=False,
    )

    for idx, chunk in enumerate(reader):
        if idx == 0:
            col_names = list(chunk.columns)
            dtypes_map = {c: str(dt) for c, dt in chunk.dtypes.items()}
            missing_counts = {c: 0 for c in col_names}

        total_rows += len(chunk)

        chunk_na = chunk.isna().sum()
        for c in col_names:
            missing_counts[c] += int(chunk_na[c])

        # Duplicate check
        for h in pd.util.hash_pandas_object(chunk, index=False).tolist():
            if h in seen_hashes:
                duplicate_rows += 1
            else:
                seen_hashes.add(h)

        # Date range & validity
        c_min = str(chunk["FLIGHT_DATE"].min())
        c_max = str(chunk["FLIGHT_DATE"].max())
        if min_date is None or c_min < min_date:
            min_date = c_min
        if max_date is None or c_max > max_date:
            max_date = c_max

        parsed_dates = pd.to_datetime(chunk["FLIGHT_DATE"], format="%Y-%m-%d", errors="coerce")
        invalid_flight_date += int(parsed_dates.isna().sum())

        cancelled_count += int((chunk["CANCELLED"] == 1).sum())
        diverted_count += int((chunk["DIVERTED"] == 1).sum())
        completed_count += int((chunk["FLIGHT_STATUS"] == "COMPLETED").sum())

        neg_dep_count += int((chunk["DEPARTURE_DELAY"] < 0).fillna(False).sum())
        neg_arr_count += int((chunk["ARRIVAL_DELAY"] < 0).fillna(False).sum())

        unmatched_airline_name += int(chunk["AIRLINE_NAME"].isna().sum())
        completed_missing_arr_delay += int(
            ((chunk["FLIGHT_STATUS"] == "COMPLETED") & chunk["ARRIVAL_DELAY"].isna()).sum()
        )

        # Verify scheduled arrival timestamp is never earlier than scheduled departure timestamp
        sched_dep_dt = pd.to_datetime(chunk["SCHEDULED_DEPARTURE_DT"], errors="coerce")
        sched_arr_dt = pd.to_datetime(chunk["SCHEDULED_ARRIVAL_DT"], errors="coerce")
        invalid_sched_overnight_order += int((sched_arr_dt < sched_dep_dt).sum())

        invalid_distance += int((chunk["DISTANCE"] <= 0).sum())
        invalid_year += int((chunk["YEAR"] != 2015).sum())
        invalid_month += int((~chunk["MONTH"].between(1, 12)).sum())
        invalid_dow += int((~chunk["DAY_OF_WEEK"].between(1, 7)).sum())

    missing_pct = {
        c: round((cnt / total_rows) * 100, 4) if total_rows else 0.0
        for c, cnt in (missing_counts or {}).items()
    }

    checks = {
        "row_count_matches_raw": total_rows == phase1["rows"],
        "zero_duplicates": duplicate_rows == 0,
        "valid_flight_dates": invalid_flight_date == 0,
        "date_range_2015": min_date == "2015-01-01" and max_date == "2015-12-31",
        "cancellations_preserved": cancelled_count == phase1["quality_and_edge_cases"]["cancelled_count"],
        "diverted_preserved": diverted_count == phase1["quality_and_edge_cases"]["diverted_count"],
        "negative_dep_delays_preserved": neg_dep_count == phase1["quality_and_edge_cases"]["negative_departure_delay_count"],
        "negative_arr_delays_preserved": neg_arr_count == phase1["quality_and_edge_cases"]["negative_arrival_delay_count"],
        "all_airline_names_mapped": unmatched_airline_name == 0,
        "zero_completed_missing_arr_delay": completed_missing_arr_delay == 0,
        "scheduled_arrival_dt_after_departure_dt": invalid_sched_overnight_order == 0,
        "zero_invalid_distance_or_calendar": (invalid_distance + invalid_year + invalid_month + invalid_dow) == 0,
    }

    report = {
        "raw_rows": phase1["rows"],
        "cleaned_rows": total_rows,
        "cleaned_columns": len(col_names),
        "duplicate_rows": duplicate_rows,
        "date_range": {"min_date": min_date, "max_date": max_date},
        "status_counts": {
            "COMPLETED": completed_count,
            "CANCELLED": cancelled_count,
            "DIVERTED": diverted_count,
        },
        "negative_delays": {
            "DEPARTURE_DELAY_lt_0": neg_dep_count,
            "ARRIVAL_DELAY_lt_0": neg_arr_count,
        },
        "dtypes": dtypes_map,
        "missing_counts": missing_counts,
        "missing_pct": missing_pct,
        "checks": checks,
        "all_checks_passed": all(checks.values()),
    }

    out_path = meta_dir / "phase2_validation_stats.json"
    with out_path.open("w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)

    print("Validation checks:")
    for k, v in checks.items():
        print(f"  - {k}: {'PASS' if v else 'FAIL'}")
    if not report["all_checks_passed"]:
        raise RuntimeError("One or more Phase 2 validation checks failed!")
    print(f"All validation checks PASSED! Saved report to {out_path}")
    return report


if __name__ == "__main__":
    run_validation()
