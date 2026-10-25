# ESP32 GIẢ LẬP DỮ LIỆU HỆ THỐNG LẠNH → HiveMQ Cloud
Sketch `AGVC_ESP32_GiaLap.ino` cho ESP32 gửi dữ liệu giả lập lên HiveMQ cho **cả 4 phần mềm AGVC** cùng lúc.
Không cần cảm biến – chỉ cần board ESP32 và Wi-Fi 2.4 GHz có Internet.

## 1. Chuẩn bị Arduino IDE
1. Cài **Arduino IDE 2.x** (arduino.cc).
2. *File → Preferences → Additional boards manager URLs*, thêm:
   `https://raw.githubusercontent.com/espressif/arduino-esp32/gh-pages/package_esp32_index.json`
3. *Tools → Board → Boards Manager*: cài **esp32 by Espressif Systems** (bản 2.x hoặc 3.x đều được).
4. *Sketch → Include Library → Manage Libraries*: cài **PubSubClient** (Nick O'Leary).
5. *Tools → Board*: chọn **ESP32 Dev Module**; *Port*: cổng COM/USB của ESP32.
   (Windows chưa nhận board → cài driver CP210x hoặc CH340 tùy loại board.)

## 2. Sửa phần cấu hình (đầu file)
```cpp
const char* WIFI_SSID = "TEN_WIFI";
const char* WIFI_PASS = "MAT_KHAU_WIFI";
const char* MQTT_HOST = "fb5e114b6d0e4cdea8e9794b12812a17.s1.eu.hivemq.cloud";
const char* MQTT_USER = "agvchtlkho";
const char* MQTT_PASS = "MAT_KHAU_HIVEMQ";   // điền mật khẩu HiveMQ
bool BAT_UNG_DUNG[5] = {false, true, true, true, true};   // bật/tắt ứng dụng 1..4
```
Nạp chương trình (*Upload*), mở **Serial Monitor 115200 baud**.

## 3. Dữ liệu gửi đi (chu kỳ 3 s, lệch pha 0,4 s giữa các ứng dụng)
| UD | Phần mềm | Topic | Môi chất | Áp suất |
|---|---|---|---|---|
| 1 | AGVC_Motcap (8501) | `AGVC/HTL1C/data` | R134a | bar **dư** |
| 2 | AGVC_KhoLanh (8502) | `AGVC/HTL/data` | R404A | bar tuyệt đối |
| 3 | AGVC_HaiCap (8503) | `AGVC/HTL2C/data` | R717 | bar tuyệt đối |
| 4 | AGVC_GhepTang (8504) | `AGVC/HTLGT/data` | R23 / R404A | bar tuyệt đối |

Ngoài ra ESP32 gửi `online` (giữ lại – retained) lên `AGVC/esp32_gialap/status`; khi mất kết nối, broker tự đổi thành `offline`.
Tất cả giá trị dao động chậm (chu kỳ 6 phút) cộng nhiễu nhỏ như số liệu đo thật.

## 4. Giả lập sự cố – luyện chẩn đoán (ứng dụng 1)
Gõ lệnh trong Serial Monitor hoặc nhấn **nút BOOT** để chuyển lần lượt. Thông số thay đổi từ từ (~30 s).

| Lệnh | Chế độ | Dấu hiệu trên phần mềm AGVC_Motcap |
|---|---|---|
| `n` | Bình thường | t0 ≈ −8 °C, tk ≈ 44 °C, SH ≈ 7 K, SC ≈ 5 K, ε ≈ 2,9 |
| `t` | Thiếu gas | t0 ≈ −15 °C, tk ≈ 37 °C, **SH ≈ 23 K, SC ≈ 1 K** – cảnh báo SH lớn, SC nhỏ |
| `x` | Thừa gas | tk ≈ 49 °C, **SC ≈ 12 K**, SH ≈ 3 K – cảnh báo SC lớn |
| `c` | Dàn ngưng bẩn/thiếu gió | **tk ≈ 53 °C**, T2 cao, **ε giảm còn ≈ 2,3** |
| `l` | Dàn lạnh bẩn/thiếu gió | **t0 ≈ −13 °C, SH ≈ 1 K** – cảnh báo nguy cơ lỏng về máy nén |

Lệnh khác: `1`…`4` bật/tắt từng ứng dụng · `s` trạng thái · `h` trợ giúp.

## 5. Đèn LED trên board (GPIO2)
- Nháy chậm (1 s): mất Wi-Fi · Nháy nhanh: mất kết nối MQTT · Chớp ngắn mỗi 3 s: đang gửi bình thường.

## 6. Xử lý lỗi (Serial Monitor)
| Thông báo | Xử lý |
|---|---|
| `Chua ket noi duoc WiFi` | Sai SSID/mật khẩu; ESP32 chỉ dùng Wi-Fi 2.4 GHz |
| `state 4` / `state 5` | Sai username/password HiveMQ hoặc credentials chưa có quyền Publish |
| `state -2` | Sai Cluster URL, mạng chặn cổng 8883 |
| Phần mềm báo *Chưa nhận dữ liệu* | Kiểm tra topic, chế độ **MQTT – HiveMQ** trên phần mềm |

## 7. Lưu ý
- **Không chạy song song với ESP32 thật** gửi cùng topic (dữ liệu sẽ xen kẽ). Tắt ứng dụng tương ứng bằng lệnh `1`…`4`.
- Client ID tự sinh theo địa chỉ MAC (`AGVC-ESP32-GiaLap-xxxxxx`) nên không trùng với ESP32 thật hay phần mềm.
- TLS: mặc định mã hóa nhưng không xác thực chứng chỉ máy chủ (`setInsecure`). Muốn xác thực, dán PEM chứng chỉ
  **ISRG Root X1** vào biến `ROOT_CA` – sketch tự đồng bộ giờ NTP trước khi kết nối.
- Sketch đã được biên dịch và chạy mô phỏng 8 phút với thư viện PubSubClient; 617 bản tin đều được 4 phần mềm tính toán không lỗi.
