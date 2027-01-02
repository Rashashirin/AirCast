# AirCast – Urban Air Quality Forecasting System

AirCast is an end-to-end, machine-learning-based urban air quality monitoring and forecasting system designed to analyse historical environmental data and predict next-day PM2.5 concentrations for **Plammoodu, Thiruvananthapuram, Kerala, India**.

The system integrates air quality observations from OpenAQ and meteorological data from Open-Meteo through a structured data pipeline. It performs data preprocessing, exploratory data analysis, time-series feature engineering, machine learning, and forecast generation.

An interactive Streamlit dashboard provides visual access to historical air quality trends, weather information, data availability, and valid forecast results.

## System Architecture

AirCast integrates data collection, preprocessing, feature engineering, machine learning, database management, forecasting, dashboard visualisation, and scheduled automation into a unified workflow.

![AirCast System Architecture](reports/figures/aircast_system_architecture.png)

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

| Category | Technologies |
|---|---|
| Programming | Python |
| Data Processing | Pandas, NumPy |
| Data Visualisation | Matplotlib, Seaborn, Plotly |
| Machine Learning | Scikit-learn |
| Dashboard | Streamlit |
| Database | PostgreSQL |
| Data Sources | OpenAQ, Open-Meteo |
| Automation | Python scripts, Windows Task Scheduler |
| Model Persistence | Joblib |
| Version Control | Git, GitHub |

## System Components

### 1. Data Collection

Retrieves PM2.5 observations from OpenAQ and meteorological observations from Open-Meteo.

### 2. Data Preprocessing

Cleans, validates, and prepares environmental datasets for further analysis and modelling.

### 3. Exploratory Data Analysis

Examines pollution trends, distributions, seasonal patterns, and relationships between PM2.5 concentrations and weather variables.

### 4. Feature Engineering

Creates lag-based, rolling-window, meteorological, and calendar features to support next-day PM2.5 forecasting.

### 5. Machine Learning

Develops and evaluates regression models for next-day PM2.5 prediction using a chronological training and testing split.

### 6. Database Management

Uses PostgreSQL to store air quality observations, weather observations, and forecast records.

### 7. Forecast Generation

Loads a saved Random Forest pipeline and generates next-day PM2.5 predictions when sufficiently recent observations are available.

### 8. Dashboard

Uses Streamlit to display historical air quality trends, weather information, data availability, and valid forecast results.

### 9. Automation

Uses scheduled Python workflows to update environmental data, validate observation freshness, and manage forecast generation.

## Project Structure

```text
AirCast/
│
├── data/
│   ├── raw/
│   ├── interim/
│   └── processed/
│
├── models/
│   ├── random_forest_final.joblib
│   └── random_forest_original.joblib
│
├── reports/
│   ├── aircast_system_architecture.dot
│   └── figures/
│       ├── aircast_system_architecture.png
│       ├── air_quality_overview_forecast.png
│       ├── correlation_heatmap.png
│       ├── dashboard_overview.png
│       ├── data_availability.png
│       ├── monthly_pm25.png
│       ├── pm25_distribution.png
│       ├── pm25_time_series.png
│       ├── pm25_trend.png
│       ├── pm25_weather_relationships.png
│       └── weather_analysis.png
│
├── app.py
├── database.py
├── download_pm25.py
├── download_weather.py
├── clean_data.py
├── eda.py
├── feature_engineering.py
├── train_models.py
├── generate_forecast.py
├── update_database.py
├── run_aircast.py
├── requirements.txt
├── .gitignore
└── README.md
```

The structure highlights the main project components rather than listing every supporting script.

Local environment files, logs, and temporary development files are excluded from version control where appropriate. The logs directory is generated locally during execution.

## Machine Learning Model Evaluation

AirCast uses a Random Forest regression model for next-day PM2.5 prediction.

The model was evaluated using a chronological training and testing split to preserve the time-series order of observations.

The Random Forest model was also compared against a **persistence baseline**, which assumes that the next day's PM2.5 concentration will be equal to the latest observed concentration.

### Evaluation Results

| Metric | Random Forest | Persistence Baseline |
|---|---:|---:|
| Mean Absolute Error (MAE) | 11.251 | 10.339 |
| Root Mean Squared Error (RMSE) | 41.903 | 48.114 |

**Number of test records:** 257

The Random Forest model achieved a lower RMSE than the persistence baseline but a higher MAE.

This indicates mixed model performance:

- The Random Forest model performed better in terms of RMSE.
- The persistence baseline performed better in terms of MAE.
- Further improvements are required before claiming consistent predictive superiority.

These results are based on the available historical test dataset and do not establish that the model consistently outperforms the baseline.

## Exploratory Data Analysis

The project includes visual analysis of historical PM2.5 observations, pollution distributions, monthly patterns, and relationships between air quality and meteorological variables.

### PM2.5 Distribution

![PM2.5 Distribution](reports/figures/pm25_distribution.png)

### Historical PM2.5 Trends

![PM2.5 Time Series](reports/figures/pm25_time_series.png)

### Monthly PM2.5 Analysis

![Monthly PM2.5](reports/figures/monthly_pm25.png)

### Correlation Analysis

![Correlation Heatmap](reports/figures/correlation_heatmap.png)

### PM2.5 and Weather Relationships

![PM2.5 Weather Relationships](reports/figures/pm25_weather_relationships.png)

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

The Streamlit dashboard provides an interactive interface for exploring historical air quality and weather information.

### Dashboard Features

- Historical PM2.5 concentration trends.
- Temperature trends.
- Relative humidity trends.
- Date-range filtering.
- Air quality metrics.
- Latest available observation information.
- Data availability information.
- Display of valid forecasts when available.
- Exclusion of expired forecasts from the current forecast display.

### Dashboard Preview

![AirCast Dashboard Overview](reports/figures/dashboard_overview.png)

![Air Quality Overview and Forecast](reports/figures/air_quality_overview_forecast.png)

![Data Availability Dashboard](reports/figures/data_availability.png)

Additional dashboard and weather visualisations are available in [`reports/figures/`](reports/figures/).

## Automation Workflow

AirCast uses Python scripts and Windows Task Scheduler to automate daily data updates.

The automated workflow:

1. Retrieves recent PM2.5 observations.
2. Retrieves recent weather observations.
3. Updates the PostgreSQL database.
4. Checks the latest available PM2.5 observation date.
5. Validates whether observations are sufficiently recent.
6. Generates a next-day forecast only when freshness conditions are satisfied.
7. Records execution details in log files.

If PM2.5 observations are stale, forecast generation is skipped to avoid presenting an outdated prediction as a current forecast.

The scheduled automation workflow has been tested successfully using Windows Task Scheduler.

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

The live next-day forecasting workflow remains dependent on the availability of sufficiently recent PM2.5 observations.

## Forecasting Considerations and Limitations

- Forecasting performance depends on the availability and quality of environmental observations.
- OpenAQ observation frequency may vary depending on the monitoring station.
- Weather observations and PM2.5 observations may have different reporting frequencies.
- The Random Forest model does not outperform the persistence baseline on every evaluation metric.
- Live forecast validation depends on the availability of sufficiently recent PM2.5 observations.
- The system prioritises data reliability by avoiding forecast generation when the latest PM2.5 observations are outdated.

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

**AirCast — Making urban air quality data more accessible through data science and machine learning.**