*Ghi chú nhóm: Khung này bám Template\_DS111: 6 mục Heading 1 (1 Giới thiệu, 2 Mô tả bộ dữ liệu, 3 Phương pháp, 4 Phân tích thăm dò, 5 Kết quả, 6 Kết luận), rồi Tài liệu tham khảo, Phụ lục phân công. Thân (mục 1–6) phải 5–10 trang; bìa, TLTK, phụ lục không tính. Theo yêu cầu của nhóm: không có mục hạn chế, không có dashboard, không có bảng hệ số mô hình. Các số lấy từ output đã chạy; nếu chạy lại thì đối chiếu.*

# **TRANG BÌA**

Tên đề tài (chữ in hoa, tối đa 3 dòng; cấu trúc *động từ \+ cơ sở \+ chủ đề*): **PHÂN TÍCH VÀ DỰ ĐOÁN ĐỈNH PHỤ TẢI ĐIỆN NGÀY THEO MIỀN BẰNG HỒI QUY TUYẾN TÍNH ĐA THỨC**. Nhóm \[số nhóm\]; bảng sinh viên: STT, họ tên, MSSV, ngành \[điền\]; **không ghi GVHD**; "TP. HỒ CHÍ MINH – 12/2026". Xóa khung "Chú ý" của mẫu.

# **1\. GIỚI THIỆU**

*Ghi chú nhóm: Giữ nguyên tiêu đề "GIỚI THIỆU". Đúng 2 đoạn văn, không gạch đầu dòng, khoảng 10 dòng/nửa trang.*

Đề tài phân tích các yếu tố chi phối đỉnh phụ tải điện ngày (peak\_mw, MW) của ba miền Bắc, Trung, Nam và dự đoán đỉnh này, nhằm trả lời yếu tố nào ảnh hưởng và ảnh hưởng bao nhiêu. Dữ liệu gồm phụ tải 30 phút từ Trung tâm Điều độ Hệ thống điện Quốc gia, thời tiết theo giờ tại 15 điểm (Open-Meteo, ERA5) và lịch nghỉ lễ, Tết, giai đoạn 2022–2025, gộp thành 4383 mẫu (ngày × vùng). Nhóm thực hiện theo quy trình thu thập, kiểm tra, làm sạch, gộp, chia train (2022–2024) và test (2025), phân tích thăm dò trên train, chọn 18 đặc trưng, rồi xây dựng cho mỗi miền một mô hình hồi quy tuyến tính mở rộng đa thức cho nhiệt độ cực đại, học trên thang log, bằng scikit-learn. Kết quả cho thấy độ nhạy nhiệt độ và tác động ngày nghỉ khác nhau rõ giữa các miền (Tết giảm đỉnh 48,64% ở miền Nam so với 28,06% ở miền Trung); trên test 2025, MAPE đạt 3,91% (Nam), 4,18% (Bắc) và 9,18% (Trung).

Bộ dữ liệu do nhóm tự thu thập từ API của NSMO \[1\] và Open-Meteo \[2\]; lịch nghỉ do nhóm tự xây dựng theo Bộ luật Lao động \[4\]. Đề tài và bộ dữ liệu do nhóm tự phân tích, không dựa trên đề tài hay dự án mẫu nào khác, và chưa từng dùng cho đồ án môn học khác \[nhóm xác nhận\]. Nhóm có sử dụng công cụ AI để hỗ trợ \[nêu cụ thể hỗ trợ việc gì\], mọi kết quả trong báo cáo do nhóm chạy và kiểm tra lại. Code và dữ liệu được nộp kèm theo quy định \[nếu data \> 60 MB: nêu file docx chứa link Drive\].

# **2\. MÔ TẢ BỘ DỮ LIỆU**

Bộ dữ liệu phân tích do nhóm **tự thu thập** từ hai API công khai \[1, 2\] và tự dựng lịch nghỉ, giai đoạn 01/01/2022–31/12/2025 (1461 ngày). Gồm ba bảng thô (Bảng 1).

| Bảng thô | Kích thước | Mỗi dòng là | Nội dung |
| :---- | :---- | :---- | :---- |
| load\_raw | 70 128 × 6 | mốc 30 phút | Phụ tải Bắc, Trung, Nam, hệ thống (MW); 48 mốc/ngày |
| weather\_raw | 525 960 × 10 | điểm × giờ | 7 biến thời tiết tại 15 điểm |
| calendar\_raw | 1461 × 10 | ngày | Cờ lễ, Tết, nghỉ bù; khoảng cách tới lễ/Tết; thứ |

*Bảng 1\. Ba bảng dữ liệu thô.*

## **2.1. Phương pháp thu thập**

Phụ tải: gọi API NSMO \[1\] lần lượt từng ngày, mỗi lần trả 48 mốc 30 phút (từ 00:30 đến 00:00 ngày kế), toàn bộ 48 mốc tính cho ngày gọi API. Thời tiết: gọi API lưu trữ Open-Meteo \[2\] (mô hình ERA5 \[3\]) theo từng điểm và từng năm, lấy 7 biến theo giờ (nhiệt độ, nhiệt độ cảm nhận, độ ẩm, mưa, mây, bức xạ sóng ngắn, gió) tại 5 điểm mỗi vùng (Bắc: Hà Nội, Hải Phòng, Bắc Ninh, Quảng Ninh, Thái Nguyên; Trung: Đà Nẵng, Huế, Quy Nhơn, Nha Trang, Buôn Ma Thuột; Nam: TP.HCM, Biên Hòa, Bình Dương, Cần Thơ, Vũng Tàu). Lịch: sinh bằng chương trình theo Điều 111 (khoản 3\) và Điều 112 Bộ luật Lao động \[4\]: Tết Dương lịch, 30/4, 1/5, 2/9, Giỗ Tổ (10/3 âm lịch, đổi âm lịch bằng thư viện lunar\_vn), 4 ngày Tết Âm lịch (30 Tết đến mùng 3), nghỉ bù khi lễ trùng Chủ nhật. Nhóm chỉ gán các ngày chắc chắn nghỉ; việc Thủ tướng Chính phủ hoán đổi ngày nghỉ hằng năm cho Tết và 2/9 không suy ra được nên không có trong lịch. Mỗi lần gọi API có lưu cache và thử lại tối đa 3 lần, kiểm tra nội dung trả về chứ không chỉ mã HTTP.

## **2.2. Mô tả cột và thống kê ban đầu**

Sau khi gộp về mức ngày × vùng, bảng có 4383 dòng (train 3288, test 1095\) và 21 cột: 2 khóa (date, region), 1 biến mục tiêu (peak\_mw) và 18 đặc trưng gồm 14 biến số, 3 biến nhị phân và 1 biến phân loại (weekday); các biến đều được tạo từ ba bảng thô. Dữ liệu thô không có dòng trùng; thời tiết và lịch không khuyết hay vượt miền giá trị hợp lệ; phụ tải có đúng 3 mốc bằng 0,0 xuất hiện đồng thời ở cả ba vùng (25/01, 03/06, 05/10/2025) trong khi các mốc kề bình thường. Sau xử lý, bảng không còn giá trị khuyết. Bảng 2 mô tả các biến cốt lõi; bảng đầy đủ ở Phụ lục A.

| STT | Tên cột | Kiểu | Phạm vi (train) | Giải thích |
| :---- | :---- | :---- | :---- | :---- |
| 1 | peak\_mw | float | \[min–max từ describe()\] | Đỉnh phụ tải ngày của vùng (MW), max 48 mốc |
| 2 | region | str | Bắc, Trung, Nam | Vùng (khóa) |
| 3 | t\_max | float | 9,86–38,74 °C | Nhiệt độ cao nhất ngày |
| 4 | t\_range | float | 0,76–13,60 °C | Biên độ nhiệt ngày |
| 5 | rh\_min | float | 24,6–93,4 % | Độ ẩm tương đối thấp nhất ngày |
| 6 | rad\_sum | float | 385,8–7 632,2 Wh/m² | Tổng bức xạ sóng ngắn ngày |
| 7 | rain\_hours | int | 0–24 giờ | Số giờ có mưa trong ngày |
| 8 | is\_holiday | int | 0/1 | Ngày lễ (gồm nghỉ bù) |
| 9 | is\_tet | int | 0/1 | 4 ngày Tết (30 Tết đến mùng 3\) |
| 10 | days\_before\_tet | int | 0–5 ngày | Số ngày tới Tết gần nhất, chặn ở 5 |
| 11 | weekday | int | 0–6 | Thứ trong tuần (0 \= thứ Hai) |

*Bảng 2\. Mô tả các cột cốt lõi của bộ dữ liệu (bảng đầy đủ ở Phụ lục A).*

*Ghi chú nhóm: Phạm vi lấy từ output EDA mục 8 (min/max trên train, gộp ba vùng). Chỉ còn* peak\_mw *thiếu: chạy* daily\["peak\_mw"\].describe() *(hoặc theo vùng) rồi điền; nếu muốn, ghi "Bắc 5 448–26 240" theo từng vùng ở mức 30 phút từ output mục 1\.*

# **3\. PHƯƠNG PHÁP PHÂN TÍCH**

## **3.1. Quy trình tổng thể**

Nhóm theo quy trình chuẩn CRISP-DM \[5\], điều chỉnh cho bài toán: (1) thu thập, (2) kiểm tra cấu trúc dữ liệu thô, (3) làm sạch và gộp về mức ngày × vùng, (4) chia train/test theo năm, (5) phân tích thăm dò trên train làm cơ sở cho tạo đặc trưng, (6) tạo và chọn đặc trưng, (7) xây dựng và chọn tham số mô hình bằng k-fold theo năm trên train, (8) đánh giá trên test một lần. Dữ liệu thô bất biến; mọi bảng sau đó sinh ra bằng chương trình và chạy lại được từ dữ liệu thô. Test (2025) không được dùng để quyết định bất cứ bước nào (EDA, điền khuyết, chọn đặc trưng, chọn bậc) mà chỉ để đánh giá.

**\[HÌNH 1 – quy trình\]** Tự vẽ, sơ đồ khối ngang, kích thước vừa phải (không dùng lại hình mẫu). Khối: Thu thập (NSMO, Open-Meteo, lịch) → Kiểm tra raw → Làm sạch \+ nội suy 3 mốc 0,0 → Gộp (thời tiết: trung bình 5 điểm theo giờ rồi thống kê ngày; phụ tải: max ngày; ghép lịch) → Chia train 2022–2024 / test 2025 → EDA (chỉ train) → Tạo \+ chọn đặc trưng → ABT → Pipeline mỗi vùng (chuẩn hóa, One-Hot, đa thức) → k-fold theo năm chọn bậc → Đánh giá test (một lần). Vẽ một đường ranh giới train/test trước khối "Đánh giá". Ghi 3 tầng dữ liệu raw / interim / processed dưới sơ đồ nếu còn chỗ.

*Hình 1\. Quy trình phân tích đỉnh phụ tải điện theo miền.*

## **3.2. Tiền xử lý**

* **Giá trị không hợp lệ → NaN** theo miền vật lý thông dụng (phụ tải ≥ 0,1 MW; độ ẩm, mây trong \[0, 100\]; bức xạ ≤ 1400 W/m², xấp xỉ hằng số mặt trời); mưa, gió, bức xạ bằng 0 là giá trị thật nên không bị chặn. Trùng khóa thì dừng để kiểm tra tay, không tự chọn dòng.  
* **Mốc phụ tải bằng 0,0:** 3 mốc đồng thời ở 3 vùng, mốc kề bình thường nên coi là lỗi dữ liệu; thay bằng nội suy tuyến tính theo thời gian, chỉ lấp đoạn khuyết tối đa 2 giờ. Thực hiện trước khi lấy max vì nếu đỉnh thật rơi vào mốc lỗi thì đỉnh ngày bị thấp mà không nhận ra. Quy tắc này cố định, áp dụng như nhau cho mọi mốc nên không gây rò rỉ dù 3 mốc nằm ở năm 2025\.  
* **Giữ nguyên ngoại lệ:** phụ tải 30 phút gần đối xứng (độ lệch từ −0,20 đến 0,17), ngoại lệ theo IQR chỉ 0,26%–0,75%; biến mục tiêu là max nên cắt ngoại lệ sẽ mất đỉnh thật. Ở mức ngày, các ngày ngoại lệ chủ yếu là đuôi thấp trùng Tết, lễ, cuối tuần (Nam 77/78, Bắc 19/22 ngày): giảm tải thật nên không loại.  
* **Gộp về ngày × vùng:** peak\_mw là max các mốc trong ngày. Thời tiết: trung bình đều 5 điểm của vùng theo từng giờ (chưa có trọng số tiêu thụ điện theo tỉnh), sau đó thống kê ngày; thứ tự không gian trước, thời gian sau để một điểm nóng cục bộ không kéo lệch max của cả vùng. Chọn thống kê theo bản chất vật lý \[6, 7\]: max/min cho cực trị gây đỉnh, mean cho nền, sum cho đại lượng tích lũy (mưa, bức xạ). Có 15 thống kê ứng viên, tập con được chọn sau EDA.

## **3.3. Tạo đặc trưng và mã hóa**

Mỗi biến đổi dựa trên kết quả EDA ở mục 4:

* year\_idx (năm − 2022): xu hướng tăng trưởng theo năm.  
* doy\_sin, doy\_cos, doy\_sin2, doy\_cos2: mùa vụ liên tục (ngày 365 kề ngày 1\) bằng chuỗi Fourier \[8\] thay cho tháng rời rạc; cặp bậc 2 bắt đỉnh kép của miền Bắc.  
* t\_range \= t\_max − t\_min: t\_max, t\_min, t\_range cộng tuyến hoàn toàn nên chỉ giữ hai.  
* is\_near\_holiday: cận lễ chỉ ảnh hưởng 1 ngày liền kề nên dùng cờ; cận Tết đơn điệu từ 0 đến 5 nên giữ dạng số days\_before/after\_tet.  
* weekday: One-Hot bỏ một cột vì thứ Bảy khác Chủ nhật; biến phân loại không có thứ tự nên không dùng Label Encoding.  
* StandardScaler cho biến liên tục: thang đo chênh nhiều bậc và giữ ổn định số học khi lên bậc đa thức; không dùng min-max vì giá trị cực đoan thật kéo co cả thang. Cờ 0/1 giữ nguyên.

Các phép biến đổi học tham số (chuẩn hóa, One-Hot) nằm trong Pipeline và chỉ được học trên train để tránh rò rỉ thông tin từ test.

## **3.4. Mô hình và đánh giá**

Mô hình truyền thống là hồi quy tuyến tính \[9\], có thể giải thích được: dự đoán là tổ hợp tuyến tính của các biến, mở rộng đa thức cho t\_max để biểu diễn quan hệ cong nhiệt độ – phụ tải (độ chênh Spearman so với Pearson của t\_max dương). Do nền, độ dốc nhiệt và cú sốc ngày nghỉ khác nhau theo miền, nhóm xây **mỗi miền một mô hình** cùng cấu trúc Pipeline, bậc đa thức riêng. Biến mục tiêu lấy log(peak\_mw) vì tăng trưởng và tác động ngày nghỉ tính theo %, nên cộng trên thang log tương ứng nhân trên thang MW. Bậc đa thức (thử bậc 1–8) chọn bằng k-fold theo năm (k \= 3, mỗi năm của train lần lượt làm tập kiểm định, không xáo trộn để không chia rời các ngày liền kề), độ đo RMSE trung bình các fold. Sau đó mô hình được huấn luyện lại trên toàn bộ train và đánh giá trên test một lần bằng MAE, RMSE, MAPE và R² *tính riêng từng miền* (gộp ba miền làm R² cao giả tạo do chênh quy mô). Để đối chiếu, nhóm làm thêm (i) ablation: bỏ nhóm biến thời tiết, bỏ nhóm biến lịch, xu hướng và mùa vụ giữ nguyên; (ii) hai mô hình hộp đen RandomForest và GradientBoosting trên cùng tập biến. Mô hình đã huấn luyện được lưu bằng joblib để dự đoán từ số liệu nhập tay.

# **4\. PHÂN TÍCH THĂM DÒ**

*Ghi chú nhóm: Mọi số ở mục này tính trên train 2022–2024, bám output* eda.ipynb*. Mỗi hình có tiêu đề, nhãn trục kèm đơn vị, chú thích dưới hình và một đoạn "Giải thích" (như mẫu). Vẽ bằng* df.plot()*.*

## **4.1. Xu hướng và mùa vụ**

Đỉnh phụ tải trung bình tăng ở cả ba miền (2022 → 2024: Trung 3 610 → 4 445 MW, Bắc 17 990 → 20 891 MW, Nam 16 918 → 18 458 MW) nhưng không đều: năm 2023 Trung \+16,25%, Bắc \+5,42%, Nam −0,39%; năm 2024 Bắc \+10,15%, Nam \+9,53%, Trung \+5,90%. Mùa vụ lệch pha giữa các miền (Hình 2).

**\[HÌNH 2 – xu hướng và mùa vụ\]** Biểu đồ đường: đỉnh phụ tải trung bình theo tháng, 3 đường (Bắc, Trung, Nam), train. Nguồn: eda.ipynb mục 3 (ô cuối). Trục x: tháng; trục y: Đỉnh phụ tải (MW). Câu hỏi: tăng trưởng và pha mùa vụ ba miền có giống nhau không?

*Hình 2\. Đỉnh phụ tải trung bình theo tháng và vùng (train).*

**Giải thích:** cả ba miền cùng đáy ở tháng 1–2 (Tết); Nam cao nhất tháng 3–5, Trung tháng 6–8, Bắc có hai vùng cao (tháng 6–8 và 11–12). Vì vậy nhóm dùng year\_idx cho xu hướng, hai cặp sin/cos cho mùa vụ, và mô hình riêng từng miền để mỗi miền học pha riêng.

## **4.2. Nhiệt độ và đỉnh phụ tải**

Độ nhạy với nhiệt độ khác nhau cả về nền lẫn độ dốc (Hình 3, đọc từ trung bình theo khoảng 2 °C, chưa hiệu chỉnh mùa vụ và ngày nghỉ): miền Nam tăng gần tuyến tính, từ 27–29 °C lên 35–37 °C tăng 3 618 MW (≈ 450 MW/°C); miền Trung tăng đều (≈ 100 MW/°C); miền Bắc đi ngang dưới khoảng 31 °C rồi tăng mạnh (≈ 460 MW/°C từ 29–31 °C lên 35–37 °C).

**\[HÌNH 3 – nhiệt độ\]** Đường có marker: đỉnh phụ tải TB theo khoảng t\_max (bước 2 °C), 3 đường theo vùng. Nguồn: eda.ipynb mục 4, hình thứ nhất. Trục x: khoảng t\_max (°C); trục y: Đỉnh phụ tải (MW). Câu hỏi: độ nhạy và ngưỡng nhiệt của ba miền có giống nhau không? (Không dùng scatter để tiết kiệm chỗ.)

*Hình 3\. Đỉnh phụ tải trung bình theo khoảng nhiệt độ tối đa (train).*

**Giải thích:** ba đường có nền và độ dốc khác nhau, riêng Bắc có điểm uốn quanh 31 °C; quan hệ cong. Đây là cơ sở để thêm số hạng đa thức cho t\_max và tách mô hình theo miền thay vì ép ba miền chung một đường thẳng.

## **4.3. Ngày nghỉ, thứ trong tuần và khoảng cách tới lễ/Tết**

So với ngày thường, ngày nghỉ làm đỉnh giảm mạnh nhất ở miền Nam (Hình 4): Tết −48,64% (Nam), −34,55% (Bắc), −28,06% (Trung); lễ −29,06%, −21,39%, −14,41%; cuối tuần −13,96%, −6,31%, −5,13%. ANOVA một yếu tố làm riêng từng miền cho p \< 0,001 ở cả ba miền (chỉ dùng để sàng lọc, vì các ngày liền kề tự tương quan nên p có xu hướng lạc quan). Thứ Hai đến thứ Sáu gần như ngang nhau, thứ Bảy và Chủ nhật khác rõ (Nam: 17 164 MW xuống 13 976 MW, giảm thêm 3 188 MW), nên dùng weekday thay vì cờ cuối tuần. Đỉnh giảm đơn điệu khi tiến gần Tết trong 5 ngày, còn với ngày lễ chỉ giảm rõ ở ngày liền kề.

**\[HÌNH 4 – loại ngày\]** Biểu đồ cột nhóm: chênh lệch đỉnh phụ tải so với ngày thường (%) theo loại ngày (cuối tuần, lễ, Tết) × vùng. Nguồn: eda.ipynb mục 5, hình thứ nhất. Trục y: Chênh lệch (%). Câu hỏi: ngày nghỉ ảnh hưởng bao nhiêu và có giống nhau giữa các miền không?

*Hình 4\. Chênh lệch đỉnh phụ tải so với ngày thường theo loại ngày (train).*

**Giải thích:** cú sốc ngày nghỉ tăng theo thứ tự cuối tuần, lễ, Tết ở cả ba miền và mạnh nhất ở Nam; do đó cần cờ riêng cho lễ, Tết, dạng số cho khoảng cách tới Tết, cờ cho ngày cận lễ.

## **4.4. Tương quan và nghịch lý Simpson**

Nhóm dùng Spearman làm hệ số chính: đo quan hệ đơn điệu, không giả định tuyến tính (quan hệ nhiệt độ cong), không đổi khi lấy log, dùng được cho biến nhị phân/thứ bậc nhiều giá trị trùng. Pearson dùng đối chiếu: độ chênh \|r\_S\| − \|r\_P\| dương rõ cho thấy quan hệ cong. Không dùng Kendall vì n \= 3288 đủ lớn. Hệ số tính trong từng miền vì tương quan gộp ba miền bị méo do chênh nền (nghịch lý Simpson, Bảng 3): ví dụ rad\_sum là −0,033 (p \= 0,060, không có ý nghĩa) khi gộp nhưng dương có ý nghĩa ở cả ba miền.

| Biến | Gộp 3 miền | Trung | Bắc | Nam |
| :---- | :---- | :---- | :---- | :---- |
| rad\_sum | −0,033 | 0,226 | 0,158 | 0,245 |
| t\_range | 0,367 | 0,203 | 0,129 | 0,076 |
| rh\_min | −0,246 | −0,291 | −0,181 | −0,075 |

*Bảng 3\. Hệ số Spearman với* peak\_mw*: gộp ba miền và theo từng miền (train).*

## **4.5. Chọn đặc trưng**

Từ 15 thống kê thời tiết ứng viên cùng các biến lịch, nhóm chọn 18 đặc trưng bằng ba sàng lọc trên train, làm trong từng miền. (i) Phương sai thấp (min-max, ngưỡng 0,01): loại is\_substitute\_day. (ii) Tương quan giữa các ứng viên: hai biến cùng đại lượng vật lý có \|ρ\| \> 0,8 ở ít nhất một miền thì giữ một, ưu tiên cực trị ngày vì biến mục tiêu là đỉnh ngày: giữ t\_max, rad\_sum, rain\_hours, rh\_min, wind\_mean, cloud\_mean; loại t\_mean, at\_max, at\_mean, rad\_max, rain\_sum, rain\_max, rh\_mean, wind\_max; t\_min đã nằm trong t\_range. rain\_hours được chọn thay rain\_sum vì rain\_sum lệch phải mạnh (độ lệch 5,00 so với −0,23). (iii) ANOVA cho biến lịch: giữ weekday, is\_holiday, is\_near\_holiday, is\_tet, days\_before/after\_tet; loại is\_weekend (đã có weekday) và days\_before/after\_holiday (thay bằng is\_near\_holiday). Các cặp còn tương quan cao (rad\_sum–t\_range tới 0,874, rh\_min–t\_range tới −0,852) thuộc các đại lượng vật lý khác nhau nên giữ.

# **5\. KẾT QUẢ PHÂN TÍCH**

## **5.1. Chọn bậc đa thức**

Bậc có RMSE kiểm định thấp nhất (Bảng 4): Trung bậc 2 (496,6 MW), Bắc bậc 2 (1 383,6 MW), Nam bậc 1 (1 452,9 MW). Tăng bậc làm RMSE train giảm nhưng RMSE kiểm định không cải thiện, đặc biệt ở Bắc và Nam: dấu hiệu khớp quá mức. Ở Trung bậc 2 chỉ hơn bậc 1 khoảng 0,3 MW nên lợi ích thực tế nhỏ. So với thang thô, log cho RMSE kiểm định thấp hơn ở Bắc (1 383,6 so với 1 450,4 MW) và Nam (1 452,9 so với 1 480,3 MW), kém hơn ở Trung 16,4 MW (3,4%); nhóm giữ log vì tác động tăng trưởng và ngày nghỉ tính theo %.

| Bậc | Trung (train) | Trung (val) | Bắc (train) | Bắc (val) | Nam (train) | Nam (val) |
| :---- | :---- | :---- | :---- | :---- | :---- | :---- |
| 1 | 318,2 | 496,9 | 1 046,8 | 1 456,4 | 690,5 | **1 452,9** |
| 2 | 318,0 | **496,6** | 991,8 | **1 383,6** | 690,1 | 1 461,0 |
| 3 | 317,6 | 500,9 | 956,5 | 1 401,5 | 689,9 | 1 473,8 |
| 4 | 317,6 | 500,9 | 951,0 | 1 404,3 | 689,5 | 1 475,6 |
| 5 | 317,5 | 503,6 | 947,8 | 1 407,9 | 688,6 | 1 475,2 |
| 6 | 316,2 | 502,3 | 929,2 | 1 415,0 | 688,0 | 1 478,1 |
| 7 | 315,2 | 505,0 | 924,2 | 1 413,7 | 687,4 | 1 485,1 |
| 8 | 314,8 | 503,7 | 922,5 | 1 426,9 | 687,3 | 1 479,8 |

*Bảng 4\. RMSE (MW) theo bậc đa thức, trung bình 3 fold theo năm (in đậm \= bậc chọn).*

*Ghi chú nhóm: Nếu thiếu chỗ: rút gọn Bảng 4 còn bậc 1–5. Ba hình RMSE theo bậc (*main.ipynb *mục 8.1) để phụ lục nếu muốn.*

## **5.2. Kết quả trên tập test 2025**

Mô hình cho kết quả tốt nhất ở Nam, kém nhất ở Trung (Bảng 5). Test kém train rõ nhất ở Trung (R² 0,12 so với 0,62; MAPE 9,18% so với 6,25%); R² trên test phụ thuộc phương sai của năm 2025 nên cần đọc cùng MAPE. Phần dư trung bình khác 0 và khác dấu theo miền (Trung −223,7, Bắc \+392,4, Nam \+295,7 MW; dương là dự đoán thấp hơn thực tế), tức lệch mức chung chứ không chỉ nhiễu từng ngày. Một nguyên nhân là đỉnh năm 2025 vượt phạm vi train: Bắc 29 048 MW so với 26 240 MW (+10,7%), Trung 7 872 MW so với 6 498 MW (+21,1%), còn Nam không vượt (22 575 so với 22 671 MW). Các ngày sai lớn nhất của Bắc đều ở tháng 7–8 với đỉnh thực tế trên 26 400 MW, nằm ngoài miền giá trị đã học.

| Tập | Miền | MAE | RMSE | MAPE (%) | R² |
| :---- | :---- | :---- | :---- | :---- | :---- |
| Train | Trung | 257,29 | 344,84 | 6,25 | 0,622 |
| Train | Bắc | 806,57 | 1 034,66 | 4,24 | 0,770 |
| Train | Nam | 590,74 | 779,20 | 3,55 | 0,891 |
| Test | Trung | 406,68 | 506,38 | 9,18 | 0,119 |
| Test | Bắc | 944,80 | 1 266,65 | 4,18 | 0,653 |
| Test | Nam | 715,75 | 938,63 | 3,91 | 0,845 |

*Bảng 5\. Sai số của mô hình (MAE, RMSE: MW).*

**\[HÌNH 5 – thực tế so với dự đoán\]** 3 panel xếp dọc (Bắc, Trung, Nam), mỗi panel hai đường: thực tế và dự đoán theo ngày, test 2025\. Nguồn: ô vẽ "thực tế so với dự đoán" (hàng 3\) trong dashboard.ipynb; chỉ lấy hình, không đưa dashboard vào báo cáo. Trục x: Ngày; trục y: Đỉnh phụ tải (MW).

*Hình 5\. Đỉnh phụ tải thực tế và dự đoán trên tập test 2025\.*

**Giải thích:** mô hình bám nhịp tuần và mùa vụ; chỗ lệch chủ yếu là các đỉnh tháng 7–8 của Bắc (dự đoán thấp hơn thực tế) và mức nền của Trung.

**\[HÌNH 6 – phần dư theo tháng\]** Đường có marker: phần dư trung bình theo tháng, 3 đường theo vùng, test 2025\. Nguồn: main.ipynb mục 8.4, hình resid\_month. Trục x: Tháng; trục y: Phần dư TB (MW).

*Hình 6\. Phần dư trung bình theo tháng và miền (test 2025).*

**Giải thích:** sai số có tính mùa vụ và khác nhau theo miền: Bắc (tháng 8\) và Nam (tháng 8, 12\) có phần dư dương lớn, tức dự đoán thấp; Trung có phần dư âm ở phần lớn các tháng, nổi bật tháng 11, tức dự đoán cao hơn thực tế.

## **5.3. Đóng góp của từng nhóm biến (ablation)**

Mô hình đầy đủ có RMSE thấp nhất ở cả ba miền (Bảng 6). Bỏ biến thời tiết làm sai số tăng rõ nhất ở Trung (RMSE 506 → 645 MW, R² chuyển âm); bỏ biến lịch làm sai số tăng mạnh ở Bắc (1 267 → 1 895 MW) và đặc biệt ở Nam (939 → 2 224 MW). Như vậy mức hữu ích của từng nhóm biến khác nhau theo miền: lịch chi phối Nam, thời tiết quan trọng nhất ở Trung.

| Kịch bản | RMSE Trung (MW) | RMSE Bắc (MW) | RMSE Nam (MW) | R² Trung | R² Bắc | R² Nam |
| :---- | :---- | :---- | :---- | :---- | :---- | :---- |
| Đầy đủ | 506,4 | 1 266,7 | 938,6 | 0,119 | 0,653 | 0,845 |
| Bỏ thời tiết | 644,9 | 1 460,2 | 973,8 | −0,429 | 0,539 | 0,833 |
| Bỏ lịch | 547,1 | 1 894,5 | 2 224,4 | −0,028 | 0,224 | 0,129 |

*Bảng 6\. Sai số trên test theo kịch bản bỏ nhóm biến.*

## **5.4. Đối chiếu mô hình hộp đen**

Trên cùng tập biến (Bảng 7), ở Bắc RandomForest và GradientBoosting sai nhiều hơn rõ (RMSE khoảng 2 030 so với 1 267 MW): mô hình cây không dự đoán vượt khoảng giá trị target đã thấy trong train, trong khi đỉnh test của Bắc vượt đỉnh train; hồi quy tuyến tính ngoại suy được theo year\_idx và nhiệt độ. Ở Nam mô hình tuyến tính cũng tốt hơn (938,6 so với 1 092–1 112 MW). Ở Trung cây nhỉnh hơn (469,3 so với 506,4 MW) nhưng R² vẫn thấp (0,24), cho thấy khó khăn của Trung không nằm ở dạng mô hình.

| Mô hình | RMSE Trung (MW) | RMSE Bắc (MW) | RMSE Nam (MW) | R² Trung | R² Bắc | R² Nam |
| :---- | :---- | :---- | :---- | :---- | :---- | :---- |
| Tuyến tính \+ đa thức \+ log | 506,4 | 1 266,7 | 938,6 | 0,119 | 0,653 | 0,845 |
| RandomForest | 477,0 | 2 037,0 | 1 112,1 | 0,218 | 0,102 | 0,782 |
| GradientBoosting | 469,3 | 2 029,1 | 1 091,9 | 0,243 | 0,109 | 0,790 |

*Bảng 7\. So sánh mô hình tuyến tính với hai mô hình cây trên test.*

*Ghi chú nhóm: Các bảng ablation và hộp đen chạy trên test nhưng chỉ để báo cáo, không dùng chọn/sửa mô hình; câu này đã nằm ở mục 3.4 ("Test không được dùng để quyết định..."), không cần nhắc lại.*

# **6\. KẾT LUẬN**

Đề tài phân tích các yếu tố ảnh hưởng đến đỉnh phụ tải điện ngày của ba miền Việt Nam và xây dựng mô hình dự đoán, trên bộ dữ liệu nhóm tự thu thập gồm phụ tải 30 phút, thời tiết ERA5 tại 15 điểm và lịch nghỉ giai đoạn 2022–2025. Sau khi làm sạch, gộp về ngày × vùng và phân tích thăm dò trên train, nhóm chọn 18 đặc trưng và xây dựng cho mỗi miền một hồi quy tuyến tính mở rộng đa thức cho t\_max trên thang log. Ba phát hiện chính: độ nhạy nhiệt độ khác nhau rõ (Nam ≈ 450, Trung ≈ 100 MW/°C, Bắc có ngưỡng quanh 31 °C); ngày nghỉ làm đỉnh giảm mạnh nhất ở miền Nam (Tết −48,64%, lễ −29,06%); tương quan gộp ba miền bị méo (nghịch lý Simpson) nên bắt buộc phân tích và mô hình hóa theo từng miền. Trên test 2025, MAPE đạt 3,91% (Nam), 4,18% (Bắc), 9,18% (Trung); mô hình tuyến tính tốt hơn RandomForest và GradientBoosting ở Bắc và Nam nhờ ngoại suy được khi đỉnh năm 2025 vượt phạm vi train. Kết quả ablation cho thấy biến lịch quan trọng nhất ở Nam, biến thời tiết quan trọng nhất ở Trung.

# **TÀI LIỆU THAM KHẢO**

*Ghi chú nhóm: Đúng kiểu mẫu: \[n\] tác giả, tên, năm; tài liệu internet có link và ngày truy cập. Số thứ tự theo thứ tự xuất hiện trong Word. Nhãn trích trong thân (nsmo, openmeteo, bld, era5, crispdm, hyndmanfan, wang, fpp3, islr) đổi thành \[n\] khi sang Word. Kiểm tra lại thông tin xuất bản.*

\[1\] Trung tâm Điều độ Hệ thống điện Quốc gia. Dữ liệu phụ tải hệ thống điện. Link: [https\://www\.nsmo.vn](https://www.nsmo.vn/) \[ngày truy cập\].

\[2\] Open-Meteo. Historical Weather API. Link: [https\://open-meteo.com](https://open-meteo.com/) \[ngày truy cập\].

\[3\] H. Hersbach et al., The ERA5 global reanalysis, Quarterly Journal of the Royal Meteorological Society, 146, 2020\.

\[4\] Quốc hội, Bộ luật Lao động số 45/2019/QH14 (Điều 111, 112), 2019\.

\[5\] P. Chapman et al., CRISP-DM 1.0: Step-by-step data mining guide, 2000\.

\[6\] R. J. Hyndman, S. Fan, Density forecasting for long-term peak electricity demand, IEEE Transactions on Power Systems, 25(2), 2010\.

\[7\] P. Wang, B. Liu, T. Hong, Electric load forecasting with recency effect: a big data approach, International Journal of Forecasting, 32(3), 2016\.

\[8\] R. J. Hyndman, G. Athanasopoulos, Forecasting: Principles and Practice, 3rd ed., OTexts, 2021\.

\[9\] G. James, D. Witten, T. Hastie, R. Tibshirani, An Introduction to Statistical Learning, 2nd ed., Springer, 2021\.

# **PHỤ LỤC A. MÔ TẢ ĐẦY ĐỦ CÁC CỘT CỦA ABT**

| STT | Tên cột | Kiểu | Phạm vi (train) | Giải thích |
| :---- | :---- | :---- | :---- | :---- |
| 1 | date | datetime | 2022–2025 | Ngày (khóa) |
| 2 | region | str | Bắc, Trung, Nam | Vùng (khóa) |
| 3 | peak\_mw | float | \[describe()\] | Đỉnh phụ tải ngày (MW); biến mục tiêu |
| 4 | t\_max | float | 9,86–38,74 | Nhiệt độ cao nhất ngày (°C), nhánh đa thức |
| 5 | t\_range | float | 0,76–13,60 | Biên độ nhiệt ngày (°C) |
| 6 | rh\_min | float | 24,6–93,4 | Độ ẩm thấp nhất ngày (%) |
| 7 | rad\_sum | float | 385,8–7 632,2 | Tổng bức xạ sóng ngắn ngày (Wh/m²) |
| 8 | rain\_hours | int | 0–24 | Số giờ có mưa |
| 9 | cloud\_mean | float | 0–100 | Độ che phủ mây trung bình (%) |
| 10 | wind\_mean | float | 2,84–30,99 | Tốc độ gió trung bình (km/h) |
| 11 | days\_before\_tet | int | 0–5 | Số ngày tới Tết gần nhất (chặn 5\) |
| 12 | days\_after\_tet | int | 0–5 | Số ngày kể từ Tết gần nhất (chặn 5\) |
| 13 | year\_idx | int | 0–2 (test: 3\) | Năm − 2022 |
| 14–17 | doy\_sin, doy\_cos, doy\_sin2, doy\_cos2 | float | \[−1, 1\] | Mùa vụ, Fourier bậc 1 và 2 của ngày trong năm |
| 18 | is\_holiday | int | 0/1 | Ngày lễ (gồm nghỉ bù) |
| 19 | is\_near\_holiday | int | 0/1 | Cách ngày lễ đúng 1 ngày |
| 20 | is\_tet | int | 0/1 | 4 ngày Tết |
| 21 | weekday | int | 0–6 | Thứ trong tuần (0 \= thứ Hai), One-Hot |

*Bảng A1. Các cột của ABT (21 cột).*

# **PHỤ LỤC PHÂN CÔNG NHIỆM VỤ**

Bảng 3 cột: STT \| Thành viên \| Nhiệm vụ (ghi chi tiết từng người).  
\[nhóm quyết định phân công; gợi ý theo mảng: thu thập và tiền xử lý (s01, s02); EDA và chọn đặc trưng; mô hình, ablation, so sánh, demo; chung: báo cáo, slide\]

