# Three-Airline Verification (`AA`, `DL`, `UA`)

To satisfy the project requirement *"Verify average delay for 3 airlines"*, we selected three major US carriers present in the dataset:
1. **`AA`** — American Airlines Inc.
2. **`DL`** — Delta Air Lines Inc.
3. **`UA`** — United Air Lines Inc.

---

## 1. Python Pandas Verified Results (Full Dataset)

| Airline Code | Airline Name | Total Flights | Eligible Dep Flights | Eligible Arr Flights | Avg Dep Delay (min) | Avg Arr Delay (min) | Cancelled Flights | Cancellation % |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| **AA** | American Airlines Inc. | `725,984` | `715,598` | `712,935` | `8.90` | `3.45` | `10,919` | `1.50%` |
| **DL** | Delta Air Lines Inc. | `875,881` | `872,177` | `870,275` | `7.37` | `0.19` | `3,824` | `0.44%` |
| **UA** | United Air Lines Inc. | `515,723` | `509,534` | `507,762` | `14.44` | `5.43` | `6,573` | `1.27%` |

---

## 2. Python vs. Oracle SQL Comparison Table

> [!NOTE]
> Oracle Database is not installed/running locally, so live Oracle SQL results are marked `PENDING LIVE ORACLE EXECUTION`. Run Query #7 in `sql/05_validation_queries.sql` after importing `cleaned_flights.csv` and verify `|Python - SQL| <= 0.01`.

| Airline | Metric | Python Result | Oracle SQL Result | Difference | Tolerance | Status |
|---|---|---:|---:|---:|---|---|
| **AA** | Total Flights | `725,984` | *Pending Oracle DB* | — | `0` | Python PASS / SQL Pending |
| **AA** | Avg Departure Delay (min) | `8.90` | *Pending Oracle DB* | — | `<= 0.01` | Python PASS / SQL Pending |
| **AA** | Avg Arrival Delay (min) | `3.45` | *Pending Oracle DB* | — | `<= 0.01` | Python PASS / SQL Pending |
| **AA** | Cancelled Flights | `10,919` | *Pending Oracle DB* | — | `0` | Python PASS / SQL Pending |
| **AA** | Cancellation % | `1.50%` | *Pending Oracle DB* | — | `<= 0.01%` | Python PASS / SQL Pending |
| **DL** | Total Flights | `875,881` | *Pending Oracle DB* | — | `0` | Python PASS / SQL Pending |
| **DL** | Avg Departure Delay (min) | `7.37` | *Pending Oracle DB* | — | `<= 0.01` | Python PASS / SQL Pending |
| **DL** | Avg Arrival Delay (min) | `0.19` | *Pending Oracle DB* | — | `<= 0.01` | Python PASS / SQL Pending |
| **DL** | Cancelled Flights | `3,824` | *Pending Oracle DB* | — | `0` | Python PASS / SQL Pending |
| **DL** | Cancellation % | `0.44%` | *Pending Oracle DB* | — | `<= 0.01%` | Python PASS / SQL Pending |
| **UA** | Total Flights | `515,723` | *Pending Oracle DB* | — | `0` | Python PASS / SQL Pending |
| **UA** | Avg Departure Delay (min) | `14.44` | *Pending Oracle DB* | — | `<= 0.01` | Python PASS / SQL Pending |
| **UA** | Avg Arrival Delay (min) | `5.43` | *Pending Oracle DB* | — | `<= 0.01` | Python PASS / SQL Pending |
| **UA** | Cancelled Flights | `6,573` | *Pending Oracle DB* | — | `0` | Python PASS / SQL Pending |
| **UA** | Cancellation % | `1.27%` | *Pending Oracle DB* | — | `<= 0.01%` | Python PASS / SQL Pending |
