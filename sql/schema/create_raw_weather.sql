CREATE TABLE IF NOT EXISTS raw_weather (
    id BIGSERIAL PRIMARY KEY,
    city TEXT,
    provider TEXT NOT NULL DEFAULT 'openweathermap',
    payload JSONB NOT NULL,
    extracted_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
