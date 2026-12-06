# -*- coding: utf-8 -*-
"""
AGVC – Trình khởi động chung cho bộ cài Windows / macOS.
    AGVC              -> hiện menu chọn ứng dụng
    AGVC Motcap       -> chạy ứng dụng Một cấp nén (cổng 8501)
    AGVC KhoLanh | HaiCap | GhepTang | MoPhongAC_Inverter | MoPhongKhoLanh | MoPhongHapThu | MoPhongVRV |
                         MoPhongAC_Non_Inverter | DieuKhienSuCoKhoLanh | MoPhongWaterChiller | MoPhongMayDaVien | MoPhongTuLanhSBS | MoPhongTuLanhMono | MoPhongTuLanhInverter | MoPhongMoHinhKhoLanh |
                         MoPhongNapGasTuLanh | MoPhongNapGasAC | MoPhongWL230 | MoPhongET411C | MoPhongET422 | MoPhongWL102 | MoPhongWL210 | MoPhongET431 | LapRapHeThongLanh | MoPhongLapDatRA | MoPhongLapDatSA | MoPhongBaoTriSA | MoPhongBaoTriRA |
                         MoPhongHeThongLanhCoBan | MoPhongDongChayMoiChat | MoPhongThietBiDienTuLanh | MoPhongTinhNhietLuong | MoPhongDienNangAC | MoPhongSuaChuaSA | MoPhongVRFToshiba |
                         MoPhongDieuKhienAI | MoPhongACInverterForAI | MoPhongACNonInverterForAI
    thêm --lan        -> cho phép máy khác trong mạng LAN truy cập
Mỗi bộ cài chỉ chứa một ứng dụng – mở thẳng ứng dụng đó, không hiện menu. Tài khoản HiveMQ do người dùng tự nhập
ở thanh bên và lưu vào config.json.
"""
# Các thư viện được ứng dụng dùng – import ở đây để PyInstaller đóng gói đầy đủ
import collections, datetime, json, math, os, pathlib, socket, sys, threading, time, uuid, webbrowser  # noqa
import random  # noqa: F401
import numpy, pandas  # noqa: F401
import scipy.optimize  # noqa: F401  – dùng cho các ứng dụng mô phỏng
import functools, dataclasses, io, zlib  # noqa: F401,E401
import streamlit.components.v1  # noqa: F401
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
    "MoPhongAC_Inverter": ("AGVC_MoPhongAC_Inverter", 8505, "Mô phỏng máy điều hòa Inverter – van tiết lưu điện tử EEV"),
    "MoPhongKhoLanh": ("AGVC_MoPhongKhoLanh", 8506, "Mô phỏng hệ thống lạnh kho mát – kho đông"),
    "MoPhongHapThu":  ("AGVC_MoPhongHapThu",  8507, "Mô phỏng chiller hấp thụ LiBr – nước hai cấp"),
    "MoPhongVRV":     ("AGVC_MoPhongVRV",     8508, "Mô phỏng điều hòa trung tâm VRV bơm nhiệt"),
    "MoPhongAC_Non_Inverter": ("AGVC_MoPhongAC_Non_Inverter", 8509, "Mô phỏng máy điều hòa Non-Inverter – ống mao, kèm remote"),
    "DieuKhienSuCoKhoLanh": ("AGVC_DieuKhienSuCoKhoLanh", 8510, "Mô hình điều khiển và giả lập sự cố hệ thống kho lạnh"),
    "MoPhongWaterChiller": ("AGVC_MoPhongWaterChiller", 8511, "Mô phỏng điều hòa trung tâm Water Chiller giải nhiệt nước"),
    "MoPhongMayDaVien": ("AGVC_MoPhongMayDaVien", 8512, "Mô phỏng hệ thống lạnh máy sản xuất nước đá viên"),
    "MoPhongTuLanhSBS": ("AGVC_MoPhongTuLanhSBS", 8513, "Mô phỏng tủ lạnh Side-by-Side Inverter – van EEV 3 ngả"),
    "MoPhongTuLanhMono": ("AGVC_MoPhongTuLanhMono", 8514, "Mô phỏng tủ lạnh mono 2 cửa – timer xả đá 4 chân"),
    "MoPhongTuLanhInverter": ("AGVC_MoPhongTuLanhInverter", 8515, "Mô phỏng tủ lạnh 2 cửa Inverter – board mạch"),
    "MoPhongMoHinhKhoLanh": ("AGVC_MoPhongMoHinhKhoLanh", 8516, "Mô phỏng mô hình kho lạnh – đường đi môi chất trên bản vẽ"),
    "MoPhongNapGasTuLanh": ("AGVC_MoPhongNapGasTuLanh", 8517, "Mô phỏng hút chân không – thử xì – nạp gas tủ lạnh mono"),
    "MoPhongNapGasAC": ("AGVC_MoPhongNapGasAC", 8518, "Mô phỏng hút chân không – thử xì – nạp gas máy điều hòa mono"),
    "MoPhongWL230": ("AGVC_MoPhongWL230", 8519, "Mô phỏng mô hình thí nghiệm quá trình ngưng tụ GUNT WL 230"),
    "MoPhongET411C": ("AGVC_MoPhongET411C", 8520, "Mô phỏng mô hình hệ thống lạnh nén hơi GUNT ET 411C"),
    "MoPhongET422": ("AGVC_MoPhongET422", 8521, "Mô phỏng mô hình điều chỉnh năng suất lạnh và sự cố GUNT ET 422"),
    "MoPhongWL102": ("AGVC_MoPhongWL102", 8522, "Mô phỏng mô hình thí nghiệm thay đổi trạng thái chất khí GUNT WL 102"),
    "MoPhongWL210": ("AGVC_MoPhongWL210", 8523, "Mô phỏng mô hình thí nghiệm quá trình bay hơi GUNT WL 210"),
    "MoPhongET431": ("AGVC_MoPhongET431", 8524, "Mô phỏng các thiết bị trao đổi nhiệt trong hệ thống lạnh GUNT ET 431"),
    "LapRapHeThongLanh": ("AGVC_LapRapHeThongLanh", 8525, "Lắp ráp hệ thống lạnh – kéo thả thiết bị, nối ống, vận hành"),
    "MoPhongLapDatRA": ("AGVC_MoPhongLapDatRA", 8526, "Mô phỏng lắp đặt máy điều hòa Room Air – chấm điểm theo tiêu chuẩn Daikin"),
    "MoPhongLapDatSA": ("AGVC_MoPhongLapDatSA", 8527, "Mô phỏng lắp đặt máy điều hòa SkyAir – cassette âm trần, thử kín nitơ, Tightfit"),
    "MoPhongBaoTriSA": ("AGVC_MoPhongBaoTriSA", 8528, "Mô phỏng bảo trì máy điều hòa SkyAir – 14 bước Daikin"),
    "MoPhongBaoTriRA": ("AGVC_MoPhongBaoTriRA", 8529, "Mô phỏng bảo trì máy điều hòa Room Air – 15 bước Daikin"),
    "MoPhongHeThongLanhCoBan": ("AGVC_MoPhongHeThongLanhCoBan", 8530, "Mô phỏng hệ thống lạnh cơ bản – dòng môi chất qua 4 thiết bị chính"),
    "MoPhongDongChayMoiChat": ("AGVC_MoPhongDongChayMoiChat", 8531, "Mô phỏng dòng chảy môi chất trong dàn bay hơi và dàn ngưng tụ"),
    "MoPhongThietBiDienTuLanh": ("AGVC_MoPhongThietBiDienTuLanh", 8532, "Mô phỏng thiết bị điện tủ lạnh mono – cấu tạo và nguyên lý làm việc"),
    "MoPhongTinhNhietLuong": ("AGVC_MoPhongTinhNhietLuong", 8533, "Mô phỏng tính nhiệt lượng – luồng gió, luồng nhiệt, tính tải lạnh, chọn máy"),
    "MoPhongDienNangAC": ("AGVC_MoPhongDienNangAC", 8534, "Mô phỏng tiêu hao điện năng máy lạnh Inverter và Non-Inverter"),
    "MoPhongSuaChuaSA": ("AGVC_MoPhongSuaChuaSA", 8535, "Mô phỏng sửa chữa máy điều hòa SkyAir – chẩn đoán 9 bước, mã lỗi A3, E4"),
    "MoPhongVRFToshiba": ("AGVC_MoPhongVRFToshiba", 8536, "Mô phỏng hệ thống VRF Toshiba Super MMS – hệ thống lạnh, điện, điều khiển"),
    "MoPhongDieuKhienAI": ("AGVC_MoPhongDieuKhienAI", 8537, "Mô phỏng hệ thống lạnh và hệ thống điều khiển AI-MLP máy điều hòa Inverter"),
    "MoPhongACInverterForAI": ("AGVC_MoPhongACInverterForAI", 8538, "MophongACInverterforAI – mô phỏng máy điều hòa Inverter phục vụ AI chẩn đoán"),
    "MoPhongACNonInverterForAI": ("AGVC_MoPhongACNonInverterForAI", 8539, "MophongACNonInverterforAI – mô phỏng máy điều hòa Non-Inverter phục vụ AI chẩn đoán"),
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


def ung_dung_co_san(base: pathlib.Path) -> list:
    """Các ứng dụng có trong bản cài (bộ cài riêng Mô phỏng chỉ có một ứng dụng)."""
    co = [k for k, v in APPS.items() if (apps_dir(base) / v[0] / "app.py").exists()]
    return co or list(APPS)


def chon_ung_dung(keys: list) -> str:
    print("\nChọn ứng dụng:")
    for i, k in enumerate(keys, 1):
        print(f"  {i}. {APPS[k][2]}  (cổng {APPS[k][1]})")
    while True:
        c = input(f"Nhập số 1-{len(keys)} rồi nhấn Enter: ").strip()
        if c.isdigit() and 1 <= int(c) <= len(keys):
            return keys[int(c) - 1]


def chuan_bi_config(app_dir: pathlib.Path, base: pathlib.Path) -> None:
    """config.json đã được đóng gói sẵn (kèm tài khoản HiveMQ). Nếu thiếu, tạo từ file mẫu – không hỏi mật khẩu."""
    cfg = app_dir / "config.json"
    example = app_dir / "config.example.json"
    if cfg.exists() or not example.exists():
        return
    data = json.loads(example.read_text(encoding="utf-8"))
    pw_file = base / "hivemq_password.txt"            # tương thích bản cũ
    if pw_file.exists():
        pw = pw_file.read_text(encoding="utf-8", errors="ignore").strip()
        if pw:
            data.setdefault("mqtt", {})["password"] = pw
    try:
        cfg.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    except OSError:
        pass


def cong_dang_dung(port: int) -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(0.5)
        return s.connect_ex(("127.0.0.1", port)) == 0


def main() -> None:
    base = base_dir()
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    lan = "--lan" in sys.argv
    co_san = ung_dung_co_san(base)
    ten_bo = APPS[co_san[0]][2] if len(co_san) == 1 else "Phần mềm hệ thống lạnh"
    print(f"=== AGVC – {ten_bo} · phiên bản {version(base)} ===")
    print("Trường Cao đẳng nghề An Giang – Khoa Điện – Bộ môn Điện lạnh · Tác giả: ThS. Lê Vĩnh Triều")

    if args and args[0] in co_san:
        key = args[0]
    elif len(co_san) == 1:
        key = co_san[0]
    else:
        key = chon_ung_dung(co_san)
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
                "--client.toolbarMode=minimal",          # ẩn nút Deploy và menu dành cho nhà phát triển
                "--theme.base=light"]
    sys.exit(stcli.main())


if __name__ == "__main__":
    # tiến trình con (tính song song bảng trạng thái của ứng dụng mô phỏng) – phải gọi đầu tiên trong bản đóng gói
    import multiprocessing
    multiprocessing.freeze_support()
    os.environ["AGVC_SONG_SONG"] = "1"
    main()
