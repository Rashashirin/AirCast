
# AirCast - Urban Air Quality Forecasting System

AirCast is a machine-learning-based urban air quality forecasting system designed to analyse historical environmental data and predict next-day PM2.5 concentrations for Plammoodu, Thiruvananthapuram, Kerala, India.

The system integrates air quality observations and meteorological data through a structured data pipeline. It processes environmental data, performs exploratory analysis, engineers time-series features, and generates PM2.5 predictions using a Random Forest regression model.

An interactive Streamlit dashboard provides visual access to historical air quality trends, weather information, data availability, and valid forecast results.

## Project Objectives

- Collect historical PM2.5 and weather observations.
- Clean, preprocess, and validate environmental datasets.
- Analyse pollution patterns and relationships with meteorological variables.
- Engineer time-series, rolling-window, weather, and calendar features.
- Develop and evaluate machine learning models for next-day PM2.5 forecasting.
- Store environmental observations and forecast records in PostgreSQL.
- Present air quality information through an interactive dashboard.
- Automate daily data updates and forecasting workflows.
- Validate observation freshness before generating forecasts.
- Prevent outdated forecasts from being presented as current predictions.

## Technology Stack

- **Programming:** Python
- **Data Processing:** Pandas, NumPy
- **Data Visualisation:** Matplotlib, Seaborn, Plotly
- **Machine Learning:** Scikit-learn
- **Dashboard:** Streamlit
- **Database:** PostgreSQL
- **Data Sources:** OpenAQ, Open-Meteo
- **Automation:** Python scripts, Windows Task Scheduler
- **Model Persistence:** Joblib
- **Other Tools:** Git, GitHub

## System Components

1. **Data Collection:** Retrieves PM2.5 observations from OpenAQ and meteorological observations from Open-Meteo.
2. **Data Preprocessing:** Cleans, validates, and prepares environmental datasets.
3. **Exploratory Data Analysis:** Examines pollution trends, distributions, and relationships with weather variables.
4. **Feature Engineering:** Creates lag-based, rolling-window, meteorological, and calendar features.
5. **Machine Learning:** Trains and evaluates regression models for next-day PM2.5 prediction.
6. **Database Management:** Stores air quality observations, weather observations, and forecast records in PostgreSQL.
7. **Forecast Generation:** Loads a saved Random Forest pipeline and generates next-day PM2.5 predictions when sufficiently recent observations are available.
8. **Dashboard:** Displays historical air quality trends, weather information, data availability, and valid forecast results using Streamlit.
9. **Automation:** Updates environmental data, checks observation freshness, and manages the forecasting workflow through scheduled execution.

## Project Structure

```text
AirCast/
|
|-- data/
|   |-- raw/
|   |-- interim/
|   |-- processed/
|
|-- logs/
|-- models/
|   |-- random_forest_final.joblib
|   |-- random_forest_original.joblib
|
|-- reports/
|   |-- figures/
|
|-- app.py
|-- database.py
|-- download_pm25.py
|-- download_weather.py
|-- clean_data.py
|-- eda.py
|-- feature_engineering.py
|-- train_models.py
|-- generate_forecast.py
|-- update_database.py
|-- run_aircast.py
|-- requirements.txt
|-- README.md
```

*Note: The structure above highlights the main project components rather than listing every supporting script.*

## Machine Learning Model Evaluation

AirCast uses a Random Forest regression model for next-day PM2.5 prediction.

The model was evaluated using a chronological training and testing split to preserve the time-series order of observations.

The Random Forest model was also compared against a persistence baseline, which assumes that the next day's PM2.5 concentration will be equal to the latest observed concentration.

### Evaluation Results

| Metric | Random Forest | Persistence Baseline |
|---|---:|---:|
| Mean Absolute Error (MAE) | 11.251 | 10.339 |
| Root Mean Squared Error (RMSE) | 41.903 | 48.114 |

- Number of test records: 257
- Random Forest MAE: 11.251
- Random Forest RMSE: 41.903

The Random Forest model achieved a lower RMSE than the persistence baseline but a higher MAE. This indicates that model performance is mixed and that further improvements are required.

These results are based on the available historical test dataset and do not establish that the model consistently outperforms the baseline.

## Database Management

PostgreSQL is used to store and manage environmental observations and forecast records.

The database supports:
- PM2.5 observation storage.
- Meteorological observation storage.
- Forecast record storage.
- Retrieval of historical observations for dashboard visualisation.
- Data updates through the automated workflow.

Database connectivity and basic CRUD operations were tested successfully.

## Dashboard

The Streamlit dashboard provides:

- Historical PM2.5 concentration trends.
- Temperature trends.
- Relative humidity trends.
- Date-range filtering.
- Air quality metrics.
- Latest available observation information.
- Data availability information.
- Display of valid forecasts when available.

Expired forecasts are excluded from the current forecast display.

## Automation Workflow

AirCast uses Python scripts and Windows Task Scheduler to automate daily data updates.

The automated workflow:

1. Retrieves recent PM2.5 observations.
2. Retrieves recent weather observations.
3. Updates the PostgreSQL database.
4. Checks the latest available PM2.5 observation date.
5. Validates whether the observations are sufficiently recent.
6. Generates a next-day forecast only when the freshness conditions are satisfied.
7. Records execution details in log files.

If PM2.5 observations are stale, forecast generation is skipped to avoid presenting an outdated prediction as a current forecast.

The scheduled automation workflow has been tested successfully using Windows Task Scheduler.

## Forecasting Considerations and Limitations

- Forecasting performance depends on the availability and quality of environmental observations.
- OpenAQ observation frequency may vary depending on the monitoring station.
- Weather observations and PM2.5 observations may have different reporting frequencies.
- The Random Forest model does not outperform the persistence baseline on every evaluation metric.
- Live forecast validation depends on the availability of sufficiently recent PM2.5 observations.

The system prioritises data reliability by avoiding forecast generation when the latest PM2.5 observations are outdated.

## Testing and Validation

The following components have been tested:

- Data collection and API connectivity.
- Data cleaning and preprocessing.
- Database connectivity.
- Database CRUD operations.
- Machine learning model training and evaluation.
- Forecast generation pipeline and feature compatibility.
- Streamlit dashboard functionality.
- Dashboard date filtering and metric updates.
- Expired forecast handling.
- Automated database updates.
- Data freshness validation.
- Windows Task Scheduler execution.
- Automation logging.

The live next-day forecasting workflow remains dependent on the availability of fresh PM2.5 observations.

## Project Scope and Future Improvements

The current implementation focuses on daily average PM2.5 forecasting for Plammoodu, Thiruvananthapuram, Kerala, India.

Potential future improvements include:

- Incorporating additional air quality monitoring stations.
- Improving model performance through further feature engineering and hyperparameter optimisation.
- Evaluating additional forecasting algorithms.
- Incorporating more recent and reliable PM2.5 observations.
- Implementing systematic forecast-versus-actual evaluation.
- Deploying the dashboard to a public hosting platform.
- Extending the system to additional air quality indicators.

## Conclusion

AirCast demonstrates an end-to-end approach to location-specific air quality analysis and next-day PM2.5 forecasting.

It integrates environmental data collection, preprocessing, exploratory analysis, feature engineering, machine learning, PostgreSQL database management, interactive visualisation, and automated data updates into a unified system.

The implementation also incorporates data freshness validation to prevent outdated observations from being used to present misleading current forecasts.
