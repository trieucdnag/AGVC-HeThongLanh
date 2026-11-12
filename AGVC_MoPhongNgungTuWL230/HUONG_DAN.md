# AGVC_MoPhongNgungTuWL230 – Mô phỏng mô hình thí nghiệm quá trình ngưng tụ (GUNT WL 230)

**Tác giả:** ThS. Lê Vĩnh Triều – Trưởng bộ môn Điện lạnh, Khoa Điện, Trường Cao đẳng nghề An Giang

![](../docs/images/sodo_mophong_ngung_tu.png)

Mô phỏng theo thời gian mô hình thí nghiệm **quá trình ngưng tụ GUNT WL 230**: bình thủy tinh đun sôi nước cất bằng điện trở 3 kW, hai ống ngưng giải nhiệt nước đặt trong không gian hơi – **ống đồng bề mặt mờ (ngưng tụ màng)** và **ống mạ vàng đánh bóng (ngưng tụ giọt)**. Dùng để sinh viên làm quen thao tác, đọc số đo và tập tính toán trước khi làm trên mô hình thật. Mô phỏng chạy ngay trong trình duyệt (tạm dừng, ×1, ×5, ×20, ×60).

## Chạy trên máy

```bash
cd AGVC_MoPhongNgungTuWL230
python -m venv .venv
# Windows: .venv\Scripts\activate      macOS: source .venv/bin/activate
pip install -r requirements.txt
python -m streamlit run app.py --server.port 8519
```

Cũng có thể mở thẳng `ngung_tu.html` bằng trình duyệt, không cần Python.

## Streamlit Community Cloud

| Ô | Giá trị |
|---|---|
| Repository | `trieucdnag/AGVC-HeThongLanh` |
| Branch | `main` |
| Main file path | `AGVC_MoPhongNgungTuWL230/app.py` |
| App URL (gợi ý) | `agvc-ngungtu-wl230` |
| Python version | 3.12 |

## Nội dung sơ đồ
- **Bình thủy tinh:** nước cất, điện trở xoắn (đổi màu theo công suất), bọt sôi, mực nước; đầu dò **T7** đo nhiệt độ hơi, cảm biến áp suất tuyệt đối **P1**, van an toàn.
- **Ống ngưng màng (đồng mờ):** màng nước phủ kín bề mặt, chảy xuống và nhỏ giọt ở đáy ống. **Ống ngưng giọt (mạ vàng):** các giọt lớn dần, trượt xuống, để lại bề mặt trống.
- **Nước giải nhiệt:** van chỉnh **V1** (ống màng), **V2** (ống giọt), cảm biến lưu lượng **F1, F2**, nhiệt độ nước vào **T1, T4**, nước ra **T2, T5**, nhiệt độ bề mặt ống **T3, T6**.
- **Chân không:** van **V4**, bình tách nước, **bơm tia nước**; van thông khí **V5** (bấm trực tiếp trên sơ đồ hoặc dùng nút ở bảng máy).

Ký hiệu T1…T7, F1, F2, P1, V1…V5 là quy ước của ứng dụng; khi dạy trên máy thật cần đối chiếu với sơ đồ dán trên bảng máy.

## Thao tác
| Nhóm | Thao tác |
|---|---|
| Nguồn và gia nhiệt | Công tắc nguồn; công suất điện trở 0 – 3 kW; châm nước cất |
| Nước giải nhiệt | Lưu lượng V1, V2: 0 – 6 l/min; nhiệt độ nước vào 15 – 35 °C |
| Chân không, khí không ngưng | Bơm tia nước + V4; van thông khí V5; nạp khí +10 mbar |
| Trạng thái đầu | Sôi ở 1 atm; chân không 0,3 bar; có khí không ngưng; khởi đầu nguội |

**Bảo vệ:** rơ-le áp suất cao cắt điện trở ở 2,0 bar (đóng lại ở 1,7 bar); van an toàn mở ở 2,2 bar; cắt điện trở khi mức nước thấp (dưới 0,90 kg).

## Bài thí nghiệm gợi ý
1. **So sánh ngưng tụ màng và ngưng tụ giọt** ở áp suất khí quyển: cùng lưu lượng và nhiệt độ nước, so sánh Δt = T7 − t_bm và hệ số tỏa nhiệt α của hai ống.
2. **Ảnh hưởng của áp suất:** giảm công suất điện trở (hoặc hút chân không) để bình ổn định ở 0,3 – 1,5 bar, ghi điểm đo ở từng áp suất.
3. **Ảnh hưởng của khí không ngưng:** ở áp suất thấp hơn khí quyển, nạp khí từng 10 mbar; nhận biết qua T7 thấp hơn t_s(p) và α giảm mạnh. Liên hệ: xả khí không ngưng ở thiết bị ngưng tụ của hệ thống lạnh.
4. **Ảnh hưởng của nước giải nhiệt:** thay đổi lưu lượng, nhiệt độ nước vào; theo dõi Q và áp suất trong bình.
5. **Trình tự vận hành từ trạng thái nguội:** mở nước, bật nguồn, mở V5 đun sôi để đuổi không khí rồi đóng V5 (hoặc hút chân không trước khi đun). Nếu đun khi còn không khí và bình kín, áp suất tăng đến khi rơ-le áp suất cao tác động.

## Tính toán hiển thị (thế số theo số đo hiện tại)
- Nhiệt lượng ngưng tụ: Q = ṁ·c_p·(t_ra − t_vào)
- Mật độ dòng nhiệt: q = Q / A, với A = 36,18 cm² mỗi ống
- Hệ số tỏa nhiệt khi ngưng: α = q / (T7 − t_bm)
- Lượng nước ngưng: ṁ_ng = Q / r
- α lý thuyết ngưng màng trên ống đứng (Nusselt); α tham khảo ngưng giọt của hơi nước (Griffith)
- Áp suất riêng phần: p_h = p_s(T7); p_kk = p − p_h

**Bảng ghi số liệu:** bấm *Ghi điểm đo* khi số đo ổn định; ứng dụng vẽ α theo Δt (thang log) và xuất CSV (dấu phân cách `;`, mở được bằng Excel).

## Mô hình tính (giả định của mô phỏng)
- Nước và hơi trong bình cân bằng ở nhiệt độ T7; áp suất p = p_s(T7) + áp suất riêng phần không khí.
- Phía hơi: ngưng màng theo Nusselt, ngưng giọt theo Griffith; khí không ngưng làm giảm α theo hệ số (1 − y)² / (1 + 30·y), y là phần mol không khí.
- Phía nước: α_n = 4000·(V/2)^0,8 W/(m²·K), V tính bằng l/min; tổn thất nhiệt ra môi trường 3 W/K, môi trường 30 °C.
- Thông số lấy theo catalogue WL 230: điện trở 3 kW, diện tích ống ngưng 36,18 cm², dung tích bình 3,8 lít. Các thông số còn lại (kích thước ống, ngưỡng bảo vệ, lượng nước 1,20 kg, tốc độ hút của bơm tia nước) là giá trị giả định.
- Tính chất nước – hơi nước bão hòa tính trước bằng CoolProp (0 – 140 °C, bước 2 K).

Số liệu của mô phỏng chỉ minh họa xu hướng, không thay cho số đo trên mô hình thật.

## Sửa trang mô phỏng
Sửa `tools/template.html`, rồi trong thư mục `tools` chạy `python gen.py` (cần CoolProp) và `python build.py` (cần Pillow) để dựng lại `ngung_tu.html`.
