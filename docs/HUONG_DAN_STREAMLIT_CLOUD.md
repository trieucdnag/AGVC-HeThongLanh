# Triển khai 4 ứng dụng AGVC lên Streamlit Community Cloud

Mỗi ứng dụng là một app riêng trên Streamlit Cloud, cùng lấy mã từ kho GitHub riêng tư này.
Kết quả: 4 đường link dạng `https://<ten-app>.streamlit.app`, mở được trên máy tính và điện thoại.

## 1. Đăng ký và kết nối GitHub (một lần)
1. Vào **https://share.streamlit.io** → **Continue with GitHub**, đăng nhập bằng tài khoản GitHub chứa kho mã.
2. Cho phép Streamlit truy cập **kho riêng tư** (Streamlit hỏi quyền khi tạo app đầu tiên từ kho private;
   nếu không thấy kho trong danh sách: *Settings → Linked accounts → GitHub* và cấp quyền "private repositories").

## 2. Tạo app (lặp lại cho từng ứng dụng)
**Create app → Deploy a public app from GitHub** (hoặc *from existing repo*), điền:

| Ô | AGVC_Motcap | AGVC_KhoLanh | AGVC_HaiCap | AGVC_GhepTang |
|---|---|---|---|---|
| Repository | `<tài-khoản>/AGVC-HeThongLanh` | như bên | như bên | như bên |
| Branch | `main` | `main` | `main` | `main` |
| Main file path | `AGVC_Motcap/app.py` | `AGVC_KhoLanh/app.py` | `AGVC_HaiCap/app.py` | `AGVC_GhepTang/app.py` |
| App URL (gợi ý) | `agvc-motcap` | `agvc-kholanh` | `agvc-haicap` | `agvc-gheptang` |

Streamlit Cloud tự cài thư viện theo `requirements.txt` trong thư mục của từng app.

### Ứng dụng mô phỏng AGVC_MoPhongAC_Inverter
| Ô | Giá trị |
|---|---|
| Repository | `<tài-khoản>/AGVC-HeThongLanh` |
| Branch | `main` |
| Main file path | `AGVC_MoPhongAC_Inverter/app.py` |
| App URL (gợi ý) | `agvc-mophong` |

Ứng dụng này không dùng MQTT: **Advanced settings** chỉ cần chọn Python 3.12, để trống Secrets.

### Ứng dụng mô phỏng AGVC_MoPhongTuLanhSBS (tủ lạnh Side-by-Side Inverter)
| Ô | Giá trị |
|---|---|
| Repository | `<tài-khoản>/AGVC-HeThongLanh` |
| Branch | `main` |
| Main file path | `AGVC_MoPhongTuLanhSBS/app.py` |
| App URL (gợi ý) | `agvc-tulanh-sbs` |

Không dùng MQTT: chỉ cần chọn Python 3.12, để trống Secrets. Mô phỏng chạy trong trình duyệt nên thao tác không tải lại trang.

### Ứng dụng mô phỏng AGVC_MoPhongTuLanhMono (tủ lạnh mono 2 cửa, timer xả đá 4 chân)
| Ô | Giá trị |
|---|---|
| Repository | `<tài-khoản>/AGVC-HeThongLanh` |
| Branch | `main` |
| Main file path | `AGVC_MoPhongTuLanhMono/app.py` |
| App URL (gợi ý) | `agvc-tulanh-mono` |

Không dùng MQTT: chỉ cần chọn Python 3.12, để trống Secrets.

### Ứng dụng mô phỏng AGVC_MoPhongTuLanhInverter (tủ lạnh 2 cửa Inverter, board mạch)
| Ô | Giá trị |
|---|---|
| Repository | `<tài-khoản>/AGVC-HeThongLanh` |
| Branch | `main` |
| Main file path | `AGVC_MoPhongTuLanhInverter/app.py` |
| App URL (gợi ý) | `agvc-tulanh-inverter` |

Không dùng MQTT: chỉ cần chọn Python 3.12, để trống Secrets.

### Ứng dụng mô phỏng AGVC_MoPhongMoHinhKhoLanh (mô hình kho lạnh – đường đi môi chất trên bản vẽ)
| Ô | Giá trị |
|---|---|
| Repository | `<tài-khoản>/AGVC-HeThongLanh` |
| Branch | `main` |
| Main file path | `AGVC_MoPhongMoHinhKhoLanh/app.py` |
| App URL (gợi ý) | `agvc-mohinh-kholanh` |

Không dùng MQTT: chỉ cần chọn Python 3.12, để trống Secrets.

## 3. Khai báo Secrets (mật khẩu) – BẮT BUỘC cho chế độ MQTT
Trước khi bấm **Deploy**: **Advanced settings**
- **Python version:** 3.12
- **Secrets:** mở file `secrets.toml.example` trong thư mục app tương ứng, sao chép toàn bộ, dán vào ô Secrets,
  thay `MAT_KHAU_HIVEMQ` bằng mật khẩu HiveMQ thật; đặt `password = "..."` nếu muốn yêu cầu mật khẩu khi mở app.

Ví dụ cho AGVC_KhoLanh:
```toml
password = ""
che_do_mac_dinh = "MQTT"

[mqtt]
host = "xxxxxxxx.s1.eu.hivemq.cloud"
port = 8883
tls = true
username = "agvchtlkho"
password = "MẬT_KHẨU_THẬT"
topic = "AGVC/HTL/data"
pressure_unit = "bar (tuyệt đối)"
refresh_s = 3
```
Sửa Secrets về sau: trang app → **⋮ → Settings → Secrets → Save** (app tự khởi động lại).

## 4. Chia sẻ cho sinh viên
- App tạo từ kho riêng tư có thể đặt quyền xem: trang app → **Share** → mời theo email
  (sinh viên đăng nhập bằng Google/GitHub), hoặc chuyển sang công khai.
- Nếu để công khai, nên đặt `password` trong Secrets để chỉ người có mật khẩu mới dùng được.
- Giới hạn số app riêng tư và tài nguyên của gói miễn phí có thể thay đổi – kiểm tra tại trang quản lý Streamlit.

## 5. Lưu ý vận hành
- App miễn phí **tự ngủ** khi lâu không có người xem; lần mở sau bấm *"Yes, get this app back up!"* và chờ ~1 phút.
- Mọi người xem cùng một app dùng chung một kết nối MQTT – không tăng tải HiveMQ.
- Lịch sử dữ liệu chỉ lưu trong bộ nhớ app; muốn lưu số liệu thí nghiệm, bấm **Tải CSV**.
- Cập nhật mã: đẩy commit mới lên nhánh `main` → Streamlit Cloud tự cập nhật app.
- Không cần mở cổng hay cấu hình mạng trường: Streamlit Cloud kết nối HiveMQ trực tiếp qua Internet (TLS 8883).
