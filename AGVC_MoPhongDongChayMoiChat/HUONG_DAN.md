# AGVC_MoPhongDongChayMoiChat – Mô phỏng dòng chảy môi chất trong dàn bay hơi và dàn ngưng tụ

**Tác giả:** ThS. Lê Vĩnh Triều – Trưởng bộ môn Điện lạnh, Khoa Điện, Trường Cao đẳng nghề An Giang

![](../docs/images/mophong_dongchay_moichat.png)

Ứng dụng mô phỏng **cơ học lưu chất dòng hai pha lỏng – hơi** của môi chất lạnh chảy trong **một nhánh ống nằm ngang** của dàn
ống cánh làm lạnh / giải nhiệt không khí. Chọn **dàn bay hơi** hoặc **dàn ngưng tụ**; 10 môi chất: R22, R32, R134a, R410A,
R404A, R407C (có độ trượt nhiệt độ), R290, R600a, R1234yf, R717.

## Nội dung
- **Hoạt cảnh trong lòng ống** (các lượt ống nối bằng co chữ U, cánh tản nhiệt nền): lỏng một pha, phân tầng (S), phân tầng gợn sóng (SW),
  dòng nút (Sl), nút + phân tầng gợn sóng (Sl+SW), gián đoạn (I), hình khuyên (A), khô vách (D), sương mù (M), hơi một pha; bọt hơi sôi trong lớp lỏng,
  giọt lỏng bị cuốn theo lõi hơi, màng ngưng phía trên ống; lỏng và hơi chuyển động theo **vận tốc thực từng pha** (chậm lại ×10 … ×150).
- **Đầu dò** (bấm lên hoạt cảnh hoặc kéo thanh trượt): mặt cắt ngang ống (màng lỏng δ, góc khô θ, mức lỏng phân tầng), bảng p, t<sub>s</sub>, t, t<sub>w</sub>,
  x, ε, u<sub>L</sub>, u<sub>V</sub>, hệ số trượt S, Re, α, q, gradient áp suất; **tính toán thế số** từng bước.
- **Bản đồ chế độ dòng chảy G – x**: Wojtan – Ursenbacher – Thome (2005) khi sôi (G<sub>wavy</sub>, G<sub>strat</sub>, G<sub>dryout</sub>, G<sub>mist</sub>, x<sub>IA</sub>);
  El Hajal – Thome – Cavallini (2003) khi ngưng; đường đi của môi chất trên bản đồ.
- **6 đồ thị dọc ống**: x và ε; nhiệt độ môi chất – vách – không khí; áp suất (thấy rõ bậc tổn thất ở mỗi co U); α; vận tốc pha lỏng – hơi – đồng nhất; gradient ma sát – gia tốc.
- **Kết quả toàn dàn**: Q, ṁ, G, Δp (ma sát / gia tốc / co U), Δt<sub>s</sub> do tổn thất áp suất, SH hoặc SC đầu ra, chiều dài từng chế độ dòng chảy,
  so sánh 3 tương quan tổn thất ma sát (Müller-Steinhagen – Heck, Friedel, Lockhart – Martinelli), nhận xét – chẩn đoán thiết kế, quá trình trên đồ thị lgP-h.
- **Khảo sát thiết kế**: thay đổi số nhánh, đường kính ống (Ø7 – Ø9,52 – Ø12,7 – Ø15,88), chiều dài nhánh, năng suất định mức → Q, Δp, α trung bình.
- Dàn bay hơi có chế độ **van TXV giữ độ quá nhiệt** (tự tìm ṁ). Xuất CSV số liệu từng đoạn ống.

## Mô hình
Nhánh ống chia 200 đoạn, giải tuần tự từ đầu vào: tra tính chất (CoolProp) theo (p, h) → chế độ dòng chảy → lặp α – q với không khí
q = |t<sub>kk</sub> − t| / (1/α + 1/(α<sub>kk</sub>·β·η<sub>c</sub>)) → entanpi đoạn sau → áp suất đoạn sau (trừ ma sát, gia tốc, co chữ U).
Hệ số rỗng Rouhani – Axelsson (sôi) / El Hajal (ngưng); α: Wojtan – Ursenbacher – Thome (sôi), Thome – El Hajal – Cavallini (ngưng),
Gnielinski (một pha); f một pha: Churchill. Giả thiết: các nhánh giống nhau, chia đều lưu lượng; nhiệt độ không khí trung bình; η<sub>c</sub> = 0,8;
ống đồng trơn nhám 1,5 µm; ζ co U = 0,35 (Chisholm). Phần **Cơ sở lý thuyết** cuối trang trình bày đầy đủ công thức.

## Streamlit Community Cloud

| Ô | Giá trị |
|---|---|
| Repository | `trieucdnag/AGVC-HeThongLanh` |
| Branch | `main` |
| Main file path | `AGVC_MoPhongDongChayMoiChat/app.py` |
| App URL (gợi ý) | `agvc-mophongdongchaydan` |
| Python version | 3.12 |

## Chạy trên máy
```bash
cd AGVC_MoPhongDongChayMoiChat
pip install -r requirements.txt
python -m streamlit run app.py --server.port 8531
```
Hoặc mở thẳng `mophong_dongchay_moichat.html` bằng trình duyệt.

## Dựng lại trang
```bash
cd tools
python gen.py     # bảng tính chất môi chất (CoolProp) → data.json
python build.py   # template.html + model.js + data.json + logo → ../mophong_dongchay_moichat.html
```
