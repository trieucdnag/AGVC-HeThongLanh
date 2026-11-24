# AGVC_MoPhongDienNangAC – Mô phỏng tiêu hao điện năng máy lạnh Inverter và Non-Inverter

**Tác giả:** ThS. Lê Vĩnh Triều – Trưởng bộ môn Điện lạnh, Khoa Điện, Trường Cao đẳng nghề An Giang

![](../docs/images/mophong_diennang_ac.png)

Hai máy điều hòa treo tường **cùng công suất** lắp cho **hai căn phòng giống hệt nhau**, cùng thời tiết, cùng lịch sử dụng:
máy **Non-Inverter** đóng – ngắt máy nén theo thermostat, máy **Inverter** điều chỉnh tần số máy nén theo tải. Mô phỏng 24 giờ,
so sánh nhiệt độ phòng, công suất điện, dòng điện, điện năng, tiền điện theo biểu giá bậc thang, phát thải CO₂, thời gian hoàn vốn.

## Nội dung
- **7 tình huống dựng sẵn:** phòng ngủ ban đêm, văn phòng ban ngày, phòng khách buổi tối, phòng học 2 ca, máy dư công suất, máy thiếu công suất, tùy chỉnh.
- **Hoạt cảnh hai máy song song:** dàn lạnh (hiển thị nhiệt độ cài đặt, luồng gió lạnh theo năng suất), nhiệt kế phòng, dàn nóng (quạt quay theo tải), máy nén (ON/OFF hoặc tần số Hz),
  **công tơ – đồng hồ công suất** (kim chỉ W, số kWh cộng dồn), dòng điện; tốc độ ×60 … ×3600, kéo thanh thời gian, bấm lên đồ thị để nhảy tới thời điểm.
- **4 đồ thị theo thời gian:** nhiệt độ ngoài trời – phòng – cài đặt; công suất điện; trạng thái máy nén (Non-Inverter chạy/dừng, Inverter tần số Hz); điện năng cộng dồn.
- **Thông số chỉnh được:**
  - *Phòng:* diện tích, chiều cao, kết cấu bao che (tốt / trung bình / kém), mái nhận nắng, diện tích – hướng kính – che nắng, số người, thiết bị + đèn, thời tiết (mùa khô, mùa mưa, mát, tùy chỉnh t<sub>max</sub> – t<sub>min</sub>);
  - *Sử dụng:* 1 – 2 khung giờ bật máy (qua nửa đêm được), nhiệt độ cài đặt, vi sai thermostat máy Non-Inverter;
  - *Máy lạnh:* 1 / 1,5 / 2 / 2,5 HP, công suất điện định mức từng máy, năng suất lạnh nhỏ nhất – lớn nhất của máy Inverter, đồ thị **COP theo tỉ lệ tải**;
  - *Giá điện:* biểu giá điện sinh hoạt **5 bậc từ 01/11/2026** (sửa được), VAT, điện năng các thiết bị khác của hộ, số ngày/tháng, số tháng/năm, chênh lệch giá mua, hệ số phát thải lưới điện.
- **Kết quả:** kWh/ngày, nhiệt lượng lấy khỏi phòng, hiệu suất thực tế Q/E so với EER định mức, thời gian chạy, số lần khởi động, công suất lớn nhất, dòng khởi động,
  thời gian kéo nhiệt, nhiệt độ trung bình – dao động – % thời gian trong t<sub>cài</sub> ± 0,5 °C, kWh/tháng, **tiền điện tăng thêm theo bậc thang** (bảng từng bậc), tiền điện năm, CO₂, **thời gian hoàn vốn**.
- **Ảnh hưởng nhiệt độ cài đặt** (± 3 °C) đến điện năng và tỉ lệ tiết kiệm; **điện năng từng giờ**.
- **Tính toán thế số** (điện năng, COP ngày, PLR, tiền điện bậc thang, tiết kiệm, CO₂, hoàn vốn, dòng điện); **xuất CSV** số liệu 30 s; giao diện sáng / tối.

## Gợi ý bài thực hành
1. Tình huống 1: đếm số lần khởi động máy nén Non-Inverter trong đêm, so sánh dao động nhiệt độ phòng của hai máy.
2. Lúc vừa bật máy: vì sao máy Inverter tốn điện hơn máy Non-Inverter trong giai đoạn kéo nhiệt?
3. Tình huống 2 và 6: khi máy chạy gần đầy tải hoặc thiếu công suất, tỉ lệ tiết kiệm của Inverter thay đổi thế nào? Liên hệ đồ thị COP theo tỉ lệ tải.
4. Tình huống 5: máy dư công suất làm hiệu suất thực tế của máy Non-Inverter giảm bao nhiêu so với EER?
5. Tăng nhiệt độ cài đặt 25 → 27 °C: điện năng giảm bao nhiêu % mỗi 1 °C?
6. Cách nhiệt tốt hơn, che nắng kính hướng Tây: tiết kiệm bao nhiêu kWh/tháng?
7. Nhập số liệu nhãn năng lượng hai máy thực tế, tính thời gian hoàn vốn khi mua máy Inverter.
8. Tăng điện năng các thiết bị khác của hộ: vì sao cùng số kWh máy lạnh mà tiền điện tăng?

## Giả thiết mô hình
- Phòng hai nút nhiệt (không khí + đồ đạc; kết cấu bao che), tích phân Euler, mô phỏng 3 ngày liên tiếp (2 ngày đầu bước 10 s để ổn định chu kỳ, ngày thứ 3 bước 5 s được hiển thị).
- Kéo thanh trượt chỉ cập nhật số hiển thị, mô phỏng tính lại khi dừng kéo hoặc thả tay; đồ thị ảnh hưởng nhiệt độ cài đặt tính sau, không làm chậm thao tác.
- UA bao che 5 / 7 / 10 W/K trên 1 m² sàn, rò lọt 0,7 lần/h; nhiệt độ ngoài trời theo biên độ ngày ASHRAE; bức xạ qua kính đỉnh 450 W/m² theo hướng, nhân hệ số che nắng; người 70 W nhiệt hiện; SHR = 0,8.
- Năng suất lạnh – điện năng hiệu chỉnh theo nhiệt độ ngoài trời và trong phòng (như nhau cho hai máy), điều kiện định mức 35 / 27 °C.
- Non-Inverter: máy nén 100 %, năng suất lạnh tăng dần sau khởi động (hằng số thời gian 60 s) trong khi điện năng đủ ngay – tổn thất đóng – ngắt; trễ 3 phút; quạt dàn lạnh 35 W chạy liên tục; dòng khởi động ≈ 4,5 lần dòng định mức.
- Inverter: điều khiển PI (K<sub>p</sub> = 0,5 /K, T<sub>i</sub> = 10 phút), khởi động mềm, chạy Q<sub>max</sub> để kéo nhiệt; COP tải từng phần cao nhất ≈ 1,45 lần COP định mức ở 50 % tải; dừng khi tải nhỏ hơn năng suất tối thiểu (t<sub>cài</sub> − 0,6 °C), chạy lại ở t<sub>cài</sub> + 0,4 °C.
- Tiền điện của máy lạnh = phần tăng thêm của hóa đơn bậc thang khi cộng điện năng máy lạnh vào điện năng các thiết bị khác của hộ.
- Kết quả dùng cho giảng dạy, so sánh xu hướng; điện năng thực tế phụ thuộc máy cụ thể, lắp đặt, bảo trì.

## Chạy ứng dụng
```bash
pip install -r requirements.txt
streamlit run app.py
```
Hoặc mở trực tiếp file `mophong_dien_nang_ac.html` bằng trình duyệt. Sửa giao diện / mô hình trong `tools/template.html`, `tools/model.js`, rồi chạy `python tools/build.py` để dựng lại trang.
