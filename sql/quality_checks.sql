 -- 1. Check row count
  SELECT
      'weather_data_row_count' AS check_name,
      COUNT(*) AS result
  FROM weather_data;

  -- 2. Check null values in required columns
  SELECT
      'required_columns_null_count' AS check_name,
      COUNT(*) AS result
  FROM weather_data
  WHERE city IS NULL
     OR country IS NULL
     OR temperature IS NULL
     OR feels_like IS NULL
     OR humidity IS NULL
     OR pressure IS NULL
     OR weather_description IS NULL
     OR wind_speed IS NULL
     OR created_at IS NULL
     OR extracted_at IS NULL;

  -- 3. Check invalid temperature range
  SELECT
      'invalid_temperature_count' AS check_name,
      COUNT(*) AS result
  FROM weather_data
  WHERE temperature < -50
     OR temperature > 60;

  -- 4. Check invalid humidity range
  SELECT
      'invalid_humidity_count' AS check_name,
      COUNT(*) AS result
  FROM weather_data
  WHERE humidity < 0
     OR humidity > 100;

  -- 5. Check invalid pressure range
  SELECT
      'invalid_pressure_count' AS check_name,
      COUNT(*) AS result
  FROM weather_data
  WHERE pressure < 800
     OR pressure > 1200;

  -- 6. Check invalid wind speed
  SELECT
      'invalid_wind_speed_count' AS check_name,
      COUNT(*) AS result
  FROM weather_data
  WHERE wind_speed < 0;

  -- 7. Check duplicate records
  SELECT
      'duplicate_weather_records' AS check_name,
      COUNT(*) AS result
  FROM (
      SELECT
          city,
          country,
          temperature,
          humidity,
          pressure,
          weather_description,
          created_at,
          COUNT(*) AS duplicate_count
      FROM weather_data
      GROUP BY
          city,
          country,
          temperature,
          humidity,
          pressure,
          weather_description,
          created_at
      HAVING COUNT(*) > 1
  ) duplicates;

  -- 8. Check raw_weather row count
  SELECT
      'raw_weather_row_count' AS check_name,
      COUNT(*) AS result
  FROM raw_weather;

  -- 9. Check invalid raw JSON payload
  SELECT
      'raw_weather_missing_required_keys' AS check_name,
      COUNT(*) AS result
  FROM raw_weather
  WHERE payload ? 'main' = false
     OR payload ? 'weather' = false
     OR payload ? 'wind' = false
     OR payload ? 'sys' = false
     OR payload ? 'name' = false
     OR payload ? 'dt' = false;