# AGVC_MoPhongWL102 – Mô phỏng mô hình thí nghiệm thay đổi trạng thái chất khí (GUNT WL 102)

**Tác giả:** ThS. Lê Vĩnh Triều – Trưởng bộ môn Điện lạnh, Khoa Điện, Trường Cao đẳng nghề An Giang

![](../docs/images/sodo_mophong_wl102.png)

Mô phỏng theo thời gian mô hình thí nghiệm **thay đổi trạng thái chất khí GUNT WL 102**, khảo sát hai quá trình cơ bản
của nhiệt động học với không khí: **đẳng nhiệt** (định luật Boyle–Mariotte) ở bình 1 và **đẳng tích** (định luật
Gay-Lussac thứ hai) ở bình 2. Dùng để sinh viên làm quen thao tác, đọc số đo, tập lập bảng số liệu và xử lý kết quả trước
khi làm trên mô hình thật. Mô phỏng chạy ngay trong trình duyệt (tạm dừng, ×1, ×5, ×20, ×60).

## Chạy trên máy

```bash
cd AGVC_MoPhongWL102
python -m venv .venv
# Windows: .venv\Scripts\activate      macOS: source .venv/bin/activate
pip install -r requirements.txt
python -m streamlit run app.py --server.port 8522
```

Cũng có thể mở thẳng `wl102.html` bằng trình duyệt, không cần Python.

## Streamlit Community Cloud

| Ô | Giá trị |
|---|---|
| Repository | `trieucdnag/AGVC-HeThongLanh` |
| Branch | `main` |
| Main file path | `AGVC_MoPhongWL102/app.py` |
| App URL (gợi ý) | `agvc-wl102` |
| Python version | 3.12 |

## Nội dung sơ đồ
- **Bình 1 (đẳng nhiệt):** bình trong suốt chứa không khí giam kín phía trên, dầu thủy lực phía dưới; mức dầu đo bằng cảm
  biến chênh áp **ΔP** quy ra thể tích khí **V1** (thang 0 – 3 L); cảm biến áp suất **P1** (0 – 4 bar tuyệt đối), đầu dò
  nhiệt độ **T1**; van xả khí **V1** để đưa khí về áp suất khí quyển.
- **Bình chứa dầu, máy nén 90 W và van 5/2** (cầu 4 van a, b, c, d): vị trí **A · Nén** – máy nén hút khí quyển đẩy vào bình
  chứa, dầu bị ép sang bình 1 (đầu đẩy tối đa 2 bar dư); vị trí **B · Giãn nở** – máy nén làm bơm chân không hút khí bình
  chứa (tối thiểu 213 mbar), dầu chảy về. **Van tiết lưu dầu** quyết định tốc độ nén – giãn.
- **Bình 2 (đẳng tích):** thể tích khí 2,5 L không đổi, điện trở 300 W đổi màu theo nhiệt độ, đầu dò **T2**, cảm biến
  **P2** (0 – 2 bar tuyệt đối), van xả khí **V2**; **bộ điều khiển nhiệt độ PID** (PV, SV, % công suất), giới hạn 70 °C.
- **Hạt khí** chuyển động trong hai bình: mật độ theo lượng khí và thể tích, tốc độ theo √T, màu theo nhiệt độ.
- Bảng **kiểm chứng trực tiếp** p·V = const và p/T = const so với trạng thái 0.

Ký hiệu V1, V2, P1, P2, T1, T2, a – d là quy ước của ứng dụng; khi dạy trên máy thật cần đối chiếu với sơ đồ dán trên bảng máy.
Thông số bình, máy nén, điện trở lấy theo catalogue GUNT; các hệ số truyền nhiệt, lưu lượng dầu là giả định cho mô phỏng.

## Thao tác
| Nhóm | Thao tác |
|---|---|
| Nguồn | Công tắc chính (bấm trên sơ đồ hoặc nút ở bảng máy) |
| Bình 1 | Máy nén bật/tắt; van 5/2 A · Nén / B · Giãn nở; van tiết lưu dầu 0 – 100 %; van xả khí V1; lấy làm trạng thái 0; tự ghi mỗi 0,2 L |
| Bình 2 | Điện trở (bộ điều khiển) bật/tắt; nhiệt độ đặt SV 25 – 70 °C; van xả khí V2; lấy làm trạng thái 0; tự ghi mỗi 5 K |
| Phòng thí nghiệm | Nhiệt độ phòng 15 – 35 °C; áp suất khí quyển 0,950 – 1,050 bar |
| Bài thí nghiệm dựng sẵn | 1 · Nén đẳng nhiệt; 2 · Giãn nở đẳng nhiệt; 3 · Đun nóng đẳng tích; 4 · Làm nguội đẳng tích; Trạng thái ban đầu |

**Bảo vệ:** van an toàn bình chứa dầu xả ở 3,2 bar; phao chặn dầu khi bình 1 còn 0,3 L khí; cắt điện trở khi bình 2 vượt 72 °C.

## Bài thí nghiệm gợi ý
1. **Nén đẳng nhiệt:** V₀ = 3,0 L ở áp suất khí quyển, van 5/2 ở A, van tiết lưu 10 – 20 %, ghi điểm đo mỗi 0,2 L đến gần 3 bar.
   Lặp lại với van mở 100 %: nhiệt độ khí tăng, p·V lệch nhiều hơn, số mũ n > 1 (quá trình đa biến).
2. **Giãn nở xuống áp suất chân không:** mở V1, nén cho dầu dâng đến V ≈ 1,0 L, đóng V1; chuyển van 5/2 sang B, ghi điểm đo đến
   V ≈ 3 L (p ≈ 0,34 bar).
3. **Đun nóng đẳng tích:** bình 2 ở nhiệt độ phòng, đặt SV = 70 °C, ghi p theo t mỗi 5 K; hồi quy p = a + b·t, ngoại suy về p = 0
   để ước lượng độ không tuyệt đối.
4. **Làm nguội đẳng tích:** tắt điện trở, ghi tiếp khi khí nguội (tốc độ ×20 – ×60); so sánh với kết quả khi đun nóng.
5. **Ảnh hưởng của khối lượng khí:** mở van xả khí khi bình đang có áp suất (hoặc chân không) rồi đóng lại – trạng thái 0 mới,
   hằng số p·V hoặc p/T đổi theo khối lượng khí.

## Tính toán hiển thị (thế số theo số đo hiện tại)
- Khối lượng khí: m = p·V / (R·T), R = 287 J/(kg·K)
- Đẳng nhiệt: p₀·V₀ so với p·V; p = p₀·V₀/V; đoạn nhiệt p = p₀·(V₀/V)^1,4, T = T₀·(V₀/V)^0,4
- Số mũ đa biến n = ln(p/p₀) / ln(V₀/V); công nén đẳng nhiệt W = p₀·V₀·ln(V₀/V)
- Chênh áp đẩy dầu Δp = p_bình chứa − p − ρ·g·h
- Đẳng tích: p/T so với p₀/T₀; p = p₀·T/T₀; Δp/Δt = p₀/T₀
- Nhiệt khí nhận Q = m·c_v·(T − T₀), so với điện năng điện trở E = ∫P·dt

## Bảng ghi số liệu và đồ thị
- **Bình 1:** V, p, t, p·V, 1/V, sai lệch p·V; tích p·V trung bình, độ lệch chuẩn; hồi quy ln p – ln V cho số mũ n.
  Đồ thị **p – V** hoặc **p – 1/V** có đường đẳng nhiệt và đoạn nhiệt qua trạng thái 0, đường diễn biến.
- **Bình 2:** t, T, p, p/T, p lý thuyết, sai lệch; hồi quy p = a + b·t và độ không tuyệt đối t₀ = −a/b.
  Đồ thị **p – t** chế độ vùng đo hoặc ngoại suy về 0 K.
- Xuất CSV (dấu chấm phẩy, mã UTF-8) mở được bằng Excel.

## Cập nhật nội dung
Sửa `tools/template.html`, rồi chạy trong thư mục `tools`: `python build.py` (nhúng logo trường, ghi `wl102.html`).
