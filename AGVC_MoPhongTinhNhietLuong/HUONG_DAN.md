# AGVC_MoPhongTinhNhietLuong – Mô phỏng tính nhiệt lượng

**Tác giả:** ThS. Lê Vĩnh Triều – Trưởng bộ môn Điện lạnh, Khoa Điện, Trường Cao đẳng nghề An Giang

Mô phỏng động phân bố vận tốc và nhiệt độ không khí trong phòng điều hòa theo kiểu dàn lạnh của máy điều hòa 2 cụm (split), kèm **luồng nhiệt** xâm nhập qua kết cấu bao che và sinh ra bên trong, **tính tải lạnh và chọn công suất máy** cho không gian điều hòa.

![](../docs/images/mophong_tinhnhietluong_dieuhoa.png)

## Nội dung
- **8 kiểu dàn lạnh:** treo tường, áp trần, cassette âm trần (4 hướng), dấu trần nối ống gió (2 – 3 miệng khuếch tán + miệng hồi), dấu trần không ống gió (hộp trần giật cấp, cửa gió trực tiếp), tủ đứng, đặt sàn (console), **Multi** (1 dàn nóng – 2 dàn lạnh khác kiểu ở 2 phòng, chọn kiểu từng phòng).
- **Hai chế độ xem:**
  - **Mặt cắt đứng:** luồng lạnh rơi, bám trần (Coanda), vùng gió quẩn; vùng làm việc 0,1 – 1,8 m, người và bàn làm việc (vật cản + nguồn nhiệt), kính hướng nắng, không gian trên trần giả, dàn nóng và đường ống;
  - **Mặt bằng sát trần:** kiểu thổi 4 hướng của cassette, miệng khuếch tán của hệ ống gió, độ xòe luồng gió treo tường, áp trần, tủ đứng.
- **Thông số chỉnh được:** tốc độ quạt (Thấp / TB / Cao / Turbo), góc cánh hướng gió theo giới hạn từng kiểu máy (mặt bằng: hướng thổi ngang), đảo gió tự động, **nhiệt độ cài đặt** 16 – 30 °C, **số lượng dàn lạnh** (tự động hoặc 1 – 10 máy), **công suất mỗi máy** (theo đề xuất hoặc chọn cỡ máy), **kích thước phòng nhập bằng ô số** (bước 0,1 m; nhập xong bấm Enter hoặc chạm ra ngoài ô, giá trị ngoài giới hạn tự đưa về biên): chiều dài 3 – 24 m, chiều rộng 3 – 16 m, chiều cao trần 2,6 – 6 m (lưới tính tự giãn 5 – 15 cm theo kích thước phòng).
- **Nhiều máy, bố trí cách đều:** tải lớn hơn 3 HP (28.000 Btu/h) được chia cho nhiều máy, mỗi máy ≤ 3 HP (hoặc cỡ lớn nhất của kiểu máy). Cassette, dấu trần nối ống gió: lưới hàng × cột cách đều trên trần (mỗi máy dấu trần phục vụ một vùng với miệng gió riêng). Treo tường, áp trần, dấu trần không ống gió, tủ đứng, đặt sàn: chia cho tường đầu phòng và tường đối diện, cách đều theo chiều rộng, thổi vào nhau. Mặt cắt đứng cắt qua một hàng máy; mặt bằng thể hiện đủ số máy và số dàn nóng.
- **Luồng nhiệt trên hình:** bức xạ mặt trời qua kính (tia nắng, vệt nắng trên sàn), truyền nhiệt qua kính – tường bao – mái/trần (mũi tên đỏ chuyển động), luồng khí nóng bốc lên từ người, máy tính, đèn; gió tươi + rò lọt; mỗi nguồn ghi công suất (kW) lấy từ bảng tính tải.
- **Máy inverter:** bộ điều khiển PI theo nhiệt độ gió hồi điều chỉnh công suất máy nén 15 – 100 %, ngắt máy nén khi thấp hơn nhiệt độ cài đặt 1 K; nhiệt độ gió cấp tính theo năng suất lạnh đang cấp. Chọn máy nhỏ hơn đề xuất để thấy trạng thái **thiếu công suất**.
- **Tính tải lạnh và chọn công suất máy** (rút gọn theo Carrier): khí hậu t<sub>N</sub>, φ<sub>N</sub>, t<sub>T</sub>, φ<sub>T</sub>; hướng tường có kính (8 hướng), số mặt tường ngoài, loại tường, mái/trần; diện tích – loại kính – che nắng; số người – mức hoạt động, chiếu sáng W/m², thiết bị W; gió tươi m³/h·người, rò lọt lần/h, hệ số an toàn. Kết quả: bảng Q hiện – Q ẩn từng thành phần, SHR, năng suất lạnh yêu cầu kW – Btu/h – HP – W/m², **đề xuất cỡ máy** theo dãy công suất phổ biến của kiểu dàn lạnh đang chọn (nhiều máy khi vượt cỡ lớn nhất), so sánh 7 kiểu dàn lạnh; hệ Multi: đề xuất từng dàn lạnh và tổng dàn nóng.
- **Kéo thả người và bàn máy tính:** rê chuột (hoặc kéo bằng ngón tay trên màn hình cảm ứng) để di chuyển người và bàn máy tính trên mặt sàn – dọc chiều dài phòng ở mặt cắt đứng (vật cản và nguồn nhiệt đổi vị trí ngay, mô phỏng chạy tiếp không khởi động lại), tự do trên mặt bằng; vị trí được giữ khi đổi chế độ xem hoặc kiểu máy.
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
8. Kéo người và bàn máy tính tới ngay dưới luồng gió thổi, rồi ra cuối phòng: so sánh vận tốc, nhiệt độ quanh người và nguy cơ gió lùa.
9. Đổi hướng tường có kính Tây → Bắc, thêm rèm hoặc lam che nắng: tải bức xạ và cỡ máy đề xuất thay đổi thế nào?
10. Chọn công suất máy nhỏ hơn đề xuất một cấp: máy nén chạy 100 %, vùng làm việc không đạt nhiệt độ cài đặt; quan sát luồng khí nóng bốc lên từ người, thiết bị và sát kính.

## Giả thiết mô hình
- Phương trình Navier–Stokes không nén 2D, lưới so le (MAC) bước 5 cm, phương pháp *stable fluids* (bán Lagrange), áp suất giải bằng gradient liên hợp có tiền điều kiện; lực nổi Boussinesq (β = 1/300 K⁻¹), khuếch tán nhiệt rối 0,0075 m²/s.
- Miệng cấp, miệng hồi là biên vận tốc cho trước, cân bằng lưu lượng chính xác; vận tốc miệng thổi tham khảo (m/s): treo tường 4, áp trần 5, cassette 3,5, ống gió 3, dấu trần không ống 3,5, tủ đứng 6, console 3 (nhân hệ số quạt 0,6 / 0,8 / 1 / 1,15).
- Hiệu ứng 3D xấp xỉ bằng lực cản tuyến tính 0,3 s⁻¹ và 65 % gió hồi phân bố đều trong phòng (35 % qua miệng hồi) – tránh mô hình 2D phóng đại lực hút của miệng hồi và vận tốc dòng hồi.
- Tính tải lạnh: bức xạ qua kính Q = F·R<sub>max</sub>·ε<sub>kính</sub>·ε<sub>che</sub>·n<sub>t</sub> (n<sub>t</sub> = 0,75; R<sub>max</sub> tham khảo vĩ độ ≈ 10° Bắc: Đông, Tây 520 W/m²; Bắc, Nam 125 – 130 W/m²); truyền nhiệt Q = k·F·Δt<sub>tđ</sub>; người theo mức hoạt động (hiện + ẩn); đèn W/m²; gió tươi Q<sub>h</sub> = 0,335·L·Δt, Q<sub>â</sub> = 834·L·Δd; nhân hệ số an toàn. Hệ số k, R<sub>max</sub>, nhiệt người là giá trị tham khảo cho giảng dạy; thiết kế thực tế lấy số liệu khí hậu theo QCVN 02:2022/BXD và tính đầy đủ theo Carrier hoặc CLTD.
- Ghép vào mô phỏng: mỗi thành phần tải hiện đặt đúng vị trí (kính và vệt nắng sát tường bao, tường bao, lớp khí dưới trần, quanh người, trên bàn máy tính, dưới đèn, gió tươi phân bố đều); các thành phần truyền nhiệt tỷ lệ với chênh lệch nhiệt độ tương đương ngoài – trong tại chỗ. Tải và năng suất lạnh quy đổi theo năng suất lạnh hiện của máy đã chọn (SHR máy 0,75, ΔT qua dàn 11 K ở quạt Cao); hệ số cân bằng năng lượng tự hiệu chỉnh để bù sai số số học của mô hình 2D. Phòng khởi đầu ở t<sub>N</sub> − 3 K; diễn biến nhiệt độ nhanh hơn thực tế khoảng 10 lần.
- Mô hình phục vụ giảng dạy: kết quả dùng để so sánh định tính giữa các phương án, không thay thế CFD 3D hay catalog của hãng.

## Chạy
- Mở thẳng `tinh_nhiet_luong.html` bằng trình duyệt (không cần Internet; có mạng thì tải thêm font Red Hat), hoặc
- `pip install -r requirements.txt` rồi `streamlit run app.py --server.port 8533`.

## Bản Android (.apk)
Trên điện thoại và máy tính bảng (màn hình hẹp hơn 1100 px hoặc màn hình cảm ứng đến 1400 px) giao diện chia **4 tab** ở đầu trang: **Thông số** (kích thước phòng, bảng tính tải lạnh) → **Máy lạnh** (kiểu dàn lạnh, số lượng, công suất, đặc điểm kiểu máy) → **Mô phỏng** (hình mô phỏng, quạt – cánh hướng gió, nhiệt độ cài đặt, hiển thị) → **Thực hành** (tên app, tác giả, bài thực hành gợi ý). Nút *Tiếp* cuối tab 1, 2 chuyển sang bước sau; ứng dụng nhớ tab đang mở. Máy tính để bàn giữ giao diện một trang như cũ.

Ứng dụng có bản cài cho điện thoại / máy tính bảng Android 7.0 trở lên, chạy không cần Internet. Cách xuất file `.apk`: xem [`packaging/android/HUONG_DAN_ANDROID.md`](../packaging/android/HUONG_DAN_ANDROID.md).
