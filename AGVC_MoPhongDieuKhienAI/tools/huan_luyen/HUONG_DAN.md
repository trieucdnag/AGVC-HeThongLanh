# Bộ huấn luyện mạng MLP cho bộ điều khiển AI

Thư mục này tạo ra trọng số mạng MLP mà `tools/build.py` nhúng vào trang mô phỏng. Môi trường huấn luyện là phần mô phỏng
theo thời gian của **AGVC_MoPhongAC_Inverter**, chuyển sang Python (`moi_truong_ac_inverter.py`). Phần bảng trạng thái xác lập,
mô hình phòng dùng nguyên của app đó; chương trình tự tìm thư mục `AGVC_MoPhongAC_Inverter` trong repo.

## Cài đặt
`pip install CoolProp numpy scipy pandas scikit-learn matplotlib` (kiểm chứng với JavaScript gốc cần thêm Node.js).

## Quy trình (chạy trong thư mục này)
| Bước | Lệnh | Thời gian |
|---|---|---|
| 1. Sinh dữ liệu chế độ kích thích, 40 ngày | `python 01_sinh_du_lieu_kich_thich.py` | ~30 s |
| 2. Huấn luyện MLP 8-32-16-3 | `python 02_huan_luyen_MLP.py du_lieu/kich_thich.csv` | ~10 s |
| 3. So sánh AI-MLP với bo mạch gốc, 7 ngày | `python 03_so_sanh_bo_dieu_khien.py` | ~20 s |
| 4. Đưa trọng số mới vào trang mô phỏng | `cd ..` rồi `python build.py` | vài giây |

Kết quả trong `ket_qua/`: `model_ac_inverter.npz` (dùng cho trang mô phỏng và Python), `model_ac_inverter.h`
(mảng C cho ESP32, dùng với `esp32/ai_infer.h` – hàm suy luận không cần thư viện), `danh_gia_MLP.png` (dự báo – thực tế trên tập kiểm tra).

## Kiểm chứng
- `python kiem_chung/kiem_chung_js.py`: môi trường Python so với hàm `buoc()` JavaScript gốc của app Inverter – trùng khớp ở bước 1 s.
- `python ../kiem_tra_sim.py`: lõi `tools/sim.js` của trang mô phỏng so với môi trường Python và bộ AI-MLP Python – 48 giờ, mọi quyết định AI giống nhau.

## Kết quả mẫu (7 ngày, T đặt 25 °C, phòng 16 m², ngoài trời 32 – 38 °C)
| Chỉ tiêu | Bo mạch gốc | AI-MLP |
|---|---|---|
| Điện năng | 57,70 kWh | 54,62 kWh (−5,3 %) |
| Độ-giờ quá nóng | 5,38 K.h | 3,64 K.h |
| Số giờ RH > 65 % | 55,7 h | 95,1 h |
| Số lần khởi động máy nén | 67 | 49 |

AI tiết kiệm điện và giữ nhiệt độ tốt hơn nhưng độ ẩm cao hơn; tăng trọng số W_H thì độ ẩm giảm, phòng nóng hơn.
Kết quả mô phỏng dùng để so sánh thuật toán, không thay cho đo trên máy thật.
