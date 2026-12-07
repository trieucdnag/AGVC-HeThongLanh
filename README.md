# AGVC – Bộ phần mềm phân tích đồ thị lgP-h hệ thống lạnh

<img src="docs/images/logo_truong.png" width="90" align="left">

**Trường Cao đẳng nghề An Giang** – Khoa Điện – Bộ môn Điện lạnh  
Tác giả: **ThS. Lê Vĩnh Triều**
<br clear="left">

Bốn ứng dụng Streamlit vẽ chu trình lạnh trên đồ thị lgP-h, tính toán nhiệt động bằng **CoolProp**, nhận số liệu
**nhập tay** hoặc **thời gian thực qua MQTT (HiveMQ Cloud)** từ ESP32. Chạy được trên Windows, macOS, mạng LAN
và **Streamlit Community Cloud**.

| Thư mục | Hệ thống | Cổng máy | Topic MQTT |
|---|---|---|---|
| [`AGVC_Motcap`](AGVC_Motcap) | Một cấp nén – quá nhiệt, quá lạnh | 8501 | `AGVC/HTL1C/data` |
| [`AGVC_KhoLanh`](AGVC_KhoLanh) | Kho đông – kho mát (1 máy nén, 2 t0, van EPR) | 8502 | `AGVC/HTL/data` |
| [`AGVC_HaiCap`](AGVC_HaiCap) | Hai cấp nén, bình trung gian có ống xoắn | 8503 | `AGVC/HTL2C/data` |
| [`AGVC_GhepTang`](AGVC_GhepTang) | Ghép tầng (cascade), 2 môi chất; tầng thấp R23, R744, R170, R1150, **R404A** (bộ R404A / R290, t0 ≈ −40 °C) | 8504 | `AGVC/HTLGT/data` |
| [`AGVC_ESP32_GiaLap`](AGVC_ESP32_GiaLap) | Sketch ESP32 giả lập dữ liệu cho cả 4 ứng dụng, có chế độ sự cố | – | cả 4 topic |
| [`AGVC_MoPhongAC_Inverter`](AGVC_MoPhongAC_Inverter) | **Mô phỏng hoạt cảnh** máy điều hòa **Inverter** (máy nén biến tần) – hai chế độ: **theo thời gian** (remote, phòng, bo mạch dàn lạnh – dàn nóng, tua nhanh, nhật ký) và **trạng thái xác lập**; hệ thống một cấp: đường ống, dòng gas, máy nén, quạt, van EEV 0–450 xung, **remote** (COOL/DRY/FAN, quạt, TURBO, ECO, SLEEP), **sơ đồ mạch điện** (bo mạch dàn lạnh, dây truyền thông, EMI – PFC – DC bus – IPM – máy nén BLDC, quạt DC, EEV, cảm biến), 9 sự cố (có hư hỏng van EEV), chế độ kiểm tra | 8501 | không dùng |
| [`AGVC_MoPhongACInverterForAI`](AGVC_MoPhongACInverterForAI) | **MophongACInverterforAI** – bản nhân của `AGVC_MoPhongAC_Inverter` **phục vụ dự án AI chẩn đoán máy điều hòa** (ESP32 + PZEM-004T + 3 × DS18B20, MLP): danh mục hư hỏng khớp dự án – **6 tình trạng – 4 nhóm triệu chứng** (bình thường; thiếu gas; hỏng tiết lưu (hư coil, kẹt thân van, hỏng board); thiếu gió dàn lạnh = dàn lạnh bẩn | quạt dàn lạnh yếu; giải nhiệt dàn nóng kém = dàn nóng bẩn | quạt dàn nóng yếu | **quẩn gió nóng**; dư gas), **mức độ s 0 – 1** cùng thang với dữ liệu huấn luyện, bỏ máy nén suy giảm; hiển thị **4 cảm biến của bộ chẩn đoán** (T gió hồi, T gió cấp, T dàn lạnh, công suất) và ΔT/P; bảng dấu hiệu 6 tình trạng tính trực tiếp; mọi cài đặt trên trang chính, nút Sáng / Tối dưới tên tác giả; **240 bảng trạng thái xác lập dùng chung tên tệp với dự án chẩn đoán** | 8501 | không dùng |
| [`AGVC_MoPhongACNonInverterForAI`](AGVC_MoPhongACNonInverterForAI) | **MophongACNonInverterforAI** – bản nhân của `AGVC_MoPhongAC_Non_Inverter` (máy mono, tiết lưu ống mao, kèm remote) **phục vụ dự án AI chẩn đoán máy điều hòa**, danh mục hư hỏng giống `AGVC_MoPhongACInverterForAI` – **6 tình trạng – 4 nhóm triệu chứng** (bình thường; thiếu gas; nghẹt tiết lưu (ống mao, phin lọc); thiếu gió dàn lạnh = dàn lạnh bẩn | quạt dàn lạnh yếu; giải nhiệt dàn nóng kém = dàn nóng bẩn | quạt dàn nóng yếu | **quẩn gió nóng**; dư gas) + **tụ máy nén yếu, hỏng**, **mức độ s 0 – 1**, bỏ máy nén suy giảm, ống mao sai chiều dài; **thanh trượt gió vào dàn nóng**; hiển thị **4 cảm biến của bộ chẩn đoán** (T gió hồi, T gió cấp, T dàn lạnh, công suất) và ΔT/P ở cả hai chế độ; bảng dấu hiệu 6 tình trạng tính trực tiếp; **🏠 mô phỏng vận hành** – luồng gió, nhiệt độ trong phòng theo hoạt động thực tế của máy (mô hình dòng khí 2D lấy từ `AGVC_MoPhongTinhNhietLuong`); mọi cài đặt trên trang chính, nút Sáng / Tối dưới tên tác giả | 8501 | không dùng |
| [`AGVC_MoPhongKhoLanh`](AGVC_MoPhongKhoLanh) | **Mô phỏng theo thời gian** kho mát – kho đông: cụm 3 máy nén song song (2 chạy – 1 dự phòng), R404A, van tiết lưu nhiệt TXV, thermostat – pump-down, xả đá điện trở, 13 sự cố, chế độ kiểm tra; **mạch động lực, mạch điều khiển (bậc thang đứng thanh 1 – 0, ký hiệu kiểu JIS) và tủ điện điều khiển**, **sơ đồ đấu dây chi tiết bộ điều khiển cụm máy nén A1 và bộ điều khiển kho TC1, TC2** (cầu đấu, rơ-le ngõ ra, cảm biến 4–20 mA, đầu dò NTC, thông số cài đặt) phát lại cùng mô phỏng (contactor, rơ-le nhiệt, đèn báo, đồng hồ V – A, bộ điều khiển cụm và bộ điều khiển kho, bấm thiết bị xem trạng thái – giá trị đo), bảng kê thiết bị | 8501 | không dùng |
| [`AGVC_MoPhongHapThu`](AGVC_MoPhongHapThu) | **Mô phỏng theo thời gian** điều hòa trung tâm dùng chiller hấp thụ LiBr – nước hai cấp (hơi 8 bar) 300 RT, tháp giải nhiệt, tải tòa nhà, chống kết tinh, khí không ngưng, 13 sự cố, chế độ kiểm tra | 8501 | không dùng |
| [`AGVC_MoPhongVRV`](AGVC_MoPhongVRV) | **Mô phỏng theo thời gian** điều hòa không khí trung tâm VRV kiểu Daikin bơm nhiệt (hệ 2 ống): dàn nóng 30 HP hai mô-đun, 14 dàn lạnh đủ các kiểu, chọn chế độ hệ thống, đảo van 4 ngả, xung đột chế độ, VRT, hồi dầu, xả đá, mã lỗi kiểu Daikin, 15 sự cố, chế độ kiểm tra, kiểm tra thiết kế ống (bộ chia REFNET chữ Y) và gas bổ sung, **bộ điều khiển trung tâm** giao diện kiểu Daikin Cloud Service (danh sách thiết bị, bảng điều khiển chung, giới hạn nhiệt độ, hạn chế remote, lịch vận hành, liên động báo cháy, điện năng từng dàn, lịch sử cảnh báo) | 8501 | không dùng |
| [`AGVC_MoPhongAC_Non_Inverter`](AGVC_MoPhongAC_Non_Inverter) | **Mô phỏng hoạt cảnh** máy điều hòa không khí **Non-Inverter** (mono) tiết lưu **ống mao** – hai chế độ (giống app Inverter): **theo thời gian** (Chế độ Auto – vận hành tự động / Chế độ Manual – đặt nhiệt độ ngoài trời, gió vào dàn lạnh) và **trạng thái xác lập** (lgP-h chi tiết, điểm trạng thái, so sánh với máy chuẩn); máy nén rôto tốc độ cố định, quạt dàn nóng 1 tốc độ, quạt dàn lạnh 3 tốc độ, **remote hồng ngoại** (ON/OFF, MODE, TEMP, FAN, SWING, SLEEP, TURBO, LIGHT, TIMER), bo mạch dàn lạnh (thermostat, trễ 3 phút, hút ẩm, chống đóng băng), OLP máy nén, phòng nhiệt – ẩm, lgP-h trực tiếp, đặc tính ống mao theo tải, **sơ đồ mạch điện mô phỏng hoạt động** (rơ-le RY1, rơ-le quạt H–M–L, OLP, máy nén C/R/S, tụ, dòng từng nhánh, cảm biến NTC hiển thị U – R – nhiệt độ quy đổi), 11 sự cố, chế độ kiểm tra | 8501 | không dùng |
| [`AGVC_DieuKhienSuCoKhoLanh`](AGVC_DieuKhienSuCoKhoLanh) | **Mô hình điều khiển và giả lập sự cố hệ thống kho lạnh** – hai chế độ: **mô phỏng** theo thời gian và **thông số thực tế** nhận số đo của mô hình qua MQTT (HiveMQ) để dựng lại chu trình, so sánh mô hình chuẩn, gợi ý chẩn đoán; mô hình thực hành 2 buồng (mát +2 °C, đông −18 °C), một máy nén kín 3 pha R404A: van bypass gas nóng **KVC** + van phun lỏng, **KVL**, **KVP**, **KVR/KVD**, hồi nhiệt lỏng – hơi, lưu lượng kế, xả đá điện trở / gas nóng, điều khiển máy nén theo thermostat hoặc rơ-le áp suất (KP17W), 12 sự cố (kèm cách tạo trên thiết bị thực), chế độ kiểm tra, **tính toán thiết bị để chế tạo mô hình thực tế** | 8501 | không dùng |
| [`AGVC_MoPhongMayDaVien`](AGVC_MoPhongMayDaVien) | **Mô phỏng hoạt động** hệ thống lạnh **máy sản xuất nước đá viên** R404A một cấp nén (1000 kg/ngày): sơ đồ động, khay đá có nước tuần hoàn, đường gas nóng tách đá, lgP-h, bảng điểm nút, tính tải lạnh làm đá, công thức thế số, chu trình làm đá (giữa / đầu / cuối mẻ) và **chế độ ra đá** xả gas nóng (tính thời gian ra đá), đủ van điện từ – rơ-le bảo vệ, **tủ điện điều khiển** tương tác (đèn báo, vôn kế, ampe kế, công tắc, nút dừng khẩn) kèm chẩn đoán; chạy bằng trình duyệt hoặc Streamlit | 8501 | không dùng |
| [`AGVC_MoPhongWaterChiller`](AGVC_MoPhongWaterChiller) | **Mô phỏng theo thời gian** điều hòa trung tâm **Water Chiller giải nhiệt nước**, máy nén **ly tâm** R134a 200 RT (IGV, bơm dầu, khởi động sao – tam giác, EXV): tháp giải nhiệt, bơm nước giải nhiệt và bơm nước lạnh 1 chạy – 1 dự phòng, van bypass ΔP, **AHU** và 3 **FCU**, không gian điều hòa; **tủ điện điều khiển** (công tắc TAY – TẮT – TỰ ĐỘNG, trình tự khởi động – dừng, liên động công tắc dòng, bảo vệ, thử rơ le nhiệt, dừng khẩn), nhật ký vận hành; chạy bằng trình duyệt hoặc Streamlit | 8501 | không dùng |
| [`AGVC_MoPhongTuLanhSBS`](AGVC_MoPhongTuLanhSBS) | **Mô phỏng theo thời gian** tủ lạnh **Side-by-Side Inverter** hai dàn lạnh, **một van tiết lưu điện tử 3 ngả** (1 đầu vào lỏng – 2 đầu ra cấp dàn ngăn đông và dàn ngăn mát, 0 – 500 bước), van một chiều ống hút dàn đông, hồi nhiệt lỏng – hơi, ống sưởi chống đọng sương; môi chất **R600a / R134a / R290**; 5 tình huống: **hoạt động 24 h** (lịch mở cửa, tổng kết kWh/ngày), **tủ mới chạy**, **tủ đạt độ ngăn đông**, **tủ đạt độ ngăn mát**, **tủ đang xả đá**; điều khiển tự động lạnh luân phiên – kéo nhiệt – thu hồi gas – xả đá hoặc bằng tay; **sơ đồ mạch điện board mạch chính mô phỏng hoạt động** (IPM, driver van EEV, 3 quạt DC, 5 cảm biến NTC, relay xả đá, nhật ký sự kiện), **12 sự cố có mã lỗi** kèm cách kiểm tra; áp suất psi; lgP-h, bảng điểm nút, công thức thế số, so sánh ba môi chất; chạy bằng trình duyệt hoặc Streamlit | 8501 | không dùng |
| [`AGVC_MoPhongTuLanhMono`](AGVC_MoPhongTuLanhMono) | **Mô phỏng theo thời gian** tủ lạnh **mono 2 cửa** (ngăn đông trên – ngăn mát dưới) **một dàn lạnh**, quạt dàn lạnh, cửa gió chỉnh tay, máy nén tốc độ cố định (PTC, OLP), ống mao hàn ống hút, thermostat cơ, **xả đá tự động bằng timer 4 chân** (sò xả đá, cầu chì nhiệt, điện trở xả đá); **sơ đồ mạch điện mô phỏng hoạt động** (dây có điện, tiếp điểm, điện áp chân timer, dòng từng nhánh, nhật ký sự kiện), 8 sự cố (mạch điện, thiếu gas, xì hết gas) kèm cách kiểm tra; R600a / R134a; 5 tình huống; lgP-h, công thức thế số; chạy bằng trình duyệt hoặc Streamlit | 8501 | không dùng |
| [`AGVC_MoPhongTuLanhInverter`](AGVC_MoPhongTuLanhInverter) | **Mô phỏng theo thời gian** tủ lạnh **2 cửa Inverter** (ngăn đông trên – ngăn mát dưới) một dàn lạnh, điều khiển bằng **board mạch**: máy nén **BLDC biến tần qua IPM** (43 – 143 Hz, điều tần PI theo ngăn đông), **quạt dàn lạnh và quạt dàn ngưng DC** (PWM, tín hiệu FG), **damper điện**, 4 cảm biến **NTC**, relay – điện trở xả đá, cầu chì nhiệt; **sơ đồ khối board mô phỏng hoạt động** (bus DC 310 V, nguồn 12 V / 5 V, điện áp chân cảm biến, tín hiệu điều khiển, nhật ký sự kiện), **mã lỗi**, 9 sự cố kèm cách kiểm tra, chế độ test; R600a / R134a; 5 tình huống, tổng kết kWh/ngày; lgP-h, công thức thế số; chạy bằng trình duyệt hoặc Streamlit | 8501 | không dùng |
| [`AGVC_MoPhongMoHinhKhoLanh`](AGVC_MoPhongMoHinhKhoLanh) | **Mô phỏng theo thời gian mô hình kho lạnh – đường đi môi chất, nhiệt độ và áp suất trực tiếp trên bản vẽ mặt đứng** (BV-01) của mô hình thực hành «Mô hình điều khiển và giả lập sự cố hệ thống kho lạnh»: khung 2420 × 780 × 1900 mm đúng tỉ lệ, thiết bị – van – ống đúng vị trí lắp, số hiệu trùng BV-03; màu ống theo trạng thái môi chất R404A, vệt chạy theo lưu lượng, nét ống đúng cỡ 1/2" – 3/8" – 1/4"; đồng hồ P1–P5, lưu lượng kế, mức lỏng bình chứa, dàn ngưng ngập lỏng khi KVR tiết lưu; van KVC, KVL, KVP, KVR, KVD, phun lỏng, SV1–SV3 mở – đóng – tiết lưu; tốc độ ×1 (thời gian thực) – ×180, tạm dừng, chạy nhanh +10 phút / +1 giờ; điều khiển AUTO (thermostat ĐK1, ĐK2 chỉnh được nhiệt độ cài đặt, vi sai; điều kiện xả đá chỉnh được: phương pháp điện trở / gas nóng, chu kỳ, nhiệt độ kết thúc, thời gian tối đa, nhỏ giọt, trễ quạt; máy nén liên tục – KVC hoặc theo thermostat) hoặc MAN bằng đèn, nút START/STOP/RESET, công tắc COS, SA1–SA8 trên mặt tủ điện; giá trị đo P1–P5, TT1–TT12 hiện tại chỗ trên đường ống và trong hai buồng; đá bám dàn đông, núm tải giả R1/R2, công tắc sự cố S1 quạt dàn ngưng, S2 cuộn SV1, S3 quạt dàn đông, E-STOP, KP17W ngắt áp suất cao, chống khởi động lặp; đồ thị lgP-h chu trình đang chạy, đồ thị diễn biến, nhật ký vận hành; **sơ đồ mạch động lực và mạch điều khiển (kiểu JIS) mô phỏng hoạt động**; thu phóng, kéo bản vẽ; số liệu tính trước bằng mô hình của `AGVC_DieuKhienSuCoKhoLanh`; chạy bằng trình duyệt hoặc Streamlit | 8516 | không dùng |
| [`AGVC_MoPhongThietBiDienTuLanh`](AGVC_MoPhongThietBiDienTuLanh) | **Mô phỏng cấu tạo và nguyên lý 8 thiết bị điện tủ lạnh mono** (cùng mạch `AGVC_MoPhongTuLanhMono`): **thermostat** (bầu cảm biến – hộp xếp – tiếp điểm tác động nhanh), **timer xả đá 4 chân** (motor đồng bộ, hộp số, bánh cam, 3–1 / 3–4 / 3–2), **cảm biến nóng** (cầu chì nhiệt 72 °C kiểu viên nhạy nhiệt), **cảm biến lạnh** (sò lưỡng kim −5 / +10 °C), **thermic PTC**, **rơ le khởi động kiểu dòng điện**, **capa chạy**, **capa đề**; hình cắt chuyển động theo trạng thái, đồng hồ vạn năng, đồ thị đặc tính, hư hỏng giả lập; **mạch khởi động máy nén** trên mô hình động cơ một pha hai cuộn dây (PTC, PTC + capa chạy, rơ le dòng, rơ le dòng + capa đề), chênh áp lúc khởi động, điện áp nguồn, OLP, giản đồ vectơ; chạy bằng trình duyệt hoặc Streamlit | 8532 | không dùng |
| [`AGVC_MoPhongNapGasTuLanh`](AGVC_MoPhongNapGasTuLanh) | **Mô phỏng thao tác hút chân không – thử xì – nạp gas tủ lạnh mono** (lấy phần hệ thống lạnh của `AGVC_MoPhongTuLanhMono`): **thao tác thực tế** – lắp ống xanh vào van nạp, mở/khóa van thấp áp – cao áp, chuyển ống vàng sang máy hút chân không / chai nitơ / chai gas trên cân / để hở, đuổi khí ống, bật máy hút, mở van chai, trừ bì cân, cắm điện máy nén, bấm ống – hàn kín; **khí đi theo chênh lệch áp suất** (dưới 0 psig mà thông ra ngoài thì không khí ẩm lọt vào); **sự cố phát sinh theo không khí, hơi nước còn lại** (áp suất ngưng cao, nghẹt ẩm ống mao theo chu kỳ); **máy hút chân không 1,5 – 10 CFM (1/4 – 1 HP), 1 / 2 cấp, ống 1/4" + lõi van hoặc ống 3/8" tháo lõi van** và **lượng nước đọng 0 – 30 g**: lưu lượng hiệu dụng theo độ dẫn ống (dòng nhớt – phân tử), nước sôi trong chân không theo cân bằng nhiệt hóa hơi (có đóng băng), đồng hồ micron đứng ở áp suất hơi bão hòa đến khi hết nước, **bảng dự tính thời gian hút hết nước – đạt 500 micron** cho từng máy hút; màu ống theo nhiệt độ, bọt gas lỏng/hơi màu theo nhiệt độ, không khí ẩm hạt trắng viền đen, nitơ hạt xám, băng ẩm; nhãn t – P các điểm 2, 2', 3, 3a, 1a, 1; ống mao 3 → 3a; tự đánh giá quy trình, ghi lỗi thao tác; **tủ lạnh 2 cửa / tủ mát**; R600a / R134a / R290 | 8517 | không dùng |
| [`AGVC_MoPhongNapGasAC`](AGVC_MoPhongNapGasAC) | **Mô phỏng thao tác hút chân không – thử xì – nạp gas máy điều hòa mono** (Non-Inverter, ống mao; kế thừa `AGVC_MoPhongNapGasTuLanh` và mô hình `AGVC_MoPhongAC_Non_Inverter`): sơ đồ bố trí theo bản vẽ tác giả – dàn lạnh (lồng sóc quay từ dưới lên), ống nối với **4 rắc co thao tác được (mở / siết hở / siết kín)**, **van 2 ngả – van 3 ngả có cửa nạp**, dàn nóng (bình tách lỏng, máy nén rôto, quạt hút gió phải → trái, cánh quay trên hình elip, dàn ngưng, phin lọc, ống mao); **2 tình huống**: lắp đặt mới (dàn nóng có sẵn gas, nạp bổ sung theo chiều dài ống) và lắp đặt sau khi sửa chữa (nạp lại toàn bộ); **giả lập sự cố rắc co**: dàn lạnh kín / không kín × dàn nóng kín / không kín (bôi bọt tìm chỗ xì, loe lại – siết); mở – khóa van chặn bằng lục giác, remote (trễ 3 phút), nạp hơi / **nạp lỏng** (R410A), đuổi gió ống; 9 000 – 24 000 BTU/h; R32 / R410A / R22; tự đánh giá quy trình, ghi lỗi thao tác | 8518 | không dùng |
| [`AGVC_MoPhongWL230`](AGVC_MoPhongWL230) | **Mô phỏng theo thời gian mô hình thí nghiệm quá trình ngưng tụ GUNT WL 230**: bình thủy tinh đun sôi nước cất bằng điện trở 3 kW, hai ống ngưng giải nhiệt nước – **ống đồng mờ (ngưng tụ màng)** và **ống mạ vàng (ngưng tụ giọt)** có hoạt cảnh màng nước, giọt ngưng, bọt sôi; van chỉnh lưu lượng V1, V2, bơm tia nước hút chân không, van thông khí, nạp khí không ngưng, rơ-le áp suất, van an toàn; đồng hồ số T1…T7, F1, F2, P1 như bảng máy; tính Q, q, **hệ số tỏa nhiệt khi ngưng α** (thế số), so với Nusselt / Griffith; đồ thị theo thời gian, **bảng ghi số liệu thí nghiệm**, đồ thị α – Δt, xuất CSV; chạy bằng trình duyệt hoặc Streamlit | 8519 | không dùng |
| [`AGVC_MoPhongET411C`](AGVC_MoPhongET411C) | **Mô phỏng theo thời gian mô hình hệ thống lạnh nén hơi GUNT ET 411C** (R513A): máy nén kín, **dàn ngưng tụ và dàn bay hơi trong suốt** tô màu theo vùng làm mát hơi – ngưng tụ – quá lạnh / sôi – quá nhiệt, bình chứa cao áp, kính xem lỏng, lưu lượng kế, bình tách lỏng; **so sánh van tiết lưu nhiệt với ống mao 1,5 m – 3 m – 6 m**; **nạp thiếu / nạp thừa môi chất** qua bình chứa dự trữ; rơ-le áp suất PSH, PSL; đồng hồ số P1, P2, T1…T5, F1, E1; **chu trình trên đồ thị lgP-h**, bảng điểm nút, tính Q0, COP, hiệu suất máy nén (thế số), chẩn đoán; đồ thị theo thời gian, **bảng ghi số liệu thí nghiệm**, xuất CSV; chạy bằng trình duyệt hoặc Streamlit | 8520 | không dùng |
| [`AGVC_MoPhongET422`](AGVC_MoPhongET422) | **Mô phỏng theo thời gian mô hình điều chỉnh năng suất lạnh và sự cố GUNT ET 422** (R449A): một máy nén – **hai dàn bay hơi (buồng lạnh, buồng đông)**, thermostat – van điện từ – pump-down theo rơ-le áp suất thấp; **van KVP, KVC, KVL, KVR**; thiết bị hồi nhiệt (quá lạnh); **xả đá điện trở và gas nóng**; **12 sự cố giả lập, có chế độ sự cố ẩn** để sinh viên chẩn đoán; đồng hồ số P1…P5, T1…T11, F1, F2, E1; **chu trình hai mức áp suất bay hơi trên đồ thị lgP-h**, bảng điểm nút, tính Q0 từng buồng, COP (thế số); đồ thị theo thời gian, **bảng ghi số liệu thí nghiệm**, xuất CSV; chạy bằng trình duyệt hoặc Streamlit | 8521 | không dùng |
| [`AGVC_MoPhongWL102`](AGVC_MoPhongWL102) | **Mô phỏng theo thời gian mô hình thí nghiệm thay đổi trạng thái chất khí GUNT WL 102**: **bình 1 đẳng nhiệt** – không khí giam kín bị nén / giãn nở bằng dầu thủy lực (máy nén 90 W làm cả bơm chân không, **van 5/2** cầu 4 van, van tiết lưu dầu, bình chứa dầu, cảm biến mức ΔP quy ra thể tích), định luật **Boyle–Mariotte**, so sánh nén chậm – nén nhanh (đa biến); **bình 2 đẳng tích** – điện trở 300 W có **bộ điều khiển PID** (≤ 70 °C), định luật **Gay-Lussac**; hạt khí chuyển động theo mật độ, nhiệt độ; van xả khí V1, V2; đồng hồ số T1, P1, V1, T2, P2; kiểm chứng trực tiếp p·V và p/T; tính toán thế số (khối lượng khí, số mũ đa biến, công nén, nhiệt khí nhận – điện năng); 4 bài thí nghiệm dựng sẵn, tự ghi điểm đo; đồ thị **p–V, p–1/V**, **p–t ngoại suy độ không tuyệt đối**, **bảng ghi số liệu thí nghiệm**, xuất CSV; chạy bằng trình duyệt hoặc Streamlit | 8522 | không dùng |
| [`AGVC_MoPhongWL210`](AGVC_MoPhongWL210) | **Mô phỏng theo thời gian mô hình thí nghiệm quá trình bay hơi GUNT WL 210**: môi chất **R1233zd(E)** đi từ dưới lên trong **ống bay hơi thủy tinh hai lớp** Ø16/24 × 1050 mm, nước nóng chảy ngược chiều trong vỏ bọc (bình nước nóng, điện trở 2 kW có bộ điều nhiệt, bơm 3 cấp), bình góp có **ống xoắn đồng ngưng tụ** giải nhiệt nước, **van V1** chỉnh lưu lượng môi chất (tuần hoàn tự nhiên), bơm tia nước hút khí không ngưng, rơ-le áp suất, van an toàn; ống chia 70 đoạn, **hoạt cảnh từng dạng dòng chảy**: lỏng chưa sôi (A), sôi quá lạnh (B), dòng bọt (C), dòng nút (D), dòng hình khuyên (E), dòng phân tán (F), hơi quá nhiệt (G), **khủng hoảng sôi – sôi màng (K) có trễ** và khô vách; vách ống đổi màu theo nhiệt độ; **đầu dò di động** đọc nhiệt độ, độ khô, độ rỗng, q, α tại chỗ; **biên dạng nhiệt độ dọc ống** (môi chất – vách – nước nóng, như hình catalogue), q – q<sub>th</sub> – α dọc ống; đồng hồ số T1…T7, F1, F2, P1; tính toán thế số (Q, q̄, k, quá lạnh, quá nhiệt, ṁ<sub>R</sub>, q<sub>Kutateladze</sub>); 7 trạng thái đầu dựng sẵn; đồ thị theo thời gian, **bảng ghi số liệu thí nghiệm** kèm bản đồ chiều dài các dạng dòng, xuất CSV; chạy bằng trình duyệt hoặc Streamlit | 8523 | không dùng |
| [`AGVC_MoPhongET431`](AGVC_MoPhongET431) | **Mô phỏng theo thời gian mô hình các thiết bị trao đổi nhiệt trong hệ thống lạnh GUNT ET 431** (R513A): **dàn bay hơi ống cánh** (không khí / môi chất) có quạt, **dàn bay hơi tấm** (nước / môi chất), **bộ quá nhiệt ống lồng** (môi chất / môi chất) có van VQ – bypass VB, **dàn ngưng ống lồng xoắn** giải nhiệt nước; van điện từ SV1, SV2, van tiết lưu nhiệt TXV1, TXV2; mạch nước: bồn 30 lít, bơm, bộ làm mát bằng nước máy, lưu lượng kế F2, F3; **đổi cách nối nước ngược chiều / cùng chiều** (vị trí lắp đặt đúng); đóng băng dàn tấm khi thiếu nước, PSH – PSL; đồng hồ số P1, P2, T1…T13, F1…F3, E1; **dòng nhiệt từng thiết bị phía nước – phía môi chất, Δt<sub>tb</sub> logarit, k·F**, cân bằng toàn hệ thống (thế số); **chu trình 6 điểm trên đồ thị lgP-h** thể hiện quá nhiệt – quá lạnh của bộ quá nhiệt; 6 trạng thái đầu; đồ thị theo thời gian, **bảng ghi số liệu thí nghiệm**, xuất CSV; chạy bằng trình duyệt hoặc Streamlit | 8524 | không dùng |
| [`AGVC_LapRapHeThongLanh`](AGVC_LapRapHeThongLanh) | **Lắp ráp hệ thống lạnh bằng kéo thả** – **12 hệ thống, thiết bị và sơ đồ lấy theo các ứng dụng mô phỏng của bộ AGVC** (một cấp nén; máy điều hòa Non-Inverter, Inverter; cụm 3 máy nén song song; kho lạnh có điều chỉnh năng suất ET 422; hai cấp nén; ghép tầng; tủ lạnh mono, Side-by-Side; máy đá viên; Water Chiller; chiller hấp thụ LiBr – nước hai cấp): chọn hệ thống thì **thiết bị chính, thiết bị phụ có sẵn trên sơ đồ**; kéo sắp xếp, xoay, lật, **nối cửa – cửa bằng ống**; **kiểm tra theo nguyên lý** (ống nối sai, **lắp ngược chiều**, mối nối còn thiếu), gợi ý, lắp mẫu (giống sơ đồ ứng dụng gốc), **chế độ kiểm tra chấm điểm**; **vận hành**: màu ống theo trạng thái môi chất như các ứng dụng AGVC, dải trắng chạy theo chiều dòng, máy nén – quạt – bơm quay, **đổi chế độ** (làm đá / ra đá, luân phiên máy dự phòng, ngăn đông / ngăn mát), **nguyên lý từng bước**; **chọn gas lạnh** (R404A, R507A, R134a, R22, R290, R32, R410A, R717, R600a, R23/R170 ghép tầng, R1234ze…), **bảng thông số môi chất khi vận hành** (điểm trạng thái 1, 2, 3… trên ống: áp suất, nhiệt độ, nhiệt độ bão hòa, độ quá nhiệt / quá lạnh / độ khô, P0 – Pk – tỉ số nén; tính bằng CoolProp), **rà chuột lên thiết bị xem chức năng**; dùng được trên máy tính bảng; chạy bằng trình duyệt hoặc Streamlit | 8525 | không dùng |
| [`AGVC_MoPhongLapDatRA`](AGVC_MoPhongLapDatRA) | **Mô phỏng lắp đặt máy điều hòa Room Air** FTKC25UAVMV / RKC25UAVMV (R32) **theo tiêu chuẩn Daikin**, chấm điểm tự động theo **Bảng đánh giá thực hành lắp đặt RA (50 tiêu chí – 100 điểm)**: 4 bài – **dàn lạnh** (vị trí, tấm treo 7 vít – ni-vô, lỗ ϕ65, đổi ống xả, đầu côn), **dàn nóng** (vị trí, khoảng cách mặt hút, cố định chân), **ống gas – dây điện – ống nước xả** (cắt ống đếm vòng, vét – giũa, loe ống – đường kính chén loe, nhận diện chén loe lỗi, cờ lê lực, đấu dây L-N-1-2-3-⏚, đầu cos – CB, bó ống, quấn si, ống xả 1/100), **hút chân không – thử xì – vận hành** (bộ đồng hồ – bơm, giữ chân không 5 phút, thử xì 2 lần, mối nối xì ngẫu nhiên, nạp bổ sung, bảng đo thông số – kết luận, pump down) – và **bài thi toàn quy trình** 60 phút (lỗi bước trước gây hậu quả bước sau); chế độ **luyện tập** (gợi ý, giải thích lỗi) / **kiểm tra**; bảng đánh giá chi tiết, in PDF, lịch sử điểm; cùng bộ máy đóng gói SCORM 1.2 cho LMS; chạy bằng trình duyệt hoặc Streamlit | 8526 | không dùng |
| [`AGVC_MoPhongLapDatSA`](AGVC_MoPhongLapDatSA) | **Mô phỏng lắp đặt máy điều hòa SkyAir** R32 Inverter (dàn lạnh **cassette âm trần** + dàn nóng **RZF71**) theo tài liệu lắp đặt SkyAir của Daikin (bản cập nhật **Tightfit**), chấm điểm tự động **43 tiêu chí – 100 điểm**: 5 bài – **dàn lạnh cassette** (vị trí trên mặt bằng trần: tường, đèn, quạt hút, dàn lạnh khác; lấy dấu – laser – khoan thăm dò; ty treo – đai ốc kép; chỉnh độ cao theo dụng cụ dẫn hướng, ni-vô), **dàn nóng – giá đỡ ống – nước ngưng** (không gian 250/200/1 000 mm, bẫy dầu, lỗ ϕ80, ống nước ngưng nâng ≤ 675 mm, A ≤ 300 mm), **gia công – kết nối ống** (cắt, ba via, loe ϕ15,9 + thước đo loe, uốn, hàn thổi nitơ, mômen cờ lê lực, **nối ống Tightfit**), **dây điện – điều khiển** (1 pha / 3 pha, 1-2-3-⏚, P1 P2, Chính – Phụ), **thử kín nitơ 3 bước – hút chân không – vận hành** (0,3 → 1,5 → 4,0 MPa, mối nối xì ngẫu nhiên, hút ≥ 2 giờ, nạp bổ sung theo bảng, TEST, mã lỗi, bảng kiểm tra SH – SC) – và **bài thi toàn quy trình** 75 phút; luyện tập / kiểm tra, in PDF, lịch sử điểm; chạy bằng trình duyệt hoặc Streamlit | 8527 | không dùng |
| [`AGVC_MoPhongBaoTriSA`](AGVC_MoPhongBaoTriSA) | **Mô phỏng bảo trì máy điều hòa SkyAir theo 14 bước tiêu chuẩn Daikin** (cassette + RZF71), chấm điểm tự động **36 tiêu chí – 100 điểm**: 4 bài – **chuẩn bị, kiểm tra trước bảo trì, an toàn** (liên hệ khách hàng, dụng cụ, bảo hộ, xem cảm biến BRC1C mã 41 / BRC1E, tìm mã lỗi, **đo thông số trước bảo trì và nhận định dàn bẩn**, tắt CB – biển cảnh báo), **bảo trì dàn lạnh** (tháo lưới lọc, mặt nạ, hộp điều khiển, máng nước, quạt; xịt dàn 10 – 15 cm; bơm nước ngưng – van phao; lắp lại; giấu trần, áp trần, tủ đứng), **bảo trì dàn nóng** (tháo vỏ, quạt, che bo mạch – máy nén; xịt dàn micro channel ≤ 600 PSI), **sau bảo trì** (vận hành 15 phút, đo thông số sau, kiểm tra rò rỉ, cài lại tín hiệu lọc, bàn giao) – và **bài thi toàn quy trình** 60 phút; chạy bằng trình duyệt hoặc Streamlit | 8528 | không dùng |
| [`AGVC_MoPhongBaoTriRA`](AGVC_MoPhongBaoTriRA) | **Mô phỏng bảo trì máy điều hòa treo tường Room Air theo 15 bước Daikin** (FTKC25TVMV / RKC25TVMV, remote ARC480A47), chấm điểm tự động **36 tiêu chí – 100 điểm**: 4 bài – **chuẩn bị, kiểm tra trước bảo trì** (liên hệ khách hàng, dụng cụ, bảo hộ, tìm mã lỗi bằng remote – CANCEL 5 giây, **ghi Bảng đo thông số Room Air trước bảo trì và nhận định dàn bẩn**, tắt CB – biển cảnh báo, che phủ), **bảo trì dàn lạnh** (lưới lọc, mặt nạ, máng nước, áo trùm; ABUYUTORI, tách dàn; xịt dàn 20 – 30 cm, giữ quạt quay 1/8 vòng; thông ống xả; khử trùng hơi nước nóng; lắp lại, kiểm tra tổng quan), **bảo trì dàn nóng** (tháo vỏ, quạt, che chắn; xịt trong ra ngoài rồi ngoài vào; dây kết nối, dây te), **sau bảo trì** (vận hành 15 phút, đo thông số sau, hướng dẫn remote, tư vấn tiết kiệm năng lượng, app, bàn giao) – và **bài thi toàn quy trình** 60 phút; chạy bằng trình duyệt hoặc Streamlit | 8529 | không dùng |
| [`AGVC_MoPhongSuaChuaSA`](AGVC_MoPhongSuaChuaSA) | **Mô phỏng sửa chữa máy điều hòa SkyAir** theo tài liệu đào tạo sửa chữa máy Sky Air của Daikin Việt Nam (khóa 2 ngày) và **Phiếu đánh giá thực hành sửa chữa – mã lỗi A3**, chấm điểm tự động **29 tiêu chí – 100 điểm**: 6 bài – **chuẩn bị, kiểm tra sơ bộ, kiểm tra nguồn điện** (bước 1 – 3 sơ đồ chẩn đoán 9 bước); **đồng hồ ga – đo thông số – chẩn đoán chu trình lạnh** (kết nối đồng hồ ga, áp suất khi dừng máy, tính T<sub>c</sub>, T<sub>e</sub>, SH, SC theo bảng bão hòa R410A, **7 tình trạng ngẫu nhiên**: bình thường, thiếu ga, dư ga, ngưng tụ không đủ, bay hơi không đủ, máy nén yếu bơm, khí không ngưng); **remote BRC1C61 – PCB dàn nóng** (mã 40, 41 – tìm cảm biến lỗi, ý nghĩa mã lỗi, thu hồi ga BS1/BS4, chạy khẩn cấp SS1 – DS1); **chẩn đoán – sửa chữa A3** (X25A, X15A, thông mạch phao, đo X25A khi chạy khẩn cấp – bơm / phao / PCB / đường ống ngẫu nhiên, thay thế đúng phiếu trừ điểm); **chẩn đoán E4** theo lưu trình 3 bước (7 nguyên nhân ngẫu nhiên); **kiểm tra lý thuyết 25 câu** (ngân hàng 127 câu); **thi chẩn đoán toàn diện 60 phút**; luyện tập / kiểm tra, lịch sử kết quả, in bảng đánh giá, SCORM 1.2; chạy bằng trình duyệt hoặc Streamlit | 8535 | không dùng |
| [`AGVC_MoPhongHeThongLanhCoBan`](AGVC_MoPhongHeThongLanhCoBan) | **Mô phỏng hệ thống lạnh cơ bản** – dòng môi chất trong hệ thống lạnh 4 thiết bị: **3 hệ thống: điều hòa không khí, tủ mát, tủ đông** (van tiết lưu tự chỉnh độ mở theo hệ thống, nút tự chỉnh van theo SH đặt); máy nén (**pittông / rô-to lăn / xoắn ốc**, mặt cắt bên trong chuyển động: van lá, cánh gạt, túi hơi; trạng thái hơi 1 → 1a → 2c → 2 trong vỏ hạ áp / cao áp, đồ thị p–V, áp suất theo góc quay), dàn ngưng tụ giải nhiệt gió, **van tiết lưu tay**, dàn bay hơi làm lạnh không khí; màu ống theo trạng thái môi chất, vệt chạy theo lưu lượng, dàn chia vùng làm mát hơi – ngưng tụ – quá lạnh / sôi – quá nhiệt, thẻ t – P, đồng hồ hút – đẩy; **chỉnh quạt dàn ngưng, quạt dàn bay hơi, độ bẩn từng dàn (sạch / bẩn ít / bẩn nhiều), độ mở van, nhiệt độ gió vào** – trạng thái môi chất thay đổi theo (lượng nạp cố định, ngập lỏng, “đói” môi chất, rơ-le HP); **12 môi chất** (R22, R134a, R32, R410A, R404A, R407C có độ trượt nhiệt độ, R507A, R1234yf, R1234ze(E), R290, R600a, R717); lgP-h so với chu trình chuẩn, bảng điểm nút, so sánh chế độ chuẩn, tính toán thế số, chẩn đoán; chạy bằng trình duyệt hoặc Streamlit | 8530 | không dùng |
| [`AGVC_MoPhongDongChayMoiChat`](AGVC_MoPhongDongChayMoiChat) | **Mô phỏng dòng chảy môi chất trong dàn bay hơi và dàn ngưng tụ** – cơ học lưu chất dòng hai pha lỏng – hơi trong một nhánh ống nằm ngang của dàn ống cánh: **hoạt cảnh trong lòng ống** theo chế độ dòng chảy (phân tầng, gợn sóng, nút, gián đoạn, hình khuyên, khô vách, sương mù; bọt sôi, giọt lỏng, màng ngưng; lỏng và hơi chạy theo vận tốc thực từng pha), **đầu dò mặt cắt ống** (màng lỏng δ, góc khô θ) kèm tính toán thế số; **bản đồ chế độ dòng chảy G – x** Wojtan – Ursenbacher – Thome (sôi) / El Hajal – Thome – Cavallini (ngưng); hệ số rỗng Rouhani – Axelsson, hệ số trượt; **tổn thất áp suất ma sát – gia tốc – co chữ U** (Müller-Steinhagen – Heck / Friedel / Lockhart – Martinelli), Δt bão hòa do tổn thất áp suất; hệ số tỏa nhiệt dọc ống (Wojtan, Thome – El Hajal – Cavallini, Gnielinski); 6 đồ thị dọc ống, lgP-h, nhận xét thiết kế, **khảo sát số nhánh – đường kính ống – chiều dài – năng suất**, van TXV giữ độ quá nhiệt; 10 môi chất; xuất CSV; chạy bằng trình duyệt hoặc Streamlit | 8531 | không dùng |
| [`AGVC_MoPhongTinhNhietLuong`](AGVC_MoPhongTinhNhietLuong) | **Mô phỏng tính nhiệt lượng** – luồng gió lạnh, luồng nhiệt và tải lạnh trong không gian điều hoà, máy 2 cụm, **8 kiểu dàn lạnh**: treo tường, áp trần, cassette âm trần, dấu trần nối ống gió, dấu trần không ống gió, tủ đứng, đặt sàn (console), **Multi** (1 dàn nóng – 2 dàn lạnh khác kiểu); giải **Navier–Stokes 2D** trên lưới so le 5 cm (stable fluids, gradient liên hợp) có **lực nổi** cho không khí lạnh chìm; **mặt cắt đứng** và **mặt bằng sát trần**; bản đồ nhiệt độ / vận tốc, hạt gió theo đường dòng, véc-tơ, **khói thử** bấm chuột; chỉnh quạt 4 cấp, góc cánh hướng gió, đảo gió, nhiệt độ cài đặt, **số lượng dàn lạnh bố trí cách đều** khi tải > 3 HP, công suất mỗi máy, kích thước phòng nhập bằng ô số đến 24 × 16 × 6 m, **kéo thả người và bàn máy tính** trên mặt sàn; **luồng nhiệt** qua kính – tường – mái và từ người, đèn, thiết bị, gió tươi vẽ trên hình; máy **inverter** điều khiển PI, báo **thiếu công suất**; **tính tải lạnh** (rút gọn Carrier: bức xạ, truyền nhiệt, người, đèn, thiết bị, gió tươi; Q hiện – Q ẩn, SHR) và **đề xuất cỡ máy** Btu/h – HP theo kiểu dàn lạnh; số đo **vùng làm việc** (nhiệt độ, vận tốc, **% gió lùa**, **ΔT đầu – cổ chân** theo ASHRAE 55), đồ thị kéo nhiệt theo thời gian; thẻ đặc điểm – ưu nhược – lắp đặt từng kiểu máy; chạy bằng trình duyệt, Streamlit hoặc **app Android (.apk)** | 8533 | không dùng |
| [`AGVC_MoPhongDienNangAC`](AGVC_MoPhongDienNangAC) | **Mô phỏng tiêu hao điện năng máy lạnh Inverter và Non-Inverter** – hai máy cùng công suất, hai phòng giống nhau, cùng thời tiết và lịch sử dụng: Non-Inverter đóng – ngắt theo thermostat, Inverter điều khiển PI tần số máy nén; phòng hai nút nhiệt (không khí – kết cấu), bức xạ qua kính theo hướng, COP tải từng phần, tổn thất đóng – ngắt; **7 tình huống** (phòng ngủ ban đêm, văn phòng, phòng khách, phòng học, máy dư / thiếu công suất, tùy chỉnh); **hoạt cảnh** dàn lạnh – dàn nóng – máy nén (ON/OFF, Hz) – **công tơ, đồng hồ công suất**; đồ thị nhiệt độ, công suất điện, tần số, điện năng cộng dồn, điện năng từng giờ; **tiền điện theo biểu giá bậc thang 5 bậc (01/11/2026)**, CO₂, **thời gian hoàn vốn**, ảnh hưởng nhiệt độ cài đặt, COP theo tỉ lệ tải, tính toán thế số, xuất CSV; chạy bằng trình duyệt hoặc Streamlit | 8534 | không dùng |
| [`AGVC_MoPhongVRFToshiba`](AGVC_MoPhongVRFToshiba) | **Mô phỏng theo thời gian hệ thống VRF Toshiba Super MMS (R410A)** theo *Design Manual Toshiba Super MMS*: **hệ thống lạnh** – 1 – 4 module dàn nóng (Master + Slave, 28 tổ hợp 5 – 48 HP), mỗi module **2 máy nén inverter**, bình tách dầu, **van 4 ngả** đảo chiều, PMV dàn nóng, bình chứa lỏng, bình tích lỏng, **ống cân bằng dầu**, Y-joint, tối đa 12 dàn lạnh 7 kiểu (PMV, quạt); **mô phỏng trên tòa nhà** (tab đầu tiên): sơ đồ nguyên lý mặt đứng theo *Schematic diagram* của tài liệu (MMY-AP2801HT8, 12 dàn lạnh 4 tầng, Y-joint, header, dàn lạnh nối ống gió – miệng gió, remote) với môi chất chạy trong ống, gió cấp – gió hồi, gió trong ống gió; mặt bằng 3D từng tầng với đường môi chất từ dàn nóng trên mái theo trục ống đứng, bộ chia gas, Y-joint / header tới từng dàn lạnh và luồng gió trong phòng theo kiểu dàn lạnh (ống gió – miệng gió, gió hồi); kiểu xem toàn tòa nhà theo sơ đồ tài liệu (dàn nóng trên mái nối T-joint, trục ống đứng có bộ chia gas, rẽ nhánh từng tầng bằng bộ chia gas Y-joint hoặc đầu chia header, dàn lạnh nối ống gió có ống gió – miệng gió, remote, chênh cao H1 – H2 theo vị trí lắp); màu ống theo trạng thái môi chất, xếp tầng module – máy nén, chống khởi động lại, làm lạnh / sưởi, **xung đột chế độ** (hệ 2 ống); Pd, Ps, Tc, Te, TD, SH, TC1 – TC2 – TCJ, xung PMV; **hệ thống điện** – nguồn 3 pha riêng từng module qua ELCB (dây – cầu chì theo model), chỉnh lưu + PFC – DC bus – IPM C1, C2 – inverter quạt, PCB + HPS, nguồn 1 pha dàn lạnh độc lập qua hộp nối, màu dây IEC, dòng từng máy nén so với RLA – MCA – MOCP; **hệ thống điều khiển** – dây U1-U2, U3-U4, U5-U6, A-B có gói tin chạy, remote RBC-AMT31E từng dàn lạnh, điều khiển trung tâm TCB-SC642TLE (bật – tắt tất cả, 4 mức cấm thao tác), nhật ký truyền thông; **cấu hình – thiết kế**: số dàn lạnh, mã công suất 50 – 135 %, giới hạn chiều dài – chênh cao ống, cỡ ống chính, nhánh rẽ, **gas bổ sung** và nồng độ giới hạn 0,3 kg/m³; **11 sự cố có mã lỗi** (P03, P04, P05, P12, P20, F04, E01, E04, E06); chạy bằng trình duyệt hoặc Streamlit | 8536 | không dùng |
| [`AGVC_MoPhongDieuKhienAI`](AGVC_MoPhongDieuKhienAI) | **Mô phỏng hệ thống lạnh và hệ thống điều khiển AI-MLP máy điều hòa Inverter** – máy Inverter R32 12.000 BTU/h dùng nguyên mô hình của `AGVC_MoPhongAC_Inverter` (bảng trạng thái CoolProp, bo mạch dàn nóng: khởi động mềm, giới hạn tần số, EEV, bảo vệ LP · HP · TD, trễ 3 phút; phòng 2 nút nhiệt + 1 nút ẩm) được điều khiển bởi **bộ ESP32**: 11 cảm biến (SHT31 gió hồi – gió cấp, DS18B20 ×5, ADS1115 + 2 cảm biến áp suất, PZEM-004T, radar LD2410) gắn trên **sơ đồ hệ thống lạnh động** (màu ống theo trạng thái môi chất); mỗi phút **mạng nơ-ron MLP 8-32-16-3** dự báo 10 phút tới cho **27 phương án** tần số máy nén × quạt dàn lạnh, chọn phương án có **hàm mục tiêu J** nhỏ nhất (điện năng, quá nóng – quá lạnh, độ ẩm, đóng/ngắt), **logic mờ dự phòng** khi ngoài vùng dữ liệu đã học; chạy **song song với bo mạch dàn lạnh gốc** để so sánh; bảng quyết định ESP32, 4 đồ thị theo thời gian, chu trình lgP-h, chỉ tiêu điện năng – tiện nghi, chỉnh trọng số J trực tiếp; **7 tình huống** (nắng nóng, văn phòng, trời mát, 40 °C cực đoan, thiếu gas, quạt dàn nóng yếu, tùy chỉnh), 6 sự cố; kèm **bộ huấn luyện MLP** (Python) và trọng số `.h` cho ESP32; chạy bằng trình duyệt hoặc Streamlit | 8537 | không dùng |

| Một cấp nén | Kho đông – kho mát |
|---|---|
| ![](docs/images/dothi_motcap.png) | ![](docs/images/dothi_kholanh.png) |
| **Hai cấp nén** | **Ghép tầng (tầng thấp)** |
| ![](docs/images/dothi_haicap.png) | ![](docs/images/dothi_gheptang_thap.png) |

**Sơ đồ mô phỏng hoạt động trong 4 ứng dụng lgP-h** (cập nhật theo dữ liệu nhập tay / MQTT)

| Một cấp nén | Kho đông – kho mát |
|---|---|
| ![](docs/images/sodo_motcap.png) | ![](docs/images/sodo_kholanh.png) |
| **Hai cấp nén** | **Ghép tầng** |
| ![](docs/images/sodo_haicap.png) | ![](docs/images/sodo_gheptang.png) |

**Mô phỏng máy điều hòa Inverter (AGVC_MoPhongAC_Inverter)**

![](docs/images/thoi_gian_ac_inverter.png)

![](docs/images/sodo_mophong_ac_inverter.png)

![](docs/images/mach_dien_ac_inverter.png)

**Mô phỏng hệ thống lạnh kho mát – kho đông (AGVC_MoPhongKhoLanh)**

![](docs/images/sodo_mophong_kholanh.png)

![](docs/images/mach_dien_kho_lanh_dieu_khien.png)

![](docs/images/tu_dien_kho_lanh.png)

**Mô phỏng chiller hấp thụ LiBr – nước hai cấp (AGVC_MoPhongHapThu)**

![](docs/images/sodo_mophong_hapthu.png)

**Mô phỏng điều hòa trung tâm VRV bơm nhiệt (AGVC_MoPhongVRV)**

![](docs/images/sodo_mophong_vrv.png)

**Mô phỏng máy điều hòa Non-Inverter – ống mao, kèm remote (AGVC_MoPhongAC_Non_Inverter)**

![](docs/images/thoi_gian_ac_non_inverter.png)

![](docs/images/sodo_mophong_ac_non_inverter.png)

![](docs/images/mach_dien_ac_non_inverter.png)

![](docs/images/mach_dien2_ac_non_inverter.png)

**Mô hình điều khiển và giả lập sự cố hệ thống kho lạnh (AGVC_DieuKhienSuCoKhoLanh)**

![](docs/images/sodo_dieu_khien_su_co_kho_lanh.png)

**Mô phỏng điều hòa trung tâm Water Chiller giải nhiệt nước, máy nén ly tâm (AGVC_MoPhongWaterChiller)**

![](docs/images/sodo_mophong_waterchiller.png)

**Mô phỏng tủ lạnh Side-by-Side Inverter – van EEV 3 ngả cấp hai dàn lạnh (AGVC_MoPhongTuLanhSBS)**

![](docs/images/sodo_mophong_tu_lanh_sbs.png)

![](docs/images/mach_dien_tu_lanh_sbs.png)

**Mô phỏng tủ lạnh mono 2 cửa – xả đá tự động bằng timer 4 chân (AGVC_MoPhongTuLanhMono)**

![](docs/images/sodo_mophong_tu_lanh_mono.png)

![](docs/images/mach_dien_tu_lanh_mono.png)

**Mô phỏng tủ lạnh 2 cửa Inverter – board mạch điều khiển (AGVC_MoPhongTuLanhInverter)**

![](docs/images/sodo_mophong_tu_lanh_inverter.png)

![](docs/images/mach_dien_tu_lanh_inverter.png)

**Mô phỏng hút chân không – thử xì – nạp gas tủ lạnh mono (AGVC_MoPhongNapGasTuLanh)**

![](docs/images/sodo_mophong_nap_gas_tu_lanh.png)

**Mô phỏng hút chân không – thử xì – nạp gas máy điều hòa mono (AGVC_MoPhongNapGasAC)**

![](docs/images/sodo_mophong_nap_gas_dieu_hoa.png)

**Mô phỏng mô hình kho lạnh – đường đi môi chất trên bản vẽ mặt đứng (AGVC_MoPhongMoHinhKhoLanh)**

![](docs/images/sodo_mophong_mo_hinh_kho_lanh.png)

![](docs/images/dothi_mo_hinh_kho_lanh.png)

![](docs/images/mach_dien_mo_hinh_kho_lanh_dieu_khien.png)

**Mô phỏng mô hình thí nghiệm quá trình ngưng tụ GUNT WL 230 (AGVC_MoPhongWL230)**

![](docs/images/sodo_mophong_ngung_tu.png)

**Mô phỏng mô hình hệ thống lạnh nén hơi GUNT ET 411C (AGVC_MoPhongET411C)**

![](docs/images/sodo_mophong_et411c.png)

![](docs/images/dothi_et411c.png)

**Mô phỏng mô hình điều chỉnh năng suất lạnh và sự cố GUNT ET 422 (AGVC_MoPhongET422)**

![](docs/images/sodo_mophong_et422.png)

![](docs/images/dothi_et422.png)

**Mô phỏng mô hình thí nghiệm thay đổi trạng thái chất khí GUNT WL 102 (AGVC_MoPhongWL102)**

![](docs/images/sodo_mophong_wl102.png)

![](docs/images/dothi_wl102.png)

**Mô phỏng mô hình thí nghiệm quá trình bay hơi GUNT WL 210 (AGVC_MoPhongWL210)**

![](docs/images/sodo_mophong_wl210.png)

![](docs/images/dothi_wl210.png)

**Mô phỏng các thiết bị trao đổi nhiệt trong hệ thống lạnh GUNT ET 431 (AGVC_MoPhongET431)**

![](docs/images/sodo_mophong_et431.png)

![](docs/images/dothi_et431.png)

**Lắp ráp hệ thống lạnh bằng kéo thả – kiểm tra theo nguyên lý, vận hành (AGVC_LapRapHeThongLanh)**

![](docs/images/lap_rap_he_thong_lanh.png)

![](docs/images/lap_rap_kiem_tra.png)

![](docs/images/lap_rap_thong_so.png)

**Mô phỏng lắp đặt máy điều hòa Room Air theo tiêu chuẩn Daikin (AGVC_MoPhongLapDatRA)**

![](docs/images/lap_dat_ra_menu.png)

![](docs/images/lap_dat_ra_hut_chan_khong.png)

**Mô phỏng lắp đặt máy điều hòa SkyAir – cassette âm trần, thử kín nitơ, Tightfit (AGVC_MoPhongLapDatSA)**

![](docs/images/lap_dat_sa_menu.png)

![](docs/images/lap_dat_sa_thu_kin.png)

**Mô phỏng bảo trì máy điều hòa SkyAir – 14 bước Daikin (AGVC_MoPhongBaoTriSA)**

![](docs/images/bao_tri_sa_menu.png)

![](docs/images/bao_tri_sa_dan_lanh.png)

**Mô phỏng bảo trì máy điều hòa Room Air – 15 bước Daikin (AGVC_MoPhongBaoTriRA)**

![](docs/images/bao_tri_ra_menu.png)

![](docs/images/bao_tri_ra_dan_lanh.png)

**Mô phỏng hệ thống lạnh cơ bản (AGVC_MoPhongHeThongLanhCoBan)**

![](docs/images/sodo_mophong_hethonglanh_coban.png)

**Mô phỏng dòng chảy môi chất trong dàn bay hơi và dàn ngưng tụ (AGVC_MoPhongDongChayMoiChat)**

![](docs/images/mophong_dongchay_moichat.png)

![](docs/images/mophong_dongchay_moichat_bando.png)

**Mô phỏng tính nhiệt lượng – luồng gió, luồng nhiệt, tải lạnh, 8 kiểu dàn lạnh máy 2 cụm (AGVC_MoPhongTinhNhietLuong)**

![](docs/images/mophong_tinhnhietluong_dieuhoa.png)

![](docs/images/mophong_tinhnhietluong_8kieu.png)

![](docs/images/mophong_tinhnhietluong_tailanh.png)

![](docs/images/mophong_tinhnhietluong_nhieumay.png)

**Mô phỏng tiêu hao điện năng máy lạnh Inverter và Non-Inverter (AGVC_MoPhongDienNangAC)**

![](docs/images/mophong_diennang_ac.png)

![](docs/images/mophong_diennang_ac_dothi.png)

![](docs/images/mophong_diennang_ac_ketqua.png)

**Mô phỏng sửa chữa máy điều hòa SkyAir – chẩn đoán 9 bước, A3, E4 (AGVC_MoPhongSuaChuaSA)**

![](docs/images/sua_chua_sa_menu.png)

![](docs/images/sua_chua_sa_do_thong_so.png)

![](docs/images/sua_chua_sa_a3.png)

**Mô phỏng hệ thống VRF Toshiba Super MMS – hệ thống lạnh, điện, điều khiển (AGVC_MoPhongVRFToshiba)**

![](docs/images/sodo_mophong_vrf_toshiba.png)

![](docs/images/toanha_mophong_vrf_toshiba.png)

**Mô phỏng hệ thống lạnh và hệ thống điều khiển AI-MLP máy điều hòa Inverter (AGVC_MoPhongDieuKhienAI)**

![](docs/images/mophong_dieu_khien_ai.png)

## Chức năng chính
- **Sơ đồ mô phỏng hoạt động** vẽ lại theo dữ liệu nhập tay hoặc MQTT: màu ống theo trạng thái môi chất, dòng chảy theo lưu lượng, dàn chia vùng theo entanpi, đồng hồ áp suất, thẻ cảm biến (đánh dấu giá trị nhận từ MQTT), đèn cảnh báo.
- Đồ thị lgP-h có chú thích điểm nút, chi tiết công thức, bảng điểm nút, kiểm tra cân bằng năng lượng.
- Hai nguồn dữ liệu: **Nhập tay** / **MQTT – HiveMQ**; chọn chế độ mặc định bằng `che_do_mac_dinh`.
- Cảnh báo kỹ thuật và gợi ý chẩn đoán (quá nhiệt, quá lạnh, Δt ghép tầng, ống xoắn…).
- Đồ thị diễn biến theo thời gian, xuất CSV.

## Chạy trên máy (Windows / macOS)
1. Tải kho mã (**Code → Download ZIP**) hoặc `git clone`.
2. Vào thư mục ứng dụng cần dùng:
   - **Windows:** chạy `1_CaiDat.bat` (lần đầu) → `2_ChayPhanMem.bat`.
   - **macOS:** `xattr -dr com.apple.quarantine .` rồi `bash macos/1_CaiDat_mac.command` (lần đầu) → `macos/2_ChayPhanMem_mac.command`.
3. Bước cài đặt tự tạo `config.json` từ `config.example.json`. **Điền mật khẩu HiveMQ vào `config.json`** (file này không bị đưa lên GitHub).

Chi tiết: `HUONG_DAN.md` trong từng thư mục.

## Chạy trên Streamlit Community Cloud
Xem [docs/HUONG_DAN_STREAMLIT_CLOUD.md](docs/HUONG_DAN_STREAMLIT_CLOUD.md). Mật khẩu khai báo trong mục **Secrets**
của ứng dụng theo mẫu `secrets.toml.example` trong từng thư mục – không ghi vào mã nguồn.

## Bộ cài Windows / macOS cho sinh viên
Thư mục [`packaging/`](packaging) đóng gói **mỗi ứng dụng một bộ cài riêng** (chọn bằng `--goi`), cài vào thư mục riêng, dùng song song được:

| `--goi` | Windows | macOS |
|---|---|---|
| `mot-cap` | `AGVC_Motcap_Setup_Windows_x.y.z.exe` | `AGVC_Motcap_macOS_{AppleSilicon,Intel}_x.y.z.dmg` |
| `kho-lanh` | `AGVC_KhoLanh_Setup_Windows_x.y.z.exe` | `AGVC_KhoLanh_macOS_…dmg` |
| `hai-cap` | `AGVC_HaiCap_Setup_Windows_x.y.z.exe` | `AGVC_HaiCap_macOS_…dmg` |
| `ghep-tang` | `AGVC_GhepTang_Setup_Windows_x.y.z.exe` | `AGVC_GhepTang_macOS_…dmg` |
| `mo-phong-ac-inverter` | `AGVC_MoPhongAC_Inverter_Setup_Windows_x.y.z.exe` | `AGVC_MoPhongAC_Inverter_macOS_…dmg` |
| `mo-phong-kho-lanh` | `AGVC_MoPhongKhoLanh_Setup_Windows_x.y.z.exe` | `AGVC_MoPhongKhoLanh_macOS_…dmg` |
| `mo-phong-hap-thu` | `AGVC_MoPhongHapThu_Setup_Windows_x.y.z.exe` | `AGVC_MoPhongHapThu_macOS_…dmg` |
| `mo-phong-vrv` | `AGVC_MoPhongVRV_Setup_Windows_x.y.z.exe` | `AGVC_MoPhongVRV_macOS_…dmg` |
| `mo-phong-ac-non-inverter` | `AGVC_MoPhongAC_Non_Inverter_Setup_Windows_x.y.z.exe` | `AGVC_MoPhongAC_Non_Inverter_macOS_…dmg` |
| `dieu-khien-su-co-kho-lanh` | `AGVC_DieuKhienSuCoKhoLanh_Setup_Windows_x.y.z.exe` | `AGVC_DieuKhienSuCoKhoLanh_macOS_…dmg` |

Kịch bản Inno Setup `AGVC_<Ứng dụng>_Setup.iss`, hướng dẫn kèm theo `HUONG_DAN_CAI_DAT_<ỨNG DỤNG>.txt`.

**Tự đóng gói trên máy Windows:** cài Python 3.12 (64-bit, chọn *Add python.exe to PATH*) và Inno Setup 6, tải mã nguồn
(**Code → Download ZIP**, giải nén), nhấp đúp `packaging\DONG_GOI_WINDOWS.bat`, chọn ứng dụng (một, nhiều hoặc tất cả), nhập
phiên bản. Bộ cài nằm trong `packaging\output`. Chạy không cần menu:
`packaging\DONG_GOI_WINDOWS.bat --goi mo-phong-kho-lanh,mo-phong-hap-thu --version 1.0.0`.

Bộ cài được đóng gói tự động và phát hành ở kho **công khai** `trieucdnag/AGVC-PhanMem`
(tab Actions → *Đóng gói bộ cài AGVC* → Run workflow). Trong bộ cài, mã ứng dụng được biên dịch sang bytecode (`app.bin`, `app.py` chỉ là
phần khởi động); gói `core/` của các ứng dụng mô phỏng chỉ còn file `.pyc`, giao diện HTML được nén nhúng vào bytecode. Bộ cài không chứa tài khoản HiveMQ: người dùng tự nhập
Username/Password ở thanh bên (chế độ MQTT) và bấm **💾 Lưu cấu hình**. Chạy thử trên máy:
`python packaging/build.py --version 1.1.0 --target windows|macos-arm64|macos-intel --goi mot-cap`.

## Tài liệu
- [docs/NguyenLy_CacHeThongLanh_AGVC.docx](docs/NguyenLy_CacHeThongLanh_AGVC.docx) – nguyên lý hoạt động 4 hệ thống, ví dụ tính toán.
- [docs/HuongDan_SuDung_AGVC_KhoLanh.docx](docs/HuongDan_SuDung_AGVC_KhoLanh.docx) – hướng dẫn sử dụng phần mềm kho lạnh.
- [AGVC_ESP32_GiaLap/HUONG_DAN_ESP32.md](AGVC_ESP32_GiaLap/HUONG_DAN_ESP32.md) – nạp sketch ESP32 giả lập.

## Bảo mật
- `config.json`, `.streamlit/secrets.toml` đã được loại trừ trong `.gitignore`. Chỉ đưa lên các file mẫu `*.example*`.
- Kho mã để **riêng tư (Private)**. Bản quyền: xem [LICENSE](LICENSE).
