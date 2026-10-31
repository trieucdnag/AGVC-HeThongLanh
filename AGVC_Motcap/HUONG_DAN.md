# PHẦN MỀM AGVC – ĐỒ THỊ lgP-h HỆ THỐNG LẠNH MỘT CẤP NÉN (QUÁ NHIỆT – QUÁ LẠNH)
Bản chạy độc lập trên **Windows** và **macOS** (offline hoặc webapp LAN): `http://localhost:8501`.

## 0. Nội dung bản cập nhật
- Chu trình đầy đủ 9 điểm: 1 hút (quá nhiệt) · 1' hơi bão hòa P0 · 2 đẩy · 2s nén đoạn nhiệt · 2' hơi bão hòa Pk ·
  3' lỏng bão hòa Pk · 3 lỏng quá lạnh · 4 sau tiết lưu · 4' tiết lưu khi không quá lạnh (so sánh).
- Đồ thị tô màu riêng: làm mát hơi 2–2', ngưng tụ 2'–3', **quá lạnh 3'–3**, tiết lưu, bay hơi 4–1', **quá nhiệt 1'–1**;
  chú thích SH, SC, Δq0 ngay trên đồ thị.
- Sơ đồ mô phỏng hoạt động có vị trí cảm biến (P_low, T1, P_high, T2, T3, m, nhiệt độ gió) – xem mục dưới.
- Hai cách nhập tay: **Áp suất & nhiệt độ đo** (chọn được đơn vị bar dư/tuyệt đối, MPa, kPa, psi) hoặc
  **Nhiệt độ bão hòa & SH/SC** (t0, tk, SH, SC, ηi – cho bài tập, đổi môi chất không cần đổi áp suất).
- Gợi ý chẩn đoán theo SH (< 3 K hoặc > 15 K) và SC (< 2 K hoặc > 12 K); kiểm tra cân bằng Qk = Q0 + N.

## Sơ đồ mô phỏng hoạt động (phiên bản 1.2)
Mục **🧭 Sơ đồ mô phỏng hoạt động** thay cho hình sơ đồ nguyên lý tĩnh. Sơ đồ được vẽ lại mỗi khi thay đổi thông số
nhập tay và mỗi lần làm mới dữ liệu MQTT (chu kỳ «Làm mới (s)»):
- **Màu đường ống** theo trạng thái môi chất tại điểm nút: hơi cao áp, đang ngưng tụ, lỏng, hơi ẩm (đang sôi), hơi hút.
  Khi quá nhiệt hơi hút ≈ 0, ống hút chuyển màu hơi ẩm và nhấp nháy, máy nén có vòng cảnh báo (lỏng về máy nén).
- **Vạch trắng chạy** theo chiều dòng môi chất, tốc độ theo lưu lượng thể tích: đường hơi hút chạy nhanh, đường lỏng chạy chậm.
- **Dàn trao đổi nhiệt chia vùng** theo tỉ lệ độ biến đổi entanpi (làm mát hơi – ngưng tụ – quá lạnh; sôi – quá nhiệt);
  vạch đứt là các điểm bão hòa (2', 3', 1').
- **Đồng hồ áp suất** kèm nhiệt độ bão hòa, **bảng chỉ số vận hành**, **đèn trạng thái** và cảnh báo ngắn.
- **Thẻ cảm biến** đặt đúng vị trí lắp: ● xanh = giá trị đang nhận từ MQTT, ○ xám = giá trị nhập tay. Rê chuột vào thẻ để xem
  tên khóa JSON; rê chuột vào điểm nút để xem t, P, h. Góc trên bên phải ghi nguồn dữ liệu và thời điểm nhận gói tin cuối.
- Máy nén, quạt dàn ngưng quay; bình chứa cao áp, phin lọc, **mắt ga có bọt khi độ quá lạnh ≈ 0**; van tiết lưu nhiệt có ống mao và bầu cảm biến trên đường hút; mũi tên gió vào dàn nóng, dàn lạnh ghi nhiệt độ không khí đo được.

Phần **📖 Nguyên lý làm việc** (mở rộng ngay dưới sơ đồ) giữ nội dung giải thích các quá trình.
Thanh bên → **Nền sơ đồ mô phỏng**: ⬜ Trắng (mặc định khi mở app) hoặc ⬛ Đen (phù hợp máy chiếu phòng tối).

## Nguồn dữ liệu (chung cho cả 4 phần mềm AGVC)
Thanh bên trái → **Nguồn dữ liệu**: `Nhập tay` hoặc `MQTT – HiveMQ`. Chế độ mở mặc định đặt trong `config.json`:
```json
"che_do_mac_dinh": "Nhập tay"      // hoặc "MQTT"
```
Ở chế độ MQTT, thông số nào cảm biến chưa gửi sẽ lấy theo giá trị nhập tay.

## 1. Thành phần thư mục

| File | Chức năng |
|---|---|
| `app.py` | Chương trình chính (Streamlit + CoolProp + Plotly + MQTT) |
| `config.json` | Mật khẩu, broker MQTT, topic, tên khóa dữ liệu, đơn vị áp suất |
| `1_CaiDat.bat` | Cài đặt lần đầu (tạo môi trường `.venv`, cần Internet) |
| `2_ChayPhanMem.bat` | Chạy trên máy cá nhân, tự mở trình duyệt `localhost:8501` |
| `3_ChayWebappLAN.bat` | Chạy làm webapp cho cả phòng thực hành (truy cập qua IP LAN) |
| `4_GiaLapESP32.bat` | Gửi dữ liệu giả lập lên MQTT để chạy thử khi chưa có phần cứng |
| `5_DongGoiEXE.bat` | Đóng gói thành thư mục `.exe`, chép sang máy không cài Python |
| `mosquitto/mosquitto.conf` | Cấu hình broker MQTT nội bộ (chạy không cần Internet) |

## 2. Cài đặt và chạy (Windows)

1. Cài **Python 3.11 hoặc 3.12** (python.org), tick **Add python.exe to PATH**.
2. Chạy `1_CaiDat.bat` (một lần duy nhất).
3. Chạy `2_ChayPhanMem.bat` → trình duyệt tự mở. Mật khẩu mặc định giữ như bản cũ, đổi trong `config.json` (để `""` nếu không cần mật khẩu).

Sau khi cài xong, chế độ **Nhập tay** chạy hoàn toàn offline.

## 3. Hai chế độ dữ liệu (chọn ở thanh bên trái)

- **Nhập tay:** như bản Hugging Face. Áp suất nhập là **bar tuyệt đối**.
- **MQTT thời gian thực:** nhận số liệu từ ESP32, tự làm mới đồ thị theo chu kỳ cài đặt; hiển thị thêm đồ thị diễn biến P, T theo thời gian và nút **tải CSV** để lưu số liệu thí nghiệm. Thông số nào cảm biến chưa gửi thì lấy theo giá trị nhập tay.

### Định dạng dữ liệu ESP32 gửi lên (khuyến nghị: 1 topic, dạng JSON)
```json
{"P_low": 1.2, "P_high": 10.5, "T1": 8.5, "T2": 68.2, "T3": 38.1, "T_air_evap": 26.0, "T_air_cond": 34.5}
```
- Tên khóa đổi được trong mục **Tên khóa dữ liệu (JSON key)** hoặc `config.json` cho khớp chương trình ESP32 đang dùng.
- Cũng nhận kiểu **mỗi topic một giá trị**: đặt topic `agvc/ht1/#`, ESP32 gửi `agvc/ht1/T1` → `8.5`.
- Chọn đúng **đơn vị áp suất cảm biến** (bar dư, MPa dư, kPa dư, psi dư, bar tuyệt đối). Phần mềm tự quy về áp suất tuyệt đối trước khi tính CoolProp.

### Cấu hình broker
| Trường hợp | Broker | Cổng | TLS | Username/Password |
|---|---|---|---|---|
| HiveMQ Cloud (có Internet) | `xxxx.s1.eu.hivemq.cloud` | 8883 | Bật | Tài khoản Access Management |
| HiveMQ public (chạy thử) | `broker.hivemq.com` | 1883 | Tắt | Để trống |
| Mosquitto nội bộ (không Internet) | IP máy chạy Mosquitto, vd `192.168.1.10` | 1883 | Tắt | Để trống |

## 4. Chạy hoàn toàn không cần Internet (phòng thực hành)

1. Cài Mosquitto (mosquitto.org) trên PC phòng lab hoặc Raspberry Pi.
2. Chạy: `mosquitto -c mosquitto\mosquitto.conf -v` (mở cổng 1883 trên tường lửa Windows).
3. Sửa chương trình ESP32: `mqtt_server = "192.168.1.10"`, cổng 1883, bỏ TLS.
4. Chạy `3_ChayWebappLAN.bat` trên cùng máy → sinh viên truy cập `http://192.168.1.10:8501` từ máy tính hoặc điện thoại trong cùng mạng Wi-Fi.

## 5. Đóng gói .exe cho máy không cài Python

Chạy `5_DongGoiEXE.bat` trên một máy Windows đã cài đặt (bước 2). Kết quả là thư mục `dist\AGVC_Motcap` (~250–400 MB). Chép **cả thư mục** sang máy khác và chạy `AGVC_Motcap.exe`. Muốn sửa giao diện hoặc topic chỉ cần sửa `app.py`, `config.json` trong thư mục đó, không phải đóng gói lại.

## 6. Cảnh báo kỹ thuật tự động

Khi số liệu đo nằm ngoài vùng hợp lệ, phần mềm không dừng mà cảnh báo và hiệu chỉnh điểm nút:
- T1 ≤ t0 (không có quá nhiệt) → điểm 1 lấy hơi bão hòa khô, cảnh báo nguy cơ ngập lỏng.
- T3 ≥ tk (không có quá lạnh) → điểm 3 lấy lỏng bão hòa, cảnh báo kiểm tra gas/giải nhiệt.
- T2 thấp hơn nhiệt độ nén đoạn nhiệt → nghi lỗi cảm biến đầu đẩy, tạm lấy điểm 2s.

## 7. Chạy trên macOS (Intel và Apple Silicon M1–M4)

Các file dành cho Mac nằm trong thư mục `macos/`.

1. Cài **Python 3.12** từ https://www.python.org/downloads/macos/ (sau khi cài, nhấp đúp `Install Certificates.command` trong thư mục Applications/Python 3.12).
2. Giải nén gói phần mềm, mở **Terminal**, gõ `cd ` (có dấu cách) rồi kéo thả thư mục `AGVC_Motcap` vào cửa sổ Terminal, nhấn Enter.
3. Lần đầu chạy lệnh (gỡ chặn bảo mật của macOS với file tải từ Internet và cài đặt):
   ```bash
   xattr -dr com.apple.quarantine .
   bash macos/1_CaiDat_mac.command
   ```
4. Từ lần sau chỉ cần **nhấp đúp** các file trong thư mục `macos/`:

| File | Chức năng |
|---|---|
| `1_CaiDat_mac.command` | Cài đặt lần đầu |
| `2_ChayPhanMem_mac.command` | Chạy trên máy, tự mở Safari/Chrome tại `localhost:8501` |
| `3_ChayWebappLAN_mac.command` | Chạy làm webapp cho phòng thực hành, hiện sẵn địa chỉ IP |
| `4_GiaLapESP32_mac.command` | Gửi dữ liệu MQTT giả lập |
| `5_DongGoiApp_mac.command` | Đóng gói cho máy Mac không cài Python (tạo `dist/AGVC_Motcap`) |

Đóng cửa sổ Terminal để tắt phần mềm. Nếu macOS báo *"không thể mở vì nhà phát triển không xác định"*: nhấp phải vào file → **Open** → **Open**.

**Broker nội bộ trên Mac:** cài Homebrew (brew.sh), rồi chạy `brew install mosquitto` và `mosquitto -c mosquitto/mosquitto.conf -v`.

**Lưu ý khi đóng gói:** bản đóng gói chỉ chạy trên cùng loại chip với máy dùng để đóng gói. Đóng gói trên máy M1–M4 thì chạy trên máy Apple Silicon; đóng gói trên máy Intel thì chạy trên máy Intel.

## 8. Kết nối HiveMQ Cloud (cấu hình mặc định)

1. Đăng nhập console.hivemq.cloud → chọn Cluster → mục **Overview** chép **Cluster URL** (dạng `xxxxxxxx.s1.eu.hivemq.cloud`).
2. Mục **Access Management** → tạo **Credentials** (username/password) với quyền *Publish and Subscribe*.
3. Mở `config.json`, sửa `host`, `username`, `password`, `topic` cho đúng với chương trình ESP32 đang dùng. Giữ `port: 8883`, `tls: true`.
4. Chạy phần mềm, chọn **MQTT thời gian thực**. Dòng trạng thái báo *✅ Đã kết nối* là thành công.

| Báo lỗi | Nguyên nhân thường gặp |
|---|---|
| `Not authorized` / `Bad user name or password` | Sai username/password hoặc credentials chưa có quyền Subscribe |
| Đứng ở *Đang kết nối…* | Sai Cluster URL, chưa bật TLS, hoặc mạng trường chặn cổng 8883 → bật **WebSocket**, đổi cổng **8884** |
| Kết nối được nhưng *Chưa nhận dữ liệu* | Topic không khớp với ESP32 (phân biệt chữ hoa/thường) hoặc ESP32 chưa gửi |

Mỗi phiên phần mềm dùng một Client ID ngẫu nhiên, nên chạy song song với ESP32, n8n hay bản Hugging Face cũ trên cùng cluster cũng không bị ngắt kết nối lẫn nhau.
