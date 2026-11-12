# AGVC_LapRapHeThongLanh – Lắp ráp hệ thống lạnh

**Tác giả:** ThS. Lê Vĩnh Triều – Trưởng bộ môn Điện lạnh, Khoa Điện, Trường Cao đẳng nghề An Giang

![](../docs/images/lap_rap_he_thong_lanh.png)

Ứng dụng thực hành **lắp ráp sơ đồ hệ thống lạnh bằng kéo thả**. **Thiết bị và sơ đồ của từng hệ thống lấy theo ứng
dụng mô phỏng tương ứng trong bộ AGVC** (cùng thiết bị, cùng cách bố trí, cùng kiểu vẽ và màu ống). Chọn hệ thống trên
menu → toàn bộ **thiết bị chính và thiết bị phụ** của hệ thống có sẵn trên sơ đồ (bày xáo trộn). Sinh viên kéo sắp xếp,
xoay, lật cho phù hợp, nối các cửa bằng ống, bấm **Kiểm tra** để đối chiếu với nguyên lý, sửa lỗi rồi **Vận hành** để thấy
môi chất tuần hoàn: màu ống theo trạng thái môi chất, dải trắng chạy theo chiều dòng, máy nén – quạt – bơm quay,
**nguyên lý từng bước** tô sáng từng thiết bị. Chạy hoàn toàn trong trình duyệt, không cần Internet.

## Chạy trên máy

```bash
cd AGVC_LapRapHeThongLanh
python -m venv .venv
# Windows: .venv\Scripts\activate      macOS: source .venv/bin/activate
pip install -r requirements.txt
python -m streamlit run app.py --server.port 8525
```

Cũng có thể mở thẳng `lap_rap.html` bằng trình duyệt, không cần Python (dùng được trên máy tính bảng – cảm ứng).

## Streamlit Community Cloud

| Ô | Giá trị |
|---|---|
| Repository | `trieucdnag/AGVC-HeThongLanh` |
| Branch | `main` |
| Main file path | `AGVC_LapRapHeThongLanh/app.py` |
| App URL (gợi ý) | `agvc-lap-rap` |
| Python version | 3.12 |

## 12 hệ thống lạnh – thiết bị theo sơ đồ của ứng dụng gốc

| Hệ thống | Thiết bị chính | Thiết bị phụ | Chế độ | Ứng dụng gốc |
|---|---|---|---|---|
| Một cấp nén – R404A | Máy nén, dàn ngưng tụ, van tiết lưu nhiệt, dàn bay hơi | Bình chứa cao áp, phin lọc, mắt ga | – | AGVC_Motcap |
| Máy điều hòa Non-Inverter – R32 | Máy nén rôto liền bình tách lỏng, dàn ngưng, ống mao (xoắn), dàn bay hơi | Phin lọc, van 2 ngả, van 3 ngả | – | AGVC_MoPhongAC_Non_Inverter |
| Máy điều hòa Inverter – R32 | Máy nén biến tần liền bình tách lỏng, dàn ngưng, van EEV, dàn bay hơi | Phin lọc, van 2 ngả, van 3 ngả | – | AGVC_MoPhongAC_Inverter |
| Kho lạnh cụm 3 máy nén song song – R404A | 3 máy nén nửa kín, dàn ngưng, 2 TXV, 2 dàn lạnh | Ống góp đẩy – hút, bình tách dầu, bình chứa, phin lọc, mắt ga, 2 SV, EPR, van một chiều | Luân phiên máy dự phòng | AGVC_MoPhongKhoLanh |
| Kho lạnh có điều chỉnh năng suất (ET 422) – R404A | Máy nén, dàn ngưng tụ, 2 TXV, 2 dàn bay hơi | Tách dầu, KVR, NRD, bình chứa, phin lọc – sấy, kính xem lỏng, 2 lưu lượng kế, 2 hồi nhiệt, SV1 – SV4, NRV, NRV xả đá, KVP, KVL, KVC | – | AGVC_MoPhongET422 |
| Hai cấp nén – NH3 | Máy nén hạ áp, cao áp, dàn ngưng, van tiết lưu chính, dàn bay hơi, bình trung gian | Van tiết lưu phụ | – | AGVC_HaiCap |
| Ghép tầng R23 / R404A | 2 máy nén, thiết bị ngưng tụ – bay hơi, dàn ngưng tầng cao, dàn bay hơi tầng thấp, 2 van tiết lưu | Bình giãn nở | – | AGVC_GhepTang |
| Tủ lạnh mono 2 cửa – R600a | Máy nén, dàn ngưng đối lưu tự nhiên, ống mao (xoắn) hàn ống hút, dàn lạnh | Ống sưởi khung tủ, phin lọc, bình tích lỏng | – | AGVC_MoPhongTuLanhMono |
| Tủ lạnh Side-by-Side Inverter – R600a | Máy nén biến tần, dàn ngưng, van EEV 3 ngả, dàn lạnh F, dàn lạnh R | Khay nước xả, ống sưởi, phin lọc, hồi nhiệt lỏng – hơi, van một chiều | Lạnh ngăn đông / ngăn mát | AGVC_MoPhongTuLanhSBS |
| Máy đá viên – R404A | Máy nén nửa kín, dàn ngưng, TXV, khay làm đá, van gas nóng | Bình tách lỏng, bình chứa, phin lọc sấy, van điện từ đường lỏng, mắt ga | Làm đá / Ra đá | AGVC_MoPhongMayDaVien |
| Water Chiller giải nhiệt nước – R134a | Máy nén ly tâm, bình ngưng, EXV, bình bay hơi | Tháp giải nhiệt, CWP-1/2, CHWP-1/2, ống góp nước cấp – hồi, 3 FCU, AHU, van bypass, bình giãn nở | – | AGVC_MoPhongWaterChiller |
| Chiller hấp thụ LiBr – nước hai cấp | HTG, LTG, bình ngưng, bình bay hơi, bình hấp thụ, bơm dung dịch | HTHX, LTHX, ống chữ U, bơm môi chất, tháp giải nhiệt, bơm nước giải nhiệt, tòa nhà, bơm nước lạnh | – | AGVC_MoPhongHapThu |

Máy nén của hệ một cấp và kho ET 422 vẽ kiểu máy nén piston nửa kín như cụm 3 máy nén song song.

## Gas lạnh và thông số môi chất khi vận hành

Chọn gas ở ô **❄ Gas** trên thanh công cụ (lưu riêng cho từng hệ thống; gas đầu tiên là gas của ứng dụng gốc).
Nhiệt độ bay hơi t0, nhiệt độ ngưng tụ tk của hệ thống giữ nguyên – đổi gas thì áp suất, nhiệt độ đầu đẩy, độ khô sau tiết lưu thay đổi.

| Hệ thống | Gas lựa chọn |
|---|---|
| Một cấp nén | R404A, R507A, R134a, R22, R290 |
| Máy điều hòa Non-Inverter | R32, R410A, R22, R290 |
| Máy điều hòa Inverter | R32, R410A, R290 |
| Kho lạnh cụm 3 máy nén; máy đá viên | R404A, R507A, R22, R134a |
| Kho lạnh ET 422 | R404A, R507A, R134a, R22 |
| Hai cấp nén | R717 (NH3), R404A, R507A, R22 |
| Ghép tầng (tầng cao / tầng thấp) | R404A/R23, R507A/R23, R134a/R23, R290/R170 |
| Tủ lạnh mono | R600a, R134a, R290 |
| Tủ lạnh Side-by-Side | R600a, R134a |
| Water Chiller | R134a, R1234ze(E) |
| Chiller hấp thụ | Nước – LiBr (cố định) |

Khi **▶ Vận hành**:
- Trên các ống có **số thứ tự điểm trạng thái** (điểm 1 là hơi hút về máy nén, như đồ thị lgP-h); rà chuột lên số hoặc lên ống
  để xem nhanh trạng thái môi chất, áp suất, nhiệt độ.
- Bảng **Thông số môi chất khi vận hành** dưới sơ đồ: từng điểm – trạng thái (màu như ống), áp suất (bar dư; bar tuyệt đối
  khi chân không; kPa tuyệt đối với máy hấp thụ), nhiệt độ, nhiệt độ bão hòa, độ quá nhiệt / độ quá lạnh / độ khô x;
  đầu bảng là P0, t0, Pk, tk và tỉ số nén của từng cấp nén (theo chế độ đang chạy).
- Số liệu tính trước bằng **CoolProp** (`tools/gen.py`): độ quá nhiệt hơi hút 5 – 8 K, nén đoạn nhiệt hiệu suất 0,7,
  tiết lưu đẳng entanpi, độ quá lạnh 3 K sau dàn ngưng (10 – 12 K sau hồi nhiệt). Máy hấp thụ dùng số liệu tham khảo của
  chiller hấp thụ hai cấp.

Rà chuột lên **thiết bị** để xem chức năng thiết bị; lên **cửa nối** để xem tên cửa (cả khi chưa vận hành).

## Thao tác

| Thao tác | Cách làm |
|---|---|
| Thiết bị | Có sẵn trên sơ đồ khi chọn hệ thống. Danh sách bên phải: nhấp tên để tìm thiết bị; dấu ✓ là thiết bị đã nối đủ các cửa |
| Di chuyển | Kéo thân thiết bị (bắt lưới 10) |
| Xoay 90° / lật ngang | Chọn thiết bị → **⟳ Xoay** (phím **R**, hoặc nhấp đúp) / **⇋ Lật** (phím **F**) |
| Nối ống | Kéo từ cửa ○ của thiết bị này thả vào cửa ○ của thiết bị kia. Rà chuột lên cửa để xem tên cửa. Một cửa nối được nhiều ống (chia nhánh, gom dòng) |
| Chỉnh đường ống | Kéo đoạn giữa của ống |
| Xóa ống | Chọn ống rồi nhấn **Delete** / **🗑 Xóa ống**; nhấp đúp vào ống. **⟲ Lắp lại**: xóa hết ống, bày lại thiết bị như ban đầu |
| Hoàn tác | **↶ Hoàn tác** hoặc **Ctrl + Z** |
| Thu phóng | Nút ＋ － ⤢, **Ctrl + lăn chuột**; kéo nền để di chuyển khung nhìn |
| Kiểm tra | **✔ Kiểm tra**: báo ống nối sai (kèm cảnh báo **lắp ngược chiều**) và số mối nối còn thiếu. Ống sai nhấp nháy đỏ |
| Gợi ý | **💡 Gợi ý**: chỉ ra lỗi đầu tiên hoặc mối nối tiếp theo cần nối (hai cửa nhấp nháy cam) |
| Lắp mẫu | **📐 Lắp mẫu**: hiện sơ đồ đáp án (giống sơ đồ của ứng dụng gốc) |
| Vận hành | **▶ Vận hành** (chỉ khi lắp đúng). Đổi chế độ nếu hệ thống có nhiều chế độ; chỉnh tốc độ dòng |
| Gas lạnh | Ô **❄ Gas**: chọn môi chất; khi đang vận hành, bảng thông số và số liệu trên ống cập nhật ngay |
| Chức năng thiết bị | Rà chuột lên thiết bị (hoặc tên trong danh sách bên phải); nhấp chọn để xem thêm các cửa đã nối |
| Nguyên lý từng bước | Khi vận hành: **Bước tiếp ▶** tô sáng từng thiết bị và các ống nối, kèm giải thích quá trình |
| Chế độ kiểm tra | Ô **Chế độ kiểm tra**: ẩn Gợi ý và Lắp mẫu, chấm điểm 10 khi bấm Kiểm tra |

Bài lắp của từng hệ thống được lưu tự động trong trình duyệt; hệ thống đã lắp đúng có dấu ✔ trên menu.

Quy tắc chấm: mỗi mối nối so theo **cửa – cửa**, không phụ thuộc vị trí đặt thiết bị hay chiều kéo ống; thiết bị giống nhau
đổi chỗ cho nhau vẫn đúng (hai van tiết lưu, SV1 – SV2, hai bơm, ba FCU…).

## Màu trạng thái môi chất (như các ứng dụng AGVC)

| Màu | Trạng thái |
|---|---|
| Đỏ | Hơi cao áp (hơi quá nhiệt đầu đẩy) |
| Vàng | Lỏng cao áp, lỏng quá lạnh |
| Xanh dương | Hơi ẩm – đang sôi (sau tiết lưu) |
| Xanh lá | Hơi hạ áp (hơi hút) |
| Hồng – tím | Hơi trung áp (hai cấp nén) |
| Hồng nhạt | Gas nóng xả sang phía hạ áp (ra đá) |
| Nâu | Dầu hồi |
| Tím nhạt / tím đậm | Nước giải nhiệt cấp / hồi |
| Xanh đậm / xanh nhạt | Nước lạnh cấp / hồi |
| Vàng – cam – cam đậm | Dung dịch LiBr loãng / trung gian / đặc |
| Mờ, không có dải trắng | Có môi chất nhưng không lưu động (máy dự phòng, van đóng) |
| Xám | Nhánh không có dòng |

## Cấu trúc thư mục
| File | Nội dung |
|---|---|
| `app.py` | Ứng dụng Streamlit hiển thị `lap_rap.html` |
| `lap_rap.html` | Trang hoàn chỉnh (dựng bằng `tools/build.py`) |
| `tools/systems.js` | Đặc tả 12 hệ thống: thiết bị, mối nối đúng, trạng thái môi chất từng đoạn ống theo chế độ, nguyên lý từng bước, sơ đồ lắp mẫu |
| `tools/engine.js` | Hình thiết bị, kéo thả, nối ống, kiểm tra, vận hành |
| `tools/template.html` | Giao diện, kiểu trình bày |
| `tools/gen.py` | Tính áp suất các mức bằng CoolProp → `data.json` |

Sửa đặc tả hoặc thêm hệ thống mới: chỉnh `tools/systems.js`, thêm mức áp suất trong `tools/gen.py`, rồi chạy
`python gen.py` → `python build.py` trong thư mục `tools`.
