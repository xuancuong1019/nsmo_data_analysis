# AGENTS.md — Quy tắc, Nội dung và Coding Style của Dự án

> File kiểm soát bắt buộc cho mọi agent và thành viên khi làm việc trên dự án này.
> Toàn bộ quy tắc, kiến trúc, luồng dữ liệu, nội dung chuyên môn và điểm quyết định
> được đồng bộ trực tiếp theo mã nguồn hiện tại (`config.py`, `s01_raw_data.py`,
> `s02_preprocess.py`, `s03_model.py`, `main.ipynb`, `eda.ipynb`, `dashboard.ipynb`).

---

## 1. Mục tiêu, phạm vi bài toán và ràng buộc cứng

### 1.1 Bài toán và trọng tâm môn học
- **Môn học:** Phân tích dữ liệu (thu thập → phân tích → mô hình dự đoán).
  **Trọng tâm KHÔNG phải xây dựng mô hình**; trọng tâm là hiểu dữ liệu và rút ra
  insight định lượng, không hiển nhiên (tập trung ở **EDA A.2**).
- **Đề tài:** Dự đoán đỉnh phụ tải điện — phân tích cấu trúc và yếu tố ảnh hưởng đến
  đỉnh phụ tải ngày của từng miền (**Bắc, Trung, Nam**) và dùng các yếu tố đó để dự đoán.
- **Đơn vị quan sát:** 1 ngày × 1 vùng (`north`, `central`, `south`), giai đoạn
  `01/01/2022 – 31/12/2025` (`1.461 × 3 = 4.383` mẫu; train 2022–2024: `3.288`,
  test 2025: `1.095`).
- **Biến mục tiêu:** `peak_mw` — đỉnh phụ tải ngày của vùng (MW), bài toán hồi quy.
- **Sản phẩm nộp (3):** báo cáo ~10 trang, source code, slide. Khi thuyết trình, giảng viên
  có thể yêu cầu nạp đối tượng mô hình, nhập tay số liệu và gọi `predict` ngay.

### 1.2 Các quyết định đã chốt (KHÔNG tự ý thay đổi)
1. **Không có vùng "toàn hệ thống":** cột `system` trong `load_raw` đã được **bỏ ngay
   tại B0 (`s02.clean_raw`)**; bảng `load_clean.csv` trong `data/interim/{train,test}/`
   **không còn cột `system`**, chỉ còn `date`, `timestamp`, `north`, `central`, `south`.
2. **Không dự đoán giờ đạt đỉnh:** `peak_hour` (thường rơi 14–19h, nhãn nhiễu) và
   `mean_mw` chỉ dùng để phân tích ở EDA, **không** đưa vào mô hình; không tạo đặc trưng
   thời tiết theo khung giờ.
3. **Không dùng biến trễ (lag):** mô hình chỉ dùng thời tiết, lịch, thời gian và vùng.
4. **Một mô hình chung cho cả 3 vùng** (`region` mã hóa One-Hot).
5. **Mô hình bắt buộc:** Hồi quy tuyến tính mở rộng đa thức bằng `scikit-learn` `Pipeline`;
   chỉ chọn mô hình đơn giản (*good fitting* theo bậc đa thức bằng k-fold theo năm trên train).
   Mô hình hộp đen (vd LightGBM) và bảng xếp hạng (ranking) là tùy chọn, **chưa làm**
   (chỉ xét sau khi phần chính xong; nếu làm phải dùng cùng tập biến độc lập).
6. **Chọn đặc trưng:** dùng phương sai thấp, tương quan (**Spearman chính**, **Pearson
   đối chiếu**, không dùng Kendall), và **ANOVA** (chạy trong từng vùng); **không dùng VIF**.
7. **Chia train/test:** tách ngay sau **B0**, theo năm, không xáo trộn
   (`train < 2025`, `test = 2025`).
8. **Lịch nghỉ giữ nguyên quy tắc hiện tại** (theo Điều 111–112 Bộ luật Lao động, đổi âm
   lịch bằng `lunar_vn`); các hạn chế phải nêu rõ trong báo cáo.
9. **Dashboard:** làm trong notebook (`dashboard.ipynb`) theo khung **Goal – Metric – Key Result**.
10. **Định dạng notebook & bố trí kiểm tra raw:** ba notebook dùng định dạng
    Jupyter Notebook (`.ipynb`: `main.ipynb`, `eda.ipynb`, `dashboard.ipynb`). Phần kiểm tra
    cấu trúc raw nằm ở **mục 2** của `main.ipynb`; `eda.ipynb` gồm **Section A**
    (đọc `interim/train`) và **Section B** (đọc `processed/train`).

### 1.3 Ràng buộc cứng của giảng viên
- Số mẫu `> 200`; số đặc trưng `>= 10` (nên `~15`).
- Mọi dòng code phải giải thích được và có cơ sở (lý thuyết, kỹ thuật hoặc số liệu);
  **không viết theo cảm tính, không "do kinh nghiệm"**.
- Mọi biến đổi, tạo biến, mã hóa đều phải ghi rõ cơ sở lý thuyết hoặc kỹ thuật.
- Kịch bản phân tích (pipeline) theo quy trình chuẩn (**CRISP-DM**), có workbook thể hiện
  luồng thô → xử lý (`main.ipynb` + `eda.ipynb`).
- Khi xét tương quan, bắt buộc giải thích lý do chọn phương pháp (Pearson / Spearman / Kendall).
- Tổng code toàn dự án **`<< 1000` dòng** (ngân sách dự kiến **`~650` dòng**), viết dạng module.
- Vẽ biểu đồ trực tiếp từ cấu trúc dữ liệu (`df.plot()`, `Series.plot()`); không import
  thư viện không cần thiết chỉ để vẽ.
- Lưu/đóng gói `Pipeline` (`joblib`) để demo `predict_manual` với số liệu nhập tay.

### 1.4 Hạn chế dữ liệu cần nêu trong báo cáo (không giấu hoặc tự sửa lịch bằng tay)
- Lịch nghỉ chỉ gán các ngày chắc chắn nghỉ theo Điều 111–112 BLLĐ, không có ngày nghỉ
  thêm do Chính phủ quyết định; `compute_substitute_days` hiện chỉ sinh ngày bù cho lễ,
  chưa có ngày bù cho Tết trùng Chủ nhật (xem mục #39 trong `cont/DECISIONS.md`).
- Dữ liệu thời tiết Open-Meteo ERA5 là tái phân tích theo lưới, không phải đo trực tiếp;
  5 điểm/vùng chưa gán trọng số theo mức tiêu thụ điện.
- Dữ liệu dùng thời tiết *quan sát cùng ngày*; dự báo thực tế cần thời tiết dự báo.
- Các ngày liền kề có tự tương quan nên p-value của kiểm định có xu hướng lạc quan; chỉ dùng
  để sàng lọc, không coi là bằng chứng nhân quả.

---

## 2. Nguyên tắc kiểm soát hành vi Agent

1. **Chỉ làm đúng yêu cầu:** Không tự thêm tính năng, không tự đổi cấu trúc thư mục,
   luồng xử lý, tên bảng/cột hay các quyết định đã chốt. Nếu phát hiện cần thay đổi,
   **phải nêu rõ lý do và hỏi trước**, tuyệt đối không sửa ngầm.
2. **Không viết thừa:** Không tạo biến/tham số không dùng; chỉ viết hàm khi dùng lại `>= 2`
   lần hoặc là một bước được notebook/module khác gọi; không bọc hàm không tham số chỉ gọi
   một lần.
3. **Không hardcode nhận định hay insight trong code:** Code chỉ in hoặc trả về số liệu tính
   từ dữ liệu. Mọi nhận định, diễn giải, insight phải viết ở ô **Markdown** sau khi đọc kết quả.
4. **Tôn trọng điểm quyết định (`D0.1`–`D6.3`):** Không tự ý sửa các quyết định đã chốt ở B0
   (`D0.1`–`D0.4`, `D2.5`) và không tự ý chốt các quyết định còn mở thay cho kết quả EDA.
   Mọi quyết định nhóm tự điền trực tiếp vào hàm/file tương ứng sau bước EDA tương ứng
   (danh sách đầy đủ ở `cont/DECISIONS.md`).
5. **Tuân thủ ngân sách dòng code (~650 dòng, `<< 1000` dòng):**
   `config.py` (~45) + `s01_raw_data.py` (~140) + `s02_preprocess.py` (~150–190) +
   `s03_model.py` (~90) + `main.ipynb` (~70) + `eda.ipynb` (~120) + `dashboard.ipynb` (~30).

---

## 3. Coding Style và Quy ước mã nguồn

### 3.1 Phong cách PEP 8 (bắt buộc)
- **Thụt lề:** 4 dấu cách, không dùng tab.
- **Độ dài dòng:** tối đa **79 ký tự/dòng** (áp dụng cho cả comment và docstring).
- **Dòng trống:** 2 dòng trống quanh hàm và lớp ở cấp module; 1 dòng trống tách các khối
  logic trong hàm.
- **Import:** đặt ở đầu file, mỗi import một dòng, chia 3 nhóm cách nhau 1 dòng trống theo
  đúng thứ tự:
  1. Thư viện chuẩn Python
  2. Thư viện bên thứ ba
  3. Module nội bộ của đồ án

### 3.2 Quy ước đặt tên
- **Bắt buộc dùng tiếng Anh** cho: tên hàm, biến, hằng số, tên cột và giá trị phân loại
  (vd `north`, `central`, `south`).
- `snake_case`: hàm, biến, cột (vd `process_load`, `peak_mw`).
- `UPPER_CASE`: hằng số (vd `TEST_YEAR`, `INVALID_RULES`, `CALENDAR_FLAGS`).
- `CamelCase`: lớp.
- Tên rõ nghĩa, tránh viết tắt mơ hồ (ngoại lệ quen thuộc: `df`, `X`, `y`).
- **Tên file = tên bảng** ở mọi tầng. Các file raw đặt tên file và tên cột cuối cùng ngay
  lúc tải ở `s01_raw_data.py`; **không có bước đổi tên (rename)** ở các bước sau.

### 3.3 Comment và Docstring
- Comment và docstring **không bắt buộc tiếng Anh**.
- Comment ngắn gọn, giải thích **vì sao**, không lặp lại **cái gì** mà code đã thể hiện.
- Mỗi hàm có docstring: dòng đầu nêu **cơ sở**; ghi rõ đầu vào, đầu ra và ràng buộc.
- Mọi biến đổi, tạo biến, mã hóa phải ghi rõ lý do (cơ sở từ EDA hoặc lý thuyết) ngay tại
  chỗ viết code.

### 3.4 Cấu trúc module và thiết kế hàm
- Code dạng module: mỗi hàm làm một việc, tên hàm nói rõ việc đó.
- Tách logic xử lý ra hàm trong các module (`s01`, `s02`, `s03`); không rải logic xử lý
  trong notebook. Notebook chỉ điều phối và hiển thị kết quả.
- Ba notebook (`main.ipynb`, `eda.ipynb`, `dashboard.ipynb`) lưu ở định dạng Jupyter Notebook
  (`.ipynb`) theo cập nhật `v2_1_bao`.
- **Không sửa dữ liệu đầu vào tại chỗ (pure-style):** hàm nhận dữ liệu vào và trả dữ liệu ra,
  dùng `df.copy()` khi cần; không phụ thuộc biến toàn cục thay đổi được.
- **Phân tách hằng số:** hằng số toàn cục và đường dẫn đặt ở `config.py`, không hardcode
  rải rác; quy tắc xử lý riêng của một bước (miền hợp lệ `INVALID_RULES`, `CALENDAR_FLAGS`,
  cách gộp `DAILY_AGG_RULES`, ngưỡng IQR...) **không** đặt ở `config.py` mà viết ở đầu hoặc
  trong chính hàm của bước đó.
- Cố định `random_state` nếu có yếu tố ngẫu nhiên.
- **Kiểm tra điểm nối bằng `assert`:** kiểm tra số dòng, khóa không trùng, không còn NaN,
  không khai báo trùng đặc trưng và không dùng `date`, `peak_mw`, `peak_hour`, `mean_mw`
  làm đặc trưng.
- Nếu `s02_preprocess.py` vượt `~250` dòng sau khi điền các quyết định xử lý, tách theo ranh
  giới bước thành `s02a_clean_merge.py` (B0–B3) và `s02b_features.py` (B4–B5).

---

## 4. Thư viện được phép và Quy tắc vẽ biểu đồ

### 4.1 Thư viện được phép
Chỉ import thư viện thực sự dùng; không thêm thư viện mới nếu thư viện hiện có làm được
(nếu cần thêm phải nêu lý do và hỏi trước).

| Thư viện | Dùng ở | Lý do |
|---|---|---|
| `requests` | `s01` | Gọi API NSMO và Open-Meteo |
| `pandas`, `numpy` | Tất cả | Xử lý bảng và vẽ qua `df.plot` |
| `lunar_vn` | `s01` | Đổi lịch âm sang dương |
| `scikit-learn` | `s03` | `Pipeline`, `ColumnTransformer`, `StandardScaler`, `PolynomialFeatures`, `OneHotEncoder`, `LinearRegression`, `metrics` |
| `scipy.stats` | `eda` | `spearmanr`, `pearsonr`, `f_oneway` (lấy p-value) |
| `joblib` | `s03` | Lưu và nạp `Pipeline` |
| `matplotlib` (`pyplot`) | `dashboard` | **Ngoại lệ có lý do:** `df.plot` chạy trên matplotlib; `dashboard.ipynb` chỉ import `pyplot` để ghép nhiều biểu đồ vào một lưới `plt.subplots` (nếu GV yêu cầu chặt hơn thì bỏ lưới, mỗi biểu đồ một ô) |

- `IPython.display` (`display`) có sẵn trong môi trường notebook.
- **KHÔNG dùng:** `seaborn`, `plotly`, `statsmodels`.

### 4.2 Quy tắc vẽ biểu đồ
- Ưu tiên tuyệt đối phương thức vẽ trực tiếp từ cấu trúc dữ liệu: `df.plot(...)`,
  `Series.plot(...)`, `df.plot.hist/box/scatter/bar`, `df.hist`, `df.boxplot`.
- Không import thư viện không thực sự cần thiết để vẽ.
- Mỗi biểu đồ bắt buộc có **tiêu đề**, **nhãn trục (kèm đơn vị)** và trả lời **một câu hỏi
  cụ thể**; không vẽ cho có. Thống nhất màu, đơn vị và ghi nguồn dữ liệu (đặc biệt trên
  dashboard).

---

## 5. Cấu trúc thư mục, Luồng dữ liệu và Chống rò rỉ thông tin

### 5.1 Cấu trúc thư mục chuẩn
```text
project/
├── config.py            # Hằng số toàn cục: ngày, đường dẫn, API, điểm thời tiết, danh sách biến mô hình
├── s01_raw_data.py      # API NSMO + Open-Meteo + biến lịch nghỉ          -> data/raw
├── s02_preprocess.py    # B0 (làm sạch, nội suy, gộp, chia); B1-B2; B3 ABT  -> data/interim, data/processed
├── s03_model.py         # Pipeline hồi quy, chọn bậc, lưu, demo predict     -> models/
├── main.ipynb           # Điều phối: thu thập -> kiểm tra raw -> B0 -> EDA A -> B1-B2 -> EDA B -> B3 ABT -> mô hình -> demo
├── eda.ipynb            # Section A (interim/train) và Section B (processed/train)
├── dashboard.ipynb      # Dashboard Goal - Metric - Key Result
├── data/
│   ├── raw/             # L0 bất biến, chỉ s01 ghi
│   ├── cache/           # JSON theo ngày (NSMO) / theo (điểm, năm) (thời tiết)
│   ├── interim/         # L1, chia train/ và test/: *_clean.csv và daily_candidates.csv
│   └── processed/       # L2, chia train/ và test/: daily_region.csv, abt.csv
└── models/              # model.joblib
```

### 5.2 Ba tầng dữ liệu, hai tập và mức chi tiết (granularity)
| Tầng | Thư mục | Ai ghi | Ai đọc | Quy tắc |
|---|---|---|---|---|
| L0 raw | `data/raw` | `s01` | `s02.clean_and_split`, **`main.ipynb` mục 2** (kiểm tra sơ bộ raw) | Bất biến (không ghi đè, không sửa tay); toàn bộ 2022–2025 |
| L1 interim | `data/interim/{train,test}` | `s02` | `s02.run()`, **EDA Section A** (`eda.ipynb`, chỉ `train`) | Đã chia theo năm: train 2022–2024, test 2025 |
| L2 processed | `data/processed/{train,test}` | `s02` | **EDA Section B** (`eda.ipynb`, chỉ `train`), `s03`, `dashboard.ipynb` | `daily_region.csv` (sau B1–B2, 31 cột), `abt.csv` (khóa `date`, `region` + `peak_mw` + `ALL_FEATURES`, 22 cột, chưa mã hóa/co giãn) |

**Tên file và cột raw (L0 — đặt ngay ở `s01`, không đổi tên ở bước sau):**
- `load_raw.csv` (70.128 dòng = 1.461 × 48 mốc 30 phút): `date` (ngày truy vấn), `timestamp`, `north`, `central`, `south`, `system` (MW). Khóa JSON khai báo ở `config.NSMO_FIELDS`.
- `weather_raw.csv` (525.960 dòng = 15 điểm × 35.064 giờ): `region` (`north`, `central`, `south`), `point`, `timestamp`, 7 biến Open-Meteo (`temperature_2m`, `apparent_temperature`, `relative_humidity_2m`, `rain`, `cloud_cover`, `shortwave_radiation`, `wind_speed_10m`).
- `calendar_raw.csv` (1.461 dòng = 1 ngày/dòng): `date`, `is_holiday`, `is_substitute_day`, `is_tet`, `days_before_holiday`, `days_after_holiday`, `days_before_tet`, `days_after_tet`, `weekday`, `is_weekend`.

**Quy mô và cấu trúc bảng các tầng sau chia tập:**
- `load_clean.csv` (mốc 30 phút; **đã bỏ cột `system`**, chưa nội suy): train `52.608`, test `17.520`
- `weather_clean.csv` (điểm × giờ, có thêm `date = timestamp.dt.normalize()`): train `394.560`, test `131.400`
- `calendar_clean.csv` (1 ngày): train `1.096`, test `365`
- `daily_candidates.csv` (ngày × vùng, đã nội suy phụ tải `limit=4` & gộp 15 biến thời tiết ứng viên + lịch): train `3.288`, test `1.095`
- `daily_region.csv` (ngày × vùng, bỏ 5 biến `DROPPED_WEATHER` + thêm đặc trưng `make_features`, 31 cột): train `3.288`, test `1.095`
- `abt.csv` (ngày × vùng, `KEY_COLS + [TARGET] + ALL_FEATURES`, 22 cột): train `3.288`, test `1.095`

### 5.3 Sơ đồ luồng xử lý
```text
        Kiểm tra sơ bộ raw (mục 2 main.ipynb) đọc load_raw, weather_raw, calendar_raw (toàn bộ, chỉ cấu trúc)
B0   load_raw, weather_raw, calendar_raw       -> clean_raw (*_clean) -> build_daily (daily_candidates)
                                               -> split_train_test -> data/interim/{train,test}/
        EDA Section A (eda.ipynb) đọc interim/train (*_clean, daily_candidates)
B1   daily_candidates                          -> validate_daily (assert không NaN, bỏ DROPPED_WEATHER)
B2   sau B1                                    -> make_features -> data/processed/{train,test}/daily_region.csv
        EDA Section B (eda.ipynb) đọc processed/train/daily_region.csv -> chốt FEATURES_* trong config.py
B3   daily_region (cột chọn sau EDA B)         -> make_abt -> data/processed/{train,test}/abt.csv
```

### 5.4 Tám nguyên tắc bất di bất dịch (chống rò rỉ & đảm bảo tái lập)
1. **Hai loại làm sạch:**
   - *(a) Không học tham số (theo cấu trúc):* chuẩn kiểu thời gian, bỏ trùng, khuyết ẩn → NaN. Làm ở **B0** trước khi chia, cơ sở là kiểm tra sơ bộ raw (**mục 2 `main.ipynb`** / A.1).
   - *(b) Học tham số từ dữ liệu:* giá trị điền khuyết, ngưỡng ngoại lệ. Học **chỉ trên train** ở `s02.fit_params`, áp nguyên cho test ở **B1–B4**.
2. **Chia train/test ngay sau B0** theo năm, không xáo trộn. Mọi EDA dẫn đến quyết định (**A.2, B** trong `eda.ipynb`) chỉ đọc `train`. Ngoại lệ duy nhất: mục 2 `main.ipynb` (A.1) đếm khuyết/định dạng trên toàn bộ raw để nhận diện **cột nguy cơ** (cột có khuyết ở test dù train không có vẫn phải có quy tắc xử lý ở B1/B2), và mục kiểm tra B0 trong `eda.ipynb` đếm số dòng test.
3. **Làm sạch chính ở mức raw, trước khi gộp và ghép** (mốc 30 phút; điểm × giờ), vì khuyết/ngoại lệ bị che mờ sau khi gộp max/mean. Ở mức ngày × vùng chỉ `assert` và gắn cờ ngoại lệ (`1.5 * IQR` theo vùng, ngưỡng học trên train, không sửa/loại, không dùng cờ làm đặc trưng).
4. **Phân định vị trí biến đổi:**
   - Biến đổi **không học tham số** (`log1p`, sin/cos, cờ, tỉ lệ, `t_range`, `year_idx`) đặt hết trong `s02.make_features(df)`.
   - Biến đổi **học tham số** (`StandardScaler`, `OneHotEncoder`, `PolynomialFeatures`) đặt trong `Pipeline` (`fit` trên train).
   - Giá trị điền khuyết và ngưỡng ngoại lệ học trong `s02.fit_params` (trên train).
5. **`data/raw` bất biến:** mọi bảng sau raw sinh ra bằng code và chạy lại được từ đầu.
6. **EDA không sửa dữ liệu, không ghi vào `data/`:** cần đổi xử lý → sửa `s02` rồi chạy lại (CRISP-DM lặp). Không còn vòng chạy hai lượt vì quyết định tạo đặc trưng (`D4.3`–`D4.6`) đã chốt ở **A.2** trước khi chạy `s02.run()`.
7. **Báo cáo số đếm:** mỗi bước trong `s02` trả về `report` dạng `dict[str, number]` (`{mô tả việc đã làm: số}`) tính hoàn toàn từ dữ liệu, không hardcode.
8. **Tập test 2025 chỉ dùng đúng một lần** ở cuối cùng để đánh giá mô hình.

---

## 6. Đặc tả nhiệm vụ và giao diện từng module

### 6.1 `config.py` (~45 dòng)
Chứa hằng số toàn cục: `START_DATE`, `END_DATE`, `TEST_YEAR = 2025`, `SPLITS = ("train", "test")`,
`RAW_DIR`, `INTERIM_DIR`, `PROCESSED_DIR`, `CACHE_DIR`, `MODEL_DIR`, URL/headers NSMO,
`NSMO_FIELDS`, URL/model/timezone Open-Meteo, `WEATHER_POINTS`, `WEATHER_VARS`, `REGIONS`,
`HOLIDAY_CAP`, `TET_CAP`, `TARGET = "peak_mw"`, `KEY_COLS = ["date", "region"]`,
`LOAD_RAW`, `WEATHER_RAW`, `CALENDAR_RAW`.
Sau EDA B bổ sung: `FEATURES_NUM`, `FEATURES_CAT`, `FEATURES_POLY` và `ALL_FEATURES` (tổng 3 danh sách).

### 6.2 `s01_raw_data.py` (~140 dòng)
- `has_data(data, keys)`: kiểm tra JSON có dữ liệu không rỗng tại chuỗi khóa `keys`.
- `fetch_cached(url, params, file_cache, keys, headers=None, verify=True)`: dùng chung cho
  cả hai API; đọc cache nếu hợp lệ; nếu chưa có thì gọi (thử lại 3 lần, chờ khi HTTP 429,
  nghỉ `time.sleep(0.7)` giữa các lần gọi thật); **chỉ ghi cache khi payload có dữ liệu tại `keys`**.
- `fetch_load(start, end)`: lặp từng ngày, trả bảng 30 phút (`date`, `timestamp`, `north`, `central`, `south`, `system`).
- `fetch_weather(start, end, points)`: lặp từng `(điểm, năm)`, trả bảng giờ (`region`, `point`, `timestamp` + 7 biến thời tiết).
- `compute_substitute_days(...)`, `make_calendar_features(start, end)`: tạo 10 cột lịch (Tết gồm ngày tất niên và mùng 1–3); `make_calendar_features` phải gọi được cho 1 ngày bất kỳ (phục vụ `predict_manual`).
- Ghi 3 CSV raw bằng `to_csv` trong `main.ipynb`.

### 6.3 `s02_preprocess.py` (~250 dòng; B0–B3 đã hoàn thiện)
- **Hằng số riêng của module** (không để ở `config.py`):
  - `INVALID_RULES` (`D0.1`):
    - `load`: `(0.1, None)` cho cả 3 vùng (`north`, `central`, `south`).
    - `weather`: `temperature_2m`: `(-50, 60)`, `apparent_temperature`: `(-60, 70)`, `relative_humidity_2m`: `(0, 100)`, `rain`: `(0, None)`, `cloud_cover`: `(0, 100)`, `shortwave_radiation`: `(0, 1400)`, `wind_speed_10m`: `(0, None)`.
  - `CANDIDATE_AGG_RULES` (15 biến thời tiết ứng viên ngày, gồm `count_positive` cho `rain_hours`).
  - `DROPPED_WEATHER = ["at_mean", "rad_max", "rain_max", "wind_max", "rh_mean"]` (5 biến trùng thông tin `|rho| > 0.87` loại ở B1).
  - `DAILY_AGG_RULES` (10 biến còn lại từ `CANDIDATE_AGG_RULES` — cũng là bộ tham số thời tiết của `predict_manual`).
- **Giao diện hàm chính:**
  - `invalid_mask(values, low, high)` → mask boolean ngoài `[low, high]`.
  - `clean_raw(load_raw, weather_raw, calendar_raw)` → `{"load_clean", "weather_clean", "calendar_clean"}` (bỏ `system`, ép kiểu thời gian, `assert` không trùng khóa, đổi ngoài miền thành `NaN`).
  - `build_daily(tables)` → `daily_candidates` (nội suy phụ tải `interpolate(method="time", limit=4)` → `peak_mw`; gộp thời tiết 5 điểm theo giờ rồi thống kê ngày theo `CANDIDATE_AGG_RULES`; ghép `calendar_clean`).
  - `split_train_test(tables)` → chia `train` (`< 2025`) và `test` (`>= 2025`) cho cả 4 bảng.
  - `clean_and_split()` → chạy B0 (`clean_raw` → `build_daily` → `split_train_test`), ghi `data/interim/{train,test}/*.csv`, trả `report` số dòng.
  - `load_interim(split)` → đọc các bảng interim của một tập (tự ép `date`, `timestamp` về `datetime64`).
  - `validate_daily(df)` (B1) → `assert` không còn `NaN`, bỏ `DROPPED_WEATHER`.
  - `make_features(df)` (B2, dùng chung với `predict_manual`) → tạo `year_idx`, `doy_sin`, `doy_cos`, `t_range`, `rain_log`, `is_near_holiday`, `t_max_{region}` (vòng lặp `config.REGIONS`, không dùng `pd.get_dummies`, không đọc `peak_mw`).
  - `run()` → chạy B1–B2 trên `interim/{train,test}/daily_candidates.csv`, ghi `processed/{train,test}/daily_region.csv`, trả `{split: {"rows", "columns"}}`.
  - `make_abt()` (B3) → chọn `KEY_COLS + [TARGET] + ALL_FEATURES` từ `daily_region.csv`, ghi `processed/{train,test}/abt.csv`, trả `{split: {"rows", "columns"}}`.

### 6.4 `s03_model.py` (~90 dòng)
- `make_pipeline(degree)`: `ColumnTransformer` gồm:
  - `FEATURES_POLY` → `StandardScaler` → `PolynomialFeatures(degree, include_bias=False)`
  - `FEATURES_NUM` (biến số còn lại) → `StandardScaler`
  - `FEATURES_CAT` → `OneHotEncoder(drop="first", handle_unknown="ignore")`
  - Tiếp theo → `LinearRegression`
- `evaluate(y, y_hat)`: tính MAE, RMSE, MAPE, $R^2$.
- `select_degree(train, degrees)`: k-fold **theo năm** trên train (`k = 3`, mỗi năm làm validation một lần); trả DataFrame index `degree`, đúng 2 cột `train`, `val`, dùng cùng **một** độ đo và đơn vị (mặc định RMSE theo MW), trung bình các fold.
- `save_model(model)` / `load_model()`: dùng `joblib`.
- `predict_manual(model, date, region, **weather)`: dựng 1 dòng từ tham số thời tiết nhập tay + `make_calendar_features(date, date)` (`s01`) + `make_features` (`s02`), rồi gọi `model.predict`.
- Chẩn đoán mô hình: phần dư theo giá trị dự đoán, theo tháng, và tự tương quan bậc 1 theo vùng (`Series.autocorr`).

### 6.5 `main.ipynb` (~70 dòng code)
Điều phối đúng 9 bước:
1. Thu thập (`s01`) → ghi 3 CSV raw.
2. **Kiểm tra sơ bộ dữ liệu thô**: kiểm tra kiểu, trùng, thiếu, giá trị không hợp lệ theo `s02.invalid_mask` và soi 3 mốc `0.0` ở năm 2025 (`D0.5`).
3. **B0 (`s02.clean_and_split()`)**: làm sạch, nội suy phụ tải, gộp `daily_candidates`, chia `train/test` → ghi `data/interim/{train,test}/`.
4. (Markdown) trỏ tới **EDA Section A** (`eda.ipynb`); cập nhật quyết định vào `s02`, `config`.
5. **B1–B2 (`s02.run()`)**: kiểm tra bảng ngày, bỏ `DROPPED_WEATHER`, tạo đặc trưng → ghi `data/processed/{train,test}/daily_region.csv`.
6. (Markdown) trỏ tới **EDA Section B** (`eda.ipynb`); đối chiếu & chốt `FEATURES_*` trong `config.py`.
7. **B3 (`s02.make_abt()`)**: xuất `data/processed/{train,test}/abt.csv`.
8. **Mô hình (`s03`)**: `select_degree` (k-fold theo năm), refit trên train, đánh giá test **một lần** (tổng thể & theo vùng), chẩn đoán phần dư (`df.plot`, `autocorr`), lưu `models/model.joblib`.
9. **Demo `predict_manual`**: nhập tay 2–3 ví dụ và gọi `predict_manual`.

### 6.6 `eda.ipynb` (KHÔNG sửa/ghi dữ liệu)
Gồm 2 section:
- **Section A (đọc `data/interim/train` qua `s02.load_interim("train")` — TRỌNG TÂM MÔN HỌC):**
  `A1` biến trước khi gộp (xem nhanh phân bố, IQR, độ lệch, độ chênh 5 điểm); `A2` bảng ngày ứng viên (`daily_candidates`, `D0.9`, `D1.1`, `D2.1`); `A3` xu hướng & mùa vụ (`H3`, `H4`, `D2.2`); `A4` nhiệt độ → đỉnh phụ tải (`H1`, `D2.3`, `D4.1`); `A5` loại ngày, thứ trong tuần, khoảng cách lễ/Tết (`H2`, `D2.4`, `D2.5`, ANOVA trong từng vùng); `A6` ngoại lệ mức ngày (`D1.2`, chỉ phân tích); `A7` tương quan sơ bộ Spearman/Pearson (`D1.1`); `A8` bảng "vấn đề → quyết định"; `A9` insight.
- **Section B (đọc `data/processed/train/daily_region.csv`):**
  `B0` kiểm tra bảng sau xử lý; `B1` tác dụng của biến đổi (`D2.1`); `B2` chọn đặc trưng (`D3.1`: `B2.1` phương sai thấp, `B2.2` tương quan với target Spearman chính + Pearson đối chiếu, `B2.3` đa cộng tuyến giữa biến ứng viên, `B2.4` ANOVA trong từng vùng cho biến phân loại, `B2.5` đối chiếu `FEATURES_*` trong `config.py`).
- **Quy tắc tương quan & insight:**
  - **Spearman (chính):** đo quan hệ đơn điệu, ít nhạy ngoại lệ/phân phối lệch (`rain_sum`), dùng được cho biến nhị phân/thứ tự.
  - **Pearson (đối chiếu):** đo quan hệ tuyến tính; Pearson thấp hơn Spearman rõ rệt là tín hiệu quan hệ cong → cân nhắc bậc đa thức.
  - **Kendall:** không dùng (hợp mẫu nhỏ `n < 30` hoặc nhiều giá trị trùng; ở đây `n = 3.288`).
  - Với mẫu lớn, đọc độ lớn hệ số trước p-value; luôn vẽ scatter kèm hệ số; tương quan không đồng nghĩa nhân quả.
  - **Tiêu chí chọn insight giá trị nhất:** định lượng được (con số kèm đơn vị hoặc %), không hiển nhiên, ổn định qua năm/vùng, dùng được cho dự đoán hoặc vận hành.

### 6.7 `dashboard.ipynb` (Dashboard vận hành GMKR, **không phụ thuộc mô hình**)
- **Mục tiêu & phạm vi:** Đứng từ góc nhìn vận hành/tổng quan trên **toàn bộ dữ liệu thực
  2022–2025** (`data/processed/{train,test}/daily_region.csv`), **không** nạp
  `models/model.joblib` và **không** lặp lại kết quả đánh giá mô hình (`MAE`, `RMSE`,
  `MAPE`, `R²`, `actual vs pred`, ablation — vốn thuộc về `main.ipynb`, báo cáo và slide).
  Mục tiêu là giúp người chưa từng xem đồ án nắm ngay quy mô, tăng trưởng, mùa vụ, độ nhạy
  nhiệt độ và cú sốc ngày nghỉ của 3 miền (**Bắc, Trung, Nam**).
- **Cấu trúc notebook (4 cell gọn):**
  1. Markdown tiêu đề & nguồn dữ liệu.
  2. Code nạp `daily_region.csv` (train + test), tính động toàn bộ bảng số liệu
     (`goal`, `yoy`, `season`, `hot_slope`, `type_pct`) và hiển thị bảng tổng quan `goal`.
  3. Code vẽ dashboard tổng hợp duy nhất (lưới 12 cột cố định, không vẽ nháp rời rạc).
  4. Markdown kết luận dashboard (không hardcode nhận định trong code).
- **Khung Goal – Metric – Key Result (thứ tự `1 Goal → 2 Metric → 3 Key Result`):**
  - **1 Goal (3 thẻ KPI × 4 cột):** Đỉnh cực đại năm cuối (MW), trạng thái vượt kỷ lục các
    năm trước (`%`), đỉnh TB năm cuối (`%` YoY) và tỷ số đỉnh/TB đỉnh ngày năm cuối (`×`).
  - **2 Metric (động lực phụ tải):**
    - *Nhiệt độ (3 cột × 4, thẳng cột với KPI):* scatter `t_max` vs `peak_mw` + đường TB mỗi
      `2°C` (chỉ giữ khoảng `≥ 15` ngày) và độ dốc vùng nóng (`≥ 30°C`).
    - *Lịch nghỉ (6 cột trái):* chênh lệch `%` của `Cuối tuần`, `Ngày lễ`, `Tết` so với ngày
      thường (nhấn cột giảm sâu nhất động).
    - *Mùa vụ (6 cột phải):* Heatmap `3 × 12` (`%` so với TB năm của từng miền, không hiện `−0`).
  - **3 Key Result (3 thẻ × 4 cột, thẳng cột với Goal & nhiệt độ):**
    - *KR1:* Tăng trưởng đỉnh TB từng năm (`%` YoY).
    - *KR2:* Số ngày năm cuối vượt ngưỡng `P95` giai đoạn trước (kèm vạch chuẩn `5%`).
    - *KR3:* Mức đỉnh cực đại năm cuối so với kỷ lục các năm trước (`%`).
- **Nguyên lý thiết kế & quy tắc bắt buộc:**
  - **Ít hơn là nhiều hơn:** 1 hình tổng hợp duy nhất, lưới 12 cột (`lề ngoài 56px`,
    `gutter 32px`), dùng chung `card_bg(...)` ôm trọn tiêu đề, tick nhãn, colorbar và vùng vẽ
    trên nền tổng xám đá `#ECECE6` / nền thẻ `#FFFFFF`; không viền dày, không đổ bóng, không
    banner màu đặc, không legend box.
  - **Màu sắc tiết chế & logic 1 nghĩa:** xám trung tính (`#6B7280`, `#9CA3AF`, `#D1D5DB`)
    cho dữ liệu nền; **terracotta `#C8553D`** chỉ để nhấn điểm áp lực/cực trị cần chú ý;
    **teal trầm `#2F6F73`** cho đường/trạng thái ổn định đối chứng; Heatmap dùng thang tùy
    chỉnh xám nhạt → trắng → terracotta (không dùng `coolwarm`).
  - **Tiêu đề = kết luận + subtitle xám giải thích đơn vị/mốc thời gian**, 100% tiếng Việt,
    dùng dấu trừ Unicode `−` cho mọi số âm; **100% động theo dữ liệu** (không gõ cứng năm
    `2022–2025`, tên miền nhấn mạnh hay biên `xlim` cố định).
  - **Tuân thủ `AGENTS.md` §3–§4:** chỉ dùng `pandas`, `numpy`, `matplotlib.pyplot`;
    PEP 8 (≤ 79 ký tự/dòng, không trailing space).

---

## 7. Trình tự thực hiện và Danh mục điểm quyết định (`D0.1`–`D6.3`)

### 7.1 Trình tự 7 bước bắt buộc
1. Tải dữ liệu raw (`main.ipynb` mục 1).
2. Kiểm tra sơ bộ raw (`main.ipynb` mục 2) → chốt `INVALID_RULES` và cách nội suy 3 mốc `0.0` (`D0.5`).
3. Chạy `s02.clean_and_split()` (B0): làm sạch (`*_clean`), nội suy & gộp (`daily_candidates`), chia `train/test` → ghi `data/interim/{train,test}/`.
4. Chạy **EDA Section A** (`eda.ipynb`, chỉ train) → chốt `DROPPED_WEATHER` (B1) và `make_features` (B2).
5. Chạy `s02.run()` (B1–B2 cho cả hai tập) → ghi `data/processed/{train,test}/daily_region.csv`.
6. Chạy **EDA Section B** (`eda.ipynb`, chỉ train) → chốt `FEATURES_*` trong `config.py` → chạy `s02.make_abt()` (B3) → ghi `data/processed/{train,test}/abt.csv`.
7. Chạy `s03` (`main.ipynb` mục 8–9) → chọn bậc đa thức (`select_degree`), refit trên train, đánh giá test **một lần**, chẩn đoán phần dư, lưu `model.joblib`, demo `predict_manual`, và chạy `dashboard.ipynb`.

### 7.2 Danh mục điểm quyết định theo giai đoạn (chi tiết phương án/mặc định xem `cont/DECISIONS.md`)
| Nhóm | Mã | Vị trí | Nội dung quyết định | Trạng thái / Căn cứ |
|---|---|---|---|---|
| 1A | `D0.1` | B0 (`INVALID_RULES`) | Khuyết ẩn → NaN: miền hợp lệ từng cột | **Đã chốt** (`load >= 0.1`, 7 biến thời tiết theo miền vật lý) |
| 1A | `D0.2` | B0 (`clean_table`) | Quy tắc xử lý dòng trùng | **Đã chốt** (bỏ trùng hoàn toàn, `assert` không trùng khóa khác giá trị) |
| 1A | `D0.3` | B0 (`clean_raw`) | Kiểu dữ liệu, ranh giới ngày phụ tải | **Đã chốt** (giữ `date` gọi API, `assert` mốc trong `00:30..00:00` hôm sau; bỏ `system`) |
| 1A | `D2.5` | B0 (`clean_raw`) | Ranh giới ngày thời tiết (cột `date`) | **Đã chốt** (`date = timestamp.dt.normalize()`, `00:00..23:00`) |
| 1A | `D0.4` | B0 / B1–B2 | Cột nguy cơ (khuyết ở test dù train không có) | **Đã phát hiện** (`load_clean`: 3 mốc `0.0 -> NaN` ở test 2025; bắt buộc xử lý ở B1) |
| 1B | `D1.1` | B1 (30 phút) | Mốc thiếu, ngày thiếu 48 mốc; cách điền (`fit_params`) | EDA A.2 (A2.1, A2.2); đã ghi nhận **nội suy** cho 3 mốc 0.0 ở test (`main.ipynb`) |
| 1B | `D1.2` | B1 (30 phút) | Đột biến / ngoại lệ 30 phút (cẩn thận target là `max`) | EDA A.2 (A2.1), đối chiếu mốc kề (`load_clean` đã bỏ `system`) |
| 1B | `D1.3` | B1 (gộp ngày) | Quy tắc khi nhiều mốc cùng max; kiểu `peak_hour` | EDA A.2 (A2.3) |
| 1B | `D2.1` | B2a (điểm × giờ) | Giờ khuyết và ngoại lệ thời tiết | EDA A.2 (A2.1, A2.2) |
| 1B | `D2.2` | B2a (gộp không gian) | Gộp 5 điểm → vùng (mean / median / trọng số) | EDA A.2 (A2.3) |
| 1B | `D2.3` | B2 | Thứ tự gộp (mặc định không gian → thời gian) | Bản chất thống kê |
| 1B | `D2.4` | B2b (`DAILY_AGG_RULES`) | Thống kê ngày từng biến thời tiết | EDA A.2 (A2.3) |
| 1C | `D3.1` | B3 (`merge_tables`) | Kiểu join và xử lý dòng không khớp | Báo cáo B3 |
| 1C | `D4.1` | B4 (`validate_daily`) | NaN còn lại sau gộp/ghép (mặc định `assert`, sửa B1–B3) | `isna().sum()` |
| 1C | `D4.2` | B4 (`validate_daily`) | Ngoại lệ mức ngày (mặc định chỉ gắn cờ `1.5 * IQR` train) | EDA A.2 (A2.9) |
| 1D | `D4.3` | B4 (`make_features`) | Biến đổi biến lệch (vd `log1p` cho `rain_sum`) | EDA A.2 (A2.1) |
| 1D | `D4.4` | B4 (`make_features`) | Số cặp sin/cos; tương tác vùng × nhiệt độ | EDA A.2 (A2.5, A2.6, H1, H5) |
| 1D | `D4.5` | B4 (`make_features`) | Dạng `days_before/after_*` (số / cờ cửa sổ / bỏ) | EDA A.2 (A2.7) |
| 1D | `D4.6` | `Pipeline` | Mã hóa `weekday` và thang đo (`StandardScaler`) | EDA A.2 (A2.1, A2.7) |
| 1E | `D5.1` | B5 (`config.py`) | Bộ đặc trưng cuối (`FEATURES_NUM`, `FEATURES_POLY`, `FEATURES_CAT`; ~15, >= 10) | EDA B (B2) |
| 1E/2A | `D6.1` | `s03_model` | Biến vào `FEATURES_POLY`, danh sách bậc thử và bậc cuối | EDA A.2/B, `select_degree` |
| 2A | `D6.2` | `s03_model` | Log target hay không | Chẩn đoán phần dư |
| 2A | `D6.3` | `s03_model` | Hộp đen / ranking (mặc định chưa làm) | Chỉ khi xong phần chính |

---

## 8. Tài liệu tham chiếu

Khi cần chi tiết sâu hơn, đọc trực tiếp các file nguồn:
- `CHANGES_bao_L1.md`: nhật ký thay đổi từ `v2` → `v2_1_bao` (hoàn thiện B0, chuyển `.ipynb`, tách A.1 sang `main.ipynb`, ghi nhận 3 mốc `NaN` ở test).
- `cont/CODING_RULES.md`: quy tắc viết code, PEP 8, thư viện, biểu đồ, chống rò rỉ.
- `cont/ARCHITECTURE.md`: cấu trúc thư mục, bảng granularity, giao diện hàm từng module, ngân sách dòng code.
- `cont/PROJECT_CONTEXT.md`: bối cảnh môn học, ràng buộc GV, danh sách quyết định đã chốt, nhật ký tiến độ.
- `cont/DECISIONS.md`: bảng đầy đủ 40 điểm quyết định (nhóm 1 bắt buộc & nhóm 2 phụ), phương án và mặc định.
- `cont/CODEBOOK_RAW_DATA (1).md`: mô tả chi tiết 3 bảng dữ liệu thô, danh sách 15 điểm thời tiết và data dictionary từng cột.
- `cont/GUIDELINE.tex` / `cont/GUIDELINE.pdf`: guideline học thuật đầy đủ về luồng thô → ABT → mô hình, giả thuyết H1–H5, phương pháp thống kê, dashboard GMKR, phân công và tài liệu tham khảo.

---

## 9. Khung vấn đáp giảng viên & Chế độ luyện tập

Mục này quy định cấu trúc câu hỏi giảng viên thường đặt ra khi thuyết trình/vấn đáp và chuẩn chấm/giải đáp để agent đóng vai giảng viên hỗ trợ ôn tập.

### 9.1 Chuẩn trả lời bắt buộc (3 trụ cột — CẤM trả lời cảm tính / "do kinh nghiệm")
Mọi câu hỏi về một cell code, hàm hoặc biểu đồ phải được giải đáp đủ **3 trụ cột**:
1. **Lý thuyết nền tảng:** nguyên lý thống kê, học máy, vật lý/nghiệp vụ hệ thống điện hoặc quy trình **CRISP-DM** đứng sau quyết định đó.
2. **Kỹ thuật & giải thích cơ chế:** chỉ đích danh hàm, tham số, công thức hoặc cấu trúc code đang dùng (`interpolate(method="time", limit=4)`, `log1p`, `StandardScaler`, `OneHotEncoder(drop="first")`, `PolynomialFeatures`, `spearmanr`, `f_oneway`, `Pipeline`...) và giải thích ngắn gọn **nó làm gì, xử lý edge case/rò rỉ ra sao**.
3. **Dữ liệu & cấu trúc dữ liệu thực tế:** gắn trực tiếp vào cấu trúc bảng (granularity 30 phút / điểm×giờ / ngày×vùng, khóa ghép, số dòng/cột) và **số liệu thật từ đồ án** (vd 3 mốc `0.0` năm 2025, `rain` có `66.83%` giá trị `0`, `t_max` tách vùng giảm ngoại lệ IQR từ `5.03%` xuống `0.21%–0.30%`, `|rho| > 0.87`, độ dốc theo vùng, sai số test 2025).

### 9.2 Sáu nhóm cấu trúc câu hỏi của giảng viên
1. **Giải thích chức năng cell code / khối lệnh:**
   - *"Cell này làm nhiệm vụ gì trong pipeline? Đầu vào là bảng nào (tầng nào, bao nhiêu dòng/cột), đầu ra dùng cho bước nào?"*
   - *"Giải thích cụ thể dòng code X / tham số Y (vd `limit=4`, `drop="first"`, `include_bias=False`, `validate="one_to_one"`, `dropna()` trong `iqr_out_pct`). Nếu bỏ tham số đó thì chuyện gì xảy ra?"*
2. **Cơ sở lý thuyết & lựa chọn phương pháp:**
   - *"Tại sao chọn Spearman làm chính, Pearson đối chiếu mà không dùng Kendall?"*
   - *"Tại sao dùng `log1p(rain_sum)` thay vì `log`? Tại sao mã hóa mùa vụ bằng `sin/cos` thay vì cột tháng rời rạc? Tại sao tạo `t_max_north`, `t_max_south` mà bỏ `t_max_central`?"*
   - *"Tại sao chọn k-fold theo năm (k = 3) thay vì `KFold(shuffle=True)`?"*
3. **Dữ liệu, cấu trúc & bẫy diễn giải thống kê:**
   - *"Tại sao gộp thời tiết theo thứ tự không gian (5 điểm → vùng) trước rồi mới gộp thời gian (24 giờ → ngày)?"*
   - *"Mưa có 16.5% ngoại lệ IQR, tại sao không loại bỏ? Tại sao nhiệt độ gộp 3 vùng có 5.03% ngoại lệ nhưng tách vùng chỉ còn < 0.5%?"*
   - *"Vì sao phải chạy ANOVA riêng trong từng vùng? P-value gần 0 ở cỡ mẫu `n = 3.288` có đủ chứng minh quan hệ nhân quả không?"*
4. **Chống rò rỉ dữ liệu & toàn vẹn pipeline:**
   - *"Tại sao tách `train/test` ngay sau B0 theo năm? Nội suy `build_daily` trước khi chia có gây rò rỉ dữ liệu không?"*
   - *"Tại sao `StandardScaler`, `OneHotEncoder`, `PolynomialFeatures` đặt trong `Pipeline`, còn `log1p`, `sin/cos`, `t_range` đặt ở `s02.make_features`?"*
   - *"Tại sao trong `make_features` không dùng `pd.get_dummies` hay `mean()`/`quantile()`?"*
5. **Hạn chế dữ liệu & phản biện kết quả mô hình:**
   - *"Chỉ ra các hạn chế của bộ dữ liệu (lịch nghỉ, ERA5 5 điểm chưa trọng số, thời tiết quan sát vs dự báo, tự tương quan phần dư)."*
   - *"Đọc bảng sai số theo vùng và tự tương quan phần dư bậc 1 trên test 2025 — mô hình đang lệch ở đâu và vì sao?"*
6. **Demo thực chiến (`joblib` + `predict_manual`):**
   - *"Nạp `models/model.joblib` và dự đoán cho ngày X, vùng Y, thời tiết Z. Nếu người dùng gõ sai tên vùng hoặc thiếu một biến trong `DAILY_AGG_RULES` thì code xử lý thế nào?"*

### 9.3 Quy cách Agent khi user yêu cầu luyện vấn đáp
- **Khi user yêu cầu đặt câu hỏi** (theo 1 cell, 1 file, 1 chủ đề hoặc ngẫu nhiên toàn đồ án):
  - Agent đóng vai **giảng viên phản biện**: đặt câu hỏi ngắn gọn, đi thẳng vào cell code / tham số / bảng số liệu cụ thể (1–3 câu tùy yêu cầu), **chưa đưa đáp án ngay** để user tự trả lời trước.
  - Có thể hỏi vặn thêm 1 ý ngắn (*"Nếu đổi X thành Y thì sao?"*) như buổi chấm thực tế.
- **Khi user trả lời hoặc yêu cầu giải đáp:**
  - Chấm và góp ý theo đúng **3 trụ cột** (*Lý thuyết nền tảng* | *Kỹ thuật & cơ chế* | *Dữ liệu & cấu trúc dữ liệu*).
  - Chỉ rõ ý đã đạt, ý còn thiếu hoặc mang tính cảm tính dễ bị trừ điểm.
  - Cung cấp **câu trả lời mẫu ngắn gọn (3–5 câu)** bám sát code và số liệu thật để dùng ngay khi thuyết trình.
