# PHẦN MỀM AGVC – ĐỒ THỊ lgP-h HỆ THỐNG LẠNH HAI CẤP NÉN
Bình trung gian có ống xoắn, làm mát trung gian hoàn toàn. Môi chất mặc định R717 (NH3).
Chạy trên **Windows** và **macOS**: `http://localhost:8503`
(chạy song song được với AGVC_Motcap – cổng 8501 và AGVC_KhoLanh – cổng 8502).

## Sơ đồ mô phỏng hoạt động (phiên bản 1.2)
Mục **🧭 Sơ đồ mô phỏng hoạt động** thay cho hình sơ đồ nguyên lý tĩnh. Sơ đồ được vẽ lại mỗi khi thay đổi thông số
nhập tay và mỗi lần làm mới dữ liệu MQTT (chu kỳ «Làm mới (s)»):
- **Màu đường ống** theo trạng thái môi chất tại điểm nút: hơi cao áp, đang ngưng tụ, lỏng, hơi ẩm (đang sôi), hơi hút, hơi trung áp.
  Khi quá nhiệt hơi hút ≈ 0, ống hút chuyển màu hơi ẩm và nhấp nháy, máy nén có vòng cảnh báo (lỏng về máy nén).
- **Vạch trắng chạy** theo chiều dòng môi chất, tốc độ theo lưu lượng thể tích: đường hơi hút chạy nhanh, đường lỏng chạy chậm.
- **Dàn trao đổi nhiệt chia vùng** theo tỉ lệ độ biến đổi entanpi (làm mát hơi – ngưng tụ – quá lạnh; sôi – quá nhiệt);
  vạch đứt là các điểm bão hòa (4', 5', 1').
- **Đồng hồ áp suất** kèm nhiệt độ bão hòa, **bảng chỉ số vận hành**, **đèn trạng thái** và cảnh báo ngắn.
- **Thẻ cảm biến** đặt đúng vị trí lắp: ● xanh = giá trị đang nhận từ MQTT, ○ xám = giá trị nhập tay. Rê chuột vào thẻ để xem
  tên khóa JSON; rê chuột vào điểm nút để xem t, P, h. Góc trên bên phải ghi nguồn dữ liệu và thời điểm nhận gói tin cuối.
- Hai máy nén, dàn ngưng, **bình trung gian có mức lỏng và bọt hơi sục** từ ống đẩy máy nén hạ áp, ống xoắn ngập lỏng 5 → 7, van tiết lưu phụ và chính; ba đồng hồ P0 – Ptg – Pk; cảnh báo khi Ptg lệch tối ưu > 25 %, ống xoắn không quá lạnh lỏng.

Phần **📖 Nguyên lý làm việc** (mở rộng ngay dưới sơ đồ) giữ nội dung giải thích các quá trình.
Thanh bên → **Nền sơ đồ mô phỏng**: ⬜ Trắng (mặc định khi mở app) hoặc ⬛ Đen (phù hợp máy chiếu phòng tối).

## 1. Cài đặt và chạy
Giống hai phần mềm trước:
- **Windows:** `1_CaiDat.bat` (một lần) → `2_ChayPhanMem.bat`; webapp cho lớp: `3_ChayWebappLAN.bat`; đóng gói .exe: `5_DongGoiEXE.bat`.
- **macOS:** Terminal → `cd` vào thư mục → `xattr -dr com.apple.quarantine .` → `bash macos/1_CaiDat_mac.command`; sau đó nhấp đúp `macos/2_ChayPhanMem_mac.command`.

Mặc định mở ở chế độ **Nhập tay** (dùng ngay cho giảng dạy, bài tập). Chọn **MQTT thời gian thực** khi có mô hình.

## 2. Nguyên lý hệ thống
| Quá trình | Thiết bị | Mô tả |
|---|---|---|
| 1 → 2 | Máy nén hạ áp | Nén hơi từ P0 lên Ptg |
| 2 → 3 | Bình trung gian | Hơi quá nhiệt sục vào lỏng, làm mát đến hơi bão hòa khô 3 |
| 3 → 4 | Máy nén cao áp | Nén hơi từ Ptg lên Pk |
| 4 → 5 | Dàn ngưng | Làm mát, ngưng tụ, quá lạnh |
| 5 → 6 | Van tiết lưu phụ | Một phần lỏng (G2 = G3 − G1) tiết lưu vào bình trung gian |
| 6 → 3 | Bình trung gian | Lỏng bay hơi, thu nhiệt của hơi 2 và lỏng trong ống xoắn |
| 5 → 7 | Ống xoắn | Lỏng chính (G1) quá lạnh đến t7 ≈ ttg + 3 ÷ 5 K, vẫn ở áp suất Pk |
| 7 → 8 | Van tiết lưu chính | Tiết lưu từ Pk xuống P0 |
| 8 → 1 | Dàn bay hơi | Bay hơi, thu nhiệt buồng lạnh |

## 3. Công thức tính
| Đại lượng | Công thức |
|---|---|
| Năng suất lạnh riêng | q0 = h1 − h8 |
| Lưu lượng hạ áp | G1 = Q0 / q0 |
| Lưu lượng cao áp (cân bằng nhiệt bình TG) | G3 = G1·(h2 − h7)/(h3 − h6) |
| Lưu lượng qua TL phụ | G2 = G3 − G1 |
| Công nén | N1 = G1·(h2 − h1); N2 = G3·(h4 − h3) |
| Nhiệt thải dàn ngưng | Qk = G3·(h4 − h5) |
| Hệ số lạnh | ε = Q0/(N1 + N2) |
| Áp suất trung gian tối ưu | Ptg = √(P0·Pk) |
| Kiểm tra cân bằng | Qk = Q0 + N1 + N2 |

## 4. Dữ liệu MQTT
Topic mặc định `AGVC/HTL2C/data`, áp suất **bar tuyệt đối**:
```json
{"P_bayhoi": 0.72, "P_trunggian": 3.34, "P_ngungtu": 15.5, "T_hut_ha": -35, "T_day_ha": 80,
 "T_day_cao": 120, "T_long_ngung": 36, "T_long_xoan": -2.5}
```
| Khóa | Vị trí đo | Điểm |
|---|---|---|
| `P_bayhoi` | Đầu hút máy nén hạ áp | P0 |
| `P_trunggian` | Bình trung gian (không gửi → tự tính √(P0·Pk) nếu đánh dấu ô Ptg tối ưu) | Ptg |
| `P_ngungtu` | Đầu đẩy máy nén cao áp / dàn ngưng | Pk |
| `T_hut_ha` | Đầu hút máy nén hạ áp | 1 |
| `T_day_ha` | Đầu đẩy máy nén hạ áp | 2 |
| `T_day_cao` | Đầu đẩy máy nén cao áp | 4 |
| `T_long_ngung` | Lỏng ra dàn ngưng | 5 |
| `T_long_xoan` | Lỏng ra ống xoắn (trước TL chính) – không gửi → dùng ttg + Δt | 7 |

Điểm 3 lấy là **hơi bão hòa khô ở Ptg** theo nguyên lý làm mát trung gian hoàn toàn.

## 5. Cảnh báo tự động
- T1 ≤ t0: không có quá nhiệt, nguy cơ ngập lỏng máy nén hạ áp.
- T2 < T2s hoặc T4 < T4s: nghi lỗi cảm biến đầu đẩy.
- T5 ≥ tk: không có quá lạnh ở dàn ngưng.
- T7 ≤ ttg: vô lý về nhiệt động (kiểm tra cảm biến).
- T7 ≥ T5: ống xoắn không làm quá lạnh → kiểm tra mức lỏng bình trung gian / van tiết lưu phụ.
- Thứ tự áp suất sai (P0 < Ptg < Pk): báo lỗi.

## 6. Lưu ý
- Q0 (kW) nhập ở thanh bên quyết định G1, G3, N, Qk.
- Lịch sử lưu trong bộ nhớ (tối đa 3.600 bản ghi), bấm **Tải CSV** trước khi tắt.
- Chỉ chạy `gia_lap_esp32.py` khi mô hình thật không gửi lên cùng topic.

## Nguồn dữ liệu (chung cho cả 4 phần mềm AGVC)
Thanh bên trái → **Nguồn dữ liệu**: `Nhập tay` hoặc `MQTT – HiveMQ`. Chế độ mở mặc định đặt trong `config.json`:
```json
"che_do_mac_dinh": "Nhập tay"      // hoặc "MQTT"
```
Ở chế độ MQTT, thông số nào cảm biến chưa gửi sẽ lấy theo giá trị nhập tay.
