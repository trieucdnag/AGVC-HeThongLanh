# AGVC_MoPhongLuongGio – Mô phỏng luồng gió lạnh trong không gian điều hòa

**Tác giả:** ThS. Lê Vĩnh Triều – Trưởng bộ môn Điện lạnh, Khoa Điện, Trường Cao đẳng nghề An Giang

Mô phỏng động phân bố vận tốc và nhiệt độ không khí trong phòng điều hòa theo kiểu dàn lạnh của máy điều hòa 2 cụm (split).

![](../docs/images/mophong_luonggio_dieuhoa.png)

## Nội dung
- **8 kiểu dàn lạnh:** treo tường, áp trần, cassette âm trần (4 hướng), dấu trần nối ống gió (2 – 3 miệng khuếch tán + miệng hồi), dấu trần không ống gió (hộp trần giật cấp, cửa gió trực tiếp), tủ đứng, đặt sàn (console), **Multi** (1 dàn nóng – 2 dàn lạnh khác kiểu ở 2 phòng, chọn kiểu từng phòng).
- **Hai chế độ xem:**
  - **Mặt cắt đứng:** luồng lạnh rơi, bám trần (Coanda), vùng gió quẩn; vùng làm việc 0,1 – 1,8 m, người và bàn làm việc (vật cản + nguồn nhiệt), kính hướng nắng, không gian trên trần giả, dàn nóng và đường ống;
  - **Mặt bằng sát trần:** kiểu thổi 4 hướng của cassette, miệng khuếch tán của hệ ống gió, độ xòe luồng gió treo tường, áp trần, tủ đứng.
- **Thông số chỉnh được:** tốc độ quạt (Thấp / TB / Cao / Turbo), góc cánh hướng gió theo giới hạn từng kiểu máy (mặt bằng: hướng thổi ngang), đảo gió tự động, nhiệt độ gió cấp 10 – 20 °C, tải nhiệt 30 – 160 %, chiều dài 4 – 12 m, chiều cao trần 2,6 – 4 m, chiều rộng 3 – 8 m.
- **Hiển thị:** nền màu nhiệt độ / vận tốc / không màu, hạt gió theo đường dòng, véc-tơ vận tốc, nhãn thiết bị, tốc độ mô phỏng 1× – 4×; **bấm vào phòng để thả khói thử**; rê chuột đọc nhiệt độ – vận tốc tại điểm.
- **Số đo:** nhiệt độ gió cấp – gió hồi, ΔT cấp – hồi, nhiệt độ TB cả phòng và vùng làm việc (đồ thị theo thời gian), vận tốc TB vùng làm việc, **% diện tích có gió lùa (v > 0,25 m/s)**, **ΔT đầu – cổ chân (1,1 m – 0,1 m)**; tô đỏ khi vượt khuyến nghị tiện nghi ASHRAE 55.
- **Thẻ thông tin** từng kiểu máy: dải công suất tham khảo, đặc điểm phân bố gió, ưu – nhược điểm, ứng dụng, lưu ý lắp đặt; 7 bài thực hành gợi ý.

## Gợi ý bài thực hành
1. Treo tường: so sánh góc cánh 10° và 60° – vị trí luồng lạnh rơi xuống vùng làm việc, ΔT đầu – cổ chân.
2. Giảm quạt từ Cao xuống Thấp, giữ tải nhiệt: giải thích sự tăng ΔT cấp – hồi theo Q = G·c<sub>p</sub>·Δt.
3. Tăng chiều dài phòng lên 10 – 12 m: kiểu dàn lạnh nào còn phủ gió tới cuối phòng?
4. Cassette và dấu trần nối ống gió: so sánh độ đồng đều nhiệt độ và diện tích gió lùa.
5. Bật / tắt người và bàn: vật cản làm lệch luồng, tạo vùng gió quẩn.
6. Dấu trần không ống gió: vì sao miệng hồi đặt quá gần miệng cấp gây ngắn mạch gió.
7. Thả khói thử ở nhiều điểm, quan sát quỹ đạo không khí.

## Giả thiết mô hình
- Phương trình Navier–Stokes không nén 2D, lưới so le (MAC) bước 5 cm, phương pháp *stable fluids* (bán Lagrange), áp suất giải bằng gradient liên hợp có tiền điều kiện; lực nổi Boussinesq (β = 1/300 K⁻¹), khuếch tán nhiệt rối 0,0075 m²/s.
- Miệng cấp, miệng hồi là biên vận tốc cho trước, cân bằng lưu lượng chính xác; vận tốc miệng thổi tham khảo (m/s): treo tường 4, áp trần 5, cassette 3,5, ống gió 3, dấu trần không ống 3,5, tủ đứng 6, console 3 (nhân hệ số quạt 0,6 / 0,8 / 1 / 1,15).
- Hiệu ứng 3D xấp xỉ bằng lực cản tuyến tính 0,3 s⁻¹ và 65 % gió hồi phân bố đều trong phòng (35 % qua miệng hồi) – tránh mô hình 2D phóng đại lực hút của miệng hồi và vận tốc dòng hồi.
- Tải nhiệt: trao đổi nhiệt với kết cấu bao che (34 °C), người (36 °C), kính hướng nắng (42 °C), hiệu chỉnh theo lưu lượng định mức của từng dàn lạnh để ở tải 100 %, quạt Cao, gió cấp 15 °C thì phòng ổn định quanh 25 °C. Phòng khởi đầu 31 °C.
- Mô hình phục vụ giảng dạy: kết quả dùng để so sánh định tính giữa các phương án, không thay thế CFD 3D hay catalog của hãng.

## Chạy
- Mở thẳng `luong_gio_dieu_hoa.html` bằng trình duyệt (không cần Internet; có mạng thì tải thêm font Red Hat), hoặc
- `pip install -r requirements.txt` rồi `streamlit run app.py --server.port 8533`.
