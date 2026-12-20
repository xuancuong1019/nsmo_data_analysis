# ARCHITECTURE — Code đồ án dự đoán đỉnh phụ tải điện

> Tổng code **<< 1000 dòng** (dự kiến ~650), mỗi dòng giải thích được.
> Tên biến/hàm là **đề xuất**. Các điểm quyết định (mã `D..`) nhóm tự điền ngay trong module tương ứng; danh sách đầy đủ ở `DECISIONS.md` và `GUIDELINE.tex`.
> Ba notebook (`main`, `eda`, `dashboard`) lưu dạng `.py` với ô `# %%`; mở trực tiếp bằng VS Code hoặc đổi sang `.ipynb` bằng `jupytext --to ipynb`.

## 1. Cấu trúc thư mục

```
project/
├── config.py            # hằng số toàn cục: ngày, đường dẫn, API, điểm thời tiết, danh sách biến mô hình
├── s01_raw_data.py      # API NSMO + Open-Meteo + biến lịch nghỉ          -> data/raw
├── s02_preprocess.py    # B0 làm sạch + chia train/test; B1-B4 xử lý; B5 ABT -> data/interim, data/processed
├── s03_model.py         # Pipeline hồi quy, chọn mô hình, lưu, demo predict -> models/
├── main.py              # điều phối: thu thập -> B0 -> B1-B4 (hiển thị báo cáo) -> ABT -> mô hình -> demo
├── eda.py               # Section A.1 (raw), A.2 (interim/train), B (processed/train)
├── dashboard.py         # dashboard Goal - Metric - Key Result
├── data/
│   ├── raw/             # L0 bất biến, chỉ s01 ghi
│   ├── cache/           # JSON theo ngày (NSMO) / theo (điểm, năm) (thời tiết)
│   ├── interim/         # L1, chia train/ và test/: sản phẩm trung gian từng bước
│   └── processed/       # L2, chia train/ và test/: daily_region.csv, abt.csv
└── models/              # model.joblib
```

## 2. Luồng dữ liệu và ranh giới giữa các tầng

### 2.1 Ba tầng dữ liệu, hai tập
| Tầng | Thư mục | Ai ghi | Ai đọc | Quy tắc |
|---|---|---|---|---|
| L0 raw | `data/raw` | `s01` | `s02.clean_and_split`, **EDA A.1** | Bất biến; toàn bộ 2022–2025 |
| L1 interim | `data/interim/{train,test}` | `s02` | bước sau của `s02`, **EDA A.2** (chỉ `train`) | Từ đây dữ liệu đã chia: train = 2022–2024, test = 2025 |
| L2 processed | `data/processed/{train,test}` | `s02` | **EDA B** (chỉ `train`), `s03`, dashboard | `daily_region.csv` (ứng viên đầy đủ), `abt.csv` (khóa `date`, `region` + target + biến đã chọn) |

### 2.2 Mức chi tiết (granularity) của từng bảng
| Bảng | Mỗi dòng là | Train | Test | Ghi chú |
|---|---|---|---|---|
| `load_raw` | 1 mốc 30 phút (cột `north`, `central`, `south`, `system`) | — | — | 70.128 dòng (1461 ngày × 48), chưa chia |
| `weather_raw` | 1 điểm × 1 giờ | — | — | 525.960 dòng (15 điểm × 35.064 giờ), chưa chia |
| `calendar_raw` | 1 ngày | — | — | 1.461 dòng, chưa chia |
| `load_clean` | 1 mốc 30 phút | ≤ 52.608 | ≤ 17.520 | sau B0 (bỏ trùng, khuyết ẩn → NaN) |
| `weather_clean` | 1 điểm × 1 giờ | ≤ 394.560 | ≤ 131.400 | sau B0, có thêm `date` |
| `calendar_clean` | 1 ngày | 1.096 | 365 | |
| `load_daily` | 1 ngày × 1 vùng | 3.288 | 1.095 | B1 |
| `weather_region_hourly` | 1 vùng × 1 giờ | 78.912 | 26.280 | B2a |
| `weather_region_daily` | 1 ngày × 1 vùng | 3.288 | 1.095 | B2b |
| `merged`, `daily_region`, `abt` | 1 ngày × 1 vùng | 3.288 | 1.095 | tổng 4.383 |

### 2.3 Tên file và tên cột raw
Tên cuối cùng được đặt ngay lúc tải ở `s01`; **không có bước đổi tên ở các bước sau**. Tên file = tên bảng ở mọi tầng.

| File raw | Cột |
|---|---|
| `load_raw.csv` | `date` (ngày truy vấn), `timestamp`, `north`, `central`, `south`, `system` (MW) |
| `weather_raw.csv` | `region` (`north`, `central`, `south`), `point`, `timestamp`, 7 biến thời tiết theo tên Open-Meteo |
| `calendar_raw.csv` | `date`, `is_holiday`, `is_substitute_day`, `is_tet`, `days_before/after_holiday`, `days_before/after_tet`, `weekday`, `is_weekend` |

Khóa JSON của NSMO ứng với từng cột khai báo ở `config.NSMO_FIELDS`.

### 2.4 Sơ đồ luồng (mỗi dòng: bước, bảng vào -> bảng ra)

```
        EDA A.1 đọc load_raw, weather_raw, calendar_raw (toàn bộ)
B0   load_raw, weather_raw, calendar_raw       -> *_clean -> chia train / test
        EDA A.2 đọc interim/train (*_clean)
B1   load_clean                                -> load_daily
B2a  weather_clean                             -> weather_region_hourly
B2b  weather_region_hourly                     -> weather_region_daily
B3   load_daily + weather_region_daily
     + calendar_clean                          -> merged
B4   merged                                    -> daily_region
        EDA B đọc processed/train/daily_region
B5   daily_region (cột chọn sau EDA B)         -> abt
```
B1–B4 chạy cho cả hai tập; tham số học từ train (`fit_params`) rồi áp cho test. Mô hình đọc `abt` train để chọn bậc và fit, đọc `abt` test đúng một lần.

### 2.5 Nguyên tắc chung (áp dụng cho mọi bước)
1. **Hai loại làm sạch.** (a) *Không học tham số*, dựa vào cấu trúc: kiểu, bỏ trùng, khuyết ẩn → NaN. Làm ở B0 trước khi chia, cơ sở là EDA A.1. (b) *Học tham số từ dữ liệu*: điền theo thống kê, ngưỡng ngoại lệ. Làm ở B1–B4 với tham số học trên train (`fit_params`), áp nguyên cho test.
2. **Chia train/test ngay sau B0**, theo năm, không xáo trộn. Mọi EDA dẫn đến quyết định (A.2, B) chỉ đọc train. Ngoại lệ: A.1 đếm khuyết/định dạng trên toàn bộ để nhận diện **cột nguy cơ** (cột có khuyết ở test dù train không có, vẫn phải có quy tắc xử lý); EDA B0 đếm dòng test.
3. **Làm sạch chính ở mức raw, trước khi gộp và ghép** (mốc 30 phút; điểm × giờ), vì khuyết/ngoại lệ bị che mờ sau khi gộp thành max/mean. Ở mức ngày × vùng chỉ còn kiểm tra (`assert`) và gắn cờ ngoại lệ.
4. **Biến đổi không học tham số** (log, sin/cos, cờ, tỉ lệ, gộp) nằm ở `s02.make_features`; **biến đổi học tham số** (`StandardScaler`, One-Hot) nằm trong Pipeline (`fit` trên train); điền/ngưỡng học ở `s02.fit_params` trên train.
5. Raw bất biến; mọi thứ sau raw sinh ra bằng code, chạy lại được.
6. EDA không sửa dữ liệu, không ghi vào `data/`. Cần đổi xử lý -> sửa `s02` rồi chạy lại (CRISP-DM lặp). Quyết định tạo đặc trưng (D4.x) chốt ở A.2 nên không còn vòng chạy hai lượt; EDA B chỉ chọn biến.
7. Mỗi bước của `s02` trả về **báo cáo số đếm**; code không in nhận định hay insight.
8. Test 2025 chỉ dùng một lần ở cuối để đánh giá.

## 3. Nhiệm vụ từng file

### `config.py` (~45 dòng)
`START_DATE`, `END_DATE`, `TEST_YEAR=2025`, `SPLITS=("train","test")`, `RAW_DIR/INTERIM_DIR/PROCESSED_DIR/CACHE_DIR/MODEL_DIR`, URL/headers NSMO, `NSMO_FIELDS`, URL/model/timezone Open-Meteo, `WEATHER_POINTS`, `WEATHER_VARS`, `REGIONS`, `HOLIDAY_CAP`, `TET_CAP`, `TARGET="peak_mw"`, `KEY_COLS=["date","region"]`, `LOAD_RAW`, `WEATHER_RAW`, `CALENDAR_RAW`. Sau EDA B thêm `FEATURES_NUM`, `FEATURES_CAT`, `FEATURES_POLY`; `ALL_FEATURES` là tổng ba danh sách.
Quy tắc xử lý riêng của một bước (cách gộp, ngưỡng...) **không** để ở đây mà viết trong chính hàm của bước đó.

### `s01_raw_data.py` (~140 dòng)
| Hàm | Nhiệm vụ |
|---|---|
| `has_data(data, keys)` | kiểm tra JSON có dữ liệu không rỗng tại chuỗi khóa `keys` |
| `fetch_cached(url, params, file_cache, keys, headers=None, verify=True)` | dùng chung cho cả hai API: có cache hợp lệ thì đọc, chưa có thì gọi (thử lại 3 lần, chờ khi 429); **chỉ cache khi payload có dữ liệu tại `keys`**; nghỉ giữa các lần gọi thật |
| `fetch_load(start, end)` | lặp từng ngày, trả bảng 30 phút `date`, `timestamp`, `north`, `central`, `south`, `system` |
| `fetch_weather(start, end, points)` | lặp từng (điểm, năm), trả bảng giờ `region`, `point`, `timestamp` + 7 biến |
| `compute_substitute_days(...)`, `make_calendar_features(start, end)` | biến lịch (10 cột); `make_calendar_features` dùng được cho một ngày bất kỳ (demo predict) |

Ghi 3 CSV raw bằng `to_csv` trong `main`.

### `s02_preprocess.py` (~190 dòng, phần lớn là TODO) — một module, các hàm theo bước
`report` là dict `{mô tả việc đã làm: số}` chỉ gồm số đếm tính từ dữ liệu. Kiểu trả về: `clean_raw` -> `(dict bảng, report)`; `process_load`, `merge_tables`, `validate_daily` -> `(DataFrame, report)`; `process_weather` -> `(dict bảng, report)`; `fit_params` -> `dict`; `make_features` -> `DataFrame`; `clean_and_split` -> `report`; `make_abt` -> `{split: report}`. `load_interim(split)` đọc các bảng interim một tập.

Hằng số riêng của module (nhóm sửa tại đây): `INVALID_RULES` (miền hợp lệ từng cột, D0.1), `DAILY_AGG_RULES` (cột ngày -> (biến giờ, hàm gộp), D2.4); sau này thêm hệ số IQR khi chốt D4.2.

| Bước | Hàm | Đọc | Ghi | Việc làm (mức nào) |
|---|---|---|---|---|
| B0 | `clean_raw` + `split_train_test`, gọi qua `clean_and_split()` | `load_raw`, `weather_raw`, `calendar_raw` (toàn bộ) | `interim/{train,test}/*_clean` | **Không học tham số, theo EDA A.1:** chuẩn kiểu thời gian (xác định `date`, mốc 00:00 thuộc ngày trước), bỏ trùng, khuyết ẩn → NaN theo `INVALID_RULES`, đếm NaN từng cột (cột nguy cơ). Chia theo năm |
| — | `fit_params(train)` | `*_clean` train | (trong bộ nhớ) | Học trên train: giá trị điền khuyết, ngưỡng ngoại lệ |
| B1 | `process_load(load, params)` | `load_clean` (30 phút) | `load_daily` | **Mức 30 phút:** đối chiếu `system`, đổi dạng dài (`region`, `load_mw`), xử lý mốc thiếu và ngoại lệ (D1.1, D1.2). **Gộp → ngày:** `peak_mw`, `peak_hour`, `mean_mw` (D1.3) |
| B2 | `process_weather(weather, params)` | `weather_clean` (điểm × giờ) | `weather_region_hourly`, `weather_region_daily` | **Mức điểm × giờ:** khuyết, ngoại lệ (D2.1). **Gộp không gian:** 5 điểm → vùng theo giờ (D2.2). **Gộp thời gian:** giờ → ngày theo `DAILY_AGG_RULES` (D2.3, D2.4) |
| B3 | `merge_tables(load_daily, weather_daily, calendar)` | `load_daily`, `weather_region_daily`, `calendar_clean` | `merged` | Ghép theo (`date`, `region`), lịch theo `date`; `assert` đủ dòng (số ngày × 3), khóa không trùng, đếm dòng không khớp (D3.1) |
| B4 | `validate_daily(df, params)` rồi `make_features(df)` | `merged` | `daily_region` | **Mức ngày × vùng, chỉ kiểm tra:** `assert` không NaN, khóa không trùng; cờ ngoại lệ theo ngưỡng IQR từ train (D4.1, D4.2). Sau đó tạo đặc trưng đã chốt ở A.2 (D4.3–D4.6) |
| B5 | `make_abt()` | `daily_region` (cả hai tập) | `abt` (cả hai tập) | Chọn cột theo `config` (sau EDA B): `KEY_COLS` + `TARGET` + `FEATURES_*` (D5.1); `assert` không khai báo trùng và không dùng `date`, `peak_mw`, `peak_hour`, `mean_mw` làm đặc trưng |

`run()` đọc interim, gọi `fit_params` trên train, chạy B1–B4 cho từng tập, ghi interim và `daily_region`, trả dict báo cáo theo bước. Cần chạy `clean_and_split()` trước.

`make_features(df)` được gọi cả trong B4 lẫn trong `predict_manual` (s03), nên mọi biến đổi không học tham số đặt hết trong hàm này. Ràng buộc: kết quả mỗi dòng chỉ phụ thuộc dòng đó; không đọc `peak_mw`, `peak_hour`, `mean_mw`; biến theo vùng tạo bằng vòng lặp trên `REGIONS`, không dùng `get_dummies`.

Cột ứng viên: `date`, `region`, `peak_mw`, (`peak_hour`, `mean_mw` chỉ để phân tích); thời tiết ngày lấy từ phép gộp theo `DAILY_AGG_RULES` (dự kiến `t_mean`, `t_max`, `t_min`, `at_max`, `rh_mean`, `rain_sum`, `cloud_mean`, `rad_sum`, `wind_mean`; cũng là tham số thời tiết của `predict_manual`); thời tiết tính trong `make_features`: `t_range` = `t_max` − `t_min` (loại bớt một trong `t_max`, `t_min`, `t_range` ở D5.1); lịch (`is_holiday`, `is_substitute_day`, `is_tet`, `days_before/after_holiday`, `days_before/after_tet`, `weekday`, `is_weekend`); thời gian (`doy_sin`, `doy_cos`, `year_idx`).

Nếu số dòng vượt ~250 do các quyết định xử lý, tách theo ranh giới bước thành `s02a_clean_merge.py` (B0–B3) và `s02b_features.py` (B4–B5).

### `s03_model.py` (~90 dòng) — đọc `abt` train/test
| Hàm | Nhiệm vụ |
|---|---|
| `make_pipeline(degree)` | `ColumnTransformer`: biến đa thức → `StandardScaler` → `PolynomialFeatures(degree, include_bias=False)`; biến số còn lại → `StandardScaler`; biến phân loại → `OneHotEncoder(drop="first", handle_unknown="ignore")`; rồi `LinearRegression` |
| `evaluate(y, y_hat)` | MAE, RMSE, MAPE, R² |
| `select_degree(train, degrees)` | k-fold theo năm trên train (k = 3); trả DataFrame index `degree`, đúng 2 cột `train`, `val`, cùng **một** độ đo và đơn vị, trung bình các fold |
| `save_model(model)` / `load_model()` | `joblib` |
| `predict_manual(model, date, region, **weather)` | dựng 1 dòng: biến thời tiết nhập tay + `make_calendar_features(date, date)` (s01) + `make_features` (s02), rồi `model.predict` |

Chọn bậc trên train → refit trên train → đánh giá test **một lần**. Hộp đen/ranking: chưa làm.

### `main.py` (~70 dòng code) — điều phối
1. Thu thập (`s01`) → ghi 3 CSV raw.
2. (Markdown) trỏ tới EDA A.1.
3. `s02.clean_and_split()` (B0) → hiển thị báo cáo.
4. (Markdown) trỏ tới EDA A.2; quyết định viết vào `s02`, `config`.
5. `s02.run()` (B1–B4) → hiển thị báo cáo từng bước/từng tập.
6. (Markdown) trỏ tới EDA B; điền `FEATURES_*`.
7. `s02.make_abt()` → hiển thị báo cáo.
8. Mô hình: `select_degree`, refit, đánh giá test, chẩn đoán phần dư (`df.plot`), lưu.
9. Demo `predict_manual` với số nhập tay.

### `eda.py` (~120 dòng code, không sửa/ghi dữ liệu)
**A.1 — cấu trúc (đọc `data/raw`, toàn bộ):** A1.1 số mẫu, kiểu, tỉ lệ thiếu, trùng hoàn toàn; A1.2 độ đầy đủ (mốc/ngày, giờ/điểm/ngày), trùng khóa, định dạng thời gian; A1.3 khuyết ẩn (≤ 0, giá trị đệm, ngoài miền vật lý, `system` so với tổng, cờ lịch); A1.4 cột nguy cơ (đếm khuyết theo train/test); A1.5 bảng "vấn đề → quy tắc (D0.x)". Không dùng thống kê giá trị để quyết định.
**A.2 — phân tích trên train (đọc `interim/train`):** A2.1 phân bố từng biến (D1.2, D2.1, D4.3, scale); A2.2 khuyết còn lại (D1.1, D2.1); A2.3 hình dạng theo giờ (D1.3, D2.2, D2.4); A2.4 bảng ngày tạm trong bộ nhớ; A2.5 xu hướng, mùa vụ (H4, H5, D4.4); A2.6 nhiệt độ → đỉnh (H1, D4.4, D6.1); A2.7 loại ngày, `days_*`, `weekday` (H2, D4.5, D4.6); A2.8 giờ đạt đỉnh (H3); A2.9 ngoại lệ mức ngày (D4.2); A2.10 tương quan sơ bộ; A2.11 bảng "vấn đề → quyết định"; A2.12 insight. Đây là trọng tâm của môn.
**B — sau tiền xử lý (đọc `processed/train`):** B0 kiểm tra bảng; B1 tác dụng của biến đổi; B2 chọn đặc trưng (phương sai thấp, Spearman và Pearson có p-value qua `scipy.stats`, tương quan giữa biến, ANOVA theo vùng) → `FEATURES_*`.

### `dashboard.py` (~30 dòng code)
Đọc `daily_region.csv` (train + test, thêm cột `split`) và mô hình; lưới `plt.subplots`, vẽ bằng `df.plot(ax=...)`; bố cục Goal - Metric - Key Result.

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

Không dùng: seaborn, plotly, statsmodels. `IPython.display` (`display`) có sẵn trong môi trường notebook.

## 5. Quy ước code
- **PEP 8:** tối đa 79 ký tự/dòng (cả comment, docstring), thụt lề 4 dấu cách, 2 dòng trống quanh hàm cấp module, import chia 3 nhóm cách nhau một dòng trống (thư viện chuẩn; thư viện ngoài; module của đồ án), mỗi import một dòng.
- **Tên tiếng Anh**: hàm, biến, hằng số, tên cột và giá trị phân loại đều bằng tiếng Anh; `snake_case` cho hàm/biến/cột (vd `process_load`, `peak_mw`), `UPPER_CASE` cho hằng số (vd `TEST_YEAR`). Cột raw cũng dùng tên cuối cùng, đặt ngay lúc tải (mục 2.3). Comment và docstring không bắt buộc tiếng Anh.
- Hằng số toàn cục ở `config.py`; quy tắc riêng của một bước ở đầu hoặc trong hàm của bước đó.
- Chỉ viết hàm khi dùng lại ≥ 2 lần hoặc là một bước được notebook/module khác gọi; không bọc hàm không tham số chỉ gọi một lần.
- Mỗi hàm có docstring nêu **cơ sở** (dòng đầu).
- **Không in nhận định hay insight trong code**: chỉ in số liệu tính từ dữ liệu. Nhận định do nhóm viết ở ô markdown sau khi đọc kết quả.
- Báo cáo của `s02`: mỗi mục là một việc đã làm kèm số, tính từ dữ liệu, không hardcode.
- Biểu đồ: `df.plot()` / `Series.plot()`; không import thư viện chỉ để vẽ (ngoại lệ duy nhất: `matplotlib.pyplot` ở `dashboard`; nếu giảng viên hiểu quy định chặt hơn thì bỏ lưới, mỗi biểu đồ một ô).
- Điểm nối giữa các bước kiểm tra bằng `assert` (số dòng, khóa không trùng, không còn NaN).

## 6. Ngân sách dòng code (dự kiến)
`config` 45 + `s01` 140 + `s02` 150 + `s03` 90 + `main` 70 + `eda` 120 + `dashboard` 30 = **~650 dòng**.

## 7. Việc còn mở
Xem `DECISIONS.md`: nhóm 1 (bắt buộc, theo thứ tự D0 → D5.1) và nhóm 2 (phụ).
- Đã quyết định: không dự đoán giờ đạt đỉnh (`peak_hour` chỉ dùng phân tích); không biến lag; một mô hình chung 3 vùng; chia train/test ngay sau B0.
