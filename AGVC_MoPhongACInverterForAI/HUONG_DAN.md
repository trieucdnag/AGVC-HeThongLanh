# AGVC_MoPhongACInverterForAI (MophongACInverterforAI) – Mô phỏng máy điều hòa Inverter phục vụ AI chẩn đoán

Tác giả: ThS. Lê Vĩnh Triều – Bộ môn Điện lạnh, Khoa Điện, Trường Cao đẳng nghề An Giang

Bản nhân của [`AGVC_MoPhongAC_Inverter`](../AGVC_MoPhongAC_Inverter) (giữ nguyên mô hình nhiệt động, remote, bo mạch,
sơ đồ hệ thống lạnh – mạch điện, hai chế độ mô phỏng). Phần **hư hỏng được tinh chỉnh khớp với dự án AI chẩn đoán máy điều hòa**
`AGVC_ChanDoanAC_MLP` (ESP32 + PZEM-004T v3 + 3 × DS18B20, mô hình MLP 6 tình trạng – 4 nhóm), để giáo viên, sinh viên
quan sát đúng những tình huống mà bộ chẩn đoán được huấn luyện.

![](hinh/thoi_gian_quan_gio.png)

Ứng dụng **không dùng MQTT**, không cần `config.json` hay Secrets.

## Khác với app gốc

| Nội dung | App gốc `AGVC_MoPhongAC_Inverter` | App này |
|---|---|---|
| Danh mục sự cố | 9 kịch bản + thanh trượt tự do | **6 tình trạng – 4 nhóm** của dự án AI chẩn đoán, mỗi tình trạng gồm các nguyên nhân cho dấu hiệu giống nhau |
| Mức độ | % tự chọn | **Mức độ s** (0 = máy chuẩn, 1 = nặng nhất đã lập bảng), cùng thang với dự án |
| Máy nén suy giảm, van EEV kẹt | Có | **Bỏ** (ngoài phạm vi chẩn đoán) |
| Quẩn gió nóng ở dàn nóng | Không | **Có** – gió vào dàn nóng nóng hơn ngoài trời |
| Dàn lạnh bẩn | Giảm năng suất ở bảng trạng thái | Thêm: lưu lượng gió cấp giảm theo độ bẩn (T gió cấp lạnh hơn) – như dữ liệu huấn luyện |
| 4 cảm biến của bộ chẩn đoán | – | Hiển thị **T gió hồi, T gió cấp, T dàn lạnh, công suất PZEM, ΔT gió, ΔT/P** ở cả hai chế độ |
| Chế độ kiểm tra | Chọn 1 trong 9 kịch bản | Chọn 1 trong **6 tình trạng**; chấm theo tình trạng và theo nhóm; hiện nguyên nhân, mức độ s, khuyến nghị |

## Danh mục tình trạng (đầu ra MLP-1)

| # | Tình trạng | Nguyên nhân (thông số mô hình, các mức đã lập bảng) | Nhóm triệu chứng |
|---|---|---|---|
| 0 | Bình thường | – | Bình thường |
| 1 | Thiếu gas (rò rỉ) | Lượng gas 100 → 90 → 80 → 70 → 60 → 50 % định mức | Thiếu lưu lượng môi chất |
| 2 | Nghẹt phin lọc / van tiết lưu | Nghẹt 0 → 20 → 40 → 60 → 80 % | Thiếu lưu lượng môi chất |
| 3 | Thiếu gió dàn lạnh | Lưới lọc, dàn lạnh bẩn 0 → 80 % · Quạt dàn lạnh yếu 100 → 60 % tốc độ tối đa | Thiếu gió dàn lạnh |
| 4 | Giải nhiệt dàn nóng kém | Dàn nóng bẩn 0 → 80 % · Quạt dàn nóng yếu 100 → 40 % · **Quẩn gió nóng 0 → 12 K** | Áp suất ngưng tụ cao |
| 5 | Dư gas (nạp quá) | Lượng gas 100 → 110 → 120 % | Áp suất ngưng tụ cao |

Mức độ s nội suy tuyến tính giữa các mức: x = s·(n − 1), giống hệt `su_co.tao_D` của dự án chẩn đoán. Các nguyên nhân cùng
tình trạng được chọn mức s = 1 cho tác động gần bằng nhau (dàn nóng bẩn 80 % và quẩn gió 12 K cùng làm tk tăng ≈ 10,5 K ở 90 Hz,
ngoài trời 35 °C). Bộ chẩn đoán bắt đầu cảnh báo từ s ≈ 0,2.

**Quẩn gió nóng:** gió vào dàn nóng = ngoài trời + ΔT·min(1, f / 100 Hz) – tỉ lệ với nhiệt thải. Mô hình xác lập dùng nhiệt độ này
cho dàn ngưng; cảm biến TH ngoài trời của dàn nóng đặt ở cửa gió vào nên đọc giá trị này (quạt dàn nóng Auto, xung tiền định EEV
theo đó); phụ tải nhiệt của phòng vẫn theo ngoài trời thật. Sơ đồ hiển thị «Gió vào …» ở dàn ngưng, bảng chỉ số có «Gió vào dàn nóng».

## Sử dụng

App **không dùng thanh bên**: mọi cài đặt nằm trên trang chính.

- **Dưới tên tác giả:** nút giao diện **☀️ Sáng / 🌙 Tối** của sơ đồ mô phỏng (hệ thống lạnh, bo mạch, mạch điện, đồ thị).
- **Khung cài đặt** (ngay dưới tiêu đề, dùng cho cả hai chế độ): môi chất lạnh, năng suất lạnh định mức, *🛠️ Tình trạng máy
  (đầu ra của MLP)* → *Nguyên nhân* (tình trạng 3, 4) → *Mức độ s* (các mức đã lập bảng), nút *Tạo sự cố ngẫu nhiên* của chế độ
  kiểm tra. Dưới thanh trượt mức độ hiện giá trị thông số vật lý và nhóm triệu chứng; *Khuyến nghị xử lý* mở dưới ô tình trạng.
  Đổi tình trạng khi máy đang chạy để thấy hệ thống phản ứng.
- **Khung vận hành** (chỉ ở chế độ 📊 Trạng thái xác lập): chế độ vận hành Manual / Auto, máy nén, quạt, nhiệt độ phòng – ngoài trời,
  van tiết lưu điện tử EEV.

**⏱️ Mô phỏng theo thời gian** (mặc định): bật máy bằng remote; nhóm chỉ số «AI ·» dưới sơ đồ là 4 cảm biến của bộ chẩn đoán và
2 đặc trưng dẫn xuất. Mô phỏng lại **lần kiểm tra chuẩn** của bộ chẩn đoán: remote COOL, 18 °C, quạt cao, chạy nhanh 30 phút,
đọc nhóm «AI ·» sau phút 20.

**📊 Trạng thái xác lập** (nút 📌 Phân tích trạng thái này): thêm hàng *Cảm biến của bộ chẩn đoán AI* có chênh lệch so với máy chuẩn;
thẻ **🔍 Dấu hiệu nhận biết sự cố** tính trực tiếp 9 nguyên nhân ở mức s = 1 tại điều kiện đang đặt (áp suất, to, tk, SH, SC, TD,
dòng điện, T gió cấp, T dàn lạnh, công suất, ΔT gió, ΔT/P) kèm cách phân biệt trong từng nhóm.

![](hinh/dau_hieu_6_tinh_trang.png)

**🎓 Chế độ kiểm tra:** *Tạo sự cố ngẫu nhiên (ẩn tình trạng)* chọn 1 trong 6 tình trạng (kể cả bình thường), một nguyên nhân và
mức độ s 0,40 – 1,00. Sinh viên chọn chẩn đoán; app chấm **đúng tình trạng**, **đúng nhóm nhưng sai tình trạng** hoặc **sai**, rồi hiện
nguyên nhân, mức độ, khuyến nghị.

## Bảng trạng thái xác lập dùng chung với dự án chẩn đoán

Chế độ theo thời gian nội suy trên bảng trạng thái xác lập (2 × 5 × 3 × 5 điểm) lập bằng CoolProp. Thư mục `core/bang_trang_thai/`
đi kèm **240 bảng** (nén gzip, ~2 MB) cho R32 và R410A, 9.000 – 24.000 BTU/h:

- 208 bảng các mức của thiếu gas, nghẹt, dàn lạnh bẩn, quạt dàn lạnh, dàn nóng bẩn, quạt dàn nóng, dư gas – **chép từ**
  `AGVC_ChanDoanAC_MLP/huan_luyen/bang_trang_thai/`, cùng tên tệp (md5 của môi chất, công suất, các mức sự cố – hàm `su_co_ai.khoa_bang`);
- 32 bảng quẩn gió nóng 3 – 6 – 9 – 12 K (lập riêng; dự án chẩn đoán dịch nhiệt độ gió vào trên bảng máy chuẩn – sai khác trung bình
  0,1 K ở tk).

Mức s nằm giữa hai mức thì nội suy tuyến tính hai bảng lân cận – kết quả trùng với `su_co.tao_D` của dự án (đã kiểm tra: sai khác
≤ 1·10⁻⁵). Máy R22 hoặc bảng chưa có được lập ở lần chọn đầu (10 – 60 giây) rồi lưu vào `core/bang_trang_thai/`
(thư mục chỉ đọc thì lưu ở `~/.agvc_cache/MoPhongACInverterForAI/`, hoặc thư mục đặt bằng biến môi trường `AGVC_CACHE_DIR`).

## Chạy trên máy

**Windows**
```bat
cd AGVC_MoPhongACInverterForAI
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python -m streamlit run app.py
```

**macOS**
```bash
cd AGVC_MoPhongACInverterForAI
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m streamlit run app.py
```

Nên dùng Python 3.12. Trình chiếu trong mạng LAN: thêm `--server.address 0.0.0.0`.

**Bộ cài Windows:** kho `AGVC-PhanMem` → Actions → *Xuất bộ cài Windows* → gói `mo-phong-ac-inverter-for-ai` (file `AGVC_MoPhongACInverterForAI_Setup_Windows_….exe`, cổng 8538; bảng trạng thái đi kèm bộ cài).

## Streamlit Community Cloud

| Ô | Giá trị |
|---|---|
| Repository | `trieucdnag/AGVC-HeThongLanh` |
| Branch | `main` |
| Main file path | `AGVC_MoPhongACInverterForAI/app.py` |
| App URL (gợi ý) | `agvc-mophongacinverterforai` |
| Python version (Advanced settings) | 3.12 |
| Secrets | để trống |

## Cấu trúc mã

```
app.py                        Giao diện Streamlit (trạng thái xác lập), gọi chế độ theo thời gian
core/su_co_ai.py              Danh mục 6 tình trạng – 4 nhóm, mức độ s, bộ đệm bảng trạng thái (dùng chung tên tệp với dự án)
core/giao_dien_su_co.py       Khung «Tình trạng máy» trên trang chính, chế độ kiểm tra, khung chấm chẩn đoán
core/bang_trang_thai/         240 bảng trạng thái xác lập (R32, R410A × 4 công suất × các mức sự cố), *.json.gz
core/mo_hinh.py               Mô hình nhiệt động tựa ổn định (CoolProp + scipy); thêm ThongSo.quan_gio, t_gio_vao_dn()
core/thoi_gian.py             Lập bảng trạng thái xác lập, dữ liệu cho component (thêm quan_gio, m_gio theo độ bẩn dàn lạnh)
core/thoi_gian_template.html  Component thời gian thực: remote, bo mạch, sơ đồ, mạch điện, đồ thị, chỉ số «AI ·»
core/che_do_thoi_gian.py      Chế độ theo thời gian: chọn bảng theo (tình trạng, nguyên nhân, s), nội suy giữa hai mức
core/so_do.py, so_do_template.html, nhat_ky.py, remote.py, luoi_chuan.py, tinh_chat.py   Giữ như app gốc
```

## Dùng app này làm nguồn mô phỏng cho dự án chẩn đoán

Dự án `AGVC_ChanDoanAC_MLP` tìm app mô phỏng qua biến môi trường `AGVC_APP_DIR` (mặc định `AGVC_MoPhongAC_Inverter`). Có thể trỏ
sang app này (`AGVC_APP_DIR=…/AGVC_MoPhongACInverterForAI`) để sinh dữ liệu với quẩn gió nóng tính trực tiếp trong mô hình; khi đó
bỏ phần dịch nhiệt độ gió vào ở lớp `su_co.MoiTruong` và huấn luyện lại.

## Giới hạn mô hình

Như app gốc: mô hình tựa ổn định, bỏ qua tổn thất áp trên ống và dàn, ẩn nhiệt dàn lạnh gần đúng, không mô phỏng quá độ khởi động,
hồi dầu. Ở trạng thái xác lập, T gió cấp tính theo toàn bộ năng suất lạnh nên ΔT gió lớn hơn chế độ theo thời gian (có mô hình ẩm phòng).
Kết quả đúng xu hướng, gần đúng về trị số; dùng cho giảng dạy và thử nghiệm thuật toán chẩn đoán.
