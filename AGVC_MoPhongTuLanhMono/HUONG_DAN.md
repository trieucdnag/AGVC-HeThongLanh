# AGVC_MoPhongTuLanhMono – Mô phỏng tủ lạnh mono 2 cửa, xả đá tự động bằng timer 4 chân

**Tác giả:** ThS. Lê Vĩnh Triều – Trưởng bộ môn Điện lạnh, Khoa Điện, Trường Cao đẳng nghề An Giang

Tủ lạnh 2 cửa (~ 250 lít) ngăn đông ở trên, ngăn mát ở dưới, **một dàn lạnh** đặt sau ngăn đông. Quạt dàn lạnh thổi gió vào ngăn đông, một phần qua **cửa gió chỉnh tay** xuống ngăn mát. Máy nén piston **tốc độ cố định** (2 cực, 50 Hz), khởi động bằng **rơ le PTC**, bảo vệ bằng **OLP**; dàn ngưng đối lưu tự nhiên, ống sưởi chống đọng sương, phin lọc, **ống mao hàn với ống hút** (hồi nhiệt), bình tích lỏng. Điều khiển bằng **thermostat cơ** và **timer xả đá 4 chân**, sò xả đá, cầu chì nhiệt, điện trở xả đá, sưởi máng nước. Môi chất **R600a**, **R134a**.

## Nội dung
- **Sơ đồ mô phỏng hệ thống lạnh**:
  - màu ống theo trạng thái môi chất, dòng chảy theo lưu lượng;
  - dàn lạnh, dàn ngưng chia vùng theo Δh, lớp tuyết bám dàn, điện trở xả đá nóng đỏ;
  - gió lạnh trong hai ngăn, cửa gió, đèn, cửa mở;
  - đồng hồ áp suất hút – đẩy, mặt timer (vòng cam 8 h làm lạnh + 30 phút xả đá);
  - trạng thái 8 thiết bị, chỉ số chu trình.
- **Sơ đồ mạch điện**: hai thanh nguồn L – N và các nhánh đèn – công tắc cửa ngăn mát, thermostat, timer 4 chân (motor đồng bộ chân 3–2, tiếp điểm 3–4 / 3–1), máy nén C – R – S, OLP, PTC, quạt dàn lạnh – công tắc cửa ngăn đông, sò xả đá – cầu chì nhiệt – điện trở xả đá – sưởi máng.
  - Dây có điện tô đỏ (pha L) hoặc xanh (N), dây không có điện tô xám; nét chạy cho biết nhánh đang có dòng điện.
  - Tiếp điểm đóng / mở theo trạng thái thực.
  - Hiển thị điện áp chân 3, 4, 1 so với N và dòng điện từng nhánh.
- **Bảng đo kiểm** (đồng hồ vạn năng, ampe kìm), **nhật ký sự kiện** (thermostat đóng/ngắt, timer chuyển tiếp điểm, sò hở mạch, PTC, OLP…), **bảng điện trở đo nguội** của từng phần tử.
- **5 tình huống**:
  - hoạt động 24 h: lịch mở cửa, tổng kết kWh/ngày – kWh/năm;
  - tủ mới chạy;
  - tủ đạt độ: thermostat ngắt;
  - tủ đang xả đá;
  - ép xả đá bằng tay: xoay núm timer.
- **6 sự cố**: sò xả đá hở mạch, cầu chì nhiệt đứt, đứt điện trở xả đá, motor timer không quay, thermostat dính tiếp điểm, quạt dàn lạnh hỏng; kèm biểu hiện và cách kiểm tra.
- **Thao tác**:
  - núm thermostat số 1 – 7, núm cửa gió ngăn mát 1 – 4;
  - mở cửa ngăn đông / ngăn mát;
  - xoay timer sang xả đá / về làm lạnh;
  - rút / cắm phích điện: cắm lại khi áp suất chưa cân bằng thì máy nén không khởi động, OLP nhảy.
- **Kết quả tính toán**: đồ thị diễn biến theo thời gian, **lgP-h**, bảng điểm nút, **công thức nhiệt lượng thế số** (KaTeX), cân bằng năng lượng, nhiệt lượng riêng.

## Chân timer 4 chân (kiểu Sankyo TMDE / TMDJ – đối chiếu nhãn thực tế)
| Chân | Nối với | Ghi chú |
|---|---|---|
| 3 | L sau thermostat | chân chung (C) của tiếp điểm và motor timer |
| 2 | N | nguồn N cho motor timer – motor chỉ quay khi thermostat đóng |
| 4 | máy nén (qua OLP), quạt dàn lạnh | tiếp điểm 3–4 đóng khi làm lạnh |
| 1 | sò xả đá → cầu chì nhiệt → điện trở xả đá, sưởi máng | tiếp điểm 3–1 đóng khi xả đá |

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
- Timer: 8 h làm lạnh + 30 phút xả đá (đếm khi thermostat đóng).
- Sò xả đá đóng dưới −5 °C, hở trên +10 °C; cầu chì nhiệt 72 °C.
- Máy nén không khởi động được khi chênh áp > 3,5 bar.
- Giá trị điện trở và ngưỡng chẩn đoán là số liệu tham khảo cho giảng dạy.
