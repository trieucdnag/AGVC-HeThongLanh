# AGVC_MoPhongAC_Inverter – Mô phỏng hoạt động máy điều hòa không khí Inverter (van tiết lưu điện tử EEV)

Tác giả: ThS. Lê Vĩnh Triều – Bộ môn Điện lạnh, Khoa Điện, Trường Cao đẳng nghề An Giang

![](../docs/images/sodo_mophong_ac_inverter.png)

Ứng dụng mô phỏng hệ thống lạnh một cấp nén hơi dùng van tiết lưu điện tử (EEV). Sơ đồ hoạt cảnh thể hiện dòng môi chất theo pha, máy nén rôto, quạt dàn nóng, quạt dàn lạnh, van EEV, mắt ga, phin lọc và bộ đồng hồ nạp gas. Kèm đồ thị lgP-h, bảng điểm trạng thái, 8 kịch bản sự cố và chế độ kiểm tra chẩn đoán cho sinh viên.

Ứng dụng **không dùng MQTT**, không cần `config.json` hay Secrets.

## Remote điều khiển

Bên phải sơ đồ có **remote hồng ngoại** của máy Inverter. Nhấn phím bất kỳ, hệ thống chuyển sang chế độ vận hành **Auto**
(bộ điều khiển tự chọn tần số máy nén, quạt, số xung EEV theo nhiệt độ phòng và cài đặt trên remote):

| Phím | Chức năng trong mô phỏng |
|---|---|
| ON/OFF | Bật / tắt máy |
| MODE | COOL (làm lạnh) → DRY (hút ẩm: tần số ≤ 45 Hz, quạt dàn lạnh 40 %) → FAN (chỉ chạy quạt) |
| TEMP ▲▼ | Nhiệt độ cài đặt 16 – 30 °C |
| FAN | Auto (60 – 100 % theo Δt) → Thấp 55 % → Vừa 75 % → Cao 100 % |
| TURBO | Chỉ ở COOL: chạy tần số cao nhất 100 Hz, quạt cao nhất |
| ECO | Giới hạn tần số máy nén ≤ 70 Hz |
| SLEEP | Nhiệt độ cài đặt hiệu lực + 1 K (giai đoạn sau 1 giờ), quạt thấp |
| SWING | Đảo gió (không ảnh hưởng mô hình) |

Trạng thái remote hiển thị trên sơ đồ, ở thanh bên và trong nhật ký điều khiển (cột «Remote»). Mô hình tính trạng thái xác lập,
không có trục thời gian nên không có hẹn giờ; mô phỏng theo thời gian có hẹn giờ ở ứng dụng `AGVC_MoPhongAC_Non_Inverter`.

## Sơ đồ mạch điện

Chọn **⚡ Sơ đồ mạch điện** phía trên khung sơ đồ (chọn **❄️ Sơ đồ hệ thống lạnh** để quay lại). Sơ đồ thể hiện cùng trạng thái
vận hành đang mô phỏng:

![](../docs/images/mach_dien_ac_inverter.png)

| Khối | Nội dung hiển thị |
|---|---|
| Bo mạch dàn lạnh | Aptomat, cầu chì F1, nguồn xung 12 V / 5 V, chỉnh lưu DC 310 V cho quạt DC, MCU dàn lạnh, **rơ-le cấp nguồn dàn nóng**, cảm biến TH phòng, TH dàn (điện áp, điện trở NTC), bo hiển thị – mắt nhận IR, motor đảo gió, quạt dàn lạnh DC (lệnh Vsp) |
| Dây liên kết | 1 (L), 2 (N), 3 (S – truyền thông nối tiếp giữa hai MCU), ⏚; dòng dây 1 (ampe kìm), điện áp 1–2 |
| Bo mạch dàn nóng | Cầu chì F2, lọc nhiễu EMI, PTC + rơ-le RY-PTC hạn dòng nạp tụ, cầu chỉnh lưu, cuộn kháng + **PFC**, tụ lọc **DC bus** (≈ 305 V khi chờ, 330 – 385 V khi PFC hoạt động), **IPM 6 IGBT** nghịch lưu ra 3 pha U-V-W (tần số, điện áp, dòng mỗi pha) cho **máy nén BLDC**, nguồn xung 15 / 12 / 5 V, MCU dàn nóng (PWM 6 kênh, EEV, quạt, bảo vệ) |
| Ngoại vi dàn nóng | Cảm biến ngoài trời, dàn ngưng, đầu đẩy TD, ống hút; công tắc HP, LP; van EEV (số xung); van 4 ngả (không cấp điện khi làm lạnh); quạt dàn nóng DC |

Dây có điện đổi màu (AC-L đỏ, AC-N xanh, DC bus hồng, 15 / 12 V cam, 5 V xanh lá, không điện xám); vạch chạy thể hiện chiều và
độ lớn dòng điện; đường nét đứt xanh: tín hiệu điều khiển, truyền thông. Remote OFF hoặc chế độ QUẠT: rơ-le nguồn dàn nóng mở,
toàn bộ bo mạch dàn nóng mất điện; thermo-OFF hoặc bảo vệ áp thấp: dàn nóng vẫn có điện nhưng IPM không phát xung.

## Chạy trên máy

**Windows**
```bat
cd AGVC_MoPhongAC_Inverter
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python -m streamlit run app.py
```

**macOS**
```bash
cd AGVC_MoPhongAC_Inverter
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m streamlit run app.py
```

Nên dùng Python 3.12. Trình chiếu cho sinh viên trong mạng LAN: thêm `--server.address 0.0.0.0` và mở địa chỉ *Network URL* hiển thị trong cửa sổ lệnh.

## Streamlit Community Cloud

| Ô | Giá trị |
|---|---|
| Repository | `trieucdnag/AGVC-HeThongLanh` |
| Branch | `main` |
| Main file path | `AGVC_MoPhongAC_Inverter/app.py` |
| App URL (gợi ý) | `agvc-mophong` |
| Python version (Advanced settings) | 3.12 |
| Secrets | để trống |

## Điều khiển

| Nhóm | Thông số |
|---|---|
| Cấu hình | Môi chất R32 / R410A / R22; năng suất 9.000–24.000 BTU/h; đơn vị áp suất; nền sơ đồ trắng (mặc định) hoặc đen |
| Vận hành – Manual | Chạy/dừng máy nén, tần số 15–100 Hz, tốc độ quạt dàn nóng, quạt dàn lạnh, nhiệt độ phòng, ngoài trời |
| Vận hành – Auto | Như điều khiển bằng remote: bật/tắt, nhiệt độ phòng cài đặt (mặc định 24 °C), nhiệt độ trong phòng – gió hồi, nhiệt độ ngoài trời. Bộ điều khiển chọn tần số máy nén theo Δt = phòng − cài đặt (Δt ≤ 0: 20 Hz giữ nhiệt; tăng tuyến tính đến 100 Hz khi Δt ≥ 4 K; Δt ≤ −1 K: thermo-OFF), quạt dàn lạnh 60–100 % theo Δt, quạt dàn nóng theo tần số và nhiệt độ ngoài trời, EEV Auto |
| Cảm biến | TH dàn (giữa dàn lạnh), TH hút (ống hút), TH lỏng (gas lỏng trước van tiết lưu), TD (đầu đẩy), nhiệt độ phòng (gió hồi) |
| Van EEV – Manual | Người vận hành đặt 0–450 xung = 0–4,5 vòng kim van (100 xung/vòng). Dưới 30 xung van đóng kín; 270 xung là điểm định mức (SH ≈ 6 K) |
| Van EEV – Auto | Bộ điều khiển tự tính số xung: xung tiền định theo tần số máy nén, nhiệt độ phòng, ngoài trời + hiệu chỉnh giữ độ quá nhiệt mục tiêu (cảm biến TH dàn, TH hút) + mở thêm van khi nhiệt độ đầu đẩy (cảm biến TD) vượt ngưỡng. Giới hạn 50–450 xung; máy nén dừng thì về vị trí chờ 200 xung |
| Sự cố | Thiếu gas, dư gas, dàn nóng bẩn, quạt dàn nóng hỏng, nghẹt van/phin lọc, dàn lạnh bẩn, quạt dàn lạnh yếu, máy nén yếu |
| Kiểm tra | Tạo sự cố ngẫu nhiên, ẩn nguyên nhân; sinh viên chọn chẩn đoán và kiểm tra đáp án |
| Nhật ký điều khiển | Tab «📜 Nhật ký điều khiển»: diễn giải từng quyết định của bộ điều khiển (công thức, số liệu); tự ghi mỗi khi thay đổi chế độ, thông số, tình trạng thiết bị (tối đa 500 bản ghi); tải CSV (Excel) hoặc TXT |

## Cấu trúc mã

```
app.py                      Giao diện Streamlit
core/mo_hinh.py             Mô hình nhiệt động tựa ổn định (CoolProp + scipy)
core/so_do.py               Chuyển kết quả tính sang dữ liệu cho sơ đồ
core/so_do_template.html    Sơ đồ SVG + hoạt cảnh JavaScript
core/nhat_ky.py             Diễn giải quyết định điều khiển, nhật ký CSV/TXT
```

Các hằng số van EEV (`XUNG_MAX`, `XUNG_CHET`, `XUNG_DM`) và ngưỡng bảo vệ (`TD_BAO_VE`, `hp_trip`, `lp_trip`) đặt ở đầu `core/mo_hinh.py`.

## Giới hạn mô hình

Mô hình tựa ổn định: bỏ qua tổn thất áp trên ống và dàn, ẩn nhiệt dàn lạnh tính gần đúng qua SHR = 0,75, không mô phỏng quá trình quá độ (khởi động, hồi dầu, phân bố gas khi dừng). Kết quả đúng xu hướng, gần đúng về trị số; dùng cho giảng dạy.
