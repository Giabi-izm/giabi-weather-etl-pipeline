from src.extract import extract_weather_data
from src.transform import transform_weather_data
from src.load import load_raw_weather_data, load_weather_data


def run_pipeline() -> None:
    raw_data = extract_weather_data()
    raw_rows = load_raw_weather_data(raw_data)
    transformed_data = transform_weather_data(raw_data)
    weather_rows = load_weather_data(transformed_data)

    print(
        "Pipeline thanh cong. "
        f"Da luu {raw_rows} raw row(s) va {weather_rows} weather row(s)."
    )


if __name__ == "__main__":
    run_pipeline()
