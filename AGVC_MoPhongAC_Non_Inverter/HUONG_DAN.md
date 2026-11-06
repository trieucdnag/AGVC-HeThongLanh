# AGVC_MoPhongAC_Non_Inverter – Mô phỏng hoạt động máy điều hòa không khí Non-Inverter (tiết lưu ống mao) kèm remote

Trường Cao đẳng nghề An Giang – Khoa Điện – Bộ môn Điện lạnh · Tác giả: ThS. Lê Vĩnh Triều

## 1. Đối tượng mô phỏng

Máy điều hòa không khí 1 chiều **Non-Inverter** (mono – máy nén tốc độ cố định), 9.000 – 24.000 BTU/h, môi chất R32 / R410A / R22:

| Bộ phận | Đặc điểm mô phỏng |
|---|---|
| Máy nén | Rôto 1 pha, động cơ PSC 2880 v/ph, tụ ngâm; chỉ chạy hết công suất hoặc dừng |
| Tiết lưu | **Ống mao** + phin lọc đặt ở dàn nóng; tiết diện cố định, dòng chảy tới hạn |
| Quạt dàn nóng | Hướng trục, **1 tốc độ**, chạy cùng máy nén (chung dây cấp từ bo mạch dàn lạnh) |
| Quạt dàn lạnh | Lồng sóc, **3 tốc độ** L – M – H (đầu dây động cơ), Auto, Turbo |
| Bảo vệ | Trễ khởi động 3 phút, chống đóng băng dàn lạnh (bo mạch dàn lạnh); OLP trên máy nén |
| Điều khiển | Remote hồng ngoại; cảm biến TH phòng (gió hồi) và TH dàn (giữa dàn lạnh) |

## 2. Cách dùng

1. Chọn môi chất, công suất, phòng (diện tích, số người, cách nhiệt, nắng chiều) và thời tiết ở thanh bên.
2. Trên khung mô phỏng: bấm **ON/OFF** trên remote. Chọn tốc độ mô phỏng (×1 … ×180) hoặc **⏩ +10 phút / +1 giờ**.
3. Dùng các phím remote: MODE, TEMP ▲▼, FAN, SWING, SLEEP, TURBO, LIGHT, TIMER ON/OFF. Dàn lạnh kêu bíp và đèn IR nháy khi nhận lệnh.
4. Quan sát: sơ đồ môi chất (màu theo pha, tốc độ dòng), đồng hồ áp thấp – áp cao, ampe kìm, bo mạch dàn lạnh (rơ-le, trễ 3 phút,
   thermostat, chống đóng băng), đồ thị diễn biến, lgP-h trực tiếp, nhật ký vận hành (tải CSV).
5. Bấm **⚡ Sơ đồ mạch điện** (phía trên sơ đồ) để chuyển sang mạch điện của cùng mô phỏng: nguồn – aptomat – cầu chì – varistor,
   nguồn xung, MCU, driver ULN2003, rơ-le RY1 (máy nén + quạt dàn nóng), rơ-le quạt dàn lạnh H – M – L, motor đảo gió, cảm biến NTC
   (điện áp, điện trở), dây liên kết 1 · N · ⏚, dàn nóng: OLP – máy nén C/R/S – tụ máy nén, quạt dàn nóng – tụ quạt.
   Dây có điện đổi màu (L đỏ, N xanh, 12 V cam, 5 V xanh lá), vạch chạy thể hiện chiều và độ lớn dòng điện; nhãn đo dòng từng nhánh,
   điện áp U1–N ở cầu đấu dàn nóng, dòng ampe kìm dây 1. Bấm **❄️ Sơ đồ hệ thống lạnh** để quay lại.
6. Bấm **📌 Phân tích trạng thái này** để xem đồ thị lgP-h chi tiết, bảng điểm nút, so sánh với máy chuẩn ở thẻ bên dưới.
7. Đổi **kịch bản sự cố** khi máy đang chạy để thấy phản ứng; hoặc bật **Chế độ kiểm tra** (sự cố ngẫu nhiên, ẩn nguyên nhân) để luyện chẩn đoán.

## 3. Sự cố mô phỏng

Thiếu gas · Dư gas · Dàn nóng bám bẩn · Tụ quạt dàn nóng hỏng (quạt không quay) · Tụ quạt dàn nóng yếu · Tắc ống mao / phin lọc ·
Ống mao quá ngắn (thay sai) · Dàn lạnh bẩn / lọc gió tắc · Tụ quạt dàn lạnh yếu · Máy nén yếu · Tụ máy nén hỏng (không khởi động).

## 4. Gợi ý bài thực hành

- **Chu kỳ thermostat:** đặt 25 °C, chạy ×60 trong 2 giờ; đọc thời gian chạy/nghỉ của máy nén, biên độ dao động nhiệt độ phòng,
  điện năng; đổi vi sai thermostat, so sánh.
- **Trễ 3 phút:** tắt rồi bật lại ngay – quan sát áp suất hai phía cân bằng qua ống mao trước khi máy nén được phép chạy lại.
- **Đặc tính ống mao:** so sánh độ quá nhiệt khi phòng nóng (mới bật máy) và khi phòng đã mát, quạt thấp (Sleep).
- **OLP:** kịch bản tụ quạt dàn nóng hỏng – máy nén chạy vài phút rồi OLP ngắt, quạt dàn nóng vẫn có điện, bo mạch vẫn báo đang làm lạnh.
- **Tụ máy nén hỏng:** dòng điện khóa rôto, máy nén kêu ù, OLP ngắt – đóng lặp lại.
- **Đọc mạch điện:** trên sơ đồ mạch điện, theo dõi RY1 trong lúc trễ 3 phút (U1–N = 0 V), khi thermo-OFF, khi OLP ngắt
  (dây 1 vẫn 220 V nhưng chân C mất điện) và khi tụ máy nén hỏng (dòng khóa rôto chỉ qua cuộn chạy C–R, cuộn đề không có dòng).
- **Hút ẩm (DRY):** so sánh độ ẩm phòng, nhiệt độ phòng, điện năng giữa COOL và DRY.

Mô hình phục vụ giảng dạy: đúng xu hướng, gần đúng về trị số.
