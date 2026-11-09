# Mô phỏng mô hình kho lạnh (AGVC)

**Trường Cao đẳng nghề An Giang – Khoa Điện – Bộ môn Điện lạnh** · Tác giả: **ThS. Lê Vĩnh Triều**

Biểu diễn đường đi của môi chất R404A **trực tiếp trên bản vẽ mặt đứng** (BV-01) của «Mô hình điều khiển và giả lập
sự cố hệ thống kho lạnh»: khung 2420 × 780 × 1900 mm vẽ đúng tỉ lệ, thiết bị – van – đường ống đặt đúng vị trí lắp,
số hiệu 1–28 trùng bảng thống kê BV-03.

## Chạy
```bash
pip install -r requirements.txt
streamlit run app.py --server.port 8516
```
Hoặc mở thẳng `mo_hinh_kho_lanh.html` bằng trình duyệt (không cần Python, không cần Internet).

## Bố cục trang
1. **Bản vẽ mặt đứng** (trái) + **bảng điều khiển** (phải): chế độ, công tắc, thiết bị đang chọn, số liệu, đường đi môi chất,
   nhật ký vận hành.
2. **Đồ thị lgP-h** chu trình đang chạy (dưới bản vẽ) và **đồ thị diễn biến theo thời gian** (bên cạnh).
3. **Sơ đồ mạch điện**: thẻ *Mạch động lực* và *Mạch điều khiển*, mô phỏng cùng thời điểm với hệ thống lạnh.

## Mô phỏng theo thời gian
Thanh trên bản vẽ (giống app AC Inverter): **⏸ Tạm dừng / ▶ Chạy tiếp**, **Tốc độ ×1 (thời gian thực) – ×5 – ×10 – ×30 –
×60 – ×180**, **⏩ +10 phút**, **⏩ +1 giờ**, đồng hồ thời gian mô phỏng, **↺ Khởi động lại** (hai buồng ở nhiệt độ phòng
30 °C, kéo nhiệt từ đầu).
- **AUTO (ĐK1, ĐK2):** ĐK2 đóng/mở SV2 theo buồng mát (mặc định +2 °C, vi sai 2 K); ĐK1 đóng/mở SV1 theo buồng đông
  (mặc định −18 °C) và xả đá theo điều kiện cài đặt (mặc định 3 giờ/lần bằng điện trở EH 150 W, kết thúc khi dàn đạt 8 °C
  hoặc sau 25 phút, nhỏ giọt 2 phút, trễ quạt). Máy nén **chạy liên tục – KVC điều chỉnh năng suất** hoặc **theo thermostat**.
- **MAN:** công tắc SA1–SA8 (MN, QN, SV1, SV2, SV3, EH, QĐ, QM).
- Luôn có rơ-le thời gian TD chống khởi động lặp 3 phút và KP17W (HP ngắt 24,8 bar, tự phục hồi 20,8 bar).
- Buồng lạnh có nhiệt dung, tổn thất qua vỏ, tải giả, nhiệt quạt; dàn đông bám đá làm giảm năng suất, xả đá làm tan đá.
- **Nhiệt độ cài đặt:** ĐK1 buồng đông (−25…−10 °C), ĐK2 buồng mát (−4…+10 °C), vi sai 1–4 K – chỉnh ở bảng bên phải;
  biển tên «BUỒNG ĐÔNG …», «BUỒNG MÁT …» trên bản vẽ đổi theo nhiệt độ cài đặt.
- **Điều kiện xả đá (ĐK1):** phương pháp (điện trở EH / gas nóng SV3), chu kỳ (tắt, 2, 3, 4, 6, 8 giờ), nhiệt độ dàn kết
  thúc xả đá, thời gian xả đá tối đa, thời gian nhỏ giọt, nhiệt độ dàn cho quạt chạy lại, trễ quạt tối đa; nút
  **Xả đá ngay (ĐK1)**.

## Điều khiển trên bản vẽ (bấm trực tiếp)
- **Biển tên tủ điện** (bấm vào): chuyển giữa **mặt ngoài** (đèn, nút, công tắc) và **bên trong tủ** – aptomat QF0–QF6,
  cầu chì F, rơ-le bảo vệ pha RPP, contactor KM1–KM3 (ô «I» xanh khi cuộn dây có điện), rơ-le nhiệt OL1, dimmer/SSR DM1–DM2,
  rơ-le AX, KS (đèn LED khi có điện), rơ-le thời gian TD (đếm ngược), nguồn 24 V, máy tính nhúng, bộ phát Wi-Fi, hàng kẹp X1.
- **Mặt tủ điện:** đèn nguồn R–S–T, CHẠY, SỰ CỐ (nhấp nháy), CHỜ 3' (TD đang đếm), MN, QN, L.ĐÔNG, L.MÁT, XẢ ĐÁ; nút
  **START** (đóng rơ-le KS tự giữ), **STOP**, **RESET** (tắt còi); công tắc **COS AUTO/MAN**; công tắc **SA1–SA8** (khi MAN).
- **Tấm thiết bị phía trên:** nút **E-STOP** – nhấn: AX nhả, dừng toàn bộ, nút hiện «ĐANG NHẤN»; nhấn lần nữa: nhả,
  hệ thống tự chạy lại như trước khi nhấn (máy nén chờ rơ-le thời gian 3 phút). Công tắc có khóa tạo sự cố **S1** quạt dàn
  ngưng hỏng, **S2** cuộn SV1 hỏng, **S3** quạt dàn đông hỏng; núm **R1/R2** tải giả 0–200 W (mỗi lần bấm +50 W); núm
  **CHẾ ĐỘ** (song song với COS).

## Đồ thị
- **lgP-h** (áp suất tuyệt đối, thang log): vòm bão hòa R404A; nén 1→2, ngưng tụ 2→3; nhánh đông 3→4đ→5đ→6đ (qua HX1,
  CV), nhánh mát 3→4m→5m→6m (qua HX2, KVP); hòa trộn – KVL – điểm hút 1; đường bypass KVC, phun lỏng, gas nóng xả đá;
  tk, t0, t2, q0 từng nhánh, công nén riêng.
- **Diễn biến** (30 phút – 24 giờ): TT1, TT2 (vùng tím: xả đá), P1, P2, P5 và vạch máy nén chạy.

## Sơ đồ mạch điện
- **Mạch động lực** 3P+N 380/220 V: QF0, rơ-le bảo vệ pha RPP; KM1 – OL1 – máy nén 3~; KM2 – quạt dàn ngưng; KM3 – điện
  trở xả đá; dimmer/SSR – tải giả R1, R2; cầu chì F – mạch điều khiển; nguồn 24 V DC. Đo U, I R/S/T/N, P, cos φ.
- **Mạch điều khiển** 220 V, bậc thang đứng giữa thanh 1 – 0 (kiểu JIS): AX (EMS, RPP, OL1), KS (START/STOP tự giữ),
  KM1 (K-MN/SA1, TD, HP, LP), TD, KM2 (S1), SV1 (ĐK1·L/SA3, S2), SV2, SV3, KM3, QĐ (S3), QM, đèn H0–H8, còi BZ.
- Dây có điện áp tô màu theo pha (đỏ R, vàng S, xanh dương T, xanh lá N), xám = không có điện; vạch chạy = có dòng điện;
  tiếp điểm và contactor vẽ theo trạng thái thực. Rê chuột vào ký hiệu để xem tên.

## Trên bản vẽ
- **Nhiệt độ – áp suất tại các điểm đo** (bảng điểm đo BV-03) hiện ngay trên đường ống: P1–P5, TT3–TT12, nhiệt độ ngưng
  tụ; trong hai buồng: TT1, TT2, nhiệt độ sôi t0, áp suất bay hơi, nhiệt độ dàn, lượng đá bám, chế độ.
- **Màu ống theo trạng thái môi chất**: hơi quá nhiệt áp cao (đỏ), đang ngưng tụ (cam), lỏng áp cao (vàng),
  hơi + lỏng sau tiết lưu (xanh nhạt), hơi hạ áp (xanh đậm), gas nóng bypass KVC (hồng sẫm), gas nóng xả đá (tím),
  không có dòng (xám). Vệt chạy trong ống theo chiều dòng, tốc độ theo lưu lượng và tốc độ mô phỏng.
- **Nét ống đúng cỡ**: đậm 1/2" (ống hút chung), vừa 3/8", mảnh 1/4" (nhánh lỏng, KVD, phun lỏng).
- Dàn ngưng 8 hàng ống: số hàng ngập lỏng tăng khi **KVR** đóng bớt; bình chứa hiện mức lỏng.
- Van đổi màu: xanh – mở, cam – đang tiết lưu (KVL, KVP, KVR), xám – đóng; cuộn van điện từ đỏ khi có điện.
- Rê chuột / chạm vào thiết bị: tên, chức năng, trạng thái hiện thời. Ô **Số hiệu** hiện chú dẫn 1–28 theo BV-01.

## Thu phóng
Nút **Toàn bộ / Tầng trên / Tấm giữa / Tầng dưới / ＋ / －**, cuộn chuột để phóng to tại con trỏ, kéo để di chuyển,
nhấp đúp để về toàn bộ. Bật **Kích thước** để xem các kích thước khung theo BV-01.

Nút **🔓 Thu phóng: BẬT / 🔒 Thu phóng: TẮT** (cạnh ＋ －): tắt để con lăn chuột và thao tác vuốt trên bản vẽ cuộn cả trang
(dễ kéo xuống đồ thị, mạch điện trên máy tính bảng); nút ＋ － và các nút khung nhìn vẫn dùng được. Trình duyệt nhớ lựa chọn.

## Số liệu
Bảng trạng thái xác lập (1386 trạng thái) tính trước bằng chính mô hình của app `AGVC_DieuKhienSuCoKhoLanh` (CoolProp,
R404A) theo van SV1–SV3 × quạt dàn ngưng × nhiệt độ phòng × nhiệt độ hai buồng, kèm entanpi các điểm nút cho đồ thị lgP-h; trình duyệt nội suy đa tuyến tính theo
thời gian, thêm quán tính áp suất – nhiệt độ. Khi thay đổi mô hình tính hoặc giá trị đặt:
```bash
python tools/gen.py      # tính lại tools/data.json
python tools/build.py    # dựng lại mo_hinh_kho_lanh.html
```
Giá trị đặt: KVP −8 °C (3,60 bar), KVC −32 °C (0,85 bar), KVL −12 °C (3,00 bar), KVR 30 °C (13,3 bar),
KP17W HP 24,8 bar. Áp suất là áp suất dư.
