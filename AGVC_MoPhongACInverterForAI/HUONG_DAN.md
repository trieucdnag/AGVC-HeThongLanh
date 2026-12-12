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
| Máy nén suy giảm | Có | **Bỏ** (ngoài phạm vi chẩn đoán) |
| Van tiết lưu | Nghẹt phin lọc / van; van EEV kẹt ở số xung cố định | **Hỏng tiết lưu** (hư coil, kẹt thân van, hỏng board) – van mở không đủ |
| Quẩn gió nóng ở dàn nóng | Không | **Có** – gió vào dàn nóng nóng hơn ngoài trời |
| Thiếu gió dàn lạnh | Dàn lạnh bẩn, quạt yếu | **Tách 4 nguyên nhân** như app MophongACNonInverterforAI: lưới lọc bẩn, dàn trao đổi nhiệt bẩn, quạt lồng sóc bẩn, quạt dàn lạnh yếu – gió qua dàn lạnh giảm theo từng nguyên nhân (T gió cấp lạnh hơn) |
| Giải nhiệt dàn nóng kém | Dàn nóng bẩn, quạt yếu | **Tách** dàn nóng bẩn, quạt dàn nóng yếu, quạt dàn nóng hỏng (tới không quay), quẩn gió nóng |
| 4 cảm biến của bộ chẩn đoán | – | Hiển thị **T gió hồi, T gió cấp, T dàn lạnh, công suất PZEM, ΔT gió, ΔT/P** ở cả hai chế độ |
| Chế độ kiểm tra (sự cố ngẫu nhiên) | Có | **Bỏ** – giáo viên chọn tình trạng trực tiếp |

## Danh mục tình trạng (đầu ra MLP-1)

| # | Tình trạng | Nguyên nhân (thông số mô hình, các mức đã lập bảng) | Nhóm triệu chứng |
|---|---|---|---|
| 0 | Bình thường | – | Bình thường |
| 1 | Thiếu gas (rò rỉ) | Lượng gas 100 → 90 → 80 → 70 → 60 → 50 % định mức | Thiếu lưu lượng môi chất |
| 2 | Hỏng tiết lưu (hư coil, kẹt thân van, hỏng board) | Mức nghẹt dòng môi chất qua van (van mở không đủ) 0 → 20 → 40 → 60 → 80 % | Thiếu lưu lượng môi chất |
| 3 | Thiếu gió dàn lạnh | Lưới lọc dàn lạnh bẩn 0 → 100 % · Dàn trao đổi nhiệt dàn lạnh bẩn 0 → 100 % · Quạt lồng sóc bẩn 0 → 100 % · Quạt dàn lạnh yếu (động cơ, mạch điều khiển quạt, tụ quạt) 100 → 80 → 60 → 40 → 20 → 10 % tốc độ tối đa | Thiếu gió dàn lạnh |
| 4 | Giải nhiệt dàn nóng kém | Dàn trao đổi nhiệt dàn nóng bẩn 0 → 80 % · Quạt dàn nóng yếu (board quạt DC, tụ quạt) 100 → 85 → 70 → 55 % · Quạt dàn nóng hỏng (động cơ kẹt bạc đạn, cháy cuộn dây, gãy cánh) 100 → 70 → 40 → 15 → 0 % (không quay) · **Quẩn gió nóng 0 → 12 K** | Áp suất ngưng tụ cao |
| 5 | Dư gas (nạp quá) | Lượng gas 100 → 110 → 120 % | Áp suất ngưng tụ cao |

Mức độ s nội suy tuyến tính giữa các mức: x = s·(n − 1), giống hệt `su_co.tao_D` của dự án chẩn đoán. Các nguyên nhân «bẩn,
yếu» cùng tình trạng được chọn mức s = 1 cho tác động gần bằng nhau (dàn nóng bẩn 80 %, quạt dàn nóng yếu 55 %, quẩn gió 12 K
cùng làm tk tăng ≈ 7 – 8 K ở 60 Hz, ngoài trời 35 °C); quạt dàn nóng hỏng ở s = 1 là quạt không quay – áp đẩy vượt ngưỡng, bảo vệ
áp cao ngắt máy nén. Bộ chẩn đoán bắt đầu cảnh báo từ s ≈ 0,2.

**Tách nguyên nhân thiếu gió dàn lạnh** (giống app MophongACNonInverterforAI): cả bốn nguyên nhân làm lưu lượng gió qua dàn lạnh
giảm (cùng tốc độ quạt). Quạt lồng sóc có đặc tính dốc nên bẩn nhẹ giảm gió ít, bẩn nặng làm gió tụt nhanh: lưới lọc bẩn 50 % còn
71 % gió, 80 % còn 42 %, 100 % (bít gần kín) còn 15 %; dàn lạnh bẩn 50 % còn 76 %, 100 % còn 30 % và hệ số truyền nhiệt giảm
thêm 40 % do lớp bụi, màng nhầy; lồng sóc bẩn 50 % còn 74 %, 100 % còn 30 % (quạt vẫn đủ vòng quay); quạt yếu: gió tỉ lệ tốc độ
quạt. Điện năng quạt dàn lạnh ∝ tốc độ³ × (0,6 + 0,4·tỉ lệ gió) – gió nghẽn ở cùng tốc độ thì quạt tốn ít điện hơn. Bốn nguyên
nhân cho dấu hiệu như nhau trên 4 cảm biến (T dàn lạnh, T gió cấp thấp; mức nặng: dàn lạnh đóng băng, bo mạch ngắt máy nén chống
đóng băng); phân biệt tại chỗ bằng mắt (lưới lọc, lồng sóc, khe cánh dàn) và tốc độ quạt.

**Quạt dàn nóng yếu và hỏng** cùng là giới hạn tốc độ tối đa còn đạt của quạt (thông số `quat_nong`), chỉ khác dải mức: yếu
100 → 55 % (board quạt DC, tụ quạt yếu), hỏng 100 → 0 % (động cơ kẹt bạc đạn, cháy cuộn dây, gãy cánh; 0 % – chỉ còn đối lưu tự nhiên).

**Quẩn gió nóng:** gió vào dàn nóng = ngoài trời + ΔT·min(1, f / 100 Hz) – tỉ lệ với nhiệt thải. Mô hình xác lập dùng nhiệt độ này
cho dàn ngưng; cảm biến TH ngoài trời của dàn nóng đặt ở cửa gió vào nên đọc giá trị này (quạt dàn nóng Auto, xung tiền định EEV
theo đó); phụ tải nhiệt của phòng vẫn theo ngoài trời thật. Sơ đồ hiển thị «Gió vào …» ở dàn ngưng, bảng chỉ số có «Gió vào dàn nóng».

## Sử dụng

App **không dùng thanh bên**: mọi cài đặt nằm trên trang chính.

- **Dưới tên tác giả:** nút giao diện **☀️ Sáng / 🌙 Tối** của sơ đồ mô phỏng (hệ thống lạnh, bo mạch, mạch điện, đồ thị).
- **Khung cài đặt** (ngay dưới tiêu đề, dùng cho cả hai chế độ): môi chất lạnh, năng suất lạnh định mức, *🛠️ Tình trạng máy
  (đầu ra của MLP)* → *Nguyên nhân* (tình trạng 3, 4) → *Mức độ s* (các mức đã lập bảng). Dưới thanh trượt mức độ hiện giá trị
  thông số vật lý và nhóm triệu chứng. Đổi tình trạng khi máy đang chạy để thấy hệ thống phản ứng.
- **Khung vận hành** (chỉ ở chế độ 📊 Trạng thái xác lập): chế độ vận hành Manual / Auto, máy nén, quạt, nhiệt độ phòng – ngoài trời,
  van tiết lưu điện tử EEV.

**⏱️ Mô phỏng theo thời gian** (mặc định): bật máy bằng remote; nhóm chỉ số «AI ·» dưới sơ đồ là 4 cảm biến của bộ chẩn đoán và
2 đặc trưng dẫn xuất. Mô phỏng lại **lần kiểm tra chuẩn** của bộ chẩn đoán: remote COOL, 18 °C, quạt cao, chạy nhanh 30 phút,
đọc nhóm «AI ·» sau phút 20.

**🏠 Mô phỏng vận hành** (nút trên sơ đồ ở chế độ theo thời gian, như app MophongACNonInverterforAI): máy vận hành trong phòng –
mặt cắt đứng, mô hình dòng khí 2D lấy từ app Mô phỏng tính nhiệt lượng. Lưu lượng gió cấp lấy theo tốc độ quạt dàn lạnh DC và độ
bẩn lưới lọc, dàn lạnh, lồng sóc; nhiệt độ gió cấp, đảo gió, tần số máy nén, quạt dàn nóng lấy từ mô phỏng chính. Bảng số đo:
trạng thái máy nén (tần số, giảm tần số chống đóng băng, hạn chế TD / áp cao, bảo vệ), tốc độ quạt, lưu lượng gió cấp (m³/h, %
định mức), quạt dàn nóng, nhiệt độ gió hồi – gió cấp, nhiệt độ và vận tốc vùng làm việc, gió lùa, ΔT đầu – cổ chân, tải nhiệt,
năng suất lạnh hiện, công suất điện.

![](hinh/mo_phong_van_hanh.png)

**Thông số khi mô phỏng vận hành** (máy R32 12.000 BTU/h, phòng 16 m², ngoài trời 35 °C, remote COOL 25 °C quạt Auto; trung
bình 10 phút sau 30 phút chạy; s = 1 trừ khi ghi khác):

| Tình huống | Máy nén chạy | Tần số TB | Phòng | Gió cấp | Po / Pk (bar) | Dòng dàn nóng | Ghi nhận |
|---|---|---|---|---|---|---|---|
| Bình thường | 100 % | 53 Hz | 26,7 °C | 18,3 °C | 10,5 / 30,0 | 4,4 A | – |
| Lưới lọc bẩn 100 % | 100 % | 28 Hz | 30,9 °C | 12,2 °C | 8,7 / 26,0 | 2,1 A | gió 15 %, giảm tần số chống đóng băng |
| Dàn lạnh bẩn 100 % | 100 % | 40 Hz | 30,1 °C | 17,0 °C | 8,6 / 27,2 | 3,0 A | gió 30 %, 2 lần dừng chống đóng băng lúc đầu |
| Lồng sóc bẩn 100 % | 100 % | 50 Hz | 29,0 °C | 12,7 °C | 8,5 / 28,1 | 3,8 A | gió 30 %, giảm tần số chống đóng băng |
| Quạt dàn lạnh yếu 40 % (s = 0,6) | 100 % | 63 Hz | 27,9 °C | 12,9 °C | 8,5 / 29,0 | 4,9 A | giảm tần số chống đóng băng |
| Quạt dàn lạnh yếu 10 % | 65 % | 38 Hz | 32,0 °C | 10,2 °C | 7,8 / 24,5 | 2,4 A | dừng chống đóng băng lặp lại |
| Dàn nóng bẩn 80 % | 100 % | 62 Hz | 27,2 °C | 19,2 °C | 11,2 / 38,0 | 6,2 A | áp đẩy, dòng tăng |
| Quạt dàn nóng yếu 55 % | 100 % | 55 Hz | 26,8 °C | 18,5 °C | 10,6 / 32,8 | 4,9 A | áp đẩy tăng |
| Quạt dàn nóng hỏng 40 % (s = 0,5) | 45 % | 57 Hz | 30,0 °C | 24,9 °C | 14,1 / 30,8 | 5,6 A | bảo vệ áp cao lặp lại |
| Quạt dàn nóng hỏng 0 % | 23 % | 26 Hz | 32,0 °C | 29,0 °C | 18,1 / 34,3 | 3,2 A | bảo vệ áp cao lặp lại |
| Quẩn gió nóng 12 K | 100 % | 56 Hz | 26,8 °C | 18,6 °C | 10,7 / 34,0 | 5,2 A | áp đẩy tăng |
| Thiếu gas 50 % | 100 % | 70 Hz | 27,8 °C | 21,3 °C | 9,4 / 29,2 | 5,5 A | SH cao, bo mạch tăng tần số bù năng suất |
| Hỏng tiết lưu 80 % | 38 % | 42 Hz | 31,6 °C | 28,4 °C | 12,0 / 26,3 | 3,1 A | bảo vệ nhiệt độ đầu đẩy lặp lại |
| Dư gas 120 % | 100 % | 52 Hz | 26,6 °C | 18,0 °C | 10,4 / 31,8 | 4,5 A | SC cao, áp đẩy tăng |

Po / Pk là áp tuyệt đối trung bình khi máy nén chạy. Trước khi thêm giảm tần số chống đóng băng, các sự cố thiếu gió làm máy nén
chạy tới 100 Hz với to −18 °C rồi ngắt – mở lặp lại; nay bo mạch dàn lạnh giảm tần số khi TH dàn < 2 °C như máy Inverter thật.

**📊 Trạng thái xác lập** (nút 📌 Phân tích trạng thái này): thêm hàng *Cảm biến của bộ chẩn đoán AI* có chênh lệch so với máy chuẩn;
thẻ **🔍 Dấu hiệu nhận biết sự cố** tính trực tiếp 11 nguyên nhân ở mức s = 1 tại điều kiện đang đặt (áp suất, to, tk, SH, SC, TD,
dòng điện, T gió cấp, T dàn lạnh, công suất, ΔT gió, ΔT/P) kèm cách phân biệt trong từng nhóm.

![](hinh/dau_hieu_6_tinh_trang.png)

## Bảng trạng thái xác lập dùng chung với dự án chẩn đoán

Chế độ theo thời gian nội suy trên bảng trạng thái xác lập (2 × 5 × 3 × 5 điểm) lập bằng CoolProp. Thư mục `core/bang_trang_thai/`
đi kèm **360 bảng** (nén gzip, ~3 MB) cho R32 và R410A, 9.000 – 24.000 BTU/h:

- 144 bảng các mức của thiếu gas, hỏng tiết lưu, quạt dàn lạnh 80 – 60 %, dàn nóng bẩn, quạt dàn nóng 40 %, dư gas – **chép từ**
  `AGVC_ChanDoanAC_MLP/huan_luyen/bang_trang_thai/`, cùng tên tệp (md5 của môi chất, công suất, các mức sự cố – hàm `su_co_ai.khoa_bang`);
- 32 bảng quẩn gió nóng 3 – 6 – 9 – 12 K (lập riêng; dự án chẩn đoán dịch nhiệt độ gió vào trên bảng máy chuẩn – sai khác trung bình
  0,1 K ở tk);
- 184 bảng lập cho các nguyên nhân đã tách: lưới lọc bẩn, dàn lạnh bẩn (mô hình mới: gió giảm theo đặc tính quạt lồng sóc, hệ số
  truyền nhiệt giảm – lập lại cả các mức cũ), quạt lồng sóc bẩn (20 – 100 %), quạt dàn lạnh 40 – 20 – 10 %, quạt dàn nóng
  85 – 70 – 55 – 15 – 0 %. Lưới lọc bẩn, lồng sóc bẩn chỉ đưa vào khóa tên tệp khi khác 0 nên tên bảng các sự cố khác không đổi.

Dự án chẩn đoán `AGVC_ChanDoanAC_MLP` vẫn dùng danh mục cũ (dàn lạnh bẩn 0 → 80 % gộp lưới lọc, quạt yếu 100 → 60 %): muốn bộ
chẩn đoán nhận đúng các nguyên nhân đã tách thì cập nhật `huan_luyen/su_co.py` theo `core/su_co_ai.py`, chép bảng mới rồi sinh lại
dữ liệu, huấn luyện lại.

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
core/giao_dien_su_co.py       Khung «Tình trạng máy» trên trang chính (tình trạng → nguyên nhân → mức độ s)
core/bang_trang_thai/         360 bảng trạng thái xác lập (R32, R410A × 4 công suất × các mức sự cố), *.json.gz
core/mo_hinh.py               Mô hình nhiệt động tựa ổn định (CoolProp + scipy); thêm ThongSo.quan_gio, ban_loc, ban_long_soc,
                              t_gio_vao_dn(), he_so_gio_lanh() (gió dàn lạnh theo độ bẩn lưới lọc, dàn, lồng sóc)
core/thoi_gian.py             Lập bảng trạng thái xác lập, dữ liệu cho component (quan_gio, m_gio và điện năng quạt dàn lạnh theo độ bẩn)
core/thoi_gian_template.html  Component thời gian thực: remote, bo mạch, sơ đồ, mạch điện, đồ thị, chỉ số «AI ·»
core/khong_gian.js            🏠 Mô phỏng vận hành: dòng khí 2D trong phòng (lấy từ app Mô phỏng tính nhiệt lượng)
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
