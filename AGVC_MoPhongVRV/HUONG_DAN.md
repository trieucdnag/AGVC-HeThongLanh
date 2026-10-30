# AGVC_MoPhongVRV – Mô phỏng hoạt động hệ thống điều hòa không khí trung tâm VRV

Tác giả: ThS. Lê Vĩnh Triều – Bộ môn Điện lạnh, Khoa Điện, Trường Cao đẳng nghề An Giang

![](../docs/images/sodo_mophong_vrv.png)

Ứng dụng mô phỏng **theo thời gian (12–48 giờ)** một hệ **VRV kiểu Daikin VRV IV thu hồi nhiệt** phục vụ tòa nhà 3 tầng:
dàn nóng **30 HP** (mô-đun 14 HP + 16 HP, máy nén inverter), hệ **3 ống + hộp BS** (BS1, BS2 6 cổng; BS3 4 cổng),
**14 dàn lạnh – mỗi kiểu dàn lạnh một dàn**, môi chất **R410A**. Mỗi dàn lạnh có remote riêng (bật/tắt, Auto/Lạnh/Sưởi,
nhiệt độ đặt, lịch chạy).

Kết quả được phát lại trên sơ đồ mặt cắt tòa nhà (nút ▶, tua, tăng tốc ×60…×3600, nhảy tới sự kiện kế tiếp): dòng môi chất
trong 3 ống chính, ống nhánh và ống tới từng dàn, gió thổi ra (xanh = lạnh, đỏ = sưởi), màn hình remote từng phòng,
đồng hồ áp suất, cân bằng nhiệt, đồ thị lgP-h, biểu đồ diễn biến; bấm vào một phòng để xem chi tiết dàn lạnh.

## Chạy trên máy

```bash
cd AGVC_MoPhongVRV
python -m venv .venv
# Windows: .venv\Scripts\activate      macOS: source .venv/bin/activate
pip install -r requirements.txt
python -m streamlit run app.py
```

Không dùng MQTT, không cần `config.json` hay Secrets. Python 3.12. Lần chạy đầu mất khoảng 5–10 giây để dựng bảng tính chất R410A.

## Streamlit Community Cloud

| Ô | Giá trị |
|---|---|
| Repository | `trieucdnag/AGVC-HeThongLanh` |
| Branch | `main` |
| Main file path | `AGVC_MoPhongVRV/app.py` |
| App URL (gợi ý) | `agvc-vrv` |
| Python version | 3.12 |

## 14 kiểu dàn lạnh

| Dàn | Mã dòng | Kiểu | Phòng |
|---|---|---|---|
| 1 | FXFQ 71 | Cassette âm trần thổi tròn 4 hướng | Sảnh chính |
| 2 | FXUQ 71 | Áp trần 4 hướng | Phòng chờ |
| 3 | FXMQ 100 | Nối ống gió áp suất tĩnh cao | Nhà hàng |
| 4 | FXHQ 50 | Áp trần thổi xa | Phòng ăn nhân viên |
| 5 | FXMQ-MF 125 | Xử lý gió tươi (100 % gió ngoài) | Cấp gió tươi tầng 1 |
| 6 | FXSQ 63 | Nối ống gió áp suất tĩnh trung bình | Văn phòng mở |
| 7 | FXZQ 32 | Cassette 4 hướng 600×600 | Phòng họp |
| 8 | FXDQ 32 | Nối ống gió mỏng | Phòng giám đốc |
| 9 | FXCQ 40 | Cassette 2 hướng | Phòng kế toán |
| 10 | FXAQ 25 | Treo tường | Phòng máy chủ (chạy 24 h, chỉ làm lạnh) |
| 11 | FXNQ 32 | Đặt sàn giấu tường | Phòng nghỉ (24 h) |
| 12 | FXLQ 32 | Đặt sàn | Thư viện |
| 13 | FXEQ 25 | Cassette 1 hướng | Hành lang |
| 14 | FXKQ 40 | Cassette góc | Phòng góc |

Tổng chỉ số 738 / 750 → tỉ lệ kết nối 98,4 % (giới hạn 50–100 % khi có dàn xử lý gió tươi).

## Chức năng điều khiển được mô phỏng

| Nhóm | Nội dung |
|---|---|
| Hộp BS | Nối ống gas của từng dàn với ống hút (làm lạnh) hoặc ống gas cao áp (sưởi); chuyển chế độ mất 3 phút |
| Thu hồi nhiệt | Lạnh chính / sưởi chính: dàn nóng làm dàn ngưng hoặc dàn bay hơi, chỉ thải/nhận phần chênh lệch |
| Máy nén inverter | Bám Te (lạnh chính) hoặc Tc (sưởi chính), 20–110 Hz, ghép/bớt mô-đun theo tần số, luân phiên theo giờ chạy |
| VRT | Tự nâng Te mục tiêu tới +5 K khi các phòng đã gần đạt nhiệt độ |
| Quạt dàn nóng | Bám áp suất còn lại; quạt dừng + cô lập bớt dàn ở tải nhỏ |
| Tải rất nhỏ | Van bypass gas nóng (kèm phun lỏng), vẫn thừa thì dừng máy nén tạm |
| Dàn lạnh | Thermostat ±0,5 K, quạt H/M/L/LL, EEV 2000 xung giữ SH ≈ 5 K (lạnh) / SC ≈ 5 K (sưởi), khởi động nóng, Auto đổi chế độ |
| Hồi dầu | Mỗi 4 giờ máy nén chạy, 6 phút |
| Xả đá dàn nóng | Khi sưởi trời lạnh: đảo chu trình 5–10 phút, dàn sưởi dừng quạt, khởi động nóng lại |
| Bảo vệ | Giới hạn tần số theo Tc, đầu đẩy, chống đóng băng dàn lạnh; E3, F3, E4 tự phục hồi, 3 lần/60 phút thì khóa |

## Sự cố (15 kịch bản) và mã lỗi

| Nhóm | Sự cố | Mã |
|---|---|---|
| Môi chất | Thiếu gas, dư gas | U0 |
| Dàn nóng | Dàn nóng bẩn, hỏng quạt mô-đun 1, máy nén mô-đun 2 kẹt | E3 (nặng), E7, E5 |
| Dàn lạnh (chọn dàn) | Tắc ống thoát nước, hỏng quạt, hỏng cảm biến ống lỏng, lỗi truyền tín hiệu | A3, A6, C4, U4 |
| Dàn lạnh (chọn dàn) | Cảm biến gió hồi lệch, EEV kẹt gần đóng, EEV kẹt mở, lưới lọc bẩn | – |
| Hộp BS | Van điện từ không cấp gas nóng (chỉ thấy khi sưởi) | – |

**Chế độ kiểm tra:** bấm «Tạo sự cố ngẫu nhiên» – chương trình chọn sự cố, mức độ, dàn lạnh và thời điểm, ẩn tên sự cố;
sinh viên phát lại diễn biến, quan sát rồi chọn chẩn đoán và bấm «Kiểm tra đáp án».

## Kiểm tra thiết kế

Thẻ «📐 Kiểm tra thiết kế» cho sửa chiều dài từng đoạn ống (ống chính, ống đứng, nhánh tới hộp BS, hộp BS → dàn lạnh) và chênh
cao. Chương trình:

- chọn kích thước 3 ống theo tổng chỉ số phía sau, 2 ống từ hộp BS tới dàn theo chỉ số dàn;
- kiểm tra tỉ lệ kết nối, công suất dàn gió tươi, chiều dài thực / tương đương ống xa nhất, tổng chiều dài, REFNET đầu tiên →
  dàn xa nhất, chênh cao dàn nóng – dàn lạnh và giữa các dàn lạnh, chiều dài hộp BS → dàn, số cổng hộp BS;
- tính **lượng gas nạp bổ sung** theo chiều dài ống lỏng (kg/m theo đường kính) và tổng lượng gas;
- tính hệ số giảm năng suất theo chiều dài tương đương – đưa vào mô phỏng.

## Cấu trúc mã nguồn

| File | Nội dung |
|---|---|
| `app.py` | Giao diện Streamlit: thanh bên, bảng cài đặt dàn lạnh, chỉ số, sơ đồ, các thẻ |
| `core/thiet_bi.py` | Danh mục kiểu dàn, phòng, hộp BS, dàn nóng, bảng chọn ống, kiểm tra thiết kế |
| `core/tinh_chat.py` | Tính chất R410A (CoolProp → đa thức) |
| `core/mo_hinh.py` | Mô hình máy nén, dàn lạnh (bay hơi/ngưng tụ), dàn nóng, giải cân bằng Te – Tc |
| `core/mo_phong.py` | Vòng mô phỏng theo thời gian, bộ điều khiển VRV, bảo vệ, mã lỗi, nhiệt độ phòng |
| `core/su_co.py` | Danh mục sự cố, dấu hiệu, cách kiểm tra – xử lý |
| `core/so_do.py`, `core/so_do_template.html` | Sơ đồ hoạt cảnh (SVG + JavaScript) |

## Lưu ý

Thông số thiết bị, bảng chọn ống, giới hạn chiều dài, hệ số gas bổ sung, ngưỡng điều khiển và mã lỗi là **giá trị điển hình
cho giảng dạy**; khi thiết kế, lắp đặt, sửa chữa thực tế phải đối chiếu Engineering Data, Installation Manual và Service Manual
của đúng model. Kết quả mô phỏng đúng xu hướng, gần đúng về trị số.
