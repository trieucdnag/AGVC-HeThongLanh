# AGVC_MoPhongNapGasAC – Mô phỏng hút chân không, thử xì, nạp gas máy điều hòa mono

**Tác giả:** ThS. Lê Vĩnh Triều – Trưởng bộ môn Điện lạnh, Khoa Điện, Trường Cao đẳng nghề An Giang

Kế thừa cơ chế thao tác thực tế của `AGVC_MoPhongNapGasTuLanh` (bộ đồng hồ, ống xanh – vàng – đỏ, máy hút chân không, chai nitơ, chai gas trên cân, khí đi theo chênh lệch áp suất, không khí – hơi nước còn lại sinh sự cố) và mô hình máy điều hòa của `AGVC_MoPhongAC_Non_Inverter` (máy nén rôto tốc độ cố định 2880 v/ph, tiết lưu ống mao, quạt dàn nóng 1 tốc độ, quạt dàn lạnh, trễ bảo vệ 3 phút). Sơ đồ bố trí theo bản vẽ của tác giả.

## Sơ đồ hệ thống
- **Dàn lạnh (trái):** dàn bay hơi 6 hàng ống – môi chất vào hàng dưới (ống lỏng đi lên rồi vòng xuống), ra hàng trên; gió hồi vào từ trên, quạt lồng sóc (cánh quay từ dưới lên) thổi gió lạnh ra phía dưới; màn hình nhận remote.
- **Ống nối:** ống lỏng (1/4″, 24 000 BTU/h: 3/8″) và ống hơi (3/8″ – 1/2″ – 5/8″), chiều dài 3 – 15 m; 4 rắc co loe: 2 ở dàn lạnh, 2 nối vào van 2 ngả – van 3 ngả ở dàn nóng.
- **Van chặn ở dàn nóng:** **van 2 ngả** (ống lỏng) và **van 3 ngả** (ống hơi) có **cửa nạp** (van kim) – cửa nạp luôn thông với phía ống nối, dàn lạnh.
- **Dàn nóng (phải):** ống hơi → bình tách lỏng → máy nén rôto → ống đẩy → dàn ngưng (quạt hướng trục thổi từ phải sang trái) → phin lọc → **ống mao** (đặt ở dàn nóng) → van 2 ngả.
- Nhãn t – P các điểm 2 (đầu đẩy), 2' (vào dàn ngưng), 3 (ra dàn ngưng – vào ống mao), 3a (ra ống mao), 1a (ra dàn lạnh), 1 (vào máy nén); màu ống theo nhiệt độ; bọt gas lỏng/hơi, không khí ẩm (trắng viền đen), nitơ (xám), băng ẩm.

## Máy – môi chất
9 000 / 12 000 / 18 000 / 24 000 BTU/h; **R32** (A2L), **R410A** (A1, phải nạp lỏng), **R22** (A1, ODP 0,055). Dung tích xi lanh, hằng số ống mao tính bằng CoolProp tại điểm định mức t0 = 8 °C, tk = 47 °C, SH = 6 K, SC = 5 K (phòng 27 °C, ngoài trời 35 °C).

| Máy | R32 | R410A | R22 | Bổ sung (g/m ống > 5 m) |
|---|---|---|---|---|
| 9 000 BTU/h | 450 g | 700 g | 650 g | 15 / 20 / 20 |
| 12 000 BTU/h | 580 g | 900 g | 850 g | 15 / 20 / 20 |
| 18 000 BTU/h | 850 g | 1 250 g | 1 150 g | 20 / 25 / 30 |
| 24 000 BTU/h | 1 100 g | 1 600 g | 1 500 g | 20 / 25 / 30 |

Lượng nạp sẵn đủ cho ống 5 m (tham khảo – thực tế theo nhãn máy). Áp suất thử kín nitơ: R32, R410A 400 – 550 psig; R22 200 – 350 psig.

## Hai tình huống
| Tình huống | Trạng thái đầu | Quy trình |
|---|---|---|
| **Lắp đặt mới** | Dàn nóng chứa sẵn gas, hai van chặn khóa; ống nối, dàn lạnh chứa không khí ẩm | Lắp đồng hồ → thử kín nitơ (chỉ ống nối + dàn lạnh, kiểm tra 4 rắc co) → xả nitơ → hút chân không (nhanh, 10 – 20 phút) → giữ 10 phút → mở van 2 ngả rồi van 3 ngả → nạp bổ sung theo chiều dài ống → chạy thử → tháo đồng hồ |
| **Lắp đặt sau khi sửa chữa** | Đã sửa chữa xong: không còn gas, toàn hệ thống không khí ẩm, dầu máy nén ngấm ẩm, hai van mở | Thử kín toàn hệ thống (nitơ sang phía dàn ngưng qua ống mao – chờ ổn định) → xả → hút chân không lâu (30 – 45 phút, phía dàn ngưng qua ống mao) → nạp đủ định mức theo cân → chạy thử → tháo đồng hồ |

## 4 rắc co – thao tác và giả lập sự cố
Ống nối có **4 rắc co**: 2 ở dàn lạnh (ống hơi, ống lỏng) và 2 ở dàn nóng (ống hơi nối van 3 ngả, ống lỏng nối van 2 ngả). Mỗi rắc co thao tác được – bấm trực tiếp rắc co trên sơ đồ để mở menu:
- **Mở** (tháo): đầu ống hở ra ngoài – còn áp suất thì khí phụt ra, đang chân không thì không khí ẩm tràn vào (ghi lỗi nếu mở khi còn áp / đang chân không); phải thử kín, hút chân không lại;
- **Siết hở**: siết chưa đủ lực / đầu loe chưa đạt – mối nối xì (giả lập sự cố);
- **Siết kín**: loe lại (nếu đã mở), siết đúng lực – kín.

Sơ đồ hiện đai ốc dịch ra, khe hở màu cam (siết hở) / đỏ (mở) (không ghi chữ trạng thái; trạng thái chỉ hiện trong menu khi bấm vào rắc co). Ở rắc co **mở**, khí luôn đi theo chênh lệch áp suất: trong ống cao hơn khí quyển thì **gas** (bọt màu theo nhiệt độ), **nitơ** (hạt xám) hoặc **không khí** (hạt trắng viền đen) đang có trong ống xì ra; trong ống chân không thì **không khí ẩm bị hút vào** – kèm nhãn «gas R32 xì ra», «nitơ xì ra», «không khí hút vào». Rắc co **siết hở** hoặc đầu loe không đạt **không hiện** dòng khí – chỉ thấy khi bôi **Xà phòng**: áp suất trong ống cao hơn khí quyển thì sủi bọt và gas / nitơ xì ra; thấp hơn thì nước xà phòng bị hút vào.

**Thử xì bằng xà phòng:** bấm rắc co trên sơ đồ → menu **Mở / Siết hở / Siết kín / Xà phòng**; trạng thái hiện tại của rắc co được tô đậm trong menu; chọn **Xà phòng** để bôi bọt rắc co đó:
- trong ống **cao hơn khí quyển** (nitơ / gas): rắc co xì → **sủi bọt** (nhiều khi siết hở, ít khi đầu loe không đạt); rắc co kín → bọt đứng yên;
- trong ống **chân không**: rắc co xì → **nước xà phòng bị hút vào** hệ thống (giọt xanh chạy vào rắc co), hệ thống nhiễm ẩm, ghi lỗi quy trình – phải thử bọt khi có áp suất dương;
- áp suất bằng khí quyển: bọt không chỉ ra được chỗ xì.

**Sự cố kết nối rắc co (ngẫu nhiên):** bật nút **Sự cố ngẫu nhiên** (hoặc **🎲 Tạo trường hợp khác**) – máy chọn ngẫu nhiên 0 – 3 rắc co lỗi trong 4 rắc co, mỗi rắc co lỗi là một trong ba kiểu:
- **mở** – đầu ống hở ra ngoài (thấy được);
- **siết hở** – đai ốc siết chưa chặt (thấy được): xì mạnh, bọt nhiều;
- **không kín** – đầu loe chưa đạt, được giấu (nhìn bên ngoài như đang kín): xì ít, bọt ít.

Ở rắc co mở luôn thấy dòng khí theo chênh lệch áp suất (cao hơn khí quyển thì gas, nitơ xì ra; thấp hơn thì không khí bị hút vào); rắc co siết hở, không kín chỉ phát hiện khi bôi xà phòng.

Tắt nút (mặc định): 4 rắc co ban đầu ở trạng thái **mở** (chưa lắp ống) – học sinh phải bấm từng rắc co → **Siết kín** trước khi thử kín; bật lại hoặc bấm ↺ Làm lại khi đang bật sẽ ra trường hợp mới. Biểu hiện: giữ áp nitơ kim tụt (nhiều chỗ xì tụt nhanh hơn), giữ chân không tăng liên tục, máy thiếu gas dần. Tìm bằng **Xà phòng** tại từng rắc co (chỉ thấy bọt khi trong ống có áp suất dương – bọt hiện đúng ở rắc co xì; khi chân không nước xà phòng bị hút vào); xử lý: xả hết nitơ, **Mở** rắc co, loe lại, **Siết kín**, rồi thử kín, hút chân không lại.

## Thao tác
Như app nạp gas tủ lạnh (bấm nút trên bảng hoặc trực tiếp trên sơ đồ), thêm:
- **Van 2 ngả, van 3 ngả:** bấm thân van trên sơ đồ hoặc nút – mở / khóa bằng lục giác. Khóa cả hai van: dàn nóng cách ly, đồng hồ chỉ áp suất ống nối + dàn lạnh. Mở van đầu tiên: gas từ dàn nóng tràn vào ống nối, dàn lạnh.
- **Remote** (bấm màn hình dàn lạnh hoặc nút): COOL 16 °C, quạt cao; bo mạch trễ bảo vệ 3 phút khi khởi động lại.
- **Chai gas – nạp hơi / nạp lỏng** (nút trên bảng hoặc nhãn ⇅ HƠI / LỎNG trên chai) cho cả R32, R410A, R22 – khi chọn môi chất mặc định **nạp hơi** (chai dựng đứng); nạp lỏng thì chai lật ngược (tay van xuống dưới, tựa trên cân), nạp nhanh gấp ~3 lần, khi máy chạy phải mở hé van; R410A bắt buộc nạp lỏng (nạp hơi bị ghi lỗi). Chai gas, chai nitơ: tay van ở đầu chai, rắc co đầu ra thẳng sang trái (chai nitơ qua van giảm áp có 2 đồng hồ) – tách xa tay van để không bấm nhầm.
- **Ống xanh lắp vào cửa nạp khi máy có gas:** gas tràn vào ống, ép không khí về bộ đồng hồ – phải đuổi gió (mở hé van thấp áp cho gas đẩy ra ở đầu ống vàng) trước khi nạp.
- **Hoàn tất – tháo đồng hồ:** khóa van thấp áp → tháo nhanh ống xanh (mất gas trong ống, nên tháo khi máy chạy) → lắp nắp cửa nạp, nắp van → thử bọt 4 rắc co. Sau khi tháo đồng hồ mô phỏng vẫn tiếp tục: đèn trạng thái hiện trực tiếp lượng gas còn lại, áp suất hút / đẩy, dòng điện, SH, SC, nhiệt độ phòng (máy chạy) hoặc áp suất cân bằng (máy dừng); rắc co còn xì thì gas hao dần, máy chuyển sang thiếu gas.
- **Dòng điện máy nén:** ô hiển thị số ngay dưới tem môi chất trên thân máy nén (ampe kìm dây nguồn) – xanh lá: bình thường; vàng: < 85 % định mức; đỏ: > 110 % định mức.
- **Áp suất trong chai** theo nhiệt độ môi trường (như app nạp gas tủ lạnh): chai nitơ (đầy 150 bar ở 15 °C, tỉ lệ nhiệt độ tuyệt đối) và chai gas (áp suất bão hòa của môi chất ở nhiệt độ môi trường) – ghi psig và bar ở … °C cạnh chai; dưới cân hiện tốc độ gas vào (g/phút).
- **Khóa van 2 ngả khi đang nạp, máy chạy:** máy nén hút gas phía ống nối, dàn lạnh nên áp suất hút giảm (≈ 96 → 44 psig sau 1 phút, R32 12.000 BTU/h), chênh áp chai – hệ thống lớn hơn nên gas vào nhanh hơn (≈ 32 → 40 g/phút); nạp xong phải mở lại van 2 ngả.
- **Bảo vệ quá tải máy nén (OLP):** dòng > 110 % định mức kéo dài 60 s (dư gas nhiều, lọt không khí nhiều) thì rơ-le bảo vệ ngắt máy nén, quạt dàn lạnh vẫn chạy; ô dòng điện hiện «OLP … s»; sau 5 phút rơ-le nguội, tự reset, máy nén chạy lại – còn dư gas thì ngắt lại theo chu kỳ.
- **Đóng tuyết:** khi nhiệt độ bay hơi t0 < 0 °C (thiếu gas…), tuyết bám dần từ đầu ra ống mao, ống lỏng qua van 2 ngả tới đầu dàn lạnh (nhãn «❄ Đóng tuyết (t0 < 0 °C)» ở ống sau tiết lưu và ở dàn lạnh); máy dừng hoặc t0 > 0 °C thì tuyết tan dần.
- **Áp suất khi dừng máy / nhốt gas:** dừng máy, áp suất hai phía cân bằng dần về áp suất bão hòa ở nhiệt độ chỗ lạnh nhất (dàn lạnh trong phòng); nhốt gas về dàn nóng (khóa van 2 ngả khi máy chạy, áp suất cửa nạp về ≈ 0 psig thì khóa van 3 ngả, tắt máy): dàn nóng giữ áp suất bão hòa theo nhiệt độ ngoài trời (còn lỏng ở cả thiếu gas 60 % và dư gas 140 %), đồng hồ ở cửa nạp chỉ áp suất ống nối + dàn lạnh.
- **Biểu hiện khi hệ thống không đạt** (tương tự app AGVC_MoPhongAC_Non_Inverter, R32 12.000 BTU/h, tham khảo):

| Tình trạng | Áp suất hút | Áp suất đẩy | Dòng điện | SH | SC | Ghi chú |
|---|---|---|---|---|---|---|
| Thiếu gas | thấp | thấp | thấp | cao | ≈ 0 | ống đẩy nóng, gió ra kém lạnh |
| Dư gas | cao | cao | cao | ≈ 0 | cao | dàn ngưng ngập lỏng, có thể hút ẩm (lỏng về máy nén) |
| Lọt không khí | tăng nhẹ | **cao** | **cao** | giảm | giảm | khí không ngưng chiếm dàn ngưng, nhiệt độ đầu đẩy cao |
| Lọt nước (ẩm) | thấp dần | giảm nhẹ | giảm nhẹ | cao | cao | phin lọc giữ tối đa ~0,6 g; ẩm dư gây nghẹt một phần ống mao, khi t0 < 0 °C đóng băng – nghẹt hẳn (áp hút về chân không, dòng ~1,3 A), băng tan rồi nghẹt lại theo chu kỳ |

- **Mũi tên gió động** (chạy theo chiều gió khi quạt chạy), **màu theo nhiệt độ**: thấp – xanh dương, xanh ngọc; cao – vàng, cam, đỏ.
- **Nhiệt độ gió:** dàn lạnh – nhiệt độ phòng ghi ở mũi tên gió hồi, nhiệt độ gió ra ở mũi tên dưới dàn lạnh; dàn nóng – gió vào bằng nhiệt độ môi trường (ngoài trời) ở mũi tên bên phải, gió ra (= gió vào + nhiệt thải dàn ngưng / lưu lượng gió) ở mũi tên bên trái.
- **Hoạt cảnh quạt:** lồng sóc dàn lạnh – cánh ở mặt trước quay từ dưới lên; quạt dàn nóng hút gió từ phải sang trái, cánh quay trên hình elip (nhìn xiên), theo chiều kim đồng hồ.

## Đánh giá quy trình
Mỗi tình huống có bảng tiêu chí riêng (thử kín, kiểm tra 4 rắc co, xả nitơ, ≤ 500 micron, giữ chân không, thứ tự mở van, lượng gas ± 5 %, sạch không khí – hơi nước, chạy thử ≥ 15 phút, tháo đồng hồ khi máy chạy) và danh sách **Lỗi quy trình** tự ghi nhận từ thao tác (mở van chặn khi chưa hút chân không, chạy máy khi van 3 ngả khóa, nạp R410A dạng hơi, chưa đuổi gió ống xanh / ống vàng, xả gas ra môi trường, tháo rắc co khi còn áp…). **Chế độ kiểm tra** ẩn gợi ý.

## Chạy
- Mở thẳng `nap_gas_dieu_hoa.html` bằng trình duyệt, hoặc
- `pip install -r requirements.txt` rồi `streamlit run app.py` (Plotly nhúng từ gói Python, chạy được không cần Internet).

## Tính lại số liệu
```bash
cd tools
pip install CoolProp numpy pillow
python gen.py      # bảng tính chất R32, R410A, R22, thông số máy → data.json
python build.py    # ghép template.html + data.json → ../nap_gas_dieu_hoa.html
```
Thông số mô hình ở hằng `P` (phần script trong `template.html`); thể tích, lưu lượng gió, UA dàn lạnh (hiệu chỉnh SH 6 K ở điểm định mức) tính trong `tinhMay()`.

## Giả thiết
- Thể tích (máy 12 000 BTU/h): dàn lạnh 0,55 L; ống nối theo chiều dài và cỡ ống; dàn ngưng + vỏ máy nén (phía cao áp) 2,1 L; bình tách lỏng 0,4 L; tỉ lệ theo công suất. Ống nạp + đồng hồ 0,15 L.
- Máy hút chân không qua cửa nạp van 3 ngả; phía dàn ngưng nhận / trả khí qua ống mao (chậm dần khi chân không sâu).
- Chu trình khi chạy (cùng cách tính với `AGVC_MoPhongAC_Non_Inverter`): cân bằng lưu lượng máy nén – ống mao; dàn lạnh ε-NTU với phần diện tích quá nhiệt; phân bố gas – dàn lạnh càng khô càng ít gas, phần còn lại quyết định độ quá lạnh ở dàn ngưng hoặc lẫn hơi ở đầu vào ống mao; khí không ngưng làm tăng áp suất ngưng.
- Lượng gas so với định mức (máy 12 000 BTU/h R32, phòng 27 °C, ngoài trời 35 °C):

| Gas | t0 | tk | SH | SC | P hút | P ngưng | Dòng | Q0 | t đẩy |
|---|---|---|---|---|---|---|---|---|---|
| 60 % | 1,5 °C | 44,4 °C | 18,6 K | lẫn hơi | 109 psig | 384 psig | 5,1 A | 2,6 kW | 109 °C |
| 80 % | 6,2 °C | 46,0 °C | 10,8 K | 0,8 K | 128 psig | 401 psig | 5,4 A | 3,2 kW | 97 °C |
| 100 % | 8,0 °C | 47,0 °C | 6,0 K | 5,0 K | 137 psig | 410 psig | 5,5 A | 3,5 kW | 90 °C |
| 115 % | 9,2 °C | 48,7 °C | 0,9 K | 7,7 K | 142 psig | 427 psig | 5,7 A | 3,7 kW | 86 °C |
| 140 % | 10,8 °C | 49,2 °C | 0 (hồi lỏng) | 11,0 K | 150 psig | 432 psig | 6,6 A | 3,4 kW | 60 °C |
- Phòng: diện tích theo công suất (12 – 32 m²), tải nhiệt qua kết cấu và tải trong.
- Giá trị là số liệu tham khảo cho giảng dạy: đúng xu hướng, định lượng gần đúng.
