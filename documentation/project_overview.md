# Project Overview — Airline Delay and Cancellation Analysis

## 1. Introduction
**Airline Delay and Cancellation Analysis** is a college industry-oriented Data Analytics project in the **Travel, Transportation, and Food** domain. Using **5,819,079** real US domestic flight records from 2015 (published by the U.S. Department of Transportation / Bureau of Transportation Statistics via Kaggle), the project builds an end-to-end analytics pipeline across **Python**, **Oracle SQL**, and **Power BI**.

## 2. Business Objectives
1. Measure **average departure and arrival delays by airline** (and verify calculations across three major airlines: `AA`, `DL`, `UA`).
2. Identify **average delays by origin and destination airport**.
3. Quantify **flight cancellation rates** by airline, airport, and month.
4. Track **monthly delay and cancellation trends** across 2015.
5. Identify the **top 5 worst flight routes** using deterministic volume thresholds and tie-breaking.

## 3. Technology Stack & Role of Each Layer
- **Python (Pandas, NumPy, Matplotlib, Jupyter):** Memory-efficient chunked data profiling (`chunksize=200,000`), preprocessing (`cleaned_flights.csv`), and automated QA (`test_validation.py`).
- **Oracle SQL (Star Schema & Views):** Relational modeling (`FACT_FLIGHTS`, `DIM_AIRLINE`, `DIM_AIRPORT`, `DIM_DATE`), 16 business queries, and 6 reusable views for BI consumption.
- **Power BI (Planned Visualization Layer):** Interactive executive dashboard connected to Oracle views or `cleaned_flights.csv` (`.pbix` creation pending Power BI Desktop).
