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

## Trên bản vẽ
- **Màu ống theo trạng thái môi chất**: hơi quá nhiệt áp cao (đỏ), đang ngưng tụ (cam), lỏng áp cao (vàng),
  hơi + lỏng sau tiết lưu (xanh nhạt), hơi hạ áp (xanh đậm), gas nóng bypass KVC (hồng sẫm), gas nóng xả đá (tím),
  không có dòng (xám). Vệt chạy trong ống theo chiều dòng, tốc độ theo lưu lượng.
- **Nét ống đúng cỡ**: đậm 1/2" (ống hút chung), vừa 3/8", mảnh 1/4" (nhánh lỏng, KVD, phun lỏng).
- Dàn ngưng 8 hàng ống: số hàng ngập lỏng tăng khi **KVR** đóng bớt (mùa lạnh); bình chứa hiện mức lỏng.
- Van đổi màu: xanh – mở, cam – đang tiết lưu (KVL, KVP, KVR), xám – đóng; cuộn van điện từ đỏ khi có điện.
- Đồng hồ **P1–P5**, bộ điều khiển **ĐK1/ĐK2**, đồng hồ điện **PM**, lưu lượng kế **FI1/FI2** chạy theo số liệu.
- Rê chuột / chạm vào thiết bị: tên, chức năng, trạng thái hiện thời.

## Tình huống vận hành
Làm lạnh 2 buồng · Chỉ buồng đông · Chỉ buồng mát · Không tải – bypass KVC · Kéo nhiệt (khởi động) ·
Xả đá gas nóng (SV3) · Xả đá điện trở · Mùa lạnh – KVR, KVD · Dừng máy.
Có thể bật/tắt từng thiết bị (máy nén, quạt dàn ngưng, SV1, SV2, SV3, điện trở xả đá, quạt dàn lạnh), chọn nhiệt độ
phòng 10–40 °C và trạng thái buồng (đạt nhiệt độ / đang kéo nhiệt). Tắt quạt dàn ngưng khi tải lớn → KP17W ngắt
áp suất cao.

## Thu phóng
Nút **Toàn bộ / Tầng trên / Tấm giữa / Tầng dưới / ＋ / －**, cuộn chuột để phóng to tại con trỏ, kéo để di chuyển,
nhấp đúp để về toàn bộ. Bật **Kích thước** để xem các kích thước khung theo BV-01.

## Số liệu
Trạng thái xác lập tính trước bằng chính mô hình của app `AGVC_DieuKhienSuCoKhoLanh` (CoolProp, R404A) cho mọi tổ hợp
van – quạt – nhiệt độ phòng. Khi thay đổi mô hình tính hoặc giá trị đặt:
```bash
python tools/gen.py      # tính lại tools/data.json
python tools/build.py    # dựng lại mo_hinh_kho_lanh.html
```
Giá trị đặt: KVP −8 °C (3,60 bar), KVC −32 °C (0,85 bar), KVL −12 °C (3,00 bar), KVR 30 °C (13,3 bar),
KP17W HP 24,8 bar. Áp suất là áp suất dư.
