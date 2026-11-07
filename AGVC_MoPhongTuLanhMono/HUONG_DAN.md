# AGVC_MoPhongTuLanhMono – Mô phỏng tủ lạnh mono 2 cửa, xả đá tự động bằng timer 4 chân

**Tác giả:** ThS. Lê Vĩnh Triều – Trưởng bộ môn Điện lạnh, Khoa Điện, Trường Cao đẳng nghề An Giang

Tủ lạnh 2 cửa (~ 250 lít) ngăn đông ở trên, ngăn mát ở dưới, **một dàn lạnh** đặt sau ngăn đông. Quạt dàn lạnh thổi gió vào ngăn đông, một phần qua **cửa gió chỉnh tay** xuống ngăn mát. Máy nén piston **tốc độ cố định** (2 cực, 50 Hz), khởi động bằng **rơ le PTC**, bảo vệ bằng **OLP**; dàn ngưng đối lưu tự nhiên, ống sưởi chống đọng sương, phin lọc, **ống mao hàn với ống hút** (hồi nhiệt), bình tích lỏng. Điều khiển bằng **thermostat cơ đặt ở ngăn mát** (ngăn đông không có thermostat – nhiệt độ ngăn đông chỉnh bằng cửa gió: mở nhỏ thì ngăn đông lạnh hơn) và **timer xả đá 4 chân**, cảm biến lạnh (sò), cảm biến nóng (cầu chì nhiệt), điện trở xả đá, công tắc cửa cho đèn và quạt. Môi chất **R600a**, **R134a**.

## Nội dung
- **❄️ Sơ đồ hệ thống lạnh / ⚡ Sơ đồ mạch điện**: hai nút chuyển trong cùng khung mô phỏng (như mô phỏng máy điều hòa) – cùng một mô phỏng, chuyển qua lại bất cứ lúc nào; bảng đo kiểm và nhật ký sự kiện ngay bên dưới.
- **Sơ đồ mô phỏng hệ thống lạnh**:
  - màu ống theo trạng thái môi chất, dòng chảy theo lưu lượng;
  - dàn lạnh, dàn ngưng chia vùng theo Δh, lớp tuyết bám dàn, điện trở xả đá nóng đỏ;
  - gió lạnh trong hai ngăn, cửa gió, đèn, cửa mở;
  - đồng hồ áp suất hút – đẩy, mặt timer (vòng cam 8 h làm lạnh + 12 phút xả đá);
  - thiết bị điện đặt đúng vị trí: hộp điều khiển ở nóc ngăn mát (thermostat có bầu cảm biến, timer, đèn), công tắc cửa (quạt) ở khung ngăn đông, công tắc cửa (đèn) ở khung ngăn mát, cảm biến lạnh (sò) kẹp trên ống dàn lạnh, cảm biến nóng (cầu chì nhiệt) cạnh điện trở xả đá;
  - trạng thái 8 thiết bị, chỉ số chu trình.
- **Sơ đồ mạch điện** (theo sơ đồ timer 4 chân thông dụng, có thêm công tắc cửa cho quạt): đường L ở trên, N ở dưới.
  - Nhánh đèn: công tắc cửa (đèn) – đèn.
  - Thermostat (ngăn mát) → chân 3 timer; 3–4 → quạt dàn lạnh qua **công tắc cửa (quạt)** và máy nén qua rơ le bảo vệ (OLP), PTC nối R – S.
  - 3–2 → cảm biến lạnh (sò) → cảm biến nóng (cầu chì nhiệt) → điện trở xả đá → N; motor timer nối 3–1, chân 1 về điểm giữa hai cảm biến.
  - Dây có điện tô đỏ (pha L) hoặc xanh (N), dây không có điện tô xám; nét chạy cho biết nhánh đang có dòng điện.
  - Tiếp điểm đóng / mở theo trạng thái thực; hiển thị điện áp chân 3, 4, 2, 1 so với N và dòng điện từng nhánh.
- **Bảng đo kiểm** (đồng hồ vạn năng, ampe kìm), **nhật ký sự kiện** (thermostat đóng/ngắt, timer chuyển tiếp điểm, sò hở mạch, PTC, OLP…), **bảng điện trở đo nguội** của từng phần tử.
- **Tình huống vận hành**: Chế độ Auto và Chế độ Manual – đặt điều kiện vận hành (xem mục bên dưới); chạy đủ 24 h ở Chế độ Auto thì hiện tổng kết kWh/ngày – kWh/năm.
- **9 sự cố**: cảm biến lạnh (sò) hở, cảm biến nóng đứt, đứt điện trở xả đá, motor timer không quay, thermostat dính tiếp điểm, **PTC hỏng (hở mạch)** (máy nén kêu ù, không quay, OLP nhảy – tự đóng lại theo chu kỳ khoảng 2 phút; chỉ lộ ra ở lần khởi động sau), quạt dàn lạnh hỏng, **thiếu gas** (áp suất hút thấp, SH lớn, ngăn đông không đông, dòng nhỏ), **xì hết gas** (hai phía ≈ 0 psig, máy chạy không tải, không lạnh); kèm biểu hiện và cách kiểm tra.
- **Thao tác**:
  - núm thermostat ngăn mát số 1 – 7 (số 4: ngắt 2,1 °C, đóng 4,1 °C), núm cửa gió ngăn mát 1 – 4;
  - mở cửa ngăn đông / ngăn mát;
  - xoay timer sang xả đá / về làm lạnh;
  - cảm biến lạnh (sò): **Tự động** (đóng < −5 °C, hở > +10 °C) / **Đóng** (nối tắt hai đầu dây – thử điện trở xả đá khi dàn còn ấm; giữ lâu thì dàn nóng quá 72 °C làm đứt cảm biến nóng) / **Mở** (tháo một đầu dây – điện trở không nóng, motor timer quay hết đoạn xả đá);
- **Kết quả tính toán**: đồ thị diễn biến theo thời gian, **lgP-h**, bảng điểm nút, **công thức nhiệt lượng thế số** (KaTeX), cân bằng năng lượng, nhiệt lượng riêng.

## Tình huống vận hành (như mô phỏng máy điều hòa Non-Inverter)
- Thanh công cụ: **⏸ Tạm dừng / ▶ Chạy**, **tốc độ** (×1 – ×1800, mặc định ×10), **⏩ +10 phút**, **⏩ +1 giờ**, đồng hồ mô phỏng, **↺ Khởi động lại** (tủ mới cắm điện: ngăn đông, ngăn mát, dàn lạnh bằng nhiệt độ môi trường), ô chọn chế độ.
- Mở phần mềm: tủ bắt đầu từ nhiệt độ môi trường, tốc độ ×10.
- **Chế độ Auto – Vận hành tự động** (mặc định): nhiệt độ hai ngăn tự diễn biến theo tải nhiệt (nhiệt độ phòng, thực phẩm, lịch mở cửa 24 h).
- **Chế độ Manual – Đặt điều kiện vận hành**: tự đặt nhiệt độ phòng (16 – 43 °C), **nhiệt độ ngăn đông, ngăn mát giữ cố định**, lượng tuyết bám dàn lạnh (0 – 600 g, giữ trong lúc chạy lạnh), độ bẩn dàn ngưng (0 – 100 %), quạt dàn lạnh Auto (theo timer, công tắc cửa) hoặc Manual 0 – 120 %. Thermostat, timer, sò, OLP, sự cố vẫn hoạt động như thường: ngăn mát ≥ điểm đóng của thermostat thì máy nén chạy liên tục. Dùng để quan sát **đặc tính ống mao** – áp suất, độ quá nhiệt, dòng điện thay đổi theo tải mà không phải chờ tủ thay đổi.

## Chân timer 4 chân
| Chân | Nối với | Ghi chú |
|---|---|---|
| 3 | L sau thermostat | chân chung (C) của tiếp điểm và motor timer |
| 1 | điểm giữa cảm biến lạnh và cảm biến nóng | **3–1: nguồn motor timer**; dòng motor (vài mA) về N qua cảm biến nóng và điện trở xả đá |
| 4 | quạt dàn lạnh (qua công tắc cửa), máy nén (qua OLP) | **3–4: chạy lạnh** |
| 2 | cảm biến lạnh (sò) → cảm biến nóng → điện trở xả đá → N | **3–2: xả đá** |

- Lúc xả đá, sò còn đóng thì hai đầu motor timer cùng là pha L nên motor **đứng yên**; dàn lên +10 °C sò hở, điện trở tắt, motor quay hết đoạn cam xả đá (12 phút nhỏ giọt) rồi về 3–4.
- Cảm biến nóng đứt hoặc điện trở xả đá đứt: motor timer mất đường về N, **timer đứng yên**; đứng ở 3–4 thì tủ không bao giờ xả đá.
- Mở cửa: công tắc cửa (đèn) đóng – đèn sáng; công tắc cửa (quạt) hở – quạt dàn lạnh dừng.

## Đơn vị áp suất
- Đồng hồ áp suất hút – đẩy chỉ **psig** (áp suất dư như đồng hồ nạp gas; 0 psig = áp suất khí quyển, giá trị âm là chân không), kèm psia và nhiệt độ bão hòa.
- Bảng điểm nút, công thức thế số và đồ thị lgP-h dùng **psia** (áp suất tuyệt đối); tỷ số nén tính bằng áp suất tuyệt đối.
- Đổi: 1 bar = 14,5038 psi; psig = psia − 14,7.

## Chạy
- Mở thẳng `tu_lanh_mono.html` bằng trình duyệt (KaTeX đã nhúng; Plotly tải từ cdnjs, dự phòng jsDelivr), hoặc
- `pip install -r requirements.txt` rồi `streamlit run app.py` (Plotly nhúng từ gói Python nên chạy được không cần Internet).

## Tính lại số liệu
```bash
cd tools
pip install CoolProp numpy pillow
python gen.py                       # bảng tính chất R600a, R134a → data.json
npm pack katex@0.16.9 && tar xzf katex-0.16.9.tgz   # một lần, để nhúng KaTeX
python build.py                     # ghép template.html + data.json → ../tu_lanh_mono.html
```
Điểm định mức (`DM_F`), lượng nạp, ηi, λ, hồi nhiệt ở đầu `gen.py`; thông số tủ, thermostat, timer, sò, cầu chì, điện trở ở hằng `P`, `TH`, `BETA` trong `template.html`.

## Giả thiết
- Máy nén: ηi = 0,72; λ = 0,92 − 0,045(π − 1); 30 % công nén tỏa qua vỏ máy nén; dung tích xi lanh chọn để Q0 = 110 W ở t0 = −25 °C, tk = 42 °C.
- Ống mao: m = k·√(2ρΔP)·(1 + 0,04·SC); độ quá lạnh thay đổi theo mức lỏng trong dàn lạnh.
- Timer: 8 h làm lạnh + 12 phút đoạn cam xả đá (motor quay khi thermostat đóng và sò đã hở); motor timer ≈ 16 kΩ.
- Sò xả đá đóng dưới −5 °C, hở trên +10 °C; cầu chì nhiệt 72 °C.
- Máy nén không khởi động được khi chênh áp > 51 psi (3,5 bar).
- Giá trị điện trở và ngưỡng chẩn đoán là số liệu tham khảo cho giảng dạy.
