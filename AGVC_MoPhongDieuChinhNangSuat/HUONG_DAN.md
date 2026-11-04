# AGVC_MoPhongDieuChinhNangSuat – Mô phỏng điều chỉnh năng suất và sự cố hệ thống lạnh

Trường Cao đẳng nghề An Giang – Khoa Điện – Bộ môn Điện lạnh · Tác giả: ThS. Lê Vĩnh Triều

## 1. Đối tượng mô phỏng

Mô hình thực hành hai buồng dùng chung một máy nén (tham khảo cấu hình mô hình thực hành điều chỉnh năng suất ET 422),
môi chất **R404A**, nguồn **3 pha 380 V**:

| Bộ phận | Đặc điểm mô phỏng |
|---|---|
| Máy nén | Piston kín 34,5 cm³ (Tecumseh TAJ2464Z, 3~400 V), hiệu chỉnh theo bảng năng suất của hãng |
| Buồng mát / buồng đông | 0,6 × 0,45 × 0,45 m, PU 75 mm, cửa kính; +2 °C / −18 °C; điện trở tải giả 0–200 W mỗi buồng |
| Nhánh dàn lạnh | Lưu lượng kế, van điện từ, bộ hồi nhiệt lỏng – hơi (bật/tắt), van tiết lưu nhiệt TXV, dàn có quạt |
| Điều chỉnh năng suất | **KVC** bypass gas nóng đường đẩy → đường hút, **van phun lỏng** giữ hơi hút ≤ 10 °C |
| Van điều chỉnh | **KVP** (áp suất bay hơi buồng mát), **KVL** (áp suất vào máy nén), **KVR + KVD** (áp suất ngưng tụ, bình chứa) |
| Xả đá buồng đông | Điện trở 150 W hoặc gas nóng (van điện từ gas nóng) |
| Điều khiển máy nén | Theo thermostat hai buồng (rơ-le trung gian) hoặc theo rơ-le áp suất thấp (pump-down), KP17W |
| Bảo vệ | HP 24,8 bar, LP, nhiệt độ đầu đẩy 135 °C, chống khởi động lặp 3 phút |

## 2. Cách dùng

1. Chọn thời gian mô phỏng, trạng thái ban đầu, nhiệt độ phòng, buồng sử dụng ở thanh bên.
2. Mở các nhóm **Buồng mát / Buồng đông / Điều chỉnh năng suất / Điều khiển máy nén** để đổi giá trị đặt.
3. Trên sơ đồ: ▶ phát lại, kéo thanh thời gian, «⏭ sự kiện». Quan sát ba đồng hồ (cao áp, ống hút, vào máy nén),
   lưu lượng kế, mắt ga, độ mở KVC, thanh phân chia lưu lượng máy nén, đồ thị lgP-h và xu hướng.
4. Chọn **kịch bản sự cố**, mức độ và thời điểm xuất hiện; hoặc bật **chế độ kiểm tra** để luyện chẩn đoán.
5. Thẻ **Tính toán thiết bị thực tế**: tải nhiệt, chọn máy nén, KVC, dàn ngưng, dàn lạnh, đường ống, lượng gas,
   giá trị đặt van – rơ-le, phụ tải điện; đổi điều kiện thiết kế để tính lại.

## 3. Sự cố mô phỏng (12)

Thiếu gas · Dư gas · Dàn ngưng bẩn · Hỏng quạt dàn ngưng · Nghẹt phin lọc · Van điện từ buồng đông không mở ·
Van điện từ buồng mát đóng không kín · Bầu cảm biến TXV buồng đông tiếp xúc kém · KVP hỏng (mở hết) · KVC kẹt đóng ·
KVL nghẹt · Hỏng quạt dàn lạnh buồng đông. Mỗi sự cố có cách tạo trên thiết bị thực (công tắc S1–S3, van tay V1–V5).

## 4. Gợi ý bài thực hành

- **Có / không có KVC** khi điều khiển máy nén bằng rơ-le áp suất: số lần khởi động, áp suất hút, nhiệt độ đầu đẩy, COP.
- **Chỉ một buồng**: độ mở KVC, lượng gas nóng, van phun lỏng; tỉ lệ năng suất có ích của máy nén.
- **KVP**: thay đổi điểm đặt, so sánh tốc độ làm lạnh và tuyết bám dàn buồng mát.
- **Hồi nhiệt HX**: độ quá lạnh, năng suất riêng, nhiệt độ hơi hút trên đồ thị lgP-h.
- **Phòng lạnh 15–20 °C**: KVR + KVD giữ áp suất ngưng tụ.
- **Xả đá**: điện trở và gas nóng.
