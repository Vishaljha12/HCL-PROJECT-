"""
Phase 2 Data Cleaning & Preprocessing for Airline Delay and Cancellation Analysis.

Reads raw CSV files from data/raw/ in memory-efficient chunks (without modifying
raw files), standardizes dates, times, identifiers, and data types, preserves
legitimate edge cases (cancelled flights, negative delays, overnight flights),
and writes data/processed/cleaned_flights.csv plus cleaning metrics to
data/metadata/phase2_cleaning_stats.json.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd


CHUNK_SIZE = 200_000

RAW_DTYPES = {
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

CANCELLATION_REASON_MAP = {
    "A": "Airline/Carrier",
    "B": "Weather",
    "C": "National Air System",
    "D": "Security",
}

NULLABLE_INT_COLS = [
    "DEPARTURE_DELAY",
    "TAXI_OUT",
    "SCHEDULED_TIME",
    "ELAPSED_TIME",
    "AIR_TIME",
    "DISTANCE",
    "TAXI_IN",
    "ARRIVAL_DELAY",
    "AIR_SYSTEM_DELAY",
    "SECURITY_DELAY",
    "AIRLINE_DELAY",
    "LATE_AIRCRAFT_DELAY",
    "WEATHER_DELAY",
]

HHMM_COLS = [
    "SCHEDULED_DEPARTURE",
    "DEPARTURE_TIME",
    "WHEELS_OFF",
    "WHEELS_ON",
    "SCHEDULED_ARRIVAL",
    "ARRIVAL_TIME",
]


def hhmm_to_minutes(series: pd.Series) -> pd.Series:
    """Convert numeric HHMM values (0..2400) to minutes since midnight (0..1440)."""
    s = series.astype("float64")
    hours = np.floor(s / 100.0)
    mins = s % 100.0
    return hours * 60.0 + mins


def hhmm_to_str(series: pd.Series) -> pd.Series:
    """Format numeric HHMM values as 'HH:MM' strings (2400 -> '24:00'), preserving NaN."""
    valid = series.notna()
    out = pd.Series(pd.NA, index=series.index, dtype="string")
    if valid.any():
        vals = series.loc[valid].astype("int64")
        hh = (vals // 100).astype(str).str.zfill(2)
        mm = (vals % 100).astype(str).str.zfill(2)
        out.loc[valid] = hh + ":" + mm
    return out


def build_timestamp_str(
    base_date: pd.Series,
    hhmm_series: pd.Series,
    day_offset: pd.Series,
) -> pd.Series:
    """Build ISO 'YYYY-MM-DD HH:MM:00' strings from base_date, HHMM, and day offset."""
    valid = hhmm_series.notna()
    out = pd.Series(pd.NA, index=base_date.index, dtype="string")
    if valid.any():
        vals = hhmm_series.loc[valid].astype("int64")
        # Normalize 2400 to 00:00 of the next day
        is_2400 = vals == 2400
        norm_vals = vals.where(~is_2400, 0)
        extra_day = is_2400.astype("int64")
        total_offset = pd.to_timedelta(day_offset.loc[valid] + extra_day, unit="D")
        dt = base_date.loc[valid] + total_offset + pd.to_timedelta(
            (norm_vals // 100) * 60 + (norm_vals % 100), unit="m"
        )
        out.loc[valid] = dt.dt.strftime("%Y-%m-%d %H:%M:%S")
    return out


def clean_chunk(chunk: pd.DataFrame, airline_map: dict[str, str]) -> pd.DataFrame:
    """Apply all Phase 2 cleaning and standardization rules to a single chunk."""
    df = chunk.copy()

    # 1. Standardize identifiers without destroying original columns
    df["AIRLINE_STD"] = df["AIRLINE"].str.strip().str.upper()
    df["AIRLINE_NAME"] = df["AIRLINE_STD"].map(airline_map).astype("string")
    df["ORIGIN_AIRPORT_STD"] = df["ORIGIN_AIRPORT"].str.strip().str.upper()
    df["DESTINATION_AIRPORT_STD"] = df["DESTINATION_AIRPORT"].str.strip().str.upper()
    df["IS_NUMERIC_AIRPORT_CODE"] = (
        df["ORIGIN_AIRPORT_STD"].str.isdigit().fillna(False)
        | df["DESTINATION_AIRPORT_STD"].str.isdigit().fillna(False)
    ).astype("int64")

    # 2. Construct proper FLIGHT_DATE (YYYY-MM-DD)
    flight_dt = pd.to_datetime(df[["YEAR", "MONTH", "DAY"]], errors="raise")
    df["FLIGHT_DATE"] = flight_dt.dt.strftime("%Y-%m-%d")

    # 3. Format HHMM time columns as clean HH:MM strings (preserving original numeric columns)
    for col in HHMM_COLS:
        df[f"{col}_STR"] = hhmm_to_str(df[col])

    # 4. Handle overnight flights & build full ISO timestamps
    sched_dep_min = hhmm_to_minutes(df["SCHEDULED_DEPARTURE"])
    sched_arr_min = hhmm_to_minutes(df["SCHEDULED_ARRIVAL"])
    dep_min = hhmm_to_minutes(df["DEPARTURE_TIME"])
    arr_min = hhmm_to_minutes(df["ARRIVAL_TIME"])

    is_overnight_sched = (
        sched_arr_min.notna() & sched_dep_min.notna() & (sched_arr_min < sched_dep_min)
    )
    is_overnight_actual = (
        arr_min.notna() & dep_min.notna() & (arr_min < dep_min)
    )
    df["IS_OVERNIGHT_SCHEDULED"] = is_overnight_sched.astype("int64")
    df["IS_OVERNIGHT_ACTUAL"] = is_overnight_actual.astype("int64")

    # Departure day offset:
    # - Early departure before midnight (e.g., sched 00:05, actual 23:54 -> -1 day)
    # - Delayed departure past midnight (e.g., sched 23:50, actual 00:15 -> +1 day)
    dep_offset = pd.Series(0, index=df.index, dtype="int64")
    early_prev_day = (
        dep_min.notna()
        & sched_dep_min.notna()
        & (df["DEPARTURE_DELAY"] < 0)
        & (dep_min > sched_dep_min + 60)
    )
    late_next_day = (
        dep_min.notna()
        & sched_dep_min.notna()
        & (df["DEPARTURE_DELAY"] > 0)
        & (dep_min + 60 < sched_dep_min)
    )
    dep_offset = dep_offset.where(~early_prev_day, -1)
    dep_offset = dep_offset.where(~late_next_day, 1)

    sched_arr_offset = is_overnight_sched.astype("int64")
    act_arr_offset = dep_offset + is_overnight_actual.astype("int64")

    df["SCHEDULED_DEPARTURE_DT"] = build_timestamp_str(
        flight_dt, df["SCHEDULED_DEPARTURE"], pd.Series(0, index=df.index, dtype="int64")
    )
    df["SCHEDULED_ARRIVAL_DT"] = build_timestamp_str(
        flight_dt, df["SCHEDULED_ARRIVAL"], sched_arr_offset
    )
    df["DEPARTURE_DT"] = build_timestamp_str(flight_dt, df["DEPARTURE_TIME"], dep_offset)
    df["ARRIVAL_DT"] = build_timestamp_str(flight_dt, df["ARRIVAL_TIME"], act_arr_offset)

    # 5. Flight status & edge-case preservation flags
    df["FLIGHT_STATUS"] = np.where(
        df["CANCELLED"] == 1,
        "CANCELLED",
        np.where(df["DIVERTED"] == 1, "DIVERTED", "COMPLETED"),
    )
    df["CANCELLATION_REASON_DESC"] = (
        df["CANCELLATION_REASON"].map(CANCELLATION_REASON_MAP).astype("string")
    )
    df["IS_NEGATIVE_DEP_DELAY"] = (df["DEPARTURE_DELAY"] < 0).fillna(False).astype("int64")
    df["IS_NEGATIVE_ARR_DELAY"] = (df["ARRIVAL_DELAY"] < 0).fillna(False).astype("int64")
    df["IS_EXTREME_DELAY"] = (
        (df["DEPARTURE_DELAY"] >= 300).fillna(False)
        | (df["ARRIVAL_DELAY"] >= 300).fillna(False)
    ).astype("int64")

    # 6. Cast nullable integer columns so CSV outputs clean integers (no '.0') and empty for NULL
    for col in NULLABLE_INT_COLS:
        df[col] = df[col].round().astype("Int64")
    for col in HHMM_COLS:
        df[col] = df[col].round().astype("Int64")

    return df


def run_cleaning(chunksize: int = CHUNK_SIZE) -> dict[str, Any]:
    """Run full-dataset cleaning pipeline and write data/processed/cleaned_flights.csv."""
    project_root = Path(__file__).resolve().parent.parent
    raw_dir = project_root / "data" / "raw"
    proc_dir = project_root / "data" / "processed"
    meta_dir = project_root / "data" / "metadata"
    proc_dir.mkdir(parents=True, exist_ok=True)
    meta_dir.mkdir(parents=True, exist_ok=True)

    airlines_df = pd.read_csv(raw_dir / "airlines.csv")
    airline_map = dict(
        zip(
            airlines_df["IATA_CODE"].str.strip().str.upper(),
            airlines_df["AIRLINE"].str.strip(),
        )
    )

    raw_flights_path = raw_dir / "flights.csv"
    out_csv_path = proc_dir / "cleaned_flights.csv"

    total_raw_rows = 0
    total_cleaned_rows = 0
    numeric_airport_rows = 0
    cancelled_rows = 0
    diverted_rows = 0
    completed_rows = 0
    neg_dep_rows = 0
    neg_arr_rows = 0
    overnight_sched_rows = 0
    overnight_act_rows = 0
    extreme_delay_rows = 0

    reader = pd.read_csv(
        raw_flights_path,
        dtype=RAW_DTYPES,
        chunksize=chunksize,
        low_memory=False,
    )

    for idx, chunk in enumerate(reader):
        total_raw_rows += len(chunk)
        cleaned = clean_chunk(chunk, airline_map)
        total_cleaned_rows += len(cleaned)

        numeric_airport_rows += int(cleaned["IS_NUMERIC_AIRPORT_CODE"].sum())
        cancelled_rows += int((cleaned["FLIGHT_STATUS"] == "CANCELLED").sum())
        diverted_rows += int((cleaned["FLIGHT_STATUS"] == "DIVERTED").sum())
        completed_rows += int((cleaned["FLIGHT_STATUS"] == "COMPLETED").sum())
        neg_dep_rows += int(cleaned["IS_NEGATIVE_DEP_DELAY"].sum())
        neg_arr_rows += int(cleaned["IS_NEGATIVE_ARR_DELAY"].sum())
        overnight_sched_rows += int(cleaned["IS_OVERNIGHT_SCHEDULED"].sum())
        overnight_act_rows += int(cleaned["IS_OVERNIGHT_ACTUAL"].sum())
        extreme_delay_rows += int(cleaned["IS_EXTREME_DELAY"].sum())

        mode = "w" if idx == 0 else "a"
        header = idx == 0
        cleaned.to_csv(out_csv_path, mode=mode, header=header, index=False)

    stats = {
        "raw_rows": total_raw_rows,
        "cleaned_rows": total_cleaned_rows,
        "rows_removed": total_raw_rows - total_cleaned_rows,
        "cleaned_columns": len(cleaned.columns),
        "cleaned_column_names": list(cleaned.columns),
        "output_file": str(out_csv_path),
        "output_size_bytes": out_csv_path.stat().st_size,
        "status_breakdown": {
            "COMPLETED": completed_rows,
            "CANCELLED": cancelled_rows,
            "DIVERTED": diverted_rows,
        },
        "preserved_edge_cases": {
            "negative_departure_delays": neg_dep_rows,
            "negative_arrival_delays": neg_arr_rows,
            "overnight_scheduled": overnight_sched_rows,
            "overnight_actual": overnight_act_rows,
            "extreme_delays_ge_300": extreme_delay_rows,
            "numeric_airport_code_rows_oct2015": numeric_airport_rows,
        },
    }

    stats_path = meta_dir / "phase2_cleaning_stats.json"
    with stats_path.open("w", encoding="utf-8") as f:
        json.dump(stats, f, indent=2)

    print(f"Cleaned dataset written to: {out_csv_path}")
    print(f"Rows: {total_raw_rows:,} raw -> {total_cleaned_rows:,} cleaned (0 removed)")
    print(f"Columns: {len(cleaned.columns)}")
    return stats


if __name__ == "__main__":
    run_cleaning()
