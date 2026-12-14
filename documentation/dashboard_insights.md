# Dashboard Insights & Analytical Findings

> [!NOTE]
> Power BI Desktop (`.pbix`) has not been built yet on this machine. All quantitative insights below are **verified directly from the full 5,819,079-row dataset** via `python/test_validation.py` (`data/metadata/phase5_qa_results.json`) and match the formulas in `sql/04_create_views.sql`.

---

## 1. Executive Summary KPIs (2015 Full Year)
- **Total Scheduled Flights:** `5,819,079`
- **Completed Flights:** `5,714,008` (`98.19%`)
- **Cancelled Flights:** `89,884` (**`1.54%`**)
- **Diverted Flights:** `15,187` (`0.26%`)
- **Average Departure Delay:** **`9.37` minutes**
- **Average Arrival Delay:** **`4.41` minutes**
- **On-Time Arrival Rate (`< 15` min):** **`81.39%`** (`4,650,569` flights)

## 2. Airline Performance Insights (All 14 Carriers)
- **Highest Avg Arrival Delay:** Spirit Air Lines (`NK`) at **`14.47` min**, followed by Frontier (`F9`) at **`12.50` min**.
- **Lowest Avg Arrival Delay:** Alaska Airlines (`AS`) at **`-0.98` min** (arrives early on average!), followed by Delta (`DL`) at **`0.19` min**.
- **Highest Cancellation Rate:** American Eagle (`MQ`) at **`5.10%`** (`15,025` cancelled), followed by Atlantic Southeast (`EV`) at **`2.66%`**.
- **Lowest Cancellation Rate:** Hawaiian Airlines (`HA`) at **`0.22%`**, Alaska (`AS`) at **`0.39%`**, and Delta (`DL`) at **`0.44%`**.

## 3. Monthly Seasonality Insights
- **Winter Weather Peak (February):** Highest cancellation rate at **`4.78%`** (`20,517` cancelled out of `429,191` flights).
- **Summer Congestion Peak (June):** Highest average departure delay (**`13.99` min**) and arrival delay (**`9.60` min**).
- **Best Operational Months (September & October):** Lowest cancellation rates (`0.45%` and `0.50%`) and negative average arrival delays (`-0.77` and `-0.78` min).

## 4. Top 5 Worst Flight Routes (`>= 1,000` Flights)
1. **`DFW -> TYS`** (`1,626` flights) — **`18.50` min** avg arrival delay (`2.95%` cancelled)
2. **`ORD -> DEN`** (`5,613` flights) — **`18.14` min** avg arrival delay (`1.35%` cancelled)
3. **`RIC -> LGA`** (`1,381` flights) — **`17.89` min** avg arrival delay (`6.81%` cancelled)
4. **`SBN -> ORD`** (`1,144` flights) — **`17.29` min** avg arrival delay (`5.07%` cancelled)
5. **`RDU -> LGA`** (`1,878` flights) — **`17.20` min** avg arrival delay (`10.49%` cancelled)
