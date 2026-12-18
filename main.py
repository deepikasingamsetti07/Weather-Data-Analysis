
# WEATHER DATA ANALYSIS AND VISUALIZATION
# Hyderabad - 2025

import requests
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import os
import calendar

# Create folders if they do not exist
os.makedirs("data", exist_ok=True)
os.makedirs("graphs", exist_ok=True)

# Hyderabad location
latitude = 17.3850
longitude = 78.4867

# API URL
url = "https://archive-api.open-meteo.com/v1/archive"

# Weather variables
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

# Download data
response = requests.get(url, params=params, timeout=60)

# Check whether request was successful
response.raise_for_status()

weather_data = response.json()

# Convert downloaded data into DataFrame
df = pd.DataFrame(weather_data["daily"])

# Rename columns
df.rename(columns={
    "time": "Date",
    "temperature_2m_max": "Max_Temperature",
    "temperature_2m_min": "Min_Temperature",
    "temperature_2m_mean": "Avg_Temperature",
    "relative_humidity_2m_mean": "Humidity",
    "precipitation_sum": "Rainfall",
    "wind_speed_10m_max": "Max_Wind_Speed",
    "wind_speed_10m_mean": "Avg_Wind_Speed"
}, inplace=True)

# Save original dataset
df.to_csv("data/hyderabad_weather.csv", index=False)

print("Weather data downloaded successfully!")
print(df.head())
print("\nDataset shape:", df.shape)

# ==========================================
# STEP 4: DATA CLEANING AND PREPROCESSING
# ==========================================

# Convert Date column into datetime format
df["Date"] = pd.to_datetime(df["Date"])

# Check missing values
print("\nMissing Values:")
print(df.isnull().sum())

# Check duplicate records
print("\nDuplicate Records:")
print(df.duplicated().sum())

# Remove duplicate records
df.drop_duplicates(inplace=True)

# Select numerical columns
numeric_columns = df.select_dtypes(include=np.number).columns

# Handle missing numerical values
df[numeric_columns] = df[numeric_columns].interpolate(
    method="linear",
    limit_direction="both"
)

# Remove remaining missing values
df.dropna(inplace=True)

# Extract month and day
df["Month"] = df["Date"].dt.month
df["Month_Name"] = df["Date"].dt.month_name()
df["Day"] = df["Date"].dt.day

# Save cleaned dataset
df.to_csv("data/cleaned_weather.csv", index=False)

print("\nData Cleaning Completed Successfully!")

print("\nCleaned Dataset:")
print(df.head())

print("\nDataset Information:")
print(df.info())

# ==========================================
# STEP 5: STATISTICAL ANALYSIS
# ==========================================

print("\n========== WEATHER STATISTICS ==========")

# Average temperature
print("Average Temperature:",
      round(df["Avg_Temperature"].mean(), 2), "°C")

# Highest temperature
print("Highest Temperature:",
      round(df["Max_Temperature"].max(), 2), "°C")

# Lowest temperature
print("Lowest Temperature:",
      round(df["Min_Temperature"].min(), 2), "°C")

# Average humidity
print("Average Humidity:",
      round(df["Humidity"].mean(), 2), "%")

# Total rainfall
print("Total Rainfall:",
      round(df["Rainfall"].sum(), 2), "mm")

# Average wind speed
print("Average Wind Speed:",
      round(df["Avg_Wind_Speed"].mean(), 2), "km/h")


# Monthly weather analysis
monthly_data = df.groupby("Month").agg({
    "Avg_Temperature": "mean",
    "Max_Temperature": "max",
    "Min_Temperature": "min",
    "Humidity": "mean",
    "Rainfall": "sum",
    "Avg_Wind_Speed": "mean"
})

print("\nMonthly Weather Statistics:")
print(monthly_data.round(2))


# Find hottest, coldest and rainiest months
hottest_month = monthly_data["Avg_Temperature"].idxmax()

coldest_month = monthly_data["Avg_Temperature"].idxmin()

rainiest_month = monthly_data["Rainfall"].idxmax()

print("\nHottest Month:",
      calendar.month_name[hottest_month])

print("Coldest Month:",
      calendar.month_name[coldest_month])

print("Rainiest Month:",
      calendar.month_name[rainiest_month])

# ==========================================
# GRAPH 1: MONTHLY AVERAGE TEMPERATURE
# ==========================================

# Get month names
months = [
    calendar.month_abbr[i]
    for i in monthly_data.index
]

# Create figure
plt.figure(figsize=(10, 5))

# Draw line graph
plt.plot(
    months,
    monthly_data["Avg_Temperature"],
    marker="o",
    linewidth=2
)

# Add title and labels
plt.title("Monthly Average Temperature in Hyderabad")
plt.xlabel("Month")
plt.ylabel("Temperature (°C)")

# Display grid
plt.grid(True)

# Adjust layout
plt.tight_layout()

# Save graph
plt.savefig("graphs/1_average_temperature.png")

# Display graph
plt.show()

plt.close()

# ==========================================
# GRAPH 2: MAXIMUM VS MINIMUM TEMPERATURE
# ==========================================

plt.figure(figsize=(10, 5))

# Maximum temperature line
plt.plot(
    months,
    monthly_data["Max_Temperature"],
    marker="o",
    label="Maximum Temperature"
)

# Minimum temperature line
plt.plot(
    months,
    monthly_data["Min_Temperature"],
    marker="s",
    label="Minimum Temperature"
)

plt.title("Monthly Maximum and Minimum Temperature")
plt.xlabel("Month")
plt.ylabel("Temperature (°C)")

plt.legend()
plt.grid(True)

plt.tight_layout()

plt.savefig("graphs/2_max_min_temperature.png")

plt.show()
plt.close()

# ==========================================
# GRAPH 3: MONTHLY RAINFALL ANALYSIS
# ==========================================

plt.figure(figsize=(10, 5))

# Create bar graph
plt.bar(
    months,
    monthly_data["Rainfall"]
)

# Add title and labels
plt.title("Monthly Rainfall in Hyderabad")
plt.xlabel("Month")
plt.ylabel("Rainfall (mm)")

# Display grid
plt.grid(axis="y")

# Adjust layout
plt.tight_layout()

# Save graph
plt.savefig("graphs/3_monthly_rainfall.png")

# Display graph
plt.show()

plt.close()

# ==========================================
# GRAPH 4: MONTHLY HUMIDITY ANALYSIS
# ==========================================

plt.figure(figsize=(10, 5))

# Create line graph
plt.plot(
    months,
    monthly_data["Humidity"],
    marker="o",
    linewidth=2
)

# Add title and labels
plt.title("Monthly Average Humidity in Hyderabad")
plt.xlabel("Month")
plt.ylabel("Humidity (%)")

# Display grid
plt.grid(True)

# Adjust layout
plt.tight_layout()

# Save graph
plt.savefig("graphs/4_humidity_analysis.png")

# Display graph
plt.show()

plt.close()

# ==========================================
# GRAPH 5: TEMPERATURE VS HUMIDITY
# ==========================================

plt.figure(figsize=(10, 5))

# Create scatter plot with trend line
sns.regplot(
    data=df,
    x="Avg_Temperature",
    y="Humidity",
    scatter_kws={"alpha": 0.5}
)

# Add title and labels
plt.title("Relationship Between Temperature and Humidity")
plt.xlabel("Average Temperature (°C)")
plt.ylabel("Humidity (%)")

# Adjust layout
plt.tight_layout()

# Save graph
plt.savefig("graphs/5_temperature_humidity.png")

# Display graph
plt.show()

plt.close()

# ==========================================
# GRAPH 6: MONTHLY WIND SPEED ANALYSIS
# ==========================================

plt.figure(figsize=(10, 5))

# Create bar graph
plt.bar(
    months,
    monthly_data["Avg_Wind_Speed"]
)

# Add title and labels
plt.title("Monthly Average Wind Speed in Hyderabad")
plt.xlabel("Month")
plt.ylabel("Wind Speed (km/h)")

# Display grid
plt.grid(axis="y")

# Adjust layout
plt.tight_layout()

# Save graph
plt.savefig("graphs/6_wind_speed.png")

# Display graph
plt.show()

plt.close()

# ==========================================
# GRAPH 7: WEATHER CORRELATION HEATMAP
# ==========================================

plt.figure(figsize=(9, 6))

# Select weather columns
weather_columns = [
    "Max_Temperature",
    "Min_Temperature",
    "Avg_Temperature",
    "Humidity",
    "Rainfall",
    "Avg_Wind_Speed"
]

# Calculate correlation
correlation = df[weather_columns].corr()

# Create heatmap
sns.heatmap(
    correlation,
    annot=True,
    cmap="coolwarm",
    fmt=".2f",
    linewidths=0.5
)

# Add title
plt.title("Weather Variables Correlation Heatmap")

plt.tight_layout()

# Save graph
plt.savefig("graphs/7_correlation_heatmap.png")

# Display graph
plt.show()

plt.close()

# ==========================================
# GRAPH 8: DAILY TEMPERATURE HEATMAP
# ==========================================

# Create a table with months as rows and days as columns
temperature_pivot = df.pivot_table(
    index="Month",
    columns="Day",
    values="Avg_Temperature"
)

plt.figure(figsize=(16, 7))

# Create heatmap
sns.heatmap(
    temperature_pivot,
    cmap="coolwarm",
    annot=False,
    linewidths=0.2,
    cbar_kws={"label": "Temperature (°C)"}
)

# Add month names
plt.yticks(
    np.arange(12) + 0.5,
    [calendar.month_name[i] for i in range(1, 13)],
    rotation=0
)

plt.title("Daily Temperature Heatmap in Hyderabad - 2025")
plt.xlabel("Day of the Month")
plt.ylabel("Month")

plt.tight_layout()

# Save graph
plt.savefig("graphs/8_daily_temperature_heatmap.png")

# Display graph
plt.show()

plt.close()
