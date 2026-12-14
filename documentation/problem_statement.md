# Problem Statement

## 1. Background
Flight delays and cancellations cost airlines, airports, and passengers billions of dollars annually in lost productivity, missed connections, crew rescheduling, and passenger dissatisfaction. Because aviation operations span millions of flights, raw operational logs contain structural complexities—cancelled flights without actual timestamps, negative delays from early arrivals, overnight red-eye flights crossing midnight, and inconsistent airport identifiers.

## 2. Core Problem
Organizations need a reliable, auditable analytics pipeline that:
1. Cleans and standardizes `5.82M+` raw flight records **without** distorting KPIs (e.g., never replacing negative delays with zero or imputing missing cancelled arrival delays).
2. Models the data in a clean relational **Star Schema** in Oracle SQL with reusable analytical views.
3. Delivers verified, consistent KPIs across Python, SQL, and BI dashboards to answer:
   - Which airlines have the highest/lowest delays and cancellations?
   - Which airports and routes are most prone to delays?
   - How do delays and cancellations fluctuate by season/month?
