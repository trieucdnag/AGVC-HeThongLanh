# AGVC_MoPhongVRFToshiba – Mô phỏng hệ thống VRF Toshiba Super MMS (R410A)

**Tác giả:** ThS. Lê Vĩnh Triều – Trưởng bộ môn Điện lạnh, Khoa Điện, Trường Cao đẳng nghề An Giang

![](../docs/images/sodo_mophong_vrf_toshiba.png)

Mô phỏng theo thời gian hệ thống điều hòa không khí VRF **Toshiba Super Modular Multi System (S-MMS)** môi chất **R410A**, gồm ba phần: **hệ thống lạnh**, **hệ thống điện** và **hệ thống điều khiển**, cùng phần **cấu hình – thiết kế** lấy số liệu theo *Design Manual Toshiba Super MMS R410A* (model, công suất, số dàn lạnh tối đa, mã công suất, giới hạn đường ống, nạp gas bổ sung, dây nguồn – cầu chì, dây tín hiệu). Mô phỏng chạy ngay trong trình duyệt (×1, ×10, ×30, ×60), mở ra ở trạng thái đang kéo nhiệt các phòng; cấu hình mặc định theo *Schematic diagram* của tài liệu: dàn nóng MMY-AP2801HT8 (10 + 10 + 8 HP) trên mái, 12 dàn lạnh ở tầng 1 – 4 (có dàn lạnh nối ống gió ở tầng 3).

Đặc tính nhiệt động (áp suất bão hòa R410A gần đúng, COP, độ quá nhiệt, nhiệt độ đẩy), ký hiệu cảm biến và mã lỗi là mô hình gần đúng / tham khảo phục vụ giảng dạy – đối chiếu tài liệu service khi sửa chữa thực tế.

## Chạy trên máy

```bash
cd AGVC_MoPhongVRFToshiba
python -m venv .venv
# Windows: .venv\Scripts\activate      macOS: source .venv/bin/activate
pip install -r requirements.txt
python -m streamlit run app.py
```

Cũng có thể mở thẳng `mophong_vrf_toshiba.html` bằng trình duyệt, không cần Python.

## Streamlit Community Cloud

| Ô | Giá trị |
|---|---|
| Repository | `trieucdnag/AGVC-HeThongLanh` |
| Branch | `main` |
| Main file path | `AGVC_MoPhongVRFToshiba/app.py` |
| App URL (gợi ý) | `agvc-vrf-toshiba` |
| Python version | 3.12 |

## Thanh điều khiển chung
Nguồn hệ thống, nhiệt độ ngoài trời, điện áp nguồn dàn nóng (dải cho phép 342 – 457 V), tốc độ mô phỏng, chọn sự cố, nút **Reset lỗi**, đồng hồ mô phỏng; dải mã lỗi đang có hiện ngay dưới thanh.

## Tab Hệ thống lạnh
- 1 – 4 module dàn nóng (Master + Slave), mỗi module: **2 máy nén inverter kín C1, C2**, bình tách dầu OS, **van 4 ngả** (đảo chiều khi sưởi), dàn trao đổi nhiệt và quạt, PMV dàn nóng, bình chứa lỏng LT, bình tích lỏng ACC; ống gas – ống lỏng – **ống cân bằng dầu** giữa các module (T-joint RBM-BT13E).
- Đường ống chính, nhánh rẽ Y-joint, tối đa 12 dàn lạnh (dàn trao đổi nhiệt, quạt, PMV).
- Màu ống theo trạng thái môi chất (hơi đẩy, ngưng tụ, lỏng cao áp, sau tiết lưu, bay hơi, hơi hút); vệt chạy theo lưu lượng, đảo chiều khi sưởi.
- Xếp tầng công suất: Master chạy trước, thêm Slave khi tải tăng; máy nén thứ 2 của module chạy khi tải module > 55 %; chống khởi động lại 180 s.
- Số liệu: Pd, Ps, Tc, Te, TD, TS, SH, công suất yêu cầu – cấp, tải hệ thống, EER/COP; bảng module (Hz C1, C2, quạt, PMV, Q); bảng dàn lạnh (TA, cài đặt, TC1, TC2, TCJ, xung PMV, nhu cầu, Q).

## Tab Mô phỏng tòa nhà (tab đầu tiên)
![](../docs/images/toanha_mophong_vrf_toshiba.png)

Có ba kiểu xem (chọn ở thẻ **Hiển thị**):

**Sơ đồ nguyên lý (theo tài liệu) – môi chất và ống gió** (mặc định): vẽ mặt đứng tòa nhà như *Schematic diagram* trong Design Manual (trang 28): dàn nóng MMY-AP2801HT8 (10 + 10 + 8 HP) trên mái, trục ống đứng gas – lỏng với các **bộ chia gas Y-joint** rẽ vào tầng 4, 3, 2; tầng 4 rẽ tiếp bằng Y-joint tới 5 cassette, tầng 3 một dàn lạnh nối ống gió MMD-AP0481BH với **ống gió – 4 miệng gió**, tầng 2 hai cassette (phòng 2-3 không lắp điều hòa), tầng 1 **đầu chia (header)** tới 4 cassette; mỗi phòng có remote (R).
- Môi chất chạy trong ống gas, ống lỏng (đảo chiều khi sưởi); gió cấp (xanh / cam) thổi ra hai bên mặt nạ cassette và miệng gió, gió hồi (vàng) hút vào giữa mặt nạ và miệng hồi; gió chạy trong ống gió khi quạt chạy; dàn nóng có gió nóng thổi lên.
- Mỗi dàn lạnh ghi model, phòng, kiểu, trạng thái, xung PMV, nhiệt độ gió ra / gió vào. Sơ đồ tự vẽ lại khi đổi cấu hình (số tầng, số dàn lạnh, kiểu rẽ nhánh từng tầng).

**Một tầng – đường môi chất và gió trong phòng** (mặc định): mặt bằng 3D thu gọn của tầng đang chọn, phóng to để thấy rõ kiểu máy, dòng môi chất và gió.
- Dàn nóng trên mái (từng module có quạt quay, gió vào hai bên, **gió nóng thổi lên** khi làm lạnh / gió lạnh khi sưởi) → **trục ống đứng vẽ thu ngắn** (ghi chiều cao thực) → **bộ chia gas** rẽ vào tầng → ống gas, ống lỏng trên trần → **Y-joint** hoặc **header** → từng dàn lạnh; màu và vệt chạy theo trạng thái môi chất, đảo chiều khi sưởi.
- Dàn lạnh vẽ đúng kiểu, ghi tên, model, trạng thái, xung PMV; **gió vào** (vàng, có mũi tên) và **gió ra** (xanh khi làm lạnh, cam khi sưởi) theo từng kiểu: cassette 4 hướng / 2 hướng thổi ra các cạnh, hút ở giữa; treo tường hút ở mặt trên, thổi ra phía trước; áp trần thổi về phía trước; tủ đứng hút ở chân, thổi ra ở đỉnh; nối ống gió thổi qua ống gió mềm và miệng gió khe, hút qua miệng gió hồi. Ghi **nhiệt độ gió vào / gió ra** khi quạt chạy.
- Chọn tầng ở danh sách hoặc bấm vào dòng tầng trong bảng *Theo tầng*.

**Toàn tòa nhà – trục ống đứng**: sơ đồ nhiều tầng như mô tả dưới đây.

- Vẽ theo sơ đồ bố trí của tài liệu (trang 4 – 5): các module dàn nóng trên mái nối bằng **T-joint RBM-BT13E**, ống góp và ống cân bằng dầu; **trục ống đứng gas – lỏng** có **bộ chia gas** rẽ xuống từng tầng; ký hiệu ≈ lược bớt các tầng giữa.
- Mỗi tầng rẽ nhánh bằng **bộ chia gas Y-joint** (rẽ nhánh theo tuyến) hoặc **đầu chia header** (nhiều ngả từ một điểm), cả ống gas và ống lỏng; chọn kiểu cho từng tầng ở bảng *Kiểu rẽ nhánh từng tầng* (mặc định: tầng có từ 3 dàn lạnh dùng header).
- Dàn lạnh vẽ theo kiểu (cassette, nối ống gió, âm trần mỏng, treo tường, áp trần, tủ đứng); dàn lạnh **nối ống gió** có **ống gió mềm** tới 2 – 3 **miệng gió khe** (3 miệng khi cỡ máy từ 036), luồng gió chạy trong ống và tỏa ra ở miệng gió khi quạt chạy (xanh khi làm lạnh, cam khi sưởi); mỗi dàn lạnh có remote và dây remote.
- Màu ống, vệt chạy, chiều dòng theo chế độ làm lạnh / sưởi như tab Hệ thống lạnh; dàn lạnh đổi màu theo trạng thái (chạy, chờ, lỗi), quạt dàn nóng – dàn lạnh quay khi chạy.
- Bấm vào dàn lạnh để xem số liệu và điều khiển (BẬT/TẮT, MODE, QUẠT, ▲▼, CHECK); bảng theo tầng; **chênh cao H1, H2 tính theo vị trí lắp** (tầng cao 3,5 m) và kiểm tra giới hạn 50 m / 30 m / 105 % – nút đưa H1, H2 sang tab Cấu hình.
- Gán tầng cho từng dàn lạnh ở tab Cấu hình & thiết kế (cột **Tầng**).

## Tab Hệ thống điện
- Nguồn 3 pha 380 – 415 V cấp **riêng từng module** qua ELCB, dây – cầu chì theo bảng tài liệu (20 A / 30 A, 3,5 – 5,5 mm²); trong module: chỉnh lưu + PFC → DC bus → IPM C1, IPM C2, inverter quạt; PCB điều khiển + HPS.
- Nguồn 1 pha 230 V dàn lạnh **độc lập** qua ELCB 15 A – hộp nối – đấu song song.
- Màu dây theo IEC (L1 nâu, L2 đen, L3 xám, N xanh, PE vàng – xanh lá), vệt vàng chạy khi có dòng.
- Dòng mỗi máy nén I = P / (√3·U·cosφ) với P = Q / COP; so sánh RLA, MCA, MOCP theo model; dòng quạt dàn lạnh theo FLA.

## Tab Hệ thống điều khiển
- Sơ đồ dây tín hiệu theo tài liệu: **L4** điều khiển trung tâm – U3 U4 Master; **L5** U5 U6 giữa các dàn nóng (≤ 100 m); **L1** U1 U2 dàn nóng – dàn lạnh (2 lõi bọc chống nhiễu, không phân cực); **A-B** remote (≤ 500 m). Gói tin chạy trên bus, chỗ đứt dây hiện dấu ✕.
- Remote RBC-AMT31E từng dàn lạnh: BẬT/TẮT, MODE (Làm lạnh / Sưởi / Quạt), QUẠT (Auto – Cao – Vừa – Thấp), ▲▼ nhiệt độ, CHECK.
- Điều khiển trung tâm TCB-SC642TLE: Bật tất cả, Tắt tất cả, **4 mức cấm thao tác tại remote**.
- **Ưu tiên chế độ** (hệ heat pump 2 ống): chế độ theo dàn lạnh bật trước, dàn lạnh khác chế độ hiện “CHỜ”.
- Nhật ký truyền thông và bảng logic điều khiển đang áp dụng.

## Tab Cấu hình & thiết kế
- Chọn 28 tổ hợp dàn nóng 5 – 48 HP, loại Heat pump (HT8) / Cooling only (T8).
- Bảng dàn lạnh (tối đa 12): tên phòng, tầng, 7 kiểu dàn lạnh, cỡ máy 007 – 056, tải lạnh phòng; ống nối gas/lỏng theo Bảng 5.
- Kiểm tra: số dàn lạnh tối đa, tổng mã công suất 50 – 135 % (105 % khi H2 > 15 m), chiều dài – chênh cao đường ống (150 / 175 / 65 / 85 (70) / 25 m; 50 / 30 / 5 m), tổng ống lỏng ≤ 300 m, cỡ ống chính (Bảng 3), nhánh rẽ thứ nhất.
- Nạp gas bổ sung R = Σ L × kg/m (Ø1/4" … Ø7/8") + bù theo tổ hợp HP; tổng lượng gas, **nồng độ khi rò ≤ 0,3 kg/m³**, thể tích phòng tối thiểu.

## Sự cố giả lập
| Sự cố | Biểu hiện |
|---|---|
| Thiếu gas nhẹ / nặng | SH, TD tăng, Ps giảm, PMV mở lớn; nặng: **P03** nhiệt độ đẩy cao |
| Dàn nóng bám bẩn | Pd tăng, **P20** hạn chế tần số máy nén |
| Hỏng quạt dàn nóng module 1 | Pd vượt 3,73 MPa – **P04** HPS cắt, Reset được khi Pd < 2,90 MPa |
| Mất pha L3 nguồn module 1 | Module 1 dừng (**P05**), module khác gánh tải |
| Hở mạch cảm biến TD1 | **F04**, module 1 dừng |
| ELCB nguồn dàn lạnh nhảy | Dàn lạnh, remote tắt; dàn nóng báo **E06** |
| Đứt dây U1-U2 tới dàn lạnh số 2 | **E04** trên remote dàn lạnh số 2 |
| Đứt dây A-B remote dàn lạnh số 1 | Remote hiện **E01**, không thao tác được |
| Hỏng quạt dàn lạnh số 1 | **P12**, dàn lạnh số 1 dừng |

## Bài thực hành gợi ý
1. Quan sát kéo nhiệt: số module, số máy nén chạy, Hz, xung PMV thay đổi khi các phòng gần đạt nhiệt độ cài đặt.
2. Hạ nhiệt độ ngoài trời xuống 5 °C, tắt các dàn lạnh làm lạnh, chuyển các dàn lạnh còn lại sang Sưởi: theo dõi van 4 ngả đảo chiều, chiều dòng gas, PMV dàn nóng tiết lưu.
3. Để một dàn lạnh Làm lạnh, một dàn lạnh Sưởi: nhận biết trạng thái “CHỜ” do xung đột chế độ.
4. Chọn lần lượt các sự cố, đọc mã lỗi, giải thích theo số liệu Pd, Ps, TD, SH, dòng điện.
5. Tab Cấu hình: thay tổ hợp dàn nóng, thêm – bớt dàn lạnh, nhập chiều dài ống, tính gas bổ sung và kiểm tra nồng độ giới hạn.

## Cấu trúc thư mục
| Tệp | Nội dung |
|---|---|
| `app.py` | Trang Streamlit hiển thị `mophong_vrf_toshiba.html` (dùng `st.iframe`, tự co giãn chiều cao) |
| `mophong_vrf_toshiba.html` | Trang mô phỏng hoàn chỉnh, đã nhúng logo |
| `tools/template.html` | Mã nguồn trang để chỉnh sửa |
| `tools/build.py` | Dựng lại `mophong_vrf_toshiba.html` từ `template.html`: `cd tools && python build.py` |
