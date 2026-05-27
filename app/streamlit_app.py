"""
Weather ETL Pipeline — Streamlit Dashboard
Chạy: streamlit run app/streamlit_app.py
"""

import sys
from pathlib import Path

# Đảm bảo import được src/
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

import os
import time
from datetime import datetime, timezone

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

load_dotenv(PROJECT_ROOT / ".env", override=True)

# ── Hằng số ──────────────────────────────────────────────────────────────────
REFRESH_INTERVAL = 60  # giây, dùng cho auto-refresh

# ── Cấu hình trang ───────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Weather ETL Dashboard",
    page_icon="🌤️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── CSS tuỳ chỉnh ────────────────────────────────────────────────────────────
st.markdown(
    """
<style>
/* Import Google Font */
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

.stApp,
.stApp p,
.stApp label,
.stApp span,
.stApp div,
.stMarkdown,
[data-testid="stMarkdownContainer"],
[data-testid="stCaptionContainer"] {
    color: #ffffff !important;
}

/* Nền tổng thể */
.stApp {
    background: linear-gradient(135deg, #0f0c29 0%, #302b63 50%, #24243e 100%);
    min-height: 100vh;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background: rgba(255,255,255,0.05);
    backdrop-filter: blur(12px);
    border-right: 1px solid rgba(255,255,255,0.1);
}
[data-testid="stSidebar"] * {
    color: #ffffff !important;
}

/* Metric card glass */
div[data-testid="metric-container"] {
    background: rgba(255,255,255,0.07);
    border: 1px solid rgba(255,255,255,0.15);
    border-radius: 16px;
    padding: 18px 22px;
    backdrop-filter: blur(10px);
    transition: transform 0.2s ease, box-shadow 0.2s ease;
}
div[data-testid="metric-container"]:hover {
    transform: translateY(-3px);
    box-shadow: 0 12px 32px rgba(0,0,0,0.4);
}
div[data-testid="metric-container"] label {
    color: #ffffff !important;
    font-size: 0.78rem !important;
    font-weight: 500 !important;
    letter-spacing: 0.06em !important;
    text-transform: uppercase;
}
div[data-testid="metric-container"] [data-testid="stMetricValue"] {
    color: #ffffff !important;
    font-size: 2rem !important;
    font-weight: 700 !important;
}
div[data-testid="metric-container"] [data-testid="stMetricDelta"] {
    font-size: 0.85rem !important;
}

/* Tiêu đề chính */
.main-title {
    font-size: 2.4rem;
    font-weight: 700;
    background: linear-gradient(90deg, #67e8f9, #818cf8, #c084fc);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin-bottom: 0.2rem;
}
.sub-title {
    color: #ffffff;
    font-size: 0.95rem;
    margin-bottom: 1.5rem;
}

/* Divider */
.glass-divider {
    border: none;
    height: 1px;
    background: linear-gradient(90deg, transparent, rgba(129,140,248,0.5), transparent);
    margin: 1.5rem 0;
}

/* Status badge */
.badge {
    display: inline-block;
    padding: 4px 14px;
    border-radius: 9999px;
    font-size: 0.78rem;
    font-weight: 600;
    letter-spacing: 0.04em;
}
.badge-green  { background: rgba(34,197,94,0.2);  color: #4ade80; border: 1px solid rgba(34,197,94,0.4); }
.badge-yellow { background: rgba(234,179,8,0.2);  color: #facc15; border: 1px solid rgba(234,179,8,0.4); }
.badge-red    { background: rgba(239,68,68,0.2);  color: #f87171; border: 1px solid rgba(239,68,68,0.4); }

/* Section header */
.section-header {
    color: #ffffff;
    font-size: 1.1rem;
    font-weight: 600;
    margin: 1.2rem 0 0.8rem 0;
    display: flex;
    align-items: center;
    gap: 8px;
}

/* DataFrame */
[data-testid="stDataFrame"] {
    border-radius: 12px;
    overflow: hidden;
}

/* Button */
.stButton > button {
    background: linear-gradient(135deg, #6366f1, #8b5cf6);
    color: white !important;
    border: none;
    border-radius: 10px;
    padding: 0.5rem 1.4rem;
    font-weight: 600;
    font-size: 0.9rem;
    transition: opacity 0.2s, transform 0.15s;
    width: 100%;
}
.stButton > button:hover {
    opacity: 0.88;
    transform: translateY(-1px);
}

/* Selectbox / other inputs */
.stSelectbox > div > div {
    background: rgba(255,255,255,0.07) !important;
    border: 1px solid rgba(255,255,255,0.15) !important;
    border-radius: 10px !important;
    color: #ffffff !important;
}

/* Alert / info */
.stAlert {
    border-radius: 12px !important;
}

/* Success/error message */
.stSuccess, .stError, .stInfo, .stWarning {
    border-radius: 12px !important;
}
</style>
""",
    unsafe_allow_html=True,
)


# ── Hàm tiện ích ─────────────────────────────────────────────────────────────

@st.cache_data(ttl=30)
def load_csv() -> pd.DataFrame:
    """Đọc dữ liệu thời tiết từ PostgreSQL."""
    from src.load import create_weather_table, get_table_name

    database_url = os.getenv(
        "WEATHER_DATABASE_URL",
        "postgresql+psycopg2://airflow:airflow@127.0.0.1:5433/airflow",
    ).strip()
    database_url = database_url.replace("@postgres:5432", "@127.0.0.1:5433")

    engine = create_engine(database_url)
    table_name = get_table_name()
    create_weather_table(engine, table_name)

    query = text(f"SELECT * FROM {table_name} ORDER BY created_at")
    df = pd.read_sql_query(query, engine)
    if df.empty:
        return df
    for col in ("created_at", "extracted_at", "loaded_at"):
        if col in df.columns:
            df[col] = pd.to_datetime(df[col], utc=True, errors="coerce")
    df = df.dropna(subset=["created_at"]).sort_values("created_at").reset_index(drop=True)
    return df


def run_pipeline_once():
    """Chạy ETL pipeline một lần và trả về (success, message)."""
    try:
        from src.extract import extract_weather_data
        from src.transform import transform_weather_data
        from src.load import load_weather_data

        raw = extract_weather_data()
        df = transform_weather_data(raw)
        database_url = os.getenv(
            "WEATHER_DATABASE_URL",
            "postgresql+psycopg2://airflow:airflow@127.0.0.1:5433/airflow",
        ).strip()
        database_url = database_url.replace("@postgres:5432", "@127.0.0.1:5433")
        inserted_rows = load_weather_data(df, engine=create_engine(database_url))
        load_csv.clear()          # xóa cache để đọc lại
        return True, f"✅ Pipeline hoàn thành! Đã ghi {inserted_rows} dòng vào PostgreSQL."
    except Exception as exc:
        return False, f"❌ Lỗi: {exc}"


def wind_direction_label(speed_ms: float) -> str:
    """Phân loại tốc độ gió (Beaufort đơn giản)."""
    if speed_ms < 0.5:  return "Lặng gió 🌬️"
    if speed_ms < 3.4:  return "Gió nhẹ 🍃"
    if speed_ms < 7.9:  return "Gió vừa 💨"
    if speed_ms < 13.9: return "Gió khá mạnh 🌀"
    return "Gió mạnh ⛈️"


def heat_index_badge(temp: float, humidity: int) -> str:
    """Trả về badge HTML cho cảm giác nhiệt."""
    hi = temp + 0.33 * (humidity / 100 * 6.105 * (17.27 * temp / (237.7 + temp)).real) - 4
    if hi < 27:   return '<span class="badge badge-green">Thoải mái</span>'
    if hi < 32:   return '<span class="badge badge-yellow">Ấm</span>'
    if hi < 41:   return '<span class="badge badge-yellow">Nóng</span>'
    return '<span class="badge badge-red">Rất nóng</span>'


# ── Sidebar ───────────────────────────────────────────────────────────────────

with st.sidebar:
    st.markdown("### 🌤️ Weather ETL")
    st.markdown('<hr class="glass-divider">', unsafe_allow_html=True)

    # Thông tin cấu hình
    city_env = os.getenv("CITY", "—")
    st.markdown(f"**📍 Thành phố:** {city_env}")
    st.markdown(f"**📁 Dữ liệu:** `data/weather_data.csv`")
    st.markdown(f"**🕐 Cập nhật:** {datetime.now().strftime('%H:%M:%S')}")

    st.markdown('<hr class="glass-divider">', unsafe_allow_html=True)

    # Nút chạy pipeline
    st.markdown("#### ⚙️ Pipeline Controls")
    if st.button("▶ Chạy ETL ngay", key="run_pipeline"):
        with st.spinner("Đang chạy pipeline..."):
            ok, msg = run_pipeline_once()
        if ok:
            st.success(msg)
        else:
            st.error(msg)

    # Auto-refresh
    auto_refresh = st.toggle("🔄 Auto-refresh (30s)", value=False)

    st.markdown('<hr class="glass-divider">', unsafe_allow_html=True)
    st.markdown("#### 🎨 Tuỳ chỉnh biểu đồ")
    chart_theme = st.selectbox(
        "Màu biểu đồ",
        ["plotly_dark", "ggplot2", "seaborn", "simple_white"],
        index=0,
    )
    rows_display = st.slider("Số hàng bảng dữ liệu", 5, 50, 10)

    st.markdown('<hr class="glass-divider">', unsafe_allow_html=True)
    st.caption("🔗 Dữ liệu từ OpenWeatherMap API")
    st.caption("⚡ ETL bởi Apache Airflow")


# ── Nội dung chính ────────────────────────────────────────────────────────────

st.markdown('<h1 class="main-title">🌦️ Weather ETL Dashboard</h1>', unsafe_allow_html=True)
st.markdown(
    '<p class="sub-title">Theo dõi dữ liệu thời tiết theo thời gian thực · Thu thập bởi pipeline ETL tự động</p>',
    unsafe_allow_html=True,
)

# Load dữ liệu
df = load_csv()

# ── Kiểm tra dữ liệu rỗng ────────────────────────────────────────────────────
if df.empty:
    st.warning(
        "⚠️ Chưa có dữ liệu. Hãy nhấn **▶ Chạy ETL ngay** ở sidebar để thu thập dữ liệu đầu tiên!",
        icon="🛰️",
    )
    st.stop()

# ── Row mới nhất ─────────────────────────────────────────────────────────────
latest = df.iloc[-1]
prev   = df.iloc[-2] if len(df) >= 2 else None

st.markdown('<hr class="glass-divider">', unsafe_allow_html=True)

latest_time = pd.to_datetime(latest["created_at"], errors="coerce")
if pd.notna(latest_time):
    try:
        latest_time = latest_time.tz_convert("Asia/Ho_Chi_Minh").strftime("%d/%m/%Y %H:%M")
    except TypeError:
        latest_time = latest_time.strftime("%d/%m/%Y %H:%M")
else:
    latest_time = "Không có dữ liệu thời gian"

st.markdown(
    f'<div class="section-header">📡 Quan sát gần nhất — {latest_time} (local)</div>',
    unsafe_allow_html=True,
)

# KPI metrics
col1, col2, col3, col4, col5 = st.columns(5)

def delta(field):
    if prev is None: return None
    return round(float(latest[field]) - float(prev[field]), 2)

with col1:
    st.metric("🌡️ Nhiệt độ (°C)", f"{latest['temperature']:.1f}", delta=delta("temperature"))
with col2:
    st.metric("🤔 Cảm giác như (°C)", f"{latest['feels_like']:.1f}", delta=delta("feels_like"))
with col3:
    st.metric("💧 Độ ẩm (%)", f"{int(latest['humidity'])}", delta=delta("humidity"))
with col4:
    st.metric("📊 Áp suất (hPa)", f"{int(latest['pressure'])}", delta=delta("pressure"))
with col5:
    st.metric("💨 Tốc độ gió (m/s)", f"{latest['wind_speed']:.2f}", delta=delta("wind_speed"))

# Chi tiết thêm
info_col1, info_col2, info_col3 = st.columns(3)
with info_col1:
    st.markdown(
        f"**📍 Địa điểm:** {latest.get('city','—')}, {latest.get('country','—')}"
    )
with info_col2:
    st.markdown(
        f"**🌤️ Thời tiết:** {str(latest.get('weather_description','—')).title()}"
    )
with info_col3:
    gió = wind_direction_label(float(latest["wind_speed"]))
    badge = heat_index_badge(float(latest["temperature"]), int(latest["humidity"]))
    st.markdown(f"**🌀 Gió:** {gió} &nbsp; {badge}", unsafe_allow_html=True)

st.markdown('<hr class="glass-divider">', unsafe_allow_html=True)

# ── Biểu đồ ──────────────────────────────────────────────────────────────────
if len(df) < 2:
    st.info("📈 Cần ≥ 2 bản ghi để hiển thị biểu đồ. Hãy chạy pipeline thêm vài lần!")
else:
    # Chuẩn bị cột giờ local-time
    df_plot = df.copy()
    df_plot["time_local"] = df_plot["created_at"].dt.tz_convert("Asia/Ho_Chi_Minh")

    tab1, tab2, tab3, tab4 = st.tabs([
        "🌡️ Nhiệt độ",
        "💧 Độ ẩm & Áp suất",
        "💨 Tốc độ gió",
        "📋 Dữ liệu thô",
    ])

    # ── Tab 1: Nhiệt độ ──────────────────────────────────────────────────────
    with tab1:
        fig_temp = go.Figure()
        fig_temp.add_trace(go.Scatter(
            x=df_plot["time_local"], y=df_plot["temperature"],
            mode="lines+markers",
            name="Nhiệt độ",
            line=dict(color="#67e8f9", width=2.5),
            marker=dict(size=7, color="#67e8f9", line=dict(color="white", width=1)),
            fill="tozeroy",
            fillcolor="rgba(103,232,249,0.1)",
        ))
        fig_temp.add_trace(go.Scatter(
            x=df_plot["time_local"], y=df_plot["feels_like"],
            mode="lines+markers",
            name="Cảm giác như",
            line=dict(color="#c084fc", width=2, dash="dot"),
            marker=dict(size=6, color="#c084fc"),
        ))
        fig_temp.update_layout(
            template=chart_theme,
            title="Biến động nhiệt độ theo thời gian",
            xaxis_title="Thời gian",
            yaxis_title="°C",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(family="Inter", color="#e2e8f0"),
            legend=dict(bgcolor="rgba(0,0,0,0)"),
            hovermode="x unified",
            height=400,
        )
        st.plotly_chart(fig_temp, use_container_width=True)

    # ── Tab 2: Độ ẩm & Áp suất ───────────────────────────────────────────────
    with tab2:
        c1, c2 = st.columns(2)
        with c1:
            fig_hum = px.area(
                df_plot, x="time_local", y="humidity",
                title="Độ ẩm (%)",
                template=chart_theme,
                color_discrete_sequence=["#818cf8"],
            )
            fig_hum.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font=dict(family="Inter", color="#e2e8f0"),
                xaxis_title="Thời gian",
                yaxis_title="%",
                height=360,
            )
            st.plotly_chart(fig_hum, use_container_width=True)

        with c2:
            fig_pres = px.line(
                df_plot, x="time_local", y="pressure",
                title="Áp suất (hPa)",
                template=chart_theme,
                color_discrete_sequence=["#f472b6"],
                markers=True,
            )
            fig_pres.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font=dict(family="Inter", color="#e2e8f0"),
                xaxis_title="Thời gian",
                yaxis_title="hPa",
                height=360,
            )
            st.plotly_chart(fig_pres, use_container_width=True)

        # Scatter nhiệt độ vs độ ẩm
        fig_scatter = px.scatter(
            df_plot, x="temperature", y="humidity",
            color="wind_speed",
            size="pressure",
            size_max=18,
            title="Tương quan Nhiệt độ × Độ ẩm (màu = tốc độ gió, kích thước = áp suất)",
            template=chart_theme,
            color_continuous_scale="Viridis",
            hover_data=["time_local", "weather_description"],
        )
        fig_scatter.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(family="Inter", color="#e2e8f0"),
            height=360,
        )
        st.plotly_chart(fig_scatter, use_container_width=True)

    # ── Tab 3: Tốc độ gió ────────────────────────────────────────────────────
    with tab3:
        fig_wind = go.Figure()
        fig_wind.add_trace(go.Bar(
            x=df_plot["time_local"],
            y=df_plot["wind_speed"],
            name="Tốc độ gió",
            marker=dict(
                color=df_plot["wind_speed"],
                colorscale="Teal",
                showscale=True,
                colorbar=dict(title="m/s"),
            ),
        ))
        fig_wind.update_layout(
            template=chart_theme,
            title="Tốc độ gió (m/s) theo thời gian",
            xaxis_title="Thời gian",
            yaxis_title="m/s",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(family="Inter", color="#e2e8f0"),
            height=400,
        )
        st.plotly_chart(fig_wind, use_container_width=True)

        # Gauge tốc độ gió hiện tại
        st.markdown('<div class="section-header">🧭 Tốc độ gió hiện tại</div>', unsafe_allow_html=True)
        fig_gauge = go.Figure(go.Indicator(
            mode="gauge+number+delta",
            value=float(latest["wind_speed"]),
            delta={"reference": float(prev["wind_speed"]) if prev is not None else 0},
            number={"suffix": " m/s", "font": {"color": "#ffffff"}},
            title={"text": wind_direction_label(float(latest["wind_speed"])), "font": {"color": "#ffffff"}},
            gauge={
                "axis": {"range": [0, 20], "tickcolor": "#ffffff"},
                "bar": {"color": "#67e8f9"},
                "bgcolor": "rgba(0,0,0,0)",
                "bordercolor": "rgba(255,255,255,0.2)",
                "steps": [
                    {"range": [0, 3.4],  "color": "rgba(34,197,94,0.2)"},
                    {"range": [3.4, 7.9], "color": "rgba(234,179,8,0.2)"},
                    {"range": [7.9, 20],  "color": "rgba(239,68,68,0.2)"},
                ],
                "threshold": {
                    "line": {"color": "#f87171", "width": 3},
                    "thickness": 0.8,
                    "value": 13.9,
                },
            },
        ))
        fig_gauge.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            font=dict(family="Inter", color="#ffffff"),
            height=300,
        )
        st.plotly_chart(fig_gauge, use_container_width=True)

    # ── Tab 4: Dữ liệu thô ───────────────────────────────────────────────────
    with tab4:
        st.markdown(
            f'<div class="section-header">📋 {len(df)} bản ghi · Hiển thị {min(rows_display, len(df))} hàng gần nhất</div>',
            unsafe_allow_html=True,
        )

        display_columns = [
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
        display_df = df.tail(rows_display)[display_columns].copy()
        display_df["created_at"] = display_df["created_at"].dt.strftime("%d/%m/%Y %H:%M UTC")
        display_df["extracted_at"] = display_df["extracted_at"].dt.strftime("%d/%m/%Y %H:%M UTC")
        display_df.columns = [
            "Thành phố", "Quốc gia", "Nhiệt độ (°C)", "Cảm giác (°C)",
            "Độ ẩm (%)", "Áp suất (hPa)", "Thời tiết", "Gió (m/s)",
            "Thời điểm đo", "Thời điểm lấy",
        ]
        st.dataframe(
            display_df,
            use_container_width=True,
            hide_index=True,
        )

        # Thống kê mô tả
        st.markdown('<div class="section-header">📊 Thống kê mô tả</div>', unsafe_allow_html=True)
        numeric_cols = df[["temperature", "feels_like", "humidity", "pressure", "wind_speed"]]
        desc = numeric_cols.describe().round(2)
        desc.index = ["Số lượng", "Trung bình", "Độ lệch chuẩn", "Min", "25%", "50%", "75%", "Max"]
        desc.columns = ["Nhiệt độ (°C)", "Cảm giác (°C)", "Độ ẩm (%)", "Áp suất (hPa)", "Gió (m/s)"]
        st.dataframe(desc, use_container_width=True)

        # Download CSV
        csv_bytes = df.to_csv(index=False, encoding="utf-8-sig").encode("utf-8-sig")
        st.download_button(
            label="⬇️ Tải xuống CSV",
            data=csv_bytes,
            file_name=f"weather_data_{datetime.now().strftime('%Y%m%d_%H%M')}.csv",
            mime="text/csv",
        )

# ── Footer ────────────────────────────────────────────────────────────────────
st.markdown('<hr class="glass-divider">', unsafe_allow_html=True)
fcol1, fcol2, fcol3 = st.columns(3)
with fcol1:
    st.caption(f"📦 Tổng bản ghi: **{len(df)}**")
with fcol2:
    if not df.empty:
        span = df["created_at"].max() - df["created_at"].min()
        hours = int(span.total_seconds() // 3600)
        st.caption(f"⏱️ Khoảng thời gian: **{hours} giờ**")
with fcol3:
    st.caption(f"🕐 Dashboard cập nhật lúc: **{datetime.now().strftime('%H:%M:%S')}**")

# ── Auto-refresh ──────────────────────────────────────────────────────────────
if auto_refresh:
    time.sleep(30)
    st.rerun()
