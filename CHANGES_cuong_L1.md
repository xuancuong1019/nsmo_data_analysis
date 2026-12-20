# CHANGES(`v2_1_bao` -> `v2_2_cuong`)

## 1. Cấu trúc tài liệu & Kiểm soát quy tắc
- Gom nhóm các tài liệu ngữ cảnh/quy chuẩn vào thư mục `cont/` (`ARCHITECTURE.md`, `CODING_RULES.md`, `DECISIONS.md`, `PROJECT_CONTEXT.md`, `GUIDELINE.tex` / `GUIDELINE.pdf`, `CODEBOOK_RAW_DATA (1).md`, `README_WEATHER_AGG.md`).
- Tạo mới và đồng bộ file **`AGENTS.md`** tại thư mục gốc để kiểm soát quy tắc dự án, coding style (PEP 8), thư viện được phép, nguyên tắc chống rò rỉ dữ liệu và danh mục điểm quyết định (`D0.1`–`D6.3`) theo `cont/` và `CHANGES_bao_L1.md`.

## 2. Thay đổi trong `s02_preprocess.py` và `main.ipynb`
Bổ sung bước gộp bảng ngày ứng viên rộng (`1 ngày × 1 vùng`) ngay sau `clean_raw` và trước `split_train_test` trong B0, đồng thời **giữ nguyên hoàn toàn 3 bảng `*_clean.csv`**:

- **Thêm hàm `count_positive(values)`**: đếm số giờ có giá trị `> 0` (dùng cho `rain_hours`).
- **Khai báo `CANDIDATE_AGG_RULES` (15 biến thời tiết ứng viên rộng)** dựa theo `cont/README_WEATHER_AGG.md` (**không dùng biến trễ `lag`**, **không lọc khung giờ**):
  - `t_max`, `t_min`, `t_mean`, `at_max`, `at_mean`, `rh_mean`, `rh_min`, `rad_sum`, `rad_max`, `rain_sum`, `rain_max`, `rain_hours`, `cloud_mean`, `wind_mean`, `wind_max`.
- **Thêm hàm `build_daily_candidates(tables)`** (pure-style, không sửa trực tiếp 3 bảng `*_clean`):
  - *Phụ tải:* nội suy tuyến tính theo thời gian (`interpolate(method="time", limit=4)`) cho 3 mốc `NaN` rời rạc ở tập `test` (tổng 9 ô = 3 mốc × 3 vùng; xác nhận `peak_mw` không thay đổi và `mean_mw` không bị kéo lệch), sau đó gộp theo `(date, region)` lấy `peak_mw`, `mean_mw`, `peak_hour`.
  - *Thời tiết:* gộp đúng 2 bước **không gian (5 điểm → vùng theo giờ) → thời gian (24 giờ → ngày)** theo `CANDIDATE_AGG_RULES`.
  - *Ghép & kiểm tra:* ghép phụ tải ngày, thời tiết ngày theo `(date, region)` và `calendar_clean` theo `date`; `assert` đủ `4.383` dòng (`1.461 × 3`), không trùng khóa, không còn `NaN`.
- **Cập nhật `clean_and_split()`**: gọi `build_daily_candidates(tables)` trước `split_train_test(tables)` để chia theo năm và ghi thêm `data/interim/{train,test}/daily_candidates.csv`:
  - `data/interim/train/daily_candidates.csv`: `3.288` dòng × `29` cột (`0` `NaN`).
  - `data/interim/test/daily_candidates.csv`: `1.095` dòng × `29` cột (`0` `NaN`).
  - Các file `load_clean.csv`, `weather_clean.csv`, `calendar_clean.csv` giữ nguyên cấu trúc và số dòng như bản `v2_1_bao`.
- **Cập nhật `main.ipynb` (mục 3 — B0)**: cập nhật ghi chú Markdown về việc B0 xuất thêm `daily_candidates.csv`; không thay đổi code mục 1–3.

## 3. Hoàn thiện Section A.2 trong `eda.ipynb` (Quan trọng)
Đã viết đầy đủ code (tuân thủ PEP 8 ≤ 79 ký tự/dòng, vẽ trực tiếp qua `pandas`, không import thư viện cấm, không ghi vào `data/`), chạy ra toàn bộ output trên tập `train` và bổ sung tiêu đề bảng + ô Markdown nhận xét có cấu trúc cho từng mục:

- **Cell nạp dữ liệu**: đọc thêm `daily = train["daily_candidates"].copy()` cùng 3 bảng `*_clean`.
- **A2.1 (Phân bố, ngoại lệ & thang đo — `D1.2`, `D2.1`, `D4.3`, `D4.6`)**:
  - Thêm hàm `iqr_out_pct(s)` và in bảng `describe`, `skew`, `kurt`, `zero_pct`, `max_eq_pct`, `iqr_out_pct` cho phụ tải 30 phút và 7 biến thời tiết, kèm bảng `iqr_out_pct` thời tiết tách theo từng vùng (chứng minh ngoại lệ `IQR` nhiệt độ giảm từ `5.03%` gộp xuống `0.21%–0.47%` theo vùng).
  - Vẽ boxplot phụ tải 30 phút và sửa biểu đồ histogram 7 biến thời tiết sang `DataFrame.hist()` để tách trục bin độc lập từng biến.
- **A2.2 (Khuyết còn lại sau B0 — `D1.1`, `D2.1`)**:
  - Thêm hàm `gap_stats(series)` đếm `NaN`, số đoạn khuyết, độ dài đoạn khuyết lớn nhất và kiểm tra đủ `48` mốc/ngày (`load_clean`), đủ `24` giờ/(điểm, ngày) (`weather_clean`). Xác nhận tập `train` sạch 100% (`0` `NaN`, `0` ngày thiếu mốc/giờ).
- **A2.3 (Hình dạng theo giờ & độ chênh 5 điểm — `D1.3`, `D2.2`, `D2.3`, `D2.4`)**:
  - Vẽ đường phụ tải trung bình theo mốc 30 phút (đỉnh lệch giờ: Nam `15:30`, Trung `16:30`, Bắc `18:00`), nhiệt độ trung bình theo 24 giờ (đỉnh `13h–14h`, biên độ `4.2–5.5°C`), và bảng `point_std` (miền Trung phân hóa không gian gấp ~2 lần Bắc/Nam: `1.45°C` vs `0.64°C` / `0.49°C`).
- **A2.4 (Bảng ngày ứng viên `daily_candidates` — `D4.3`, `D4.6`)**:
  - Dùng trực tiếp `daily` từ `interim/train/daily_candidates.csv`, tạo thêm `t_range = t_max - t_min` (`3.288 × 30`) và in bảng thống kê 16 biến thời tiết mức ngày (`rain_sum` vẫn lệch phải mạnh `skew = 5.00`, `t_range` cân đối `skew = 0.33`).
- **A2.5 (Xu hướng & mùa vụ — `H4`, `H5`, `D4.4`)**:
  - In bảng trung bình theo năm × vùng, tốc độ tăng trưởng `YoY %` (2024 tăng `5.9%–10.2%`) và vẽ biểu đồ đường theo tháng × vùng (đáy chung tháng 1–2 dịp Tết; pha đỉnh lệch giữa 3 miền, Bắc có 2 vùng cao tháng 6–8 và 11–12).
- **A2.6 (Nhiệt độ → đỉnh phụ tải — `H1`, `D4.4`, `D6.1`)**:
  - In bảng và vẽ đường trung bình theo khoảng `t_max` bước `2°C` + biểu đồ `scatter` theo vùng (Nam tăng dốc ~`450 MW/°C`, Trung ~`100 MW/°C`, Bắc đi ngang dưới `31°C` rồi vượt ngưỡng `31–33°C` tăng vọt).
- **A2.7 (Loại ngày, thứ trong tuần & khoảng cách lễ/Tết — `H2`, `D4.5`, `D4.6`)**:
  - In bảng `dt_mean`, `dt_pct`, biểu đồ cột `%` (Tết giảm mạnh nhất ở Nam `-48.6%`, Bắc `-34.6%`, Trung `-28.1%`) và kiểm định **ANOVA (`scipy.stats.f_oneway`) trong từng vùng** (`p = 0.0000` cả 3 miền).
  - In bảng `weekday` (Thứ 7 và Chủ nhật khác biệt rõ; Nam tụt thêm `3.188 MW` xuống Chủ nhật) và 4 bảng `days_before/after_*` (`days_*_tet` đơn điệu `0→5`; `days_*_holiday` chỉ giảm rõ ở mốc `0–1`).
- **A2.8 (Giờ đạt đỉnh — `H3`, chỉ phân tích)**:
  - In bảng `peak_hour` theo `region × season` và vẽ histogram `1x3` bằng `.hist()` (Bắc dịch từ `18:00` đông `std = 0.25` sang `14:30` hè `std = 4.25`; Nam ổn định `15:00–15:30`; phân bố đa đỉnh nên không dự đoán).
- **A2.9 (Ngoại lệ mức ngày — `D4.2`)**:
  - Vẽ boxplot `peak_mw` theo vùng và bảng cờ `1.5*IQR` kèm `n_low`, `n_high`, `n_tet`, `n_holiday`, `n_weekend` (Nam `77/78` đuôi thấp, Bắc `19/22` đuôi thấp, trùng ngày nghỉ → chỉ gắn cờ, không loại).
- **A2.10 (Tương quan sơ bộ & lọc biến cho `DAILY_AGG_RULES` — `D2.4`, `D6.1`)**:
  - In bảng `spearmanr` + `pearsonr` toàn tập (ghi nhận nghịch lý Simpson & `abs_diff` ở `t_max = +0.1435`), bảng Spearman riêng từng vùng, và bảng 15 cặp đa cộng tuyến `|rho| > 0.8`.
- **A2.11 & A2.12**:
  - Điền bảng tổng hợp **13 dòng quyết định (`D0.4`, `D1.1`–`D1.3`, `D2.1`–`D2.4`, `D3.1`, `D4.1`–`D4.6`, `D6.1`)** ở `A2.11` và **5 insight định lượng trả lời `H1`–`H5`** ở `A2.12`.

## 4. Lưu ý
- **Tập con `DAILY_AGG_RULES` (`D2.4`) đề xuất chốt từ EDA A.2**:
  - **Chọn (10 biến):** `t_max`, `t_min`, `t_mean`, `at_max`, `rh_min`, `rad_sum`, `rain_sum`, `rain_hours`, `cloud_mean`, `wind_mean` *(giữ tạm nhóm nhiệt độ để tạo `t_range` ở B4 rồi lọc tiếp ở Section B2)*.
  - **Loại bỏ ngay (5 biến trùng `|rho| > 0.87` và yếu hơn biến đại diện):** `at_mean`, `rad_max`, `rain_max`, `wind_max`, `rh_mean`.
- **Các hạng mục chưa thực hiện ở phiên bản này (việc tiếp theo)**:
  - `s02_preprocess.py`: cần điền các quyết định từ bảng `A2.11` vào `DAILY_AGG_RULES`, `fit_params`, `process_load` (B1), `process_weather` (B2), `merge_tables` (B3), `validate_daily` & `make_features` (B4), rồi chạy `s02.run()` để sinh `data/processed/{train,test}/daily_region.csv`.
  - `eda.ipynb` **Section B (`B0`–`B2`)**: hiện đang giữ khung `# TODO`, sẽ hoàn thiện sau khi có `daily_region.csv` để chốt `FEATURES_*` (`D5.1`) trong `config.py`.
  - `AGENTS.md`: cần bổ sung luồng `build_daily_candidates` / `daily_candidates.csv` và trạng thái hoàn thành A.2 ở đợt đồng bộ tiếp theo.
- **Lưu ý kỹ thuật nhỏ**:
  - Tổng số dòng code toàn repo (không tính dòng trống & comment) hiện ở mức `~920` dòng (riêng `eda.ipynb` ~`223` dòng) — khi cài đặt tiếp `B1–B4`, `Section B` và `dashboard.ipynb` cần viết gọn để giữ ngân sách tổng dự án `<< 1000` dòng.
  - Ở `A2.7`, vì `is_substitute_day` là tập con của `is_holiday` nên bị gộp chung vào nhóm `holiday` khi tạo nhãn `day_type`; ở `A2.6`, thứ tự màu vùng giữa biểu đồ đường (`unstack` theo alphabet) và `scatter` đang khác nhau nhẹ.

