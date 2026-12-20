# PROJECT_CONTEXT — Đồ án môn Phân tích dữ liệu

> File ngữ cảnh để truyền giữa các session. Phần 1–4 là hiện trạng; các phần làm tiếp thêm vào cuối (mục 6 trở đi).

## 1. Thông tin chung
- Môn: Phân tích dữ liệu (thu thập → phân tích → mô hình dự đoán). Trọng tâm KHÔNG phải xây dựng mô hình.
- Sản phẩm nộp (3): báo cáo ~10 trang, source code, slide.
- Thuyết trình: GV có thể yêu cầu lấy đối tượng mô hình, nhập tay số liệu và gọi `predict` ngay.

## 2. Quy định của GV (ràng buộc cứng)
**Nguyên tắc chung:** mọi dòng code phải giải thích được, có cơ sở rõ ràng; không viết thừa.

**Dữ liệu**
- Số mẫu > 200; số đặc trưng >= 10 (nên ~15).
- Không chọn đề tài quá nặng kiến thức domain.
- Mục tiêu: hiểu rõ dữ liệu, rút ra thông tin hữu ích (quy luật, giá trị thực tiễn).

**Quy trình & tiền xử lý**
- Kịch bản phân tích (pipeline) có cơ sở, tham khảo quy trình chuẩn từ tài liệu; không làm theo cảm tính.
- Mọi biến đổi / tạo biến / mã hóa phải có cơ sở lý thuyết hoặc kỹ thuật (không "do kinh nghiệm").
- Có workbook thể hiện luồng dữ liệu thô → dữ liệu đã xử lý.

**EDA, thống kê, trực quan**
- Dùng kỹ thuật đã học hoặc nâng cao; chọn thuật toán đặc thù phù hợp bản chất dữ liệu.
- Xét tương quan: bắt buộc giải thích chọn phương pháp nào (Pearson / Spearman / Kendall).
- Chỉ ra insight mang lại nhiều giá trị nhất từ EDA.
- Dashboard: có bố cục, nguyên lý, mục tiêu theo một triết lý thiết kế cụ thể (ví dụ Goal – Metric – Key Result).

**Mô hình ("công thức")**
- Bắt buộc 1 mô hình truyền thống (giải thích được, hiểu bản chất).
- Mô hình hộp đen để đối chiếu: tùy chọn.
- Ranking các mô hình trên cùng một tập biến độc lập: chưa rõ yêu cầu, có thể tùy chọn.
- Lưu/đóng gói đối tượng mô hình để demo `predict` với số liệu nhập tay.

**Kiến trúc code (QUAN TRỌNG)**
- Code theo dạng module (tách bước/hàm).
- Tổng code << 1000 dòng, ngắn gọn, nắm rõ từng dòng.
- Vẽ biểu đồ bằng phương thức trực tiếp từ cấu trúc dữ liệu (`df.plot()`, `Series.plot()`); không import thư viện không cần thiết chỉ để vẽ.
- Ghi rõ và nắm vững từng kỹ thuật, thư viện, công cụ dùng trong mã nguồn.
- (Ghi chú thô) "Chấm ranking theo đóng góp?" — có thể có đánh giá đóng góp thành viên.

## 3. Đề tài của nhóm
- Đề tài: **dự đoán đỉnh phụ tải điện** — phân tích cấu trúc và các yếu tố ảnh hưởng đến đỉnh phụ tải theo miền (Bắc / Trung / Nam).
- Hướng đã dự kiến: gộp dữ liệu theo ngày × vùng; mỗi dòng gồm ngày, vùng, đỉnh phụ tải trong ngày, giờ đạt đỉnh, thống kê thời tiết trong ngày (mean, max, min, biên độ...), các biến ngày nghỉ.

## 4. Dữ liệu thô đã có (chi tiết: `CODEBOOK_RAW_DATA.md`)
Giai đoạn 01/01/2022 – 31/12/2025 (1461 ngày). Code thu thập draft: `collect_data.ipynb`, `holishiet_day.ipynb` (lịch nghỉ).

| File | Quy mô | Nội dung |
|---|---|---|
| `load_raw.csv` | 70.128 × 6 | Phụ tải 30 phút (MB, MT, MN, HT) từ API NSMO; 48 mốc/ngày |
| `weather_raw.csv` | 525.960 × 10 | Thời tiết theo giờ, 15 điểm (5/vùng), Open-Meteo ERA5; 7 biến thời tiết |
| `calendar_raw.csv` | 1.461 × 10 | is_holiday, is_substitute_day, is_tet, days_before/after_holiday (cap 3), days_before/after_tet (cap 5), weekday, is_weekend |

Giới hạn đã ghi nhận: lịch nghỉ chỉ gán các ngày chắc chắn nghỉ theo Điều 111–112 Bộ luật Lao động; không có các ngày nghỉ thêm do Chính phủ quyết định.

## 5. Việc rà soát code draft (đã xong)
- Đã gom `collect_data` và `holishiet_day` thành `s01_raw_data.py` (hàm gọi API chung có cache, thử lại; bỏ phần thừa). Bảng gộp theo vùng nay thuộc tiền xử lý (`weather_region_hourly`).
- Lịch nghỉ giữ nguyên; hạn chế (thiếu ngày nghỉ thêm do Chính phủ quyết định; Tết trùng Chủ nhật chưa có ngày bù, xem `DECISIONS.md`) nêu lại trong báo cáo.
- Tài liệu môn học của nhóm (`DS111-on.pdf`, tự tổng hợp, không đảm bảo chính xác): căn cứ chọn kỹ thuật (CRISP-DM, tương quan Pearson/Spearman/Kendall, ANOVA, Pipeline sklearn, overfitting/underfitting, k-fold).
- Cần cập nhật `CODEBOOK_RAW_DATA.md` theo tên file/cột raw mới.

## 6. Quyết định đã chốt
1. Đơn vị phân tích: mỗi dòng = 1 ngày × 1 vùng (Bắc/Trung/Nam), 1461 × 3 = 4.383 dòng. Không có vùng "toàn hệ thống". Biến mục tiêu: đỉnh phụ tải ngày `peak_mw` (MW).
2. **Không dự đoán giờ đạt đỉnh** (đỉnh thường rơi 14–19h, nhiều giờ gần đỉnh nên nhãn nhiễu, ít giá trị). Thông tin theo giờ chỉ dùng phân tích ở EDA; không tạo đặc trưng thời tiết theo khung giờ.
3. Không dùng biến lag.
4. Mô hình bắt buộc: hồi quy tuyến tính mở rộng đa thức, xây bằng scikit-learn `Pipeline`. Chỉ model selection đơn giản (good fitting theo bậc đa thức). Hộp đen (vd LightGBM) và ranking: tùy chọn, không ưu tiên.
5. Một mô hình chung cho cả 3 vùng.
6. Chọn đặc trưng bằng phương sai thấp, tương quan (Spearman chính, Pearson đối chiếu), ANOVA; không dùng VIF.
7. Kỹ thuật EDA chưa chốt cứng, quyết định theo thông tin rút ra; ưu tiên insight mới, định lượng, không hiển nhiên.
8. Dashboard dùng notebook. Nhóm 3 người, guideline chỉ gợi ý nội dung phân công.
9. Lịch nghỉ giữ nguyên hiện tại, hạn chế như codebook.
10. Định dạng đầu ra: `GUIDELINE.tex` (người dùng tự compile, tập trung luồng thô → ABT → mô hình và các quyết định theo giai đoạn), `ARCHITECTURE.md`.
11. **Luồng dữ liệu ba tầng, hai tập**: `data/raw` (bất biến, toàn bộ) → `data/interim/{train,test}` (sản phẩm trung gian, ghi ra đĩa) → `data/processed/{train,test}` (`daily_region.csv` = bảng ứng viên đầy đủ, `abt.csv` = khóa `date`, `region` + target + biến đã chọn). Chi tiết ở `ARCHITECTURE.md` mục 2–3.
12. **Cấu trúc code**: `config.py`, `s01_raw_data.py`, `s02_preprocess.py`, `s03_model.py`; ba notebook lưu dạng `.py` với ô `# %%`: `main` (điều phối, hiển thị báo cáo), `eda` (Section A.1 raw, A.2 interim/train, B processed/train), `dashboard`.
13. `s02_preprocess.py` là một module gồm các hàm theo bước: B0 `clean_raw` + `split_train_test` (qua `clean_and_split`), `fit_params`, B1 `process_load`, B2 `process_weather`, B3 `merge_tables`, B4 `validate_daily` + `make_features`, B5 `make_abt`, `run`. `main` nhận về **báo cáo dạng số đếm** từng bước. Quyết định xử lý cụ thể nhóm viết trực tiếp trong module tại các điểm đã đánh dấu.
14. Quy tắc in/hiển thị: code chỉ in số liệu tính từ dữ liệu; không hardcode nhận định hay insight (nhận định do nhóm viết ở ô markdown).
15. EDA không sửa dữ liệu và không ghi vào `data/`; mọi biến đổi thực hiện ở `s02` rồi chạy lại.
16. **Quy ước tên tiếng Anh**: hàm, biến, hằng số, tên cột và giá trị phân loại đều bằng tiếng Anh (`snake_case`, `UPPER_CASE` cho hằng số). File raw `load_raw.csv`, `weather_raw.csv`, `calendar_raw.csv` mang tên cột cuối cùng ngay lúc tải ở `s01`, không có bước đổi tên về sau.
17. **EDA chia ba phần theo thời điểm** (thay cho hai section cũ):
    - **A.1** (toàn bộ raw): chỉ cấu trúc: số mẫu, kiểu, tỉ lệ thiếu, trùng hoàn toàn, khuyết ẩn (giá trị không hợp lệ), cột nguy cơ (cột có khuyết ở train hoặc test). Đầu ra: quy tắc làm sạch không học tham số (D0.x) viết vào `clean_raw`.
    - **B0 trong `s02`**: làm sạch không học tham số rồi chia train/test.
    - **A.2** (chỉ `interim/train`): cơ sở cho điền khuyết, ngoại lệ, tạo đặc trưng, mã hóa, biến đổi, co giãn (D1–D4) **và rút insight** (H1–H5). Là trọng tâm của môn phân tích dữ liệu.
    - **B** (chỉ `processed/train`, sau tiền xử lý, trước mô hình): kiểm tra bảng, chọn đặc trưng (D5.1).
18. **Thứ tự xử lý**: B0 (kiểu, bỏ trùng, khuyết ẩn → NaN, chia tập) → làm sạch từng nguồn ở mức raw (30 phút; điểm × giờ) → gộp về (ngày, vùng) → ghép (`merged`) → kiểm tra mức ngày + tạo đặc trưng (`daily_region`) → ABT. Ở mức ngày × vùng chỉ kiểm tra và gắn cờ ngoại lệ. Bảng interim: `*_clean`, `load_daily`, `weather_region_hourly`, `weather_region_daily`, `merged`.
19. **Tập test = năm 2025**, chia ngay sau B0, theo năm, không xáo trộn; train = 2022–2024 (3.288 dòng ngày × vùng), test = 1.095. Chọn mô hình bằng k-fold theo năm trên train (k = 3), refit trên train rồi đánh giá test một lần.
20. **Phạm vi dữ liệu cho quyết định**: mọi quyết định xử lý và chọn đặc trưng chỉ dùng train (A.2, B); A.1 dùng toàn bộ nhưng chỉ để đếm khuyết/định dạng. **Tham số học từ dữ liệu** (giá trị điền, ngưỡng ngoại lệ) học trên train trong `fit_params`, áp cho test.
21. **Biến nhiệt độ**: `t_min` giữ trong `daily_region`; `t_range` = `t_max` − `t_min` tính trong `make_features`; loại bớt một trong ba cột ở D5.1. Tham số thời tiết của `predict_manual` = khóa của `DAILY_AGG_RULES`.
22. **Thư viện vẽ**: ngoại lệ có lý do cho `matplotlib.pyplot` ở `dashboard` (chỉ tạo lưới `subplots`, biểu đồ vẫn vẽ bằng `df.plot`); nếu giảng viên hiểu quy định chặt hơn thì bỏ lưới.
23. **Kiểu trả về của `s02`**: `clean_raw`, `process_weather` → `(dict, report)`; `process_load`, `merge_tables`, `validate_daily` → `(DataFrame, report)`; `fit_params` → dict; `make_features` → DataFrame; `clean_and_split` → report; `make_abt` → `{split: report}`. ABT có khóa `KEY_COLS` = `date`, `region`.
24. **Vị trí biến đổi**: không học tham số (log, sin/cos, cờ) ở `s02.make_features`; học tham số: co giãn, One-Hot ở Pipeline (fit trên train); điền khuyết/ngưỡng ở `s02.fit_params` (train).
25. **Không còn vòng chạy hai lượt**: quyết định D4.3–D4.6 chốt ở A.2 trước `run()`; EDA B chỉ chọn biến rồi `make_abt()`.
26. **Quy ước code**: PEP 8 (79 ký tự/dòng, 4 dấu cách, 3 nhóm import, 2 dòng trống quanh hàm); notebook viết dạng `.py` ngăn ô bằng `# %%`.

## 7. Kiến trúc code và guideline
- Kiến trúc chi tiết: `ARCHITECTURE.md`.
- Guideline nội dung đề tài: `GUIDELINE.tex`.

## 8. Nhật ký tiến độ
- 17/12/2026: đặt tên file/cột raw theo tên cuối ngay lúc tải, bỏ toàn bộ bước rename; cần tải lại raw và cập nhật `CODEBOOK_RAW_DATA.md`. Danh sách điểm quyết định: `DECISIONS.md`.
- 18/12/2026: tách EDA thành A.1 (raw, cấu trúc) / A.2 (train, cơ sở preprocess + insight) / B (sau preprocess, chọn biến); chia train/test ngay sau B0; thêm `fit_params`, `clean_and_split`; bỏ vòng chạy hai lượt; áp PEP 8; notebook chuyển sang `.py` ô `# %%`.
