# AGVC_MoPhongLapDatRA – Mô phỏng lắp đặt máy điều hòa Room Air

**Tác giả:** ThS. Lê Vĩnh Triều – Trưởng bộ môn Điện lạnh, Khoa Điện, Trường Cao đẳng nghề An Giang

![](../docs/images/lap_dat_ra_menu.png)

Ứng dụng thực hành **lắp đặt máy điều hòa treo tường 2 cục Room Air FTKC25UAVMV / RKC25UAVMV (R32)** theo tiêu chuẩn
Daikin Việt Nam. Mỗi công đoạn là một bài mô phỏng có hình vẽ SVG cập nhật theo thao tác; điểm được chấm tự động theo
**Bảng đánh giá thực hành lắp đặt Room Air của Daikin (50 tiêu chí – 100 điểm)**, quy về thang 10. Chạy hoàn toàn trong
trình duyệt, không cần Internet.

Cùng bộ máy mô phỏng này được đóng gói **SCORM 1.2** cho khóa học LMS (Moodle) «Lắp đặt máy điều hòa không khí Room Air».

## Chạy trên máy

```bash
cd AGVC_MoPhongLapDatRA
python -m venv .venv
# Windows: .venv\Scripts\activate      macOS: source .venv/bin/activate
pip install -r requirements.txt
python -m streamlit run app.py --server.port 8526
```

Cũng có thể mở thẳng `lap_dat_ra.html` bằng trình duyệt, không cần Python (dùng được trên máy tính bảng).
Mở thẳng một bài: thêm `#bai=dl` (`dn`, `ong`, `hck`, `final`) vào cuối đường dẫn.

## Streamlit Community Cloud

| Ô | Giá trị |
|---|---|
| Repository | `trieucdnag/AGVC-HeThongLanh` |
| Branch | `main` |
| Main file path | `AGVC_MoPhongLapDatRA/app.py` |
| App URL (gợi ý) | `agvc-lap-dat-ra` |
| Python version | 3.12 |

## Các bài mô phỏng

| Bài | Nội dung | Công việc mô phỏng | Tiêu chí |
|---|---|---|---|
| 1 | Lắp đặt cụm dàn lạnh | Chuẩn bị – bảo hộ – bố trí đồ nghề; chọn vị trí trên tường (cách trần ≥ 30 mm, tường ≥ 50 mm, tivi > 1 m, đèn huỳnh quang); gắn tấm treo 7 vít, chỉnh ni-vô; khoan lỗ ϕ65 dốc ra ngoài, ống lót; đổi vị trí ống xả; tháo đầu côn 2 cờ lê, bịt băng keo; treo dàn lạnh cân bằng | 1 – 13 |
| 2 | Lắp đặt cụm dàn nóng | Chọn vị trí (5 phương án); khoảng cách mặt hút – tường ≥ 250 mm, tường chắn mặt thổi ≤ 1 200 mm; cân bằng, bu lông 4 chân; tháo đầu côn; đo – cắt ống dư 10 cm | 14 – 16 |
| 3 | Ống gas – dây điện – ống nước xả | Cắt ống (đếm vòng xoay dao, siết lưỡi dao từ từ, 12 – 20 vòng); vét – giũa đầu ống hướng xuống, kiểm tra tăm; loe ống (luồn đai ốc, khoảng nhô A, vặn thêm 2 vòng, đường kính chén loe); nhận diện chén loe lỗi; uốn ống; dầu lạnh, siết tay, cờ lê lực 17/22; đấu dây L – N – 1 – 2 – 3 – ⏚; tiết diện dây, CB, đầu cos, tuốt vỏ, nẹp dây; bó ống, bảo ôn, quấn si, độ dốc ống xả 1/100, thử nước | 17 – 36 |
| 4 | Hút chân không – thử xì – nạp bổ sung – vận hành | Bộ đồng hồ – bơm chân không: kiểm tra kim 0, thứ tự bơm → van LO → van nạp (+90°), tua thời gian (≥ 10 / 15 phút), dừng bơm đúng thứ tự, đánh dấu kim – giữ 5 phút; thử xì lần 1 (van lỏng 90°, 5 giây → 30 – 40 psi, xà phòng 6 vị trí), mở van, thử xì lần 2, nắp van; **mối nối xì ngẫu nhiên** phải phát hiện và xử lý; nạp bổ sung (L − 10) × 20 g; chạy thử – đọc dụng cụ đo – ghi bảng thông số – kết luận (thiếu / dư gas); pump down | 37 – 50 |
| Thi | Toàn bộ quy trình lắp đặt | 22 công việc liên tiếp, 60 phút, không gợi ý; **lỗi ở bước trước gây hậu quả ở bước sau** (chén loe sai, siết rắc co sai → kim đồng hồ dâng, có bọt xà phòng) | 1 – 50 |

Mỗi bài 1 – 4 có hai chế độ:

- **Luyện tập** – có gợi ý từng bước, giải thích lỗi, hiển thị điểm hiện tại, được chỉnh lại thông số (lỗi đã ghi vẫn bị trừ).
- **Kiểm tra** – không gợi ý, không giải thích; thông số chỉ xác nhận một lần.

Sau khi nộp bài: bảng đánh giá chi tiết từng tiêu chí (điểm chuẩn – đạt được – nhận xét), **Làm lại**, **In / lưu PDF**.
Kết quả được lưu trong **lịch sử trên trình duyệt** (điểm cao nhất từng bài hiện trên danh mục).

![](../docs/images/lap_dat_ra_dan_lanh.png)

![](../docs/images/lap_dat_ra_hut_chan_khong.png)

## Cấu trúc mã nguồn

| File | Nội dung |
|---|---|
| `app.py` | Ứng dụng Streamlit, hiển thị `lap_dat_ra.html` |
| `lap_dat_ra.html` | Trang dựng sẵn (tạo bằng `tools/build.py`) |
| `tools/template.html` | Khung trang: danh mục bài, lịch sử, bảng tiêu chí |
| `tools/core.js` | Bộ máy mô phỏng: tiêu chí – trừ điểm, các kiểu công việc (chọn thao tác, chỉnh thông số, chọn nhiều), báo cáo, SCORM 1.2 (khi chạy trong LMS) |
| `tools/scenes.js` | Hình vẽ SVG: phòng – dàn lạnh, tấm treo – ni-vô, khoan lỗ, mặt bằng dàn nóng, dao cắt ống, bàn loe – chén loe, cầu đấu dây, bó ống – ống xả, đồng hồ áp suất |
| `tools/tasks.js` | Công việc chuyên biệt: cắt ống, bộ đồng hồ – hút chân không – thử xì, nạp bổ sung, đo thông số vận hành |
| `tools/mods.js` | 50 tiêu chí Daikin và định nghĩa các bài |
| `tools/gen.py` | Tính bảng áp suất bão hòa R32 bằng CoolProp → `r32.js` |

Dựng lại trang sau khi sửa mã:

```bash
cd AGVC_MoPhongLapDatRA/tools
python gen.py      # cần CoolProp – chỉ khi đổi bảng áp suất
python build.py    # → ../lap_dat_ra.html
```

## Tiêu chuẩn kỹ thuật dùng trong mô phỏng (Daikin – FTKC25UAVMV / RKC25UAVMV)

| Hạng mục | Giá trị |
|---|---|
| Khoảng cách dàn lạnh | Trần ≥ 30 mm, tường bên ≥ 50 mm, đáy máy cách sàn ≥ 1,8 m, cách tivi > 1 m |
| Lỗ xuyên tường | ϕ65 mm, dốc xuống ra ngoài |
| Dàn nóng | Mặt hút cách tường ≥ 250 mm (bảng chấm: < 160 mm hoặc không đều là không đạt), tường chắn mặt thổi ≤ 1 200 mm |
| Cắt – loe ống | 12 – 20 vòng; A = 0 – 0,5 mm; vặn thêm 2 vòng sau tiếng «tách»; ϕ9,5: chén loe 12,8 – 13,2 mm |
| Cờ lê lực | ϕ6,4: 17 mm; ϕ9,5: 22 mm; không có cờ lê lực: ϕ9,5 góc 60 – 90°, cần ≈ 200 mm |
| Điện | Dây nguồn ≥ 2,5 mm², dây điều khiển ≥ 1,5 mm², CB 15 A + CB chống dòng rò; dây 3 = tín hiệu |
| Ống nước xả | Độ dốc ≥ 1/100, dưới cùng bó ống; quấn si từ dưới lên |
| Hút chân không | ≥ 10 phút (ống ≥ 15 m: 15 phút), giữ 5 phút |
| Thử xì | Van ống lỏng 90° trong 5 giây → 30 – 40 psi, xà phòng; mở hoàn toàn 2 van, thử lần 2 |
| Nạp bổ sung | Nạp sẵn cho 10 m; 20 g/m; L ≤ 15 m, H ≤ 12 m |
| Chạy thử | Áp suất thấp áp 72,5 – 159 psi; SH 2 – 8 K; \|A − B\| ≤ 5 °C; C − B 6 – 10 °C; Δt dàn lạnh ≥ 8 °C; dòng < 115 % định mức; cách điện > 1 MΩ |

Mô phỏng hệ thống chi tiết (dòng gas, thử kín nitơ, hút chân không theo micron, nạp gas) xem ứng dụng
[`AGVC_MoPhongNapGasAC`](../AGVC_MoPhongNapGasAC).
