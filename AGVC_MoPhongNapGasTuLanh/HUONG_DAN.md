# AGVC_MoPhongNapGasTuLanh – Mô phỏng hút chân không, thử xì, nạp gas tủ lạnh mono

**Tác giả:** ThS. Lê Vĩnh Triều – Trưởng bộ môn Điện lạnh, Khoa Điện, Trường Cao đẳng nghề An Giang

Lấy phần **mô phỏng hệ thống lạnh** của `AGVC_MoPhongTuLanhMono` (tủ 2 cửa ~ 250 lít, máy nén piston tốc độ cố định, dàn ngưng đối lưu tự nhiên, ống sưởi chống đọng sương, phin lọc, ống mao hàn với ống hút, dàn lạnh có quạt; R600a 45 g / R134a 110 g), bỏ mạch điện, bổ sung **dụng cụ và thao tác thực tế khi bảo dưỡng – nạp gas**.

## Loại tủ – môi chất
Chọn **Tủ lạnh 2 cửa** (ngăn đông trên, ngăn mát dưới, dàn ngưng đối lưu tự nhiên) hoặc **Tủ mát** (1 ngăn cửa kính, kệ chai, dàn lạnh có quạt ở nóc tủ, dàn ngưng có quạt giải nhiệt); môi chất **R600a**, **R134a** hoặc **R290**. Máy nén (dung tích xi lanh), ống mao và lượng nạp định mức tính theo từng loại tủ (gen.py, CoolProp):

| Loại tủ | Điểm chọn máy nén – ống mao | R600a | R134a | R290 |
|---|---|---|---|---|
| Tủ lạnh 2 cửa ~ 250 L | t0 −25 °C, tk 42 °C, Q0 110 W | 45 g | 110 g | 40 g |
| Tủ mát ~ 300 L | t0 −10 °C, tk 45 °C, Q0 250 W | 65 g | 160 g | 55 g |

R600a, R290: dễ cháy (A3) – xả ra ngoài trời, nơi thoáng, xa lửa; R134a: không cháy, GWP 1430 – phải thu hồi.

## Trạng thái ban đầu
Tủ vừa sửa xong: đã thay phin lọc, đã hàn ống nạp có **van nạp** vào ống nạp máy nén (phía hút). Trong hệ thống là **không khí ẩm** ở áp suất khí quyển, cộng **lượng nước đọng chọn được** (mặc định 0,2 g, xem mục dưới) và ẩm ngấm trong dầu máy nén. Không chọn tình huống: sự cố phát sinh theo lượng không khí, hơi nước thực tế còn lại do thao tác.

## Máy hút chân không – nước đọng trong hệ thống
Nhóm điều khiển **Máy hút chân không – nước đọng trong hệ thống**:

| Tùy chọn | Giá trị |
|---|---|
| **Máy hút** (lưu lượng danh định – động cơ) | 1,5 CFM – 1/4 HP · 2,5 CFM – 1/4 HP (mặc định) · 3,5 CFM – 1/3 HP · 5 CFM – 1/2 HP · 6 CFM – 1/2 HP · 8 CFM – 3/4 HP · 10 CFM – 1 HP (1 CFM = 0,472 L/s = 1,699 m³/h) |
| **Số cấp** | 1 cấp – chân không tới hạn ≈ 150 micron; 2 cấp – ≈ 15 micron (mặc định) |
| **Đường hút** | Ống nạp 1/4" qua bộ đồng hồ + lõi van nạp (mặc định) · ống chân không 3/8" + dụng cụ tháo lõi van |
| **Nước đọng trong hệ thống** | 0 – 30 g (nhanh: khô · 0,2 · 1 · 2 · 5 · 10 · 20 g); đổi giá trị là làm lại từ đầu |

Đổi máy hút, số cấp, đường hút được ngay trong lúc mô phỏng (như thay máy). Dưới nhóm điều khiển là dòng **dự tính** cho máy đang chọn: nước sôi ở bao nhiêu °C, đồng hồ đứng quanh bao nhiêu micron, tốc độ hút ẩm (g/h), thời gian **hút hết nước** và thời gian **đạt 500 micron**.

**Mô hình (tính theo thời gian, cùng mô hình với phần mô phỏng):**
1. **Máy hút**: S_b = S₀·(1 − p_gh/p), S₀ = CFM × 0,472 L/s.
2. **Độ dẫn đường ống** (L/s, không khí 20 °C): C = 135·d⁴·p̄/L + 12,1·d³/L (d, L: cm; p̄: mbar) – dòng nhớt khi áp suất còn cao, dòng phân tử khi chân không sâu; hơi nước dẫn tốt hơn (×1,86 dòng nhớt, ×1,27 dòng phân tử). Lõi van: dòng nhớt nghẹt tới hạn C ≤ 20·A.
3. **Lưu lượng hiệu dụng**: 1/S_hd = 1/S_b + 1/C_ống nạp + 1/C_lõi van (+ 1/C_ống trong hệ thống: dàn lạnh → ống hút → máy nén, Ø 7 mm dài ≈ 8 m, với hơi nước từ chỗ nước đọng).
4. **Nước sôi trong chân không**: máy hút chỉ lấy được **hơi**; nước đọng bay hơi, nhiệt hóa hơi (≈ 2.500 J/g; băng thăng hoa ≈ 2.830 J/g) lấy từ môi trường qua vách ống (UA ≈ 0,5 W/K): ṁ·r = UA·(t_phòng − t_nước). Nước lạnh dần tới nhiệt độ cân bằng, **đồng hồ micron đứng ở áp suất hơi bão hòa** theo nhiệt độ nước (≈ 16.500 micron, nước ≈ 19 °C với máy mặc định ở 30 °C) cho tới khi nước hóa hơi hết rồi mới xuống sâu. Xuống tới 0 °C nước **đóng băng** (≤ 4.580 micron), băng thăng hoa rất chậm.
5. Tốc độ hút ẩm ṁ = S_hd·ρ_hơi; thời gian ≈ khối lượng nước / ṁ.

Kết quả dự tính ở 30 °C, máy 2 cấp (hút ngay từ đầu):

| Nước đọng | 2,5 CFM, ống 1/4" + lõi van | 10 CFM, ống 1/4" + lõi van | 2,5 CFM, ống 3/8" tháo lõi van |
|---|---|---|---|
| khô | đạt 500 micron ≈ 32 phút | ≈ 32 phút | ≈ 20 phút |
| 5 g | nước sôi ≈ 19 °C (16.500 micron); hết nước ≈ 37 phút, 500 micron ≈ 42 phút | ≈ 18,5 °C; 36 / 40 phút | ≈ 13 °C (11.100 micron); 24 / 25 phút |

**Bài học:** qua ống 1/4" có lõi van, lưu lượng hiệu dụng chỉ còn ≈ 0,1 L/s ở 15.000 micron (khoảng 10 % máy 2,5 CFM) – **máy hút lớn gần như không rút ngắn thời gian**; muốn hút nhanh phải dùng ống ngắn, đường kính lớn, tháo lõi van. Khi đã thông thoáng, nhiệt cấp cho nước bay hơi và ống trong hệ thống trở thành giới hạn.

Phần **Máy hút chân không và hút ẩm** (dưới sơ đồ) có **bảng dự tính** cho 7 cỡ máy hút (lưu lượng danh định, hiệu dụng tại van nạp ở 15.000 và 1.000 micron, nhiệt độ – áp suất sôi của nước, tốc độ hút ẩm, thời gian hút hết nước, thời gian đạt 500 micron), so sánh với đường hút còn lại, và **cơ sở tính toán** kèm bảng thể tích hơi của 1 g nước ở các nhiệt độ (0 °C: 207 L/g).

Trên sơ đồ: **vạch nước xanh** ở hàng ống dưới của dàn lạnh (dài theo lượng nước, chuyển xanh băng khi đóng băng) kèm khối lượng, nhiệt độ nước; thân máy hút ghi CFM, tên máy ghi 1 / 2 cấp; bảng đo có thêm **lưu lượng hiệu dụng tại van nạp** và **nước đọng trong hệ thống**. Thẻ số liệu: nước đọng còn lại, nhiệt độ nước, tốc độ hút ẩm, thời gian hút hết nước, áp suất sôi của nước, lưu lượng hiệu dụng. Đồ thị có thêm nhiệt độ nước và lượng nước còn lại.

**Khóa van khi còn nước**: áp suất tăng nhanh rồi **đứng ở áp suất hơi bão hòa** của nước theo nhiệt độ phòng (≈ 32.000 micron ở 30 °C) – nhật ký ghi “hệ thống còn nước, phải hút tiếp”; tăng vượt mức đó mãi là hệ thống hở.

## Thao tác thực tế
Trên sơ đồ, **vòng nét đứt nhấp nháy** đánh dấu đầu nối ống (van nạp, cổng giữa đồng hồ, máy hút, đầu ra van giảm áp nitơ, chai gas, van điện từ) – bấm để nối / tháo; **nhãn viền xanh** (⏻ BẬT/TẮT máy hút, VAN chai nitơ, VAN chai gas, MỞ TAY van điện từ) – bấm để vận hành. Bấm nút trên bảng điều khiển, hoặc bấm trực tiếp trên sơ đồ: núm van đồng hồ, máy nén, van nạp; **đầu nối** của máy hút, van giảm áp nitơ, chai gas và **cổng giữa bộ đồng hồ** để nối / tháo ống vàng; **thân máy hút, tay van chai** để chạy máy / mở van.

| Nhóm | Thao tác |
|---|---|
| Bộ đồng hồ nạp gas | Lắp / tháo **ống xanh** vào van nạp; **van thấp áp (xanh)** mở/khóa; **van cao áp (đỏ)** mở/khóa (ống đỏ để hở – mở là thông ra ngoài); **đầu ống vàng ↔ cổng giữa** nối / tháo |
| Ống vàng (ống giữa) | Hai đầu thao tác riêng: **đầu thiết bị** – bấm đầu nối máy hút, van giảm áp nitơ hoặc chai gas để nối, bấm lần nữa để tháo (đầu ống để hở); **đầu đồng hồ** – bấm cổng giữa bộ đồng hồ để tháo / nối. Chỉ nối ống, không tự chạy máy hay mở van |
| Thiết bị | **Máy hút chân không** bật / tắt; **van chai nitơ** mở / khóa (van giảm áp chỉnh 50 – 300 psig); **van chai gas** mở / khóa – chỉ mở được khi ống vàng đã nối vào chai |
| Cân điện tử – nạp gas | Đặt **khối lượng gas nạp** (mặc định theo định mức); **nạp tay**: trừ bì cân, mở – khóa van thấp áp theo số cân; **nạp tự động theo cân**: tuyến nạp là chai gas → **dây rời (nối sẵn)** → **van điện từ** (2 đầu rắc co) → ống vàng; nối ống vàng vào đầu ra van điện từ, bấm bắt đầu (cân cấp điện mở van điện từ), mở van chai gas và van thấp áp, cân **ngắt điện van điện từ khi tổng lượng đã nạp đủ khối lượng đặt** – van đóng, gas không qua; nút **Van điện từ (mở tay)** dùng để đuổi gió ống vàng. Chuyển qua lại giữa nạp tay và nạp tự động **giữ nguyên lượng gas đã nạp** (cân và nhãn “đã nạp … g” tính tiếp, nạp tự động chỉ nạp phần còn thiếu); đổi chế độ phải khóa van thấp áp, ống vàng được tháo ra để nối lại đúng tuyến (chai gas hoặc van điện từ) và đuổi gió lại |
| Tủ lạnh | **Máy nén** cắm điện / rút điện; **bấm ống – hàn kín** (bấm 2 lần, cắt, tháo đồng hồ, hàn kín đầu ống, thử bọt) |

## Đuổi gió ống vàng
Ống vàng mới nối vào chai nitơ / chai gas còn chứa không khí. Làm như thực tế:
1. Van thấp áp khóa; **tháo đầu ống vàng khỏi cổng giữa bộ đồng hồ**.
2. **Mở van chai** vài giây: nitơ / gas đẩy không khí ra ở đầu ống (hạt trắng phun ra, sau đó là gas / nitơ).
   Ở chế độ nạp tự động: mở van chai gas (gas qua dây rời, chờ ở van điện từ), bấm van điện từ **mở tay** vài giây, rồi đóng.
3. **Nối lại đầu ống vàng vào cổng giữa**, rồi mới mở van thấp áp.

Cách khác: ống xanh chưa lắp vào van nạp, mở van chai rồi **mở van thấp áp** vài giây – vì van xanh mở là thông ống vàng với ống xanh, khí từ chai đẩy không khí ra ở đầu ống xanh (đuổi gió cả ống vàng và ống xanh); khóa van thấp áp rồi lắp ống xanh vào van nạp.

Mở van thấp áp khi chưa đuổi gió → không khí trong ống bị đẩy vào hệ thống (lỗi quy trình). Để van chai mở lâu khi đầu ống chưa nối → lãng phí gas (R600a dễ cháy). Tháo đầu ống ở cổng giữa khi van thấp áp đang mở → hệ thống hở ra ngoài qua cổng giữa.

## Áp suất trong chai theo nhiệt độ môi trường
- **Chai nitơ**: khí, áp suất tỉ lệ nhiệt độ tuyệt đối (đầy 150 bar ở 15 °C, khoảng 158 bar ở 30 °C) – đồng hồ cao áp trên van giảm áp.
- **Chai gas**: còn lỏng nên là **áp suất bão hòa** của môi chất ở nhiệt độ môi trường (R600a khoảng 44 psig, R134a khoảng 98 psig ở 30 °C) – đồng hồ nhỏ cạnh chai. Gas chỉ vào hệ thống khi áp suất hệ thống thấp hơn áp suất chai.

## Dòng khí theo chênh lệch áp suất
Hạt khí trong ống xanh, ống vàng chạy **mỗi khi có khí đi qua** (không khí, nitơ, gas), **đúng chiều**: hút chân không – từ van nạp về bộ đồng hồ rồi theo ống vàng về máy hút; nạp nitơ, nạp gas – từ chai theo ống vàng về bộ đồng hồ rồi theo ống xanh vào van nạp; xả – từ hệ thống ra đầu ống hở.
Khi van thấp áp mở và ống xanh đã lắp, hệ thống thông với thiết bị nối ở ống vàng (và ra ngoài nếu van đỏ mở):
- **Máy hút đang chạy** (ống vàng nối máy hút và cổng giữa): **phía thấp áp (ống hút, dàn lạnh) hết khí trước**, khí phía dàn nóng (ống đẩy, dàn ngưng, ống sưởi) **đi qua ống mao về phía thấp áp từ từ** – chân không càng sâu, khí qua ống mao càng chậm – nên đồng hồ giảm chậm dần cho đến khi hết hẳn; khóa van giữ chân không mà phía dàn nóng còn khí thì khí tràn về làm đồng hồ micron tăng (hút vừa chạm 500 micron đã khóa thì độ tăng gần sát 500 micron); khí, hơi nước, gas bị hút ra (chỉ hút một phía qua ống mao nên lâu; nước đọng làm chân không đứng ở áp suất hơi bão hòa của nước, khoảng 10.000 – 20.000 micron, cho tới khi hóa hơi hết).
- **Bộ đồng hồ**: van xanh mở thông ống xanh với ống vàng, van đỏ mở thông ống đỏ với ống vàng. Ống xanh chưa lắp vào van nạp (hoặc ống đỏ để treo) thì đầu ống hở ra ngoài trời:
  - ống vàng nối chai nitơ / chai gas đang mở van → nitơ / gas **thoát ra ngoài ở đầu ống xanh** (ống đỏ);
  - ống vàng nối máy hút đang chạy → **không khí bên ngoài bị hút vào ống xanh** (ống đỏ) đến máy hút.
- **Máy hút tắt khi van thấp áp còn mở**: không khí, dầu bơm lọt ngược vào hệ thống (phải khóa van rồi mới tắt máy).
- **Chai nitơ mở**: nitơ vào đến áp suất van giảm áp.
- **Chai gas mở**: gas dạng hơi vào khi áp suất hệ thống thấp hơn chai; máy dừng chỉ vào được khoảng một phần ba lượng nạp, phải chạy máy nén để nạp tiếp.
- **Đầu ống vàng để hở, cổng giữa hở / van đỏ mở**: áp suất hệ thống **trên 0 psig** thì khí, gas thoát ra ngoài (gas ra qua van mở hé) – hạt chạy dọc ống xanh, ống vàng và **tỏa ra ở đầu ống hở**; **dưới 0 psig** thì **không khí ẩm bên ngoài bị hút vào** – hạt trắng viền đen **chụm vào đầu ống hở** rồi chạy vào hệ thống (ví dụ xả gas khi máy đang chạy với áp suất hút R600a trong chân không).
- Chuyển ống vàng khi van thấp áp đang mở: hệ thống hở ra ngoài trong lúc tháo ống.

## Sự cố phát sinh theo không khí và hơi nước còn lại
- **Không khí** (khí không ngưng): khi chạy dồn về dàn ngưng – áp suất ngưng, nhiệt độ đầu đẩy, dòng điện tăng, kém lạnh.
- **Hơi nước**: không khí lọt vào mang theo hơi nước theo **độ ẩm không khí** (chỉnh 40 – 100 %RH, mặc định 80 %RH). Phin lọc hút ẩm **dần dần** khi gas tuần hoàn (tối đa khoảng 0,2 g); hơi nước tự do chưa bị phin giữ đến đầu ra ống mao (dưới 0 °C) thì **đóng băng** → **nghẹt ẩm**: gas không lưu thông (hạt môi chất đứng yên), máy nén hút dồn gas về dàn ngưng nên **áp suất hút giảm dần** vào chân không, dàn lạnh ấm dần; nghẹt **khoảng 20 phút**, sau đó băng **tan – thông dần khoảng 5 phút**, rồi **1 – 2 phút sau nghẹt lại** (theo chu kỳ) cho đến khi phin hút hết ẩm. Ví dụ: máy đang chạy, áp suất hút âm, mở van cho không khí ẩm lọt vào khoảng nửa phút → vài phút sau nghẹt ẩm.
- Thiếu gas / thừa gas, chạy máy nén khi chưa có gas hoặc còn nitơ: biểu hiện trên đồng hồ, dòng điện, tuyết bám như thực tế.

## Hiển thị trên sơ đồ
- **Màu ống theo nhiệt độ** (thang −40 … 100 °C, dấu t0 – tk khi máy chạy).
- **Gas lạnh**: bọt màu theo nhiệt độ – bọt nhỏ dày là lỏng, bọt lớn thưa là hơi, lẫn hai cỡ là đang sôi / đang ngưng.
- **Không khí ẩm**: hạt **trắng viền đen**; **nitơ**: hạt **xám**; **băng ẩm**: hạt **xanh băng** và cục băng ở đầu ra ống mao (3a). Hạt chạy theo chiều khí đi trong ống khi nạp, hút, xả; phía cao áp nhận khí chậm qua ống mao.
- **Nhãn nhiệt độ – áp suất các điểm** 2 (đầu đẩy), 2' (vào dàn ngưng), 3 (ra dàn ngưng – vào ống mao), 3a (vào dàn lạnh), 1a (ra dàn lạnh), 1 (vào máy nén).
- **Ống mao** từ phin lọc (điểm 3) đến đầu vào dàn lạnh (điểm 3a) vẽ đi thẳng, cỡ ống bằng 1/4 ống hút.
- Bộ đồng hồ (thấp áp kép inHg – psig, cao áp), đồng hồ chân không micron, máy hút, chai nitơ có van giảm áp, chai gas trên cân điện tử; bảng đo, đèn trạng thái, gợi ý bước tiếp theo (ẩn được ở chế độ kiểm tra).

## Bấm ống – hàn kín
Trạng thái môi chất trong hệ thống lúc bấm ống **giữ nguyên** sau khi hàn kín: còn không khí thì áp suất ngưng vẫn cao, còn hơi nước thì vẫn nghẹt ẩm theo chu kỳ, sai lượng gas thì vẫn thiếu / thừa – trạng thái và gợi ý hiển thị đúng sự cố.

## Đánh giá quy trình (tự nhận biết từ thao tác)
Lắp đồng hồ; thử kín nitơ 100 – 150 psig, hệ thống kín giữ ≥ 10 phút (giảm ≤ 1 psi); xả hết nitơ; hút ≤ 500 micron; giữ chân không 10 phút tăng ≤ 500 micron; nạp đúng khối lượng (± 5 %); hệ thống sạch không khí, hơi nước; chạy thử ≥ 15 phút; bấm ống khi máy chạy. Thao tác sai được ghi vào **Lỗi quy trình**: mở van cho máy hút khi còn áp, mở van đỏ, chuyển ống vàng khi van mở, tắt máy hút khi van còn mở, chưa đuổi gió ống vàng, mở van chai lâu khi đuổi gió, nạp gas khi chưa hút đạt, để không khí ẩm lọt vào, nạp nitơ khi còn gas, thử kín quá áp / giữ áp chưa đủ, xả R134a ra môi trường, chạy máy nén khi chưa có gas / còn nitơ, bấm ống khi lượng gas sai hoặc chưa chạy thử đủ.

## Thời gian
**⏸ Tạm dừng / ▶ Chạy**, tốc độ ×1 – ×60 (mặc định ×10), **⏩ +1 phút**, **⏩ +5 phút**, **↺ Làm lại**.

## Chạy
- Mở thẳng `nap_gas_tu_lanh.html` bằng trình duyệt (Plotly tải từ cdnjs, dự phòng jsDelivr), hoặc
- `pip install -r requirements.txt` rồi `streamlit run app.py` (Plotly nhúng từ gói Python nên chạy được không cần Internet).

## Tính lại số liệu
```bash
cd tools
pip install CoolProp numpy pillow
python gen.py      # bảng tính chất R600a, R134a → data.json
python build.py    # ghép template.html + data.json → ../nap_gas_tu_lanh.html
```
Thông số mô hình ở hằng `P` đầu phần script trong `template.html`.

## Giả thiết
- Thể tích trong hệ thống 1,6 L; ống nạp + đồng hồ 0,15 L; dàn ngưng 0,5 L. Áp suất tĩnh = tổng áp suất riêng phần không khí / nitơ + hơi nước + môi chất (bão hòa nếu còn lỏng).
- Máy hút chân không: lưu lượng theo CFM và chân không tới hạn (1 / 2 cấp), nối tiếp độ dẫn ống nạp và lõi van (dòng nhớt – dòng phân tử); phía cao áp chỉ hút được qua ống mao; khí hòa tan trong dầu máy nén, ẩm ngấm trong dầu thoát ra từ từ.
- Nước đọng ở dàn lạnh – ống hút: cân bằng nhiệt hóa hơi với nhiệt từ môi trường (UA 0,5 W/K, nhiệt dung vách 10 J/K), đông đặc ở 0 °C, thăng hoa dưới 0 °C; hằng số mô hình ở `BOM_DS`, `BOM_CAP`, `DUONG`, `DAN`, `NUOC` trong `template.html`.
- Không khí ẩm lọt vào có khoảng 2,5 % mol hơi nước. Gas xả qua van mở hé tỉ lệ căn bậc hai chênh áp.
- Phía cao áp cân bằng với phía thấp áp qua ống mao theo hằng số thời gian 90 s khi máy dừng (thể hiện màu, dòng khí; đồng hồ đo phía thấp áp).
- Chu trình khi chạy thử: mô hình máy nén – ống mao – dàn lạnh – dàn ngưng của `AGVC_MoPhongTuLanhMono`; lượng gas ảnh hưởng lưu lượng qua ống mao, độ quá lạnh, dàn ngưng ngập lỏng; khí không ngưng làm tăng áp suất ngưng.
- Giá trị là số liệu tham khảo cho giảng dạy: đúng xu hướng, định lượng gần đúng.
