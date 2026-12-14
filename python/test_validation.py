"""
Phase 5 QA & Validation Test Suite for Airline Delay and Cancellation Analysis.

Executes full-dataset consistency, three-airline verification, edge-case tests,
and KPI verification across data/raw/flights.csv and data/processed/cleaned_flights.csv
in memory-efficient chunks, saving exact observed results to
data/metadata/phase5_qa_results.json.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd


CHUNK_SIZE = 200_000
THREE_AIRLINES = ["AA", "DL", "UA"]

USE_COLS = [
    "MONTH",
    "AIRLINE_STD",
    "AIRLINE_NAME",
    "ORIGIN_AIRPORT_STD",
    "DESTINATION_AIRPORT_STD",
    "DEPARTURE_TIME",
    "DEPARTURE_DELAY",
    "ELAPSED_TIME",
    "ARRIVAL_TIME",
    "ARRIVAL_DELAY",
    "DISTANCE",
    "DIVERTED",
    "CANCELLED",
    "FLIGHT_STATUS",
    "IS_OVERNIGHT_SCHEDULED",
    "IS_OVERNIGHT_ACTUAL",
    "SCHEDULED_DEPARTURE_DT",
    "SCHEDULED_ARRIVAL_DT",
    "DEPARTURE_DT",
    "ARRIVAL_DT",
]

DTYPES = {
    "MONTH": "int64",
    "AIRLINE_STD": "string",
    "AIRLINE_NAME": "string",
    "ORIGIN_AIRPORT_STD": "string",
    "DESTINATION_AIRPORT_STD": "string",
    "DEPARTURE_TIME": "Int64",
    "DEPARTURE_DELAY": "Int64",
    "ELAPSED_TIME": "Int64",
    "ARRIVAL_TIME": "Int64",
    "ARRIVAL_DELAY": "Int64",
    "DISTANCE": "Int64",
    "DIVERTED": "int64",
    "CANCELLED": "int64",
    "FLIGHT_STATUS": "string",
    "IS_OVERNIGHT_SCHEDULED": "int64",
    "IS_OVERNIGHT_ACTUAL": "int64",
    "SCHEDULED_DEPARTURE_DT": "string",
    "SCHEDULED_ARRIVAL_DT": "string",
    "DEPARTURE_DT": "string",
    "ARRIVAL_DT": "string",
}


def run_qa_suite(chunksize: int = CHUNK_SIZE) -> dict[str, Any]:
    """Run all Phase 5 QA checks and KPI computations on cleaned_flights.csv."""
    project_root = Path(__file__).resolve().parent.parent
    cleaned_path = project_root / "data" / "processed" / "cleaned_flights.csv"
    meta_dir = project_root / "data" / "metadata"

    with (meta_dir / "phase1_profile_stats.json").open("r", encoding="utf-8") as f:
        phase1 = json.load(f)["flights"]

    # Global accumulators
    total_flights = 0
    cancelled_flights = 0
    diverted_flights = 0
    completed_flights = 0
    on_time_flights = 0

    dep_delay_sum = 0.0
    dep_delay_cnt = 0
    dep_delay_zero_clipped_sum = 0.0  # To demonstrate distortion if negatives were zeroed

    arr_delay_sum = 0.0
    arr_delay_cnt = 0
    arr_delay_zero_clipped_sum = 0.0

    neg_dep_cnt = 0
    neg_arr_cnt = 0
    cancelled_missing_dep = 0
    cancelled_missing_arr = 0
    cancelled_non_null_arr_delay = 0
    overnight_sched_cnt = 0
    overnight_act_cnt = 0
    overnight_non_positive_elapsed = 0
    overnight_invalid_sched_dt_order = 0

    # Grouped accumulators
    airline_chunks: list[pd.DataFrame] = []
    monthly_chunks: list[pd.DataFrame] = []
    origin_chunks: list[pd.DataFrame] = []
    route_chunks: list[pd.DataFrame] = []

    reader = pd.read_csv(
        cleaned_path,
        usecols=USE_COLS,
        dtype=DTYPES,
        chunksize=chunksize,
        low_memory=False,
    )

    for chunk in reader:
        total_flights += len(chunk)
        is_canc = chunk["CANCELLED"] == 1
        is_div = chunk["DIVERTED"] == 1
        is_comp = chunk["FLIGHT_STATUS"] == "COMPLETED"

        cancelled_flights += int(is_canc.sum())
        diverted_flights += int(is_div.sum())
        completed_flights += int(is_comp.sum())
        on_time_flights += int((is_comp & (chunk["ARRIVAL_DELAY"] < 15)).sum())

        dep_vals = chunk["DEPARTURE_DELAY"].dropna().astype("float64")
        dep_delay_sum += float(dep_vals.sum())
        dep_delay_cnt += int(len(dep_vals))
        dep_delay_zero_clipped_sum += float(dep_vals.clip(lower=0).sum())

        arr_vals = chunk["ARRIVAL_DELAY"].dropna().astype("float64")
        arr_delay_sum += float(arr_vals.sum())
        arr_delay_cnt += int(len(arr_vals))
        arr_delay_zero_clipped_sum += float(arr_vals.clip(lower=0).sum())

        neg_dep_cnt += int((chunk["DEPARTURE_DELAY"] < 0).fillna(False).sum())
        neg_arr_cnt += int((chunk["ARRIVAL_DELAY"] < 0).fillna(False).sum())

        cancelled_missing_dep += int((is_canc & chunk["DEPARTURE_TIME"].isna()).sum())
        cancelled_missing_arr += int((is_canc & chunk["ARRIVAL_TIME"].isna()).sum())
        cancelled_non_null_arr_delay += int((is_canc & chunk["ARRIVAL_DELAY"].notna()).sum())

        is_ov_sched = chunk["IS_OVERNIGHT_SCHEDULED"] == 1
        is_ov_act = chunk["IS_OVERNIGHT_ACTUAL"] == 1
        overnight_sched_cnt += int(is_ov_sched.sum())
        overnight_act_cnt += int(is_ov_act.sum())
        overnight_non_positive_elapsed += int(
            (is_ov_act & chunk["ELAPSED_TIME"].notna() & (chunk["ELAPSED_TIME"] <= 0)).sum()
        )
        s_dep_dt = pd.to_datetime(chunk.loc[is_ov_sched, "SCHEDULED_DEPARTURE_DT"])
        s_arr_dt = pd.to_datetime(chunk.loc[is_ov_sched, "SCHEDULED_ARRIVAL_DT"])
        overnight_invalid_sched_dt_order += int((s_arr_dt <= s_dep_dt).sum())

        # Airline aggregation
        airline_chunks.append(
            chunk.groupby(["AIRLINE_STD", "AIRLINE_NAME"], as_index=False).agg(
                total_flights=("CANCELLED", "size"),
                cancelled_flights=("CANCELLED", "sum"),
                dep_delay_sum=("DEPARTURE_DELAY", "sum"),
                dep_delay_cnt=("DEPARTURE_DELAY", "count"),
                arr_delay_sum=("ARRIVAL_DELAY", "sum"),
                arr_delay_cnt=("ARRIVAL_DELAY", "count"),
            )
        )

        # Monthly aggregation
        monthly_chunks.append(
            chunk.groupby("MONTH", as_index=False).agg(
                total_flights=("CANCELLED", "size"),
                cancelled_flights=("CANCELLED", "sum"),
                dep_delay_sum=("DEPARTURE_DELAY", "sum"),
                dep_delay_cnt=("DEPARTURE_DELAY", "count"),
                arr_delay_sum=("ARRIVAL_DELAY", "sum"),
                arr_delay_cnt=("ARRIVAL_DELAY", "count"),
            )
        )

        # Origin airport aggregation
        origin_chunks.append(
            chunk.groupby("ORIGIN_AIRPORT_STD", as_index=False).agg(
                total_flights=("CANCELLED", "size"),
                cancelled_flights=("CANCELLED", "sum"),
                dep_delay_sum=("DEPARTURE_DELAY", "sum"),
                dep_delay_cnt=("DEPARTURE_DELAY", "count"),
            )
        )

        # Route aggregation
        route_chunks.append(
            chunk.groupby(["ORIGIN_AIRPORT_STD", "DESTINATION_AIRPORT_STD"], as_index=False).agg(
                total_flights=("CANCELLED", "size"),
                cancelled_flights=("CANCELLED", "sum"),
                dep_delay_sum=("DEPARTURE_DELAY", "sum"),
                dep_delay_cnt=("DEPARTURE_DELAY", "count"),
                arr_delay_sum=("ARRIVAL_DELAY", "sum"),
                arr_delay_cnt=("ARRIVAL_DELAY", "count"),
            )
        )

    # Combine Airline stats
    airline_df = (
        pd.concat(airline_chunks)
        .groupby(["AIRLINE_STD", "AIRLINE_NAME"], as_index=False)
        .sum()
    )
    airline_df["avg_dep_delay"] = (airline_df["dep_delay_sum"] / airline_df["dep_delay_cnt"]).round(2)
    airline_df["avg_arr_delay"] = (airline_df["arr_delay_sum"] / airline_df["arr_delay_cnt"]).round(2)
    airline_df["cancellation_pct"] = (airline_df["cancelled_flights"] / airline_df["total_flights"] * 100).round(2)
    airline_df = airline_df.sort_values("avg_arr_delay", ascending=False)

    # Combine Monthly stats
    monthly_df = pd.concat(monthly_chunks).groupby("MONTH", as_index=False).sum()
    monthly_df["avg_dep_delay"] = (monthly_df["dep_delay_sum"] / monthly_df["dep_delay_cnt"]).round(2)
    monthly_df["avg_arr_delay"] = (monthly_df["arr_delay_sum"] / monthly_df["arr_delay_cnt"]).round(2)
    monthly_df["cancellation_pct"] = (monthly_df["cancelled_flights"] / monthly_df["total_flights"] * 100).round(2)

    # Combine Origin airport stats (>= 5,000 flights)
    origin_df = pd.concat(origin_chunks).groupby("ORIGIN_AIRPORT_STD", as_index=False).sum()
    origin_df["avg_dep_delay"] = (origin_df["dep_delay_sum"] / origin_df["dep_delay_cnt"]).round(2)
    origin_df["cancellation_pct"] = (origin_df["cancelled_flights"] / origin_df["total_flights"] * 100).round(2)
    top5_origins = origin_df[origin_df["total_flights"] >= 5000].sort_values(
        ["avg_dep_delay", "cancellation_pct"], ascending=[False, False]
    ).head(5)

    # Combine Route stats
    route_df = (
        pd.concat(route_chunks)
        .groupby(["ORIGIN_AIRPORT_STD", "DESTINATION_AIRPORT_STD"], as_index=False)
        .sum()
    )
    route_df["route"] = route_df["ORIGIN_AIRPORT_STD"] + " -> " + route_df["DESTINATION_AIRPORT_STD"]
    route_df["avg_dep_delay"] = (route_df["dep_delay_sum"] / route_df["dep_delay_cnt"]).round(2)
    route_df["avg_arr_delay"] = (route_df["arr_delay_sum"] / route_df["arr_delay_cnt"]).round(2)
    route_df["cancellation_pct"] = (route_df["cancelled_flights"] / route_df["total_flights"] * 100).round(2)

    # Unfiltered top 5 routes (demonstrates low-volume distortion)
    top5_routes_unfiltered = route_df.sort_values(
        ["avg_arr_delay", "total_flights"], ascending=[False, False]
    ).head(5)

    # Filtered top 5 worst routes (>= 1,000 flights, matching SQL tie-breaking)
    top5_routes_filtered = (
        route_df[route_df["total_flights"] >= 1000]
        .sort_values(
            ["avg_arr_delay", "avg_dep_delay", "cancellation_pct", "total_flights", "ORIGIN_AIRPORT_STD", "DESTINATION_AIRPORT_STD"],
            ascending=[False, False, False, False, True, True],
        )
        .head(5)
    )

    # Three-airline verification
    three_airlines_df = airline_df[airline_df["AIRLINE_STD"].isin(THREE_AIRLINES)].sort_values("AIRLINE_STD")

    # Test assertions
    tests = {
        "T1_consistency_raw_vs_cleaned_rows": total_flights == phase1["rows"],
        "T2_consistency_cancelled_count": cancelled_flights == phase1["quality_and_edge_cases"]["cancelled_count"],
        "T3_consistency_negative_dep_delays": neg_dep_cnt == phase1["quality_and_edge_cases"]["negative_departure_delay_count"],
        "T4_consistency_negative_arr_delays": neg_arr_cnt == phase1["quality_and_edge_cases"]["negative_arrival_delay_count"],
        "T5_edge_cancelled_excluded_from_arr_delay": cancelled_non_null_arr_delay == 0,
        "T6_edge_cancelled_missing_arr_time_all": cancelled_missing_arr == cancelled_flights,
        "T7_edge_overnight_positive_elapsed_time": overnight_non_positive_elapsed == 0,
        "T8_edge_overnight_sched_dt_rollover_valid": overnight_invalid_sched_dt_order == 0,
        "T9_edge_three_airlines_present": len(three_airlines_df) == 3,
        "T10_kpi_on_time_pct_valid_range": 0.0 < (on_time_flights / completed_flights * 100) < 100.0,
    }

    results = {
        "tests": tests,
        "all_tests_passed": all(tests.values()),
        "executive_kpis": {
            "total_flights": total_flights,
            "completed_flights": completed_flights,
            "cancelled_flights": cancelled_flights,
            "diverted_flights": diverted_flights,
            "cancellation_rate_pct": round(cancelled_flights / total_flights * 100, 2),
            "avg_departure_delay_min": round(dep_delay_sum / dep_delay_cnt, 2),
            "avg_arrival_delay_min": round(arr_delay_sum / arr_delay_cnt, 2),
            "on_time_flights": on_time_flights,
            "on_time_pct": round(on_time_flights / completed_flights * 100, 2),
        },
        "negative_delay_distortion_check": {
            "actual_avg_dep_delay_with_negatives": round(dep_delay_sum / dep_delay_cnt, 2),
            "distorted_avg_dep_delay_if_zeroed": round(dep_delay_zero_clipped_sum / dep_delay_cnt, 2),
            "actual_avg_arr_delay_with_negatives": round(arr_delay_sum / arr_delay_cnt, 2),
            "distorted_avg_arr_delay_if_zeroed": round(arr_delay_zero_clipped_sum / arr_delay_cnt, 2),
        },
        "edge_case_counts": {
            "cancelled_missing_dep_time": cancelled_missing_dep,
            "cancelled_missing_arr_time": cancelled_missing_arr,
            "cancelled_non_null_arr_delay": cancelled_non_null_arr_delay,
            "overnight_scheduled_count": overnight_sched_cnt,
            "overnight_actual_count": overnight_act_cnt,
            "overnight_non_positive_elapsed": overnight_non_positive_elapsed,
            "overnight_invalid_sched_dt_order": overnight_invalid_sched_dt_order,
        },
        "three_airline_verification": three_airlines_df[
            [
                "AIRLINE_STD", "AIRLINE_NAME", "total_flights",
                "dep_delay_cnt", "arr_delay_cnt",
                "avg_dep_delay", "avg_arr_delay",
                "cancelled_flights", "cancellation_pct",
            ]
        ].to_dict(orient="records"),
        "all_airlines": airline_df[
            [
                "AIRLINE_STD", "AIRLINE_NAME", "total_flights",
                "avg_dep_delay", "avg_arr_delay",
                "cancelled_flights", "cancellation_pct",
            ]
        ].to_dict(orient="records"),
        "monthly_kpis": monthly_df[
            ["MONTH", "total_flights", "cancelled_flights", "cancellation_pct", "avg_dep_delay", "avg_arr_delay"]
        ].to_dict(orient="records"),
        "top5_origin_airports_ge_5000": top5_origins[
            ["ORIGIN_AIRPORT_STD", "total_flights", "avg_dep_delay", "cancellation_pct"]
        ].to_dict(orient="records"),
        "top5_worst_routes_ge_1000": top5_routes_filtered[
            ["route", "total_flights", "avg_dep_delay", "avg_arr_delay", "cancellation_pct"]
        ].to_dict(orient="records"),
        "top5_worst_routes_unfiltered": top5_routes_unfiltered[
            ["route", "total_flights", "avg_dep_delay", "avg_arr_delay", "cancellation_pct"]
        ].to_dict(orient="records"),
    }

    out_path = meta_dir / "phase5_qa_results.json"
    with out_path.open("w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)

    print("=== Phase 5 QA Test Results ===")
    for k, v in tests.items():
        print(f"  {k}: {'PASS' if v else 'FAIL'}")
    if not results["all_tests_passed"]:
        raise RuntimeError("One or more Phase 5 QA tests failed!")
    print(f"All 10/10 Python QA tests PASSED! Results saved to: {out_path}")
    return results


if __name__ == "__main__":
    run_qa_suite()
