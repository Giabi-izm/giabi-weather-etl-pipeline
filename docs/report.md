# BÁO CÁO KẾT QUẢ TRIỂN KHAI WEATHER ETL PIPELINE

Báo cáo này tổng hợp kết quả triển khai hệ thống Weather ETL Pipeline thu thập dữ liệu thời tiết thực tế từ OpenWeatherMap API, lưu trữ vào PostgreSQL và hiển thị trực quan thông qua Streamlit Dashboard.

---

## 1. Kết quả chạy Airflow DAG

Hệ thống được điều phối tự động bởi **Apache Airflow 3.2.1**. DAG `weather_etl_pipeline` hoạt động ổn định và thực hiện thành công toàn bộ các task bao gồm:
*   `extract`: Lấy dữ liệu thời tiết trực tiếp từ API.
*   `raw_load`: Lưu trữ dữ liệu JSON thô (raw payload) vào bảng `raw_weather` để phục vụ audit/history.
*   `transform`: Làm sạch, chuyển đổi định dạng và trích xuất các thuộc tính thời tiết thiết yếu.
*   `load`: Load dữ liệu đã chuẩn hóa vào bảng chính `weather_data`.
*   `check_output`: Thực hiện các kiểm tra ràng buộc chất lượng (Data Quality Checks).

Dưới đây là hình ảnh biểu đồ DAG Graph View chạy thành công (tất cả các nodes đều đạt trạng thái **Success - Màu xanh lá**):

![Airflow DAG Graph View](images/airflow_dag_graph.png)

---

## 2. Kết quả Lưu trữ trong PostgreSQL Database

Dữ liệu được lưu trữ trực tiếp trong PostgreSQL Docker Container.
*   Bảng `raw_weather` lưu giữ các payload JSONB gốc.
*   Bảng `weather_data` lưu giữ thông tin thời tiết đã được chuẩn hóa.

Dưới đây là kết quả truy vấn thực tế kiểm tra dữ liệu trong bảng `weather_data` từ cơ sở dữ liệu:

![PostgreSQL Database Query Result](images/database_result.png)

Các thông số như nhiệt độ (`temperature`), nhiệt độ cảm nhận (`feels_like`), độ ẩm (`humidity`), áp suất (`pressure`), mô tả thời tiết (`weather_description`), tốc độ gió (`wind_speed`) và thời gian đo đạc (`created_at`) đều được ghi nhận chính xác và định dạng chuẩn hóa.

---

## 3. Giao diện trực quan hoá trên Streamlit Dashboard

Streamlit Dashboard được xây dựng nhằm cung cấp giao diện hiển thị trực quan theo thời gian thực (Real-time dashboard) kết nối trực tiếp với PostgreSQL Database:

![Streamlit Weather Dashboard](images/streamlit_dashboard.png)

Các tính năng nổi bật trên Dashboard:
*   **KPI Metrics**: Hiển thị nhanh các thông số nhiệt độ, cảm giác nhiệt, độ ẩm, áp suất, tốc độ gió hiện tại kèm delta chênh lệch so với lần đo trước đó.
*   **Biểu đồ biến động**: Biểu diễn xu hướng thay đổi nhiệt độ, độ ẩm, áp suất và tốc độ gió theo thời gian local.
*   **Pipeline Control**: Nút **"Chạy ETL ngay"** cho phép kích hoạt pipeline thủ công ngay từ giao diện.
*   **Xuất dữ liệu**: Xem bảng dữ liệu lịch sử và tải về file CSV.

---

## 4. Các Query phân tích nâng cao (Analytics SQL)

Chúng tôi đã hoàn thiện file `sql/analytics.sql` với đầy đủ các truy vấn phân tích:
1.  **Thống kê tổng quan**: Số lượng bản ghi, số thành phố/quốc gia đang theo dõi và khoảng thời gian đo đạc.
2.  **Thống kê chi tiết theo thành phố**: Tính trung bình, min, max của tất cả các chỉ số thời tiết.
3.  **Thống kê theo ngày**: Theo dõi xu hướng thời tiết trung bình mỗi ngày.
4.  **Top kỷ lục**: Xác định 5 lần nóng nhất / lạnh nhất trong lịch sử đo đạc.
5.  **Phân bố trạng thái thời tiết**: Thống kê tỷ lệ phần trăm các kiểu thời tiết (trời quang, mây thưa, mưa, v.v.).
6.  **Biến động trong ngày**: Tính biên độ dao động nhiệt độ lớn nhất trong ngày.
7.  **Tương quan thời gian**: Phân tích thời tiết theo giờ trong ngày để tìm ra xu hướng.
8.  **Hệ thống cảnh báo (Alerts)**: Truy vấn tự động phát hiện thời tiết cực đoan (nhiệt độ > 40°C hoặc gió mạnh > 13.9 m/s).
9.  **Dữ liệu gần nhất (Latest)**: Lấy trạng thái thời tiết mới nhất của từng thành phố.
10. **Aggregation**: Tự động tổng hợp dữ liệu hàng ngày vào bảng `weather_summary`.
