# -*- coding: utf-8 -*-
"""
AGVC – Trình khởi động chung cho bộ cài Windows / macOS.
    AGVC              -> hiện menu chọn ứng dụng
    AGVC Motcap       -> chạy ứng dụng Một cấp nén (cổng 8501)
    AGVC KhoLanh | HaiCap | GhepTang
    thêm --lan        -> cho phép máy khác trong mạng LAN truy cập
Lần đầu chạy mỗi ứng dụng: tạo config.json từ config.example.json, điền mật khẩu HiveMQ
(lấy từ hivemq_password.txt do bộ cài Windows tạo, hoặc hỏi trong cửa sổ dòng lệnh).
"""
# Các thư viện được ứng dụng dùng – import ở đây để PyInstaller đóng gói đầy đủ
import collections, datetime, getpass, json, math, os, pathlib, socket, sys, threading, time, uuid, webbrowser  # noqa
import numpy, pandas  # noqa: F401
import certifi  # noqa: F401
import CoolProp.CoolProp  # noqa: F401
import plotly.graph_objects, plotly.subplots  # noqa: F401
import paho.mqtt.client  # noqa: F401
import streamlit  # noqa: F401
from streamlit.web import cli as stcli

# Windows: bảo đảm in được tiếng Việt khi đầu ra là cp1252 / bị chuyển hướng
for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

APPS = {
    "Motcap":   ("AGVC_Motcap",   8501, "Một cấp nén – quá nhiệt, quá lạnh"),
    "KhoLanh":  ("AGVC_KhoLanh",  8502, "Kho đông – kho mát"),
    "HaiCap":   ("AGVC_HaiCap",   8503, "Hai cấp nén – bình trung gian ống xoắn"),
    "GhepTang": ("AGVC_GhepTang", 8504, "Ghép tầng (cascade)"),
}
PLACEHOLDER = "MAT_KHAU_HIVEMQ"


def base_dir() -> pathlib.Path:
    if getattr(sys, "frozen", False):
        return pathlib.Path(sys.executable).resolve().parent
    return pathlib.Path(__file__).resolve().parent.parent          # chạy từ mã nguồn


def apps_dir(base: pathlib.Path) -> pathlib.Path:
    return base / "apps" if (base / "apps").exists() else base


def version(base: pathlib.Path) -> str:
    f = base / "VERSION"
    return f.read_text(encoding="utf-8").strip() if f.exists() else "dev"


def chon_ung_dung() -> str:
    print("\nChọn ứng dụng:")
    keys = list(APPS)
    for i, k in enumerate(keys, 1):
        print(f"  {i}. {APPS[k][2]}  (cổng {APPS[k][1]})")
    while True:
        c = input("Nhập số 1-4 rồi nhấn Enter: ").strip()
        if c in {"1", "2", "3", "4"}:
            return keys[int(c) - 1]


def chuan_bi_config(app_dir: pathlib.Path, base: pathlib.Path) -> None:
    cfg = app_dir / "config.json"
    if cfg.exists():
        return
    example = app_dir / "config.example.json"
    if not example.exists():
        return
    data = json.loads(example.read_text(encoding="utf-8"))
    pw_file = base / "hivemq_password.txt"
    pw = pw_file.read_text(encoding="utf-8", errors="ignore").strip() if pw_file.exists() else None
    if pw is None and sys.stdin and sys.stdin.isatty():
        print("\nLần đầu chạy ứng dụng này.")
        print("Nhập mật khẩu HiveMQ để dùng chế độ MQTT (nhấn Enter để bỏ qua – chỉ dùng Nhập tay).")
        try:
            pw = getpass.getpass("Mật khẩu HiveMQ: ").strip()
        except Exception:
            pw = ""
        if pw:
            try:
                pw_file.write_text(pw, encoding="utf-8")       # dùng chung cho các ứng dụng còn lại
            except OSError:
                pass
    if pw:
        data.setdefault("mqtt", {})["password"] = pw
    try:
        cfg.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"Đã tạo {cfg} (sửa file này nếu cần đổi cấu hình).")
    except OSError as e:
        print(f"Không ghi được {cfg}: {e} – dùng cấu hình mẫu.")


def cong_dang_dung(port: int) -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(0.5)
        return s.connect_ex(("127.0.0.1", port)) == 0


def main() -> None:
    base = base_dir()
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    lan = "--lan" in sys.argv
    print(f"=== AGVC – Phần mềm đồ thị lgP-h hệ thống lạnh · phiên bản {version(base)} ===")
    print("Bộ môn Điện lạnh – Khoa Điện – Trường Cao đẳng nghề An Giang")

    key = args[0] if args and args[0] in APPS else chon_ung_dung()
    folder, port, ten = APPS[key]
    app_dir = apps_dir(base) / folder
    app_py = app_dir / "app.py"
    if not app_py.exists():
        input(f"Không tìm thấy {app_py}. Nhấn Enter để thoát.")
        sys.exit(1)

    url = f"http://localhost:{port}"
    if cong_dang_dung(port):
        print(f"{ten} đang chạy – mở trình duyệt {url}")
        webbrowser.open(url)
        time.sleep(2)
        return

    chuan_bi_config(app_dir, base)
    os.chdir(app_dir)
    print(f"\nĐang khởi động: {ten}")
    print(f"Trình duyệt sẽ tự mở {url}")
    if lan:
        print(f"Chế độ LAN: máy khác truy cập http://<IP máy này>:{port}")
    print(">>> ĐÓNG CỬA SỔ NÀY ĐỂ TẮT PHẦN MỀM <<<\n")
    threading.Timer(4, lambda: webbrowser.open(url)).start()
    sys.argv = ["streamlit", "run", str(app_py),
                "--global.developmentMode=false",
                "--server.headless=true",
                f"--server.port={port}",
                f"--server.address={'0.0.0.0' if lan else 'localhost'}",
                "--browser.gatherUsageStats=false",
                "--theme.base=light"]
    sys.exit(stcli.main())


if __name__ == "__main__":
    main()
