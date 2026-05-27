CREATE TABLE IF NOT EXISTS weather_data (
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
    loaded_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT weather_data_unique_observation UNIQUE (
        city,
        country,
        created_at,
        weather_description
    )
);
