# AGVC_MoPhongET431 – Mô phỏng các thiết bị trao đổi nhiệt trong hệ thống lạnh (GUNT ET 431)

**Tác giả:** ThS. Lê Vĩnh Triều – Trưởng bộ môn Điện lạnh, Khoa Điện, Trường Cao đẳng nghề An Giang

![](../docs/images/sodo_mophong_et431.png)

Mô phỏng theo thời gian mô hình đào tạo **GUNT ET 431 – Heat exchangers in the refrigeration circuit**, môi chất **R513A**. Hệ thống lạnh có bốn thiết bị trao đổi nhiệt dùng phổ biến trong kỹ thuật lạnh:

| Số | Thiết bị | Môi chất trao đổi | Chức năng |
|---|---|---|---|
| (1) | Dàn ống cánh có quạt | không khí / môi chất | dàn bay hơi |
| (2) | Dàn tấm (bộ trao đổi nhiệt dạng tấm) | nước / môi chất | dàn bay hơi, nước nóng từ bồn cấp nhiệt |
| (8) | Bộ trao đổi nhiệt ống lồng | môi chất / môi chất | bộ quá nhiệt hơi hút – quá lạnh lỏng, có đường bypass |
| (6) | Dàn ống lồng xoắn | nước / môi chất | dàn ngưng tụ giải nhiệt nước |

Mạch nước gồm **bồn nước (3)** 30 lít, **bơm**, **bộ làm mát (4)** dùng nước máy; nước từ bồn vừa giải nhiệt dàn ngưng vừa cấp nhiệt cho dàn tấm. Bình chứa cao áp (5), máy nén kín (7). Mô phỏng chạy ngay trong trình duyệt (tạm dừng, ×1, ×5, ×20, ×60).

## Chạy trên máy

```bash
cd AGVC_MoPhongET431
python -m venv .venv
# Windows: .venv\Scripts\activate      macOS: source .venv/bin/activate
pip install -r requirements.txt
python -m streamlit run app.py --server.port 8524
```

Cũng có thể mở thẳng `et431.html` bằng trình duyệt, không cần Python.

## Streamlit Community Cloud

| Ô | Giá trị |
|---|---|
| Repository | `trieucdnag/AGVC-HeThongLanh` |
| Branch | `main` |
| Main file path | `AGVC_MoPhongET431/app.py` |
| App URL (gợi ý) | `agvc-et431` |
| Python version | 3.12 |

## Nội dung sơ đồ
- **Đường lỏng:** dàn ngưng → bình chứa cao áp → van **VQ** qua bộ quá nhiệt ống lồng hoặc van **VB** đi tắt (bypass) → lưu lượng kế **F1** → hai nhánh, mỗi nhánh một **van điện từ** (SV1, SV2) và một **van tiết lưu nhiệt** (TXV1, TXV2) có bầu cảm nhiệt đặt ở đầu ra dàn.
- **Dàn ống cánh (1):** ống xoắn tô màu vùng sôi – vùng quá nhiệt, quạt quay theo tốc độ đặt.
- **Dàn tấm (2):** mức sôi trong tấm, lớp băng khi nhiệt độ vách xuống dưới 0 °C.
- **Bộ quá nhiệt (8):** vỏ ngoài chứa lỏng cao áp, ống trong là hơi hút (ngược chiều).
- **Dàn ngưng (6):** ống trong là môi chất (làm mát hơi – ngưng tụ – quá lạnh), ống ngoài là nước.
- **Hộp ĐC** ở dàn tấm và dàn ngưng: giả lập cách nối ống nước **ngược chiều** hay **cùng chiều** với môi chất (bấm vào hộp để đảo).
- Rơ-le áp suất **PSH**, **PSL**; áp kế phía hút, phía đẩy (bar dư).

Ký hiệu P1, P2, T1…T13, F1…F3, E1, SV1, SV2, VQ, VB là quy ước của ứng dụng; khi dạy trên máy thật cần đối chiếu với sơ đồ dán trên bảng máy.

| Ký hiệu | Vị trí đo |
|---|---|
| P1, P2 | Áp suất hút, áp suất đẩy (bar dư) |
| T1, T2 | Hơi hút, hơi đẩy của máy nén |
| T3 | Lỏng ra dàn ngưng (vào bình chứa) |
| T4 | Lỏng sau bộ quá nhiệt, trước van tiết lưu |
| T5, T6 | Môi chất vào, ra dàn ống cánh |
| T7, T8 | Môi chất vào, ra dàn tấm |
| T9 | Hơi hút sau hòa trộn, trước bộ quá nhiệt |
| T10 | Nước nóng ra dàn tấm |
| T11 | Nước giải nhiệt ra dàn ngưng |
| T12 | Không khí ra dàn ống cánh |
| T13 | Nước trong bồn (nước vào dàn tấm và dàn ngưng) |
| F1 | Lưu lượng lỏng môi chất, L/h (thang 2 – 29 L/h) |
| F2, F3 | Lưu lượng nước qua dàn tấm, dàn ngưng, L/h (thang 20 – 250 L/h) |
| E1 | Công suất điện máy nén, W |

## Thao tác
| Nhóm | Thao tác |
|---|---|
| Nguồn | Công tắc nguồn, máy nén, bơm nước; quạt dàn ống cánh 0 – 100 %; nhiệt độ không khí phòng 18 – 36 °C |
| Dàn bay hơi | Mở / đóng SV1, SV2 (bấm trên sơ đồ hoặc nút); quá nhiệt đặt TXV1, TXV2: 2 – 14 K |
| Bộ quá nhiệt | Dùng (VQ mở, VB đóng) / bypass (VQ đóng, VB mở); bấm từng van trên sơ đồ để tạo tình huống mở cả hai hoặc đóng cả hai |
| Mạch nước | F2, F3: 20 – 250 L/h; dàn ngưng, dàn tấm nối ngược chiều / cùng chiều; nước máy qua bộ làm mát 0 – 300 L/h, nhiệt độ nước máy 15 – 32 °C; thay nước bồn |
| Trạng thái đầu | Dàn tấm có quá nhiệt; dàn ống cánh; cả hai dàn; dàn tấm bypass; nối nước cùng chiều; khởi động nguội |

**Bảo vệ:** PSH dừng máy nén ở 16 bar dư (đóng lại ở 12 bar); PSL dừng máy nén ở 0,3 bar dư (đóng lại ở 1,5 bar).

## Bài thí nghiệm gợi ý
1. **Nhận biết thiết bị trao đổi nhiệt:** lần lượt chạy dàn tấm, dàn ống cánh, cả hai dàn; chỉ ra từng thiết bị trao đổi nhiệt giữa những môi chất nào; đối chiếu điểm 1 – 6 trên đồ thị lgP-h.
2. **Cân bằng năng lượng dàn tấm:** chỉ mở SV2; so sánh Q₂ phía nước với phía môi chất; tính Δt<sub>tb</sub> logarit và k·F.
3. **Cân bằng năng lượng dàn ngưng:** so sánh Q₆ phía nước, ṁ·(h₂ − h₃) và Q₀ + E1; phần chênh là nhiệt vỏ máy nén tỏa ra không khí và sai số đo.
4. **Bộ quá nhiệt:** ghi số đo khi dùng rồi khi bypass; so sánh T1, T2, T4, q₀, ṁ, Q₀, COP; kiểm tra Q₈ phía lỏng bằng Q₈ phía hơi.
5. **Vị trí lắp đặt đúng:** đảo nối nước sang cùng chiều; ở dàn ngưng, lỏng ra gặp nước đã nóng nên T3 không xuống dưới T11, độ quá lạnh giảm, áp suất ngưng tụ tăng; ở dàn tấm, hơi ra gặp nước đã nguội nên khó đạt độ quá nhiệt, phần dàn đang sôi giảm.
6. **Lưu lượng nước:** giảm F3 đến khi áp suất đẩy gần ngưỡng PSH; giảm F2 xuống thấp để thấy nước trong dàn tấm đóng băng, lưu lượng giảm và PSL tác động. Tắt bơm khi máy nén đang chạy: PSH tác động.
7. **Quá nhiệt đặt của TXV:** chỉnh 2 – 14 K, theo dõi phần dàn đang sôi, áp suất hút, năng suất lạnh.

## Tính toán hiển thị (thế số theo số đo hiện tại)
- p = p<sub>dư</sub> + 1,013 bar; t₀ = t<sub>s</sub>(p₀), t<sub>k</sub> = t<sub>s</sub>(p<sub>k</sub>); h₅ = h₄ (tiết lưu đẳng entanpi)
- ṁ = F1·ρ′(T4); nước: Q = V·ρ·c·Δt với ρ = 0,998 kg/L, c = 4,18 kJ/(kg·K)
- Dàn tấm: Q₂ = F2·ρ·c·(T13 − T10) = ṁ₂·(h₈ − h₅); Δt<sub>tb</sub> với Δt<sub>max</sub> = T13 − t₀, Δt<sub>min</sub> = T10 − t₀; k·F = Q₂ / Δt<sub>tb</sub>
- Dàn ống cánh: Q₁ = ṁ₁·(h₆ − h₅) (khi chạy cả hai dàn, ṁ₂ = Q₂ / (h₈ − h₅), ṁ₁ = ṁ − ṁ₂)
- Dàn ngưng: Q₆ = F3·ρ·c·(T11 − T13) = ṁ·(h₂ − h₃); Δt<sub>max</sub> = t<sub>k</sub> − T13, Δt<sub>min</sub> = t<sub>k</sub> − T11
- Bộ quá nhiệt: Q₈ = ṁ·(h₃ − h₄) = ṁ·(h₁ − h₉); Δt<sub>a</sub> = T3 − T1, Δt<sub>b</sub> = T4 − T9
- Q₀ = Q₁ + Q₂; COP = Q₀ / E1; η<sub>s</sub> = (h₂ₛ − h₁) / (h₂ − h₁)

**Bảng ghi số liệu:** bấm *Ghi điểm đo* khi số đo ổn định; xuất CSV (dấu phân cách `;`, mở được bằng Excel).

![](../docs/images/dothi_et431.png)

## Mô hình tính (giả định của mô phỏng)
- Thông số lấy theo catalogue ET 431: R513A, lượng nạp 1,3 kg; máy nén 1308 W lạnh / 514 W điện ở 7,2 / 54,4 °C; bình chứa 1,3 lít; thang đo áp suất −1…9 bar và −1…24 bar; nhiệt độ −5…105 °C (bồn 0…60 °C); lưu lượng nước 20…250 L/h, môi chất 2…29 L/h.
- Giá trị giả định: k·F của từng thiết bị, lưu lượng gió dàn ống cánh (≈ 220 m³/h), bồn 30 lít, bộ làm mát bằng nước máy, ngưỡng PSH / PSL, quán tính nhiệt, hiệu suất chỉ thị 0,70; điều kiện thử máy nén giả định hơi hút 35 °C, lỏng 46,1 °C.
- Máy nén: ṁ = ρ₁·V·λ với λ = 0,92 − 0,04·π; công suất điện gồm 70 W không tải cộng công nén đoạn nhiệt chia hiệu suất (hiệu chỉnh theo catalogue).
- Dàn bay hơi, dàn ngưng: phương pháp hiệu suất – NTU, chia vùng sôi / quá nhiệt (ngưng tụ / quá lạnh); khi nối cùng chiều, vùng quá nhiệt (quá lạnh) làm việc với nước đã qua vùng đổi pha.
- Van TXV: giữ độ quá nhiệt đặt qua bầu cảm nhiệt (có trễ); lưu lượng tỉ lệ độ mở và √(ρ·Δp).
- Bộ quá nhiệt ống lồng: ngược chiều, NTU phía hơi 1,3; mở cả VQ và VB thì khoảng 35 % lỏng đi qua bộ quá nhiệt.
- Dàn tấm đóng băng khi nhiệt độ vách dưới −0,5 °C và nước ra gần 0 °C: băng làm giảm k·F và tiết diện kênh nước.
- R513A được tính như hỗn hợp R1234yf / R134a (56 / 44 % khối lượng) bằng CoolProp, bảng −50…80 °C; gốc entanpi h′ = 200 kJ/kg ở 0 °C.

Số liệu của mô phỏng chỉ minh họa xu hướng, không thay cho số đo trên mô hình thật.

## Sửa trang mô phỏng
Sửa `tools/template.html` (giao diện) hoặc `tools/phys.js` (lõi mô hình), rồi trong thư mục `tools` chạy `python gen.py` (cần CoolProp) và `python build.py` (cần Pillow) để dựng lại `et431.html`. Kiểm tra lõi mô hình không cần trình duyệt: `node test.js`.
