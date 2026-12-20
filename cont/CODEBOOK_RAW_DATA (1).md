## Dữ liệu thô phụ tải điện, thời tiết và lịch ngày nghỉ

### **Thông tin chung**
* **Mô tả:** Ba bảng dữ liệu thô tự thu thập, nhằm phân tích cấu trúc và các yếu tố ảnh hưởng đến đỉnh phụ tải điện theo miền.
* **Nguồn dữ liệu:**
  * Phụ tải: hệ thống dashboard công khai của NSMO (API GetChartPhuTaiVM)
  * Thời tiết: Open-Meteo Historical Weather API, mô hình ERA5
  * Lịch ngày nghỉ: tạo bằng quy tắc dựa theo Bộ Luật Lao động, dùng thư viện lunar_vn để đổi lịch âm sang dương
* **Phạm vi thu thập dữ liệu:**
  * **Giai đoạn:** 01/01/2022 - 31/12/2025 (1461 ngày)
* **Cấu trúc lưu trữ:** 3 file CSV:
  * `load_raw.csv`: 70.128 bản ghi (1461 ngày x 48 mốc)
  * `weather_raw.csv`: 525.960 bản ghi (15 điểm x 1461 ngày x 24 giờ)
  * `calendar_raw.csv`: 1.461 bản ghi (1461 ngày)

---

### **File load_raw.csv: Phụ tải NSMO theo 30 phút**

**Thông tin file:** 70.128 dòng x 6 cột. Mỗi dòng là một mốc 30 phút, mỗi ngày có 48 mốc. Dữ liệu từ API NSMO.

*Data Dictionary:*

| Tên cột | Kiểu dữ liệu | Mô tả chi tiết |
| :--- | :--- | :--- |
| date | string | Ngày đã dùng để gọi API |
| timestamp | string | Mốc thời gian của phép đo, mỗi ngày có 48 mốc 30 phút (từ 00:30 đến 00:00 ngày hôm sau) |
| north | float64 | Công suất phụ tải miền Bắc (MW) |
| central | float64 | Công suất phụ tải miền Trung (MW) |
| south | float64 | Công suất phụ tải miền Nam (MW) |
| system | float64 | Công suất phụ tải toàn hệ thống (MW), bằng north + central + south |


---

### **File weather_raw.csv: Thời tiết theo giờ, từng điểm**

**Thông tin file:** 525.960 dòng x 10 cột. Mỗi dòng là một điểm tại một giờ. Mỗi vùng lấy 5 điểm đại diện, mỗi điểm có 35064 giờ (1461 ngày x 24). Dữ liệu từ Open-Meteo, mô hình ERA5.

*Danh sách điểm:*

| Vùng | Các điểm |
| :--- | :--- |
| north | Ha_Noi, Hai_Phong, Bac_Ninh, Quang_Ninh, Thai_Nguyen |
| central | Da_Nang, Hue, Quy_Nhon, Nha_Trang, Buon_Ma_Thuot |
| south | TP_HCM, Bien_Hoa, Binh_Duong, Can_Tho, Vung_Tau |

*Data Dictionary:*

| Tên cột | Kiểu dữ liệu | Mô tả chi tiết |
| :--- | :--- | :--- |
| region | string | Vùng của điểm đo (`north`, `central`, `south`) |
| point | string | Tên điểm lấy thời tiết trong vùng |
| timestamp | string | Giờ địa phương (UTC+7) |
| temperature_2m | float64 | Nhiệt độ không khí tại độ cao 2 m (°C) |
| apparent_temperature | float64 | Nhiệt độ cảm nhận (°C) |
| relative_humidity_2m | int64 | Độ ẩm tương đối tại độ cao 2 m (%) |
| rain | float64 | Lượng mưa trong giờ (mm) |
| cloud_cover | int64 | Tổng độ che phủ mây (%) |
| shortwave_radiation | float64 | Bức xạ mặt trời (W/m2) |
| wind_speed_10m | float64 | Tốc độ gió tại độ cao 10 m (km/h) |


---

### **File calendar_raw.csv: Lịch ngày nghỉ và biến lịch**

**Thông tin file:** 1.461 dòng x 10 cột, mỗi ngày một dòng. Các biến tạo bằng quy tắc chỉ gán các ngày chắc chắn nghỉ, dựa trên Điều 111-112 Bộ Luật Lao động.

*Quy tắc tạo biến:*
* Ngày lễ (`is_holiday`): các ngày lễ cố định (1/1, 30/4, 1/5, 2/9, 10/3 âm lịch) và ngày nghỉ bù (nếu lễ rơi vào Chủ nhật)
* Tết Âm lịch (`is_tet`): ngày cuối năm cũ và mùng 1, mùng 2, mùng 3
* `days_before_holiday`/`days_after_holiday` và `days_before_tet`/`days_after_tet`: số ngày cách ngày lễ/Tết gần nhất, giới hạn lần lượt ở 3 và 5 ngày. Ngày thuộc dịp lễ/Tết thì = 0
* Các ngày nghỉ thêm do Chính phủ quyết định cụ thể căn cứ vào điều kiện thực tế (điểm b và đ khoản 1 điều 112 Bộ Luật Lao động) không có trong biến do khó xác định chính xác và khó thu thập tự động

*Data Dictionary:*

| Tên cột | Kiểu dữ liệu | Mô tả chi tiết |
| :--- | :--- | :--- |
| date | string | Ngày dương lịch |
| is_holiday | int64 | Ngày nghỉ lễ (không tính Tết Âm lịch), bao gồm ngày nghỉ bù. 1 = ngày lễ, 0 = ngược lại |
| is_substitute_day | int64 | Riêng ngày nghỉ bù do lễ rơi vào Chủ nhật |
| is_tet | int64 | Ngày nghỉ Tết Âm lịch (ngày cuối năm cũ và mùng 1-3. 1 = Tết, 0 = ngược lại) |
| days_before_holiday | int64 | Số ngày từ hôm nay đến ngày lễ gần nhất từ hôm nay trở đi. Giá trị lớn hơn 3 đều đưa về 3, nếu là ngày lễ thì = 0 |
| days_after_holiday | int64 | Số ngày kể từ ngày lễ gần nhất từ hôm nay trở về trước. Giá trị lớn hơn 3 đều đưa về 3, nếu là ngày lễ thì = 0 |
| days_before_tet | int64 | Số ngày từ hôm nay đến ngày Tết gần nhất từ hôm nay trở đi. Giá trị lớn hơn 5 đều đưa về 5, nếu là ngày Tết thì = 0 |
| days_after_tet | int64 | Số ngày kể từ ngày Tết gần nhất từ hôm nay trở về trước. Giá trị lớn hơn 5 đều đưa về 5, nếu là ngày Tết thì = 0 |
| weekday | int64 | Thứ trong tuần: 0 = thứ Hai, 6 = Chủ nhật |
| is_weekend | int64 | 1 nếu là thứ Bảy hoặc Chủ nhật, 0 nếu ngược lại |

---

*Hướng tiếp theo: Nhóm dự kiến gộp dữ liệu theo ngày và theo vùng (Bắc/Trung/Nam). Mỗi dòng sẽ gồm ngày, vùng, đỉnh phụ tải trong ngày, giờ đạt đỉnh, các thống kê thời tiết trong ngày (mean, max, min, biên độ...), và các biến ngày nghỉ tương ứng*
