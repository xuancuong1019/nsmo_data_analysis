# AGENTS.md — Quy tắc làm việc cho dự án DS111 (Phân tích & Dự đoán Đỉnh Phụ tải Điện)

File này định nghĩa các quy tắc bắt buộc cho AI Agent khi làm việc trên repository này.

---

## 1. Tổng quan & Tech Stack

- **Mục tiêu đồ án (DS111 - Phân tích dữ liệu):**
  1. Khám phá và phân tích các yếu tố ảnh hưởng (thời tiết, ngày nghỉ, mùa vụ) đến đỉnh phụ tải điện ngày (`peak_mw`) theo 3 miền (`north`, `central`, `south` — 1.461 ngày × 3 miền = 4.383 dòng; **không có vùng `HT`/`system`** trong mô hình) giai đoạn **01/01/2022 – 31/12/2025**.
  2. Xây dựng mô hình hồi quy tuyến tính mở rộng đa thức (1 mô hình chung cho cả 3 miền) và **Dashboard** trực quan hóa trên Jupyter Notebook (`dashboard.ipynb`) theo khung **Goal – Metric – Key Result**.
- **Môi trường chạy:** Hỗ trợ song song **Local (Windows/Linux)** và **Google Colab**.
- **Tech Stack đã chốt (theo `ARCHITECTURE.md` mục 4):**
  - Ngôn ngữ & môi trường: Python 3, Jupyter Notebook / Google Colab.
  - Thư viện được phép dùng: `requests` (API), `pandas`, `numpy` (xử lý bảng & vẽ qua `df.plot()`/`Series.plot()`), `lunar_vn` (lịch âm), `scikit-learn` (`Pipeline`, `ColumnTransformer`, `StandardScaler`, `PolynomialFeatures`, `OneHotEncoder`, `LinearRegression`, `metrics`), `scipy.stats` (`spearmanr`, `pearsonr`, `f_oneway`), `joblib` (lưu/nạp mô hình), và `matplotlib.pyplot` (**ngoại lệ duy nhất** ở `dashboard.ipynb` để ghép lưới `subplots`).
  - **Không dùng:** `seaborn`, `plotly`, `statsmodels`. Khi cần bổ sung thư viện mới ngoài danh sách trên, phải hỏi xác nhận trước.

---

## 2. Cấu trúc thư mục & Quyền dữ liệu

```text
.
├── PROJECT_CONTEXT.md            # Ngữ cảnh đồ án & ràng buộc cứng của giảng viên
├── CODEBOOK_RAW_DATA.md          # Từ điển dữ liệu thô (tham chiếu bắt buộc cho tên cột & ý nghĩa)
├── ARCHITECTURE.md               # Kiến trúc module & phân tầng dữ liệu (L0 -> L1 -> L2)
├── DECISIONS.md                  # Danh sách các điểm cần chốt (1A–1E) theo kết quả EDA
├── GUIDELINE.tex                 # Guideline chi tiết nội dung đề tài & quyết định theo giai đoạn
├── config.py                     # Hằng số toàn cục: ngày, đường dẫn, API, điểm thời tiết, biến mô hình
├── s01_raw_data.py               # Thu thập NSMO + Open-Meteo + lịch nghỉ -> data/raw/ (L0)
├── s02_preprocess.py             # Làm sạch, gộp, ghép, tạo đặc trưng, ABT -> data/interim/, data/processed/
├── s03_model.py                  # Pipeline hồi quy, chọn mô hình, lưu, demo predict -> models/
├── main.ipynb                    # Điều phối: thu thập -> tiền xử lý -> ABT -> mô hình -> demo
├── eda.ipynb                     # Section A: EDA lần 1 (raw); Section B: EDA lần 2 (processed)
├── dashboard.ipynb               # Dashboard Goal – Metric – Key Result
├── data/
│   ├── raw/                      # [L0 - READ-ONLY] Dữ liệu gốc (chỉ s01 ghi; s02 & EDA lần 1 đọc)
│   │   ├── load_raw.csv          # 70.128 dòng x 6 cột (48 mốc 30 phút/ngày)
│   │   ├── weather_raw.csv       # 525.960 dòng x 10 cột (15 điểm x 24h)
│   │   └── calendar_raw.csv      # 1.461 dòng x 10 cột (lễ, Tết, nghỉ bù, thứ)
│   ├── cache/                    # Cache JSON/CSV thô khi tải API
│   ├── interim/                  # [L1] Sản phẩm trung gian từng bước của s02
│   └── processed/                # [L2] daily_region.csv, abt.csv
└── models/                       # Lưu mô hình đóng gói (model.joblib) để demo predict (sẽ tạo khi chạy s03)
```

- **QUY TẮC BẤT DI BẤT DỊCH:** Thư mục `data/raw/` là **CHỈ ĐỌC (READ-ONLY)**. Tuyệt đối không chỉnh sửa, ghi đè, đổi tên, di chuyển hoặc xóa bất kỳ file nào trong `data/raw/`.
- Mọi kết quả trung gian lưu vào `data/interim/` (L1), dữ liệu đã gộp/làm sạch và ABT lưu vào `data/processed/` (L2).
- Bỏ qua và không động vào `.git/`, `.venv/`, `__pycache__/`, `.ipynb_checkpoints/`, `.env`.

---

## 3. Quy chuẩn Code, Coding Style & Môi trường (Local / Google Colab)

### 3.1. Môi trường, Đường dẫn & Tính tái lập
- **Không hardcode đường dẫn tuyệt đối** (cấm `D:\nsmo_data_analysis\...`, `C:\Users\...`, `/content/drive/...` cố định trong logic xử lý).
- Sử dụng `pathlib.Path` với gốc dự án cấu hình tập trung (ví dụ qua biến `PROJECT_ROOT` tự nhận diện Local/Colab hoặc biến môi trường), đọc dữ liệu qua đường dẫn tương đối như `PROJECT_ROOT / "data" / "raw" / ...`.
- **Tính tái lập (Reproducibility):** Cố định `RANDOM_SEED = 42` cho `numpy`, `random`, và mọi mô hình/thuật toán có yếu tố ngẫu nhiên.
- Chuẩn hóa `encoding="utf-8-sig"` khi xuất/đọc `.csv` có tiếng Việt để mở không lỗi trên Excel.

### 3.2. Phong cách Python (PEP 8) & Cấu trúc `.py` / `.ipynb`
- **Ngắn gọn & Pythonic:** Viết code súc tích, loại bỏ biến trung gian và các bước rườm rà không cần thiết; tận dụng tối đa hàm tích hợp sẵn và idioms của Python/Pandas. Giữ tổng mã nguồn **<< 1000 dòng** (dự kiến ~615 dòng), mỗi dòng đều giải thích được; tách rõ vào `config.py` và `s01`–`s03` thay vì copy-paste giữa các notebook.
- **Tuân thủ PEP 8 cốt lõi:**
  - Thụt lề chuẩn **4 spaces** (không dùng Tab); tách khối logic bằng dòng trống hợp lý (2 dòng trống quanh hàm/class cấp cao, 1 dòng trống giữa các bước xử lý: Import → Đọc dữ liệu → Tiền xử lý → Huấn luyện → Đánh giá/Vẽ biểu đồ).
  - Giới hạn độ dài dòng: tối đa **79 ký tự** cho dòng code, tối đa **72 ký tự** cho comment và docstring.
  - **Quy ước Import:** Đặt tất cả lệnh `import` ở đầu file/cell đầu tiên, chia **3 nhóm** cách nhau 1 dòng trống: (1) Thư viện chuẩn Python, (2) Thư viện bên thứ ba (`pandas as pd`, `numpy as np`, `sklearn`, `scipy.stats`, `joblib`, `requests`, `lunar_vn`, và `matplotlib.pyplot as plt` chỉ ở `dashboard.ipynb`), (3) Module nội bộ của dự án. Với `scikit-learn` và `scipy.stats`, import tường minh từng class/hàm cần thiết (ngắt dòng trong ngoặc nếu quá 79 ký tự).
- **Phân biệt `.py` và `.ipynb`:**
  - Với script/module `.py`: viết docstring chuẩn **PEP 257** đầy đủ cho module, class và hàm khi cần thiết.
  - Với notebook (`.ipynb`): giữ cấu trúc tuyến tính theo từng bước (`# Bước 1:`, `# Bước 2:`, ...) kèm **comment tiếng Việt** ngắn gọn giải thích ý nghĩa bước xử lý hoặc tham số quan trọng; **không** tự ý dùng OOP/class phức tạp hoặc viết wrapper thừa thãi cho các tác vụ phân tích dữ liệu đơn giản.
- **Notebook sạch & chỉ đọc khi EDA:**
  - **Không in nhận định hay insight trong code:** Code chỉ in số liệu tính từ dữ liệu (đếm, tỉ lệ, hệ số, p-value); nhận định do nhóm viết ở ô markdown sau khi đọc kết quả.
  - **EDA chỉ đọc:** `eda.ipynb` không sửa dữ liệu và không ghi vào `data/`. Mọi thay đổi xử lý thực hiện ở `s02_preprocess.py` rồi chạy lại `s02.run()`.
  - Giữ notebook (`main.ipynb`, `eda.ipynb`, `dashboard.ipynb`) chạy được tuần tự từ đầu đến cuối (*Restart & Run All*).
  - Mọi quyết định kỹ thuật (1A–1E, 2A–2D) phải đối chiếu và cập nhật thống nhất trong `DECISIONS.md`.

### 3.3. Quy ước Đặt tên & Thao tác Pandas / Scikit-learn
- **Quy ước tên tiếng Anh:** `snake_case` cho biến, hàm, cột và module; `PascalCase` cho class; `UPPER_SNAKE_CASE` cho hằng số. Tên cột ở dữ liệu đã tiền xử lý (`data/processed/` và đầu ra `s02`) đặt bằng tiếng Anh; khi EDA trên dữ liệu thô (`data/raw/`), vẫn giữ đúng tên cột gốc theo `CODEBOOK_RAW_DATA.md`.
- **Tên biến quy ước chuẩn:**
  - DataFrame chính: `df`; Series đơn lẻ: `s` hoặc tên mang nghĩa; Dictionary: `data` (hoặc `d` cho dict ánh xạ).
  - Scaler / Transformer / Encoder: viết tắt `snake_case` (`scaler`, `ss`, `ohe`, `ct`, `poly`, `log_ft`).
  - Cột mới sau biến đổi: **giữ cột gốc** và thêm hậu tố `<tên_cột_gốc>_<hậu_tố>` (ví dụ: `col_missing`, `col_log`).
  - Tập đặc trưng & biến mục tiêu: `X`, `y` (tập chia theo năm: `X_train`, `X_val`, `X_test`, `y_train`, `y_val`, `y_test`).
  - Mô hình & dự đoán: `model`, `y_pred`; chỉ số thống kê/đánh giá: `f_stat`, `p_value`, `r`, `rho`, `mae`, `rmse`, `mape`, `r2`, `mse`.
- **Thao tác Pandas & Scikit-learn tường minh:**
  - Luôn truyền **named arguments** tường minh: `kind='bar'`, `axis='index'` / `axis='columns'` (thay vì `0`/`1`), `subset=...`, `include_bias=False`, `sparse_output=False`, `handle_unknown="ignore"`.
  - Khi xử lý khuyết (nếu có): chuẩn hóa ký hiệu khuyết tự nhiên về `np.nan` (`df.replace(["?", ".", "-"], np.nan)`), ưu tiên truyền `dict` vào `df.fillna(...)`, tạo cờ khuyết bằng `.isna().astype(int)` khi cần.
  - **Đầu vào 2D cho `scikit-learn`:** Không truyền Series 1D `df['col']` vào scaler/transformer (`StandardScaler`, `PolynomialFeatures`, `OneHotEncoder`, ...); luôn truyền 2D DataFrame `df[['col']]` (và đặt trong `Pipeline` với biến đổi có học tham số).
  - **Tránh trùng intercept:** Luôn đặt `include_bias=False` trong `PolynomialFeatures` khi đứng trước `LinearRegression()`.

---

## 4. Chống rò rỉ dữ liệu (Data Leakage) & Đánh giá mô hình

### 4.1. Quy tắc xử lý thời gian & chống rò rỉ đặc thù cho bộ dữ liệu
- **Xử lý mốc `00:00:00` của NSMO:** Trong `load_raw.csv`, mỗi ngày có 48 mốc từ `00:30:00` đến `00:00:00` ngày hôm sau. Luôn căn ngày theo cột `date` (ngày truy vấn) hoặc quy ước mốc `00:00:00` thuộc ngày trước (chốt ở 1A), **không** cắt `timestamp[:10]` trực tiếp vì sẽ gán nhầm mốc `00:00:00` sang ngày kế tiếp.
- **Cấm target leakage:** Trong `load_raw.csv`, `system = north + central + south`. Tuyệt đối không đưa `system`, `peak_hour`, `mean_mw`, `date` hay phụ tải cùng thời điểm của miền khác vào tập đặc trưng dự đoán `peak_mw` (kiểm tra bằng `assert` trong `s02.make_abt()`).
- **Chia tập & phạm vi dữ liệu cho quyết định:**
  - Tuyệt đối **không** dùng `train_test_split(..., shuffle=True)` hay K-Fold ngẫu nhiên.
  - **Tập test cố định là năm 2025** (`TEST_YEAR = 2025`), chỉ đánh giá **một lần** sau khi đã chọn bậc đa thức và refit trên toàn bộ tập phát triển `dev` (2022–2024).
  - Chọn bậc đa thức bằng **k-fold theo năm trên 2022–2024 (k = 3)**.
  - Mọi quyết định tạo và chọn đặc trưng (`D4.3–D4.5`, `D5.1`, `D6.x`) **chỉ được nhìn dữ liệu 2022–2024 (`dev`)**. Kiểm tra chất lượng (EDA Section A) và phân tích mô tả dùng toàn bộ dữ liệu.
- **Vị trí biến đổi (Fit/Transform tách biệt):**
  - Biến đổi **không học tham số** (log, Fourier `doy_sin`/`doy_cos`, cờ, `t_range`) đặt trong `s02.make_features(df)` để dùng chung cho cả B4 và `predict_manual` (mỗi dòng chỉ phụ thuộc chính nó).
  - Biến đổi **học tham số** (`StandardScaler`, `OneHotEncoder`, điền theo thống kê nếu có) đặt trong `Pipeline` và **chỉ `fit` trên tập Train** (nếu `s02` cần điền theo thống kê thì tính trên 2022–2024).
- **Quyết định không dùng Lag & khung giờ:** Đã chốt **không dùng biến lag** và **không tạo đặc trưng thời tiết theo khung giờ**; thông tin theo giờ chỉ dùng để phân tích ở EDA.
- **Lưu ý dữ liệu thời tiết ERA5:** `weather_raw.csv` là dữ liệu tái phân tích thực đo (UTC+7). Cần ghi rõ trong báo cáo việc mô hình dùng thống kê thời tiết trong ngày (giả định thay thế cho dự báo thời tiết khi vận hành/demo).

### 4.2. Chuẩn đánh giá mô hình
- Báo cáo đồng thời nhiều chỉ số cho bài toán hồi quy `peak_mw` (MW): **MAE, RMSE, MAPE, R²** (và MSE theo slide). **Không dự đoán giờ đạt đỉnh** (`peak_hour` chỉ dùng phân tích ở EDA).
- Phân rã kết quả đánh giá theo **3 miền** (`north`, `central`, `south`) và theo **nhóm ngày** (ngày thường, cuối tuần, lễ, Tết Âm lịch).

---

## 5. Giới hạn an toàn & Kiểm chứng

- **Quản lý thư viện:** Không tự ý chạy `pip install` hoặc cài thư viện mới khi chưa hỏi và được người dùng xác nhận.
- **Không bịa dữ liệu:** Tuyệt đối không tự bịa tên cột, tên điểm đo, hay số liệu không có trong dataset. Luôn đối chiếu `CODEBOOK_RAW_DATA.md` và kiểm tra trực tiếp file trước khi viết code.
- **Kiểm chứng bắt buộc trước khi báo hoàn thành:** Sau mỗi bước xử lý dữ liệu hoặc huấn luyện mô hình, luôn in và kiểm tra:
  - `shape`, tên cột, kiểu dữ liệu (`dtypes`);
  - số lượng `missing values`, số dòng trùng lặp (`duplicates`), khoảng thời gian (`min`–`max`);
  - kiểm tra logic đầu ra (không có công suất âm/NaN bất thường, không bị lệch khớp khi merge NSMO–Thời tiết–Lịch).
- **Bảo mật & Git:** Không commit file `.env`, chứng chỉ `.crt`, cache API thô hoặc file dữ liệu lớn không cần thiết lên Git.

---

## 6. Quy chuẩn Học thuật & Kỹ thuật theo Slide môn DS111

### 6.1. Nguyên tắc chung & Ràng buộc cứng của Giảng viên
- **Ràng buộc dữ liệu & sản phẩm:** Số mẫu `> 200`, số đặc trưng `>= 10` (nên `~15`); có notebook/workbook thể hiện rõ luồng dữ liệu thô → dữ liệu đã xử lý. Sản phẩm nộp gồm báo cáo (~10 trang), source code và slide.
- **Code đơn giản, đúng trọng tâm:** Ưu tiên code ngắn gọn, dễ đọc, bám sát kỹ thuật trong slide; không over-engineer hay tự ý thêm kỹ thuật phức tạp khi chưa có lý do rõ ràng.
- **Kịch bản phân tích theo dạng module:** Tách quy trình thành các bước/module rõ ràng, tái sử dụng được (`config` → `cleaning/merge` → `eda` → `features` → `modeling` → `evaluation` → `dashboard`). Mọi kịch bản phân tích phải nêu rõ cơ sở từ quy trình chuẩn trong slide/tài liệu tham khảo.
- **Minh bạch kỹ thuật & cơ sở biến đổi:**
  - Trước mỗi bước biến đổi, tạo biến hoặc mã hóa dữ liệu, phải trình bày rõ **cơ sở lý thuyết/nghiệp vụ** (không làm theo cảm tính).
  - Ở mỗi giai đoạn, nêu rõ đang dùng **kỹ thuật gì, thư viện nào, công cụ nào** và vì sao chọn.

### 6.2. Quy trình EDA & Kiểm định Thống kê (theo slide `EDA`)
Thực hiện EDA theo đúng trình tự chuẩn và luôn kết luận **insight nào mang lại giá trị cao nhất** (quy luật, điểm bất thường/trái quy luật):
1. **Cấu trúc & Phân loại biến:** Kiểm tra `shape`, `dtypes`, `info()`, `head()/tail()`, chuẩn hóa `pd.to_datetime`; phân loại rõ biến định lượng (Discrete/Continuous) và định tính (Categorical/Ordinal) bằng `select_dtypes`.
2. **Dữ liệu khuyết:** Phân tích tỷ lệ khuyết; nếu cần điền khuyết phải dựa trên phân phối/xu hướng trung tâm (Mean khi đối xứng, Median khi lệch).
3. **Phân tích đơn biến (Univariate):**
   - Xu hướng trung tâm (Mean, Median, Mode) để nhận diện phân phối chuẩn / lệch phải / lệch trái / đa mode.
   - Độ phân tán (Range, Q1–Q2–Q3, `IQR = Q3 - Q1`, Variance, Std) và hình dạng (Skewness, Kurtosis).
4. **Phát hiện ngoại lệ (Outlier Detection):** Áp dụng quy tắc IQR (`Q1 - 1.5*IQR`, `Q3 + 1.5*IQR`) kết hợp Boxplot; phân tích nguyên nhân ngoại lệ (ví dụ: dịp Tết, nắng nóng cực đoan) thay vì xóa mù quáng.
5. **Phân tích tương quan (`corr`) — Bắt buộc giải thích phương pháp & `p-value`:**
   - **Pearson (`r`):** biến liên tục, quan hệ tuyến tính, phân phối gần chuẩn, ít ngoại lệ.
   - **Spearman (`ρ`):** quan hệ đơn điệu/phi tuyến, biến thứ bậc (ordinal), hoặc có ngoại lệ.
   - **Kendall (`τ`):** biến thứ hạng, mẫu nhỏ (`n < 30`) hoặc nhiều giá trị trùng.
   - Kết hợp `DataFrame.corr(method=...)` với `scipy.stats` (`pearsonr`, `spearmanr`, `kendalltau`) để báo cáo đồng thời hệ số tương quan và **p-value** (`p ≤ 0.01`, `p ≤ 0.05`, `p > 0.05`).
6. **Phân tích hai biến, nhiều biến & Chọn đặc trưng:**
   - *Số – Số:* Tương quan (**Spearman chính, Pearson đối chiếu**), hồi quy tuyến tính đơn, Scatter plot.
   - *Số – Phân loại:* So sánh trung bình theo nhóm (`groupby`), kiểm định **One-way ANOVA** (`scipy.stats.f_oneway`, mức ý nghĩa `0.05`) kết hợp Boxplot / Bar chart.
   - **Chọn đặc trưng (chỉ trên 2022–2024):** dùng phương sai thấp, tương quan (Spearman/Pearson + p-value), và ANOVA; **không dùng VIF**.

### 6.3. Quy trình Mô hình Dự đoán (theo slide `Predictive Analysis`)
- **Tư duy `Data → Insight → Decision`:** Xây dựng **1 mô hình chung cho cả 3 miền** (`north`, `central`, `south`) để dự đoán `peak_mw` (MW).
- **Lộ trình mô hình đã chốt:**
  1. Mô hình bắt buộc: **Hồi quy tuyến tính mở rộng đa thức** (`LinearRegression` + `PolynomialFeatures`), chọn bậc `best_degree` tối ưu bằng k-fold theo năm trên 2022–2024 (k = 3).
  2. Mô hình hộp đen (ví dụ LightGBM) và ranking: **tùy chọn, hiện chưa làm** (`DECISIONS.md` #22).
  3. Đóng gói đối tượng mô hình tốt nhất ra `models/model.joblib` để phục vụ **demo `predict_manual` với số liệu nhập tay** khi thuyết trình.
- **Chuẩn cài đặt Pipeline (`scikit-learn`):**
  - Đóng gói chuỗi tiền xử lý + mô hình bằng `Pipeline` + `ColumnTransformer`: biến nhiệt độ (`FEATURES_POLY`) → `StandardScaler` → `PolynomialFeatures(degree=..., include_bias=False)`; biến số còn lại (`FEATURES_NUM`) → `StandardScaler`; biến phân loại (`FEATURES_CAT`, gồm `region`, `weekday`) → `OneHotEncoder(drop="first", handle_unknown="ignore")`; cuối cùng là `LinearRegression`.
- **Đánh giá & Chẩn đoán mô hình (Good Fitting):**
  - Báo cáo **MAE, RMSE, MAPE, R²** (và MSE theo slide).
  - So sánh sai số giữa Train và Validation theo từng bậc đa thức (trên cùng một độ đo, mặc định RMSE) để phát hiện **Overfitting / Underfitting** và chọn điểm *Good Fitting*.
  - Chẩn đoán phần dư bằng `df.plot()` (phần dư theo giá trị dự đoán, theo tháng, autocorr bậc 1 theo vùng).

### 6.4. Quy chuẩn Trực quan hóa & Dashboard (theo slide `Analysis and Dashboard Construction`)
- **Tối giản thư viện vẽ:** Mọi biểu đồ ưu tiên vẽ bằng phương thức tích hợp sẵn của `pandas` (`df.plot()`, `df.plot.bar()`, `df.plot.hist()`, `df.plot.box()`, `df.plot.scatter()`, `df.plot.line()`, `df.hist()`, `df.boxplot()`, `s.plot()`). **Không dùng `seaborn`, `plotly`, `statsmodels`**. Ngoại lệ duy nhất là `matplotlib.pyplot` (`plt`) trong `dashboard.ipynb` để tạo lưới `subplots` (nếu giảng viên yêu cầu chặt hơn thì bỏ lưới, mỗi biểu đồ một ô notebook).
- **Hoàn chỉnh hiển thị biểu đồ:** Luôn đặt đầy đủ tiêu đề (`title`), nhãn trục (`xlabel`, `ylabel`), lưới (`grid`) và chú giải (`legend`) khi phù hợp. Khi dùng `plt` trong `dashboard.ipynb`, tuân thủ cấu trúc procedural theo thứ tự: khởi tạo `figsize` → vẽ biểu đồ → gắn `title`, `xlabel`, `ylabel` → `grid`, `legend`, `tight_layout()` → `plt.show()`.
- **Chọn đúng loại biểu đồ theo bản chất dữ liệu:** Line chart (xu hướng theo thời gian), Bar/Column (so sánh nhóm), Histogram (phân phối biến liên tục), Boxplot (phân phối theo nhóm & ngoại lệ), Scatter (quan hệ 2 biến số).
- **Thiết kế Dashboard (`dashboard.ipynb`):**
  - Xây dựng trực tiếp trên Jupyter Notebook theo khung **Goal – Metric (KPI) – Key Result**, đọc từ `data/processed/daily_region.csv` và `models/model.joblib`.
