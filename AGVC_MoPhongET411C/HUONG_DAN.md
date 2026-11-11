# AGVC_MoPhongET411C – Mô phỏng mô hình hệ thống lạnh nén hơi (GUNT ET 411C)

**Tác giả:** ThS. Lê Vĩnh Triều – Trưởng bộ môn Điện lạnh, Khoa Điện, Trường Cao đẳng nghề An Giang

![](../docs/images/sodo_mophong_et411c.png)

Mô phỏng theo thời gian mô hình đào tạo **hệ thống lạnh nén hơi GUNT ET 411C**: máy nén kín, dàn ngưng tụ và dàn bay hơi ống cánh **trong suốt** có quạt, môi chất **R513A**; cụm tiết lưu gồm **van tiết lưu nhiệt (TXV)** và **ba ống mao 1,5 m – 3 m – 6 m**; **bình chứa dự trữ** để nạp thêm hoặc rút bớt môi chất. Dùng để sinh viên làm quen thao tác, đọc số đo, dựng chu trình trên đồ thị lgP-h và tập tính toán trước khi làm trên mô hình thật. Mô phỏng chạy ngay trong trình duyệt (tạm dừng, ×1, ×5, ×20, ×60).

## Chạy trên máy

```bash
cd AGVC_MoPhongET411C
python -m venv .venv
# Windows: .venv\Scripts\activate      macOS: source .venv/bin/activate
pip install -r requirements.txt
python -m streamlit run app.py --server.port 8520
```

Cũng có thể mở thẳng `et411c.html` bằng trình duyệt, không cần Python.

## Streamlit Community Cloud

| Ô | Giá trị |
|---|---|
| Repository | `trieucdnag/AGVC-HeThongLanh` |
| Branch | `main` |
| Main file path | `AGVC_MoPhongET411C/app.py` |
| App URL (gợi ý) | `agvc-et411c` |
| Python version | 3.12 |

## Nội dung sơ đồ
- **Máy nén kín** có rơ-le áp suất cao **PSH** và thấp **PSL**; áp kế phía hút, phía đẩy (bar dư).
- **Dàn ngưng tụ trong suốt:** ống xoắn tô màu theo ba vùng làm mát hơi – ngưng tụ – quá lạnh (lỏng dâng khi nạp thừa).
- **Dàn bay hơi trong suốt:** vùng sôi và vùng quá nhiệt thay đổi theo lượng lỏng cấp vào.
- **Đường lỏng:** bình chứa cao áp (có mức lỏng), phin lọc – sấy, kính xem lỏng (có bọt khi thiếu lỏng), lưu lượng kế.
- **Cụm tiết lưu:** bốn nhánh song song, mỗi nhánh một van chặn – bấm vào van để chọn van TXV hoặc ống mao 1,5 m / 3 m / 6 m.
- **Bình tách lỏng** trên đường hút (có mức lỏng khi dàn bay hơi ngập lỏng).
- **Bình chứa dự trữ:** van **VN** nạp thêm môi chất vào đường hút, van **VR** rút bớt lỏng từ đường lỏng.

Ký hiệu P1, P2, T1…T5, F1, E1, VN, VR, PSH, PSL là quy ước của ứng dụng; khi dạy trên máy thật cần đối chiếu với sơ đồ dán trên bảng máy.

| Ký hiệu | Vị trí đo |
|---|---|
| P1, P2 | Áp suất hút, áp suất đẩy (bar dư) |
| T1, T2 | Nhiệt độ hơi hút, hơi đẩy của máy nén |
| T3 | Nhiệt độ lỏng trước cụm tiết lưu |
| T4, T5 | Nhiệt độ môi chất vào, ra dàn bay hơi |
| F1 | Lưu lượng khối lượng môi chất (kg/h) |
| E1 | Công suất điện của máy nén (W) |

## Thao tác
| Nhóm | Thao tác |
|---|---|
| Nguồn và máy nén | Công tắc nguồn (quạt hai dàn), công tắc máy nén |
| Quạt và không khí | Quạt dàn ngưng tụ, quạt dàn bay hơi 0 – 100 %; nhiệt độ không khí 18 – 38 °C |
| Phần tử tiết lưu | Van TXV (quá nhiệt đặt 3 – 14 K), ống mao 1,5 m, 3 m, 6 m |
| Lượng môi chất | Nạp thêm (VN), rút bớt (VR), về lượng nạp chuẩn |
| Trạng thái đầu | Ổn định với van TXV; ổn định với ống mao 3 m; nạp thiếu; nạp thừa; khởi động nguội |

**Bảo vệ:** PSH dừng máy nén ở 16 bar dư (đóng lại ở 12 bar); PSL dừng máy nén ở 0,3 bar dư (đóng lại ở 1,5 bar).

## Bài thí nghiệm gợi ý
1. **Nhận biết chu trình:** chạy ổn định với van TXV, quan sát các vùng trong hai dàn, đối chiếu bốn điểm nút trên đồ thị lgP-h.
2. **So sánh phần tử tiết lưu:** lần lượt chọn ống mao 1,5 m, 3 m, 6 m; ghi áp suất hút, độ quá nhiệt, lưu lượng, Q0, COP. Ống mao ngắn làm dàn bay hơi ngập lỏng (SH ≈ 0, lỏng về bình tách lỏng); ống mao dài làm dàn thiếu lỏng (SH lớn, áp suất hút thấp).
3. **Thay đổi tải:** giảm quạt dàn bay hơi với van TXV rồi với ống mao 3 m; so sánh khả năng tự điều chỉnh.
4. **Nạp thiếu môi chất:** mở VR rút dần môi chất; theo dõi mức lỏng bình chứa cao áp, bọt ở kính xem lỏng, áp suất hút, độ quá nhiệt, năng suất lạnh.
5. **Nạp thừa môi chất:** mở VN nạp thêm đến khi bình chứa cao áp đầy; theo dõi độ quá lạnh, áp suất ngưng tụ, công suất máy nén.
6. **Giải nhiệt kém:** giảm quạt dàn ngưng tụ đến khi PSH tác động.

## Tính toán hiển thị (thế số theo số đo hiện tại)
- Áp suất tuyệt đối p = p dư + 1,013 bar; t0 = ts(p0), tk = ts(pk)
- Độ quá nhiệt SH = T1 − t0; độ quá lạnh SC = tk − T3; tỷ số nén π = pk / p0
- q0 = h1 − h4; l = h2 − h1; qk = h2 − h3 (h4 = h3)
- Q0 = ṁ·q0; Qk = ṁ·qk
- Hệ số lạnh của chu trình ε = q0 / l; hệ số lạnh thực COP = Q0 / E1
- Hiệu suất nén đoạn nhiệt ηs = (h2s − h1) / (h2 − h1); hiệu suất tổng của máy nén η = ṁ·(h2s − h1) / E1
- Thể tích hút thực Vtt = ṁ·v1

**Bảng ghi số liệu:** bấm *Ghi điểm đo* khi số đo ổn định; xuất CSV (dấu phân cách `;`, mở được bằng Excel).

![](../docs/images/dothi_et411c.png)

## Mô hình tính (giả định của mô phỏng)
- Thông số lấy theo catalogue ET 411C: môi chất R513A, tổng lượng nạp 2,5 kg; máy nén 463 W lạnh / 288 W điện ở 7,2 / 54,4 °C; lưu lượng gió dàn ngưng 300 m³/h, dàn bay hơi 180 m³/h; bình chứa 1,3 lít; ống mao 1,5 m – 3 m – 6 m; thang áp kế −1…9 bar và −1…24 bar.
- Giá trị giả định: lượng môi chất tuần hoàn chuẩn 1,50 kg (còn lại 1,00 kg trong bình chứa dự trữ), hệ số truyền nhiệt hai dàn, ngưỡng PSH / PSL, quán tính nhiệt, hiệu suất chỉ thị 0,72; điều kiện thử máy nén giả định hơi hút 35 °C, lỏng 46,1 °C.
- Máy nén: ṁ = ρ1·V·λ với λ = 0,92 − 0,04·π; công suất điện gồm 45 W không tải cộng công nén đoạn nhiệt chia hiệu suất (hiệu chỉnh theo catalogue).
- Hai dàn: phương pháp hiệu suất – NTU phía không khí; lưu lượng gió và k·F giảm theo tốc độ quạt.
- Ống mao: ṁ tỉ lệ với √(ρ·Δp) và với 1/√L; ống mao 3 m được hiệu chỉnh vừa với chế độ chuẩn (quạt 100 %, không khí 28 °C). Van TXV giữ độ quá nhiệt đặt qua bầu cảm nhiệt (có trễ).
- Phân bố môi chất: lỏng dư nằm trong bình chứa cao áp; bình đầy thì lỏng dâng vào dàn ngưng (tăng quá lạnh, giảm diện tích ngưng tụ); bình cạn thì hơi lẫn vào đường lỏng làm giảm lưu lượng qua tiết lưu. Lỏng không bay hơi hết ở dàn bay hơi về bình tách lỏng.
- R513A được tính như hỗn hợp R1234yf / R134a (56 / 44 % khối lượng) bằng CoolProp, bảng −50…80 °C; gốc entanpi h′ = 200 kJ/kg ở 0 °C.

Số liệu của mô phỏng chỉ minh họa xu hướng, không thay cho số đo trên mô hình thật.

## Sửa trang mô phỏng
Sửa `tools/template.html`, rồi trong thư mục `tools` chạy `python gen.py` (cần CoolProp) và `python build.py` (cần Pillow) để dựng lại `et411c.html`.
