# AGVC_MoPhongVRV – Mô phỏng hoạt động hệ thống điều hòa không khí trung tâm VRV

Tác giả: ThS. Lê Vĩnh Triều – Bộ môn Điện lạnh, Khoa Điện, Trường Cao đẳng nghề An Giang

![](../docs/images/sodo_mophong_vrv.png)

Ứng dụng mô phỏng **theo thời gian (12–48 giờ)** một hệ **VRV kiểu Daikin VRV IV bơm nhiệt** phục vụ tòa nhà 3 tầng:
dàn nóng **30 HP** (mô-đun 14 HP + 16 HP, máy nén inverter), hệ **2 ống** (ống gas + ống lỏng) chia cho mỗi tầng bằng một
**REFNET header**, **14 dàn lạnh – mỗi kiểu dàn lạnh một dàn**, môi chất **R410A**. Mọi dàn chạy cùng một chế độ của hệ thống. Mỗi dàn lạnh có remote riêng (bật/tắt, Auto/Lạnh/Sưởi,
nhiệt độ đặt, lịch chạy).

Kết quả được phát lại trên sơ đồ mặt cắt tòa nhà (nút ▶, tua, tăng tốc ×60…×3600, nhảy tới sự kiện kế tiếp): dòng môi chất
trong 2 ống chính, ống nhánh và ống tới từng dàn, gió thổi ra (xanh = lạnh, đỏ = sưởi), màn hình remote từng phòng,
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
| 10 | FXAQ 25 | Treo tường | Phòng bảo vệ (chạy 24 h) |
| 11 | FXNQ 32 | Đặt sàn giấu tường | Phòng nghỉ (24 h) |
| 12 | FXLQ 32 | Đặt sàn | Thư viện |
| 13 | FXEQ 25 | Cassette 1 hướng | Hành lang |
| 14 | FXKQ 40 | Cassette góc | Phòng góc |

Tổng chỉ số 738 / 750 → tỉ lệ kết nối 98,4 % (giới hạn 50–100 % khi có dàn xử lý gió tươi).

## Chức năng điều khiển được mô phỏng

| Nhóm | Nội dung |
|---|---|
| Chọn chế độ hệ thống | Tự động theo nhu cầu (bộ điều khiển trung tâm), theo remote dàn chủ, hoặc công tắc chọn chế độ LẠNH/SƯỞI |
| Đổi chế độ | Máy nén dừng, đảo van 4 ngả, cân bằng áp suất 3 phút; tự động giữ chế độ tối thiểu 60 phút |
| Xung đột chế độ | Dàn đặt cố định Lạnh/Sưởi khác chế độ hệ thống chỉ chạy quạt, remote báo XUNG ĐỘT |
| Máy nén inverter | Bám Te (làm lạnh) hoặc Tc (sưởi), 20–110 Hz, ghép/bớt mô-đun theo tần số, luân phiên theo giờ chạy |
| VRT | Tự nâng Te mục tiêu tới +5 K khi các phòng đã gần đạt nhiệt độ |
| Quạt dàn nóng | Bám áp suất còn lại; quạt dừng + cô lập bớt dàn ở tải nhỏ |
| Tải rất nhỏ | Van bypass gas nóng (kèm phun lỏng), vẫn thừa thì dừng máy nén tạm |
| Dàn lạnh | Thermostat ±0,5 K, quạt H/M/L/LL, EEV 2000 xung giữ SH ≈ 5 K (lạnh) / SC ≈ 5 K (sưởi), khởi động nóng |
| Hồi dầu | Mỗi 4 giờ máy nén chạy, 6 phút |
| Xả đá dàn nóng | Khi sưởi trời lạnh: đảo chu trình 5–10 phút, dàn sưởi dừng quạt, khởi động nóng lại |
| Bảo vệ | Giới hạn tần số theo Tc, đầu đẩy, chống đóng băng dàn lạnh; E3, F3, E4 tự phục hồi, 3 lần/60 phút thì khóa |

## Bộ điều khiển trung tâm (kiểu intelligent Touch Manager)

Khung **🖥️ Bộ điều khiển trung tâm** (trên sơ đồ) mô phỏng màn hình điều khiển trung tâm trên máy tính. **Đồng hồ bộ điều
khiển** chọn thời điểm đang xem và ra lệnh (nút −15 phút, +15 phút, +1 giờ, +3 giờ). Mỗi lệnh được ghi kèm thời điểm, mô phỏng
tính lại và sơ đồ phát tiếp từ đúng thời điểm đó – như đang vận hành hệ thống thật.

| Thẻ | Chức năng |
|---|---|
| Giám sát & ra lệnh | Ô trạng thái 14 dàn theo tầng (nhiệt độ phòng, nhiệt độ đặt, chế độ, đang chạy / tắt / lỗi / dừng khẩn, 🔒 remote bị khóa). Đối tượng: tất cả, từng tầng hoặc chọn dàn. Lệnh: **BẬT, TẮT, chế độ, nhiệt độ đặt**; **khóa remote** (bật/tắt, chế độ, nhiệt độ); **giới hạn nhiệt độ đặt** (làm lạnh ≥, sưởi ≤); **setback** ngoài giờ (dàn đang tắt tự chạy khi phòng vượt ngưỡng); **hạn chế công suất** dàn nóng 70 % / 40 % công suất điện định mức; **DỪNG KHẨN CẤP** (tín hiệu báo cháy – mọi dàn dừng, remote vô hiệu) và hủy dừng khẩn |
| Điện năng từng dàn | Phân bổ điện dàn nóng cho từng dàn theo nhiệt lượng trao đổi (tương tự PPD) + điện quạt dàn lạnh; tiền điện theo đơn giá; biểu đồ theo dàn, theo giờ và tầng; xuất CSV, Excel |
| Lỗi & thông báo | Lịch sử lỗi tới thời điểm đồng hồ (phát sinh, khôi phục, thời lượng, thiết bị, mã), chuông thông báo lỗi đang tồn tại, nút xác nhận |
| Nhật ký lệnh | Danh sách lệnh đã gửi, hủy lệnh vừa gửi, xóa tất cả; phản hồi của hệ thống và thao tác remote của người dùng (kể cả thao tác bị khóa) |

Thanh bên → **Người dùng remote**: «Đặt hợp lý, tắt đúng giờ» hoặc «Lãng phí» – sau khi bật 30 phút, người dùng dàn 6, 8, 9, 14
đặt 20–21 °C (làm lạnh) / 28 °C (sưởi), dàn 7, 12 quên tắt khi hết giờ. Bài thực hành gợi ý: chạy mùa hè ở chế độ «Lãng phí»,
ghi điện năng; sau đó dùng trung tâm khóa nhiệt độ remote, giới hạn làm lạnh ≥ 25 °C lúc 0 giờ và TẮT tất cả lúc 19 giờ – so
sánh điện năng (≈ 186 → 125 kWh/ngày).

## Sự cố (15 kịch bản) và mã lỗi

| Nhóm | Sự cố | Mã |
|---|---|---|
| Môi chất | Thiếu gas, dư gas | U0 |
| Dàn nóng | Dàn nóng bẩn, hỏng quạt mô-đun 1, máy nén mô-đun 2 kẹt, van 4 ngả kẹt (chỉ thấy khi sưởi) | E3 (nặng), E7, E5 |
| Dàn lạnh (chọn dàn) | Tắc ống thoát nước, hỏng quạt, hỏng cảm biến ống lỏng, lỗi truyền tín hiệu | A3, A6, C4, U4 |
| Dàn lạnh (chọn dàn) | Cảm biến gió hồi lệch, EEV kẹt gần đóng, EEV kẹt mở, lưới lọc bẩn | – |

**Chế độ kiểm tra:** bấm «Tạo sự cố ngẫu nhiên» – chương trình chọn sự cố, mức độ, dàn lạnh và thời điểm, ẩn tên sự cố;
sinh viên phát lại diễn biến, quan sát rồi chọn chẩn đoán và bấm «Kiểm tra đáp án».

## Kiểm tra thiết kế

Thẻ «📐 Kiểm tra thiết kế» cho sửa chiều dài từng đoạn ống (ống chính, ống đứng, nhánh tới REFNET header, header → dàn lạnh)
và chênh cao. Chương trình:

- chọn kích thước ống gas và ống lỏng theo tổng chỉ số dàn lạnh phía sau mỗi đoạn, ống tới từng dàn theo chỉ số dàn;
- kiểm tra tỉ lệ kết nối, công suất dàn gió tươi, chiều dài thực / tương đương ống xa nhất, tổng chiều dài, REFNET đầu tiên →
  dàn xa nhất, chênh cao dàn nóng – dàn lạnh và giữa các dàn lạnh, số nhánh mỗi header;
- tính **lượng gas nạp bổ sung** theo chiều dài ống lỏng (kg/m theo đường kính) và tổng lượng gas;
- tính hệ số giảm năng suất theo chiều dài tương đương – đưa vào mô phỏng.

## Cấu trúc mã nguồn

| File | Nội dung |
|---|---|
| `app.py` | Giao diện Streamlit: thanh bên, bảng cài đặt dàn lạnh, chỉ số, sơ đồ, các thẻ |
| `core/thiet_bi.py` | Danh mục kiểu dàn, phòng, REFNET header, dàn nóng, bảng chọn ống, kiểm tra thiết kế |
| `core/tinh_chat.py` | Tính chất R410A (CoolProp → đa thức) |
| `core/mo_hinh.py` | Mô hình máy nén, dàn lạnh (bay hơi/ngưng tụ), dàn nóng, giải cân bằng Te – Tc |
| `core/mo_phong.py` | Vòng mô phỏng theo thời gian, bộ điều khiển VRV, bảo vệ, mã lỗi, nhiệt độ phòng |
| `core/su_co.py` | Danh mục sự cố, dấu hiệu, cách kiểm tra – xử lý |
| `core/so_do.py`, `core/so_do_template.html` | Sơ đồ hoạt cảnh (SVG + JavaScript) |

## Lưu ý

Thông số thiết bị, bảng chọn ống, giới hạn chiều dài, hệ số gas bổ sung, ngưỡng điều khiển và mã lỗi là **giá trị điển hình
cho giảng dạy**; khi thiết kế, lắp đặt, sửa chữa thực tế phải đối chiếu Engineering Data, Installation Manual và Service Manual
của đúng model. Kết quả mô phỏng đúng xu hướng, gần đúng về trị số.
