# AGVC_MoPhongLapDatSA – Mô phỏng lắp đặt máy điều hòa SkyAir

**Tác giả:** ThS. Lê Vĩnh Triều – Trưởng bộ môn Điện lạnh, Khoa Điện, Trường Cao đẳng nghề An Giang

![](../docs/images/lap_dat_sa_menu.png)

Ứng dụng thực hành **lắp đặt máy điều hòa SkyAir R32 Inverter – dàn lạnh cassette âm trần + dàn nóng RZF71** theo tài liệu
**«Hướng dẫn lắp đặt máy điều hòa SkyAir» (bản cập nhật Tightfit) của Daikin Việt Nam**. Mỗi công đoạn là một bài mô phỏng
có hình vẽ SVG cập nhật theo thao tác; điểm được chấm tự động theo **43 tiêu chí – 100 điểm**, quy về thang 10. Chạy hoàn
toàn trong trình duyệt, không cần Internet.

> Tài liệu SkyAir không kèm bảng chấm điểm riêng; bộ tiêu chí do Bộ môn Điện lạnh xây dựng từ nội dung tài liệu
> (tham khảo cấu trúc Bảng đánh giá thực hành lắp đặt Room Air của Daikin). Có thể chỉnh điểm từng tiêu chí trong `tools/mods_sa.js`.

## Chạy trên máy

```bash
cd AGVC_MoPhongLapDatSA
python -m venv .venv
# Windows: .venv\Scripts\activate      macOS: source .venv/bin/activate
pip install -r requirements.txt
python -m streamlit run app.py --server.port 8527
```

Cũng có thể mở thẳng `lap_dat_sa.html` bằng trình duyệt, không cần Python (dùng được trên máy tính bảng).
Mở thẳng một bài: thêm `#bai=dl` (`dn`, `ong`, `dien`, `hck`, `final`) vào cuối đường dẫn.

## Streamlit Community Cloud

| Ô | Giá trị |
|---|---|
| Repository | `trieucdnag/AGVC-HeThongLanh` |
| Branch | `main` |
| Main file path | `AGVC_MoPhongLapDatSA/app.py` |
| App URL (gợi ý) | `agvc-lap-dat-sa` |
| Python version | 3.12 |

## Các bài mô phỏng

| Bài | Nội dung | Công việc mô phỏng | Tiêu chí |
|---|---|---|---|
| 1 | Dàn lạnh cassette âm trần | Bảo hộ (nón, áo, giày, găng tay) – bố trí đồ nghề; chọn vị trí trên mặt bằng trần phòng 12 × 8 m (tường ≥ 1,5 m, đèn ≥ 1,5 m, quạt hút ≥ 2 m, dàn lạnh khác ≥ 4 m); lấy dấu – bìa mẫu – laser – khoan thăm dò – tắc kê sắt; giá treo – đai ốc kép, mang vác ở giá đỡ; chỉnh độ cao theo dụng cụ dẫn hướng, ni-vô, bọc nilon | 1 – 2, 4 – 10 |
| 2 | Dàn nóng – giá đỡ ống – ống nước ngưng | Không gian dàn nóng RZF71 (mặt hút ≥ 250, bên ≥ 200, mặt thổi ≥ 1 000 mm), mang vác; bẫy dầu (model RQ, mỗi 15 m chênh cao); lỗ xuyên tường ϕ80; khoảng cách giá đỡ ống gas / ống nước; ống nước ngưng PVC 27, dốc ≥ 1/100, ty treo 1 – 1,5 m, nâng ≤ 675 mm, A ≤ 300 mm, đai kẹp 75 mm, ống nhánh nối từ trên | 11 – 17 |
| 3 | Gia công – kết nối ống | Bảo quản ống (Khô – Sạch – Kín); cắt ống ϕ15,9 (đếm vòng xoay); ba via – tăm – làm sạch; loe ϕ15,9 (đai ốc trước, A = 0 – 0,5 mm, «tách» lần 2) + đọc thước đo loe; uốn ống; hàn thổi nitơ 0,02 MPa; dầu lạnh – siết tay – mômen cờ lê lực (ϕ9,5: 3 270 – 3 990; ϕ15,9: 6 180 – 7 540 N·cm); **nối ống Tightfit** 6 bước | 18 – 27 |
| 4 | Dây dẫn điện – điều khiển | Nguồn qua áptômát vào dàn nóng (1 pha / 3 pha ngẫu nhiên, thứ tự pha); dây liên kết 1 – 2 – 3 – ⏚; điều khiển có dây P1 – P2; điều khiển nhóm (≤ 16 dàn lạnh); 2 điều khiển cài Chính – Phụ (BRC1E62 / BRC1C61); thiết lập ban đầu remote SA R32 (3110 / 3111) | 28 – 30 |
| 5 | Thử kín – hút chân không – vận hành | **Thử kín nitơ 3 bước** 0,3 MPa (3 ph) → 1,5 MPa (3 ph) → 4,0 MPa (giữ 2 ~ 24 h), cô lập theo dõi, xà phòng 6 mối nối, **mối nối xì ngẫu nhiên**; hút chân không cả 2 đường đến −0,1 MPa rồi ≥ 2 giờ, giữ chân không; nạp bổ sung theo chiều dài ống lỏng ngẫu nhiên; mở van chặn – vận hành thử (6 h sưởi dầu, TEST 4 lần, ON/OFF trong 10 s, 3 phút); mã lỗi E3/E4/L8/U0, L4, U1, U4/UF, UA; bảng kiểm tra vận hành SH – SC – Δt – dòng – cách điện, kết luận; bàn giao | 31 – 43 |
| Thi | Toàn bộ quy trình | 24 công việc liên tiếp, 75 phút, không gợi ý; **lỗi bước trước gây hậu quả bước sau** (chén loe, mômen siết, Tightfit sai → sụt áp khi thử kín nitơ, có bọt xà phòng) | 1 – 43 |

Mỗi bài có hai chế độ:

- **Luyện tập** – có gợi ý từng bước, giải thích lỗi, hiển thị điểm hiện tại, được chỉnh lại thông số (lỗi đã ghi vẫn bị trừ).
- **Kiểm tra** – không gợi ý, không giải thích; thông số chỉ xác nhận một lần.

Sau khi nộp bài: bảng đánh giá chi tiết từng tiêu chí, **Làm lại**, **In / lưu PDF**; kết quả lưu trong lịch sử trên trình duyệt.

![](../docs/images/lap_dat_sa_dan_lanh.png)

![](../docs/images/lap_dat_sa_thu_kin.png)

## Cấu trúc mã nguồn

| File | Nội dung |
|---|---|
| `app.py` | Ứng dụng Streamlit, hiển thị `lap_dat_sa.html` |
| `lap_dat_sa.html` | Trang dựng sẵn (tạo bằng `tools/build.py`) |
| `tools/template.html` | Khung trang: danh mục bài, lịch sử, bảng tiêu chí |
| `tools/core.js`, `scenes.js`, `tasks.js` | Bộ máy mô phỏng dùng chung với `AGVC_MoPhongLapDatRA` (tiêu chí – trừ điểm, kiểu công việc, báo cáo, SCORM 1.2) |
| `tools/scenes_sa.js` | Hình vẽ SVG SkyAir: mặt bằng trần, treo cassette – dụng cụ dẫn hướng, mặt bằng dàn nóng, ống nước ngưng, Tightfit, cầu đấu 1 pha / 3 pha – P1 P2 |
| `tools/tasks_sa.js` | Thử kín nitơ 3 bước – hút chân không, nạp bổ sung theo bảng, bảng kiểm tra vận hành (MPa) |
| `tools/mods_sa.js` | 43 tiêu chí và định nghĩa các bài |
| `tools/gen.py` | Tính bảng áp suất bão hòa R32 bằng CoolProp → `r32.js` |

Dựng lại trang sau khi sửa mã:

```bash
cd AGVC_MoPhongLapDatSA/tools
python build.py    # → ../lap_dat_sa.html
```

## Thông số kỹ thuật dùng trong mô phỏng (tài liệu Daikin – SkyAir)

| Hạng mục | Giá trị |
|---|---|
| Vị trí dàn lạnh cassette | Cách tường ≥ 1,5 m; đèn ≥ 1,5 m; quạt hút ≥ 2 m; các dàn lạnh cách nhau ≥ 4 m |
| Dàn nóng RZR/RZF 50 – 71 | Mặt hút ≥ 250 mm, cạnh bên ≥ 200 mm, mặt thổi ≥ 1 000 mm |
| Bẫy dầu | Model RQ, dàn nóng thấp hơn dàn lạnh: mỗi 15 m chênh cao; dàn nóng cao hơn: không cần |
| Lỗ xuyên tường | ϕ80, dốc ra ngoài |
| Giá đỡ ống gas | Ngang ϕ ≤ 9,5: ≤ 1,5 m; ϕ ≥ 12,7: ≤ 2,0 m (treo chung theo ống lỏng); đứng ≤ 1,5 m |
| Ống nước ngưng | PVC 27; dốc ≥ 1/100; ty treo 1 – 1,5 m; nâng ≤ 675 mm; A ≤ 300 mm; đai kẹp ống mềm trong 75 mm |
| Loe ϕ15,9 | A = 0 – 0,5 mm; xoay đến «tách» lần 2; kiểm tra bằng thước đo loe |
| Mômen siết | ϕ6,4: 1 420 – 1 720; ϕ9,5: 3 270 – 3 990; ϕ12,7: 4 950 – 6 030; ϕ15,9: 6 180 – 7 540; ϕ19,1: 9 720 – 11 860 N·cm |
| Hàn | Nitơ ≥ 99,99 %, ~0,02 MPa; bạc hàn 0 – 2 %; chống cháy ngược |
| Thử kín | 0,3 MPa 3 ph → 1,5 MPa 3 ph → áp suất thiết kế (RZR, RZF, RZQ: 4,0 MPa) giữ 2 ~ 24 h; không vượt áp thiết kế |
| Hút chân không | Cả 2 đường; đạt −0,1 MPa rồi hút tiếp ≥ 2 giờ; giữ vài phút không tăng |
| Nạp bổ sung RZF50 – 100 | L ≤ 30 m: 0; 30 < L < 40 m: 0,25 kg; 40 ≤ L < 50 m: 0,5 kg |
| Vận hành thử | Cấp nguồn trước 6 giờ; TEST 4 lần (không dây 2 lần), ON/OFF trong 10 s; 3 phút |

Ứng dụng cùng bộ: [`AGVC_MoPhongLapDatRA`](../AGVC_MoPhongLapDatRA) (máy Room Air),
[`AGVC_MoPhongNapGasAC`](../AGVC_MoPhongNapGasAC) (nạp gas máy điều hòa).
