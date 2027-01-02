
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from datetime import date
from database import get_connection


# --------------------------------------------------
# 1. PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="AirCast | Air Quality Monitor",
    page_icon="🌍",
    layout="wide"
)

st.title("🌍 AirCast")
st.subheader("Urban Air Quality Monitoring Dashboard")

st.caption(
    "Monitoring air quality and weather conditions "
    "at Plammoodu, Thiruvananthapuram."
)


# --------------------------------------------------
# 2. LOAD HISTORICAL DATA FROM POSTGRESQL
# --------------------------------------------------

@st.cache_data(ttl=300)
def load_data():

    with get_connection() as conn:
        with conn.cursor() as cur:

            cur.execute("""
                SELECT
                    a.observation_date,
                    a.pm25,
                    w.temperature,
                    w.relative_humidity,
                    w.precipitation,
                    w.wind_speed,
                    w.wind_direction,
                    w.pressure,
                    w.cloud_cover

                FROM air_quality_observations a

                JOIN weather_observations w
                    ON a.location_id = w.location_id
                    AND a.observation_date = w.observation_date

                ORDER BY a.observation_date;
            """)

            rows = cur.fetchall()
            columns = [desc[0] for desc in cur.description]

    return pd.DataFrame(rows, columns=columns)


# --------------------------------------------------
# 3. LOAD LATEST DATA AVAILABILITY
# --------------------------------------------------

@st.cache_data(ttl=300)
def load_data_availability():

    with get_connection() as conn:
        with conn.cursor() as cur:

            cur.execute("""
                SELECT
                    (SELECT MAX(observation_date)
                     FROM air_quality_observations
                     WHERE location_id = 1),

                    (SELECT MAX(observation_date)
                     FROM weather_observations
                     WHERE location_id = 1);
            """)

            row = cur.fetchone()

    return {
        "latest_pm25_date": row[0],
        "latest_weather_date": row[1]
    }


# --------------------------------------------------
# 4. LOAD LATEST VALID FORECAST
# --------------------------------------------------

@st.cache_data(ttl=60)
def load_latest_forecast():

    with get_connection() as conn:
        with conn.cursor() as cur:

            cur.execute("""
                SELECT
                    f.forecast_id,
                    f.generated_at,
                    f.target_date,
                    f.predicted_pm25,
                    f.model_version

                FROM forecasts f

                WHERE f.location_id = 1

                AND f.target_date >= CURRENT_DATE

                AND f.target_date = (
                    SELECT MAX(a.observation_date) + 1
                    FROM air_quality_observations a
                    WHERE a.location_id = 1
                )

                ORDER BY
                    f.generated_at DESC,
                    f.forecast_id DESC

                LIMIT 1;
            """)

            row = cur.fetchone()

    if row is None:
        return None

    return {
        "forecast_id": row[0],
        "generated_at": row[1],
        "target_date": row[2],
        "predicted_pm25": float(row[3]),
        "model_version": row[4]
    }


# --------------------------------------------------
# 5. PM2.5 CATEGORY FUNCTION
# --------------------------------------------------

def get_pm25_category(value):

    if value <= 30:
        return "Good"

    elif value <= 60:
        return "Satisfactory"

    elif value <= 90:
        return "Moderate"

    elif value <= 120:
        return "Poor"

    elif value <= 250:
        return "Very Poor"

    else:
        return "Severe"


# --------------------------------------------------
# 6. DATA FRESHNESS FUNCTION
# --------------------------------------------------

def get_freshness_status(observation_date):

    if observation_date is None:
        return "No data available"

    days_old = (date.today() - observation_date).days

    if days_old < 0:
        return "Future-dated observation"

    elif days_old == 0:
        return "Observed today"

    elif days_old == 1:
        return "1 day behind"

    else:
        return f"{days_old} days behind"


# --------------------------------------------------
# 7. DASHBOARD
# --------------------------------------------------

try:

    df = load_data()
    forecast = load_latest_forecast()
    availability = load_data_availability()

    if df.empty:
        st.warning("No monitoring data available.")
        st.stop()


    # --------------------------------------------------
    # DATE FILTER
    # --------------------------------------------------

    st.subheader("Explore Historical Data")

    min_date = df["observation_date"].min()
    max_date = df["observation_date"].max()

    col1, col2 = st.columns(2)

    with col1:
        start_date = st.date_input(
            "Start date",
            value=min_date,
            min_value=min_date,
            max_value=max_date,
            key="start_date"
        )

    with col2:
        end_date = st.date_input(
            "End date",
            value=max_date,
            min_value=min_date,
            max_value=max_date,
            key="end_date"
        )

    if start_date > end_date:
        st.error("Start date cannot be later than end date.")
        st.stop()

    filtered_df = df[
        (df["observation_date"] >= start_date) &
        (df["observation_date"] <= end_date)
    ]

    if filtered_df.empty:
        st.warning("No observations available for this date range.")
        st.stop()

    latest = filtered_df.iloc[-1]


    # --------------------------------------------------
    # AIR QUALITY STATUS
    # --------------------------------------------------

    st.divider()
    st.subheader("Air Quality Status")

    latest_pm25 = float(latest["pm25"])
    category = get_pm25_category(latest_pm25)

    st.metric(
        "Latest Actual PM2.5 Observation",
        f"{latest_pm25:.1f} µg/m³"
    )

    st.caption(
        f"Observation date: {latest['observation_date']}"
    )

    if category in ["Good", "Satisfactory"]:
        st.success(f"PM2.5 Category: {category}")

    elif category == "Moderate":
        st.info(f"PM2.5 Category: {category}")

    elif category == "Poor":
        st.warning(f"PM2.5 Category: {category}")

    else:
        st.error(f"PM2.5 Category: {category}")

    st.caption(
        "Categories use Indian CPCB PM2.5 concentration "
        "breakpoints. This is not a complete AQI calculation."
    )


    # --------------------------------------------------
    # KEY METRICS
    # --------------------------------------------------

    st.subheader("Air Quality Overview")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Latest PM2.5",
        f"{latest_pm25:.1f} µg/m³"
    )

    col2.metric(
        "Average PM2.5",
        f"{filtered_df['pm25'].mean():.1f} µg/m³"
    )

    col3.metric(
        "Temperature",
        f"{latest['temperature']:.1f} °C"
    )

    col4.metric(
        "Humidity",
        f"{latest['relative_humidity']:.1f}%"
    )

    st.divider()


    # --------------------------------------------------
    # PM2.5 FORECAST
    # --------------------------------------------------

    st.subheader("🔮 PM2.5 Forecast")

    if forecast is None:

        st.warning(
            "No valid current forecast is available. "
            "The latest saved forecast may have expired, "
            "or fresh PM2.5 observations are not yet available. "
            "The dashboard does not display expired forecasts "
            "as current predictions."
        )

    else:

        forecast_pm25 = forecast["predicted_pm25"]
        forecast_category = get_pm25_category(forecast_pm25)

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Predicted PM2.5",
            f"{forecast_pm25:.2f} µg/m³"
        )

        col2.metric(
            "Forecast Date",
            str(forecast["target_date"])
        )

        col3.metric(
            "Predicted Category",
            forecast_category
        )

        st.caption(
            f"Forecast ID: {forecast['forecast_id']} | "
            f"Model: {forecast['model_version']}"
        )

        st.caption(
            f"Generated at: {forecast['generated_at']}"
        )

        st.warning(
            "Experimental forecast: some input features may be "
            "missing and are filled using the model's trained "
            "median imputer. Check the forecast generator output "
            "for exact input completeness. Missing recent "
            "observations may affect prediction accuracy."
        )

        st.info(
            "This is a predicted PM2.5 concentration, not an "
            "actual measurement. Actual air quality may differ."
        )

    st.divider()


    # --------------------------------------------------
    # HISTORICAL PM2.5 CHART WITH FORECAST
    # --------------------------------------------------

    st.subheader("Air Quality Trends")

    fig = px.line(
        filtered_df,
        x="observation_date",
        y="pm25",
        title="Historical PM2.5 Concentration",
        labels={
            "observation_date": "Date",
            "pm25": "PM2.5 (µg/m³)"
        }
    )

    if (
        forecast is not None
        and end_date >= max_date
        and forecast["target_date"] > max_date
    ):

        latest_actual = df.iloc[-1]

        latest_actual_date = latest_actual["observation_date"]
        latest_actual_pm25 = float(latest_actual["pm25"])

        forecast_date = forecast["target_date"]

        fig.add_trace(
            go.Scatter(
                x=[latest_actual_date, forecast_date],
                y=[latest_actual_pm25, forecast_pm25],
                mode="lines",
                name="Forecast path",
                line=dict(
                    dash="dash",
                    width=2
                ),
                hoverinfo="skip"
            )
        )

        fig.add_trace(
            go.Scatter(
                x=[forecast_date],
                y=[forecast_pm25],
                mode="markers",
                name="Predicted PM2.5",
                marker=dict(
                    symbol="diamond",
                    size=12
                ),
                hovertemplate=(
                    "Forecast date: %{x}<br>"
                    "Predicted PM2.5: %{y:.2f} µg/m³"
                    "<extra></extra>"
                )
            )
        )

    fig.update_layout(
        hovermode="x unified",
        xaxis_title="Date",
        yaxis_title="PM2.5 (µg/m³)"
    )

    st.plotly_chart(fig, width="stretch")

    if forecast is not None:
        st.caption(
            "The solid line represents historical observations. "
            "The dashed line and diamond marker represent the "
            "latest valid model forecast, not an actual measurement."
        )


    # --------------------------------------------------
    # WEATHER ANALYSIS
    # --------------------------------------------------

    st.subheader("Weather Analysis")

    col1, col2 = st.columns(2)

    with col1:

        temp_fig = px.line(
            filtered_df,
            x="observation_date",
            y="temperature",
            title="Temperature Trend",
            labels={
                "observation_date": "Date",
                "temperature": "Temperature (°C)"
            }
        )

        st.plotly_chart(temp_fig, width="stretch")

    with col2:

        humidity_fig = px.line(
            filtered_df,
            x="observation_date",
            y="relative_humidity",
            title="Relative Humidity Trend",
            labels={
                "observation_date": "Date",
                "relative_humidity": "Humidity (%)"
            }
        )

        st.plotly_chart(humidity_fig, width="stretch")


    # --------------------------------------------------
    # DATA AVAILABILITY
    # --------------------------------------------------

    st.divider()

    st.subheader("📡 Data Availability")

    latest_pm25_date = availability["latest_pm25_date"]
    latest_weather_date = availability["latest_weather_date"]

    pm25_freshness = get_freshness_status(latest_pm25_date)
    weather_freshness = get_freshness_status(latest_weather_date)

    col1, col2, col3 = st.columns(3)

    with col1:

        st.metric(
            "Latest PM2.5 Data",
            str(latest_pm25_date)
            if latest_pm25_date else "Unavailable"
        )

        st.caption(
            f"Freshness: {pm25_freshness}"
        )

    with col2:

        st.metric(
            "Latest Weather Data",
            str(latest_weather_date)
            if latest_weather_date else "Unavailable"
        )

        st.caption(
            f"Freshness: {weather_freshness}"
        )

    with col3:

        if forecast is not None:

            st.metric(
                "Latest Valid Forecast",
                str(forecast["target_date"])
            )

            st.caption(
                f"Available | Model: {forecast['model_version']}"
            )

        else:

            st.metric(
                "Latest Valid Forecast",
                "Unavailable"
            )

            st.caption(
                "No current forecast available. "
                "Expired forecasts are hidden."
            )

    st.caption(
        "Freshness is calculated using the calendar-day difference "
        "between the latest available observation and today's date. "
        "It indicates data recency, not whether the source has "
        "finished publishing all observations."
    )


    # --------------------------------------------------
    # DATASET INFORMATION
    # --------------------------------------------------

    st.divider()

    st.subheader("Dataset Information")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Total Records",
        f"{len(filtered_df):,}"
    )

    col2.metric(
        "First Observation",
        str(filtered_df["observation_date"].min())
    )

    col3.metric(
        "Last Observation",
        str(filtered_df["observation_date"].max())
    )


    # --------------------------------------------------
    # INFORMATION
    # --------------------------------------------------

    st.info(
        "AirCast combines historical air-quality observations, "
        "weather information and machine-learning-based "
        "PM2.5 forecasting. Forecasts are stored in PostgreSQL "
        "and displayed separately from actual observations."
    )

except Exception as error:

    st.error("Unable to load dashboard data.")
    st.exception(error)
