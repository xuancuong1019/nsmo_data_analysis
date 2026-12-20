# DECISIONS: các điểm cần quyết định

- **Nhóm 1 (bắt buộc):** chưa chốt thì pipeline không chạy hết, hoặc chạy được nhưng dữ liệu/kết quả sai. Xếp theo thứ tự sẽ gặp.
- **Nhóm 2 (phụ):** có mặc định dùng tạm được, đổi sau không phải viết lại pipeline.

Cột "Mặc định" là gợi ý để chạy thông lượt đầu; nhóm xác nhận hoặc thay theo kết quả EDA rồi điền cột "Chốt". Mã `—` là điểm có trong code nhưng chưa có mã riêng trong guideline.

## Thứ tự làm

1. Tải raw (`main` mục 1).
2. **EDA A.1** (toàn bộ raw, chỉ cấu trúc) → chốt **1A** → viết `INVALID_RULES`, `clean_raw`.
3. `s02.clean_and_split()` (B0): làm sạch không học tham số, chia train 2022–2024 / test 2025.
4. **EDA A.2** (chỉ train; trọng tâm môn học, cũng rút insight) → chốt **1B, 1C, 1D** → viết `fit_params`, B1–B4, `make_features`.
5. `s02.run()` (B1–B4, cả hai tập).
6. **EDA B** (chỉ train, sau tiền xử lý) → chốt **1E** (`FEATURES_*`) → `s02.make_abt()`.
7. `s03` → chọn bậc, refit, test một lần, demo.

Không còn vòng chạy hai lượt: quyết định tạo đặc trưng (D4.3–D4.6) đã chốt ở A.2 trước khi chạy `run()`.

---

# Nhóm 1: Bắt buộc

## 1A. Làm sạch không học tham số (B0, `clean_raw`) — EDA A.1

| # | Mã | Cần quyết định | Nhìn vào đâu | Phương án | Mặc định | Chốt |
|---|---|---|---|---|---|---|
| 1 | D0.1 | Khuyết ẩn → NaN: miền hợp lệ từng cột (`INVALID_RULES`) | A1.3: số mốc ≤ 0, giá trị đệm, `system` so với tổng; thời tiết ngoài miền vật lý; cờ lịch | Cột nào, ngưỡng nào | Phụ tải ≤ 0 → NaN; độ ẩm, mây ngoài [0, 100], mưa/bức xạ/gió < 0 → NaN | |
| 2 | D0.2 | Dòng trùng | A1.1, A1.2 | Trùng hoàn toàn: bỏ. Trùng khóa nhưng khác giá trị: giữ dòng đầu / trung bình / báo lỗi | Bỏ trùng hoàn toàn; trùng khóa thì báo lỗi để xem tay | |
| 3 | D0.3 | Kiểu dữ liệu và ranh giới ngày của phụ tải | A1.2: định dạng `timestamp`; mốc 00:00 thuộc ngày nào | Dùng luôn `date` (ngày truy vấn) / suy lại từ `timestamp` | Dùng `date` nếu mỗi ngày là 00:30 → 00:00 hôm sau; không thì suy lại, 00:00 thuộc ngày trước | |
| 4 | D2.5 | Ranh giới ngày của thời tiết (cột `date` cho `weather_clean`) | Kết quả #3; `rain`, `shortwave_radiation` của Open-Meteo là giá trị của giờ liền trước | Ngày lịch 00:00–23:00 / dịch 1 giờ | Cùng quy ước với phụ tải | |
| 5 | D0.4 | Cột nguy cơ: cột có khuyết ở bất kỳ tập nào | A1.4: NaN + khuyết ẩn theo train/test | — | Mọi cột nguy cơ phải có quy tắc điền ở B1/B2 dù train không khuyết | |
| 6 | — | Cách chia train/test | — | — | **Đã chốt:** theo năm, train 2022–2024 (3.288 dòng ngày × vùng), test 2025 (1.095), chia ngay sau B0 | ✔ |

## 1B. Phụ tải và thời tiết (B1, B2) — EDA A.2, chỉ train

| # | Mã | Cần quyết định | Nhìn vào đâu | Phương án | Mặc định | Chốt |
|---|---|---|---|---|---|---|
| 7 | D1.1 | Mốc thiếu, ngày không đủ 48 mốc; cách điền (`fit_params` nếu dùng thống kê) | A2.2: độ dài đoạn khuyết, phân bố khuyết theo mốc/vùng; A2.1: dạng phân phối | Nội suy / điền trung vị hoặc trung bình theo (vùng, mốc) / loại ngày | Nội suy đoạn ngắn (vd ≤ 4 mốc), loại ngày thiếu nhiều (nếu loại ngày thì `assert` số dòng ở B3 phải sửa theo) | |
| 8 | D1.2 | Mốc đột biến / ngoại lệ ở mức 30 phút | A2.1: boxplot, IQR; so với mốc kề, với `system` | Coi là lỗi (→ NaN → D1.1) / giữ | Chỉ coi là lỗi khi có thêm bằng chứng. Cẩn thận vì target là **max**: một mốc lỗi cao thành luôn `peak_mw` | |
| 9 | D1.3 | Gộp ngày: quy tắc khi nhiều mốc cùng max; kiểu `peak_hour` | A2.3 | Mốc đầu / mốc cuối; float 14.5 / chuỗi "14:30" | Mốc đầu tiên, float 14.5 | |
| 10 | D2.1 | Giờ khuyết, ngoại lệ ở điểm × giờ | A2.1, A2.2 | Nội suy theo thời gian trong từng điểm / điền thống kê train / loại | Nội suy trong từng điểm | |
| 11 | D2.2 | Gộp 5 điểm thành vùng | A2.3: độ chênh giữa các điểm trong vùng | Mean / median / trọng số | Mean đều | |
| 12 | D2.3 | Thứ tự gộp | — | Không gian → thời gian / ngược lại | Không gian → thời gian | |
| 13 | D2.4 | `DAILY_AGG_RULES`: thống kê ngày từng biến | A2.3: hình dạng theo giờ | mean / max / min / sum, có thể giới hạn khung giờ ban ngày cho mây, bức xạ | `t_mean`, `t_max`, `t_min`, `at_max`, `rh_mean`, `rain_sum`, `cloud_mean`, `rad_sum`, `wind_mean`. **Các key này cũng là tham số phải nhập tay khi demo** | |

## 1C. Ghép và kiểm tra (B3, B4)

| # | Mã | Cần quyết định | Nhìn vào đâu | Phương án | Mặc định | Chốt |
|---|---|---|---|---|---|---|
| 14 | D3.1 | Kiểu join và xử lý dòng không khớp | Số dòng không khớp trong report | inner / left + assert | left từ `load_daily`, `validate="many_to_one"` với lịch, assert đủ dòng từng tập | |
| 15 | D4.1 | NaN còn lại sau gộp/ghép | `isna().sum()` | Sửa ở B1–B3 / loại dòng / điền theo train | `assert` không còn NaN; có thì quay lại sửa B1–B3 | |
| 16 | D4.2 | Ngoại lệ mức ngày | A2.9: boxplot theo vùng; các ngày bị cờ có phải Tết/lễ không | Chỉ gắn cờ / loại | Gắn cờ 1,5·IQR theo vùng với ngưỡng học trên train; không loại; không dùng cờ làm đặc trưng | |

## 1D. Tạo đặc trưng, mã hóa, biến đổi — chốt ở EDA A.2 (chỉ train)

| # | Mã | Cần quyết định | Nhìn vào đâu | Phương án | Mặc định | Chốt |
|---|---|---|---|---|---|---|
| 17 | D4.3 | Biến đổi biến lệch | A2.1: skewness | Không / `log1p` / căn bậc hai | `log1p` cho `rain_sum` nếu lệch phải mạnh | |
| 18 | D4.4 | Số cặp sin/cos; tương tác vùng × nhiệt độ | A2.5 (mùa vụ), A2.6 (độ dốc theo vùng) | 1 hoặc 2 cặp; có/không tương tác | Vì dùng **một mô hình chung 3 vùng**, nếu A2.6 cho độ dốc khác rõ thì cần tương tác, nếu không mô hình ép 3 vùng chung một đường nhiệt độ | |
| 19 | D4.5 | Dạng `days_before/after_*` | A2.7: `peak_mw` trung bình theo từng giá trị, từng vùng | Số / cờ theo cửa sổ / bỏ | Giữ số nếu đơn điệu, không thì cờ | |
| 20 | D4.6 | Mã hóa `weekday` và thang đo | A2.7, A2.1 | One-Hot / `is_weekend` / sin-cos; `StandardScaler` hay không | One-Hot (bỏ một cột) trong Pipeline, `StandardScaler` cho biến số | |
| 21 | — | Bộ đặc trưng cơ bản | — | — | `t_range`, `doy_sin`, `doy_cos`, `year_idx` cộng các quyết định #17–#20 | |

## 1E. Chọn biến và mô hình — EDA B (chỉ train)

| # | Mã | Cần quyết định | Nhìn vào đâu | Phương án | Mặc định | Chốt |
|---|---|---|---|---|---|---|
| 22 | D5.1 | Bộ biến cuối: điền `FEATURES_NUM`, `FEATURES_POLY`, `FEATURES_CAT` | B2: phương sai, Spearman/Pearson, tương quan giữa biến, ANOVA | — | Khoảng 15, tối thiểu 10 (yêu cầu GV). Chỉ giữ 2 trong 3 của `t_max`, `t_min`, `t_range`. Không dùng cả `is_weekend` và `weekday` One-Hot | |
| 23 | D6.1 (một phần) | Biến nào vào `FEATURES_POLY` | A2.6, B2 | Chỉ 1 biến nhiệt độ / nhiều biến | 1 biến (tương quan mạnh nhất). Nhiều biến thì `PolynomialFeatures` sinh thêm cả tích chéo | |

---

# Nhóm 2: Phụ, quyết định sau

## 2A. Mô hình

| # | Mã | Cần quyết định | Mặc định dùng tạm | Chốt |
|---|---|---|---|---|
| 24 | D6.1 | Danh sách bậc thử và bậc cuối (`DEGREES`, `best_degree`) | Thử `[1, 2, 3, 4]`, chọn bậc nhỏ nhất có lỗi validation gần mức thấp nhất | |
| 25 | — | Độ đo trong `select_degree` | RMSE (MW) | |
| 26 | D6.2 | Log target hay không | Không; xem lại nếu phần dư loe theo giá trị dự đoán | |
| 27 | D6.3 | Hộp đen, ranking | Không làm | |

## 2B. EDA

| # | Cần quyết định | Mặc định dùng tạm | Chốt |
|---|---|---|---|
| 28 | Hình vẽ ở A.1 | Bảng đếm là chính; histogram số mốc/ngày, số giờ/điểm/ngày | |
| 29 | Hình vẽ ở A.2 | Histogram + boxplot từng biến, đường tải theo giờ theo vùng, nhiệt độ theo giờ, đường theo tháng × năm, scatter nhiệt độ–đỉnh theo vùng, cột theo loại ngày, phân bố `peak_hour` | |
| 30 | Hình vẽ ở B | Histogram trước/sau biến đổi, ma trận tương quan | |
| 31 | Số khoảng nhiệt độ cho `pd.cut` | Bước 2°C | |
| 32 | Giữ giả thuyết nào trong H1–H5 | Giữ cả 5, bỏ cái không ra kết quả đáng nói | |
| 33 | Ngưỡng "tương quan quá cao", "phương sai thấp" | \|ρ\| > 0,8; phương sai thấp xét từng biến | |
| 34 | Insight chính đưa vào báo cáo | Viết sau khi có kết quả A.2 | |

## 2C. Chẩn đoán, demo, trình bày

| # | Cần quyết định | Mặc định dùng tạm | Chốt |
|---|---|---|---|
| 35 | Biểu đồ chẩn đoán | Phần dư theo giá trị dự đoán, theo tháng; autocorr bậc 1 theo vùng | |
| 36 | Ví dụ demo `predict_manual` | 1 ngày thường, 1 cuối tuần nóng, 1 ngày Tết | |
| 37 | Dashboard: KPI, 4 biểu đồ giữa, Key Result | Theo Goal–Metric–Key Result trong guideline | |
| 38 | Bố cục báo cáo, slide, phân công | Theo gợi ý A/B/C trong guideline | |

## 2D. Dữ liệu lịch

| # | Cần quyết định | Ghi chú | Chốt |
|---|---|---|---|
| 39 | Có tính nghỉ bù cho **Tết** trùng Chủ nhật không | `compute_substitute_days` hiện chỉ sinh ngày bù cho lễ. Khoản 3 Điều 111 BLLĐ 2019 áp dụng cho **cả lễ và tết**. Giữ như cũ (nêu trong báo cáo là lựa chọn của nhóm) hoặc thêm ngày bù Tết | |
| 40 | Demo cho ngày từ 2026 trở đi | Danh sách lễ trong `make_calendar_features` là của giai đoạn 2022–2025; ngày nghỉ mới (vd 24/11 từ 2026) chưa có. Không ảnh hưởng huấn luyện | |
