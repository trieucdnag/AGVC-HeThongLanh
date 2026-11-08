# AGVC_MoPhongKhoLanh – Mô phỏng hoạt động hệ thống lạnh kho mát – kho đông

Tác giả: ThS. Lê Vĩnh Triều – Bộ môn Điện lạnh, Khoa Điện, Trường Cao đẳng nghề An Giang

![](../docs/images/sodo_mophong_kholanh.png)

Ứng dụng mô phỏng **theo thời gian (6–48 giờ)** một hệ thống lạnh dùng **cụm 3 máy nén piston nửa kín ghép song song**
(tối đa 2 máy chạy, 1 máy dự phòng), môi chất **R404A**, cấp lạnh cho **1 kho mát** (≈ +2 °C, có van điều áp bay hơi EPR)
và **1 kho đông** (≈ −20 °C, có van một chiều). Van tiết lưu nhiệt **TXV** (chỉnh độ quá nhiệt tĩnh).

Kết quả được phát lại trên sơ đồ hoạt cảnh (nút ▶, tua, tăng tốc ×60…×3600, nhảy tới sự kiện kế tiếp), kèm đồ thị lgP-h
tại thời điểm đang xem, biểu đồ diễn biến, thống kê giờ chạy, nhật ký sự kiện, 13 sự cố và chế độ kiểm tra.
Từ phiên bản 1.3, sơ đồ hoạt cảnh có thêm **mạch động lực**, **mạch điều khiển** và **tủ điện điều khiển**, phát lại cùng
dòng thời gian với sơ đồ hệ thống lạnh (xem mục «Mạch điện – tủ điện» bên dưới).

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

## Mạch điện – tủ điện (phiên bản 1.3)

Năm thẻ ngay trên sơ đồ: **❄️ Sơ đồ hệ thống lạnh · ⚡ Mạch động lực · 🔌 Mạch điều khiển · 🗄️ Tủ điện điều khiển · 📟 Bộ điều khiển A1 · TC1 · TC2**,
chuyển qua lại khi đang phát. Bấm vào thiết bị để xem chức năng, trạng thái, điện áp và dòng điện tại thời điểm đang xem.

| Thẻ | Nội dung |
|---|---|
| Mạch động lực | 3P + N 380/220 V (R – S – T – N): MCCB, biến dòng CT; máy nén MN1–MN3 (CB – MC – OCR, 3 pha 7,5 kW); quạt dàn ngưng 1, 2; quạt dàn lạnh hai kho; điện trở xả đá 3 pha; nguồn mạch điều khiển CB10 – F. Tiếp điểm chính contactor vẽ kiểu JIS theo trạng thái thực, dây có điện áp tô màu pha, dây có dòng có vạch chạy, dòng điện từng nhánh và bảng đo lường tổng |
| Mạch điều khiển | Vẽ theo kiểu bậc thang đứng giữa thanh nguồn **1** (R) và **0** (N), ký hiệu kiểu JIS: tiếp điểm a thanh bên phải, tiếp điểm b thanh bên trái có vấu, cuộn dây và đèn hình tròn, rơ-le áp suất – van điện từ trong khung nét đứt (UP-ON, UP-OFF, DOWN-OFF), băng chức năng dưới mỗi khối. Chuỗi an toàn EMS – HP – LP → AX; MC1–MC3 qua DO của bộ điều khiển cụm A1, công tắc chọn COS (AUT – OFF – MAN), AX, OCR, TD; đèn chạy L1–L3, đèn sự cố L4–L6; sưởi các-te CH1–CH3; CX → quạt ngưng 1, PSF → quạt ngưng 2; TC1, TC2 → SV1, SV2, quạt, xả đá; còi BZ, đèn báo động L11 |
| Tủ điện điều khiển | Mặt tủ: vôn kế, ampe kế có công tắc chuyển mạch (bấm để đổi điểm đo), đồng hồ đa năng, màn hình bộ điều khiển cụm và hai bộ điều khiển kho («dEF» khi xả đá), mô-đun từng máy nén (đèn, ampe kế, giờ chạy, số lần khởi động, công tắc chọn), đèn quạt – van – xả đá, dừng khẩn, còi, bảng báo lỗi. Bên trong tủ: aptomat, contactor (ô «I» xanh khi hút), rơ-le nhiệt (cờ đỏ khi tác động), rơ-le trung gian, mô-đun TD, cầu đấu X1 |
| Bộ điều khiển A1 · TC1 · TC2 | Sơ đồ đấu dây chi tiết: cầu đấu nguồn, rơ-le ngõ ra bên trong (K1–K4, KA; K1–K3), dây ra tải; cảm biến áp suất 2 dây 4–20 mA PT1, PT2 (hiển thị mA quy đổi), ngõ vào số DI1–DI4 (lỗi máy nén, AX), RS-485; đầu dò NTC Pb1, Pb2 (hiển thị nhiệt độ – điện trở), công tắc cửa; màn hình, bảng thông số cài đặt và trạng thái vào/ra tại thời điểm đang xem |

Các sự cố có dấu hiệu điện: máy nén lỗi (OCR tác động), hỏng quạt dàn ngưng 1 (OCR4 tác động), đứt điện trở xả đá kho đông
(có 380 V, dòng 0 A), hỏng quạt dàn lạnh kho đông (có 220 V, dòng 0 A), van điện từ kho đông không mở (cuộn dây có 220 V,
dòng 0 A), áp suất đẩy cao (HP hở → AX mất điện), nhiệt độ đầu đẩy cao (mô-đun TD tác động). Ở chế độ kiểm tra, mạch điện
chỉ hiển thị giá trị đo, không ghi tên hư hỏng. Thẻ «⚡ Mạch điện – tủ điện» bên dưới sơ đồ có bảng kê thiết bị (tải CSV).

![](../docs/images/mach_dien_kho_lanh_dong_luc.png)

![](../docs/images/mach_dien_kho_lanh_dieu_khien.png)

![](../docs/images/tu_dien_kho_lanh.png)

![](../docs/images/bo_dieu_khien_kho_lanh.png)

## Sự cố

Thiếu gas (rò rỉ dần), dư gas, dàn ngưng bẩn, hỏng quạt dàn ngưng, nghẹt phin lọc, đứt điện trở xả đá kho đông,
hỏng quạt dàn lạnh kho đông, van điện từ kho mát rò, van điện từ kho đông không mở, EPR kẹt mở, bầu cảm biến TXV
kho đông tiếp xúc kém, máy nén lỗi (máy dự phòng thay thế), cửa kho mát hở.
Chọn mức độ và **thời điểm xuất hiện** để quan sát hệ thống chuyển từ bình thường sang sự cố.

## Cấu trúc mã

```
app.py                      Giao diện Streamlit
core/tinh_chat.py           Tính chất R404A (CoolProp, xấp xỉ đa thức để tính nhanh)
core/mo_hinh.py             Thiết bị, dàn lạnh + van tiết lưu, lời giải tựa ổn định phía môi chất
core/mo_phong.py            Mô phỏng theo thời gian, bộ điều khiển kho và cụm máy nén, báo động
core/su_co.py               Danh mục sự cố, dấu hiệu nhận biết, cách kiểm tra
core/so_do.py               Đóng gói kết quả cho sơ đồ
core/so_do_template.html    Sơ đồ SVG + hoạt cảnh phát lại, lgP-h, biểu đồ xu hướng; mạch động lực, mạch điều khiển,
                            tủ điện điều khiển (cùng dòng thời gian phát lại)
```

## Giới hạn mô hình

Phía môi chất giải tựa ổn định ở mỗi bước 10 s; bỏ qua tổn thất áp trên đường ống (trừ ống hút 1 K), hồi dầu,
dao động của van TXV. Các ngưỡng điều khiển là giá trị điển hình cho đào tạo; cần đối chiếu tài liệu của hãng khi áp dụng thực tế.
