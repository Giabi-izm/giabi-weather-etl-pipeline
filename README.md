# 🌦️ Weather ETL Pipeline

Pipeline ETL tự động thu thập dữ liệu thời tiết từ **OpenWeatherMap API**, xử lý và lưu vào **PostgreSQL**, được điều phối bởi **Apache Airflow** và hiển thị trên **Streamlit Dashboard**.

---

## 📐 Kiến trúc hệ thống

```
OpenWeatherMap API
        │
        ▼
  ┌───────────┐     ┌────────────────┐     ┌──────────────┐     ┌──────────────┐
  │  Extract   │────▶│   Transform    │────▶│     Load     │────▶│  PostgreSQL  │
  │ (API call) │     │ (Pandas clean) │     │ (SQL insert) │     │   Database   │
  └───────────┘     └────────────────┘     └──────────────┘     └──────┬───────┘
        │                                                              │
        ▼                                                              ▼
  ┌───────────┐                                                 ┌──────────────┐
  │  Raw Load │─────────────────────────────────────────────────▶│  Streamlit   │
  │  (JSONB)  │                                                 │  Dashboard   │
  └───────────┘                                                 └──────────────┘

        ◄──────── Orchestrated by Apache Airflow ────────►
```

---

## 🗂️ Cấu trúc thư mục

```
weather-etl-pipeline/
├── app/
│   └── streamlit_app.py        # Dashboard Streamlit (đọc từ PostgreSQL)
├── config/
│   └── airflow.cfg             # Cấu hình Airflow
├── dags/
│   ├── weather_dag.py          # DAG chính — định nghĩa pipeline
│   ├── extract_task.py         # Task: gọi API lấy dữ liệu thô
│   ├── transform_task.py       # Task: transform JSON → DataFrame
│   ├── load_task.py            # Task: load dữ liệu đã transform vào DB
│   ├── raw_load_task.py        # Task: lưu JSON thô vào bảng raw_weather
│   └── check_task.py           # Task: kiểm tra chất lượng dữ liệu
├── data/
│   ├── raw_weather_sample.json # Mẫu JSON từ API
│   └── weather_data.csv        # Mẫu dữ liệu CSV
├── docs/
│   └── report.md               # Báo cáo project có ảnh minh hoạ
├── sql/
│   ├── analytics.sql           # Các query phân tích dữ liệu
│   ├── quality_checks.sql      # Các query kiểm tra chất lượng
│   └── schema/
│       ├── create_weather_data.sql
│       ├── create_raw_weather.sql
│       └── create_weather_sumary.sql
├── src/
│   ├── __init__.py
│   ├── extract.py              # Module extract: gọi OpenWeatherMap API
│   ├── transform.py            # Module transform: chuẩn hoá dữ liệu
│   ├── load.py                 # Module load: ghi dữ liệu vào PostgreSQL
│   └── main.py                 # Chạy pipeline standalone (không qua Airflow)
├── .env                        # Biến môi trường (API key, DB URL, ...)
├── .gitignore
├── docker-compose.yaml         # Docker Compose cho Airflow + PostgreSQL
├── requirements.txt            # Thư viện Python
└── README.md
```

---

## 🛠️ Tech Stack

| Thành phần          | Công nghệ                        |
|---------------------|-----------------------------------|
| **Orchestration**   | Apache Airflow 3.2.1              |
| **Database**        | PostgreSQL 16                     |
| **Language**        | Python 3.10+                      |
| **Data Processing** | Pandas                            |
| **API**             | OpenWeatherMap Current Weather    |
| **Dashboard**       | Streamlit + Plotly                 |
| **Infrastructure**  | Docker & Docker Compose            |
| **Message Broker**  | Redis 7.2 (Celery backend)        |

---

## ⚙️ Yêu cầu hệ thống

- **Docker** ≥ 24.0 và **Docker Compose** ≥ 2.20
- **Python** ≥ 3.10 (cho chạy Streamlit dashboard local)
- Tài khoản **OpenWeatherMap** (lấy API key miễn phí tại [openweathermap.org](https://openweathermap.org/api))
- RAM ≥ 4 GB (yêu cầu của Airflow)

---

## 🚀 Hướng dẫn cài đặt & chạy

### 1. Clone repository

```bash
git clone https://github.com/<your-username>/weather-etl-pipeline.git
cd weather-etl-pipeline
```

### 2. Tạo file `.env`

Tạo file `.env` ở thư mục gốc với nội dung:

```env
OPENWEATHER_API_KEY=<your_api_key>
CITY=Ho Chi Minh
AIRFLOW_UID=50000
WEATHER_DATABASE_URL=postgresql+psycopg2://airflow:airflow@postgres:5432/airflow
WEATHER_TABLE_NAME=weather_data
_PIP_ADDITIONAL_REQUIREMENTS=requests pandas python-dotenv psycopg2-binary
```

> **Lưu ý:** Thay `<your_api_key>` bằng API key từ OpenWeatherMap.

### 3. Khởi chạy Airflow + PostgreSQL

```bash
docker compose up -d
```

Đợi khoảng 1-2 phút để các service khởi tạo xong. Kiểm tra trạng thái:

```bash
docker compose ps
```

### 4. Truy cập Airflow UI

Mở trình duyệt và truy cập:

```
http://localhost:8080
```

Đăng nhập với:
- **Username:** `airflow`
- **Password:** `airflow`

### 5. Bật DAG

1. Trong Airflow UI, tìm DAG **`weather_etl_pipeline`**
2. Bật toggle để kích hoạt DAG
3. DAG sẽ chạy tự động theo lịch `@daily`, hoặc nhấn **Trigger DAG** để chạy ngay

### 6. Chạy Streamlit Dashboard

Cài thư viện Python (nên dùng virtual environment):

```bash
python -m venv .venv

# Windows
.venv\Scripts\activate

# Linux/macOS
source .venv/bin/activate

pip install -r requirements.txt
```

Chạy dashboard:

```bash
streamlit run app/streamlit_app.py
```

Dashboard sẽ mở tại `http://localhost:8501`.

---

## 🗄️ Database Schema

### Bảng `weather_data` — Dữ liệu thời tiết đã transform

| Cột                   | Kiểu dữ liệu       | Mô tả                            |
|------------------------|----------------------|-----------------------------------|
| `id`                  | BIGSERIAL (PK)       | ID tự tăng                        |
| `city`                | TEXT                 | Tên thành phố                     |
| `country`             | TEXT                 | Mã quốc gia                       |
| `temperature`         | DOUBLE PRECISION     | Nhiệt độ (°C)                     |
| `feels_like`          | DOUBLE PRECISION     | Nhiệt độ cảm nhận (°C)            |
| `humidity`            | INTEGER              | Độ ẩm (%)                         |
| `pressure`            | INTEGER              | Áp suất (hPa)                     |
| `weather_description` | TEXT                 | Mô tả thời tiết                   |
| `wind_speed`          | DOUBLE PRECISION     | Tốc độ gió (m/s)                  |
| `created_at`          | TIMESTAMPTZ          | Thời điểm quan sát (từ API)       |
| `extracted_at`        | TIMESTAMPTZ          | Thời điểm extract dữ liệu        |
| `loaded_at`           | TIMESTAMPTZ          | Thời điểm load vào DB             |

**Unique constraint:** `(city, country, created_at, weather_description)`

### Bảng `raw_weather` — Dữ liệu JSON thô

| Cột            | Kiểu dữ liệu   | Mô tả                           |
|----------------|------------------|----------------------------------|
| `id`          | BIGSERIAL (PK)   | ID tự tăng                       |
| `city`        | TEXT             | Tên thành phố                    |
| `provider`    | TEXT             | Nguồn dữ liệu (mặc định: openweathermap) |
| `payload`     | JSONB            | Toàn bộ JSON response từ API     |
| `extracted_at`| TIMESTAMPTZ      | Thời điểm extract                |

---

## 🔄 Airflow DAG Flow

```
extract ──┬──▶ raw_load (lưu JSON thô)
          │
          └──▶ transform ──▶ load ──▶ check_output
```

| Task            | Mô tả                                              |
|-----------------|------------------------------------------------------|
| `extract`       | Gọi OpenWeatherMap API, trả về JSON                 |
| `raw_load`      | Lưu JSON thô vào bảng `raw_weather`                 |
| `transform`     | Chuẩn hoá JSON → DataFrame (nhiệt độ, độ ẩm, ...)   |
| `load`          | Ghi DataFrame vào bảng `weather_data`                |
| `check_output`  | Kiểm tra chất lượng: null, range, duplicate          |

---

## 📊 Streamlit Dashboard

Dashboard cung cấp:

- **KPI Metrics**: Nhiệt độ, cảm giác nhiệt, độ ẩm, áp suất, tốc độ gió (so sánh với lần đo trước)
- **Biểu đồ nhiệt độ**: Line chart nhiệt độ & cảm giác nhiệt theo thời gian
- **Biểu đồ độ ẩm & áp suất**: Area chart + scatter plot tương quan
- **Biểu đồ tốc độ gió**: Bar chart + gauge tốc độ gió hiện tại
- **Bảng dữ liệu thô**: Xem & export CSV
- **Pipeline Controls**: Chạy ETL trực tiếp từ dashboard, auto-refresh

---

## 📈 SQL Analytics

File `sql/analytics.sql` chứa 11 query phân tích:

1. Thống kê tổng quan (tổng bản ghi, khoảng thời gian)
2. Thống kê chi tiết theo thành phố
3. Thống kê theo ngày
4. Top 5 lần nóng nhất
5. Top 5 lần lạnh nhất
6. Phân bố mô tả thời tiết
7. Biến động nhiệt độ trong ngày
8. Tương quan nhiệt độ — độ ẩm theo giờ
9. Cảnh báo thời tiết cực đoan
10. Dữ liệu gần nhất cho mỗi thành phố
11. Tạo bảng tổng hợp hàng ngày (`weather_summary`)

---

## 🧪 Quality Checks

File `sql/quality_checks.sql` kiểm tra:

- Row count (bảng `weather_data` và `raw_weather`)
- Null values trong các cột bắt buộc
- Range validation (nhiệt độ, độ ẩm, áp suất, tốc độ gió)
- Duplicate records
- Raw JSON payload hợp lệ

---

## 🛑 Dừng hệ thống

```bash
docker compose down
```

Xoá cả volumes (mất hết dữ liệu):

```bash
docker compose down -v
```

---

## 📜 License

Project này được phát triển cho mục đích học tập.
