# AGVC – Mô phỏng mô hình kho lạnh (đường đi môi chất trên bản vẽ)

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

## Mô phỏng theo thời gian
Thanh trên bản vẽ (giống app AC Inverter): **⏸ Tạm dừng / ▶ Chạy tiếp**, **Tốc độ ×1 (thời gian thực) – ×5 – ×10 – ×30 –
×60 – ×180**, **⏩ +10 phút**, **⏩ +1 giờ**, đồng hồ thời gian mô phỏng, **↺ Khởi động lại** (hai buồng về nhiệt độ phòng).
- **Tự động (ĐK1, ĐK2):** ĐK2 đóng/mở SV2 theo buồng mát (+2 °C, vi sai 2 K); ĐK1 đóng/mở SV1 theo buồng đông
  (−18 °C, vi sai 2 K) và xả đá 3 giờ/lần (điện trở EH 150 W hoặc gas nóng SV3; kết thúc khi dàn đạt 8 °C hoặc sau 25 phút,
  nhỏ giọt 2 phút, trễ quạt). Máy nén **chạy liên tục – KVC điều chỉnh năng suất** hoặc **theo thermostat**.
- **Bằng tay:** bật/tắt từng công tắc MN, quạt dàn ngưng, SV1, SV2, SV3, EH, quạt dàn đông, quạt dàn mát.
- Luôn có chống khởi động lặp 3 phút và KP17W (HP ngắt 24,8 bar, tự phục hồi 20,8 bar).
- Điều kiện: nhiệt độ phòng TT12 10–40 °C, tải giả R1 (buồng đông), R2 (buồng mát) 0–200 W; sự cố **S1** quạt dàn ngưng hỏng,
  **S2** cuộn SV1 hỏng (như công tắc tạo sự cố trên mô hình thật).
- Buồng lạnh có nhiệt dung, tổn thất qua vỏ, tải giả, nhiệt quạt; dàn đông bám đá làm giảm năng suất, xả đá làm tan đá.
- **Đồ thị diễn biến** (30 phút – 24 giờ): TT1, TT2, P1, P2 và thời gian máy nén chạy. **Nhật ký vận hành** ghi mọi sự kiện:
  thermostat, máy nén chạy/dừng, KVC mở/đóng, KVR – KVD, xả đá, KP17W, sự cố.

## Trên bản vẽ
- **Nhiệt độ – áp suất tại các điểm đo** (bảng điểm đo BV-03) hiện ngay trên đường ống: P1–P5, TT3–TT12, nhiệt độ ngưng
  tụ; trong hai buồng: TT1, TT2, nhiệt độ sôi t0, áp suất bay hơi, nhiệt độ dàn, lượng đá bám, chế độ (làm lạnh – đạt nhiệt
  độ – xả đá – nhỏ giọt – trễ quạt). Tắt/bật bằng ô **Nhiệt độ – áp suất**.
- **Màu ống theo trạng thái môi chất**: hơi quá nhiệt áp cao (đỏ), đang ngưng tụ (cam), lỏng áp cao (vàng),
  hơi + lỏng sau tiết lưu (xanh nhạt), hơi hạ áp (xanh đậm), gas nóng bypass KVC (hồng sẫm), gas nóng xả đá (tím),
  không có dòng (xám). Vệt chạy trong ống theo chiều dòng, tốc độ theo lưu lượng và tốc độ mô phỏng.
- **Nét ống đúng cỡ**: đậm 1/2" (ống hút chung), vừa 3/8", mảnh 1/4" (nhánh lỏng, KVD, phun lỏng).
- Dàn ngưng 8 hàng ống: số hàng ngập lỏng tăng khi **KVR** đóng bớt (mùa lạnh); bình chứa hiện mức lỏng.
- Van đổi màu: xanh – mở, cam – đang tiết lưu (KVL, KVP, KVR), xám – đóng; cuộn van điện từ đỏ khi có điện.
- Đồng hồ **P1–P5**, bộ điều khiển **ĐK1/ĐK2** (dEF khi xả đá), đồng hồ điện **PM**, lưu lượng kế **FI1/FI2**.
- Rê chuột / chạm vào thiết bị: tên, chức năng, trạng thái hiện thời. Ô **Số hiệu** hiện chú dẫn 1–28 theo BV-01.

## Tình huống nhanh
Khởi động – kéo nhiệt · Vận hành ổn định · Xả đá điện trở ngay · Xả đá gas nóng ngay · Không tải – bypass KVC ·
Mùa lạnh – phòng 10 °C · Dừng máy. Nút **E-STOP** trên bản vẽ dừng toàn bộ.

## Thu phóng
Nút **Toàn bộ / Tầng trên / Tấm giữa / Tầng dưới / ＋ / －**, cuộn chuột để phóng to tại con trỏ, kéo để di chuyển,
nhấp đúp để về toàn bộ. Bật **Kích thước** để xem các kích thước khung theo BV-01.

## Số liệu
Bảng trạng thái xác lập (1386 trạng thái) tính trước bằng chính mô hình của app `AGVC_DieuKhienSuCoKhoLanh` (CoolProp,
R404A) theo van SV1–SV3 × quạt dàn ngưng × nhiệt độ phòng × nhiệt độ hai buồng; trình duyệt nội suy đa tuyến tính theo
thời gian, thêm quán tính áp suất – nhiệt độ. Khi thay đổi mô hình tính hoặc giá trị đặt:
```bash
python tools/gen.py      # tính lại tools/data.json
python tools/build.py    # dựng lại mo_hinh_kho_lanh.html
```
Giá trị đặt: KVP −8 °C (3,60 bar), KVC −32 °C (0,85 bar), KVL −12 °C (3,00 bar), KVR 30 °C (13,3 bar),
KP17W HP 24,8 bar. Áp suất là áp suất dư.
