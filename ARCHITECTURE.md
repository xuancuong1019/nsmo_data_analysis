# ARCHITECTURE — Code đồ án dự đoán đỉnh phụ tải điện

> Tổng code **<< 1000 dòng** (dự kiến ~615), mỗi dòng giải thích được.
> Tên biến/hàm là **đề xuất**. Các điểm quyết định (mã `D..`) nhóm tự điền ngay trong module tương ứng; danh sách đầy đủ ở `GUIDELINE.tex` mục "Các quyết định theo giai đoạn".

## 1. Cấu trúc thư mục

```
project/
├── config.py            # hằng số toàn cục: ngày, đường dẫn, API, điểm thời tiết, danh sách biến mô hình
├── s01_raw_data.py      # API NSMO + Open-Meteo + biến lịch nghỉ          -> data/raw
├── s02_preprocess.py    # làm sạch, gộp, ghép, tạo đặc trưng, ABT         -> data/interim, data/processed
├── s03_model.py         # Pipeline hồi quy, chọn mô hình, lưu, demo predict -> models/
├── main.ipynb           # điều phối: thu thập -> tiền xử lý (hiển thị báo cáo) -> ABT -> mô hình -> demo
├── eda.ipynb            # (không đánh số) Section A: EDA lần 1 (raw). Section B: EDA lần 2 (processed)
├── dashboard.ipynb      # dashboard Goal - Metric - Key Result
├── data/
│   ├── raw/             # L0 bất biến, chỉ s01 ghi
│   ├── cache/           # JSON theo ngày (NSMO) / theo (điểm, năm) (thời tiết)
│   ├── interim/         # L1 sản phẩm trung gian từng bước của s02
│   └── processed/       # L2 daily_region.csv, abt.csv
└── models/              # model.joblib
```

## 2. Luồng dữ liệu và ranh giới giữa các tầng

### 2.1 Ba tầng dữ liệu
| Tầng | Thư mục | Ai ghi | Ai đọc | Quy tắc |
|---|---|---|---|---|
| L0 raw | `data/raw` | `s01` | `s02`, **EDA lần 1** | Bất biến; không sửa tay, không sửa bằng code |
| L1 interim | `data/interim` | `s02.run()` | bước sau của `s02`, **EDA lần 2** (khi so sánh lựa chọn gộp) | Ghi ra đĩa mọi bảng mà bước sau hoặc EDA đọc; bảng chỉ dùng trong một hàm giữ trong bộ nhớ |
| L2 processed | `data/processed` | `s02` | **EDA lần 2**, `s03`, dashboard | `daily_region.csv` (ứng viên đầy đủ), `abt.csv` (khóa `date`, `region` + target + biến đã chọn) |

### 2.2 Mức chi tiết (granularity) của từng bảng
| Bảng | Mỗi dòng là | Số dòng | Ghi chú |
|---|---|---|---|
| `load_raw` | 1 mốc 30 phút (cột MB, MT, MN, HT) | 70.128 | 1461 ngày × 48 mốc |
| `weather_raw` | 1 điểm × 1 giờ | 525.960 | 15 điểm × 35.064 giờ |
| `calendar_raw` | 1 ngày | 1.461 | cùng cho 3 vùng |
| `load_daily` | 1 ngày × 1 vùng | 4.383 | sau làm sạch + gộp 30 phút -> ngày |
| `weather_region_hourly` | 1 vùng × 1 giờ | 105.192 | sau làm sạch + gộp 5 điểm -> vùng |
| `weather_region_daily` | 1 ngày × 1 vùng | 4.383 | gộp giờ -> ngày |
| `merged` | 1 ngày × 1 vùng | 4.383 | `load_daily` + `weather_region_daily` + lịch; kiểm tra khóa |
| `daily_region` | 1 ngày × 1 vùng | 4.383 | sau kiểm tra bảng ngày + tạo đặc trưng |
| `abt` | 1 ngày × 1 vùng | 4.383 | khóa `date`, `region` + `peak_mw` + các biến đã chọn |

### 2.3 Tên file và tên cột raw
Tên cuối cùng được đặt ngay lúc tải ở `s01`; **không có bước đổi tên ở các bước sau**. Tên file = tên bảng ở mọi tầng.

| File raw | Cột |
|---|---|
| `load_raw.csv` | `date` (ngày truy vấn), `timestamp`, `north`, `central`, `south`, `system` (MW) |
| `weather_raw.csv` | `region` (`north`, `central`, `south`), `point`, `timestamp`, 7 biến thời tiết theo tên Open-Meteo |
| `calendar_raw.csv` | `date`, `is_holiday`, `is_substitute_day`, `is_tet`, `days_before/after_holiday`, `days_before/after_tet`, `weekday`, `is_weekend` |

Khóa JSON của NSMO ứng với từng cột khai báo ở `config.NSMO_FIELDS`, dùng khi dựng bảng lúc tải.

### 2.4 Sơ đồ luồng (mỗi dòng: bước, bảng vào -> bảng ra)

```
B1   load_raw                                  -> load_daily
B2a  weather_raw                               -> weather_region_hourly
B2b  weather_region_hourly                     -> weather_region_daily
B3   load_daily + weather_region_daily
     + calendar_raw                            -> merged
B4   merged                                    -> daily_region
B5   daily_region (cot da chon sau EDA B)      -> abt
```

EDA Section A đọc `load_raw`, `weather_raw`, `calendar_raw`. EDA Section B đọc `daily_region` (và interim khi cần so sánh). Mô hình đọc `abt`. Thứ tự tổng thể: **làm sạch từng nguồn ở mức raw -> gộp từng nguồn về (ngày, vùng) -> ghép -> tạo đặc trưng -> ABT**.

### 2.5 Nguyên tắc chung (áp dụng cho mọi bước)
1. **Làm sạch chính ở mức raw, trước khi gộp và ghép**: mỗi nguồn được làm sạch ở độ chi tiết gốc (mốc 30 phút; điểm × giờ), sau đó gộp về (ngày, vùng), rồi mới ghép. Khuyết/ngoại lệ ở mốc 30 phút hoặc giờ bị che mờ sau khi gộp thành max/mean. Ở mức ngày × vùng chỉ còn kiểm tra (`assert`) và gắn cờ ngoại lệ, không phải nơi làm sạch chính.
2. **Biến đổi không học tham số từ dữ liệu** (log, sin/cos, cờ, tỉ lệ, gộp) nằm ở `s02`; **biến đổi học tham số** (`StandardScaler`, One-Hot, điền theo thống kê) nằm trong Pipeline (`fit` trên train); nếu `s02` cần điền theo thống kê thì tính trên 2022–2024.
3. Raw bất biến; mọi thứ sau raw sinh ra bằng code, chạy lại được.
4. EDA không sửa dữ liệu, không ghi vào `data/`. Cần đổi xử lý -> sửa `s02` rồi chạy lại `run()` (CRISP-DM lặp).
5. **Phạm vi dữ liệu cho quyết định:** mọi quyết định tạo và chọn đặc trưng (D4.3–D4.5, D5.1, D6.x) chỉ dùng 2022–2024 (`dev`); năm 2025 giữ làm tập test. Kiểm tra chất lượng dữ liệu (EDA Section A) và phân tích mô tả được dùng toàn bộ dữ liệu.
6. Mỗi bước của `s02` trả về **báo cáo số đếm**; code không in nhận định hay insight.

## 3. Nhiệm vụ từng file

### `config.py` (~35 dòng)
`START_DATE`, `END_DATE`, `RAW_DIR/INTERIM_DIR/PROCESSED_DIR/CACHE_DIR/MODEL_DIR`, URL/headers NSMO, URL/model/timezone Open-Meteo, `WEATHER_POINTS`, `WEATHER_VARS`, `NSMO_FIELDS`, `REGIONS`, `HOLIDAY_CAP`, `TET_CAP`, `TEST_YEAR=2025`, `TARGET="peak_mw"`, `KEY_COLS=["date","region"]`, đường dẫn `LOAD_RAW`, `WEATHER_RAW`, `CALENDAR_RAW`. Sau EDA lần 2 thêm `FEATURES_NUM`, `FEATURES_CAT`, `FEATURES_POLY` (chưa chốt).
Quy tắc xử lý riêng của một bước (cách gộp, ngưỡng...) **không** để ở đây mà viết trong chính hàm của bước đó.

### `s01_raw_data.py` (~130 dòng)
| Hàm | Nhiệm vụ |
|---|---|
| `has_data(data, keys)` | kiểm tra JSON có dữ liệu không rỗng tại chuỗi khóa `keys` |
| `fetch_cached(url, params, file_cache, keys, headers=None, verify=True)` | dùng chung cho cả hai API: có cache hợp lệ thì đọc, chưa có thì gọi (thử lại 3 lần, chờ khi 429); **chỉ cache khi payload có dữ liệu tại `keys`** (API có thể trả 200 kèm lỗi); nghỉ giữa các lần gọi thật |
| `fetch_load(start, end)` | lặp từng ngày, trả bảng 30 phút `date`, `timestamp`, `north`, `central`, `south`, `system` |
| `fetch_weather(start, end, points)` | lặp từng (điểm, năm), trả bảng giờ với cột `region`, `point`, `timestamp` + 7 biến |
| `compute_substitute_days(...)`, `make_calendar_features(start, end)` | biến lịch (10 cột theo codebook); `make_calendar_features` dùng được cho một ngày bất kỳ (demo predict) |

Ghi 3 CSV raw bằng `to_csv` trong `main.ipynb`.

### `s02_preprocess.py` (~150 dòng) — một module, các hàm theo bước
`report` là dict `{mô tả việc đã làm: số}` chỉ gồm số đếm tính từ dữ liệu. Kiểu trả về: `process_load`, `merge_tables`, `validate_daily` -> `(DataFrame, report)`; `process_weather` -> `(dict tên bảng -> DataFrame, report)`; `make_features` -> `DataFrame`; `make_abt` -> `report`. `run()` lo đọc/ghi đĩa, nối các bước, trả dict báo cáo theo bước cho `main`.

Hằng số riêng của module (nhóm sửa tại đây): `DAILY_AGG_RULES` (cột ngày -> (biến theo giờ, hàm gộp)), (sẽ thêm ngưỡng vật lý của biến thời tiết khi chốt D2.1, hệ số IQR khi chốt D4.2).

| Bước | Hàm | Đọc | Ghi | Việc làm (mức nào) |
|---|---|---|---|---|
| B1 | `process_load(load_raw)` | `load_raw` (30 phút) | `load_daily` | **Mức 30 phút:** chuẩn kiểu thời gian, bỏ trùng, xử lý mốc thiếu và giá trị <= 0 (D1.1, D1.2), kiểm tra HT. Đổi dạng dài (`region`, `load_mw`). **Gộp -> ngày** theo `date` (mốc 00:00 thuộc ngày trước): `peak_mw`, `peak_hour`, `mean_mw` (D1.3) |
| B2 | `process_weather(weather_raw)` | `weather_raw` (điểm × giờ) | `weather_region_hourly`, `weather_region_daily` | **Mức điểm × giờ:** bỏ trùng, xử lý khuyết, loại giá trị ngoài miền vật lý (D2.1). **Gộp không gian:** 5 điểm -> vùng theo giờ (D2.2). **Gộp thời gian:** giờ -> ngày theo `DAILY_AGG_RULES` (D2.3, D2.4) |
| B3 | `merge_tables(load_daily, weather_daily, calendar_raw)` | `load_daily`, `weather_region_daily`, `calendar_raw` | `merged` | Ghép theo (`date`, `region`), lịch ghép theo `date`; `assert` đúng 4.383 dòng, khóa không trùng, đếm dòng không khớp |
| B4 | `validate_daily(df)` rồi `make_features(df)` | `merged` | `daily_region` | **Mức ngày × vùng, chỉ kiểm tra:** `assert` không còn NaN, khóa (`date`, `region`) không trùng; gắn cờ ngoại lệ theo IQR trong vùng, không sửa/loại (D4.1, D4.2). Sau đó tạo đặc trưng: `doy_sin`, `doy_cos`, `year_idx`, biến đổi lệch, tương tác... (D4.3–D4.5) |
| B5 | `make_abt()` | `daily_region` | `abt` | Chọn cột theo `config` (sau EDA lần 2): `KEY_COLS` + `TARGET` + `FEATURES_*` (D5.1); hàm tự `assert` không khai báo trùng và không dùng `date`, `peak_mw`, `peak_hour`, `mean_mw` làm đặc trưng |

`make_features(df)` được gọi cả trong B4 lẫn trong `predict_manual` (s03), nên mọi biến đổi không học tham số đặt hết trong hàm này để demo dùng đúng cách tạo biến như lúc huấn luyện. Ràng buộc để hai đường gọi cho cùng kết quả: kết quả mỗi dòng chỉ phụ thuộc dòng đó (không mean/quantile/shift trên nhiều dòng); không đọc `peak_mw`, `peak_hour`, `mean_mw`; biến theo vùng tạo bằng vòng lặp trên `REGIONS`, không dùng `get_dummies`.

Cột ứng viên: `date`, `region`, `peak_mw`, (`peak_hour`, `mean_mw` chỉ để phân tích); thời tiết ngày lấy trực tiếp từ phép gộp (`t_mean`, `t_max`, `t_min`, `at_max`, `rh_mean`, `rain_sum`, `cloud_mean`, `rad_sum`, `wind_mean`: theo `DAILY_AGG_RULES`, cũng là bộ tham số thời tiết của `predict_manual`); thời tiết tính trong `make_features`: `t_range` = `t_max` − `t_min` (việc loại bớt một trong `t_max`, `t_min`, `t_range` khỏi mô hình quyết ở D5.1); lịch (`is_holiday`, `is_substitute_day`, `is_tet`, `days_before/after_holiday`, `days_before/after_tet`, `weekday`, `is_weekend`); thời gian (`doy_sin`, `doy_cos`, `year_idx`).

Lý do gom một file: tổng ~150 dòng, các bước chia sẻ hằng số và báo cáo. Nếu số dòng vượt ~220 do các quyết định xử lý, tách theo ranh giới bước thành `s02a_clean_merge.py` (B1–B3) và `s02b_features.py` (B4–B5).

### `s03_model.py` (~90 dòng) — đọc `abt.csv`
| Hàm | Nhiệm vụ |
|---|---|
| `make_pipeline(degree)` | `ColumnTransformer`: biến nhiệt độ -> `StandardScaler` -> `PolynomialFeatures(degree, include_bias=False)`; biến số còn lại -> `StandardScaler`; `region`, `weekday` -> `OneHotEncoder(drop="first", handle_unknown="ignore")`; rồi `LinearRegression` |
| `evaluate(y, y_hat)` | MAE, RMSE, MAPE, R² |
| `select_degree(dev, degrees)` | k-fold theo năm trên 2022–2024 (k = 3); trả DataFrame index `degree`, đúng 2 cột `train`, `val`, cùng **một** độ đo và đơn vị, trung bình các fold (để vẽ chung một trục y) |
| `save_model(model)` / `load_model()` | `joblib` |
| `predict_manual(model, date, region, **weather)` | dựng 1 dòng: biến thời tiết nhập tay + `make_calendar_features(date, date)` (s01) + `make_features` (s02), rồi `model.predict` |

Giữ riêng test 2025 -> chọn bậc trên 2022–2024 -> refit trên 2022–2024 -> đánh giá test **một lần**. Hộp đen/ranking: chưa làm.

### `main.ipynb` (~60 dòng code) — điều phối
1. Thu thập (`s01`) -> ghi 3 CSV raw.
2. (Markdown) trỏ tới `eda.ipynb` Section A; các quyết định tiền xử lý được viết vào `s02`.
Chạy 2 lượt: lượt 1 để có `daily_region.csv` cho EDA B; sau khi chốt D4.3–D4.5 phải chạy lại `s02.run()` rồi mới `s02.make_abt()`.

3. `report = s02.run()` -> hiển thị bảng báo cáo từng bước (số đọc, số bỏ, số xử lý, số dòng sau gộp...).
4. (Markdown) trỏ tới `eda.ipynb` Section B; kết quả chọn biến ghi vào `config`.
5. `s02.make_abt()` -> hiển thị báo cáo ABT.
6. Mô hình: `select_degree`, đánh giá test, chẩn đoán phần dư (`df.plot`), lưu.
7. Demo `predict_manual` với số nhập tay.

### `eda.ipynb` (~120 dòng code, không đánh số) — không sửa, không ghi dữ liệu
**Section A — EDA lần 1 (đọc `data/raw`)**: A1 cấu trúc từng nguồn (`shape`, `dtypes`, `info`); A2 chất lượng (NSMO: số mốc/ngày, trùng, khuyết, <= 0, HT so với tổng, mốc 00:00; thời tiết: giờ/điểm/ngày, khuyết, giá trị ngoài miền vật lý, trùng; lịch: kiểm tra cờ); A3 phân bố từng biến ở mức thô (`describe`, độ lệch, histogram, boxplot theo IQR); A4 hình dạng theo giờ trong ngày (đường cong tải trung bình theo mốc và vùng; nhiệt độ trung bình theo giờ) làm cơ sở chọn cách gộp; A5 bảng "vấn đề -> quyết định (D..)" do nhóm điền (markdown).
**Section B — EDA lần 2 (đọc `data/processed/daily_region.csv`, đọc `interim` khi cần so sánh các lựa chọn gộp)**: B0 tổng quan bảng, phân bố target theo vùng; B1 xu hướng và mùa vụ (H4, H5); B2 nhiệt độ -> đỉnh phụ tải theo vùng (H1); B3 loại ngày + ANOVA (H2) (phần nào dùng để chốt D4.3–D4.5 thì tính trên `dev`); B4 giờ đạt đỉnh (H3); B5 chọn đặc trưng **chỉ trên 2022–2024**: phương sai thấp, Spearman và Pearson với target (có p-value qua `scipy.stats`), tương quan giữa các biến, ANOVA theo từng vùng; B6 insight (markdown).

### `dashboard.ipynb` (~30 dòng code)
Đọc `daily_region.csv` và mô hình; lưới `plt.subplots`, vẽ bằng `df.plot(ax=...)`; bố cục Goal - Metric - Key Result.

## 4. Thư viện và lý do
| Thư viện | Dùng ở | Lý do |
|---|---|---|
| `requests` | s01 | gọi API |
| `pandas`, `numpy` | tất cả | xử lý bảng, vẽ qua `df.plot` |
| `lunar_vn` | s01 | đổi lịch âm sang dương |
| `scikit-learn` | s03 | `Pipeline`, `ColumnTransformer`, `StandardScaler`, `PolynomialFeatures`, `OneHotEncoder`, `LinearRegression`, `metrics` |
| `scipy.stats` | eda | `spearmanr`, `pearsonr`, `f_oneway` (lấy p-value) |
| `joblib` | s03 | lưu/nạp Pipeline |
| `matplotlib` | dashboard | ngoại lệ có lý do: `df.plot` vốn chạy trên matplotlib; dashboard import `pyplot` chỉ để ghép nhiều biểu đồ vào một lưới `subplots` |

Không dùng: seaborn, plotly, statsmodels.

## 5. Quy ước code
- **Tên tiếng Anh**: hàm, biến, hằng số, tên cột và giá trị phân loại do code của nhóm tạo ra đều đặt bằng tiếng Anh; `snake_case` cho hàm/biến/cột (vd `process_load`, `peak_mw`), `UPPER_CASE` cho hằng số (vd `TEST_YEAR`). Cột raw cũng dùng tên cuối cùng, đặt ngay lúc tải (mục 2.3). Comment và docstring không bắt buộc tiếng Anh.
- Hằng số toàn cục ở `config.py`; quy tắc riêng của một bước ở đầu hoặc trong hàm của bước đó.
- Chỉ viết hàm khi dùng lại ≥ 2 lần hoặc là một bước được notebook/module khác gọi; không bọc hàm không tham số chỉ gọi một lần.
- Mỗi hàm có 1 dòng docstring nêu **cơ sở**.
- **Không in nhận định hay insight trong code**: chỉ in số liệu tính từ dữ liệu (đếm, tỉ lệ, hệ số, p-value). Nhận định do nhóm viết ở ô markdown sau khi đọc kết quả.
- Báo cáo của `s02`: mỗi mục là một việc đã làm kèm số (vd "dòng trùng bị bỏ", "ô nội suy", "dòng sau gộp"), tính từ dữ liệu, không hardcode.
- Biểu đồ: `df.plot()` / `Series.plot()`; không import thư viện chỉ để vẽ (ngoại lệ duy nhất: `matplotlib.pyplot` ở `dashboard.ipynb` để tạo lưới; nếu giảng viên hiểu quy định chặt hơn thì bỏ lưới, mỗi biểu đồ một ô notebook).
- Điểm nối giữa các bước kiểm tra bằng `assert` (số dòng, khóa không trùng, không còn NaN).

## 6. Ngân sách dòng code (dự kiến)
`config` 35 + `s01` 130 + `s02` 150 + `s03` 90 + `main` 60 + `eda` 120 + `dashboard` 30 = **~615 dòng**.

## 7. Việc còn mở (điền khi có kết quả EDA, mã `D..` xem guideline)
- D1.x, D2.x: xử lý khuyết/ngoại lệ và cách gộp từng biến (sau EDA lần 1).
- D4.x, D5.1: xử lý bảng ngày, đặc trưng tạo thêm, bộ biến cuối (sau EDA lần 2).
- D6.x: bậc đa thức, biến nào đưa vào đa thức, log target, hộp đen/ranking.
- Đã quyết định: không dự đoán giờ đạt đỉnh; `peak_hour` chỉ dùng phân tích.
