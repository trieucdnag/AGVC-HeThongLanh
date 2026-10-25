# PHẦN MỀM AGVC – ĐỒ THỊ lgP-h HỆ THỐNG LẠNH GHÉP TẦNG (CASCADE)
Hai vòng tuần hoàn độc lập, hai môi chất, nối qua thiết bị ngưng tụ – bay hơi. Mặc định R23 / R404A, t0 = −80 °C.
Chạy trên **Windows** và **macOS**: `http://localhost:8504`
(chạy song song được với AGVC_Motcap – 8501, AGVC_KhoLanh – 8502, AGVC_HaiCap – 8503).

## 1. Cài đặt và chạy
- **Windows:** `1_CaiDat.bat` (một lần) → `2_ChayPhanMem.bat`; webapp cho lớp: `3_ChayWebappLAN.bat`; đóng gói .exe: `5_DongGoiEXE.bat`.
- **macOS:** Terminal → `cd` vào thư mục → `xattr -dr com.apple.quarantine .` → `bash macos/1_CaiDat_mac.command`; sau đó nhấp đúp `macos/2_ChayPhanMem_mac.command`.

## 2. Nguyên lý (xem `docs/images/sodo_gheptang.png`)
| Tầng | Quá trình | Thiết bị |
|---|---|---|
| Thấp | 1 → 2 | Máy nén tầng thấp |
| Thấp | 2 → 3 | Ngưng tụ trong TB ngưng tụ – bay hơi (thải nhiệt cho tầng cao) |
| Thấp | 3 → 4 | Van tiết lưu tầng thấp |
| Thấp | 4 → 1 | Dàn bay hơi – buồng lạnh nhiệt độ rất thấp |
| Cao | 5 → 6 | Máy nén tầng cao |
| Cao | 6 → 7 | Dàn ngưng tụ – thải nhiệt ra môi trường |
| Cao | 7 → 8 | Van tiết lưu tầng cao |
| Cao | 8 → 5 | Bay hơi trong TB ngưng tụ – bay hơi (nhận nhiệt của tầng thấp) |

- Điều kiện ghép tầng: **tk tầng thấp = t0 tầng cao + Δt**, Δt ≈ 3 ÷ 5 K.
- **Bình giãn nở** tầng thấp: giới hạn áp suất khi dừng máy (môi chất tầng thấp lúc đó ở trên nhiệt độ tới hạn).

## 3. Công thức
| Đại lượng | Công thức |
|---|---|
| Năng suất lạnh riêng | q0 = h1 − h4 |
| Lưu lượng tầng thấp | GT = Q0 / q0 |
| Công nén tầng thấp | NT = GT·(h2 − h1) |
| Nhiệt tải TB ngưng tụ – bay hơi | Qcas = GT·(h2 − h3) |
| Lưu lượng tầng cao | GC = Qcas / (h5 − h8) |
| Công nén tầng cao | NC = GC·(h6 − h5) |
| Nhiệt thải dàn ngưng | Qk = GC·(h6 − h7) |
| Hệ số lạnh | ε = Q0/(NT + NC); εT = Q0/NT; εC = Qcas/NC |
| Kiểm tra cân bằng | Qk = Q0 + NT + NC |

## 4. Chế độ nhập tay
Nhập theo **nhiệt độ bão hòa** t0, tk của từng tầng, độ quá nhiệt, độ quá lạnh và **hiệu suất chỉ thị ηi** (dùng tính nhiệt độ đầu đẩy).
Đổi môi chất không cần đổi áp suất – phần mềm tự quy đổi. Phạm vi nhiệt độ hợp lệ:

| Môi chất tầng thấp | t0 tối thiểu | tk tối đa (< tới hạn) |
|---|---|---|
| R23 | −155 °C | 26 °C |
| R744 (CO2) | −56,6 °C (điểm ba) | 31 °C |
| R170 (etan) | −182 °C | 32 °C |
| R1150 (etylen) | −169 °C | 9 °C |

Môi chất tầng cao: R404A, R507A, R134a, R290, R717, R1270.

## 5. Dữ liệu MQTT
Topic mặc định `AGVC/HTLGT/data`, áp suất **bar tuyệt đối**:
```json
{"P_bayhoi_thap": 1.14, "P_ngung_thap": 10.1, "T_hut_thap": -70, "T_day_thap": 55, "T_long_thap": -33,
 "P_bayhoi_cao": 1.64, "P_ngung_cao": 18.3, "T_hut_cao": -27, "T_day_cao": 75, "T_long_cao": 36}
```
Khóa nào không gửi thì lấy theo giá trị nhập tay; thiếu nhiệt độ đầu đẩy thì tính theo ηi.

## 6. Cảnh báo tự động
- tk tầng thấp ≤ t0 tầng cao: **lỗi** – tầng cao không nhận được nhiệt của tầng thấp.
- Δt ghép tầng < 2 K (thiết bị quá lớn) hoặc > 10 K (tổn thất lớn, bám bẩn, thiếu gas tầng cao).
- Vượt nhiệt độ tới hạn / dưới giới hạn của môi chất; không quá nhiệt; không quá lạnh; T đẩy thấp hơn nén đoạn nhiệt.

## Nguồn dữ liệu (chung cho cả 4 phần mềm AGVC)
Thanh bên trái → **Nguồn dữ liệu**: `Nhập tay` hoặc `MQTT – HiveMQ`. Chế độ mở mặc định đặt trong `config.json`:
```json
"che_do_mac_dinh": "Nhập tay"      // hoặc "MQTT"
```
Ở chế độ MQTT, thông số nào cảm biến chưa gửi sẽ lấy theo giá trị nhập tay.
