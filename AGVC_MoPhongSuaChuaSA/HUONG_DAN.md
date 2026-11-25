# AGVC_MoPhongSuaChuaSA – Mô phỏng sửa chữa máy điều hòa SkyAir

**Tác giả:** ThS. Lê Vĩnh Triều – Trưởng bộ môn Điện lạnh, Khoa Điện, Trường Cao đẳng nghề An Giang

![](../docs/images/sua_chua_sa_menu.png)

Ứng dụng thực hành **chẩn đoán và sửa chữa máy điều hòa thương mại SkyAir** theo **tài liệu đào tạo sửa chữa máy Sky Air của Daikin
Việt Nam (Training Department, khóa 2 ngày)**: sơ đồ chẩn đoán 9 bước, chu trình lạnh khi sự cố, đồng hồ ga, remote BRC1C61, PCB dàn
nóng, mã lỗi, chẩn đoán chi tiết **A3** và **E4**. Nhóm tiêu chí sửa chữa A3 bám theo các mục trừ điểm của **«Phiếu đánh giá thực hành
sửa chữa – mã lỗi A3»**. Tình trạng máy và nguyên nhân sự cố được chọn **ngẫu nhiên** mỗi lần làm. Chấm điểm tự động theo
**29 tiêu chí – 100 điểm**, quy về thang 10. Chạy hoàn toàn trong trình duyệt, không cần Internet.

> Bộ tiêu chí và điểm do Bộ môn Điện lạnh xây dựng từ tài liệu; có thể chỉnh trong `tools/mods_sc.js` (biến `D`).

## Chạy trên máy

```bash
cd AGVC_MoPhongSuaChuaSA
python -m venv .venv
# Windows: .venv\Scripts\activate      macOS: source .venv/bin/activate
pip install -r requirements.txt
python -m streamlit run app.py --server.port 8535
```

Cũng có thể mở thẳng `sua_chua_sa.html` bằng trình duyệt, không cần Python.

## Streamlit Community Cloud

| Ô | Giá trị |
|---|---|
| Repository | `trieucdnag/AGVC-HeThongLanh` |
| Branch | `main` |
| Main file path | `AGVC_MoPhongSuaChuaSA/app.py` |
| App URL (gợi ý) | `agvc-sua-chua-sa` |
| Python version | 3.12 |

## Các bài mô phỏng

| Bài | Nội dung mô phỏng | Tiêu chí |
|---|---|---|
| 1 | Bảo hộ, dụng cụ; **bước 1** xác nhận ban đầu; **bước 2** kiểm tra sơ bộ (mã lỗi, CB cùng khách hàng, model – seri, nhãn ga, van chặn, quẩn gió, nhiệt độ ngoài trời); **bước 3** nguồn điện (tắt CB – biển báo, siết đầu nối, đo cách điện đủ 3 chân > 1 MΩ, điện áp ± 10 %) | 1 – 5 |
| 2 | Kết nối đồng hồ ga (kim 0, 2 mỏ lết, van an toàn, hút chân không dây); **áp suất khi dừng máy** so với áp suất bão hòa theo nhiệt độ ngoài trời; đo thông số (gió dàn lạnh ≥ 4 điểm); **tính T<sub>c</sub>, T<sub>e</sub>, SH, SC** (bảng bão hòa R410A kèm theo); **chẩn đoán 1 trong 7 tình trạng ngẫu nhiên** – bình thường, thiếu ga, dư ga, ngưng tụ không đủ, bay hơi không đủ, máy nén yếu bơm, khí không ngưng; tháo đồng hồ ga | 6 – 11 |
| 3 | Ghi – trả cài đặt khách hàng; BRC1C61: mã sự cố, lịch sử lỗi (mã 40), **dữ liệu cảm biến (mã 41) – tìm cảm biến lỗi ngẫu nhiên**; ý nghĩa 4 mã lỗi ngẫu nhiên; **thu hồi ga** (BS1 model 50/60/71, BS4 model 100/125/140); **chạy khẩn cấp** (SS1 = EMG, DS1-1 = ON, DS1-2 = COOL, remote 88) | 12 – 17 |
| 4 | **Sửa chữa A3** theo phiếu đánh giá: mũ, bạt, mặt nạ – lưới lọc, nắp hộp điện; giắc X25A – X15A, chạy lại quan sát bơm, mực nước; thông mạch phao; chạy khẩn cấp đo X25A (13 V DC); xác định thiết bị (**bơm / phao / PCB / đường ống – ngẫu nhiên**); tắt nguồn, hộp điều khiển lên bạt, xả đáy trước khi tháo máng; thay thế (dây, dây rút, không siết quá lực, không rơi ốc); kiểm tra hoạt động, ngoại quan | 18 – 24 |
| 5 | **Chẩn đoán E4** – lưu trình 3 bước: van chặn; cảm biến R3T (đo điện trở so bảng); áp suất thấp thật?; 7 mục kiểm tra mạch ga – **7 nguyên nhân ngẫu nhiên**: van chặn đóng, R3T hỏng, bay hơi kém (bẩn, quạt), nghẹt EEV, ống gập, thiếu ga, PCB báo sai | 25 – 27 |
| 6 | **Kiểm tra lý thuyết** 25 câu ngẫu nhiên từ ngân hàng ôn tập 127 câu (9 bài), 30 phút | 25 câu × 4 điểm |
| Thi | **Chẩn đoán toàn diện – mã lỗi A3**: 18 công việc theo sơ đồ 9 bước (chuẩn bị – sơ bộ – nguồn – mã lỗi – sửa A3 – kiểm tra hoạt động dàn nóng: đồng hồ ga, đo, tính, chẩn đoán – tháo đồng hồ ga – báo cáo), 60 phút, không gợi ý | 20 tiêu chí |

Mỗi bài có chế độ **Luyện tập** (gợi ý, giải thích lỗi) và **Kiểm tra** (không gợi ý). Sau khi nộp bài: bảng đánh giá chi tiết,
**Làm lại**, **In / lưu PDF**; kết quả lưu trong lịch sử trên trình duyệt. Khi nhúng vào LMS dạng gói SCORM 1.2, điểm được gửi về sổ điểm.

![](../docs/images/sua_chua_sa_do_thong_so.png)

![](../docs/images/sua_chua_sa_a3.png)

> Số liệu đo trong bài 2 và bài thi là số liệu mô phỏng (R410A, áp suất đồng hồ) dựng theo xu hướng bảng «Chu trình lạnh khi sự cố»
> và bảng TỔNG HỢP của tài liệu – dùng để luyện kỹ năng tính và nhận định, không phải số liệu kỹ thuật của một model cụ thể.

## Cấu trúc mã nguồn

| File | Nội dung |
|---|---|
| `app.py` | Ứng dụng Streamlit, hiển thị `sua_chua_sa.html` |
| `sua_chua_sa.html` | Trang dựng sẵn (tạo bằng `tools/build.py`) |
| `tools/template.html` | Khung trang: danh mục bài, lịch sử, bảng tiêu chí |
| `tools/core.js`, `scenes.js`, `scenes_sa.js`, `scenes_bt.js`, `sim.css` | Bộ máy mô phỏng và hình vẽ dùng chung với `AGVC_MoPhongBaoTriSA` |
| `tools/sat_sc.js` | Bảng áp suất bão hòa R410A (áp suất đồng hồ, MPa) |
| `tools/scenes_sc.js` | Hình vẽ: chu trình – đồng hồ ga – thông số, sự cố A3 (máng, phao, bơm, PCB), sự cố E4, PCB dàn nóng |
| `tools/bank_sc.js` | Ngân hàng câu hỏi ôn tập 9 bài (127 câu) |
| `tools/mods_sc.js` | 29 tiêu chí và định nghĩa các bài |

Dựng lại trang sau khi sửa mã: `cd AGVC_MoPhongSuaChuaSA/tools && python build.py`.

Ứng dụng cùng bộ: [`AGVC_MoPhongBaoTriSA`](../AGVC_MoPhongBaoTriSA) (bảo trì SkyAir), [`AGVC_MoPhongLapDatSA`](../AGVC_MoPhongLapDatSA) (lắp đặt SkyAir).
