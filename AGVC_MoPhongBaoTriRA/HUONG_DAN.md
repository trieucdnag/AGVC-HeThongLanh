# AGVC_MoPhongBaoTriRA – Mô phỏng bảo trì máy điều hòa Room Air (15 bước Daikin)

**Tác giả:** ThS. Lê Vĩnh Triều – Trưởng bộ môn Điện lạnh, Khoa Điện, Trường Cao đẳng nghề An Giang

![](../docs/images/bao_tri_ra_menu.png)

Ứng dụng thực hành **bảo trì máy điều hòa treo tường Room Air theo 15 bước Daikin** (bảo trì loại 2 – vệ sinh theo tiêu chuẩn
Daikin, 2 – 3 lần/năm) theo **«Tài liệu hướng dẫn bảo trì điều hòa không khí treo tường Daikin Room Air»** và **«Cách sử dụng điều hòa
không khí giúp tiết kiệm năng lượng»** (Phòng Đào tạo Daikin Việt Nam). Máy mẫu: FTKC25TVMV / RKC25TVMV (R32), remote ARC480A47.
Điểm chấm tự động theo **36 tiêu chí – 100 điểm**, quy về thang 10. Chạy hoàn toàn trong trình duyệt, không cần Internet.

> Tài liệu bảo trì không kèm bảng chấm điểm; bộ tiêu chí do Bộ môn Điện lạnh xây dựng theo 15 bước của tài liệu.
> Có thể chỉnh điểm từng tiêu chí trong `tools/mods_btra.js`.

## Chạy trên máy

```bash
cd AGVC_MoPhongBaoTriRA
python -m venv .venv
# Windows: .venv\Scripts\activate      macOS: source .venv/bin/activate
pip install -r requirements.txt
python -m streamlit run app.py --server.port 8529
```

Cũng có thể mở thẳng `bao_tri_ra.html` bằng trình duyệt, không cần Python.

## Streamlit Community Cloud

| Ô | Giá trị |
|---|---|
| Repository | `trieucdnag/AGVC-HeThongLanh` |
| Branch | `main` |
| Main file path | `AGVC_MoPhongBaoTriRA/app.py` |
| App URL (gợi ý) | `agvc-bao-tri-ra` |
| Python version | 3.12 |

## Các bài mô phỏng

| Bài | Bước | Nội dung mô phỏng | Tiêu chí |
|---|---|---|---|
| 1 | 1 – 2 | Liên hệ khách hàng (30 giây đầu, không tranh cãi, không câu hỏi dẫn dắt); dụng cụ, bảo hộ; kiểm tra sơ bộ, ghi / chụp trạng thái remote – CB; **tìm mã lỗi bằng remote ARC480A47** (giữ CANCEL 5 giây đến «00», nhấn CANCEL đến tiếng bíp dài); **chạy thử, ghi Bảng đo Trước BT, nhận định** dàn lạnh / dàn nóng bẩn (ngẫu nhiên); tắt CB, biển cảnh báo, che phủ | 1 – 8 |
| 2 | 3 – 7 | Không điện; lưới lọc, mặt nạ (2 đai ốc, 3 móc); rắc quạt, che bo mạch; máng nước (cánh đảo, motor, ốc, ngàm); áo trùm; vệ sinh mặt nạ – lưới lọc – máng; ABUYUTORI, tách dàn; **xịt dàn 20 – 30 cm, vuông góc, trên xuống, giữ quạt quay 1/8 vòng**; thông ống xả ~1 phút; **khử trùng hơi nước nóng** (1 lít, chờ 2 phút); lắp lại, tra mỡ trục, bo mạch, siết dây 1-2-3, kiểm tra tổng quan | 9 – 22 |
| 3 | 8 – 10 | Kiểm tra không điện; che chắn, chụp hình tài sản; tháo nắp trên – nắp che quạt – vỏ trước – quạt (cờ lê 10 mm); che bo mạch, máy nén, motor; **xịt trong ra ngoài rồi ngoài vào**, dòng nước vừa phải; bo mạch, rắc cắm, quạt, vỏ, ốc chân; dây kết nối domino, dây te, CB, nẹp giữ dây | 23 – 30 |
| 4 | 11 – 15 | Báo người xung quanh, tay khô – tay phải bật CB, điện áp, vận hành 15 phút, vệ sinh remote; **ghi Bảng đo Sau BT, so sánh**; thu hồi gas trên dây, nước ngưng, rò rỉ; thiết lập lại như ban đầu; **hướng dẫn remote ARC480A47, tư vấn tiết kiệm năng lượng**; app Daikin, ký nhận | 31 – 36 |
| Thi | 1 – 15 | 22 công việc liên tiếp, 60 phút, không gợi ý; vệ sinh dàn sai yêu cầu thì thông số sau bảo trì không cải thiện | 1 – 36 |

Mỗi bài có chế độ **Luyện tập** (gợi ý, giải thích lỗi) và **Kiểm tra** (không gợi ý). Sau khi nộp bài: bảng đánh giá chi tiết,
**Làm lại**, **In / lưu PDF**; kết quả lưu trong lịch sử trên trình duyệt.

**Bảng đo thông số bảo trì Room Air** theo mẫu Daikin: thứ tự, vị trí, nhãn hiệu – model – serial **dàn nóng / dàn lạnh**; nhiệt độ
gió vào / ra dàn lạnh và dàn nóng, áp suất đường về (kgf/cm²), dòng điện (A), điện áp (V) – mỗi đại lượng có cột **Trước BT** và
**Sau BT**; mã lỗi, tổng quan, ghi chú. Đồng hồ gas Tasco chỉ psi, ghi bảng đổi sang kgf/cm² (1 kgf/cm² ≈ 14,2 psi); bảng đầy đủ in ở
cuối báo cáo kết quả.

> Số liệu đo là số liệu mô phỏng để luyện kỹ năng ghi bảng và nhận định, không phải số liệu kỹ thuật của model.

![](../docs/images/bao_tri_ra_dan_lanh.png)

![](../docs/images/bao_tri_ra_do_thong_so.png)

## Cấu trúc mã nguồn

| File | Nội dung |
|---|---|
| `app.py` | Ứng dụng Streamlit, hiển thị `bao_tri_ra.html` |
| `bao_tri_ra.html` | Trang dựng sẵn (tạo bằng `tools/build.py`) |
| `tools/template.html` | Khung trang: danh mục bài, lịch sử, bảng tiêu chí |
| `tools/core.js`, `scenes.js`, `tasks.js`, `scenes_sa.js`, `scenes_bt.js` | Bộ máy mô phỏng dùng chung với `AGVC_MoPhongBaoTriSA` |
| `tools/scenes_btra.js` | Hình vẽ: dàn lạnh treo tường tháo rời, xịt dàn lạnh, remote ARC480A47 |
| `tools/tasks_btra.js` | Đo thông số trước / sau bảo trì, Bảng đo thông số Room Air |
| `tools/mods_btra.js` | 36 tiêu chí và định nghĩa các bài |

Dựng lại trang sau khi sửa mã: `cd AGVC_MoPhongBaoTriRA/tools && python build.py`.

Ứng dụng cùng bộ: [`AGVC_MoPhongBaoTriSA`](../AGVC_MoPhongBaoTriSA) (bảo trì SkyAir), [`AGVC_MoPhongLapDatRA`](../AGVC_MoPhongLapDatRA) (lắp đặt Room Air).
