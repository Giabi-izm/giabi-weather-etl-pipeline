import pandas as pd
from src.load import count_weather_records, get_latest_weather_record  # pyrefly: ignore [missing-import]


def check_task():
    total_rows = count_weather_records()
    if total_rows == 0:
        raise ValueError("Weather table is empty.")

    print(f"Total rows in weather_data table: {total_rows}")

    latest_row = get_latest_weather_record()
    print(f"Latest weather row: {latest_row}")

    required_columns = [
        "city",
        "country",
        "temperature",
        "humidity",
        "weather_description",
        "extracted_at",
    ]

    missing_cols = [column for column in required_columns if column not in latest_row]
    if missing_cols:
        raise ValueError(f"Missing required columns: {missing_cols}")

    for column in required_columns:
        if pd.isna(latest_row[column]) or str(latest_row[column]).strip() == "":
            raise ValueError(f"Column {column} in the latest row is empty.")

    temp = float(latest_row["temperature"])
    if temp < -50 or temp > 60:
        raise ValueError(f"Invalid temperature: {temp}. Expected range is [-50, 60].")

    humidity = int(latest_row["humidity"])
    if humidity < 0 or humidity > 100:
        raise ValueError(f"Invalid humidity: {humidity}. Expected range is [0, 100].")

    print("Weather database quality checks passed.")
