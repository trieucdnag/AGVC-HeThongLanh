# AGVC_MoPhongKhoLanh – Mô phỏng hoạt động hệ thống lạnh kho mát – kho đông

Tác giả: ThS. Lê Vĩnh Triều – Bộ môn Điện lạnh, Khoa Điện, Trường Cao đẳng nghề An Giang

![](../docs/images/sodo_mophong_kholanh.png)

Ứng dụng mô phỏng **theo thời gian (6–48 giờ)** một hệ thống lạnh dùng **cụm 3 máy nén piston nửa kín ghép song song**
(tối đa 2 máy chạy, 1 máy dự phòng), môi chất **R404A**, cấp lạnh cho **1 kho mát** (≈ +2 °C, có van điều áp bay hơi EPR)
và **1 kho đông** (≈ −20 °C, có van một chiều). Van tiết lưu chọn được **TXV** hoặc **EEV (Auto/Manual)**.

Kết quả được phát lại trên sơ đồ hoạt cảnh (nút ▶, tua, tăng tốc ×60…×3600, nhảy tới sự kiện kế tiếp), kèm đồ thị lgP-h
tại thời điểm đang xem, biểu đồ diễn biến, thống kê giờ chạy, nhật ký sự kiện, 13 sự cố và chế độ kiểm tra.

## Chạy trên máy

```bash
cd AGVC_MoPhongKhoLanh
python -m venv .venv
# Windows: .venv\Scripts\activate      macOS: source .venv/bin/activate
pip install -r requirements.txt
python -m streamlit run app.py
```

Không dùng MQTT, không cần `config.json` hay Secrets. Python 3.12.

## Streamlit Community Cloud

| Ô | Giá trị |
|---|---|
| Repository | `trieucdnag/AGVC-HeThongLanh` |
| Branch | `main` |
| Main file path | `AGVC_MoPhongKhoLanh/app.py` |
| App URL (gợi ý) | `agvc-kholanh` |
| Python version | 3.12 |

## Chức năng điều khiển được mô phỏng

| Nhóm | Nội dung |
|---|---|
| Thermostat – van điện từ | Mở van khi t kho ≥ đặt + vi sai, đóng khi t kho ≤ đặt; quạt dàn chạy liên tục |
| Pump-down | Van điện từ đóng → máy nén hút hết gas trong dàn → áp suất hút chạm ngưỡng ngắt → cụm máy nén dừng |
| Cụm máy nén | Điều khiển theo áp suất hút với vùng trung tính, trễ tăng/giảm cấp, thời gian chạy/nghỉ tối thiểu; luân phiên theo giờ chạy hoặc cố định máy dự phòng; khóa bảo trì từng máy |
| Hai nhiệt độ bay hơi | EPR giữ nhiệt độ bay hơi kho mát; kho đông nối thẳng ống góp hút qua van một chiều |
| Xả đá điện trở | Theo chu kỳ, kết thúc theo nhiệt độ dàn hoặc thời gian tối đa, nhỏ giọt, trễ quạt (kho đông) |
| Dàn ngưng | Quạt 1 chạy cùng máy nén, quạt 2 chạy theo nhiệt độ ngưng tụ |
| Bảo vệ | Áp suất cao (HP), nhiệt độ đầu đẩy, báo động nhiệt độ kho, hơi hút ẩm, mắt ga có bọt, khởi động quá nhiều lần |

## Sự cố

Thiếu gas (rò rỉ dần), dư gas, dàn ngưng bẩn, hỏng quạt dàn ngưng, nghẹt phin lọc, đứt điện trở xả đá kho đông,
hỏng quạt dàn lạnh kho đông, van điện từ kho mát rò, van điện từ kho đông không mở, EPR kẹt mở, bầu cảm biến TXV
(hoặc cảm biến EEV) kho đông tiếp xúc kém, máy nén lỗi (máy dự phòng thay thế), cửa kho mát hở.
Chọn mức độ và **thời điểm xuất hiện** để quan sát hệ thống chuyển từ bình thường sang sự cố.

## Cấu trúc mã

```
app.py                      Giao diện Streamlit
core/tinh_chat.py           Tính chất R404A (CoolProp, xấp xỉ đa thức để tính nhanh)
core/mo_hinh.py             Thiết bị, dàn lạnh + van tiết lưu, lời giải tựa ổn định phía môi chất
core/mo_phong.py            Mô phỏng theo thời gian, bộ điều khiển kho và cụm máy nén, báo động
core/su_co.py               Danh mục sự cố, dấu hiệu nhận biết, cách kiểm tra
core/so_do.py               Đóng gói kết quả cho sơ đồ
core/so_do_template.html    Sơ đồ SVG + hoạt cảnh phát lại, lgP-h, biểu đồ xu hướng
```

## Giới hạn mô hình

Phía môi chất giải tựa ổn định ở mỗi bước 10 s; bỏ qua tổn thất áp trên đường ống (trừ ống hút 1 K), hồi dầu,
dao động của van TXV. Các ngưỡng điều khiển là giá trị điển hình cho đào tạo; cần đối chiếu tài liệu của hãng khi áp dụng thực tế.
