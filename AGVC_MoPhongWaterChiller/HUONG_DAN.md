# AGVC_MoPhongWaterChiller – Mô phỏng hệ thống điều hòa trung tâm Water Chiller giải nhiệt nước

**Tác giả:** ThS. Lê Vĩnh Triều – Trưởng bộ môn Điện lạnh, Khoa Điện, Trường Cao đẳng nghề An Giang

![](../docs/images/sodo_mophong_waterchiller.png)

Hệ thống điều hòa không khí trung tâm làm lạnh nước, giải nhiệt bằng tháp: chiller **máy nén ly tâm một cấp R134a 200 RT**, tháp giải nhiệt, bơm nước giải nhiệt và bơm nước lạnh (mỗi loại 1 chạy – 1 dự phòng), 1 **AHU** phục vụ hội trường, 3 **FCU** âm trần cho 3 phòng làm việc, **tủ điện điều khiển** MCC-01. Mô phỏng chạy theo thời gian ngay trong trình duyệt (×1, ×5, ×20, ×60), mở ra ở trạng thái đang vận hành ổn định.

Ứng dụng không vẽ đồ thị lgP-h và không tính năng suất lạnh; nhiệt độ, áp suất chỉ do mô hình động đơn giản sinh ra để minh họa xu hướng vận hành.

## Chạy trên máy

```bash
cd AGVC_MoPhongWaterChiller
python -m venv .venv
# Windows: .venv\Scripts\activate      macOS: source .venv/bin/activate
pip install -r requirements.txt
python -m streamlit run app.py
```

Cũng có thể mở thẳng `water_chiller.html` bằng trình duyệt, không cần Python.

## Streamlit Community Cloud

| Ô | Giá trị |
|---|---|
| Repository | `trieucdnag/AGVC-HeThongLanh` |
| Branch | `main` |
| Main file path | `AGVC_MoPhongWaterChiller/app.py` |
| App URL (gợi ý) | `agvc-waterchiller` |
| Python version | 3.12 |

## Nội dung sơ đồ
- **Môi chất lạnh (R134a):** máy nén ly tâm có cánh hướng dòng **IGV** (góc cánh theo tải), động cơ, bơm dầu bôi trơn, bình ngưng và bình bay hơi ống chùm 2 pass (bình bay hơi ngập lỏng, bọt sôi khi chạy), van tiết lưu **EXV**; màu ống: hơi đẩy, lỏng cao áp, hơi ẩm sau tiết lưu, hơi hút. Đồng hồ áp suất ngưng tụ, bay hơi, chênh áp dầu (áp suất bão hòa tính bằng CoolProp).
- **Nước giải nhiệt:** tháp giải nhiệt (quạt, dàn phun, khối đệm, bể chứa, nước bổ sung), CWP-1/CWP-2, công tắc dòng **FS-CW**; quạt tháp điều khiển theo nhiệt độ nước ra tháp (bật 29,5 °C, tắt 27,5 °C).
- **Nước lạnh:** CHWP-1/CHWP-2, công tắc dòng **FS-CHW**, trục ống đứng, van bypass giữ ΔP, bình giãn nở, van 2 ngả on/off ở FCU, van điều chỉnh ở AHU.
- **Không khí:** AHU (hộp hòa trộn gió tươi OA – gió hồi RA, phin lọc, coil, quạt), ống gió cấp SA và hồi qua trần; FCU âm trần, miệng thổi – miệng hồi; nhiệt độ, độ ẩm, số người từng không gian.
- Nút **Làm nổi** xem riêng từng vòng: môi chất lạnh, nước giải nhiệt, nước lạnh, không khí.

## Tủ điện điều khiển MCC-01
- Aptomat tổng, đèn pha L1 – L2 – L3, vôn kế, ampe kế dòng động cơ máy nén.
- Màn hình bộ điều khiển chiller; đèn tiếp điểm **KM, KY, KΔ** (khởi động sao – tam giác) và bơm dầu.
- Mỗi động cơ: đèn chạy, đèn sự cố, công tắc **TAY – TẮT – TỰ ĐỘNG**, nút **OL** giả lập rơ le nhiệt tác động.
- Nút Khởi động, Dừng, Reset, nút dừng khẩn có khóa; chọn bơm chính; bảng báo sự cố.

## Trình tự và bảo vệ
- **Khởi động:** bơm nước lạnh → FS-CHW xác nhận → bơm giải nhiệt → FS-CW xác nhận → cho phép quạt tháp, chạy AHU và FCU → chiller: bơm dầu chạy trước 15 s → KM + KY khởi động sao 6 s → KM + KΔ → mở IGV tăng tải mềm → điều khiển IGV giữ nhiệt độ nước lạnh cấp đặt.
- **Dừng:** dừng AHU, FCU → chiller đóng IGV giảm tải → cắt máy nén, bơm dầu chạy thêm 30 s → duy trì bơm 90 s → dừng bơm giải nhiệt, quạt tháp → dừng bơm nước lạnh.
- Ngắt bảo vệ khi mất lưu lượng nước lạnh / nước giải nhiệt (công tắc dòng trễ 8 s), áp suất ngưng cao (tk > 46 °C), nhiệt độ bay hơi thấp (t0 < 0,5 °C), quá tải động cơ, dừng khẩn. Tự giới hạn tải khi tk > 42 °C. Nước lạnh thấp hơn đặt 2 K thì chiller tạm dừng, chờ tải. Chống khởi động lại 5 phút.
- Bơm chính sự cố hoặc để TẮT: tủ tự chạy bơm dự phòng.

## Bài thực hành gợi ý
1. Nhấn **Dừng**, quan sát trình tự dừng trên sơ đồ, đèn tủ và nhật ký.
2. **Khởi đầu nguội** → **Khởi động**: theo dõi trình tự khởi động, khởi động sao – tam giác, quá trình hạ nhiệt độ phòng.
3. Đang chạy, nhấn **OL** của CHWP-1: CHWP-2 tự chạy, chiller không bị ngắt.
4. Nhấn **OL** quạt tháp CT-1: nước giải nhiệt và áp suất ngưng tăng, chiller giới hạn tải, có thể ngắt áp cao.
5. **Khởi đầu nguội**, chuyển CH-1 sang **TAY** khi bơm chưa chạy: bộ điều khiển báo chờ lưu lượng.

## Cấu trúc thư mục
| Tệp | Nội dung |
|---|---|
| `app.py` | Trang Streamlit hiển thị `water_chiller.html` (dùng `st.iframe`, tự co giãn chiều cao) |
| `water_chiller.html` | Trang mô phỏng hoàn chỉnh, đã nhúng logo |
| `tools/template.html` | Mã nguồn trang để chỉnh sửa |
| `tools/build.py` | Dựng lại `water_chiller.html` từ `template.html`: `cd tools && python build.py` |
