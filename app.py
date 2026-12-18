
import streamlit as st
import pandas as pd
import requests
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
import calendar

st.set_page_config(
    page_title="Indian Weather Analytics",
    page_icon="🌦️",
    layout="wide"
)

st.title("🌦️ Indian Weather Analysis Dashboard")

st.write(
    "Explore historical and live weather conditions "
    "across major metropolitan cities in India."
)

st.divider()

cities = {
    "Hyderabad": (17.3850, 78.4867),
    "Delhi": (28.6139, 77.2090),
    "Mumbai": (19.0760, 72.8777),
    "Chennai": (13.0827, 80.2707),
    "Kolkata": (22.5726, 88.3639),
    "Bengaluru": (12.9716, 77.5946),
    "Pune": (18.5204, 73.8567),
    "Ahmedabad": (23.0225, 72.5714),
    "Jaipur": (26.9124, 75.7873),
    "Lucknow": (26.8467, 80.9462),
    "Kochi": (9.9312, 76.2673),
    "Bhopal": (23.2599, 77.4126),
    "Chandigarh": (30.7333, 76.7794),
    "Bhubaneswar": (20.2961, 85.8245),
    "Visakhapatnam": (17.6868, 83.2185)
}

selected_city = st.selectbox(
    "Select a Metropolitan City in India",
    list(cities.keys())
)

latitude, longitude = cities[selected_city]

st.success(f"You selected {selected_city}!")

st.divider()


@st.cache_data(ttl=1800)
def get_live_weather(latitude, longitude):

    url = "https://api.open-meteo.com/v1/forecast"

    params = {
        "latitude": latitude,
        "longitude": longitude,
        "current": [
            "temperature_2m",
            "relative_humidity_2m",
            "apparent_temperature",
            "precipitation",
            "wind_speed_10m",
            "weather_code"
        ],
        "timezone": "Asia/Kolkata"
    }

    response = requests.get(url, params=params, timeout=60)
    response.raise_for_status()

    return response.json()


@st.cache_data(ttl=86400)
def get_historical_weather(latitude, longitude):

    url = "https://archive-api.open-meteo.com/v1/archive"

    params = {
        "latitude": latitude,
        "longitude": longitude,
        "start_date": "2025-01-01",
        "end_date": "2025-12-31",
        "daily": [
            "temperature_2m_max",
            "temperature_2m_min",
            "temperature_2m_mean",
            "relative_humidity_2m_mean",
            "precipitation_sum",
            "wind_speed_10m_max",
            "wind_speed_10m_mean"
        ],
        "timezone": "Asia/Kolkata"
    }

    response = requests.get(url, params=params, timeout=60)
    response.raise_for_status()

    weather_data = response.json()

    historical_df = pd.DataFrame(weather_data["daily"])

    historical_df.rename(columns={
        "time": "Date",
        "temperature_2m_max": "Max_Temperature",
        "temperature_2m_min": "Min_Temperature",
        "temperature_2m_mean": "Avg_Temperature",
        "relative_humidity_2m_mean": "Humidity",
        "precipitation_sum": "Rainfall",
        "wind_speed_10m_max": "Max_Wind_Speed",
        "wind_speed_10m_mean": "Avg_Wind_Speed"
    }, inplace=True)

    historical_df["Date"] = pd.to_datetime(
        historical_df["Date"]
    )

    historical_df["Month"] = historical_df["Date"].dt.month
    historical_df["Month_Name"] = (
        historical_df["Date"].dt.month_name()
    )
    historical_df["Day"] = historical_df["Date"].dt.day

    return historical_df


st.header(f"Weather Report: {selected_city}")

try:

    with st.spinner("Fetching weather data..."):

        live_data = get_live_weather(latitude, longitude)

        historical_df = get_historical_weather(
            latitude, longitude
        )

    st.success("Weather data retrieved successfully!")

    current = live_data["current"]

    st.subheader("🌤️ Current Weather Conditions")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Temperature",
        f"{current['temperature_2m']} °C"
    )

    col2.metric(
        "Feels Like",
        f"{current['apparent_temperature']} °C"
    )

    col3.metric(
        "Humidity",
        f"{current['relative_humidity_2m']} %"
    )

    col4, col5 = st.columns(2)

    col4.metric(
        "Wind Speed",
        f"{current['wind_speed_10m']} km/h"
    )

    col5.metric(
        "Precipitation",
        f"{current['precipitation']} mm"
    )

    st.caption(
        f"Last weather update: {current['time']} IST"
    )

    st.divider()

    st.subheader("📊 Historical Weather Analysis - 2025")

    monthly_data = historical_df.groupby("Month").agg({
        "Avg_Temperature": "mean",
        "Max_Temperature": "max",
        "Min_Temperature": "min",
        "Humidity": "mean",
        "Rainfall": "sum",
        "Avg_Wind_Speed": "mean"
    })

    months = [
        calendar.month_abbr[i]
        for i in monthly_data.index
    ]

    st.markdown("### 🌡️ Monthly Average Temperature")

    fig, ax = plt.subplots(figsize=(10, 4))

    ax.plot(
        months,
        monthly_data["Avg_Temperature"],
        marker="o",
        linewidth=2
    )

    ax.set_title("Monthly Average Temperature - 2025")
    ax.set_xlabel("Month")
    ax.set_ylabel("Temperature (°C)")
    ax.grid(True)

    st.pyplot(fig)
    plt.close(fig)

    st.markdown("### 🌡️ Maximum vs Minimum Temperature")

    fig, ax = plt.subplots(figsize=(10, 4))

    ax.plot(
        months,
        monthly_data["Max_Temperature"],
        marker="o",
        label="Maximum Temperature"
    )

    ax.plot(
        months,
        monthly_data["Min_Temperature"],
        marker="s",
        label="Minimum Temperature"
    )

    ax.set_title("Monthly Maximum and Minimum Temperature")
    ax.set_xlabel("Month")
    ax.set_ylabel("Temperature (°C)")
    ax.legend()
    ax.grid(True)

    st.pyplot(fig)
    plt.close(fig)

    st.markdown("### 🌧️ Monthly Rainfall")

    fig, ax = plt.subplots(figsize=(10, 4))

    ax.bar(
        months,
        monthly_data["Rainfall"]
    )

    ax.set_title("Monthly Rainfall - 2025")
    ax.set_xlabel("Month")
    ax.set_ylabel("Rainfall (mm)")
    ax.grid(axis="y")

    st.pyplot(fig)
    plt.close(fig)

    st.markdown("### 💧 Monthly Average Humidity")

    fig, ax = plt.subplots(figsize=(10, 4))

    ax.plot(
        months,
        monthly_data["Humidity"],
        marker="o",
        linewidth=2
    )

    ax.set_title("Monthly Average Humidity - 2025")
    ax.set_xlabel("Month")
    ax.set_ylabel("Humidity (%)")
    ax.grid(True)

    st.pyplot(fig)
    plt.close(fig)

    st.markdown("### 🔍 Temperature vs Humidity")

    fig, ax = plt.subplots(figsize=(10, 4))

    sns.regplot(
        data=historical_df,
        x="Avg_Temperature",
        y="Humidity",
        scatter_kws={"alpha": 0.5},
        ax=ax
    )

    ax.set_title("Relationship Between Temperature and Humidity")
    ax.set_xlabel("Average Temperature (°C)")
    ax.set_ylabel("Humidity (%)")

    st.pyplot(fig)
    plt.close(fig)

    st.markdown("### 💨 Monthly Average Wind Speed")

    fig, ax = plt.subplots(figsize=(10, 4))

    ax.bar(
        months,
        monthly_data["Avg_Wind_Speed"]
    )

    ax.set_title("Monthly Average Wind Speed - 2025")
    ax.set_xlabel("Month")
    ax.set_ylabel("Wind Speed (km/h)")
    ax.grid(axis="y")

    st.pyplot(fig)
    plt.close(fig)

    st.markdown("### 🌡️ Weather Correlation Heatmap")

    weather_columns = [
        "Max_Temperature",
        "Min_Temperature",
        "Avg_Temperature",
        "Humidity",
        "Rainfall",
        "Avg_Wind_Speed"
    ]

    correlation = historical_df[weather_columns].corr()

    fig, ax = plt.subplots(figsize=(9, 6))

    sns.heatmap(
        correlation,
        annot=True,
        cmap="coolwarm",
        fmt=".2f",
        linewidths=0.5,
        ax=ax
    )

    ax.set_title("Weather Variables Correlation")

    st.pyplot(fig)
    plt.close(fig)

    st.markdown("### 📅 Daily Temperature Heatmap")

    temperature_pivot = historical_df.pivot_table(
        index="Month",
        columns="Day",
        values="Avg_Temperature"
    )

    fig, ax = plt.subplots(figsize=(14, 6))

    sns.heatmap(
        temperature_pivot,
        cmap="coolwarm",
        annot=False,
        linewidths=0.2,
        cbar_kws={"label": "Temperature (°C)"},
        ax=ax
    )

    ax.set_yticks(
        np.arange(len(temperature_pivot.index)) + 0.5
    )

    ax.set_yticklabels(
        [
            calendar.month_name[i]
            for i in temperature_pivot.index
        ],
        rotation=0
    )

    ax.set_title("Daily Temperature Heatmap - 2025")
    ax.set_xlabel("Day of Month")
    ax.set_ylabel("Month")

    st.pyplot(fig)
    plt.close(fig)

    st.divider()

    st.subheader("📈 Historical Weather Summary")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Average Temperature",
        f"{historical_df['Avg_Temperature'].mean():.2f} °C"
    )

    col2.metric(
        "Highest Temperature",
        f"{historical_df['Max_Temperature'].max():.2f} °C"
    )

    col3.metric(
        "Total Rainfall",
        f"{historical_df['Rainfall'].sum():.2f} mm"
    )

    hottest_month = monthly_data["Avg_Temperature"].idxmax()
    coldest_month = monthly_data["Avg_Temperature"].idxmin()
    rainiest_month = monthly_data["Rainfall"].idxmax()

    st.write(
        f"**Hottest Month:** {calendar.month_name[hottest_month]}"
    )

    st.write(
        f"**Coldest Month:** {calendar.month_name[coldest_month]}"
    )

    st.write(
        f"**Rainiest Month:** {calendar.month_name[rainiest_month]}"
    )

    st.download_button(
        label="Download Historical Weather CSV",
        data=historical_df.to_csv(index=False),
        file_name=f"{selected_city}_weather_2025.csv",
        mime="text/csv"
    )

except Exception as e:

    st.error(f"Unable to retrieve weather data: {e}")

    st.info(
        "Please check your internet connection and try again."
    )
