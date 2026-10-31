# PHẦN MỀM AGVC – ĐỒ THỊ lgP-h HỆ THỐNG LẠNH KHO ĐÔNG – KHO MÁT
Một máy nén, hai nhiệt độ bay hơi; môi chất mặc định R404A; dữ liệu từ HiveMQ Cloud.
Chạy trên **Windows** và **macOS**, không cần Hugging Face. Địa chỉ: `http://localhost:8502`
(cổng 8502 để chạy song song với phần mềm lgP-h một cấp nén ở cổng 8501).

## Sơ đồ mô phỏng hoạt động (phiên bản 1.2)
Mục **🧭 Sơ đồ mô phỏng hoạt động** thay cho hình sơ đồ nguyên lý tĩnh. Sơ đồ được vẽ lại mỗi khi thay đổi thông số
nhập tay và mỗi lần làm mới dữ liệu MQTT (chu kỳ «Làm mới (s)»):
- **Màu đường ống** theo trạng thái môi chất tại điểm nút: hơi cao áp, đang ngưng tụ, lỏng, hơi ẩm (đang sôi), hơi hút, hơi trung áp.
  Khi quá nhiệt hơi hút ≈ 0, ống hút chuyển màu hơi ẩm và nhấp nháy, máy nén có vòng cảnh báo (lỏng về máy nén).
- **Vạch trắng chạy** theo chiều dòng môi chất, tốc độ theo lưu lượng thể tích: đường hơi hút chạy nhanh, đường lỏng chạy chậm.
- **Dàn trao đổi nhiệt chia vùng** theo tỉ lệ độ biến đổi entanpi (làm mát hơi – ngưng tụ – quá lạnh; sôi – quá nhiệt);
  vạch đứt là các điểm bão hòa (2', 3', 1', 4').
- **Đồng hồ áp suất** kèm nhiệt độ bão hòa, **bảng chỉ số vận hành**, **đèn trạng thái** và cảnh báo ngắn.
- **Thẻ cảm biến** đặt đúng vị trí lắp: ● xanh = giá trị đang nhận từ MQTT, ○ xám = giá trị nhập tay. Rê chuột vào thẻ để xem
  tên khóa JSON; rê chuột vào điểm nút để xem t, P, h. Góc trên bên phải ghi nguồn dữ liệu và thời điểm nhận gói tin cuối.
- Hai buồng **KHO ĐÔNG** và **KHO MÁT** có dàn lạnh, quạt, gió lạnh; hai van tiết lưu, **van EPR** sau dàn kho mát, **van một chiều** sau dàn kho đông, điểm hòa trộn 8; ba đồng hồ P đông – P mát – P nén; lưu lượng môi chất qua từng dàn.

Phần **📖 Nguyên lý làm việc** (mở rộng ngay dưới sơ đồ) giữ nội dung giải thích các quá trình.
Thanh bên → **Nền sơ đồ mô phỏng**: ⬜ Trắng (mặc định khi mở app) hoặc ⬛ Đen (phù hợp máy chiếu phòng tối).

## 1. Thành phần thư mục

| File | Chức năng |
|---|---|
| `app.py` | Chương trình chính |
| `config.json` | Broker HiveMQ, tài khoản, topic `AGVC/HTL/data`, tên khóa dữ liệu, đơn vị áp suất |
| `gia_lap_esp32.py` | Giả lập ESP32 gửi dữ liệu kho lạnh (chỉ chạy khi ESP32 thật đang tắt) |
| `*.bat` | Các file chạy cho **Windows** |
| `macos/*.command` | Các file chạy cho **macOS** |
| `mosquitto/mosquitto.conf` | Broker MQTT nội bộ khi không có Internet |

## 2. Windows

1. Cài **Python 3.11/3.12** (python.org), tick **Add python.exe to PATH**.
2. Chạy `1_CaiDat.bat` (một lần).
3. Chạy `2_ChayPhanMem.bat` → trình duyệt tự mở `localhost:8502`.
   - `3_ChayWebappLAN.bat`: cả phòng thực hành truy cập `http://IP-máy:8502`.
   - `5_DongGoiEXE.bat`: đóng gói thư mục `.exe` cho máy không cài Python.

## 3. macOS (Intel và Apple Silicon)

1. Cài **Python 3.12** từ python.org/downloads/macos, chạy thêm `Install Certificates.command` trong Applications/Python 3.12.
2. Mở **Terminal**, gõ `cd ` (có dấu cách), kéo thả thư mục `AGVC_KhoLanh` vào cửa sổ, nhấn Enter.
3. Cài đặt lần đầu:
   ```bash
   xattr -dr com.apple.quarantine .
   bash macos/1_CaiDat_mac.command
   ```
4. Từ lần sau nhấp đúp `macos/2_ChayPhanMem_mac.command` (hoặc `3_ChayWebappLAN_mac.command`).

Đóng cửa sổ Terminal/CMD để tắt phần mềm.

## 4. Dữ liệu MQTT

ESP32 gửi lên topic `AGVC/HTL/data` dạng JSON, áp suất **bar tuyệt đối**:
```json
{"P_bayhoi": 2.0, "P_duong": 5.0, "P_ngungtu": 17.5, "T_hut": -5.0, "T_nen": 75.0, "T_ngungtu": 30.0}
```
| Khóa | Ý nghĩa | Điểm trên đồ thị |
|---|---|---|
| `P_bayhoi` | Áp suất bay hơi kho đông | 5, 1, 1' |
| `P_duong` | Áp suất bay hơi kho mát | 4, 4', 4'' |
| `P_ngungtu` | Áp suất ngưng tụ | 2, 3, 2', 3' |
| `T_hut` | Nhiệt độ hơi hút máy nén | 1 |
| `T_nen` | Nhiệt độ đầu đẩy máy nén | 2 |
| `T_ngungtu` | Nhiệt độ lỏng sau ngưng tụ | 3 |

Nếu cảm biến đo áp suất dư (đồng hồ), đổi **Đơn vị áp suất cảm biến** trong mục *Cấu hình broker MQTT* hoặc `config.json`.
Khi mất mạng, chọn **Nhập tay** ở thanh bên để dùng phần mềm như công cụ tính toán chu trình.

## 5. Nguyên lý hệ thống và mô hình tính toán

**Sơ đồ:** 1 máy nén – 1 dàn ngưng – 2 nhánh bay hơi song song.
- Nhánh kho mát: van tiết lưu → dàn lạnh kho mát → **van điều chỉnh áp suất bay hơi (EPR/KVP)** → đường hút.
- Nhánh kho đông: van tiết lưu → dàn lạnh kho đông → **van một chiều** → đường hút.

**Điểm nút:** 1 hút máy nén · 2 đầu đẩy · 2s nén đoạn nhiệt · 3 lỏng ra dàn ngưng · 4 sau TL kho mát · 4'' ra dàn kho mát ·
6 sau van EPR (h6 = h4'') · 5 sau TL kho đông · 7 ra dàn kho đông · 8 sau hòa trộn 6 + 7 · 1', 2', 3', 4' điểm bão hòa.

| Đại lượng | Công thức |
|---|---|
| Năng suất lạnh riêng kho đông | q0đ = h7 − h5 |
| Năng suất lạnh riêng kho mát | q0m = h4'' − h4 |
| Lưu lượng môi chất | Gđ = Q0đ/q0đ ; Gm = Q0m/q0m ; G = Gđ + Gm |
| Điểm hòa trộn | h8 = (Gđ·h7 + Gm·h6)/G |
| Nhiệt nhận đường hút | qh = h1 − h8 |
| Công nén | N = G·(h2 − h1) |
| Nhiệt thải dàn ngưng | Qk = G·(h2 − h3) |
| Hệ số lạnh hệ thống | ε = (Q0đ + Q0m)/N |
| Kiểm tra cân bằng | Qk = Q0đ + Q0m + N + G·qh |

Thông số nhập thêm ở thanh bên: độ quá nhiệt ra dàn kho đông (điểm 7), dàn kho mát (điểm 4''), phụ tải lạnh Q0đ, Q0m (kW).

### Các lỗi nguyên lý đã sửa so với bản cũ
| Bản cũ | Lỗi | Bản mới |
|---|---|---|
| Đường 4'' → 1 vẽ chéo từ P mát xuống P đông | Qua van EPR là quá trình tiết lưu **đẳng entanpi** → đường thẳng đứng | 4'' → 6 thẳng đứng, sau đó hòa trộn 6 + 7 → 8 trên đường P đông |
| q_đông = h1 − h5 | h1 là trạng thái **sau hòa trộn và nhận nhiệt đường hút**, không phải đầu ra dàn kho đông | q0đ = h7 − h5 |
| COP = q_đông / l | Bỏ qua năng suất lạnh kho mát; q_đông và l tính trên lưu lượng khác nhau | ε = (Q0đ + Q0m)/N, có lưu lượng từng nhánh |
| Không có điểm ra dàn kho đông, không có điểm hòa trộn | Không thể hiện nhánh kho đông và quá trình hòa trộn | Bổ sung điểm 6, 7, 8 và sơ đồ nguyên lý |
| Quá nhiệt 4'' ngẫu nhiên 0–5 K | Đồ thị dao động không theo số liệu đo | Đặt bằng thanh trượt |

Nếu T hút đo được thấp hơn t8 tính toán, phần mềm cảnh báo: độ quá nhiệt thực tế nhỏ hơn giá trị đặt hoặc tỉ lệ phụ tải khác thiết kế.

## 6. Các bổ sung khác so với bản Hugging Face

- Tương thích **paho-mqtt 2.x**; tự làm mới bằng *fragment*, không tải lại cả trang.
- Cảnh báo kỹ thuật khi số liệu bất thường thay vì tự sửa ngầm.
- Nhiệt độ bão hòa t0 đông, t0 mát, tk; độ quá lạnh; Q0, N, Qk, ε, thể tích hút thực; cột v, x và vị trí điểm trong bảng.
- Đồ thị diễn biến theo thời gian, xuất CSV; tài khoản HiveMQ chuyển ra `config.json`.

## 7. Lỗi thường gặp

| Hiện tượng | Xử lý |
|---|---|
| `Not authorized` | Sai username/password HiveMQ trong `config.json` |
| Đứng ở *Đang kết nối…* | Mạng chặn cổng 8883 → bật **WebSocket**, cổng **8884** |
| *Chưa nhận dữ liệu* | Sai topic (phân biệt hoa/thường) hoặc ESP32 chưa gửi |
| macOS báo nhà phát triển không xác định | Nhấp phải file → **Open**, hoặc chạy lệnh `xattr` ở mục 3 |

## Nguồn dữ liệu (chung cho cả 4 phần mềm AGVC)
Thanh bên trái → **Nguồn dữ liệu**: `Nhập tay` hoặc `MQTT – HiveMQ`. Chế độ mở mặc định đặt trong `config.json`:
```json
"che_do_mac_dinh": "Nhập tay"      // hoặc "MQTT"
```
Ở chế độ MQTT, thông số nào cảm biến chưa gửi sẽ lấy theo giá trị nhập tay.
