CREATE TABLE IF NOT EXISTS weather_summary (
    id              BIGSERIAL           PRIMARY KEY,
    city            TEXT                NOT NULL,
    country T       EXT                 NOT NULL,
    avg_temperature DOUBLE PRECISION,
    max_temperature DOUBLE PRECISION,
    min_temperature DOUBLE PRECISION,
    avg_humidity    DOUBLE PRECISION,
    avg_pressure    DOUBLE PRECISION,
    avg_wind_speed  DOUBLE PRECISION,
    total_records   INTEGER,
    summary_date    DATE                NOT NULL,
    created_at      TIMESTAMPTZ         NOT NULL DEFAULT NOW()
);