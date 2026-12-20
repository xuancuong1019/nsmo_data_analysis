# Cơ sở chọn phép gộp biến thời tiết (24 giờ → 1 dòng/ngày) cho dự báo đỉnh phụ tải điện

## 1. Vì sao không thể chỉ dùng `mean`?

Mục tiêu của bài toán là dự báo **đỉnh phụ tải ngày (Daily Peak Load)** chứ không phải tổng sản lượng điện cả ngày. Nếu chỉ lấy `mean` 24 giờ, nhiệt độ đỉnh buổi trưa/chiều (lúc điều hòa chạy mạnh nhất) sẽ bị trung bình hóa với ban đêm mát mẻ, làm mất tín hiệu gây đỉnh.

Trong các nghiên cứu dự báo đỉnh phụ tải (chuỗi cuộc thi *GEFCom*, *IEEE Transactions on Power Systems*, Hyndman & Fan 2010, Wang et al. 2016), mỗi phép gộp mang một ý nghĩa vật lý riêng:

* **`max` (Cực đại ngày):** Bắt trực tiếp **ngưỡng sốc nhiệt / cường độ đỉnh** kích hoạt tải làm mát (điều hòa) chạy đồng loạt. Đây thường là biến có tương quan mạnh nhất với đỉnh phụ tải mùa nóng.
* **`min` (Cực tiểu ngày):** Đại diện cho **nền nhiệt ban đêm** (*nighttime heat retention*).
  * *Mùa nóng:* Nếu $T_{\min}$ ban đêm vẫn cao (28–30°C), nhà cửa và đô thị không xả được nhiệt → sáng hôm sau bật điều hòa sớm và đỉnh ngày hôm sau cao hơn hẳn.
  * *Mùa lạnh (miền Bắc):* $T_{\min}$ thấp kích hoạt tải sưởi và bình nóng lạnh.
* **`mean` (Trung bình ngày):** Đo **nền thời tiết chung cả ngày** (*baseline thermal condition*), ít bị nhiễu bởi một giờ đột biến ngắn.
* **`range = max - min` (Biên độ nhiệt ngày – DTR) hoặc `std`:** Đo **độ gắt / mức độ biến động trong ngày**. Cùng $T_{\text{mean}} = 28^\circ\text{C}$, nhưng ngày 22–34°C ($\text{DTR} = 12^\circ\text{C}$, trưa nắng gắt) tạo đường cong phụ tải và đỉnh rất khác ngày 26–30°C ($\text{DTR} = 4^\circ\text{C}$, âm u oi nóng). Trong tài liệu năng lượng, **`DTR = max - min`** thường được ưu tiên hơn `std` vì dễ giải thích vật lý hơn (`std` hay bị trùng thông tin với `DTR`).
* **`sum` (Tổng tích lũy ngày):** Bắt buộc cho các biến có tính tích lũy như **lượng mưa** và **bức xạ mặt trời** (*daily insolation* — phản ánh tổng nhiệt lượng mặt trời nung nóng công trình và sản lượng điện mặt trời áp mái).

---

## 2. Đề xuất phép gộp cho 7 biến thời tiết theo giờ

Không nên biến nào cũng lấy đủ cả `mean/min/max/std` vì sẽ tạo nhiều cột thừa và gây đa cộng tuyến. Nên chọn theo bản chất từng biến:

| Biến theo giờ | Phép gộp ngày | Lý do / Cơ sở vật lý |
| :--- | :--- | :--- |
| `temperature_2m` | `max`, `min`, `mean`, `DTR (max - min)` | Trụ cột chính của phụ tải điện. Có thể tính thêm **CDD** ($\max(0, T - T_{\text{base}})$) cho tải làm mát và **HDD** ($\max(0, T_{\text{base}} - T)$) cho mùa đông miền Bắc. |
| `apparent_temperature` | `max`, `mean` | Đã tổng hợp sẵn **nhiệt độ + độ ẩm + gió** → phản ánh độ oi bức con người cảm nhận thực tế, kích hoạt bật điều hòa sát hơn nhiệt độ không khí đơn thuần. |
| `relative_humidity_2m` | `mean`, `min` *(tránh chỉ lấy `max`)* | Độ ẩm tương đối thường đạt `max` vào lúc 4–6h sáng (không liên quan đỉnh phụ tải), còn lúc trưa nắng nóng lại là lúc độ ẩm thấp nhất (`min`) hoặc độ ẩm trung bình ban ngày mới phản ánh độ oi bức khi kết hợp nhiệt độ cao. |
| `shortwave_radiation` | `sum`, `max` | Phản ánh **tải bức xạ nung nóng tòa nhà** và **điện mặt trời áp mái** (bức xạ cao giúp điện mặt trời phát mạnh, có thể làm giảm đỉnh phụ tải lưới vào buổi trưa). |
| `rain` | `sum`, `max`, `rain_hours` (số giờ > 0) | Mưa làm hạ nhiệt nhanh và giảm nhu cầu làm mát; `sum` đo tổng mưa, `max` phân biệt mưa rào to với mưa nhỏ kéo dài. |
| `cloud_cover` | `mean` *(tốt nhất là ban ngày 6h–18h)* | Độ che phủ mây làm giảm bức xạ trực tiếp và giảm nắng gắt; ban đêm ít tác động bằng ban ngày. |
| `wind_speed_10m` | `mean`, `max` | Gió giúp tản nhiệt tự nhiên (giảm cảm giác nóng) hoặc tăng cảm giác lạnh mùa đông miền Bắc (*wind chill*). |

---

## 3. Hai lưu ý quan trọng từ nghiên cứu

1. **Hiệu ứng tích nhiệt nhiều ngày (*Thermal Inertia / Recency Effect* — Wang et al., 2016):**
   Công trình xây dựng có quán tính nhiệt: ngày nắng nóng thứ 3 liên tiếp luôn có đỉnh phụ tải cao hơn ngày nắng nóng đầu tiên dù nhiệt độ bằng nhau. Trong các mô hình dự báo chuỗi thời gian đầy đủ, nên tạo thêm **biến trễ** (`lag_1`, `lag_2` hoặc trung bình trượt `rolling_mean_3d`) của $T_{\max}$ hoặc `apparent_temperature_max`.
2. **Thứ tự gộp không gian → thời gian:**
   Dữ liệu thời tiết có **5 điểm/vùng × 24 giờ/ngày**, nên thực hiện theo đúng 2 bước:
   * **Bước 1 (Không gian):** Trung bình 5 điểm của từng vùng tại **từng giờ** (`groupby(['region', 'timestamp']).mean()`) để ra chuỗi thời tiết đại diện của vùng.
   * **Bước 2 (Thời gian):** Mới gộp 24 giờ đó thành `max`, `min`, `mean`, `sum` theo từng ngày (`groupby(['date', 'region'])`).
   * *Lý do:* Nếu lấy `max` trực tiếp trên cả 5 điểm × 24 giờ cùng lúc, chỉ cần 1 tỉnh nóng cục bộ sẽ kéo lệch $T_{\max}$ đại diện của cả miền.
