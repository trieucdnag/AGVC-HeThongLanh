# AGVC_MoPhongTuLanhInverter – Mô phỏng tủ lạnh 2 cửa Inverter điều khiển bằng board mạch

**Tác giả:** ThS. Lê Vĩnh Triều – Trưởng bộ môn Điện lạnh, Khoa Điện, Trường Cao đẳng nghề An Giang

Tủ lạnh 2 cửa (~ 250 lít) ngăn đông ở trên, ngăn mát ở dưới, **một dàn lạnh** đặt sau ngăn đông. **Board mạch chính** điều khiển toàn bộ tủ:
- **Máy nén BLDC inverter** (4 cực, 1300 – 4300 vg/ph, 43 – 143 Hz) cấp điện qua cầu chỉnh lưu, tụ lọc (bus DC ≈ 310 V) và **IPM** (6 IGBT nghịch lưu ra 3 pha U – V – W).
- **Quạt dàn lạnh DC 12 V** điều tốc bằng PWM, board đọc tín hiệu **FG** để biết quạt có quay; **quạt dàn ngưng DC**.
- **Damper điện** (motor bước) mở/đóng gió xuống ngăn mát.
- **Relay RY1** cấp điện trở xả đá (160 W) nối tiếp **cầu chì nhiệt**.
- **4 cảm biến NTC**: ngăn mát (R), ngăn đông (F), dàn lạnh (D), môi trường (A); công tắc cửa ngăn đông, ngăn mát; đèn LED.

Tiết lưu bằng ống mao hàn với ống hút (hồi nhiệt), bình tích lỏng, ống sưởi chống đọng sương. Môi chất **R600a**, **R134a**.

## Nội dung
- **❄️ Sơ đồ hệ thống lạnh / ⚡ Sơ đồ mạch điện**: hai nút chuyển trong cùng khung mô phỏng (như mô phỏng máy điều hòa) – cùng một mô phỏng, chuyển qua lại bất cứ lúc nào; bảng đo kiểm và nhật ký sự kiện ngay bên dưới.
- **Sơ đồ hệ thống lạnh**:
  - màu ống theo trạng thái môi chất, dòng chảy theo lưu lượng (thay đổi theo tần số);
  - dàn lạnh, dàn ngưng chia vùng theo Δh, lớp tuyết bám, điện trở xả đá nóng đỏ;
  - gió lạnh trong hai ngăn qua damper, cửa mở, đèn LED;
  - vị trí board, 4 cảm biến, công tắc cửa, damper, quạt;
  - đồng hồ áp suất hút – đẩy (psig), **đồng hồ tần số máy nén**;
  - trạng thái 8 thiết bị theo board, chỉ số chu trình.
- **Sơ đồ mạch điện board** (sơ đồ khối):
  - phích cắm → cầu chì F1, varistor → relay xả đá → điện trở → cầu chì nhiệt → N;
  - cầu chỉnh lưu → tụ lọc 310 V DC → IPM → máy nén 3 pha (tần số, điện áp, dòng pha);
  - nguồn xung → +12 V, +5 V → MCU;
  - NTC – điện trở kéo lên 10 kΩ → chân ADC (điện áp, điện trở hiển thị trực tiếp);
  - MCU → transistor/IPM → quạt, damper, LED, relay (nét đứt: tín hiệu điều khiển);
  - dây sáng khi có điện, chấm chạy khi có dòng.
- **Bảng đo kiểm** trên board, **nhật ký sự kiện** của board, **bảng NTC** (R, U theo t), **bảng mã lỗi**.
- **Tình huống vận hành**: Chế độ Auto và Chế độ Manual – đặt điều kiện vận hành (xem mục bên dưới); chạy đủ 24 h ở Chế độ Auto thì hiện tổng kết kWh/ngày – kWh/năm.
- **9 sự cố**: cảm biến ngăn mát hở (E1), cảm biến ngăn đông chập (E2 – chạy dự phòng), cảm biến dàn lạnh hở (E3 – xả đá theo giờ), cầu chì nhiệt đứt (E4), quạt dàn lạnh hỏng (E5), damper kẹt đóng, máy nén/IPM không khởi động (E6), thiếu gas, xì hết gas; kèm biểu hiện và cách kiểm tra.
- **Thao tác**: cài đặt nhiệt độ ngăn đông, ngăn mát, chu kỳ xả đá; mở/đóng cửa; chế độ test của board (ép chạy lạnh, ép xả đá).
- **Kết quả tính toán**: đồ thị diễn biến (nhiệt độ, tần số, quạt, damper, công suất, tuyết), **lgP-h**, bảng điểm nút, **công thức nhiệt lượng thế số** (KaTeX), cân bằng năng lượng.

## Tình huống vận hành (như mô phỏng máy điều hòa)
- Thanh công cụ: **⏸ Tạm dừng / ▶ Chạy**, **tốc độ** (×1 – ×1800, mặc định ×10), **⏩ +10 phút**, **⏩ +1 giờ**, đồng hồ mô phỏng, **↺ Khởi động lại** (tủ mới cắm điện: ngăn đông, ngăn mát, dàn lạnh bằng nhiệt độ môi trường), ô chọn chế độ.
- Mở phần mềm: tủ bắt đầu từ nhiệt độ môi trường, tốc độ ×10.
- **Chế độ Auto – Vận hành tự động** (mặc định): nhiệt độ hai ngăn tự diễn biến theo tải nhiệt (nhiệt độ phòng, thực phẩm, lịch mở cửa 24 h).
- **Chế độ Manual – Đặt điều kiện vận hành**: tự đặt nhiệt độ phòng (16 – 43 °C), **nhiệt độ ngăn đông, ngăn mát giữ cố định**, tuyết bám dàn lạnh (0 – 600 g, giữ trong lúc chạy lạnh), bẩn dàn ngưng (0 – 100 %), **máy nén Auto / Manual 43 – 143 Hz**, **quạt dàn lạnh Auto / Manual 0 – 100 %**. Board vẫn quyết định chạy – dừng, xả đá, damper, mã lỗi; giá trị Manual áp dụng khi board cho máy nén / quạt chạy. Dùng để quan sát ảnh hưởng của tần số, tải nhiệt, bẩn dàn ngưng tới áp suất, độ quá nhiệt, công suất điện và hệ số lạnh mà không phải chờ tủ thay đổi.
- Ép chạy lạnh / ép xả đá: mục Thao tác → Chế độ test của board.

## Thuật toán board (mô hình giảng dạy)
| Chế độ | Máy nén | Quạt dàn lạnh | Damper | Relay xả đá |
|---|---|---|---|---|
| Kéo nhiệt (t<sub>F</sub> > cài + 8 K) | 4300 vg/ph | 2400 vg/ph | mở | hở |
| Làm lạnh – điều tần | 1500 + 420·(t<sub>F</sub> − t<sub>cài</sub> + 1) (+300 khi ngăn mát cần lạnh), 1300 – 4300 | theo tần số | theo ngăn mát (±0,8 K) | hở |
| Đạt độ | dừng ≥ 6 phút | dừng | theo ngăn mát | hở |
| Xả đá – nung | dừng | dừng | đóng | đóng đến khi D-sensor ≥ +10 °C (tối đa 60 phút) |
| Nhỏ giọt | dừng 6 phút | dừng | đóng | hở |
| Trễ quạt | 3000 vg/ph | chờ dàn < −5 °C (≤ 5 phút) | theo ngăn mát | hở |

- Xả đá sau số giờ chạy máy nén cài đặt (mặc định 8 h).
- Mở cửa ngăn đông: quạt dàn lạnh dừng; mở cửa ngăn mát: đèn LED sáng.
- Mã lỗi, thông số NTC (5 kΩ ở 25 °C, B = 3950 K), ngưỡng là **minh họa**, đối chiếu tài liệu từng hãng.

## Đơn vị áp suất
- Đồng hồ áp suất chỉ **psig** (0 psig = áp suất khí quyển, âm là chân không), kèm psia và nhiệt độ bão hòa.
- Bảng điểm nút, công thức và lgP-h dùng **psia**. 1 bar = 14,5038 psi.

## Chạy
- Mở thẳng `tu_lanh_inverter.html` bằng trình duyệt (KaTeX đã nhúng; Plotly tải từ cdnjs, dự phòng jsDelivr), hoặc
- `pip install -r requirements.txt` rồi `streamlit run app.py` (Plotly nhúng từ gói Python nên chạy được không cần Internet).

## Tính lại số liệu
```bash
cd tools
pip install CoolProp numpy pillow
python gen.py                       # bảng tính chất R600a, R134a → data.json
npm pack katex@0.16.9 && tar xzf katex-0.16.9.tgz   # một lần, để nhúng KaTeX
python build.py                     # ghép template.html + data.json → ../tu_lanh_inverter.html
```
Điểm định mức (`DM_F`), lượng nạp, ηi, λ, hồi nhiệt ở đầu `gen.py`; thông số tủ, board, NTC ở hằng `P`, mã lỗi ở `MA_LOI` trong `template.html`.

## Giả thiết
- Máy nén: ηi = 0,72; λ = 0,92 − 0,045(π − 1); 30 % công nén tỏa qua vỏ; hiệu suất động cơ + IPM 0,76 – 0,86; dung tích xi lanh chọn để Q0 = 95 W ở 2400 vg/ph, t0 = −25 °C, tk = 40 °C.
- Ống mao: m = k·√(2ρΔP)·(1 + 0,04·SC), hiệu chỉnh ở 2400 vg/ph – tần số thấp ống mao cấp thừa, lỏng vào ống mao gần bão hòa; tần số cao cấp thiếu, SH tăng.
- Kết quả 24 h ở 30 °C (R600a, ngăn đông −18 °C, ngăn mát 3 °C): ≈ 0,7 kWh/ngày, thấp hơn tủ mono cùng điều kiện (≈ 0,9 kWh/ngày).
