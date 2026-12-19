# DECISIONS: các điểm cần quyết định

- **Nhóm 1 (bắt buộc):** chưa chốt thì pipeline không chạy hết, hoặc chạy được nhưng dữ liệu/kết quả sai. Xếp theo thứ tự sẽ gặp.
- **Nhóm 2 (phụ):** có mặc định dùng tạm được, đổi sau không phải viết lại pipeline.

Cột "Mặc định" là gợi ý để chạy thông lượt đầu; nhóm xác nhận hoặc thay theo kết quả EDA rồi điền cột "Chốt". Mã `—` là điểm có trong code nhưng guideline chưa đánh mã riêng.

## Thứ tự làm

1. Tải raw (`main.ipynb` mục 1).
2. EDA Section A → chốt **1A, 1B**.
3. Viết B1–B4, `make_features` bản cơ bản (**1C**) → chạy `s02.run()` (lượt 1).
4. EDA Section B → chốt **1D**.
5. Cập nhật `make_features` và `config.FEATURES_*` → **chạy lại `s02.run()`** (lượt 2) → `s02.make_abt()`.
6. Viết `s03` (**1E**) → chọn bậc, refit, test, demo.

---

# Nhóm 1: Bắt buộc

## 1A. Phụ tải (B1, `process_load`) — chốt sau EDA A2

| # | Mã | Cần quyết định | Nhìn vào đâu | Phương án | Mặc định | Chốt |
|---|---|---|---|---|---|---|
| 1 | — | Ranh giới ngày: mốc nào thuộc `date` nào | `timestamp` đầu và cuối của vài `date`; định dạng `timestamp` | Dùng luôn `date` (ngày truy vấn) / suy lại từ `timestamp` | Dùng `date` nếu mỗi ngày là 00:30 → 00:00 hôm sau; không thì suy lại, 00:00 thuộc ngày trước | |
| 2 | D1.1 | Mốc thiếu, ngày không đủ 48 mốc | Phân bố số mốc/ngày, độ dài đoạn thiếu dài nhất | Nội suy / loại ngày / giữ NaN | Nội suy đoạn ngắn (vd ≤ 4 mốc), loại ngày thiếu nhiều. Lưu ý: loại ngày thì `assert` 4.383 dòng ở B3 phải sửa theo | |
| 3 | D1.2 | Giá trị ≤ 0 hoặc đột biến | Đếm ≤ 0; so với mốc kề; `system` so với tổng 3 vùng | Coi là lỗi (→ NaN → D1.1) / giữ nguyên | ≤ 0 là lỗi; đột biến chỉ coi là lỗi khi có thêm bằng chứng. Đặc biệt cẩn thận vì target là **max**: một mốc lỗi cao thành luôn `peak_mw` | |
| 4 | D1.3 | Cách gộp ngày: quy tắc khi nhiều mốc cùng max, kiểu của `peak_hour` | Số ngày có max trùng | Mốc đầu / mốc cuối; float 14.5 / chuỗi "14:30" | Mốc đầu tiên, float 14.5 | |

## 1B. Thời tiết (B2, `process_weather`) — chốt sau EDA A2, A4

| # | Mã | Cần quyết định | Nhìn vào đâu | Phương án | Mặc định | Chốt |
|---|---|---|---|---|---|---|
| 5 | D2.1 | Giờ khuyết, giá trị ngoài miền vật lý | Đếm NaN, min/max từng biến theo điểm | Nội suy theo thời gian trong từng điểm / loại | Ngoài miền → NaN, rồi nội suy trong từng điểm | |
| 6 | D2.2 | Gộp 5 điểm thành 1 vùng | Độ chênh giữa các điểm trong vùng (vd Buôn Ma Thuột so với Đà Nẵng) | Mean / median / trọng số | Mean đều | |
| 7 | D2.3 | Thứ tự gộp | — | Không gian → thời gian / thời gian → không gian | Không gian → thời gian | |
| 8 | D2.4 | `DAILY_AGG_RULES`: mỗi biến lấy thống kê ngày nào | Hình dạng theo giờ (A4) | mean / max / min / sum, có thể giới hạn khung giờ ban ngày cho mây, bức xạ | `t_mean`, `t_max`, `t_min`, `at_max`, `rh_mean`, `rain_sum`, `cloud_mean`, `rad_sum`, `wind_mean`. **Các key này cũng là tham số phải nhập tay khi demo** | |
| 9 | — | Ranh giới ngày của thời tiết có khớp phụ tải không | Kết quả #1; `rain` và `shortwave_radiation` của Open-Meteo là giá trị của giờ liền trước | Ngày lịch 00:00–23:00 / dịch 1 giờ để giờ 00:00 thuộc ngày trước | Chọn cùng quy ước với phụ tải | |

## 1C. Ghép và kiểm tra (B3, B4)

| # | Mã | Cần quyết định | Nhìn vào đâu | Phương án | Mặc định | Chốt |
|---|---|---|---|---|---|---|
| 10 | — | Kiểu join và xử lý dòng không khớp | Số dòng không khớp trong report | inner / left + assert | left từ `load_daily`, `validate="many_to_one"` với lịch, assert đủ dòng | |
| 11 | D4.1 | NaN còn lại sau gộp/ghép | `isna().sum()` | Sửa ở B1–B3 / loại dòng / điền (thống kê trên 2022–2024) | `assert` không còn NaN, có thì quay lại sửa B1–B3 | |
| 12 | D4.2 | Ngoại lệ mức ngày | Boxplot theo vùng; các ngày bị cờ có phải Tết/lễ không | Chỉ gắn cờ / loại | Chỉ gắn cờ 1,5·IQR theo vùng, không loại, không dùng cờ làm đặc trưng | |
| 13 | — | Bộ đặc trưng cơ bản cho lượt 1 | — | — | `t_range`, `doy_sin`, `doy_cos` (1 cặp), `year_idx`; chưa log, chưa tương tác, `days_*` để dạng số | |

## 1D. Đặc trưng — chốt sau EDA Section B, **chỉ nhìn 2022–2024**

| # | Mã | Cần quyết định | Nhìn vào đâu | Phương án | Mặc định | Chốt |
|---|---|---|---|---|---|---|
| 14 | D4.3 | Biến đổi đặc trưng bị lệch | Skewness các biến số trên `dev` (B0) | Không / `log1p` / căn bậc hai | `log1p` cho `rain_sum` nếu lệch phải mạnh | |
| 15 | D4.4 | Số cặp sin/cos; tương tác vùng × nhiệt độ | B1 (mùa vụ), B2 (độ dốc theo vùng) | 1 hoặc 2 cặp; có/không tương tác | Vì dùng **một mô hình chung 3 vùng**, nếu B2 cho độ dốc khác rõ thì cần tương tác, nếu không mô hình ép 3 vùng chung một đường nhiệt độ | |
| 16 | D4.5 | Dạng của `days_before/after_*` | `peak_mw` trung bình theo từng giá trị, từng vùng (B3) | Biến số / cờ theo cửa sổ / bỏ | Giữ số nếu đơn điệu, không thì cờ | |
| 17 | D5.1 | Bộ biến cuối: điền `FEATURES_NUM`, `FEATURES_POLY`, `FEATURES_CAT` | B5: phương sai, Spearman/Pearson, ANOVA | — | Khoảng 15, tối thiểu 10 (yêu cầu GV). Chỉ giữ 2 trong 3 của `t_max`, `t_min`, `t_range`. Không dùng cả `is_weekend` và `weekday` One-Hot | |

## 1E. Mô hình (`s03`)

| # | Mã | Cần quyết định | Phương án | Mặc định | Chốt |
|---|---|---|---|---|---|
| 18 | D6.1 (một phần) | Biến nào vào `FEATURES_POLY` | Chỉ 1 biến nhiệt độ / nhiều biến nhiệt độ | 1 biến (biến nhiệt độ tương quan mạnh nhất). Nhiều biến thì `PolynomialFeatures` sinh thêm cả tích chéo | |

---

# Nhóm 2: Phụ, quyết định sau

## 2A. Mô hình

| # | Mã | Cần quyết định | Mặc định dùng tạm | Chốt |
|---|---|---|---|---|
| 19 | D6.1 | Danh sách bậc thử và bậc cuối (`DEGREES`, `best_degree`) | Thử `[1, 2, 3, 4]`, chọn bậc nhỏ nhất có lỗi validation gần mức thấp nhất | |
| 20 | — | Độ đo dùng trong `select_degree` | RMSE (MW) | |
| 21 | D6.2 | Log target hay không | Không; xem lại nếu phần dư loe theo giá trị dự đoán | |
| 22 | D6.3 | Mô hình hộp đen, ranking | Không làm | |

## 2B. EDA

| # | Cần quyết định | Mặc định dùng tạm | Chốt |
|---|---|---|---|
| 23 | Vẽ những hình nào ở Section A | Histogram + boxplot từng nguồn, đường tải theo giờ theo vùng, nhiệt độ theo giờ | |
| 24 | Vẽ những hình nào ở Section B | Đường theo tháng × năm, scatter nhiệt độ–đỉnh theo vùng, cột theo loại ngày, phân bố `peak_hour` | |
| 25 | Số khoảng nhiệt độ cho `pd.cut` | Bước 2°C | |
| 26 | Giữ giả thuyết nào trong H1–H5 | Giữ cả 5, bỏ cái không ra kết quả đáng nói | |
| 27 | Ngưỡng "tương quan quá cao" và "phương sai thấp" | \|ρ\| > 0,8; phương sai thấp xét từng biến (tinh chỉnh D5.1) | |
| 28 | Insight chính đưa vào báo cáo | Viết sau khi có kết quả | |

## 2C. Chẩn đoán, demo, trình bày

| # | Cần quyết định | Mặc định dùng tạm | Chốt |
|---|---|---|---|
| 29 | Biểu đồ chẩn đoán | Phần dư theo giá trị dự đoán, theo tháng; autocorr bậc 1 theo vùng | |
| 30 | Ví dụ demo `predict_manual` | 1 ngày thường, 1 cuối tuần nóng, 1 ngày Tết | |
| 31 | Dashboard: KPI, 4 biểu đồ giữa, Key Result | Theo Goal–Metric–Key Result trong guideline | |
| 32 | Bố cục báo cáo, slide, phân công | Theo gợi ý A/B/C trong guideline | |

## 2D. Dữ liệu lịch

| # | Cần quyết định | Ghi chú | Chốt |
|---|---|---|---|
| 33 | Có tính nghỉ bù cho **Tết** trùng Chủ nhật không | `compute_substitute_days` hiện chỉ sinh ngày bù cho lễ, docstring ghi "Tết không sinh ngày bù". Khoản 3 Điều 111 BLLĐ 2019 áp dụng cho **cả lễ và tết**. Giữ như cũ (và sửa cách giải thích thành lựa chọn của nhóm) hoặc thêm ngày bù Tết | |
| 34 | Demo cho ngày từ 2026 trở đi | Danh sách lễ trong `make_calendar_features` là của giai đoạn 2022–2025; ngày nghỉ mới (vd 24/11 từ 2026) chưa có. Không ảnh hưởng huấn luyện | |
