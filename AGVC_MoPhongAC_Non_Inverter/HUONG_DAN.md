# AGVC_MoPhongAC_Non_Inverter – Mô phỏng hoạt động máy điều hòa không khí Non-Inverter (tiết lưu ống mao)

Tác giả: ThS. Lê Vĩnh Triều – Bộ môn Điện lạnh, Khoa Điện, Trường Cao đẳng nghề An Giang

📘 **Hướng dẫn sử dụng chi tiết (Word, có hình minh họa):** [HuongDan_SuDung_AGVC_MoPhongAC_Non_Inverter.docx](HuongDan_SuDung_AGVC_MoPhongAC_Non_Inverter.docx)

![](../docs/images/sodo_mophong_ac_non_inverter.png)

Ứng dụng mô phỏng máy điều hòa không khí 1 chiều **Non-Inverter** (mono – máy nén tốc độ cố định) tiết lưu bằng **ống mao**.
Sơ đồ hoạt cảnh thể hiện dòng môi chất theo pha, máy nén rôto, quạt dàn nóng 1 tốc độ, quạt dàn lạnh 3 tốc độ, ống mao, phin lọc,
đồng hồ áp thấp – áp cao, dòng điện máy nén (giá trị đo và định mức); remote hồng ngoại, bo mạch dàn lạnh, OLP máy nén; sơ đồ mạch điện mô phỏng hoạt động;
đồ thị lgP-h, bảng điểm trạng thái, so sánh với máy chuẩn, 11 kịch bản sự cố và chế độ kiểm tra chẩn đoán cho sinh viên.
Bố cục, cách dùng giống app `AGVC_MoPhongAC_Inverter`.

Ứng dụng **không dùng MQTT**, không cần `config.json` hay Secrets.

## Đối tượng mô phỏng

| Bộ phận | Đặc điểm mô phỏng |
|---|---|
| Máy nén | Rôto 1 pha, động cơ PSC 2880 v/ph, tụ ngâm; chỉ chạy hết công suất hoặc dừng |
| Tiết lưu | **Ống mao** + phin lọc đặt ở dàn nóng; tiết diện cố định, dòng chảy tới hạn |
| Quạt dàn nóng | Hướng trục, **1 tốc độ**, chạy cùng máy nén (chung dây 1 từ bo mạch dàn lạnh) |
| Quạt dàn lạnh | Lồng sóc PSC, **3 tốc độ** L – M – H (đầu dây động cơ), Auto, Turbo |
| Bảo vệ | Trễ khởi động 3 phút, chống đóng băng dàn lạnh (bo mạch dàn lạnh); OLP trên máy nén |
| Điều khiển | Remote hồng ngoại; cảm biến TH phòng (gió hồi) và TH dàn (giữa dàn lạnh). Dàn nóng **không có bo mạch, không có cảm biến** |

## Hai chế độ mô phỏng

App mở ở chế độ theo thời gian. Nút **📌 Phân tích trạng thái này** chuyển sang trang trạng thái xác lập; nút
**⏱️ Quay lại mô phỏng theo thời gian** để trở lại. Áp suất hiển thị theo bar (dư), đồng hồ ghi cả psi:

| Chế độ | Dùng để |
|---|---|
| **⏱️ Theo thời gian – remote, phòng, bo mạch** (mặc định) | Bật máy bằng remote, quan sát máy nén chạy – dừng theo thermostat, trễ 3 phút, quạt, OLP, nhiệt độ – độ ẩm phòng; tua nhanh, nhật ký, đồ thị diễn biến, lgP-h trực tiếp, sơ đồ mạch điện cập nhật liên tục |
| **📊 Trạng thái xác lập – đặt điều kiện vận hành** | Đặt nhiệt độ gió hồi, ngoài trời, tốc độ quạt dàn lạnh; xem đồ thị lgP-h chi tiết, bảng điểm trạng thái, so sánh với máy chuẩn, đặc tính ống mao theo tải, dấu hiệu sự cố |

### Mô phỏng theo thời gian

![](../docs/images/thoi_gian_ac_non_inverter.png)

- **Thanh điều khiển:** ⏸ Tạm dừng · tốc độ ×1 … ×180 · ⏩ +10 phút · ⏩ +1 giờ · đồng hồ ngày – giờ · ↺ Khởi động lại ·
  🔊 tiếng bíp · 📌 **Phân tích trạng thái này** (chuyển gió hồi, ngoài trời, tốc độ quạt dàn lạnh đang chạy sang trang xác lập).
- **Remote:** ON/OFF, MODE (AUTO – COOL – DRY – FAN), TEMP ▲▼, FAN, SWING, SLEEP, TURBO, LIGHT, TIMER ON/OFF.
- **Bo mạch dàn lạnh:** thermostat chạy khi phòng ≥ t đặt + vi sai/2, ngắt khi phòng ≤ t đặt − vi sai/2 (vi sai 1 – 3 K, đặt ở
  thanh bên), trễ bảo vệ 3 phút, rơ-le RY1 cấp điện máy nén + quạt dàn nóng, rơ-le quạt dàn lạnh H – M – L, chống đóng băng,
  DRY chạy 8 phút – nghỉ 6 phút, Sleep, Turbo 20 phút, hẹn giờ.
- **Dàn nóng (không bo mạch):** OLP ngắt máy nén khi quá nóng (115 °C), tự đóng lại khi nguội (70 °C); bo mạch dàn lạnh không
  biết OLP đã ngắt nên quạt vẫn chạy.
- **Chế độ Auto – Vận hành tự động / Chế độ Manual – Đặt điều kiện vận hành** (ô chọn trên thanh điều khiển):
  - **Auto:** phòng 16 m², 2 người, cách nhiệt trung bình, ngoài trời 35 °C; nhiệt độ phòng tự diễn biến theo tải nhiệt.
  - **Manual:** người vận hành đặt **nhiệt độ ngoài trời** (24 – 44 °C) và **nhiệt độ gió vào dàn lạnh** (16 – 36 °C), giữ cố định;
    **độ bẩn dàn lạnh**, **độ bẩn dàn nóng** (0 – 100 %); **quạt dàn lạnh** Auto (remote, bo mạch) hoặc Manual 30 – 110 %
    (L ≈ 70 %, M ≈ 85 %, H = 100 %, Turbo ≈ 110 %); **quạt dàn nóng** Auto (chạy cùng máy nén) hoặc Manual 0 – 100 %.
    Remote, thermostat, trễ 3 phút, OLP vẫn hoạt động. Mỗi tổ hợp điều kiện mới, app lập bảng trạng thái (dưới 1 giây).
    Bấm 📌 Phân tích trạng thái này: độ bẩn hai dàn, tốc độ quạt dàn nóng chuyển vào mục Tình trạng thiết bị ở thanh bên. Dùng để khảo sát **đặc tính ống mao** theo tải mà không phải chờ phòng
    thay đổi: gió vào thấp, quạt thấp → độ quá nhiệt về 0, hơi ẩm về máy nén; gió vào cao → độ quá nhiệt lớn, đầu đẩy nóng.
- **Sự cố:** chọn kịch bản hoặc chỉnh mức độ khi máy đang chạy; chế độ kiểm tra tạo sự cố ẩn và khởi động lại mô phỏng.

## Remote điều khiển

| Phím | Chức năng trong mô phỏng |
|---|---|
| ON/OFF | Bật / tắt máy. Tắt: ngắt máy nén, quạt hai dàn, đóng cánh đảo gió; hủy hẹn giờ tắt, Sleep, Turbo |
| MODE | AUTO → COOL → DRY → FAN. AUTO (máy 1 chiều): phòng ≥ 20 °C làm lạnh, dưới 20 °C chỉ chạy quạt |
| TEMP ▲▼ | Nhiệt độ đặt 16 – 30 °C |
| FAN | Auto (Δt > 2 K: Cao; > 1 K: Vừa; còn lại: Thấp) → Thấp (L) → Vừa (M) → Cao (H) |
| SWING | Bật / tắt đảo gió (motor bước) |
| SLEEP | Nhiệt độ đặt hiệu lực + 1 K sau 1 giờ, + 2 K sau 2 giờ; quạt thấp |
| TURBO | Chỉ ở COOL: quạt Turbo, nhiệt độ đặt hiệu lực 16 °C trong 20 phút |
| LIGHT | Bật / tắt màn hình dàn lạnh |
| TIMER ON / OFF | Mỗi lần nhấn + 0,5 giờ (trên 10 giờ: + 1 giờ), quá 12 giờ thì hủy |

## Sơ đồ mạch điện

Phía trên khung sơ đồ có 3 nút: **❄️ Sơ đồ hệ thống lạnh** · **⚡ Sơ đồ cấp nguồn cục lạnh** · **⚡ Sơ đồ cấp nguồn cục nóng**. Hai sơ đồ mạch điện là
hai kiểu cấp nguồn, đấu dây thường gặp của máy Non-Inverter, cùng một mô phỏng, chuyển qua lại bất cứ lúc nào.

### Sơ đồ cấp nguồn cục lạnh – nguồn cấp ở dàn lạnh, dây liên kết 1 · N · ⏚

![](../docs/images/mach_dien_ac_non_inverter.png)

| Khối | Nội dung hiển thị |
|---|---|
| Nguồn, bo mạch dàn lạnh | Aptomat 2P, cầu chì F1, varistor ZNR, nguồn xung 12 V / 5 V, MCU, ULN2003, rơ-le **RY1** (máy nén + quạt dàn nóng), rơ-le quạt dàn lạnh **H – M – L**, bo hiển thị – mắt nhận IR |
| Cảm biến | TH phòng, TH dàn: NTC 10 kΩ (B = 3950) chia áp với điện trở kéo lên 10 kΩ – 5 V; hiển thị **U (V), R (kΩ) và nhiệt độ quy đổi** |
| Tải dàn lạnh | Quạt dàn lạnh PSC 3 cấp + tụ; motor đảo gió (bước 12 V, 5 dây) |
| Dây liên kết | 1 · N · ⏚; dòng dây 1 (ampe kìm), điện áp U1–N ở cầu đấu dàn nóng |
| Dàn nóng | OLP – máy nén C / R / S – tụ máy nén; quạt dàn nóng PSC 1 tốc độ – tụ quạt |

Dây có điện đổi màu (L đỏ, N xanh, 12 V cam, 5 V xanh lá, không điện xám); vạch chạy thể hiện chiều và độ lớn dòng điện.

### Sơ đồ cấp nguồn cục nóng – nguồn cấp ở dàn nóng, dây liên kết 1 · 2 · S · ⏚, dàn nóng có rơ-le

![](../docs/images/mach_dien2_ac_non_inverter.png)

| Khối | Nội dung hiển thị |
|---|---|
| Nguồn dàn nóng | Nguồn 1 pha 220 V vào **CB (aptomat 2P) đặt ở dàn nóng** → cầu đấu dàn nóng **L · N · 1 · 2 · S**; L nối tắt sang 1, N sang 2 |
| Dây liên kết | **1 (L), 2 (N)** cấp điện cho bo mạch dàn lạnh; **S** – dây điều khiển 220 V; ⏚ nối vỏ. Hiển thị dòng dây 1, điện áp 1–2, S–2 |
| Bo mạch dàn lạnh | Cầu chì F1, nguồn xung, MCU, ULN2003, **RY1 đóng pha L ra dây S**, rơ-le quạt dàn lạnh H – M – L, motor đảo gió (bước 12 V, 5 dây COM, Φ1 – Φ4), cảm biến NTC |
| Rơ-le dàn nóng (RY-DN) | **Cuộn hút 220 V nối S – N**; tiếp điểm cấp L cho quạt dàn nóng và máy nén (qua OLP) |
| Tải dàn nóng | Quạt dàn nóng PSC – tụ quạt; OLP – máy nén C / R / S – tụ máy nén |

Khác sơ đồ cấp nguồn cục lạnh: dòng máy nén **không đi qua dây liên kết và RY1 của bo mạch dàn lạnh** – dây S chỉ mang dòng cuộn hút (≈ 0,03 A);
dàn lạnh nhận điện chờ qua dây 1 – 2 nên **phải ngắt CB ở dàn nóng** trước khi sửa chữa. Trễ 3 phút, thermo-OFF, chống đóng băng:
RY1 mở → S = 0 V → rơ-le dàn nóng nhả; OLP ngắt: rơ-le dàn nóng vẫn hút, quạt dàn nóng vẫn chạy, chân C máy nén mất điện.

## Chạy trên máy

**Windows**
```bat
cd AGVC_MoPhongAC_Non_Inverter
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python -m streamlit run app.py
```

**macOS**
```bash
cd AGVC_MoPhongAC_Non_Inverter
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m streamlit run app.py
```

Nên dùng Python 3.12. Trình chiếu cho sinh viên trong mạng LAN: thêm `--server.address 0.0.0.0` và mở địa chỉ *Network URL* hiển thị trong cửa sổ lệnh.

## Streamlit Community Cloud

| Ô | Giá trị |
|---|---|
| Repository | `trieucdnag/AGVC-HeThongLanh` |
| Branch | `main` |
| Main file path | `AGVC_MoPhongAC_Non_Inverter/app.py` |
| Python version (Advanced settings) | 3.12 |
| Secrets | để trống |

## Điều khiển

| Nhóm | Thông số |
|---|---|
| Cấu hình | Môi chất R32 / R410A / R22; năng suất 9.000 – 24.000 BTU/h; nền sơ đồ trắng (mặc định) hoặc đen; vi sai thermostat 1 – 3 K; áp suất theo bar dư |
| Điều kiện vận hành (trang xác lập) | Nhiệt độ gió hồi 14 – 36 °C, ngoài trời 18 – 46 °C, tốc độ quạt dàn lạnh Thấp / Vừa / Cao / Turbo |
| Sự cố | Thiếu gas · Dư gas · Dàn nóng bám bẩn · Tụ quạt dàn nóng hỏng · Tụ quạt dàn nóng yếu · Tắc ống mao / phin lọc · Ống mao quá ngắn · Dàn lạnh bẩn / lọc gió tắc · Tụ quạt dàn lạnh yếu · Máy nén yếu · Tụ máy nén hỏng |
| Kiểm tra | Tạo sự cố ngẫu nhiên, ẩn nguyên nhân; sinh viên chọn chẩn đoán và kiểm tra đáp án |

## Gợi ý bài thực hành

- **Chu kỳ thermostat:** đặt 25 °C, chạy ×60 trong 2 giờ; đọc thời gian chạy/nghỉ của máy nén, biên độ dao động nhiệt độ phòng,
  điện năng; đổi vi sai thermostat, so sánh.
- **Đặc tính ống mao (Chế độ Manual):** ngoài trời 35 °C, đặt 16 °C; lần lượt đặt gió vào dàn lạnh 32 → 27 → 22 → 18 °C và đổi quạt
  Cao → Thấp; sau mỗi lần bấm ⏩ +10 phút, ghi Po, Pk, SH, SC, TD, dòng điện, Qo. Nhận xét: tải nhỏ → SH ≈ 0, hút ẩm về máy nén;
  tải lớn → SH lớn, đầu đẩy nóng.
- **Trễ 3 phút:** tắt rồi bật lại ngay – quan sát áp suất hai phía cân bằng qua ống mao trước khi máy nén được phép chạy lại.
- **OLP:** kịch bản tụ quạt dàn nóng hỏng – máy nén chạy vài phút rồi OLP ngắt, quạt dàn nóng vẫn có điện, bo mạch vẫn báo đang làm lạnh.
- **Tụ máy nén hỏng:** dòng điện khóa rôto, máy nén kêu ù, OLP ngắt – đóng lặp lại.
- **Đọc mạch điện:** theo dõi RY1 trong lúc trễ 3 phút (U1–N = 0 V), khi thermo-OFF, khi OLP ngắt (dây 1 vẫn 220 V nhưng chân C
  mất điện) và khi tụ máy nén hỏng (dòng khóa rôto chỉ qua cuộn chạy C–R, cuộn đề không có dòng); đọc U – R – nhiệt độ của cảm biến NTC.
- **Hút ẩm (DRY):** so sánh độ ẩm phòng, nhiệt độ phòng, điện năng giữa COOL và DRY.

## Cấu trúc mã

```
app.py                  Giao diện Streamlit: trang theo thời gian (mặc định) và trang trạng thái xác lập
core/mo_hinh.py         Mô hình nhiệt động tựa ổn định máy mono ống mao (CoolProp + scipy), bảng trạng thái xác lập
core/giao_dien.py       Dữ liệu gửi cho component: bảng trạng thái, phòng, sự cố, cấu hình
core/mono_template.html Component thời gian thực: remote, bo mạch, sơ đồ hệ thống lạnh, mạch điện, đồ thị, nhật ký, Chế độ Auto / Manual
core/tinh_chat.py       Tính chất môi chất, đa thức gửi cho JavaScript, đường bão hòa
```

## Giới hạn mô hình

Mô hình tựa ổn định: bỏ qua tổn thất áp trên ống và dàn, quá độ dùng khâu quán tính bậc nhất, bỏ qua đóng tuyết làm giảm gió;
OLP mô phỏng bằng nhiệt độ đĩa lưỡng kim theo bình phương dòng điện và nhiệt độ đầu đẩy. Kết quả đúng xu hướng, gần đúng về
trị số; dùng cho giảng dạy.
