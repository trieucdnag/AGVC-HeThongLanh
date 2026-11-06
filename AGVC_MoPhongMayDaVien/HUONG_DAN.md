# AGVC_MoPhongMayDaVien – Mô phỏng hệ thống lạnh máy sản xuất nước đá viên

**Tác giả:** ThS. Lê Vĩnh Triều – Trưởng bộ môn Điện lạnh, Khoa Điện, Trường Cao đẳng nghề An Giang

Máy đá viên **R404A**, một cấp nén, dàn ngưng giải nhiệt gió, van tiết lưu nhiệt, dàn bay hơi dạng khay đá có nước tuần hoàn, năng suất thiết kế **1000 kg đá/ngày**.

## Nội dung
- Sơ đồ mô phỏng hoạt động: màu ống theo trạng thái môi chất, dòng chảy, máy nén và quạt quay, dàn ngưng – dàn bay hơi chia vùng theo Δh, lớp đá dày dần theo mẻ, đồng hồ áp cao/áp thấp, thẻ cảm biến, bảng chỉ số.
- Thiết bị trên sơ đồ: van điện từ gas nóng, van điện từ đường lỏng, phin lọc sấy, mắt ga, van tiết lưu nhiệt + bầu cảm biến, bình chứa cao áp, bình tách lỏng, rơ-le áp suất cao HP, thấp LP, điều khiển quạt FC; máng nước, bơm tuần hoàn, van điện từ cấp nước, van điện từ xả nước, đầu dò độ dày đá, kho chứa đá, cảm biến đầy kho.
- Tủ điện điều khiển tương tác: vôn kế, ampe kế máy nén (dòng tính từ N), bộ điều khiển nhiệt độ ống hút, đồng hồ thời gian mẻ và giờ chạy; 13 đèn báo (nguồn, điều khiển, máy nén, quạt, bơm, làm đá, đá đủ dày, ra đá, cấp/xả nước, đầy kho, sự cố áp suất, quá tải, dừng khẩn); aptomat tổng, công tắc nguồn điều khiển, nút ép ra đá, về làm đá, thử đèn, reset, giả lập đầy kho, nút dừng khẩn cấp có khóa. Máy dừng thì sơ đồ dừng theo. Kèm bảng thiết bị trong tủ (QF, rơ-le bảo vệ pha, K1+OL1, K2, K3, KA1…KA4, PLC, KT, chuỗi an toàn).
- Nguyên lý hoạt động: trình tự điều khiển một chu kỳ và bảng trạng thái 19 thiết bị ở chế độ làm đá / ra đá.
- Đồ thị lgP-h, bảng điểm nút (1', 1, 2s, 2, 2', 3', 3, 4, 4').
- Tải lạnh làm đá: q_đá = 470,2 kJ/kg → Q0 = 7,53 kW → V_lt = 25,03 m³/h.
- Công thức nhiệt lượng thế số (KaTeX), kiểm tra cân bằng Q0 + N = Qk.
- Biểu đồ cân bằng năng lượng, nhiệt lượng riêng, ảnh hưởng của t0 và tk.
- 4 chế độ: giữa mẻ (thiết kế), đầu mẻ, cuối mẻ làm đá và **chế độ ra đá** (xả gas nóng) – kèm chẩn đoán và nhận xét.
- Chế độ ra đá: van điện từ gas nóng mở, bơm nước và quạt dàn ngưng dừng, viên đá rơi; lgP-h chu trình gas nóng 1–2–5–1 so với chu trình làm đá; tính lưu lượng, nhiệt xả Q x = N, nhiệt làm tan mặt tiếp xúc và làm ấm khay, thời gian ra đá so với thời gian cho phép.

## Chạy
- Mở thẳng `may_da_vien.html` bằng trình duyệt (KaTeX đã nhúng sẵn; Plotly tải từ cdnjs, dự phòng jsDelivr), hoặc
- `pip install -r requirements.txt` rồi `streamlit run app.py` (cổng mặc định 8501; Plotly nhúng từ gói Python nên chạy được không cần Internet), hoặc
- Bộ cài Windows/macOS: gói `mo-phong-may-da-vien` (cổng 8512) trong quy trình "Đóng gói bộ cài AGVC" của kho AGVC-PhanMem.

## Tính lại số liệu
```bash
cd tools
pip install CoolProp numpy
python gen.py                       # tính 4 chế độ → data.json
npm pack katex@0.16.9 && tar xzf katex-0.16.9.tgz   # một lần, để nhúng font KaTeX
python build.py                     # ghép template.html + data.json → ../may_da_vien.html
```
Sửa chế độ làm đá trong `SC_LIST`, chế độ ra đá trong `XA` và các hằng `N_ME`, `PHI_TAN`, `M_KHAY`, `C_KHAY`, `TK1`, `TK2` của `gen.py`.

## Giả thiết
ηi = 0,70; τ = 0,85 (tỷ lệ thời gian làm đá); η = 0,85 (hệ số sử dụng lạnh); nước cấp 30 °C; đá ra −5 °C; λ gần đúng theo tỷ số nén; gió qua dàn ngưng 1,0 m³/s. Ra đá: ts dàn +5 °C, tk 32 °C, SH 3 K, 60 mẻ/ngày, đá tan 3 %, khay 30 kg ấm từ −20 °C lên +2 °C, bỏ qua tổn thất nhiệt ống. Ngưỡng chẩn đoán là giá trị điển hình dùng cho giảng dạy.
