# Đóng gói Android (.apk) – HVAC-Calculator

Ứng dụng `AGVC_MoPhongTinhNhietLuong` chạy hoàn toàn bằng HTML/JavaScript nên được bọc thành app Android **HVAC-Calculator** (tên hiển thị trên điện thoại; mã ứng dụng `vn.edu.agvc.tinhnhietluong` giữ nguyên để cài đè bản cũ) bằng
[Capacitor](https://capacitorjs.com): trang mô phỏng chạy trong WebView, phông chữ Barlow Condensed và Be Vietnam Pro
nhúng sẵn, **không cần Internet**.

## Xuất file cài trên GitHub (khuyên dùng)
Kho **AGVC-PhanMem** → tab **Actions** → **Xuất bộ cài Android** → **Run workflow** → nhập phiên bản → Run.
Khoảng 5 – 10 phút sau, tải `AGVC_HVAC-Calculator_Android_<phiên bản>.apk` ở mục **Releases** → *AGVC Android v<phiên bản>*
(bỏ tick *Phát hành lên Releases* thì file nằm ở mục **Artifacts** – lưu 7 ngày, không tải lên được khi hết hạn mức Artifact).

## Tự dựng trên máy
Cần Node 22+, JDK 21, Android SDK (biến `ANDROID_HOME`), Python 3 + Pillow:

```bash
cd packaging/android
bash build_apk.sh 1.10        # file cài nằm ở packaging/android/output/
```

## Cài lên điện thoại
Chép file `.apk` vào điện thoại → mở file → cho phép *Cài ứng dụng không rõ nguồn gốc* khi được hỏi → Cài đặt.
Android 7.0 (API 24) trở lên.

## Bản ký phát hành (Google Play)
Mặc định xuất bản **debug** (ký bằng khóa gỡ lỗi, cài trực tiếp được). Để có bản ký chính thức, tạo khóa:

```bash
keytool -genkeypair -v -keystore agvc.keystore -alias agvc -keyalg RSA -keysize 2048 -validity 10000
```

rồi thêm 4 secret cho kho AGVC-PhanMem: `ANDROID_KEYSTORE_B64` (nội dung `base64 -w0 agvc.keystore`),
`ANDROID_KEYSTORE_PASSWORD`, `ANDROID_KEY_ALIAS`, `ANDROID_KEY_PASSWORD`. Giữ kỹ tệp khóa: mất khóa thì không cập nhật
được app trên Google Play. Bản debug và bản ký chính thức có chữ ký khác nhau – đổi loại phải gỡ app cũ rồi cài lại.
