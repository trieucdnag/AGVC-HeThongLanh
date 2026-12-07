# AGVC_MoPhongACNonInverterForAI (MophongACNonInverterforAI) – Mô phỏng máy điều hòa Non-Inverter phục vụ AI chẩn đoán

Tác giả: ThS. Lê Vĩnh Triều – Bộ môn Điện lạnh, Khoa Điện, Trường Cao đẳng nghề An Giang

Bản nhân của [`AGVC_MoPhongAC_Non_Inverter`](../AGVC_MoPhongAC_Non_Inverter) (giữ nguyên mô hình máy mono tiết lưu ống mao, remote,
board mạch dàn lạnh, OLP, sơ đồ hệ thống lạnh – mạch điện, hai chế độ mô phỏng). Phần **hư hỏng được tinh chỉnh giống app
[`AGVC_MoPhongACInverterForAI`](../AGVC_MoPhongACInverterForAI)**: danh mục 6 tình trạng – 4 nhóm triệu chứng của dự án AI chẩn đoán
máy điều hòa `AGVC_ChanDoanAC_MLP` (ESP32 + PZEM-004T v3 + 3 × DS18B20), mức độ s, quẩn gió nóng, 4 cảm biến của bộ chẩn đoán;
bổ sung tình trạng 6 **Tụ máy nén yếu, hỏng** (nhóm *Lỗi điện máy nén*).

![](hinh/thoi_gian_quan_gio.png)

Ứng dụng **không dùng MQTT**, không cần `config.json` hay Secrets.

## Khác với app gốc

| Nội dung | App gốc `AGVC_MoPhongAC_Non_Inverter` | App này |
|---|---|---|
| Danh mục sự cố | 11 kịch bản + thanh trượt tự do ở thanh bên | **7 tình trạng – 5 nhóm**: 0 – 5 của dự án AI chẩn đoán (mỗi tình trạng gồm các nguyên nhân cho dấu hiệu giống nhau), 6 – tụ máy nén |
| Mức độ | % tự chọn | **Mức độ s** (0 = máy chuẩn, 1 = nặng nhất), cùng thang với app Inverter ForAI |
| Máy nén suy giảm, ống mao sai chiều dài | Có | **Bỏ** (ngoài phạm vi chẩn đoán) |
| Tụ máy nén | Hỏng (không khởi động) | **Yếu → hỏng:** mất 10 → 40 % điện dung (dòng điện tăng, máy nén nóng), s = 1 hở mạch (kêu ù, OLP ngắt – đóng lặp lại) |
| Tiết lưu | Tắc ống mao / phin lọc | **Nghẹt tiết lưu (ống mao, phin lọc)** 0 → 80 % |
| Tụ quạt dàn nóng hỏng / yếu | Quạt không quay / quay chậm | **Quạt dàn nóng yếu** 100 → 40 % (gộp vào *Giải nhiệt dàn nóng kém*) |
| Quẩn gió nóng ở dàn nóng | Không | **Có** – gió vào dàn nóng nóng hơn ngoài trời khi máy nén chạy |
| 4 cảm biến của bộ chẩn đoán | – | **T gió hồi, T gió cấp, T dàn lạnh, công suất PZEM, ΔT gió, ΔT/P** ở cả hai chế độ |
| Thẻ Dấu hiệu nhận biết sự cố | Bảng mũi tên cố định | **Tính trực tiếp** 9 nguyên nhân ở s = 1 và tụ máy nén (yếu s = 0,8, hỏng) tại điều kiện vận hành đang đặt |
| Chế độ kiểm tra (sự cố ngẫu nhiên) | Có | **Bỏ** – giáo viên chọn tình trạng trực tiếp |
| Mô phỏng vận hành | – | **🏠 Luồng gió, nhiệt độ trong phòng** theo hoạt động của máy (mô hình lấy từ app Mô phỏng tính nhiệt lượng) – nút ngay sau *Sơ đồ hệ thống lạnh* |
| Gió vào dàn nóng | Theo ngoài trời | **Thanh trượt 🌡️ Gió vào dàn nóng** 24 – 46 °C trên thanh công cụ (chỉ dàn nóng nhận, tải phòng vẫn theo ngoài trời 35 °C) |
| Điểm đo nhiệt độ trên sơ đồ hệ thống | Đầu đẩy, tk ghi chữ | **Cảm biến kẹp ống + giá trị:** đường nén, giữa dàn ngưng, trước phin lọc; nhãn **gió hồi / gió cấp** cạnh mũi tên dàn lạnh; bỏ khung *Điện dàn nóng* (tụ máy nén, tụ quạt) |
| Thanh bên | Cấu hình, kịch bản, điều kiện vận hành | **Bỏ** – mọi cài đặt trên trang chính; nút ☀️ Sáng / 🌙 Tối dưới tên tác giả |

## Danh mục tình trạng (đầu ra MLP-1)

| # | Tình trạng | Nguyên nhân (thông số mô hình, các mức) | Nhóm triệu chứng |
|---|---|---|---|
| 0 | Bình thường | – | Bình thường |
| 1 | Thiếu gas (rò rỉ) | Lượng gas 100 → 90 → 80 → 70 → 60 → 50 % định mức | Thiếu lưu lượng môi chất |
| 2 | Nghẹt tiết lưu (ống mao, phin lọc) | Mức nghẹt 0 → 20 → 40 → 60 → 80 % | Thiếu lưu lượng môi chất |
| 3 | Thiếu gió dàn lạnh | Lưới lọc bẩn 0 → 100 % · Dàn trao đổi nhiệt dàn lạnh bẩn 0 → 100 % · Quạt lồng sóc bẩn 0 → 100 % · Quạt dàn lạnh yếu (tụ quạt yếu, động cơ quạt hỏng) 100 → 10 % tốc độ; cả bốn làm gió qua dàn lạnh giảm, mức nặng làm dàn lạnh đóng băng | Thiếu gió dàn lạnh |
| 4 | Giải nhiệt dàn nóng kém | Dàn trao đổi nhiệt dàn nóng bẩn 0 → 80 % · Quạt dàn nóng yếu do tụ quạt yếu 100 → 55 % tốc độ · Quạt dàn nóng hỏng (động cơ kẹt bạc đạn, cháy cuộn dây, gãy cánh) 100 → 0 % (không quay) · **Quẩn gió nóng 0 → 12 K** | Áp suất ngưng tụ cao |
| 5 | Dư gas (nạp quá) | Lượng gas 100 → 110 → 120 % | Áp suất ngưng tụ cao |
| 6 | Tụ máy nén yếu, hỏng | Điện dung tụ máy nén mất 10 → 20 → 30 → 40 % (s = 0,2 – 0,8), s = 1: hỏng – hở mạch | Lỗi điện máy nén |

Tình trạng 6 bổ sung cho app này (MLP-1 của dự án hiện có 6 đầu ra 0 – 5). **Tụ yếu:** động cơ PSC mất điện dung cuộn đề – hiệu suất
động cơ, hệ số công suất giảm; máy R32 12.000 BTU/h ở 27/35 °C mất 40 % điện dung: dòng máy nén 4,7 → 5,6 A (+18 %), công suất +6 %, đầu đẩy
+2 K, nhiệt độ, áp suất gần như máy chuẩn; OLP nóng hơn, dễ ngắt khi tải nặng. **Tụ hỏng:** máy nén kêu ù không quay, dòng khóa rôto
≈ 5,5 × định mức vài chục giây thì OLP ngắt, nguội vài phút đóng lại – lặp lại; quạt hai dàn vẫn chạy, ΔT gió ≈ 0. Trang trạng thái
xác lập báo không có trạng thái xác lập, chỉ hiện 4 cảm biến (công suất trung bình theo chu kỳ, xung khi kêu ù).

Mức độ s nội suy tuyến tính giữa các mức: x = s·(n − 1), như app Inverter ForAI và dự án chẩn đoán. Ba nguyên nhân của
*Giải nhiệt dàn nóng kém* ở s = 1 có tác động gần bằng nhau: ở phòng 26 °C, ngoài trời 35 °C, quạt cao, máy R32 12.000 BTU/h
tk tăng từ 46,8 °C lên 54,4 °C (dàn nóng bẩn 80 %), 58,0 °C (quạt 40 %), 58,2 °C (quẩn gió 12 K).

**Quẩn gió nóng:** máy mono chạy hết công suất hoặc dừng, nên khi máy nén chạy gió vào dàn nóng = ngoài trời + ΔT; máy nén dừng thì
gió vào bằng ngoài trời. Mô hình xác lập dùng nhiệt độ này cho dàn ngưng; sơ đồ hiển thị «Gió vào …» ở dàn ngưng, bảng chỉ số có
«Gió vào dàn nóng». Dàn nóng Non-Inverter không có board mạch, không có cảm biến; phụ tải nhiệt của phòng vẫn theo ngoài trời thật.

## Hiệu chỉnh mô hình, tài liệu tham khảo (12/2026)

Mô hình xác lập là mô hình bán thực nghiệm (cân bằng lưu lượng máy nén – ống mao, ε-NTU hai dàn, tính chất môi chất CoolProp),
hiệu chỉnh ở điểm định mức to 8 °C, tk 47 °C, SH 6 K, SC 5 K, phòng 27 °C, ngoài trời 35 °C. Tháng 12/2026 hiệu chỉnh lại theo số liệu
công bố: hiệu suất máy nén theo tỉ số nén, ống mao phụ thuộc chủ yếu độ quá lạnh, phân bố gas giữa hai dàn, dàn lạnh ướt (ẩn nhiệt
theo nhiệt độ dàn), lưu lượng gió dàn lạnh 0,055 m³/s cho 1 kW.

| Đại lượng (R32 12.000 BTU/h, 27/35 °C) | Trước | Sau hiệu chỉnh | Số liệu đối chiếu |
|---|---|---|---|
| Công suất điện cả máy · EER | 1,15 kW · 3,05 | 1,06 kW · 3,32 | Panasonic CS-PN12WKH: 1,07 kW · 3,29 |
| Dòng điện cả máy | ≈ 5,45 A | ≈ 5,0 A | 4,8 A (230 V) |
| Gió dàn lạnh | 760 m³/h | 696 m³/h | 11,3 – 11,6 m³/ph |
| Năng suất / điện cả máy theo 1 K ngoài trời | −0,40 % / +2,0 % | −0,65 % / +1,6 % | −0,9 % / +1,4 % (máy R32 2,64 kW) |
| Áp hút / áp đẩy theo 1 K ngoài trời | +0,071 / +0,62 bar | +0,055 / +0,61 bar | +0,060 / +0,53 bar |
| Thiếu gas 20 %: năng suất | −8,5 % | −18 % | −22 % (máy ống mao) |
| Dư gas 20 %: năng suất · COP | +5 % · 0 % | ≈ 0 % · −14 % | −3 … −12 % · EER ≈ −12 % |

Còn lệch: năng suất giảm theo nhiệt độ ngoài trời vẫn chậm hơn số đo (−0,65 so với −0,9 %/K), nhiệt độ đầu đẩy tăng nhanh hơn
(+1,4 so với +1,0 K/K). Hệ số tụ máy nén, dòng khóa rôto 5,5 × định mức, OLP ngắt 115 °C / đóng 70 °C là ước lượng. Mô phỏng vận
hành (dòng khí 2D, không mô hình rối) chỉ đúng định tính. Thiếu gas nặng (s = 1, 50 %) cho to ≈ −13 °C: dàn lạnh đóng tuyết, bo mạch
chống đóng băng ngắt máy nén – đúng hiện tượng thực tế khi thiếu gas nặng.

**Tài liệu:**
- Bell I. H. và cs. (2014), *Pure and pseudo-pure fluid thermophysical property evaluation and the open-source thermophysical property library CoolProp*, Ind. Eng. Chem. Res. 53(6).
- Incropera F. P. và cs., *Fundamentals of Heat and Mass Transfer* – phương pháp ε-NTU.
- Choi J., Kim Y., Kim H. Y. (2003), *A generalized correlation for refrigerant mass flow rate through adiabatic capillary tubes*, Int. J. Refrigeration 26.
- Setyawan A. và cs., *Evaluation of split-type air conditioner performance under constant outdoor moisture content and varied dry-bulb temperature*, IIETA (máy R32 2,64 kW).
- Farzad M., O'Neal D. L. (1988), *An evaluation of improper refrigerant charge on the performance of a split system air conditioner with capillary tube expansion*, ESL-TR-88/07-01, Texas A&M.
- Du Z., Domanski P. A., Payne W. V. (2016), *Effect of common faults on the performance of different types of vapor compression systems*, Applied Thermal Engineering 98: 61–72.
- Kim M., Payne W. V., Domanski P. A. (2006), *Performance of a residential heat pump operating in the cooling mode with single faults imposed*, NISTIR 7350.
- Thông số kỹ thuật Panasonic CS/CU-PN12WKH-1, CS/CU-N12VKH (Non-Inverter R32 12.000 BTU/h); Daikin FTKF35ZVMV, FTHF35XVMV (lưu lượng gió).
- ANSI/ASHRAE Standard 55 – chênh nhiệt độ đầu – cổ chân 3 °C (ngồi), 4 °C (đứng); Liu S. và cs. (2017), gió lùa cổ chân, Indoor Air 27(4).
- Stam J. (1999), *Stable Fluids*, SIGGRAPH – mô hình dòng khí của Mô phỏng vận hành.
- ACHR News – tụ ngâm yếu làm tăng dòng, nhiệt độ động cơ, giảm hệ số công suất; dung sai tụ ngâm ±6 %.

## Sử dụng

App **không dùng thanh bên**: mọi cài đặt nằm trên trang chính.

- **Dưới tên tác giả:** nút giao diện **☀️ Sáng / 🌙 Tối** của sơ đồ mô phỏng.
- **Khung cài đặt** (dùng cho cả hai chế độ): môi chất lạnh (R32 / R410A / R22), năng suất lạnh 9.000 – 24.000 BTU/h,
  *🛠️ Tình trạng máy (đầu ra của MLP)* → *Nguyên nhân* (tình trạng 3, 4) → *Mức độ s*, vi sai thermostat 1 – 3 K.
  Dưới thanh trượt mức độ hiện giá trị thông số vật lý và nhóm triệu chứng. Đổi tình trạng khi máy đang chạy để thấy hệ thống phản ứng.

**⏱️ Mô phỏng theo thời gian** (mặc định): bật máy bằng remote; thanh trượt **🌡️ Gió vào dàn nóng** (24 – 46 °C, Chế độ Auto) đổi
nhiệt độ không khí vào giải nhiệt dàn nóng ngay khi máy đang chạy – tk, áp đẩy, dòng điện thay đổi theo; tải nhiệt của phòng vẫn theo
ngoài trời 35 °C (dàn nóng đặt chỗ nắng nóng, ban công kín…), quẩn gió nóng cộng thêm khi máy nén chạy. Chế độ Manual dùng chung giá trị
này (*Gió vào dàn nóng* trong khung Manual); bảng chỉ số dưới sơ đồ có nhóm «AI ·» – 4 cảm biến của bộ chẩn đoán
và 2 đặc trưng dẫn xuất, cùng «Gió vào dàn nóng». Mục *ℹ️ Board mạch điều khiển* tóm tắt thermostat, trễ 3 phút, DRY, chống đóng băng,
OLP, tụ điện. **Sơ đồ hệ thống lạnh** có thêm 3 cảm biến kẹp ống (chỉ ghi vị trí và nhiệt độ): đường nén (ống đẩy máy nén → dàn ngưng, T2), giữa dàn ngưng (nhiệt độ ngưng tụ tk), đường lỏng trước phin lọc (= tk − SC; còn bọt hơi thì ≈ tk); nhãn *Gió hồi* và *Gió cấp* (kèm Δt) đặt cạnh mũi tên gió trên, dưới dàn lạnh; bảng chỉ số có các dòng tương ứng. Chế độ Auto / Manual, sơ đồ cấp nguồn cục lạnh / cục nóng, nhật ký, đồ thị diễn biến, lgP-h trực tiếp giữ như app gốc.

![](hinh/so_do_diem_do_nhiet.png)

Mô phỏng lại **lần kiểm tra chuẩn** của bộ chẩn đoán: remote COOL, 18 °C, quạt cao, tua nhanh 30 phút, đọc nhóm «AI ·» sau phút 20
(máy nén chạy liên tục vì phòng chưa đạt 18 °C). Khi phòng đã đạt nhiệt độ đặt, máy mono đóng – ngắt theo thermostat nên các cảm biến
dao động theo chu kỳ.

### 🏠 Mô phỏng vận hành

Nút **🏠 Mô phỏng vận hành** (ngay sau *Sơ đồ hệ thống lạnh*, trước hai *Sơ đồ cấp nguồn*) thay sơ đồ bằng **mặt cắt đứng căn phòng** đang được điều hòa;
remote, board mạch, bảng chỉ số vẫn hoạt động bình thường.

![](hinh/khong_gian_dieu_hoa.png)

- **Mô hình dòng khí** lấy từ app [`AGVC_MoPhongTinhNhietLuong`](../AGVC_MoPhongTinhNhietLuong): Navier–Stokes không nén 2D, lưới so le 5 cm,
  *stable fluids*, áp suất giải bằng gradient liên hợp, lực nổi Boussinesq; dàn lạnh treo tường ở tường đầu phòng, gió hồi qua mặt trên;
  phòng theo mô hình phòng của chế độ Auto (16 m² → dài 4,5 m, cao 3 m), một người làm việc và bàn máy tính (vật cản + nguồn nhiệt).
- **Máy điều khiển luồng gió:** lưu lượng theo tốc độ quạt dàn lạnh (L – M – H – Turbo, Auto) và sự cố quạt dàn lạnh yếu, dàn lạnh bẩn;
  nhiệt độ gió cấp lấy từ mô phỏng máy – máy nén nghỉ theo thermostat thì gió cấp gần bằng nhiệt độ phòng; SWING đảo cánh 5 – 60°,
  tắt đảo gió cánh đứng ở 25°; tắt máy thì không còn luồng gió, chỉ còn đối lưu tự nhiên.
- **Nguồn nhiệt đặt đúng chỗ** theo tải của mô hình phòng: tường bao (65 % tải kết cấu) và mái – trần (35 %) – không khí sát mặt kết cấu
  hồi phục về nhiệt độ bề mặt trong; người, thiết bị (luồng khí nóng bốc lên); nắng (khi bật). Mũi tên đỏ chuyển động kèm công suất kW;
  ban đêm ngoài trời mát hơn phòng thì mũi tên đổi màu xanh, chiều ra ngoài.
- **Nhiệt độ gió hồi** ghi ngay tại miệng hồi phía trên dàn lạnh, cạnh nhãn *Gió cấp* ở cửa thổi – hiệu hai giá trị là ΔT gió qua dàn lạnh.
- **Nhiệt độ trung bình phòng bám theo mô phỏng chính** (mô hình phòng 2 nút nhiệt); mô hình 2D cho **phân bố** nhiệt độ, vận tốc trong phòng.
  Luồng gió chạy theo thời gian thực, không tua nhanh theo tốc độ mô phỏng.
- **Hiển thị:** nền nhiệt độ (12 – 36 °C) / vận tốc (0 – 3 m/s) / không màu, hạt gió, luồng nhiệt, nhãn, khung vùng làm việc;
  **bấm vào phòng để thả khói thử**, rê chuột đọc nhiệt độ – vận tốc tại điểm.
- **Số đo:** trạng thái máy, quạt, nhiệt độ phòng, gió cấp, nhiệt độ TB và vận tốc TB vùng làm việc (0,1 – 1,8 m, cách tường 0,5 m),
  % diện tích gió lùa (v > 0,25 m/s), ΔT đầu – cổ chân (1,1 m – 0,1 m), tải nhiệt vào phòng, năng suất lạnh hiện đang cấp;
  tô đỏ khi vượt khuyến nghị tiện nghi ASHRAE 55 hoặc máy không đủ năng suất.

Gợi ý: so sánh quạt Cao và Thấp (gió cấp lạnh hơn, luồng rơi gần máy); bật – tắt SWING; chọn *Thiếu gió dàn lạnh* (quạt yếu 60 %) –
luồng gió không tới cuối phòng; quan sát lúc máy nén nghỉ theo thermostat – gió cấp ấm lên, phòng phân tầng nhiệt.

**📊 Trạng thái xác lập** (nút 📌 Phân tích trạng thái này): khung *🎛️ Điều kiện vận hành* (gió hồi, ngoài trời, tốc độ quạt dàn lạnh);
hàng *Cảm biến của bộ chẩn đoán AI* có chênh lệch so với máy chuẩn; thẻ **🔍 Dấu hiệu nhận biết sự cố** tính trực tiếp 9 nguyên nhân
ở mức s = 1 (áp suất, to, tk, SH, SC, TD, dòng điện, T gió cấp, T dàn lạnh, công suất, ΔT gió, ΔT/P) kèm cách phân biệt trong
từng nhóm. Chuyển từ Chế độ Manual sang trang này: độ bẩn hai dàn, tốc độ quạt dàn nóng đặt tay được giữ thêm vào tình trạng máy
(lấy mức nặng hơn) cho tới khi chọn lại tình trạng.

![](hinh/dau_hieu_6_tinh_trang.png)

Bảng trạng thái xác lập của chế độ theo thời gian (14 × 17 × 4 điểm) lập bằng CoolProp mỗi khi đổi tình trạng – dưới 6 giây,
nên app không kèm bảng lập sẵn.

## Chạy trên máy

**Windows**
```bat
cd AGVC_MoPhongACNonInverterForAI
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python -m streamlit run app.py
```

**macOS**
```bash
cd AGVC_MoPhongACNonInverterForAI
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m streamlit run app.py
```

Nên dùng Python 3.12. Trình chiếu trong mạng LAN: thêm `--server.address 0.0.0.0`.

**Bộ cài Windows:** kho `AGVC-PhanMem` → Actions → *Xuất bộ cài Windows* → gói `mo-phong-ac-non-inverter-for-ai`
(file `AGVC_MoPhongACNonInverterForAI_Setup_Windows_….exe`, cổng 8539).

## Streamlit Community Cloud

| Ô | Giá trị |
|---|---|
| Repository | `trieucdnag/AGVC-HeThongLanh` |
| Branch | `main` |
| Main file path | `AGVC_MoPhongACNonInverterForAI/app.py` |
| App URL (gợi ý) | `agvc-mophongacnoninverterforai` |
| Python version (Advanced settings) | 3.12 |
| Secrets | để trống |

## Cấu trúc mã

```
app.py                  Giao diện Streamlit: trang theo thời gian (mặc định) và trang trạng thái xác lập
core/su_co_ai.py        Danh mục 7 tình trạng – 5 nhóm (0 – 5 cùng cấu trúc với app Inverter ForAI, 6 – tụ máy nén), mức độ s
core/giao_dien_su_co.py Khung «Tình trạng máy» trên trang chính (tình trạng → nguyên nhân → mức độ s)
core/mo_hinh.py         Mô hình máy mono ống mao (CoolProp + scipy); thêm TinhTrang.quan_gio, kết quả t_gio_vao_dn
core/giao_dien.py       Dữ liệu gửi cho component (thêm quan_gio)
core/mono_template.html Component thời gian thực: remote, board mạch, sơ đồ, mạch điện, đồ thị, chỉ số «AI ·», gió vào dàn nóng
core/khong_gian.js      🏠 Mô phỏng vận hành: dòng khí 2D trong phòng (lấy từ AGVC_MoPhongTinhNhietLuong), ghép vào component
core/tinh_chat.py       Giữ như app gốc
```

## Giới hạn mô hình

Như app gốc: mô hình tựa ổn định, bỏ qua tổn thất áp trên ống và dàn, quá độ dùng khâu quán tính bậc nhất, bỏ qua đóng tuyết làm
giảm gió; OLP mô phỏng theo nhiệt độ đĩa lưỡng kim. Ở trạng thái xác lập, T gió cấp tính theo toàn bộ năng suất lạnh nên ΔT gió lớn
hơn chế độ theo thời gian (có mô hình ẩm phòng). Kết quả đúng xu hướng, gần đúng về trị số; dùng cho giảng dạy và thử nghiệm
thuật toán chẩn đoán.
