# AGVC_MoPhongNapGasTuLanh – Mô phỏng hút chân không, thử xì, nạp gas tủ lạnh mono

**Tác giả:** ThS. Lê Vĩnh Triều – Trưởng bộ môn Điện lạnh, Khoa Điện, Trường Cao đẳng nghề An Giang

Lấy phần **mô phỏng hệ thống lạnh** của `AGVC_MoPhongTuLanhMono` (tủ 2 cửa ~ 250 lít, một dàn lạnh có quạt, máy nén piston tốc độ cố định, dàn ngưng đối lưu tự nhiên, ống sưởi chống đọng sương, phin lọc, ống mao hàn ống hút, bình tích lỏng; R600a 45 g / R134a 110 g), bỏ phần mạch điện, bổ sung **dụng cụ và thao tác bảo dưỡng – nạp gas**.

## Trạng thái ban đầu
Tủ vừa sửa xong: đã thay phin lọc, đã hàn sẵn ống nạp có **van nạp** vào ống nạp máy nén (phía hút), trong hệ thống là không khí ở áp suất khí quyển, chưa lắp đồng hồ.

## Dụng cụ trên sơ đồ
- **Bộ đồng hồ nạp gas**: đồng hồ thấp áp (xanh, kép: 30 inHg chân không … psig), cao áp (đỏ), van khóa xanh – đỏ, ống xanh – vàng – đỏ. Tủ lạnh ống mao không có cửa nạp phía cao áp nên **ống đỏ để treo**.
- **Đồng hồ chân không điện tử** (micron), **bơm chân không 2 cấp**, **bình nitơ + van giảm áp** (chỉnh 50 – 300 psig), **bình gas đặt trên cân điện tử** (hiển thị số gam đã nạp).
- Ống vàng tự chuyển sang dụng cụ của thao tác đang làm; nét chạy trên ống cho biết chiều dòng khí.
- **Màu ống theo nhiệt độ** (mặc định, thang −40 … 100 °C, dấu t0 – tk trên thang khi máy chạy) hoặc **theo áp suất** (psig: tím – chân không, xám – khí quyển, xanh – áp thấp, cam → đỏ – áp cao; hai dấu tam giác chỉ áp suất phía thấp áp và cao áp) – chọn ngay trên sơ đồ.
- **Bọt môi chất chạy trong ống** theo chiều dòng chảy, tốc độ theo lưu lượng, **màu bọt theo nhiệt độ**: **bọt nhỏ dày – lỏng**, **bọt lớn thưa – hơi**, **lẫn hai cỡ – hơi bão hòa ẩm** (đang ngưng trong dàn ngưng, đang sôi sau ống mao và trong dàn lạnh). Thiếu gas: lỏng ra dàn ngưng còn lẫn bọt lớn; thừa gas: hơi ẩm ra khỏi dàn lạnh về ống hút.
- **Không khí ẩm còn trong hệ thống** (chưa hút chân không, hút chưa đạt, xì): **hạt tròn trắng** lẫn trong môi chất – khi máy chạy dồn về phía cao áp (ống đẩy, dàn ngưng) làm áp suất ngưng tăng; nitơ khi thử xì cũng là hạt trắng. Hơi nước gặp chỗ dưới 0 °C (sau ống mao, dàn lạnh) **đóng băng** thành hạt xanh nhạt và **cục băng ẩm ở đầu ra ống mao (3a)**, lớn dần đến khi tắc.
- **Nhãn nhiệt độ – áp suất các điểm**: 2 (đầu đẩy máy nén), 2' (vào dàn ngưng), 3 (ra dàn ngưng – vào ống mao), 3a (ra ống mao – vào dàn lạnh), 1a (ra dàn lạnh), 1 (vào máy nén); viền nhãn theo màu nhiệt độ, áp suất psig (chân không: inHg), cập nhật cả khi máy dừng.
- **Ống mao vẽ cuộn xoắn từ điểm 3 đến điểm 3a.**
- **Nitơ / gas đi theo chiều đường ống**: khi nạp (máy dừng) khí vào ống nạp → vỏ máy nén → ống hút → dàn lạnh → ống mao → phin → dàn ngưng → ống đẩy (nét trắng: nitơ, nét vàng: gas); khi hút chân không, xả nitơ thì chạy ngược lại. Phía cao áp nhận khí chậm qua ống mao nên đổi màu sau phía thấp áp; khi dừng máy, hai phía cân bằng dần (khoảng vài phút). Ghi chú cạnh máy nén cho biết khí đang vào/ra và áp suất ước tính hai phía.
- Máy chạy: phía cao áp (ống đẩy, dàn ngưng, phin) màu cam đỏ, phía thấp áp (dàn lạnh, ống hút) màu theo áp suất hút – với R600a phía hút nằm trong vùng chân không nhẹ nên có màu tím nhạt.
- Trên tủ: màu ống theo trạng thái môi chất, dòng chảy theo lưu lượng, **tuyết bám dàn lạnh** (phần đang sôi), **tuyết bám ống hút** khi hồi ẩm (thừa gas), **bọt xà phòng** ở chỗ xì khi giữ áp nitơ, **vết bấm ống, đèn hàn, đầu ống hàn kín**.
- **Bảng đo**: áp suất hút (psig/inHg, psia, nhiệt độ bão hòa), độ chân không, ống vàng nối với, gas đã nạp, dòng máy nén (ampe kìm), nhiệt độ ống đẩy – ống hút, dàn lạnh – ngăn đông, tình trạng ống nạp.

## Sáu nút thao tác kỹ thuật
Bấm để thực hiện, bấm lần nữa để kết thúc thao tác; nút đổi màu theo trạng thái (đang làm / đạt ✓ / không đạt).

| Nút | Bấm lần 1 | Bấm lần 2 |
|---|---|---|
| ① Kết nối đồng hồ | Lắp ống xanh vào van nạp | Tháo ống xanh |
| ② Thử xì | Nối ống vàng vào van giảm áp nitơ, nạp đến áp suất đặt rồi **tự khóa van, giữ áp**, bôi bọt xà phòng | Đánh giá độ giảm áp, **xả nitơ** ra ngoài đến 0 psig |
| ③ Hút chân không | Nối ống vàng vào bơm, mở van thấp áp, chạy bơm | Khóa van, tắt bơm – **giữ chân không 10 phút** (tự đánh giá) |
| ④ Sạc gas | Nối ống vàng vào bình gas trên cân, đuổi khí ống, mở van – nạp dạng hơi vào ống hút | Khóa van bình gas |
| ⑤ Chạy test | Cắm điện: máy nén, quạt dàn lạnh chạy | Rút điện |
| ⑦ Xả gas | Khi nạp dư: nối ống vàng ra ngoài trời (R600a) hoặc vào bình thu hồi (R134a), mở hé van thấp áp – xả bớt gas dạng hơi (máy chạy mà áp suất hút dưới khí quyển thì gas không ra, phải dừng máy) | Khóa van, ngừng xả |
| ⑥ Hàn bấm ống | Tự thực hiện: bấm ống lần 1 – lần 2 – cắt ống, tháo đồng hồ – hàn kín đầu ống – thử bọt mối hàn | – |

Nút phụ **🔥 Hàn lại chỗ xì** hiện khi hệ thống có dấu hiệu xì (chỉ hàn được khi đã xả hết áp, không còn gas).

## Tình huống
- **Kín – khô**: hệ thống bình thường.
- **Xì mối hàn phin lọc** (xì nhỏ phía cao áp): giữ áp nitơ tụt chậm, sủi bọt ở đầu ra phin; giữ chân không tăng liên tục.
- **Xì dàn lạnh** (lỗ thủng do cạy đá, phía thấp áp): tụt nhanh hơn; hút chân không không xuống sâu được.
- **Hệ thống bị ẩm**: hút chân không đứng lâu ở khoảng 10 000 micron (nước đang sôi), phải hút lâu hơn mới đạt; nạp gas khi còn ẩm → **tắc ẩm ống mao theo chu kỳ** (áp suất hút tụt sâu vào chân không, dàn hết lạnh, vài phút sau thông lại).
- **Ngẫu nhiên (ẩn)**: chọn ngẫu nhiên một trong bốn tình huống, không hiện tên – sinh viên tự chẩn đoán qua đồng hồ.
- **Chế độ kiểm tra**: ẩn ô “Gợi ý bước tiếp theo”.

## Kết quả mô phỏng khi làm sai
- **Không hút chân không** (nạp gas vào hệ thống còn không khí): áp suất ngưng cao, dòng điện lớn, áp suất hút cao hơn bình thường, kém lạnh.
- **Thiếu gas**: áp suất hút thấp (sâu trong chân không), dòng nhỏ, chỉ đầu dàn lạnh bám tuyết, đầu đẩy nóng.
- **Thừa gas**: áp suất hút cao, dòng lớn, tuyết bám ra ống hút về tới máy nén.
- **Máy dừng khi nạp**: chỉ vào được khoảng một phần ba lượng nạp (áp suất cân bằng với bình) – phải chạy máy nén để nạp tiếp.
- **Chạy máy nén khi chưa có gas / còn nitơ**, **hút chân không khi còn nitơ hoặc còn gas**, **hàn khi còn áp suất – còn gas**, **thử kín quá áp**, **giữ áp chưa đủ 10 phút**, **bấm ống khi chưa chạy thử đủ 15 phút hoặc lượng gas sai**: ghi vào **Lỗi quy trình** trong khung Đánh giá.

## Đánh giá quy trình
Tự chấm từng bước: kết nối đồng hồ; thử kín 100 – 150 psig giữ ≥ 10 phút (giảm ≤ 1 psi); tìm và hàn chỗ xì; xả hết nitơ; hút ≤ 500 micron; giữ chân không 10 phút tăng ≤ 500 micron; nạp đúng khối lượng (± 5 %); chạy thử ≥ 15 phút; bấm ống khi máy chạy, hàn kín. Nhật ký thao tác ghi đủ thời điểm, lỗi tô đỏ.

## Thời gian
Thanh công cụ: **⏸ Tạm dừng / ▶ Chạy**, tốc độ ×1 – ×60 (mặc định ×10), **⏩ +1 phút**, **⏩ +5 phút**, đồng hồ thời gian thực hành, **↺ Làm lại**.

## Chạy
- Mở thẳng `nap_gas_tu_lanh.html` bằng trình duyệt (Plotly tải từ cdnjs, dự phòng jsDelivr), hoặc
- `pip install -r requirements.txt` rồi `streamlit run app.py` (Plotly nhúng từ gói Python nên chạy được không cần Internet).

## Tính lại số liệu
```bash
cd tools
pip install CoolProp numpy pillow
python gen.py      # bảng tính chất R600a, R134a → data.json (dùng chung mô hình với AGVC_MoPhongTuLanhMono)
python build.py    # ghép template.html + data.json → ../nap_gas_tu_lanh.html
```
Thông số mô hình ở hằng `P`, `XI` đầu phần script trong `template.html`.

## Giả thiết
- Phía cao áp cân bằng với phía thấp áp qua ống mao theo hằng số thời gian 90 s (chỉ dùng để thể hiện màu và chiều dòng; đồng hồ đo phía thấp áp).
- Thể tích trong hệ thống 1,6 L; ống nạp + đồng hồ 0,15 L; dàn ngưng 0,5 L (khí không ngưng dồn về dàn ngưng khi chạy, làm tăng áp suất ngưng).
- Áp suất tĩnh = tổng áp suất riêng phần không khí/nitơ + hơi nước + môi chất (bão hòa nếu còn lỏng, khí lý tưởng nếu toàn hơi).
- Bơm chân không qua van nạp và ống mao: tốc độ hút giảm mạnh khi chân không sâu; khí hòa tan trong dầu máy nén thoát ra từ từ; nước sôi ở khoảng 10 °C khi đang hút (hơi nước bay hơi làm lạnh); ẩm ngấm trong dầu bay ra từ từ.
- Lỗ xì: lưu lượng tỉ lệ chênh áp với khí quyển; khi trong hệ thống là chân không thì không khí ẩm lọt vào.
- Nạp gas dạng hơi: lưu lượng tỉ lệ căn bậc hai chênh áp giữa bình (bão hòa ở nhiệt độ phòng) và ống hút.
- Chu trình khi chạy thử: mô hình máy nén – ống mao – dàn lạnh – dàn ngưng của `AGVC_MoPhongTuLanhMono`; lượng gas ảnh hưởng lưu lượng qua ống mao, độ quá lạnh, diện tích dàn ngưng ngập lỏng.
- Phin lọc mới giữ được khoảng 0,2 g ẩm; ẩm vượt mức đóng băng ở đầu ra ống mao khi dàn lạnh dưới −2 °C.
- Giá trị là số liệu tham khảo cho giảng dạy: đúng xu hướng, định lượng gần đúng.
