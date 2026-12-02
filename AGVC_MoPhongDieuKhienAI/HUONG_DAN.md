# AGVC_MoPhongDieuKhienAI – Mô phỏng hệ thống lạnh và hệ thống điều khiển AI-MLP máy điều hòa Inverter

**Tác giả:** ThS. Lê Vĩnh Triều – Trưởng bộ môn Điện lạnh, Khoa Điện, Trường Cao đẳng nghề An Giang

![](../docs/images/mophong_dieu_khien_ai.png)

Máy điều hòa Inverter R32 12.000 BTU/h lắp cho phòng 16 m². **Hệ thống lạnh** dùng nguyên mô hình của ứng dụng
**AGVC_MoPhongAC_Inverter** (bảng trạng thái xác lập tính bằng CoolProp, bo mạch dàn nóng, phòng 2 nút nhiệt + 1 nút ẩm).
**Hệ thống điều khiển** là bộ ESP32 đọc cảm biến, mỗi phút cho mạng nơ-ron MLP dự báo 10 phút tới với 27 phương án
(tần số máy nén × tốc độ quạt dàn lạnh), chọn phương án có hàm mục tiêu J nhỏ nhất rồi gửi lệnh tần số cho bo mạch dàn nóng.
Hai bộ điều khiển chạy song song trên hai máy giống hệt nhau, cùng phòng, cùng thời tiết, cùng lịch sinh hoạt để so sánh.

## Nội dung
- **7 tình huống dựng sẵn:** ngày nắng nóng 36 °C – gia đình; văn phòng giờ hành chính; trời mát mưa; nắng nóng cực đoan 40 °C
  (AI ra ngoài vùng đã học); thiếu gas còn 70 %; quạt dàn nóng yếu; tùy chỉnh.
- **3 bộ điều khiển, chọn bộ chính và bộ so sánh:** ESP32 – AI-MLP, ESP32 – logic mờ, bo mạch dàn lạnh gốc.
- **Sơ đồ hệ thống lạnh động:** dàn lạnh ống xoắn chữ U 6 lượt (môi chất vào lượt dưới, ra lượt trên), dàn ngưng 10 lượt
  (hơi nén vào lượt trên, lỏng ra lượt dưới), máy nén BLDC (stato, buồng nén rôto lăn) với bình tách lỏng, van EEV, van chặn;
  đường ống tô màu theo trạng thái môi chất (hơi quá nhiệt cao áp, hai pha cao áp, lỏng quá lạnh, hai pha hạ áp, hơi quá nhiệt hạ áp);
  quạt quay theo tốc độ, rôto máy nén quay theo tần số, mũi tên gió theo lưu lượng, người trong phòng, nắng.
- **11 cảm biến gắn trên sơ đồ:** SHT31 gió hồi – gió cấp (I²C), DS18B20 nhiệt độ dàn lạnh, đẩy, hút, lỏng, ngoài trời (1-Wire),
  ADS1115 + 2 cảm biến áp suất cao – thấp, PZEM-004T (UART, U – I – P – kWh), radar LD2410 phát hiện người; khung cảm biến
  đổi màu theo đường truyền về ESP32.
- **Bảng quyết định của ESP32:** 8 đầu vào MLP so với vùng dữ liệu đã học, 8/27 phương án tốt nhất với dự báo T phòng, RH, công suất
  và từng thành phần J<sub>E</sub>, J<sub>T</sub>, J<sub>H</sub>, J<sub>S</sub>; khi logic mờ điều khiển thì hiện độ phụ thuộc của các tập mờ.
- **Bo mạch dàn nóng:** tần số đặt – thực, giới hạn tần số, số xung EEV, quá nhiệt – quá lạnh, năng suất lạnh, bảo vệ LP · HP · TD, trễ 3 phút.
- **4 đồ thị theo thời gian** (nhiệt độ, độ ẩm, tần số, công suất), nền cam đánh dấu khoảng AI nhường quyền cho logic mờ; khung xem 2 – 6 – 24 giờ.
- **Chu trình trên đồ thị lgP-h (R32)** của hai máy, q₀, công nén, tỉ số nén, t₀, t<sub>k</sub>.
- **Chỉ tiêu vận hành:** điện năng, công suất trung bình, nhiệt độ phòng, độ-giờ quá nóng – quá lạnh, số giờ RH > 65 %, số lần khởi động, % thời gian chạy.
- **Trọng số hàm mục tiêu J** chỉnh trực tiếp (W<sub>T</sub>, W<sub>H</sub>, W<sub>ST</sub>, W<sub>TC</sub>), thấy ngay AI đổi cách chạy.
- **6 sự cố:** thiếu gas 70 % / 50 %, dàn nóng bẩn, lưới lọc dàn lạnh bẩn, quạt dàn nóng yếu.
- Tốc độ ×1 … ×3600, nhảy +1 giờ, chọn giờ bật máy, nhật ký vận hành, xuất CSV số liệu 30 s, giao diện sáng / tối.

## Bộ AI-MLP làm việc thế nào (mỗi 60 giây)
1. Đọc cảm biến, tính dT5 (nhiệt độ phòng thay đổi trong 5 phút) và run5 (tỉ lệ thời gian máy nén chạy) từ bộ đệm 61 mẫu × 5 s.
2. Ghép 8 đầu vào [T phòng, RH, T ngoài, dT5, run5, f, quạt, có người], chạy mạng MLP 8-32-16-3 (867 tham số) cho 27 phương án
   (tần số 0, 20, 30 … 100 Hz × quạt 55 – 75 – 100 %): dự báo ΔT, ΔRH phòng và công suất điện trung bình 10 phút tới.
3. Tính J = W<sub>E</sub>·P + W<sub>T</sub>·(quá nóng)² + W<sub>TC</sub>·(quá lạnh)² + W<sub>H</sub>·(RH vượt 65 %)² + phạt thay đổi tần số, quạt, đóng/ngắt;
   gửi lệnh có J nhỏ nhất. Bo mạch dàn nóng vẫn giữ khởi động mềm, giới hạn tần số, EEV, bảo vệ.
4. 5 phút đầu (bộ đệm chưa đủ) hoặc đầu vào nằm ngoài vùng dữ liệu đã học quá 10 %: chuyển sang logic mờ (Mamdani, mỗi 10 s), ghi vào nhật ký.

## Gợi ý bài thực hành
1. Tình huống 1: so sánh điện năng, nhiệt độ phòng, số giờ RH > 65 % giữa AI-MLP và bo mạch gốc sau 6 giờ. Vì sao AI tiết kiệm điện nhưng phòng ẩm hơn?
2. Tăng W<sub>H</sub> từ 1 lên 4: tần số và quạt dàn lạnh AI chọn thay đổi thế nào? Điện năng và độ ẩm thay đổi bao nhiêu? (liên hệ nhiệt hiện – nhiệt ẩn, nhiệt độ dàn lạnh).
3. Tăng W<sub>ST</sub>: đếm số lần khởi động máy nén trước và sau.
4. Tình huống 3 (trời mát): vì sao chênh lệch điện năng giữa hai bộ điều khiển gần như bằng 0?
5. Tình huống 4 (40 °C): ghi lại thời điểm AI chuyển sang logic mờ và nhận lại quyền, đọc đầu vào nào ra ngoài vùng đã học. Rút ra giới hạn của mạng nơ-ron.
6. Tình huống 5 (thiếu gas): quan sát quá nhiệt, số xung EEV, nhiệt độ đẩy, chu trình lgP-h so với máy chuẩn. AI có nhận ra máy thiếu gas không?
7. Tình huống 6 (quạt dàn nóng 40 %): đếm số lần bảo vệ HP của bo mạch gốc, so sánh nhiệt độ phòng hai máy. Vì sao chạy tần số thấp lại làm mát phòng tốt hơn?
8. Chọn bộ chính là logic mờ, bộ so sánh là AI-MLP: so sánh độ ổn định nhiệt độ và điện năng.
9. Xuất CSV, vẽ lại đồ thị T phòng – công suất trên Excel, tính điện năng bằng tích phân công suất.

## Kết quả tham khảo (6 giờ, ×3600, T đặt 25 °C)
| Tình huống | Điện năng AI-MLP so với bo mạch gốc | Ghi chú |
|---|---|---|
| 1. Nắng nóng 36 °C | ≈ −13 % | AI giữ nhiệt độ sát T đặt hơn, số giờ RH > 65 % nhiều hơn |
| 2. Văn phòng | ≈ −13 % | |
| 3. Trời mát | ≈ +1 % | tải nhỏ, hai bộ điều khiển chạy gần giống nhau |
| 4. Cực đoan 40 °C | — | T ngoài ≥ 39,4 °C (vùng đã học 24,1 – 38,0 °C): AI nhường quyền cho logic mờ, nhận lại khi trời bớt nóng |
| 5. Thiếu gas 70 % | ≈ −12 % | |
| 6. Quạt dàn nóng yếu | ≈ +74 % | bo mạch gốc ngắt bảo vệ HP liên tục, phòng 31 – 33 °C; AI chạy ≈ 30 Hz, giữ phòng ≈ 25,7 °C |

## Giả thiết mô hình
- Hệ thống lạnh, bo mạch dàn nóng, phòng và lịch sinh hoạt lấy từ AGVC_MoPhongAC_Inverter; bảng trạng thái xác lập nội suy theo
  quạt dàn lạnh × tần số × T ngoài × T phòng và 6 mức sự cố. Bước tính 1 s.
- Chế độ điều khiển ngoài: ESP32 gửi lệnh tần số (0 hoặc 20 – 100 Hz) và tốc độ quạt dàn lạnh; bo mạch dàn nóng giữ khởi động mềm 0,5 Hz/s,
  giới hạn tần số theo nhiệt độ đẩy – áp suất ngưng, EEV 16 xung/s, bảo vệ LP · HP · TD, trễ 3 phút.
- Bo mạch dàn lạnh gốc: điều khiển theo sai lệch nhiệt độ gió hồi của app Inverter.
- Mạng MLP huấn luyện bằng dữ liệu chế độ kích thích 40 ngày sinh từ chính mô hình này (`tools/huan_luyen`), trọng số nhúng vào trang.
  Lõi JavaScript đã kiểm chứng trùng khớp môi trường Python 48 giờ, mọi quyết định AI giống nhau.
- Kết quả dùng để so sánh thuật toán trong giảng dạy; mức tiết kiệm thực tế phải đo trên máy thật.

## Chạy ứng dụng
```bash
pip install -r requirements.txt
streamlit run app.py
```
Hoặc mở trực tiếp file `mophong_dieu_khien_ai.html` bằng trình duyệt.

Sửa giao diện trong `tools/template.html`, mô hình – bộ điều khiển trong `tools/sim.js`, rồi chạy `python tools/build.py` để dựng lại trang
(`python tools/build.py --lap-lai` tính lại bảng trạng thái từ AGVC_MoPhongAC_Inverter, cần CoolProp).
Huấn luyện lại mạng MLP: xem `tools/huan_luyen/HUONG_DAN.md`; trọng số cho ESP32 ở `tools/huan_luyen/ket_qua/model_ac_inverter.h`.
Kiểm tra lõi mô phỏng: `python tools/kiem_tra_sim.py` (cần Node.js).
