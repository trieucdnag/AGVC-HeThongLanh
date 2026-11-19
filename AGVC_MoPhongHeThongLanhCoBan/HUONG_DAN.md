# AGVC_MoPhongHeThongLanhCoBan – Mô phỏng hệ thống lạnh cơ bản

**Tác giả:** ThS. Lê Vĩnh Triều – Trưởng bộ môn Điện lạnh, Khoa Điện, Trường Cao đẳng nghề An Giang

![](../docs/images/sodo_mophong_hethonglanh_coban.png)

Hệ thống lạnh một cấp gồm 4 thiết bị: **máy nén** (pittông, rô-to lăn hoặc xoắn ốc), **dàn ngưng tụ giải nhiệt gió**,
**van tiết lưu tay**, **dàn bay hơi làm lạnh không khí**.

**3 loại hệ thống:** điều hòa không khí (Q0 = 3,5 kW, t0 = 7 °C, tk = 48 °C, gió phòng 27 °C), tủ mát (0,8 kW, t0 = −8 °C,
tk = 45 °C, gió trong tủ 4 °C), tủ đông (0,6 kW, t0 = −28 °C, tk = 45 °C, gió trong tủ −18 °C). Khi chọn hệ thống, môi chất mặc định
(R410A / R134a / R404A) và chế độ chuẩn được nạp, **van tiết lưu tự xoay đến độ mở thiết kế** (40 / 34 / 26 %) để đạt t0 và SH đặt.
Nút **Tự chỉnh van theo SH đặt** tìm độ mở van cho SH bằng giá trị đặt ở điều kiện đang chạy (quạt, độ bẩn, nhiệt độ gió hiện tại).

**12 môi chất chọn được:** HFC / HCFC – R22, R134a, R32, R410A, R404A, R407C, R507A; HFO – R1234yf, R1234ze(E);
tự nhiên – R290, R600a, R717. Trang hiện thành phần, GWP, nhóm an toàn ASHRAE, độ trượt nhiệt độ, điểm tới hạn của môi chất đang chọn.
Môi chất có độ trượt nhiệt độ (R407C ≈ 5 K): t0, tk là nhiệt độ điểm sương; nhiệt độ sau van tiết lưu, lỏng bão hòa (3')
lấy theo điểm sôi; SC tính so với điểm sôi. R717 chỉ để so sánh tính chất nhiệt động (thực tế dùng máy nén hở, thiết bị thép).

## Nội dung
- Sơ đồ động: màu ống theo trạng thái môi chất (hơi quá nhiệt cao áp, đang ngưng tụ, lỏng, hơi ẩm hạ áp, hơi hút), vệt trắng chạy theo lưu lượng; dàn ngưng chia vùng làm mát hơi – ngưng tụ – quá lạnh, dàn bay hơi chia vùng sôi – quá nhiệt; điểm nút 1, 1', 2, 2', 3', 3, 4; đồng hồ áp suất hút – đẩy (bar dư); thẻ t – P (bar tuyệt đối).
- Điều khiển: tốc độ quạt dàn ngưng, quạt dàn bay hơi (30 – 100 %); độ bẩn từng dàn (sạch / bẩn ít / bẩn nhiều); độ mở van tiết lưu tay; nhiệt độ không khí vào hai dàn; chạy / dừng máy; rơ-le áp suất cao (ngắt khi tk vượt 63 °C, phải Reset).
- Mặt cắt máy nén: vỏ máy (hạ áp / cao áp), động cơ, đường đi của hơi trong vỏ, cơ cấu nén chuyển động (pittông – van lá; rô-to lăn – cánh gạt; cặp đĩa xoắn ốc – túi hơi), áp suất – nhiệt độ trong buồng nén theo góc quay, đồ thị chỉ thị p–V; các điểm 1 → 1a → 2c → 2 bên trong máy nén.
- Đồ thị lgP-h (chu trình đang chạy và chu trình chuẩn), bảng so sánh với chế độ chuẩn, bảng điểm nút, tính toán nhiệt thế số, chẩn đoán.

## Mô hình
Khi giảm quạt hoặc dàn bẩn (hệ số truyền nhiệt và lưu lượng gió giảm: bẩn ít 80 % / 90 %, bẩn nhiều 60 % / 75 %):
- dàn bay hơi: P0, t0 giảm rõ, SH giảm, SC giảm nhẹ, Q0 giảm; quạt rất yếu mới có nguy cơ lỏng về máy nén;
- dàn ngưng tụ: Pk, tk, t2 tăng mạnh, P0 tăng nhẹ, SH giảm nhẹ, N tăng, ε giảm; quạt quá yếu thì rơ-le HP ngắt.
Trên hai dàn, vệt dòng chia theo vùng: hơi quá nhiệt (vệt ngắn, nhanh), đang ngưng tụ / đang sôi (chấm), lỏng quá lạnh (vệt dài, chậm);
tốc độ vệt tỷ lệ với vận tốc môi chất (lưu lượng × thể tích riêng).

Trạng thái xác lập: t0 tìm từ cân bằng lưu lượng máy nén = van tiết lưu; tk từ cân bằng nhiệt dàn ngưng. Lượng môi chất nạp cố định
(lỏng dồn về dàn bay hơi thì dàn ngưng mất vùng quá lạnh và ngược lại). Chế độ chuẩn (giả thiết giảng dạy): Q0 = 3,5 kW ở t0 = 7 °C,
tk = 48 °C, SH = 5 K, SC = 5 K; gió vào dàn lạnh 27 °C, dàn nóng 35 °C. Chuyển tiếp giữa các trạng thái làm mượt theo thời gian (≈ 1,4 s).

## Streamlit Community Cloud

| Ô | Giá trị |
|---|---|
| Repository | `trieucdnag/AGVC-HeThongLanh` |
| Branch | `main` |
| Main file path | `AGVC_MoPhongHeThongLanhCoBan/app.py` |
| App URL (gợi ý) | `agvc-mophonghethonglanhcoban` |
| Python version | 3.12 |

## Chạy trên máy
```bash
cd AGVC_MoPhongHeThongLanhCoBan
pip install -r requirements.txt
python -m streamlit run app.py --server.port 8530
```
Hoặc mở thẳng `mophong_hethonglanh_coban.html` bằng trình duyệt.

## Dựng lại trang
```bash
cd tools
python gen.py     # bảng tính chất môi chất (CoolProp) → data.json
python build.py   # template.html + model.js + data.json + logo → ../mophong_hethonglanh_coban.html
```
