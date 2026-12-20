# CODING_RULES


## 1. Nguyên tắc chung

- Mỗi dòng code phải giải thích được và có cơ sở (lý thuyết, kỹ thuật hoặc số liệu). Không viết theo cảm tính, không "do kinh nghiệm".
- Không viết thừa: không hàm chỉ gọi một lần mà không có lý do, không biến/tham số không dùng.
- Ngắn gọn, đúng việc. Tổng code toàn dự án << 1000 dòng.
- Chỉ làm đúng yêu cầu. Không tự thêm tính năng, không tự đổi cấu trúc, luồng hay quyết định đã chốt. Thấy cần đổi thì nêu ra, không sửa ngầm.

## 2. Phong cách (PEP 8)

- Thụt lề 4 dấu cách, không dùng tab.
- Tối đa 79 ký tự mỗi dòng (docstring/comment cũng vậy).
- Hai dòng trống quanh hàm và lớp ở cấp module; một dòng trống để tách khối logic trong hàm.
- Import ở đầu file, chia 3 nhóm cách nhau một dòng trống, theo thứ tự:
  thư viện chuẩn -> thư viện bên thứ ba -> module nội bộ.
- Đặt tên: `snake_case` cho hàm, biến, cột; `UPPER_CASE` cho hằng số; `CamelCase` cho lớp. Tên bằng tiếng Anh, rõ nghĩa, tránh viết tắt mơ hồ (`df`, `X`, `y` là ngoại lệ quen thuộc).
- Comment ngắn, giải thích **vì sao**, không lặp lại **cái gì** mà code đã nói. Docstring ghi: vào gì, ra gì, ràng buộc.

## 3. Thư viện

- Chỉ import thứ thực sự dùng. Mỗi thư viện phải nêu được lý do có mặt.
- Không thêm thư viện mới nếu thư viện đã có làm được (`pandas`, `numpy`, `scipy`, `scikit-learn`). Muốn thêm: nêu lý do và hỏi trước.

## 4. Vẽ biểu đồ

- Ưu tiên phương thức vẽ trực tiếp từ cấu trúc dữ liệu: `df.plot(...)`, `Series.plot(...)`, `df.plot.hist/box/scatter/bar`, `df.hist`, `df.boxplot`.
- Không import thư viện không thực sự cần thiết để vẽ (`seaborn`, `plotly`...). 
- Mỗi biểu đồ có tiêu đề, nhãn trục (kèm đơn vị) và trả lời một câu hỏi cụ thể. Không vẽ cho có.

## 5. Cấu trúc code

- Code dạng module: mỗi hàm làm một việc, có tên nói rõ việc đó.
- Tách bước xử lý ra hàm; không để logic xử lý rải trong notebook. Notebook chỉ điều phối và hiển thị kết quả.
- Hàm nhận dữ liệu vào và trả dữ liệu ra, không sửa dữ liệu đầu vào (dùng `df.copy()` khi cần); không dựa vào biến toàn cục thay đổi được.
- Hằng số và đường dẫn đặt ở `config.py`, không hardcode rải rác. Không hardcode kết luận hay nhận định trong code; nhận định viết ở markdown.

## 6. Dữ liệu và rò rỉ thông tin

- Dữ liệu `raw` bất biến: không ghi đè, không sửa tay.
- Không dùng thông tin từ tập test để quyết định (EDA, điền khuyết, ngưỡng ngoại lệ, chọn đặc trưng, chọn mô hình).
- Cố định `random_state` nếu có yếu tố ngẫu nhiên.
- Mọi biến đổi, tạo biến, mã hóa phải ghi được lý do (cơ sở từ EDA hoặc lý thuyết) tại chỗ viết code.
