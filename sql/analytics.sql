-- =============================================================================
-- WEATHER ETL PIPELINE — ANALYTICS QUERIES
-- Tập hợp các truy vấn phân tích dữ liệu thời tiết từ bảng weather_data
-- =============================================================================


-- 1. Thống kê tổng quan
-- Tổng bản ghi, khoảng thời gian thu thập, số thành phố theo dõi
SELECT
    COUNT(*)                                    AS total_records,
    COUNT(DISTINCT city)                        AS total_cities,
    COUNT(DISTINCT country)                     AS total_countries,
    MIN(created_at)                             AS first_observation,
    MAX(created_at)                             AS last_observation,
    MAX(created_at) - MIN(created_at)           AS observation_span
FROM weather_data;


-- 2. Thống kê chi tiết theo thành phố
-- Trung bình / min / max cho nhiệt độ, độ ẩm, áp suất, tốc độ gió
SELECT
    city,
    country,
    COUNT(*)                                    AS total_records,
    ROUND(AVG(temperature)::numeric, 2)         AS avg_temp,
    ROUND(MIN(temperature)::numeric, 2)         AS min_temp,
    ROUND(MAX(temperature)::numeric, 2)         AS max_temp,
    ROUND(AVG(feels_like)::numeric, 2)          AS avg_feels_like,
    ROUND(AVG(humidity)::numeric, 1)            AS avg_humidity,
    MIN(humidity)                               AS min_humidity,
    MAX(humidity)                               AS max_humidity,
    ROUND(AVG(pressure)::numeric, 1)            AS avg_pressure,
    ROUND(AVG(wind_speed)::numeric, 2)          AS avg_wind_speed,
    ROUND(MAX(wind_speed)::numeric, 2)          AS max_wind_speed
FROM weather_data
GROUP BY city, country
ORDER BY total_records DESC;


-- 3. Thống kê theo ngày
-- Trung bình nhiệt độ, độ ẩm, áp suất, tốc độ gió theo từng ngày
SELECT
    DATE(created_at AT TIME ZONE 'Asia/Ho_Chi_Minh')    AS observation_date,
    city,
    COUNT(*)                                             AS records_per_day,
    ROUND(AVG(temperature)::numeric, 2)                  AS avg_temp,
    ROUND(MIN(temperature)::numeric, 2)                  AS min_temp,
    ROUND(MAX(temperature)::numeric, 2)                  AS max_temp,
    ROUND(AVG(humidity)::numeric, 1)                     AS avg_humidity,
    ROUND(AVG(pressure)::numeric, 1)                     AS avg_pressure,
    ROUND(AVG(wind_speed)::numeric, 2)                   AS avg_wind_speed
FROM weather_data
GROUP BY observation_date, city
ORDER BY observation_date DESC, city;


-- 4. Top 5 lần nóng nhất được ghi nhận
SELECT
    city,
    country,
    temperature,
    feels_like,
    humidity,
    weather_description,
    created_at AT TIME ZONE 'Asia/Ho_Chi_Minh'  AS local_time
FROM weather_data
ORDER BY temperature DESC
LIMIT 5;


-- 5. Top 5 lần lạnh nhất được ghi nhận
SELECT
    city,
    country,
    temperature,
    feels_like,
    humidity,
    weather_description,
    created_at AT TIME ZONE 'Asia/Ho_Chi_Minh'  AS local_time
FROM weather_data
ORDER BY temperature ASC
LIMIT 5;


-- 6. Phân bố mô tả thời tiết
-- Đếm số lần xuất hiện từng loại mô tả thời tiết
SELECT
    weather_description,
    COUNT(*)                                                AS occurrences,
    ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER(), 2)      AS percentage
FROM weather_data
GROUP BY weather_description
ORDER BY occurrences DESC;


-- 7. Biến động nhiệt độ trong ngày
-- Chênh lệch giữa nhiệt độ cao nhất và thấp nhất theo từng ngày
SELECT
    DATE(created_at AT TIME ZONE 'Asia/Ho_Chi_Minh')    AS observation_date,
    city,
    ROUND(MIN(temperature)::numeric, 2)                  AS min_temp,
    ROUND(MAX(temperature)::numeric, 2)                  AS max_temp,
    ROUND((MAX(temperature) - MIN(temperature))::numeric, 2) AS temp_range,
    COUNT(*)                                             AS measurements
FROM weather_data
GROUP BY observation_date, city
HAVING COUNT(*) >= 2
ORDER BY temp_range DESC;


-- 8. Tương quan nhiệt độ — độ ẩm theo giờ
-- So sánh trung bình nhiệt độ và độ ẩm theo khung giờ trong ngày
SELECT
    EXTRACT(HOUR FROM created_at AT TIME ZONE 'Asia/Ho_Chi_Minh')   AS hour_of_day,
    ROUND(AVG(temperature)::numeric, 2)                              AS avg_temp,
    ROUND(AVG(feels_like)::numeric, 2)                               AS avg_feels_like,
    ROUND(AVG(humidity)::numeric, 1)                                 AS avg_humidity,
    ROUND(AVG(wind_speed)::numeric, 2)                               AS avg_wind_speed,
    COUNT(*)                                                         AS total_observations
FROM weather_data
GROUP BY hour_of_day
ORDER BY hour_of_day;


-- 9. Cảnh báo thời tiết cực đoan
-- Phát hiện các bản ghi có nhiệt độ quá cao (>40°C) hoặc gió mạnh (>13.9 m/s)
SELECT
    city,
    country,
    temperature,
    feels_like,
    humidity,
    wind_speed,
    weather_description,
    created_at AT TIME ZONE 'Asia/Ho_Chi_Minh'  AS local_time,
    CASE
        WHEN temperature > 40 AND wind_speed > 13.9
            THEN 'Nhiệt độ cực cao + Gió rất mạnh'
        WHEN temperature > 40
            THEN 'Nhiệt độ cực cao (>40°C)'
        WHEN wind_speed > 13.9
            THEN 'Gió rất mạnh (>13.9 m/s)'
    END AS alert_type
FROM weather_data
WHERE temperature > 40
   OR wind_speed > 13.9
ORDER BY created_at DESC;


-- 10. Dữ liệu gần nhất cho mỗi thành phố
-- Lấy bản ghi mới nhất (theo created_at) cho mỗi thành phố
SELECT DISTINCT ON (city)
    city,
    country,
    temperature,
    feels_like,
    humidity,
    pressure,
    weather_description,
    wind_speed,
    created_at AT TIME ZONE 'Asia/Ho_Chi_Minh'  AS local_time,
    extracted_at
FROM weather_data
ORDER BY city, created_at DESC;


-- 11. Tạo / cập nhật bảng tổng hợp hàng ngày (weather_summary)
-- Chạy query này để nạp dữ liệu tổng hợp vào bảng weather_summary
INSERT INTO weather_summary (
    city, country,
    avg_temperature, max_temperature, min_temperature,
    avg_humidity, avg_pressure, avg_wind_speed,
    total_records, summary_date
)
SELECT
    city,
    country,
    ROUND(AVG(temperature)::numeric, 2),
    ROUND(MAX(temperature)::numeric, 2),
    ROUND(MIN(temperature)::numeric, 2),
    ROUND(AVG(humidity)::numeric, 1),
    ROUND(AVG(pressure)::numeric, 1),
    ROUND(AVG(wind_speed)::numeric, 2),
    COUNT(*),
    DATE(created_at AT TIME ZONE 'Asia/Ho_Chi_Minh')
FROM weather_data
GROUP BY
    city,
    country,
    DATE(created_at AT TIME ZONE 'Asia/Ho_Chi_Minh')
ON CONFLICT DO NOTHING;
