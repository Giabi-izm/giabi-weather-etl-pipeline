import os
import json
import sys
from typing import Any

import requests
from dotenv import load_dotenv


BASE_URL = "https://api.openweathermap.org/data/2.5/weather"
REQUEST_TIMEOUT = 10
DEFAULT_UNITS = "metric"
DEFAULT_LANG = "vi"


load_dotenv()


def get_required_env(name: str) -> str:
    value = os.getenv(name, "").strip()
    if not value:
        raise ValueError(f"Bien moi truong {name} khong duoc de trong.")

    return value


def extract_weather_data() -> dict[str, Any]:
    """
    Lay du lieu thoi tiet hien tai tu OpenWeatherMap API.

    Returns:
        Dictionary chua du lieu JSON tra ve tu OpenWeatherMap API.
    """
    api_key = get_required_env("OPENWEATHER_API_KEY")
    city = get_required_env("CITY")

    params = {
        "q": city,
        "appid": api_key,
        "units": DEFAULT_UNITS,
        "lang": DEFAULT_LANG,
    }

    try:
        response = requests.get(
            url=BASE_URL,
            params=params,
            timeout=REQUEST_TIMEOUT,
        )
        response.raise_for_status()

        try:
            data = response.json()
        except ValueError as error:
            raise ValueError("OpenWeather API tra ve JSON khong hop le.") from error

        if not isinstance(data, dict):
            raise ValueError("OpenWeather API tra ve du lieu khong hop le.")

        if str(data.get("cod")) != "200":
            message = data.get("message", "Khong xac dinh")
            raise ValueError(f"OpenWeather API tra ve loi: {message}")

        return data

    except requests.exceptions.Timeout as error:
        raise TimeoutError(
            "Yeu cau toi OpenWeather API bi het thoi gian cho."
        ) from error
    except requests.exceptions.ConnectionError as error:
        raise ConnectionError(
            "Khong the ket noi toi OpenWeather API."
        ) from error
    except requests.exceptions.HTTPError as error:
        status_code = error.response.status_code if error.response else "unknown"
        raise RuntimeError(
            f"OpenWeather API tra ve HTTP {status_code}."
        ) from error
    except requests.exceptions.RequestException as error:
        raise RuntimeError(f"Loi khi goi OpenWeather API: {error}") from error


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    data = extract_weather_data()
    print(json.dumps(data, indent=4, ensure_ascii=False))
