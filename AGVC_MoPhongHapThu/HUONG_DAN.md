# AGVC_MoPhongHapThu – Mô phỏng hệ thống điều hòa trung tâm dùng chiller hấp thụ

Tác giả: ThS. Lê Vĩnh Triều – Bộ môn Điện lạnh, Khoa Điện, Trường Cao đẳng nghề An Giang

![](../docs/images/sodo_mophong_hapthu.png)

Ứng dụng mô phỏng **theo thời gian (24–48 giờ)** một hệ thống điều hòa không khí trung tâm dùng **chiller hấp thụ
LiBr – nước hai cấp, gia nhiệt bằng hơi 8 bar, sơ đồ nối tiếp**, năng suất 300 RT, kèm **tháp giải nhiệt** và **phụ tải tòa nhà**
thay đổi theo giờ. Kết quả phát lại trên sơ đồ hoạt cảnh (▶, tua, tăng tốc, nhảy tới sự kiện), **đồ thị Dühring** tại thời điểm
đang xem, biểu đồ diễn biến, thống kê, nhật ký sự kiện, 13 sự cố và chế độ kiểm tra chẩn đoán.

## Chạy trên máy

```bash
cd AGVC_MoPhongHapThu
python -m venv .venv
# Windows: .venv\Scripts\activate      macOS: source .venv/bin/activate
pip install -r requirements.txt
python -m streamlit run app.py
```

## Streamlit Community Cloud

| Ô | Giá trị |
|---|---|
| Repository | `trieucdnag/AGVC-HeThongLanh` |
| Branch | `main` |
| Main file path | `AGVC_MoPhongHapThu/app.py` |
| App URL (gợi ý) | `agvc-hapthu` |
| Python version | 3.12 |

## Thiết bị trên sơ đồ

Bình ngưng và bình sinh hơi thấp áp (LTG) chung vỏ trên; bình bay hơi và bình hấp thụ chung vỏ dưới; bình sinh hơi cao áp
(HTG) gia nhiệt bằng hơi qua van điều khiển và bẫy hơi; hai bộ trao đổi nhiệt dung dịch HTHX, LTHX; bơm dung dịch (biến tần),
bơm môi chất, van pha loãng, ống tràn J; bình chứa khí xả và bơm chân không; tháp giải nhiệt, bơm nước giải nhiệt;
bơm nước lạnh và AHU/FCU của tòa nhà.

## Điều khiển được mô phỏng

| Chức năng | Nội dung |
|---|---|
| Khởi động – dừng | Theo lịch; xác nhận lưu lượng → bơm dung dịch, bơm môi chất → tăng tải mềm 20 phút; dừng có pha loãng 15 phút |
| Công suất | Van hơi PI theo nhiệt độ nước lạnh ra; bơm dung dịch biến tần theo nhiệt cấp; chờ tải (thermo-off) khi tải nhỏ |
| Tháp giải nhiệt | Quạt biến tần giữ nhiệt độ nước giải nhiệt vào |
| Giới hạn – bảo vệ | Áp suất/nhiệt độ HTG, chống kết tinh theo dự trữ kết tinh ở đầu ra LTHX, chống đóng băng, nước giải nhiệt quá nóng |
| Kết tinh | Kết tinh khi dung dịch đặc nguội dưới nhiệt độ kết tinh; ống tràn J; chế độ phá kết tinh |
| Chân không | Lọt khí, hệ thống xả khí (bơm phun), bình chứa khí xả, bơm chân không tự động |

## Sự cố

Áp suất hơi cấp thấp, bẫy hơi hỏng, van hơi kẹt mở, lọt không khí, hệ thống xả khí không hoạt động, cáu cặn ống nước giải nhiệt,
hỏng quạt tháp, thiếu lưu lượng nước giải nhiệt, bơm dung dịch yếu, bơm môi chất hỏng, thiếu chất hoạt tính bề mặt (octanol),
nước môi chất nhiễm LiBr, mất điện đột ngột (không pha loãng).

## Cấu trúc mã

```
app.py                      Giao diện Streamlit
core/tinh_chat.py           Tính chất nước (CoolProp) và dung dịch LiBr (ASHRAE: Dühring, entanpi), đường kết tinh
core/mo_hinh.py             Lời giải chu trình hấp thụ hai cấp nối tiếp (6 ẩn), hiệu chỉnh thiết bị theo điểm thiết kế
core/mo_phong.py            Mô phỏng theo thời gian: lịch, máy trạng thái, điều khiển, tháp, khí không ngưng, kết tinh, báo động
core/su_co.py               Danh mục sự cố, dấu hiệu nhận biết, kiểm tra – xử lý
core/so_do.py               Đóng gói kết quả cho sơ đồ
core/so_do_template.html    Sơ đồ SVG + hoạt cảnh phát lại, đồ thị Dühring, biểu đồ xu hướng
```

## Giới hạn mô hình

Chu trình giải tựa ổn định ở mỗi bước 20 s; bỏ qua tổn thất áp, động học mức dung dịch và nước môi chất trong từng bình,
bình gia nhiệt nước ngưng. Đường kết tinh, ngưỡng điều khiển và bảo vệ là giá trị gần đúng/điển hình cho đào tạo;
cần đối chiếu tài liệu của hãng khi áp dụng thực tế.
