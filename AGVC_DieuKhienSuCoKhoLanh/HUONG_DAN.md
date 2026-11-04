# AGVC_DieuKhienSuCoKhoLanh – Mô hình điều khiển và giả lập sự cố hệ thống kho lạnh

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

## 3. Chế độ thông số thực tế (MQTT – HiveMQ)

Chọn **📡 Thông số thực tế** ở đầu thanh bên. Bộ thu thập dữ liệu của mô hình (PLC, ESP32…) gửi một gói tin JSON
lên topic (mặc định `AGVC/DKSC/data`) mỗi 1–5 giây:

| Khóa | Đại lượng | Đơn vị |
|---|---|---|
| P1 … P5 | Áp suất đẩy, ống hút chung, vào máy nén (sau KVL), bay hơi buồng mát, bay hơi buồng đông | bar dư (chọn được) |
| TT1 … TT12 | Không khí buồng đông/mát; ra dàn đông/mát; sau HX1/HX2; lỏng trước TXV1/TXV2; hơi hút; đầu đẩy; lỏng ra dàn ngưng; không khí vào dàn ngưng | °C |
| FI1, FI2 | Lưu lượng lỏng nhánh đông, mát | L/h |
| I, W | Dòng điện, công suất máy nén | A, kW |
| MN, SV1, SV2, SV3, QN, QM, QD, EH | Máy nén, van điện từ đông/mát/gas nóng, quạt dàn ngưng/mát/đông, điện trở xả đá | 0/1 |

Ví dụ: `{"P1":13.6,"P2":0.62,"P3":0.58,"P4":3.58,"P5":0.66,"TT1":-18.2,"TT2":2.4,…,"MN":1,"SV1":1,"SV2":1}`.
Có thể gửi thiếu khóa; tên khóa đổi trong `config.json` → `mqtt.keys`. Nhập Host, Username, Password HiveMQ ở
thanh bên, bấm **💾 Lưu cấu hình** (ghi vào `config.json`, không đưa lên GitHub).

Phần mềm dựng lại chu trình từ số đo: sơ đồ hoạt cảnh, đồ thị lgP-h, đồ thị diễn biến; ước tính lưu lượng gas nóng
KVC và phun lỏng theo đặc tính máy nén; giải **mô hình chuẩn** (không sự cố) với cùng nhiệt độ phòng, nhiệt độ buồng,
trạng thái van để so sánh và **gợi ý chẩn đoán**. Giá trị đặt ở thanh bên phải đúng như trên thiết bị.

**Chạy thử khi chưa có dữ liệu MQTT** – nút **🧪 Chạy giả lập mô hình** hiện ngay trên trang khi chưa nhận được số
đo. Phần mềm mô phỏng mô hình với giá trị đặt ở thanh bên rồi nạp số đo đúng khuôn dạng gói tin vào bộ nhận (không
cần broker, không cần mạng; MQTT tạm ngắt trong lúc giả lập):

- Chọn kịch bản (12 sự cố hoặc bình thường), mức độ, thời điểm sự cố xuất hiện, tốc độ phát lại ×1…×10, số phút
  lịch sử nạp sẵn để đồ thị và chẩn đoán có dữ liệu ngay.
- **🎲 Sự cố ngẫu nhiên (ẩn tên)** để luyện chẩn đoán: sinh viên đọc số đo, so sánh mô hình chuẩn, kết luận sự cố;
  đáp án ở mục **👁️ Xem đáp án** trên thanh bên.
- Trang hiển thị dòng cảnh báo «Đang hiển thị số đo GIẢ LẬP». Bấm **⏹️ Dừng giả lập – quay lại MQTT** ở thanh bên để
  xóa số đo giả lập và kết nối lại broker.

Kiểm tra cả đường truyền qua broker: `python gia_lap_mo_hinh.py --su-co kvc_ket` – gửi kết quả mô phỏng lên cùng
topic (chỉ chạy khi bộ thu thập dữ liệu thật đang tắt).

## 4. Sự cố mô phỏng (12)

Thiếu gas · Dư gas · Dàn ngưng bẩn · Hỏng quạt dàn ngưng · Nghẹt phin lọc · Van điện từ buồng đông không mở ·
Van điện từ buồng mát đóng không kín · Bầu cảm biến TXV buồng đông tiếp xúc kém · KVP hỏng (mở hết) · KVC kẹt đóng ·
KVL nghẹt · Hỏng quạt dàn lạnh buồng đông. Mỗi sự cố có cách tạo trên thiết bị thực (công tắc S1–S3, van tay V1–V5).

## 5. Gợi ý bài thực hành

- **Có / không có KVC** khi điều khiển máy nén bằng rơ-le áp suất: số lần khởi động, áp suất hút, nhiệt độ đầu đẩy, COP.
- **Chỉ một buồng**: độ mở KVC, lượng gas nóng, van phun lỏng; tỉ lệ năng suất có ích của máy nén.
- **KVP**: thay đổi điểm đặt, so sánh tốc độ làm lạnh và tuyết bám dàn buồng mát.
- **Hồi nhiệt HX**: độ quá lạnh, năng suất riêng, nhiệt độ hơi hút trên đồ thị lgP-h.
- **Phòng lạnh 15–20 °C**: KVR + KVD giữ áp suất ngưng tụ.
- **Xả đá**: điện trở và gas nóng.
