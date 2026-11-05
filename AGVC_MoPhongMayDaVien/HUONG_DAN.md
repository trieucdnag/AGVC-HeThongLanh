# AGVC_MoPhongMayDaVien – Mô phỏng hệ thống lạnh máy sản xuất nước đá viên

Máy đá viên **R404A**, một cấp nén, dàn ngưng giải nhiệt gió, van tiết lưu nhiệt, dàn bay hơi dạng khay đá có nước tuần hoàn, năng suất thiết kế **1000 kg đá/ngày**.

## Nội dung
- Sơ đồ mô phỏng hoạt động: màu ống theo trạng thái môi chất, dòng chảy, máy nén và quạt quay, dàn ngưng – dàn bay hơi chia vùng theo Δh, lớp đá dày dần theo mẻ, đồng hồ áp cao/áp thấp, thẻ cảm biến, bảng chỉ số, đường gas nóng tách đá (van điện từ).
- Đồ thị lgP-h, bảng điểm nút (1', 1, 2s, 2, 2', 3', 3, 4, 4').
- Tải lạnh làm đá: q_đá = 470,2 kJ/kg → Q0 = 7,53 kW → V_lt = 25,03 m³/h.
- Công thức nhiệt lượng thế số (KaTeX), kiểm tra cân bằng Q0 + N = Qk.
- Biểu đồ cân bằng năng lượng, nhiệt lượng riêng, ảnh hưởng của t0 và tk.
- 5 kịch bản: giữa mẻ (thiết kế), đầu mẻ, cuối mẻ, thiếu gas, dàn ngưng bẩn – kèm chẩn đoán và nhận xét.

## Chạy
- Mở thẳng `may_da_vien.html` bằng trình duyệt (cần Internet để tải Plotly, KaTeX từ cdnjs), hoặc
- `pip install -r requirements.txt` rồi `streamlit run app.py` (cổng mặc định 8501).

## Tính lại số liệu
```bash
cd tools
pip install CoolProp numpy
python gen.py                       # tính 5 kịch bản → data.json
npm pack katex@0.16.9 && tar xzf katex-0.16.9.tgz   # một lần, để nhúng font KaTeX
python build.py                     # ghép template.html + data.json → ../may_da_vien.html
```
Sửa kịch bản trong `SC_LIST` của `gen.py` (t0, tk, SH, SC, nhiệt độ gió, độ dày đá).

## Giả thiết
ηi = 0,70; τ = 0,85 (tỷ lệ thời gian làm đá); η = 0,85 (hệ số sử dụng lạnh); nước cấp 30 °C; đá ra −5 °C; λ gần đúng theo tỷ số nén; gió qua dàn ngưng 1,0 m³/s. Ngưỡng chẩn đoán là giá trị điển hình dùng cho giảng dạy.
