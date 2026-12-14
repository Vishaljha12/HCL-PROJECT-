# Future Scope & Improvements

1. **Map October 2015 Numeric Airport IDs:** Import the official U.S. DOT `L_AIRPORT_ID.csv` lookup table to resolve all `486,165` October 2015 flights to 3-letter IATA codes and enable a strict `DIM_AIRPORT` foreign key.
2. **Time-Zone Normalization:** Add UTC offsets to `DIM_AIRPORT` so `ARRIVAL_DT - DEPARTURE_DT` can be reconciled directly against `ELAPSED_TIME`.
3. **Predictive Modeling (Machine Learning):** Train classification/regression models (e.g., XGBoost / LightGBM) using departure hour, month, route, and airline to predict flight delay risk before takeoff.
4. **External Weather Integration:** Enrich `FACT_FLIGHTS` with NOAA historical weather data (precipitation, wind speed, visibility) at origin/destination airports.
5. **Automated Power BI Service Refresh:** Schedule incremental refresh in Power BI Service connected to Oracle Database views.
