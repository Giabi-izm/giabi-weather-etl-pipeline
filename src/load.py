import json
import os
import re
from typing import Any, Mapping

import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine


DEFAULT_DATABASE_URL = "postgresql+psycopg2://airflow:airflow@postgres:5432/airflow"
DEFAULT_TABLE_NAME = "weather_data"
DEFAULT_RAW_TABLE_NAME = "raw_weather"
TABLE_NAME_PATTERN = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")
WEATHER_COLUMNS = [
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


load_dotenv()


def get_database_url() -> str:
    return os.getenv("WEATHER_DATABASE_URL", DEFAULT_DATABASE_URL).strip()


def get_table_name() -> str:
    table_name = os.getenv("WEATHER_TABLE_NAME", DEFAULT_TABLE_NAME).strip()
    validate_table_name(table_name, "WEATHER_TABLE_NAME")

    return table_name


def get_raw_table_name() -> str:
    table_name = os.getenv("RAW_WEATHER_TABLE_NAME", DEFAULT_RAW_TABLE_NAME).strip()
    validate_table_name(table_name, "RAW_WEATHER_TABLE_NAME")

    return table_name


def validate_table_name(table_name: str, env_name: str) -> None:
    if not TABLE_NAME_PATTERN.fullmatch(table_name):
        raise ValueError(
            f"{env_name} must start with a letter or underscore and "
            "contain only letters, numbers, and underscores."
        )


def get_engine() -> Engine:
    return create_engine(get_database_url())


def validate_dataframe(df: pd.DataFrame) -> None:
    if not isinstance(df, pd.DataFrame):
        raise TypeError("Input data must be a pandas DataFrame.")

    if df.empty:
        raise ValueError("DataFrame must not be empty.")


def create_weather_table(engine: Engine | None = None, table_name: str | None = None) -> None:
    target_engine = engine or get_engine()
    target_table = table_name or get_table_name()

    create_table_sql = f"""
    CREATE TABLE IF NOT EXISTS {target_table} (
        id BIGSERIAL PRIMARY KEY,
        city TEXT NOT NULL,
        country TEXT NOT NULL,
        temperature DOUBLE PRECISION NOT NULL,
        feels_like DOUBLE PRECISION NOT NULL,
        humidity INTEGER NOT NULL,
        pressure INTEGER NOT NULL,
        weather_description TEXT NOT NULL,
        wind_speed DOUBLE PRECISION NOT NULL,
        created_at TIMESTAMPTZ NOT NULL,
        extracted_at TIMESTAMPTZ NOT NULL,
        loaded_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
    );
    """

    with target_engine.begin() as connection:
        connection.execute(text(create_table_sql))
        connection.execute(
            text(
                f"""
                DELETE FROM {target_table}
                WHERE id NOT IN (
                    SELECT MAX(id)
                    FROM {target_table}
                    GROUP BY city, country, created_at, weather_description
                );
                """
            )
        )
        connection.execute(
            text(
                f"""
                CREATE UNIQUE INDEX IF NOT EXISTS {target_table}_unique_observation_idx
                ON {target_table} (city, country, created_at, weather_description);
                """
            )
        )


def create_raw_weather_table(
    engine: Engine | None = None,
    table_name: str | None = None,
) -> None:
    target_engine = engine or get_engine()
    target_table = table_name or get_raw_table_name()

    create_table_sql = f"""
    CREATE TABLE IF NOT EXISTS {target_table} (
        id BIGSERIAL PRIMARY KEY,
        city TEXT,
        provider TEXT NOT NULL DEFAULT 'openweathermap',
        payload JSONB NOT NULL,
        extracted_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
    );
    """

    with target_engine.begin() as connection:
        connection.execute(text(create_table_sql))


def load_raw_weather_data(
    data: Mapping[str, Any],
    engine: Engine | None = None,
    table_name: str | None = None,
) -> int:
    if not isinstance(data, Mapping) or not data:
        raise ValueError("Raw weather data must be a non-empty mapping.")

    target_engine = engine or get_engine()
    target_table = table_name or get_raw_table_name()
    city = data.get("name")

    create_raw_weather_table(target_engine, target_table)

    insert_sql = text(
        f"""
        INSERT INTO {target_table} (city, payload)
        VALUES (:city, CAST(:payload AS JSONB))
        """
    )

    with target_engine.begin() as connection:
        connection.execute(
            insert_sql,
            {
                "city": str(city).strip() if city else None,
                "payload": json.dumps(data, ensure_ascii=False),
            },
        )

    return 1


def load_weather_data(
    df: pd.DataFrame,
    engine: Engine | None = None,
    table_name: str | None = None,
) -> int:
    """
    Load transformed weather data into PostgreSQL.

    Returns:
        Number of rows inserted.
    """
    validate_dataframe(df)

    target_engine = engine or get_engine()
    target_table = table_name or get_table_name()

    create_weather_table(target_engine, target_table)

    missing_columns = [column for column in WEATHER_COLUMNS if column not in df.columns]
    if missing_columns:
        raise ValueError(f"DataFrame is missing required columns: {missing_columns}")

    insert_sql = text(
        f"""
        INSERT INTO {target_table} (
            city,
            country,
            temperature,
            feels_like,
            humidity,
            pressure,
            weather_description,
            wind_speed,
            created_at,
            extracted_at
        )
        VALUES (
            :city,
            :country,
            :temperature,
            :feels_like,
            :humidity,
            :pressure,
            :weather_description,
            :wind_speed,
            :created_at,
            :extracted_at
        )
        ON CONFLICT (city, country, created_at, weather_description)
        DO NOTHING;
        """
    )

    inserted_rows = 0
    records = df[WEATHER_COLUMNS].to_dict(orient="records")
    with target_engine.begin() as connection:
        for record in records:
            result = connection.execute(insert_sql, record)
            inserted_rows += result.rowcount or 0

    return inserted_rows


def get_latest_weather_record(
    engine: Engine | None = None,
    table_name: str | None = None,
) -> dict[str, Any]:
    target_engine = engine or get_engine()
    target_table = table_name or get_table_name()

    create_weather_table(target_engine, target_table)

    query = text(f"SELECT * FROM {target_table} ORDER BY extracted_at DESC, id DESC LIMIT 1")
    with target_engine.begin() as connection:
        row = connection.execute(query).mappings().first()

    if row is None:
        raise ValueError(f"No records found in table {target_table}.")

    return dict(row)


def count_weather_records(
    engine: Engine | None = None,
    table_name: str | None = None,
) -> int:
    target_engine = engine or get_engine()
    target_table = table_name or get_table_name()

    create_weather_table(target_engine, target_table)

    query = text(f"SELECT COUNT(*) FROM {target_table}")
    with target_engine.begin() as connection:
        return int(connection.execute(query).scalar_one())
