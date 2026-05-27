from datetime import datetime, timezone
from typing import Any, Mapping, Sequence

import pandas as pd


REQUIRED_TOP_LEVEL_KEYS = ("name", "sys", "main", "weather", "wind", "dt")
REQUIRED_SYS_KEYS = ("country",)
REQUIRED_MAIN_KEYS = ("temp", "feels_like", "humidity", "pressure")
REQUIRED_WIND_KEYS = ("speed",)
REQUIRED_WEATHER_KEYS = ("description",)

OUTPUT_COLUMNS = [
    "city",
    "country",
    "temperature",
    "feels_like",
    "humidity",
    "pressure",
    "weather_description",
    "wind_speed",
    "created_at",
    "extracted_at",
]


def validate_required_keys(
    data: Mapping[str, Any],
    required_keys: Sequence[str],
    parent_name: str,
) -> None:
    for key in required_keys:
        if key not in data:
            raise KeyError(f"Du lieu thieu key bat buoc: {parent_name}.{key}")


def validate_mapping(value: Any, field_name: str) -> Mapping[str, Any]:
    if not isinstance(value, Mapping):
        raise TypeError(f"{field_name} phai la object/dict.")

    return value


def validate_weather_data(data: Mapping[str, Any]) -> None:
    if not isinstance(data, Mapping) or not data:
        raise ValueError("Du lieu thoi tiet khong duoc de trong.")

    validate_required_keys(data, REQUIRED_TOP_LEVEL_KEYS, "data")

    sys_data = validate_mapping(data["sys"], "data.sys")
    main_data = validate_mapping(data["main"], "data.main")
    wind_data = validate_mapping(data["wind"], "data.wind")

    validate_required_keys(sys_data, REQUIRED_SYS_KEYS, "data.sys")
    validate_required_keys(main_data, REQUIRED_MAIN_KEYS, "data.main")
    validate_required_keys(wind_data, REQUIRED_WIND_KEYS, "data.wind")

    weather_items = data["weather"]
    if not isinstance(weather_items, list):
        raise TypeError("data.weather phai la list.")

    if not weather_items:
        raise ValueError("data.weather khong duoc de trong.")

    first_weather = validate_mapping(weather_items[0], "data.weather[0]")
    validate_required_keys(first_weather, REQUIRED_WEATHER_KEYS, "data.weather[0]")


def to_float(value: Any, field_name: str) -> float:
    try:
        return float(value)
    except (TypeError, ValueError) as error:
        raise ValueError(f"{field_name} phai la so hop le.") from error


def to_int(value: Any, field_name: str) -> int:
    try:
        return int(value)
    except (TypeError, ValueError) as error:
        raise ValueError(f"{field_name} phai la so nguyen hop le.") from error


def transform_weather_data(data: Mapping[str, Any]) -> pd.DataFrame:
    """
    Chuyen du lieu JSON tu OpenWeatherMap API thanh pandas DataFrame sach.

    Args:
        data: Du lieu tho tra ve tu OpenWeatherMap API.

    Returns:
        DataFrame gom mot dong du lieu thoi tiet da duoc chuan hoa.
    """
    validate_weather_data(data)

    sys_data = data["sys"]
    main_data = data["main"]
    wind_data = data["wind"]
    weather_data_item = data["weather"][0]

    weather_data = {
        "city": str(data["name"]).strip(),
        "country": str(sys_data["country"]).strip(),
        "temperature": to_float(main_data["temp"], "data.main.temp"),
        "feels_like": to_float(main_data["feels_like"], "data.main.feels_like"),
        "humidity": to_int(main_data["humidity"], "data.main.humidity"),
        "pressure": to_int(main_data["pressure"], "data.main.pressure"),
        "weather_description": str(weather_data_item["description"]).strip(),
        "wind_speed": to_float(wind_data["speed"], "data.wind.speed"),
        "created_at": datetime.fromtimestamp(
            to_int(data["dt"], "data.dt"),
            tz=timezone.utc,
        ),
        "extracted_at": datetime.now(timezone.utc),
    }

    return pd.DataFrame([weather_data], columns=OUTPUT_COLUMNS)
