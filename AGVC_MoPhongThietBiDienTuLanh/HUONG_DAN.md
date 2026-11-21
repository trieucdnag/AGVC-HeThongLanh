# AGVC_MoPhongThietBiDienTuLanh – Mô phỏng thiết bị điện tủ lạnh mono

**Tác giả:** ThS. Lê Vĩnh Triều – Trưởng bộ môn Điện lạnh, Khoa Điện, Trường Cao đẳng nghề An Giang

Mô phỏng theo thời gian cấu tạo và nguyên lý làm việc của 8 thiết bị điện trong tủ lạnh mono 2 cửa, cùng mạch điện với app **AGVC_MoPhongTuLanhMono** (timer 4 chân: **3–1 motor timer, 3–4 chạy lạnh, 3–2 xả đá**).

## Nội dung
- **Chọn thiết bị** (8 thẻ, hoặc bấm trực tiếp lên thiết bị trong sơ đồ mạch điện tổng thể cuối trang). Mỗi thiết bị có:
  - hình cắt cấu tạo **chuyển động theo trạng thái** (dây có điện tô đỏ – pha L, xanh – trung tính, chấm chạy là chiều dòng điện);
  - bảng điều khiển, thẻ số liệu, dòng trạng thái;
  - **đồng hồ vạn năng** – chọn điểm đo, đọc giá trị theo trạng thái thực và lời giải thích;
  - 1 – 2 đồ thị đặc tính, 5 mục: nhiệm vụ – vị trí, cấu tạo, nguyên lý, kiểm tra – đo, hư hỏng thường gặp.

| Thiết bị | Mô phỏng | Đồ thị | Hư hỏng giả lập |
|---|---|---|---|
| **Thermostat** | bầu cảm biến gas R134a – ống mao – hộp xếp giãn theo áp suất, đòn bẩy, lò xo chỉnh theo núm OFF – 7, tiếp điểm tác động nhanh; bầu trong ngăn mát (tự động) hoặc kéo tay | nhiệt độ bầu – tiếp điểm theo thời gian; áp suất bão hòa trong bầu với điểm đóng / hở | mất gas bầu, dính tiếp điểm |
| **Timer xả đá 4 chân** | motor đồng bộ (rô to nam châm quay), hộp số, bánh cam 6 / 8 / 10 / 12 h + 12 phút, cần dò cam, tiếp điểm chuyển 3–4 / 3–2; điện áp chân 3, 4, 2, 1; motor bị sò nối tắt lúc nung | vòng cam; thermostat – máy nén – điện trở – motor timer 12 h | motor đứt, cầu chì nhiệt đứt |
| **Cảm biến nóng (cầu chì nhiệt 72 °C)** | vỏ kim loại, sứ cách điện, tiếp điểm trượt, lò xo nén, viên nhạy nhiệt chảy ở 72 °C; nút thay cầu chì mới | nhiệt độ cầu chì và dàn lạnh | sò dính (cầu chì phải đứt), cầu chì đứt sẵn |
| **Cảm biến lạnh (sò lạnh)** | đĩa lưỡng kim lật nhanh (đóng ≤ −5 °C, hở ≥ +10 °C), chốt sứ, lá tiếp điểm, ống dàn lạnh, tuyết bám, điện trở xả đá | vòng trễ đóng – hở; nhiệt độ dàn – sò – điện trở 12 h | sò luôn hở, sò dính |
| **Thermic PTC** | viên gốm BaTiO₃ đổi màu theo nhiệt độ, điện trở R25 10 – 47 Ω, Curie 110 °C | R – T (thang log); nhiệt độ PTC 5 phút | PTC hở mạch |
| **Rơ le dòng** | cuộn hút nối tiếp cuộn chạy, lõi sắt có cầu tiếp điểm, lực từ – trọng lực, hút 3,5 A / nhả 3,15 A; lắp ngược thì lật hình | dòng cuộn chạy với ngưỡng hút / nhả; lực từ – trọng lượng lõi | lắp ngược, kẹt tiếp điểm |
| **Capa chạy** | tụ màng PP 1 – 10 µF / 450 VAC, điện áp trên tụ, PTC + capa chạy (PSC khi chạy) | dạng sóng u, i chạy, i đề, i chân C; dòng tổng và cos φ theo điện dung | capa khô, capa chập |
| **Capa đề** | tụ hóa không cực tính 20 – 160 µF, điện trở xả 15 kΩ, nóng lên khi nối quá lâu | mômen – tốc độ (chỉ cuộn chạy, RSIR, CSIR, mômen cản 0 / 7 bar); dòng khi khởi động | capa đề hở |

- **Mạch khởi động máy nén** (dùng chung cho PTC, rơ le dòng, capa chạy, capa đề):
  - 4 kiểu: **PTC (RSIR)**, **PTC + capa chạy (PSC khi chạy)**, **rơ le dòng (RSIR)**, **rơ le dòng + capa đề (CSIR)**;
  - nút **Cấp điện / Ngắt điện / Đặt lại**; tốc độ mô phỏng tự động chậm 10 lần trong 1,6 s đầu, hoặc ×0,05 – ×60;
  - điện áp nguồn 170 – 245 V, **chênh áp đẩy – hút lúc khởi động** 0 – 8 bar (tự tăng đến 7 bar khi chạy, tự cân bằng qua ống mao khi dừng), R25, capa chạy, capa đề, 6 hư hỏng;
  - sơ đồ mạch có dòng điện từng nhánh, rô to quay, OLP; đồng hồ tốc độ, ampe kìm 3 chân, nhiệt độ PTC – OLP, chênh áp;
  - đồ thị dòng khi khởi động, tốc độ rô to, **giản đồ vectơ tức thời** (U, I chạy, I đề, I chân C, góc lệch pha, mômen), nhiệt độ PTC – OLP 5 phút; nhật ký sự kiện;
  - bảng so sánh 4 kiểu khởi động (mômen, dòng khởi động, dòng – cos φ khi chạy, ưu – nhược, phạm vi dùng) tính từ cùng mô hình.
- **Sơ đồ mạch điện tổng thể** tủ lạnh mono (đèn, thermostat, timer, quạt, OLP, máy nén theo kiểu khởi động đang chọn, sò lạnh, cầu chì nhiệt, điện trở xả đá), viền nét đứt đánh dấu thiết bị đang xem.

## Gợi ý bài thực hành
1. **PTC – áp suất chưa cân bằng:** chọn Thermic PTC, kéo chênh áp lên 7 bar, Cấp điện: rô to không quay, PTC nóng ngắt cuộn đề, OLP nhảy sau ≈ 9 s, đóng lại sau ≈ 70 s khi chênh áp đã giảm – máy đề được.
2. **Rơ le dòng – điện áp thấp:** kéo điện áp xuống 185 V: dòng khởi động nhỏ hơn dòng hút, rơ le không đóng, máy nén kêu ù.
3. **Capa đề:** cùng chênh áp 7 bar, đổi sang Rơ le dòng + capa đề: máy đề được; so sánh đường mômen CSIR với mômen cản 7 bar.
4. **Capa chạy:** đổi 1 → 10 µF, xem dòng tổng nhỏ nhất và cos φ ≈ 1 ở khoảng 6 – 8 µF; chọn “capa khô” để thấy dòng tăng.
5. **Sò dính:** ở thẻ Cảm biến nóng chọn “Sò dính”, ép xả đá, tốc độ ×3600: dàn vượt +10 °C, lên 72 °C thì cầu chì đứt, timer đứng.

## Giả thiết mô hình
- Động cơ máy nén một pha 2 cực 50 Hz: cuộn chạy R 18 Ω, cuộn đề 28 Ω (tỉ số vòng 0,6), tính theo **lý thuyết hai từ trường quay** với hai cuộn dây vuông góc (thành phần thuận – ngược), mômen quán tính 0,0012 kg·m²; mômen cản máy nén piston = ma sát + chênh áp (lúc đứng yên ≈ gấp 2,5 lần khi chạy).
- PTC: R(T) không đổi dưới 110 °C, tăng ×10 mỗi 12 K phía trên (tối đa 60 kΩ), nhiệt dung 3 J/K, tản nhiệt 0,02 W/K.
- OLP: lưỡng kim nung bởi dòng chân C, cắt 120 °C, đóng lại 80 °C.
- Thermostat: bầu nạp R134a, số núm k: ngắt 4,5 − 0,8(k − 1) °C, đóng cao hơn 2 K (như app tủ lạnh mono).
- Mạch xả đá: điện trở 160 W (302 Ω), motor timer 16 kΩ, sò đóng −5 °C / hở +10 °C, cầu chì nhiệt 72 °C; thermostat tự động chạy 25 phút – nghỉ 15 phút.
- Mô hình phục vụ giảng dạy: đúng xu hướng, định lượng gần đúng; thông số thực tế đối chiếu nhãn và tài liệu của hãng.

## Chạy
- Mở thẳng `thiet_bi_dien_tu_lanh.html` bằng trình duyệt (không cần Internet), hoặc
- `pip install -r requirements.txt` rồi `streamlit run app.py`.

## Sửa và dựng lại trang
Mã nguồn ở `tools/`: `template.html` (HTML, CSS) và `js1_core.js` … `js5_main.js` (mô hình, hình vẽ, thiết bị, mạch khởi động, vòng lặp).
```bash
cd tools
pip install pillow
python build.py        # ghép thành ../thiet_bi_dien_tu_lanh.html
```
