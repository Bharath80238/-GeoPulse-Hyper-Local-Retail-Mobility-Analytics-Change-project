
from pathlib import Path

import numpy as np
import pandas as pd


# --------------------------------------------------
# 1. PROJECT PATHS
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent

GPS_FILE = PROJECT_ROOT / "data" / "cleaned_gps_pings.csv"
SENSOR_FILE = PROJECT_ROOT / "data" / "cleaned_sensor_locations.csv"

OUTPUT_DIR = PROJECT_ROOT / "reports" / "week3_sensor_area_movement"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

EARTH_RADIUS_METERS = 6_371_000

THRESHOLDS = [100, 250, 500]


# --------------------------------------------------
# 2. LOAD DATA
# --------------------------------------------------

print("\nLoading GPS and sensor datasets...")

if not GPS_FILE.exists():
    raise FileNotFoundError(f"GPS file not found: {GPS_FILE}")

if not SENSOR_FILE.exists():
    raise FileNotFoundError(f"Sensor file not found: {SENSOR_FILE}")

gps = pd.read_csv(GPS_FILE)
sensors = pd.read_csv(SENSOR_FILE)

print(f"GPS records loaded: {len(gps)}")
print(f"Sensor records loaded: {len(sensors)}")


# --------------------------------------------------
# 3. VALIDATE COORDINATES
# --------------------------------------------------

required_gps = ["DeviceID", "Latitude", "Longitude", "Timestamp"]
required_sensors = [
    "sensor_id",
    "latitude",
    "longitude",
    "sensor_description"
]

for column in required_gps:
    if column not in gps.columns:
        raise ValueError(f"Missing GPS column: {column}")

for column in required_sensors:
    if column not in sensors.columns:
        raise ValueError(f"Missing sensor column: {column}")

gps["Latitude"] = pd.to_numeric(gps["Latitude"], errors="coerce")
gps["Longitude"] = pd.to_numeric(gps["Longitude"], errors="coerce")

sensors["latitude"] = pd.to_numeric(
    sensors["latitude"], errors="coerce"
)
sensors["longitude"] = pd.to_numeric(
    sensors["longitude"], errors="coerce"
)

gps = gps.dropna(
    subset=["DeviceID", "Latitude", "Longitude"]
).copy()

sensors = sensors.dropna(
    subset=["sensor_id", "latitude", "longitude"]
).copy()

gps = gps[
    gps["Latitude"].between(-90, 90)
    & gps["Longitude"].between(-180, 180)
].copy()

sensors = sensors[
    sensors["latitude"].between(-90, 90)
    & sensors["longitude"].between(-180, 180)
].copy()

if gps.empty or sensors.empty:
    raise ValueError("No valid GPS or sensor coordinates available.")

gps = gps.reset_index(drop=True)
sensors = sensors.reset_index(drop=True)

print(f"Valid GPS records: {len(gps)}")
print(f"Valid sensor locations: {len(sensors)}")


# --------------------------------------------------
# 4. FIND NEAREST SENSOR USING HAVERSINE DISTANCE
# --------------------------------------------------

print("\nCalculating nearest sensor for each GPS point...")

gps_lat = np.radians(gps["Latitude"].to_numpy())
gps_lon = np.radians(gps["Longitude"].to_numpy())

sensor_lat = np.radians(sensors["latitude"].to_numpy())
sensor_lon = np.radians(sensors["longitude"].to_numpy())

nearest_sensor_indices = []
nearest_distances = []

# Process in chunks to control memory usage.
chunk_size = 5000

for start in range(0, len(gps), chunk_size):

    end = min(start + chunk_size, len(gps))

    lat1 = gps_lat[start:end, None]
    lon1 = gps_lon[start:end, None]

    lat2 = sensor_lat[None, :]
    lon2 = sensor_lon[None, :]

    delta_lat = lat2 - lat1
    delta_lon = lon2 - lon1

    a = (
        np.sin(delta_lat / 2) ** 2
        + np.cos(lat1)
        * np.cos(lat2)
        * np.sin(delta_lon / 2) ** 2
    )

    a = np.clip(a, 0, 1)

    distances = (
        2
        * EARTH_RADIUS_METERS
        * np.arcsin(np.sqrt(a))
    )

    nearest_indices = np.argmin(distances, axis=1)

    minimum_distances = distances[
        np.arange(len(nearest_indices)),
        nearest_indices
    ]

    nearest_sensor_indices.extend(nearest_indices.tolist())
    nearest_distances.extend(minimum_distances.tolist())

    print(f"Processed GPS records: {end}/{len(gps)}")


# --------------------------------------------------
# 5. CREATE GPS-TO-SENSOR ASSIGNMENTS
# --------------------------------------------------

gps["Nearest_Sensor_ID"] = (
    sensors.iloc[nearest_sensor_indices]["sensor_id"]
    .to_numpy()
)

gps["Nearest_Sensor_Description"] = (
    sensors.iloc[nearest_sensor_indices]["sensor_description"]
    .to_numpy()
)

gps["Nearest_Sensor_Distance_Meters"] = nearest_distances

for threshold in THRESHOLDS:
    gps[f"Within_{threshold}m"] = (
        gps["Nearest_Sensor_Distance_Meters"] <= threshold
    )


gps["Timestamp_UTC"] = pd.to_datetime(
    gps["Timestamp"],
    format="%d-%m-%Y %H:%M:%S %z",
    errors="coerce",
    utc=True
)


gps["Timestamp_Melbourne"] = (
    gps["Timestamp_UTC"].dt.tz_convert("Australia/Melbourne")
)

gps["Hour_Melbourne"] = (
    gps["Timestamp_Melbourne"].dt.floor("h")
)

gps.to_csv(
    OUTPUT_DIR / "gps_nearest_sensor_assignments.csv",
    index=False
)


# --------------------------------------------------
# 6. SENSOR-WISE MOVEMENT SUMMARY
# --------------------------------------------------

sensor_summary = (
    gps.groupby("Nearest_Sensor_ID")
    .agg(
        Total_GPS_Pings=("DeviceID", "size"),
        Unique_Devices=("DeviceID", "nunique"),
        Average_Distance_Meters=(
            "Nearest_Sensor_Distance_Meters", "mean"
        ),
        Minimum_Distance_Meters=(
            "Nearest_Sensor_Distance_Meters", "min"
        ),
        Maximum_Distance_Meters=(
            "Nearest_Sensor_Distance_Meters", "max"
        )
    )
    .reset_index()
)

for threshold in THRESHOLDS:
    counts = (
        gps[gps[f"Within_{threshold}m"]]
        .groupby("Nearest_Sensor_ID")
        .size()
        .rename(f"GPS_Pings_Within_{threshold}m")
    )

    sensor_summary = sensor_summary.merge(
        counts,
        on="Nearest_Sensor_ID",
        how="left"
    )

    sensor_summary[f"GPS_Pings_Within_{threshold}m"] = (
        sensor_summary[f"GPS_Pings_Within_{threshold}m"]
        .fillna(0)
        .astype(int)
    )

sensor_summary = sensors[
    ["sensor_id", "sensor_description", "location"]
].merge(
    sensor_summary,
    left_on="sensor_id",
    right_on="Nearest_Sensor_ID",
    how="left"
)

count_columns = [
    "Total_GPS_Pings",
    "Unique_Devices",
    "GPS_Pings_Within_100m",
    "GPS_Pings_Within_250m",
    "GPS_Pings_Within_500m"
]

for column in count_columns:
    sensor_summary[column] = (
        sensor_summary[column].fillna(0).astype(int)
    )

sensor_summary = sensor_summary.drop(
    columns=["Nearest_Sensor_ID"]
)

sensor_summary.to_csv(
    OUTPUT_DIR / "sensor_area_movement_summary.csv",
    index=False
)


# --------------------------------------------------
# 7. DEVICE-WISE PROXIMITY SUMMARY
# --------------------------------------------------

nearby_gps = gps[gps["Within_250m"]].copy()

device_summary = (
    nearby_gps.groupby(
        ["DeviceID", "Nearest_Sensor_ID", "Nearest_Sensor_Description"]
    )
    .agg(
        GPS_Ping_Count=("Timestamp", "size"),
        Average_Distance_Meters=(
            "Nearest_Sensor_Distance_Meters", "mean"
        ),
        First_Observed=("Timestamp_UTC", "min"),
        Last_Observed=("Timestamp_UTC", "max")
    )
    .reset_index()
)

device_summary.to_csv(
    OUTPUT_DIR / "device_sensor_proximity_summary.csv",
    index=False
)



# --------------------------------------------------
# 8. HOURLY PROXIMITY SUMMARY
# --------------------------------------------------

hourly_gps = nearby_gps.dropna(
    subset=["Hour_Melbourne"]
).copy()

hourly_summary = (
    hourly_gps.groupby("Hour_Melbourne")
    .agg(
        GPS_Ping_Count=("DeviceID", "size"),
        Unique_Devices=("DeviceID", "nunique"),
        Sensors_Observed=("Nearest_Sensor_ID", "nunique")
    )
    .reset_index()
    .sort_values("Hour_Melbourne")
)
hourly_summary.to_csv(
    OUTPUT_DIR / "hourly_sensor_area_proximity.csv",
    index=False
)

# --------------------------------------------------
# 9. PROXIMITY THRESHOLD COMPARISON
# --------------------------------------------------

threshold_results = []

for threshold in THRESHOLDS:

    matched = gps[
        gps[f"Within_{threshold}m"]
    ]

    count = len(matched)

    threshold_results.append({
        "Threshold_Meters": threshold,
        "GPS_Ping_Count": count,
        "Unique_Devices": matched["DeviceID"].nunique(),
        "Percentage_of_Valid_GPS_Pings": (
            count / len(gps) * 100
        )
    })

threshold_summary = pd.DataFrame(threshold_results)

threshold_summary.to_csv(
    OUTPUT_DIR / "proximity_threshold_comparison.csv",
    index=False
)


# --------------------------------------------------
# 10. OVERALL ANALYSIS SUMMARY
# --------------------------------------------------

summary = pd.DataFrame([
    {"Metric": "Valid GPS Records", "Value": len(gps)},
    {"Metric": "Valid Sensor Locations", "Value": len(sensors)},
    {"Metric": "Unique GPS Devices", "Value": gps["DeviceID"].nunique()},
    {
        "Metric": "Average Nearest Sensor Distance (Meters)",
        "Value": gps["Nearest_Sensor_Distance_Meters"].mean()
    },
    {
        "Metric": "Median Nearest Sensor Distance (Meters)",
        "Value": gps["Nearest_Sensor_Distance_Meters"].median()
    },
    {
        "Metric": "GPS Pings Within 100m",
        "Value": int(gps["Within_100m"].sum())
    },
    {
        "Metric": "GPS Pings Within 250m",
        "Value": int(gps["Within_250m"].sum())
    },
    {
        "Metric": "GPS Pings Within 500m",
        "Value": int(gps["Within_500m"].sum())
    },
    {
        "Metric": "Unique Devices Within 250m",
        "Value": nearby_gps["DeviceID"].nunique()
    }
])

summary.to_csv(
    OUTPUT_DIR / "sensor_area_movement_analysis_summary.csv",
    index=False
)


# --------------------------------------------------
# 11. COMPLETION MESSAGE
# --------------------------------------------------

print("\n========================================")
print("SENSOR-AREA MOVEMENT ANALYSIS COMPLETED")
print("========================================")

print(f"Valid GPS records: {len(gps)}")
print(f"Valid sensors: {len(sensors)}")

print("\nProximity comparison:")
print(threshold_summary.to_string(index=False))

print("\nOutput folder:")
print(OUTPUT_DIR)

print("\nGenerated files:")
for file in sorted(OUTPUT_DIR.glob("*.csv")):
    print("-", file.name)
