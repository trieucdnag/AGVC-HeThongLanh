# AGVC_MoPhongTuLanhSBS – Mô phỏng tủ lạnh Side-by-Side Inverter

**Tác giả:** ThS. Lê Vĩnh Triều – Trưởng bộ môn Điện lạnh, Khoa Điện, Trường Cao đẳng nghề An Giang

Tủ lạnh Side-by-Side (~ 600 lít) hai dàn lạnh, máy nén piston **biến tần BLDC**, dàn ngưng quạt gió dưới đáy tủ, ống sưởi chống đọng sương ở khung tủ, trao đổi nhiệt hồi nhiệt ống lỏng – ống hút và **một van tiết lưu điện tử (EEV) động cơ bước 3 ngả: 1 đầu vào lỏng – 2 đầu ra**, một đầu cấp dàn lạnh ngăn đông (F), một đầu cấp dàn lạnh ngăn mát (R). Van một chiều trên ống hút dàn ngăn đông. Môi chất chọn **R600a, R134a, R290**.

## Nội dung
- **❄️ Sơ đồ hệ thống lạnh / ⚡ Sơ đồ mạch điện**: hai nút chuyển trong cùng khung mô phỏng (như mô phỏng máy điều hòa) – cùng một mô phỏng, chuyển qua lại bất cứ lúc nào; bảng đo kiểm và nhật ký sự kiện ngay bên dưới.
- **Sơ đồ mô phỏng hoạt động**: màu ống theo trạng thái môi chất, dòng chảy theo lưu lượng, dàn lạnh và dàn ngưng chia vùng theo Δh (sôi – quá nhiệt; làm mát hơi – ngưng tụ – quá lạnh), quạt và máy nén quay theo tốc độ, lớp tuyết bám dàn, điện trở xả đá, cửa mở, gió lạnh trong hai ngăn; thiết bị điện đặt đúng vị trí (board chính trong khoang máy, công tắc cửa và đèn LED hai ngăn, cầu chì nhiệt cạnh điện trở xả đá, sưởi ống xả nước, khay nước xả trên ống đẩy, cảm biến F, R, F-DEF, R-DEF, A); đồng hồ áp suất hút – đẩy (psig); van EEV phóng to (đĩa van, cửa F/R, số bước); bo mạch điều khiển (trạng thái 8 thiết bị), chỉ số chu trình, cảnh báo.
- **Màn hình cửa tủ** (nhiệt độ hai ngăn, mã lỗi, Power Freeze, Power Cool, xả đá, cửa mở), đồng hồ thời gian mô phỏng.
- **Tình huống vận hành**: thanh công cụ **⏸ Tạm dừng / ▶ Chạy**, **tốc độ** (×1 – ×1800, mặc định ×10), **⏩ +10 phút**, **⏩ +1 giờ**, đồng hồ mô phỏng, **↺ Khởi động lại** (tủ mới cắm điện: ngăn đông, ngăn mát, hai dàn lạnh bằng nhiệt độ môi trường).
  - Mở phần mềm: tủ bắt đầu từ nhiệt độ môi trường, tốc độ ×10; nhiệt độ hai ngăn tự diễn biến theo tải nhiệt (nhiệt độ phòng, thực phẩm, lịch mở cửa 24 h, xả đá tự động).
  - Chạy đủ 24 h thì hiện tổng kết điện năng kWh/ngày – kWh/năm (mô phỏng vẫn chạy tiếp); đổi môi chất cũng khởi động lại tủ.
- **Điều khiển tự động**: lạnh luân phiên F/R, kéo nhiệt mở cả hai cửa van, chuyển ngả F → R có thu hồi môi chất ra khỏi dàn đông, thu hồi gas trước khi dừng và trước khi xả đá, xả đá theo giờ chạy máy nén (thu hồi gas → nung đến F-DEF ≥ +10 °C → nhỏ giọt → chạy lại, quạt dàn đông trễ), xả đá tự nhiên dàn ngăn mát bằng quạt, PI độ quá nhiệt cho van EEV, số vòng máy nén theo độ lệch nhiệt độ, thời gian dừng tối thiểu 5 phút.
- **Điều khiển bằng tay**: đặt vị trí van 0 – 500 bước, số vòng máy nén, quạt, điện trở để thấy hiện tượng ngập lỏng, hút chân không, quá nhiệt lớn, nhiệt độ đầu đẩy cao.
- **Đồ thị diễn biến** nhiệt độ hai ngăn, t0, nhiệt độ dàn F, số vòng máy nén, vị trí van, công suất điện theo giờ.
- **Đồ thị lgP-h** chu trình hiện tại (có hồi nhiệt 1a–1, 3–3a) và chu trình gần nhất của chế độ lạnh ngăn đông / ngăn mát để so sánh; **bảng điểm nút**; **công thức nhiệt lượng thế số** (KaTeX) và kiểm tra cân bằng Q0 + N = Qk; biểu đồ cân bằng năng lượng, nhiệt lượng riêng.
- **So sánh ba môi chất** tính chính xác bằng CoolProp: P0, Pk, π, q0, qv, ε, t2, dung tích xi lanh, lưu lượng, lượng nạp, nhóm an toàn, GWP.
- **Nguyên lý điều khiển**: bản đồ vị trí van EEV, bảng trạng thái thiết bị theo từng chế độ (dòng đang chạy được tô đậm).
- **Sơ đồ mạch điện board mạch chính** (sơ đồ khối): phích cắm → cầu chì F1, varistor → relay RY1 → cầu chì nhiệt → điện trở xả đá 220 W // sưởi máng 12 W; cầu chỉnh lưu → tụ lọc 310 V DC → IPM → máy nén BLDC 3 pha (tần số, điện áp, dòng pha); nguồn xung +12 V / +5 V → MCU; 5 cảm biến NTC (R, F, F-DEF, R-DEF, A) qua điện trở kéo lên 10 kΩ (điện áp, điện trở chân ADC hiển thị trực tiếp); công tắc cửa; ngõ ra: driver van EEV (motor bước 4 pha), 3 quạt DC (PWM, FG), đèn LED hai ngăn. Dây sáng khi có điện, chấm chạy khi có dòng, nét đứt là tín hiệu điều khiển.
- **Bảng đo kiểm trên board** (đồng hồ vạn năng, ampe kìm), **nhật ký sự kiện** của board, **bảng NTC** (R, U theo t), **bảng mã lỗi** E1 – E8.
- **12 sự cố** kèm biểu hiện và cách kiểm tra: cảm biến ngăn mát hở (E1 – lạnh ngăn mát theo giờ), cảm biến ngăn đông chập (E2 – chạy dự phòng), cảm biến dàn đông hở (E3 – xả đá theo thời gian), điện trở xả đá đứt (E4), quạt dàn đông / dàn mát / dàn ngưng hỏng (E5 / E6 / E7), van EEV kẹt (motor bước mất xung), van một chiều kẹt mở, máy nén – IPM không khởi động (E8), thiếu gas, xì hết gas.

## Bản đồ vị trí van EEV (giả định cho giảng dạy)
| Bước | Trạng thái |
|---|---|
| 0 – 20 | Đóng cả hai cửa (dừng máy, thu hồi gas, xả đá) |
| 21 – 200 | Cửa F mở dần – cấp lỏng dàn ngăn đông |
| 201 – 220 | Đóng – chuyển ngả F → R |
| 221 – 400 | Cửa R mở dần – cấp lỏng dàn ngăn mát |
| 401 – 500 | Mở cả hai cửa – kéo nhiệt |

## Chạy
- Mở thẳng `tu_lanh_sbs.html` bằng trình duyệt (KaTeX đã nhúng; Plotly tải từ cdnjs, dự phòng jsDelivr), hoặc
- `pip install -r requirements.txt` rồi `streamlit run app.py` (Plotly nhúng từ gói Python nên chạy được không cần Internet).

## Tính lại số liệu
```bash
cd tools
pip install CoolProp numpy pillow
python gen.py                       # bảng tính chất 3 môi chất → data.json
npm pack katex@0.16.9 && tar xzf katex-0.16.9.tgz   # một lần, để nhúng KaTeX
python build.py                     # ghép template.html + data.json → ../tu_lanh_sbs.html
```
Điểm định mức (`DM_F`, `DM_R`), lượng nạp, ηi, λ, hiệu quả hồi nhiệt ở đầu `gen.py`; thông số tủ (UA vách, UA dàn, nhiệt dung, điện trở xả đá, ngưỡng điều khiển) ở hằng `P` trong `template.html`.

## Giả thiết
ηi = 0,72; λ = 0,92 − 0,045(π − 1); hiệu quả hồi nhiệt 0,55; dung tích xi lanh chọn để chế độ lạnh ngăn đông (t0 = −27 °C, tk = 40 °C, 3000 vg/ph) đạt Q0 = 135 W cho mọi môi chất; SC 4 K (ngăn đông), 3 K (ngăn mát), 1,5 K (mở cả hai cửa); mô hình tựa ổn định, bỏ qua tổn thất áp suất đường ống. Ngưỡng chẩn đoán là giá trị điển hình dùng cho giảng dạy.

## Đơn vị áp suất
- Đồng hồ áp suất hút – đẩy chỉ **psig** (áp suất dư như đồng hồ nạp gas; 0 psig = áp suất khí quyển, giá trị âm là chân không), kèm psia và nhiệt độ bão hòa.
- Bảng điểm nút, công thức thế số và đồ thị lgP-h dùng **psia**; tỷ số nén tính bằng áp suất tuyệt đối. 1 bar = 14,5038 psi.
- Mã lỗi E1 – E8, thông số NTC (5 kΩ ở 25 °C, B = 3950 K) và các ngưỡng chẩn đoán là **minh họa cho giảng dạy**, đối chiếu tài liệu sửa chữa của từng hãng.
