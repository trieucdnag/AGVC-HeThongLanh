# AGVC_MoPhongBaoTriSA – Mô phỏng bảo trì máy điều hòa SkyAir (14 bước Daikin)

**Tác giả:** ThS. Lê Vĩnh Triều – Trưởng bộ môn Điện lạnh, Khoa Điện, Trường Cao đẳng nghề An Giang

![](../docs/images/bao_tri_sa_menu.png)

Ứng dụng thực hành **bảo trì máy điều hòa SkyAir theo 14 bước tiêu chuẩn Daikin** (bảo trì loại 2 – vệ sinh theo tiêu chuẩn
Daikin, do kỹ thuật viên thực hiện, 2 – 3 lần/năm) theo **«Tài liệu hướng dẫn bảo trì điều hòa không khí Sky Air – 14 bước bảo
trì Daikin» (Phòng Đào tạo Daikin Việt Nam)**. Máy mẫu: dàn lạnh cassette + dàn nóng RZF71 (R32). Mỗi công đoạn là một bài mô phỏng
có hình vẽ SVG cập nhật theo thao tác; điểm chấm tự động theo **36 tiêu chí – 100 điểm**, quy về thang 10. Chạy hoàn toàn trong
trình duyệt, không cần Internet.

> Tài liệu bảo trì không kèm bảng chấm điểm; bộ tiêu chí do Bộ môn Điện lạnh xây dựng theo 14 bước của tài liệu.
> Có thể chỉnh điểm từng tiêu chí trong `tools/mods_bt.js`.

## Chạy trên máy

```bash
cd AGVC_MoPhongBaoTriSA
python -m venv .venv
# Windows: .venv\Scripts\activate      macOS: source .venv/bin/activate
pip install -r requirements.txt
python -m streamlit run app.py --server.port 8528
```

Cũng có thể mở thẳng `bao_tri_sa.html` bằng trình duyệt, không cần Python.

## Streamlit Community Cloud

| Ô | Giá trị |
|---|---|
| Repository | `trieucdnag/AGVC-HeThongLanh` |
| Branch | `main` |
| Main file path | `AGVC_MoPhongBaoTriSA/app.py` |
| App URL (gợi ý) | `agvc-bao-tri-sa` |
| Python version | 3.12 |

## Các bài mô phỏng

| Bài | Bước | Nội dung mô phỏng | Tiêu chí |
|---|---|---|---|
| 1 | 1 – 2 | Liên hệ khách hàng; chuẩn bị dụng cụ, bảo hộ; kiểm tra trước bảo trì (trực quan, CB, nguồn điện cho bơm, nguồn nước, cách điện, chạy làm lạnh, chức năng điều khiển, ghi / chụp trạng thái); xem thông số cảm biến trên **BRC1C (mã 41)** và **BRC1E (chế độ giám sát, TH1 – TH4)**; tìm mã lỗi bằng điều khiển không dây; **đo thông số trước bảo trì và nhận định** máy bẩn dàn lạnh / dàn nóng (ngẫu nhiên); tắt CB, biển cảnh báo, kiểm tra không còn điện, che phủ tài sản | 1 – 10 |
| 2 | 3 – 6 | Tháo lưới lọc, mặt nạ (4 nắp góc, giắc cánh đảo), hộp điều khiển (X15A, X18A, X20A, X25A), xả đáy – máng nước, quạt (không tháo ốc cân bằng động), che motor, áo trùm; vệ sinh phụ kiện; **xịt dàn lạnh** (10 – 15 cm, vuông góc, trên xuống); khử trùng hơi nước nóng; bơm nước ngưng – van phao – ống xả; lắp lại theo thứ tự ngược, kiểm tra tổng quan; dàn lạnh giấu trần nối ống gió, áp trần, tủ đứng | 11 – 22 |
| 3 | 7 – 9 | Kiểm tra không điện; che chắn, chụp hình tài sản; tháo nắp trên – nắp che quạt – vỏ trước – quạt (cờ lê 10 mm); che bo mạch, máy nén, motor; **xịt dàn micro channel** (≤ 600 PSI, > 1,5 m, góc ≤ 25°, trong ra ngoài rồi ngoài vào); vệ sinh bo mạch, lắp quạt, quay thử, siết ốc chân | 23 – 29 |
| 4 | 10 – 14 | Báo người xung quanh, tay phải đóng CB, kiểm tra điện áp; vận hành 15 phút; **đo thông số sau bảo trì, so sánh**; kiểm tra nước ngưng, rò gas, rò điện, thu hồi gas trên dây đồng hồ; cài lại tín hiệu lọc 2 500 giờ; dọn dẹp, báo cáo, bàn giao | 30 – 36 |
| Thi | 1 – 14 | 22 công việc liên tiếp, 60 phút, không gợi ý; vệ sinh dàn sai yêu cầu thì thông số sau bảo trì không cải thiện | 1 – 36 |

Mỗi bài có chế độ **Luyện tập** (gợi ý, giải thích lỗi) và **Kiểm tra** (không gợi ý). Sau khi nộp bài: bảng đánh giá chi tiết,
**Làm lại**, **In / lưu PDF**; kết quả lưu trong lịch sử trên trình duyệt.

**Bảng đo thông số bảo trì** theo mẫu tham khảo của Daikin (slide 98): thứ tự, vị trí, nhãn hiệu – model – serial; nhiệt độ gió vào / ra
dàn lạnh và dàn nóng, áp suất đường về (kgf/cm²), dòng điện hoạt động (A), điện áp (V) – mỗi đại lượng có cột **Trước BT** và **Sau BT**;
mã lỗi, tổng quan, ghi chú. Người học ghi cột Trước BT ở bài 1, cột Sau BT ở bài 4 (đồng hồ gas chỉ MPa, ghi bảng đổi sang kgf/cm²:
1 MPa ≈ 10,2 kgf/cm²); bảng đầy đủ đúng mẫu Daikin được in ở cuối báo cáo kết quả.

> Số liệu đo (nhiệt độ gió, áp suất hút, dòng điện) là số liệu mô phỏng để luyện kỹ năng ghi bảng và nhận định, không phải số liệu
> kỹ thuật của một model cụ thể.

![](../docs/images/bao_tri_sa_dan_lanh.png)

![](../docs/images/bao_tri_sa_do_thong_so.png)

## Cấu trúc mã nguồn

| File | Nội dung |
|---|---|
| `app.py` | Ứng dụng Streamlit, hiển thị `bao_tri_sa.html` |
| `bao_tri_sa.html` | Trang dựng sẵn (tạo bằng `tools/build.py`) |
| `tools/template.html` | Khung trang: danh mục bài, lịch sử, bảng tiêu chí |
| `tools/core.js`, `scenes.js`, `tasks.js`, `scenes_sa.js` | Bộ máy mô phỏng dùng chung với `AGVC_MoPhongLapDatSA` |
| `tools/scenes_bt.js` | Hình vẽ: bảng công việc, CB – biển cảnh báo, dàn lạnh cassette tháo rời, xịt dàn lạnh / dàn nóng, dàn nóng mở vỏ, điều khiển BRC1C / BRC1E |
| `tools/tasks_bt.js` | Đo thông số trước / sau bảo trì, nhận định |
| `tools/mods_bt.js` | 36 tiêu chí và định nghĩa các bài |

Dựng lại trang sau khi sửa mã: `cd AGVC_MoPhongBaoTriSA/tools && python build.py`.

Ứng dụng cùng bộ: [`AGVC_MoPhongLapDatSA`](../AGVC_MoPhongLapDatSA) (lắp đặt máy SkyAir), [`AGVC_MoPhongLapDatRA`](../AGVC_MoPhongLapDatRA) (lắp đặt máy Room Air).
