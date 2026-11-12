# AGVC_LapRapHeThongLanh – Lắp ráp hệ thống lạnh

**Tác giả:** ThS. Lê Vĩnh Triều – Trưởng bộ môn Điện lạnh, Khoa Điện, Trường Cao đẳng nghề An Giang

![](../docs/images/lap_rap_he_thong_lanh.png)

Ứng dụng thực hành **lắp ráp sơ đồ hệ thống lạnh bằng kéo thả**. Chọn hệ thống trên menu → bảng bên phải hiện các
**thiết bị chính, thiết bị phụ và đồng hồ áp suất** của hệ thống đó. Sinh viên kéo thiết bị vào sơ đồ, xoay cho phù hợp,
nối các cửa bằng ống đồng, nối đồng hồ bằng ống mềm vào điểm đo, bấm **Kiểm tra** để đối chiếu với nguyên lý, sửa lỗi
rồi **Vận hành** để thấy môi chất tuần hoàn: màu ống theo trạng thái môi chất, chấm trắng chạy theo chiều dòng, đồng hồ
chỉ áp suất (bar dư, psi) và nhiệt độ bão hòa, thiết bị quay – quạt chạy, **nguyên lý từng bước** tô sáng từng thiết bị.
Chạy hoàn toàn trong trình duyệt, không cần Internet.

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

## 14 hệ thống lạnh (tổng hợp từ bộ AGVC)

| Nhóm | Hệ thống | Thiết bị chính | Thiết bị phụ | Đồng hồ | Chế độ | Nguồn trong bộ AGVC |
|---|---|---|---|---|---|---|
| Cơ bản | Một cấp nén, TXV – R404A | 4 | 5 | LP, HP | – | AGVC_Motcap, AGVC_MoPhongET411C |
| Điều hòa | Máy điều hòa 1 chiều Non-Inverter, ống mao – R32 | 4 | 4 | Đồng hồ nạp gas (van 3 ngả) | – | AGVC_MoPhongAC_Non_Inverter, AGVC_MoPhongNapGasAC |
| Điều hòa | Máy điều hòa 2 chiều Inverter, van 4 ngả, EEV – R32 | 4 | 4 | Đồng hồ đa năng (van 3 ngả) | Làm lạnh / Sưởi | AGVC_MoPhongAC_Inverter |
| Kho lạnh | Kho đông – kho mát một máy nén, EPR, van một chiều | 6 | 8 | HP, LP, LP dàn mát | – | AGVC_KhoLanh, AGVC_MoPhongKhoLanh |
| Kho lạnh | Cụm 3 máy nén song song, ống góp, tách dầu | 6 | 8 | HP, LP | Luân phiên máy dự phòng | AGVC_MoPhongKhoLanh |
| Kho lạnh | Kho lạnh có điều chỉnh năng suất: KVP, KVC, KVL, KVR, hồi nhiệt | 6 | 11 | HP, LP, LP buồng lạnh | – | AGVC_MoPhongET422, AGVC_DieuKhienSuCoKhoLanh, AGVC_MoPhongMoHinhKhoLanh |
| Công nghiệp | Hai cấp nén, bình trung gian ống xoắn – NH3 | 6 | 4 | LP, MP, HP | – | AGVC_HaiCap |
| Công nghiệp | Ghép tầng R404A / R23, bình giãn nở | 7 | 4 | 2 × (LP, HP) | – | AGVC_GhepTang |
| Tủ lạnh – máy đá | Tủ lạnh mono 2 cửa, ống mao hàn ống hút | 4 | 3 | LP (ống nạp) | – | AGVC_MoPhongTuLanhMono, AGVC_MoPhongNapGasTuLanh |
| Tủ lạnh – máy đá | Tủ lạnh Side-by-Side Inverter, EEV 3 ngả, 2 dàn | 5 | 4 | LP, HP (psig) | Lạnh ngăn đông / ngăn mát | AGVC_MoPhongTuLanhSBS, AGVC_MoPhongTuLanhInverter |
| Tủ lạnh – máy đá | Máy đá viên, van gas nóng ra đá | 5 | 5 | LP, HP | Làm đá / Ra đá | AGVC_MoPhongMayDaVien |
| Trung tâm | Water Chiller giải nhiệt nước, máy nén ly tâm, tháp, AHU, FCU | 4 | 5 | HP, LP, 2 đồng hồ nước | – | AGVC_MoPhongWaterChiller |
| Trung tâm | VRV bơm nhiệt 2 ống, REFNET, 2 dàn lạnh có EEV | 7 | 7 | LP, HP | Làm lạnh / Sưởi | AGVC_MoPhongVRV |
| Trung tâm | Máy lạnh hấp thụ LiBr – nước (sơ đồ một cấp) | 5 | 3 | 2 chân không kế (kPa) | – | AGVC_MoPhongHapThu |

Áp suất các mức (cao áp, hạ áp, trung gian, từng tầng, từng chế độ) tính bằng **CoolProp** trong `tools/gen.py`.
Khi máy dừng, đồng hồ chỉ **áp suất cân bằng** của môi chất ở nhiệt độ phòng (30 °C; R23 lấy 20 °C).

## Thao tác

| Thao tác | Cách làm |
|---|---|
| Đặt thiết bị | Kéo từ bảng thiết bị vào sơ đồ (hoặc nhấp vào thiết bị trong bảng). Thiết bị đã đặt có dấu ✓ |
| Di chuyển | Kéo thân thiết bị (bắt lưới 10) |
| Xoay 90° | Chọn thiết bị → nút **⟳ Xoay** hoặc phím **R** hoặc nhấp đúp vào thiết bị |
| Nối ống | Kéo từ cửa ○ của thiết bị này thả vào cửa ○ của thiết bị kia. Rê chuột lên cửa để xem tên cửa (cửa vào, cửa ra, cửa hút, cửa đẩy…). Một cửa nối được nhiều ống (chia nhánh, gom dòng) |
| Lắp đồng hồ | Kéo từ đầu ống mềm dưới đồng hồ thả vào cửa đo (cửa hút, cửa đẩy, cửa nạp van 3 ngả, ống nạp máy nén…) |
| Chỉnh đường ống | Kéo đoạn giữa của ống |
| Xóa | Chọn rồi nhấn **Delete** / nút **🗑 Xóa**; nhấp đúp vào ống; nhấp phải vào thiết bị; kéo thiết bị ra ngoài sơ đồ |
| Hoàn tác | **↶ Hoàn tác** hoặc **Ctrl + Z** |
| Thu phóng | Nút ＋ － ⤢, **Ctrl + lăn chuột**; kéo nền để di chuyển khung nhìn |
| Kiểm tra | **✔ Kiểm tra**: báo thiết bị chưa đặt, ống nối sai (kèm cảnh báo **lắp ngược chiều**), số mối nối còn thiếu, đồng hồ lắp sai phía áp suất. Ống sai nhấp nháy đỏ |
| Gợi ý | **💡 Gợi ý**: chỉ ra lỗi đầu tiên hoặc mối nối tiếp theo cần nối (hai cửa nhấp nháy cam) |
| Lắp mẫu | **📐 Lắp mẫu**: hiện sơ đồ đáp án |
| Vận hành | **▶ Vận hành** (chỉ khi lắp đúng). Đổi chế độ nếu hệ thống có nhiều chế độ; chỉnh tốc độ dòng |
| Nguyên lý từng bước | Khi vận hành: **Bước tiếp ▶** tô sáng từng thiết bị và các ống nối, kèm giải thích quá trình |
| Chế độ kiểm tra | Ô **Chế độ kiểm tra** trên thanh tiêu đề: ẩn Gợi ý và Lắp mẫu, chấm điểm 10 khi bấm Kiểm tra |

Bài lắp của từng hệ thống được lưu tự động trong trình duyệt; hệ thống đã lắp đúng có dấu ✔ trên menu.

### Quy tắc chấm đúng
- Mỗi mối nối so theo **cửa – cửa** (ví dụ cửa ra dàn ngưng – cửa vào bình chứa), không phụ thuộc vị trí đặt thiết bị hay chiều kéo ống.
- Thiết bị giống nhau đổi chỗ cho nhau vẫn đúng (SV1 – SV2, TXV1 – TXV2, hai dàn lạnh VRV, hai bơm nước…).
- Đồng hồ phải lắp vào điểm đo đúng phía áp suất ở **mọi chế độ** (đồng hồ áp thấp ở phía hạ áp…); máy điều hòa, tủ lạnh mono phải lắp tại cửa nạp gas / ống nạp.

## Màu trạng thái môi chất khi vận hành

| Màu | Trạng thái |
|---|---|
| Đỏ | Hơi quá nhiệt cao áp (đầu đẩy) |
| Cam | Lỏng cao áp |
| Vàng | Lỏng quá lạnh |
| Xanh nhạt | Hỗn hợp lỏng – hơi hạ áp (sau tiết lưu) |
| Xanh dương | Hơi hạ áp (hơi hút) |
| Tím – hồng | Áp suất trung gian (hai cấp nén) |
| Hồng nhạt | Hơi nóng xả sang phía hạ áp (KVC, gas nóng ra đá) |
| Nâu | Dầu hồi / dung dịch LiBr |
| Xanh ngọc – hồng / xanh lơ | Nước giải nhiệt vào – ra / nước lạnh cấp – hồi |
| Mờ, không chấm chạy | Có môi chất nhưng không lưu động (máy nén dự phòng, van đóng) |
| Xám nét đứt | Không có môi chất lưu động ở chế độ này |

## Cấu trúc thư mục
| File | Nội dung |
|---|---|
| `app.py` | Ứng dụng Streamlit hiển thị `lap_rap.html` |
| `lap_rap.html` | Trang hoàn chỉnh (dựng bằng `tools/build.py`) |
| `tools/systems.js` | Đặc tả 14 hệ thống: thiết bị, mối nối đúng, trạng thái môi chất từng đoạn ống theo chế độ, đồng hồ, nguyên lý từng bước, sơ đồ lắp mẫu |
| `tools/engine.js` | Kéo thả, nối ống, kiểm tra, vận hành, đồng hồ |
| `tools/template.html` | Giao diện, kiểu trình bày |
| `tools/gen.py` | Tính áp suất các mức bằng CoolProp → `data.json` |

Sửa đặc tả hoặc thêm hệ thống mới: chỉnh `tools/systems.js`, thêm mức áp suất trong `tools/gen.py`, rồi chạy
`python gen.py` → `python build.py` trong thư mục `tools`.
