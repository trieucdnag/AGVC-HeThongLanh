# AGVC_MoPhongET422 – Mô phỏng mô hình điều chỉnh năng suất lạnh và sự cố trong hệ thống lạnh (GUNT ET 422)

**Tác giả:** ThS. Lê Vĩnh Triều – Trưởng bộ môn Điện lạnh, Khoa Điện, Trường Cao đẳng nghề An Giang

![](../docs/images/sodo_mophong_et422.png)

Mô phỏng theo thời gian mô hình đào tạo **GUNT ET 422 «Capacity control and faults in refrigeration systems»**: hệ thống lạnh thương nghiệp **một máy nén – hai dàn bay hơi** (buồng lạnh và buồng đông), môi chất **R449A**. Dùng để sinh viên làm quen các thiết bị điều chỉnh năng suất lạnh (thermostat, KVP, KVC, KVL, KVR), hai cách xả đá, ảnh hưởng của quá lạnh và tập chẩn đoán **12 sự cố giả lập** trước khi làm trên mô hình thật. Mô phỏng chạy ngay trong trình duyệt (tạm dừng, ×1, ×5, ×20, ×60, ×200).

## Chạy trên máy

```bash
cd AGVC_MoPhongET422
python -m venv .venv
# Windows: .venv\Scripts\activate      macOS: source .venv/bin/activate
pip install -r requirements.txt
python -m streamlit run app.py --server.port 8521
```

Cũng có thể mở thẳng `et422.html` bằng trình duyệt, không cần Python.

## Streamlit Community Cloud

| Ô | Giá trị |
|---|---|
| Repository | `trieucdnag/AGVC-HeThongLanh` |
| Branch | `main` |
| Main file path | `AGVC_MoPhongET422/app.py` |
| App URL (gợi ý) | `agvc-et422` |
| Python version | 3.12 |

## Nội dung sơ đồ
- **Máy nén** có rơ-le áp suất kép **PSH / PSL**, **bình tách dầu** và đường hồi dầu.
- **Dàn ngưng tụ** có quạt; **van KVR** (điều chỉnh áp suất ngưng tụ) ở lối ra dàn và **van NRD** đưa gas nóng vào bình chứa; bình chứa, phin lọc – sấy, kính xem lỏng.
- **Mỗi buồng:** lưu lượng kế, **thiết bị hồi nhiệt** (quá lạnh lỏng – quá nhiệt hơi hút; bấm vào để bật / đi tắt), van điện từ cấp lỏng do thermostat điều khiển (SV1, SV2), van tiết lưu nhiệt TXV, dàn bay hơi có quạt.
- **Buồng lạnh:** **van KVP** (điều chỉnh áp suất bay hơi) trên đường hút.
- **Buồng đông:** điện trở xả đá 125 W; nhánh **gas nóng xả đá** (SV3) đưa hơi nóng đi ngược qua dàn, lỏng ngưng qua **van một chiều xả đá** về đường lỏng; van SV4 và **van một chiều NRV** trên đường hút.
- **Đường hút chung:** **van KVL** (điều chỉnh khởi động) trước máy nén; **van KVC** (điều chỉnh năng suất) đi tắt gas nóng từ đường đẩy về đường hút.

Sơ đồ là sơ đồ nguyên lý của ứng dụng, dựng theo mô tả và chú giải trong catalogue ET 422. Ký hiệu P1…P5, T1…T11, F1, F2, E1, SV1…SV4 là quy ước của ứng dụng; khi dạy trên máy thật cần đối chiếu với sơ đồ dán trên bảng máy.

| Ký hiệu | Vị trí đo |
|---|---|
| P1, P2, P3 | Áp suất hút máy nén (sau KVL), áp suất đẩy, áp suất bình chứa (bar dư) |
| P4, P5 | Áp suất bay hơi dàn buồng lạnh (trước KVP), dàn buồng đông (trước NRV) |
| T1, T2, T3 | Nhiệt độ hơi hút, hơi đẩy, lỏng ra bình chứa |
| T4, T5 | Nhiệt độ lỏng trước van tiết lưu buồng lạnh, buồng đông (sau hồi nhiệt) |
| T6, T7 | Nhiệt độ hơi ra dàn bay hơi buồng lạnh, buồng đông |
| T10, T11 | Nhiệt độ hơi sau thiết bị hồi nhiệt buồng lạnh, buồng đông |
| T8, T9 | Nhiệt độ không khí buồng lạnh, buồng đông |
| F1, F2 | Lưu lượng lỏng cấp cho buồng lạnh, buồng đông (L/h) |
| E1 | Công suất điện của máy nén (W) |

## Thao tác
| Nhóm | Thao tác |
|---|---|
| Nguồn và máy nén | Công tắc nguồn, công tắc máy nén |
| Buồng lạnh, buồng đông | Cấp lạnh / không cấp lạnh (chạy riêng hoặc song song), quạt dàn, hồi nhiệt, thermostat đặt −25 … +15 °C (vi sai 2 K), tải nhiệt 0 – 500 W |
| Xả đá buồng đông | Chọn điện trở 125 W hoặc gas nóng; bắt đầu / dừng; tạo tuyết bám để thử |
| Van điều chỉnh | KVP 0 – 5,5 bar; KVL 0,2 – 6 bar; KVC 0,2 – 6 bar và van chặn nhánh KVC; KVR 5 – 17,5 bar |
| Dàn ngưng và môi trường | Quạt dàn ngưng 0 – 100 %; nhiệt độ không khí 10 – 38 °C |
| Sự cố | 12 nút sự cố; **sự cố ẩn ngẫu nhiên** (không hiện tên) – **hiện đáp án** – xóa sự cố |
| Trạng thái đầu | Hai buồng song song; chỉ buồng lạnh; chỉ buồng đông; dàn đông bám tuyết; khởi động từ nhiệt độ phòng |

**Bảo vệ:** PSH dừng máy nén ở 22 bar dư (đóng lại ở 17 bar); PSL dừng máy nén ở 0,2 bar dư (đóng lại ở 1,2 bar); trễ đóng lại 30 s. Thermostat chỉ đóng ngắt van điện từ cấp lỏng: máy nén hút kiệt dàn rồi dừng theo PSL (pump-down).

## Bài thí nghiệm gợi ý
1. **Thermostat – van điện từ – PSL:** chạy song song, theo dõi chu kỳ gọi lạnh – hút kiệt – nghỉ.
2. **Van KVP:** thay đổi giá trị đặt, so sánh P4 với P5 và hai mức áp suất bay hơi trên đồ thị lgP-h.
3. **Van KVC:** chạy riêng một buồng; so sánh số lần đóng cắt máy nén, T1, T2, E1 khi có và không có KVC.
4. **Van KVL:** khởi động từ nhiệt độ phòng với KVL 2,5 bar và 6 bar; so sánh E1, đèn quá tải. Lặp lại ngay sau xả đá.
5. **Van KVR:** giảm nhiệt độ không khí xuống 10 – 15 °C; theo dõi P2, P3, F1, F2 với KVR 6 bar và 12 bar.
6. **Quá lạnh nhờ hồi nhiệt:** bật / đi tắt hồi nhiệt; ghi T3, T4 (T5), T6 (T7), T10 (T11), q0, độ khô sau tiết lưu.
7. **Xả đá:** so sánh thời gian xả đá và độ tăng nhiệt độ buồng đông giữa điện trở và gas nóng. Xả đá gas nóng cần máy nén đang chạy (buồng lạnh đang gọi lạnh).
8. **Tìm sự cố:** bấm «Sự cố ẩn ngẫu nhiên», ghi số đo, so với trạng thái bình thường, kết luận rồi bấm «Hiện đáp án».

## 12 sự cố giả lập
Danh mục sự cố lấy theo tài liệu ET 422; **cách giả lập (kẹt đóng, kẹt mở, mức độ tắc) là giả định của ứng dụng**, trên máy thật có thể khác.

| Số | Sự cố | Dấu hiệu chính |
|---|---|---|
| 1 | Van một chiều NRV trước van KVL kẹt đóng | P5 cao hơn P1 nhiều, F2 về 0, T9 tăng; buồng lạnh bình thường |
| 2 | Van một chiều xả đá gas nóng kẹt đóng | Chỉ lộ ra khi xả đá gas nóng: P5 tăng nhưng dàn không nóng, tuyết không tan |
| 3 | Đường đẩy máy nén bị tắc một phần | P2 cao hơn P3 rõ rệt, T2 và E1 tăng; tải lớn thì PSH tác động |
| 4 | Máy nén không kín | P1 cao, P2 thấp, T1 và T2 tăng, máy nén không hút kiệt được |
| 5 | Van KVL kẹt gần đóng | P1 thấp hơn P5 nhiều, PSL tác động lặp lại |
| 6 | Đường hút máy nén bị tắc một phần | Giống số 5; đặt KVL về lớn nhất thì chênh áp vẫn còn |
| 7 | Van KVC kẹt mở | P1 cao, T1 và T2 rất cao, năng suất lạnh giảm, máy nén không ngắt theo PSL |
| 8 | Bình tách dầu hỏng (van phao kẹt mở) | T1 tăng, T2 tăng nhẹ, năng suất lạnh giảm ít |
| 9 | Phin lọc – sấy bị tắc | Kính xem lỏng có bọt, T4 và T5 thấp hơn T3 nhiều, độ quá nhiệt lớn |
| 10 | Van KVP kẹt mở | P4 bằng P5, nhiệt độ bay hơi buồng lạnh rất thấp |
| 11 | Van tiết lưu buồng lạnh kẹt gần đóng | F1 rất nhỏ, độ quá nhiệt buồng lạnh lớn, T8 không đạt |
| 12 | Van tiết lưu buồng đông kẹt mở | F2 lớn, độ quá nhiệt ≈ 0, P5 và P1 cao, lỏng về máy nén |

## Tính toán hiển thị (thế số theo số đo hiện tại)
- Áp suất tuyệt đối p = p dư + 1,013 bar. R449A là hỗn hợp không đồng sôi: t0 lấy theo **điểm sương**, tk lấy theo **điểm sôi**.
- Độ quá nhiệt ra dàn SH = T6 − t0L (T7 − t0Đ); độ quá lạnh SC = tk − T3; tỷ số nén π = p2 / p1.
- Quá lạnh thêm nhờ hồi nhiệt Δt = T3 − T4 (T5); Δq0 = h3 − h4.
- q0 = h5 − h4; ṁ = F·ρ′; Q0 = ṁ·q0 cho từng buồng; ΣQ0 = Q0L + Q0Đ.
- Công nén riêng l = h2 − h1; hệ số lạnh thực COP = ΣQ0 / E1.

![](../docs/images/dothi_et422.png)

## Mô hình tính (giả định của mô phỏng)
- Thông số lấy theo catalogue ET 422: môi chất R449A; máy nén 1640 W lạnh / 980 W điện ở −10 / 50 °C; quạt dàn ngưng 570 m³/h; diện tích dàn bay hơi 1,12 m² (buồng lạnh) và 1,88 m² (buồng đông); điện trở xả đá 125 W; dải đặt KVC, KVL 0,2 – 6 bar, KVP 0 – 5,5 bar, thermostat −25 … 15 °C; lưu lượng kế 2 – 29 L/h.
- Giá trị giả định: hệ số truyền nhiệt các dàn, nhiệt dung và tổn thất nhiệt của hai buồng, ngưỡng PSH / PSL, quá nhiệt đặt của TXV 7 K, hiệu suất hồi nhiệt 0,5, đặc tính các van điều chỉnh, tốc độ bám tuyết, mức độ của từng sự cố; điều kiện thử máy nén giả định hơi hút 20 °C, lỏng không quá lạnh.
- Máy nén: ṁ = ρ1·V·λ với λ = 0,92 − 0,04·π; công suất điện gồm 120 W không tải cộng công nén đoạn nhiệt chia hiệu suất (hiệu chỉnh theo catalogue).
- Dàn ngưng, dàn bay hơi: phương pháp hiệu suất – NTU phía không khí. Van KVR làm lỏng dâng trong dàn ngưng khi áp suất ngưng tụ thấp hơn giá trị đặt.
- Xả đá gas nóng: dàn buồng đông làm việc như dàn ngưng ở áp suất gần áp suất đẩy; xả đá kết thúc khi dàn đạt +10 °C và hết tuyết hoặc sau 30 phút.
- R449A được tính như hỗn hợp R32 / R125 / R1234yf / R134a (24,3 / 24,7 / 25,3 / 25,7 % khối lượng) bằng CoolProp, bảng −50 … 62 °C; gốc entanpi h′ = 200 kJ/kg ở 0 °C.

Số liệu của mô phỏng chỉ minh họa xu hướng, không thay cho số đo trên mô hình thật.

## Sửa trang mô phỏng
Sửa `tools/template.html` (giao diện, sơ đồ) hoặc `tools/model.js` (mô hình tính), rồi trong thư mục `tools` chạy `python gen.py` (cần CoolProp) và `python build.py` (cần Pillow) để dựng lại `et422.html`.
