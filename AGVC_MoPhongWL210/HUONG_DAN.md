# AGVC_MoPhongWL210 – Mô phỏng mô hình thí nghiệm quá trình bay hơi (GUNT WL 210)

**Tác giả:** ThS. Lê Vĩnh Triều – Trưởng bộ môn Điện lạnh, Khoa Điện, Trường Cao đẳng nghề An Giang

![](../docs/images/sodo_mophong_wl210.png)

Mô phỏng theo thời gian mô hình thí nghiệm **quá trình bay hơi GUNT WL 210**: môi chất **R1233zd(E)** (sôi ở khoảng 18 °C, 1 atm) đi từ dưới lên trong **ống bay hơi thủy tinh hai lớp**, nước nóng chảy ngược chiều trong vỏ bọc. Sinh viên quan sát **các dạng dòng chảy khi bay hơi** và **khủng hoảng sôi**, khảo sát ảnh hưởng của **lưu lượng, nhiệt độ, áp suất**, tập đọc số đo và tính toán trước khi làm trên mô hình thật. Mô phỏng chạy ngay trong trình duyệt (tạm dừng, ×1, ×5, ×20, ×60).

## Chạy trên máy

```bash
cd AGVC_MoPhongWL210
python -m venv .venv
# Windows: .venv\Scripts\activate      macOS: source .venv/bin/activate
pip install -r requirements.txt
python -m streamlit run app.py --server.port 8523
```

Cũng có thể mở thẳng `wl210.html` bằng trình duyệt, không cần Python.

## Streamlit Community Cloud

| Ô | Giá trị |
|---|---|
| Repository | `trieucdnag/AGVC-HeThongLanh` |
| Branch | `main` |
| Main file path | `AGVC_MoPhongWL210/app.py` |
| App URL (gợi ý) | `agvc-wl210` |
| Python version | 3.12 |

## Nội dung sơ đồ
- **Mạch nước nóng (đỏ):** bình nước nóng có điện trở 2 kW và bộ điều nhiệt (5 – 80 °C), nhiệt kế, bơm 3 cấp, bình giãn nở; nước vào vỏ bọc ở đỉnh ống (**T1**), ra ở đáy (**T2**), lưu lượng **F1**. Màu vỏ bọc đổi theo nhiệt độ nước.
- **Mạch môi chất (xanh lá):** lỏng vào đáy ống (**T3**), hơi ra ở đỉnh (**T4**) lên **bình góp**; hơi ngưng trên **ống xoắn đồng**, giọt lỏng rơi xuống, lỏng hồi về đáy ống qua **van V1** (điều chỉnh lưu lượng). Tuần hoàn tự nhiên do chênh lệch cột lỏng đường hồi và cột hỗn hợp trong ống. Bình góp có nhiệt kế **T7**, áp kế **P1** (bar g), **van an toàn**, **rơ-le áp suất**.
- **Nước giải nhiệt (xanh dương):** van **V2**, lưu lượng kế **F2**, nhiệt độ vào **T5**, ra **T6**. Thay đổi nước giải nhiệt là cách chỉnh áp suất trong mạch môi chất.
- **Chân không:** bơm tia nước + van **V3** hút khí không ngưng ra khỏi bình góp (bấm trên sơ đồ hoặc nút ở bảng máy).
- **Ống bay hơi:** mỗi đoạn ống hiện đúng dạng dòng chảy đang có, hoa văn chạy theo vận tốc dòng; ngoặc bên phải ghi ký hiệu vùng và vùng sôi **H**; vách ống chuyển vàng – cam khi nhiệt độ vách cao (vách khô, sôi màng). **Đầu dò di động** đọc tại chỗ: dạng dòng, nhiệt độ môi chất – vách – nước nóng, t<sub>s</sub>, độ khô x, độ rỗng φ, q, α, q<sub>th</sub>, áp suất.

| Ký hiệu | Dạng dòng chảy |
|---|---|
| A | Lỏng chưa sôi (một pha, quá lạnh) |
| B | Sôi quá lạnh – bọt sinh ra trên vách rồi tan |
| C | Dòng bọt |
| D | Dòng nút (bọt lớn hình viên đạn) |
| E | Dòng hình khuyên (màng lỏng trên vách, lõi hơi) |
| F | Dòng phân tán (vách khô, giọt lỏng trong hơi) |
| G | Hơi quá nhiệt (một pha) |
| K | Sôi màng – khủng hoảng sôi (lớp hơi phủ vách) |
| H | Vùng sôi |

Ký hiệu T1…T7, F1, F2, P1, V1…V3 là quy ước của ứng dụng; khi dạy trên máy thật cần đối chiếu với sơ đồ dán trên bảng máy.

## Thao tác
| Nhóm | Thao tác |
|---|---|
| Nguồn và nước nóng | Công tắc nguồn; bơm Tắt / cấp 1 – 2 – 3 (90 – 150 – 220 l/h); bộ điều nhiệt 5 – 80 °C |
| Mạch môi chất | Van V1: 2 – 100 % |
| Nước giải nhiệt | Van V2: 0 – 400 l/h; nhiệt độ nước vào 8 – 30 °C (cảnh báo khi > 16 °C) |
| Chân không, khí không ngưng | Bơm tia nước + V3 (hút cả hơi môi chất – lượng môi chất giảm); lọt khí +20 mbar |
| Trạng thái đầu | Vận hành chuẩn; Đủ các dạng dòng; Hơi quá nhiệt; Hơi ẩm ra; Khủng hoảng sôi; Có khí không ngưng; Khởi đầu nguội |

**Bảo vệ:** rơ-le áp suất ngắt điện trở và bơm nước nóng ở +1,2 bar g, đóng lại ở +0,9 bar g; van an toàn mở ở +1,5 bar g (xả môi chất ra ngoài).

## Bài thí nghiệm gợi ý
1. **Quan sát các dạng dòng chảy** (A … G) ở trạng thái chuẩn và ở trạng thái «Đủ các dạng dòng»; ghi chiều dài từng vùng, đối chiếu biên dạng nhiệt độ với hình trong catalogue.
2. **Ảnh hưởng của lưu lượng môi chất:** khép dần V1 (30 → 15 → 8 → 4 %): vùng sôi ngắn lại, xuất hiện vách khô (F) và hơi quá nhiệt (G); mở lớn V1: hơi ra là hơi ẩm.
3. **Ảnh hưởng của nhiệt độ nước nóng – khủng hoảng sôi:** tăng từng 5 K đến 80 °C, theo dõi q, t vách; khi xuất hiện sôi màng K, hạ dần nhiệt độ và ghi nhiệt độ vách ướt lại (trễ của đường cong sôi).
4. **Ảnh hưởng của áp suất:** thay đổi lưu lượng, nhiệt độ nước giải nhiệt; ghi P1, t<sub>s</sub> và chiều dài các vùng.
5. **Khí không ngưng:** nhận biết qua T7 thấp hơn t<sub>s</sub>(P1); hút khí bằng bơm tia nước và theo dõi lượng môi chất bị hút theo.

## Tính toán hiển thị (thế số theo số đo hiện tại)
- Áp suất tuyệt đối p = P1 + 1,013; t<sub>s</sub> = f(p) theo bảng hơi bão hòa R1233zd(E)
- Nhiệt lượng cấp: Q = ṁ<sub>n</sub>·c<sub>p</sub>·(T1 − T2); mật độ dòng nhiệt trung bình q̄ = Q / A, A = π·d·L = 0,0528 m²
- Độ chênh nhiệt độ trung bình logarit, hệ số truyền nhiệt k = Q / (A·Δt<sub>tb</sub>)
- Độ quá lạnh vào t<sub>s</sub> − T3, độ quá nhiệt ra T4 − t<sub>s</sub>; lưu lượng môi chất ṁ<sub>R</sub> = Q / (h<sub>ra</sub> − h<sub>vào</sub>) khi hơi ra quá nhiệt
- Nhiệt lượng ngưng tụ Q<sub>k</sub> = ṁ<sub>gn</sub>·c<sub>p</sub>·(T6 − T5)
- Khủng hoảng sôi: q<sub>Kutateladze</sub>, q<sub>th</sub> của ống, q<sub>max</sub>, t<sub>vách,max</sub>, chiều dài vùng sôi màng và vùng vách khô

**Bảng ghi số liệu:** bấm *Ghi điểm đo* khi số đo ổn định; ứng dụng vẽ bản đồ chiều dài các dạng dòng chảy theo từng điểm đo và xuất CSV (dấu phân cách `;`, mở được bằng Excel).

![](../docs/images/dothi_wl210.png)

## Mô hình tính (giả định của mô phỏng)
- Theo catalogue WL 210: ống bay hơi Ø16/24 mm dài 1050 mm, điện trở 2 kW, R1233zd(E) nạp 1,2 kg, thang áp suất −1 … 1,5 bar, nước giải nhiệt ≥ 320 l/h, ≤ 16 °C. Các thông số khác (lưu lượng 3 cấp bơm, bình nước nóng 12 lít, ống xoắn UA = 120 W/K, thể tích khí bình góp 3 lít, ngưỡng bảo vệ) là giá trị giả định.
- Ống chia 70 đoạn; nước nóng đi xuống, môi chất đi lên; giải cân bằng năng lượng từng đoạn, áp suất dọc ống kể cả cột thủy tĩnh của hỗn hợp.
- Phía môi chất: lỏng một pha – đối lưu cưỡng bức và tự nhiên; sôi bọt – Cooper; sôi trong ống – thêm thành phần đối lưu theo X<sub>tt</sub>; sôi màng – Bromley; dòng phân tán và hơi – Dittus–Boelter phía hơi. Vách thủy tinh λ = 1,15 W/(m·K).
- Độ khô thực (Levy, kể đến sôi quá lạnh), độ rỗng (Zivi); ranh giới dạng dòng theo độ rỗng: bọt < 25 %, nút < 75 %, hình khuyên đến khi khô vách.
- Khủng hoảng sôi: q<sub>th</sub> = 0,053·q<sub>Kutateladze</sub>·(1 − x), tăng theo độ quá lạnh (Ivey–Morris); vách ướt lại khi độ quá nhiệt vách < 20 K. Hệ số 0,053 chọn để hiện tượng xảy ra trong phạm vi nhiệt độ nước nóng của mô hình (60 – 80 °C). Độ khô bắt đầu khô vách giảm khi mật độ dòng nhiệt tăng.
- Tính chất nhiệt động R1233zd(E) tính trước bằng CoolProp (0 – 110 °C, bước 1 K). CoolProp chưa có mô hình độ nhớt, dẫn nhiệt, sức căng bề mặt cho R1233zd(E) nên các đại lượng này dùng tương quan ước lượng.

Số liệu của mô phỏng chỉ minh họa xu hướng, không thay cho số đo trên mô hình thật.

## Sửa trang mô phỏng
Sửa `tools/template.html` (giao diện) hoặc `tools/phys.js` (lõi mô hình), rồi trong thư mục `tools` chạy `python gen.py` (cần CoolProp) và `python build.py` (cần Pillow) để dựng lại `wl210.html`. Có thể chạy thử lõi mô hình bằng Node (`phys.js` không dùng DOM).
