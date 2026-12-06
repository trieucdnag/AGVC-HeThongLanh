# -*- coding: utf-8 -*-
"""
Đóng gói bộ cài AGVC – mỗi ứng dụng một bộ cài riêng (4 ứng dụng lgP-h + mô phỏng máy điều hoà không khí).
    python packaging/build.py --version 1.0.0 --target windows --goi mot-cap    (chạy trên Windows, cần Inno Setup 6)
    python packaging/build.py --version 1.0.0 --target macos-arm64  (chạy trên macOS chip Apple)
    python packaging/build.py --version 1.0.0 --target macos-intel  (chạy trên macOS chip Intel)
    python packaging/build.py --version 1.0.0 --target linux        (thử nghiệm, chỉ tạo thư mục)
Mỗi ứng dụng một bộ cài riêng, chọn bằng --goi: mot-cap | kho-lanh | hai-cap | ghep-tang | mo-phong-ac-inverter |
mo-phong-kho-lanh | mo-phong-hap-thu | mo-phong-vrv | mo-phong-ac-non-inverter | dieu-khien-su-co-kho-lanh |
mo-phong-water-chiller | mo-phong-may-da-vien | mo-phong-tu-lanh-sbs |
mo-phong-tu-lanh-mono | mo-phong-tu-lanh-inverter | mo-phong-mo-hinh-kho-lanh |
mo-phong-nap-gas-tu-lanh | mo-phong-nap-gas-ac | mo-phong-wl230 | mo-phong-et411c | mo-phong-et422 |
mo-phong-wl102 | mo-phong-wl210 | mo-phong-et431 | lap-rap-he-thong-lanh | mo-phong-lap-dat-ra |
    mo-phong-lap-dat-sa | mo-phong-bao-tri-sa | mo-phong-bao-tri-ra | mo-phong-he-thong-lanh-co-ban | mo-phong-dong-chay-moi-chat |
    mo-phong-thiet-bi-dien-tu-lanh | mo-phong-tinh-nhiet-luong | mo-phong-dien-nang-ac | mo-phong-sua-chua-sa |
    mo-phong-vrf-toshiba | mo-phong-dieu-khien-ai | mo-phong-ac-inverter-for-ai | mo-phong-ac-non-inverter-for-ai.
Trên Windows có thể chạy DONG_GOI_WINDOWS.bat (menu chọn ứng dụng, tự tạo môi trường Python riêng).
Kết quả nằm trong packaging/output/.
"""
import argparse
import os
import platform
import shutil
import stat
import subprocess
import sys
from pathlib import Path

# Windows: bảo đảm in được tiếng Việt khi đầu ra là cp1252 / bị chuyển hướng
for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
BUILD = HERE / "build"
DIST = HERE / "dist"
OUT = HERE / "output"
APPS = {"AGVC_Motcap": "Motcap", "AGVC_KhoLanh": "KhoLanh", "AGVC_HaiCap": "HaiCap", "AGVC_GhepTang": "GhepTang",
        "AGVC_MoPhongAC_Inverter": "MoPhongAC_Inverter", "AGVC_MoPhongKhoLanh": "MoPhongKhoLanh", "AGVC_MoPhongHapThu": "MoPhongHapThu",
        "AGVC_MoPhongVRV": "MoPhongVRV", "AGVC_MoPhongAC_Non_Inverter": "MoPhongAC_Non_Inverter",
        "AGVC_DieuKhienSuCoKhoLanh": "DieuKhienSuCoKhoLanh", "AGVC_MoPhongWaterChiller": "MoPhongWaterChiller",
        "AGVC_MoPhongMayDaVien": "MoPhongMayDaVien", "AGVC_MoPhongTuLanhSBS": "MoPhongTuLanhSBS",
        "AGVC_MoPhongTuLanhMono": "MoPhongTuLanhMono", "AGVC_MoPhongTuLanhInverter": "MoPhongTuLanhInverter",
        "AGVC_MoPhongMoHinhKhoLanh": "MoPhongMoHinhKhoLanh",
        "AGVC_MoPhongNapGasTuLanh": "MoPhongNapGasTuLanh",
        "AGVC_MoPhongNapGasAC": "MoPhongNapGasAC",
        "AGVC_MoPhongWL230": "MoPhongWL230",
        "AGVC_MoPhongET411C": "MoPhongET411C",
        "AGVC_MoPhongET422": "MoPhongET422",
        "AGVC_MoPhongWL102": "MoPhongWL102",
        "AGVC_MoPhongWL210": "MoPhongWL210",
        "AGVC_MoPhongET431": "MoPhongET431",
        "AGVC_LapRapHeThongLanh": "LapRapHeThongLanh",
        "AGVC_MoPhongLapDatRA": "MoPhongLapDatRA",
        "AGVC_MoPhongLapDatSA": "MoPhongLapDatSA",
        "AGVC_MoPhongBaoTriSA": "MoPhongBaoTriSA", "AGVC_MoPhongBaoTriRA": "MoPhongBaoTriRA",
        "AGVC_MoPhongHeThongLanhCoBan": "MoPhongHeThongLanhCoBan",
        "AGVC_MoPhongDongChayMoiChat": "MoPhongDongChayMoiChat",
        "AGVC_MoPhongThietBiDienTuLanh": "MoPhongThietBiDienTuLanh",
        "AGVC_MoPhongTinhNhietLuong": "MoPhongTinhNhietLuong",
        "AGVC_MoPhongDienNangAC": "MoPhongDienNangAC",
        "AGVC_MoPhongSuaChuaSA": "MoPhongSuaChuaSA",
        "AGVC_MoPhongVRFToshiba": "MoPhongVRFToshiba",
        "AGVC_MoPhongDieuKhienAI": "MoPhongDieuKhienAI",
        "AGVC_MoPhongACInverterForAI": "MoPhongACInverterForAI",
        "AGVC_MoPhongACNonInverterForAI": "MoPhongACNonInverterForAI"}
TEN = {"Motcap": "Mot cap nen", "KhoLanh": "Kho dong - kho mat", "HaiCap": "Hai cap nen", "GhepTang": "Ghep tang",
       "MoPhongAC_Inverter": "Mo phong AC Inverter", "MoPhongKhoLanh": "Mo phong kho lanh",
       "MoPhongHapThu": "Mo phong chiller hap thu", "MoPhongVRV": "Mo phong VRV",
       "MoPhongAC_Non_Inverter": "Mo phong AC Non-Inverter", "DieuKhienSuCoKhoLanh": "Dieu khien su co kho lanh",
       "MoPhongWaterChiller": "Mo phong Water Chiller", "MoPhongMayDaVien": "Mo phong may da vien",
       "MoPhongTuLanhSBS": "Mo phong tu lanh Side-by-Side",
       "MoPhongTuLanhMono": "Mo phong tu lanh mono 2 cua",
       "MoPhongTuLanhInverter": "Mo phong tu lanh 2 cua Inverter",
       "MoPhongMoHinhKhoLanh": "Mo phong mo hinh kho lanh",
       "MoPhongNapGasTuLanh": "Mo phong nap gas tu lanh",
       "MoPhongNapGasAC": "Mo phong nap gas dieu hoa",
       "MoPhongWL230": "Mo phong WL 230",
       "MoPhongET411C": "Mo phong ET 411C",
       "MoPhongET422": "Mo phong ET 422",
       "MoPhongWL102": "Mo phong WL 102",
       "MoPhongWL210": "Mo phong WL 210",
       "MoPhongET431": "Mo phong ET 431",
       "LapRapHeThongLanh": "Lap rap he thong lanh",
       "MoPhongLapDatRA": "Mo phong lap dat may dieu hoa RA",
       "MoPhongLapDatSA": "Mo phong lap dat may dieu hoa SA",
       "MoPhongBaoTriSA": "Mo phong bao tri may dieu hoa SA",
       "MoPhongBaoTriRA": "Mo phong bao tri may dieu hoa RA",
       "MoPhongHeThongLanhCoBan": "Mo phong he thong lanh co ban",
       "MoPhongDongChayMoiChat": "Mo phong dong chay moi chat",
       "MoPhongThietBiDienTuLanh": "Mo phong thiet bi dien tu lanh",
       "MoPhongTinhNhietLuong": "Mo phong tinh nhiet luong",
       "MoPhongDienNangAC": "Mo phong dien nang may lanh",
       "MoPhongSuaChuaSA": "Mo phong sua chua may dieu hoa SA",
       "MoPhongVRFToshiba": "Mo phong VRF Toshiba",
       "MoPhongDieuKhienAI": "Mo phong dieu khien AI",
       "MoPhongACInverterForAI": "Mo phong AC Inverter for AI",
       "MoPhongACNonInverterForAI": "Mo phong AC Non-Inverter for AI"}
APP_FILES = ["config.example.json", "HUONG_DAN.md", "logo_truong.png"]

# Mỗi ứng dụng một bộ cài riêng: tên file kết quả, thư mục cài trên macOS, kịch bản Inno Setup, hướng dẫn kèm theo
def _goi(folder, thu_muc_mac):
    key = APPS[folder]
    return {"apps": [folder], "tien_to": folder, "thu_muc_mac": thu_muc_mac, "iss": f"{folder}_Setup.iss",
            "huong_dan": f"HUONG_DAN_CAI_DAT_{key.upper()}.txt", "bundle_id": f"vn.edu.agvc.{key.lower().replace('_', '-')}"}


GOI = {
    "mot-cap":   _goi("AGVC_Motcap",   "AGVC Mot cap nen"),
    "kho-lanh":  _goi("AGVC_KhoLanh",  "AGVC Kho dong - kho mat"),
    "hai-cap":   _goi("AGVC_HaiCap",   "AGVC Hai cap nen"),
    "ghep-tang": _goi("AGVC_GhepTang", "AGVC Ghep tang"),
    "mo-phong-ac-inverter": _goi("AGVC_MoPhongAC_Inverter", "AGVC Mo phong AC Inverter"),
    "mo-phong-kho-lanh": _goi("AGVC_MoPhongKhoLanh", "AGVC Mo phong kho lanh"),
    "mo-phong-hap-thu":  _goi("AGVC_MoPhongHapThu",  "AGVC Mo phong chiller hap thu"),
    "mo-phong-vrv":      _goi("AGVC_MoPhongVRV",     "AGVC Mo phong VRV"),
    "mo-phong-ac-non-inverter": _goi("AGVC_MoPhongAC_Non_Inverter", "AGVC Mo phong AC Non-Inverter"),
    "dieu-khien-su-co-kho-lanh": _goi("AGVC_DieuKhienSuCoKhoLanh", "AGVC Dieu khien su co kho lanh"),
    "mo-phong-water-chiller": _goi("AGVC_MoPhongWaterChiller", "AGVC Mo phong Water Chiller"),
    "mo-phong-may-da-vien": _goi("AGVC_MoPhongMayDaVien", "AGVC Mo phong may da vien"),
    "mo-phong-tu-lanh-sbs": _goi("AGVC_MoPhongTuLanhSBS", "AGVC Mo phong tu lanh Side-by-Side"),
    "mo-phong-tu-lanh-mono": _goi("AGVC_MoPhongTuLanhMono", "AGVC Mo phong tu lanh mono 2 cua"),
    "mo-phong-tu-lanh-inverter": _goi("AGVC_MoPhongTuLanhInverter", "AGVC Mo phong tu lanh 2 cua Inverter"),
    "mo-phong-mo-hinh-kho-lanh": _goi("AGVC_MoPhongMoHinhKhoLanh", "AGVC Mo phong mo hinh kho lanh"),
    "mo-phong-nap-gas-tu-lanh": _goi("AGVC_MoPhongNapGasTuLanh", "AGVC Mo phong nap gas tu lanh"),
    "mo-phong-nap-gas-ac": _goi("AGVC_MoPhongNapGasAC", "AGVC Mo phong nap gas dieu hoa"),
    "mo-phong-wl230": _goi("AGVC_MoPhongWL230", "AGVC Mo phong WL 230"),
    "mo-phong-et411c": _goi("AGVC_MoPhongET411C", "AGVC Mo phong ET 411C"),
    "mo-phong-et422": _goi("AGVC_MoPhongET422", "AGVC Mo phong ET 422"),
    "mo-phong-wl102": _goi("AGVC_MoPhongWL102", "AGVC Mo phong WL 102"),
    "mo-phong-wl210": _goi("AGVC_MoPhongWL210", "AGVC Mo phong WL 210"),
    "mo-phong-et431": _goi("AGVC_MoPhongET431", "AGVC Mo phong ET 431"),
    "lap-rap-he-thong-lanh": _goi("AGVC_LapRapHeThongLanh", "AGVC Lap rap he thong lanh"),
    "mo-phong-lap-dat-ra": _goi("AGVC_MoPhongLapDatRA", "AGVC Mo phong lap dat may dieu hoa RA"),
    "mo-phong-lap-dat-sa": _goi("AGVC_MoPhongLapDatSA", "AGVC Mo phong lap dat may dieu hoa SA"),
    "mo-phong-bao-tri-sa": _goi("AGVC_MoPhongBaoTriSA", "AGVC Mo phong bao tri may dieu hoa SA"),
    "mo-phong-bao-tri-ra": _goi("AGVC_MoPhongBaoTriRA", "AGVC Mo phong bao tri may dieu hoa RA"),
    "mo-phong-he-thong-lanh-co-ban": _goi("AGVC_MoPhongHeThongLanhCoBan", "AGVC Mo phong he thong lanh co ban"),
    "mo-phong-dong-chay-moi-chat": _goi("AGVC_MoPhongDongChayMoiChat", "AGVC Mo phong dong chay moi chat"),
    "mo-phong-thiet-bi-dien-tu-lanh": _goi("AGVC_MoPhongThietBiDienTuLanh", "AGVC Mo phong thiet bi dien tu lanh"),
    "mo-phong-tinh-nhiet-luong": _goi("AGVC_MoPhongTinhNhietLuong", "AGVC Mo phong tinh nhiet luong"),
    "mo-phong-dien-nang-ac": _goi("AGVC_MoPhongDienNangAC", "AGVC Mo phong dien nang may lanh"),
    "mo-phong-sua-chua-sa": _goi("AGVC_MoPhongSuaChuaSA", "AGVC Mo phong sua chua may dieu hoa SA"),
    "mo-phong-vrf-toshiba": _goi("AGVC_MoPhongVRFToshiba", "AGVC Mo phong VRF Toshiba"),
    "mo-phong-dieu-khien-ai": _goi("AGVC_MoPhongDieuKhienAI", "AGVC Mo phong dieu khien AI"),
    "mo-phong-ac-inverter-for-ai": _goi("AGVC_MoPhongACInverterForAI", "AGVC Mo phong AC Inverter for AI"),
    "mo-phong-ac-non-inverter-for-ai": _goi("AGVC_MoPhongACNonInverterForAI", "AGVC Mo phong AC Non-Inverter for AI"),
}
STUB = """# AGVC – Phần mềm đồ thị lgP-h hệ thống lạnh
# © 2026 ThS. Lê Vĩnh Triều – Trường Cao đẳng nghề An Giang. Bảo lưu mọi quyền.
# Mã chương trình đã được biên dịch (app.bin) – không chỉnh sửa file này.
import marshal as _m, pathlib as _p
exec(_m.loads(_p.Path(__file__).with_name("app.bin").read_bytes()), globals())
"""


def nhung_html(nguon: str, thu_muc: Path) -> str:
    """Trang HTML dựng sẵn mà mã đọc bằng (HERE / "<tên>.html").read_text(encoding="utf-8")
    (vd water_chiller.html) được nén và nhúng vào bytecode, không để lại file HTML trong bộ cài."""
    import zlib
    for html in sorted(thu_muc.glob("*.html")):
        dong_doc = f'(HERE / "{html.name}").read_text(encoding="utf-8")'
        if dong_doc in nguon:
            nen = zlib.compress(html.read_bytes(), 9)
            nguon = nguon.replace(dong_doc, f"__import__('zlib').decompress({nen!r}).decode('utf-8')")
    return nguon


def bien_dich_app(src: Path, dest_dir: Path):
    """Biên dịch app.py thành bytecode (app.bin, bỏ docstring) + app.py khởi động vài dòng.
    Bytecode gắn với phiên bản Python đóng gói nên phải biên dịch bằng chính trình thông dịch này."""
    import marshal
    nguon = nhung_html(src.read_text(encoding="utf-8"), src.parent)
    code = compile(nguon, f"{src.parent.name}/app", "exec", optimize=2)
    (dest_dir / "app.bin").write_bytes(marshal.dumps(code))
    (dest_dir / "app.py").write_text(STUB, encoding="utf-8")


def bien_dich_goi(src_dir: Path, dest_dir: Path):
    """Biên dịch một gói mã phụ (vd core/ của AGVC_MoPhongAC_Inverter) thành các file .pyc không kèm mã nguồn.
    File giao diện *_template.html được nén và nhúng vào bytecode của module đọc nó, không để lại file HTML."""
    import py_compile
    import tempfile
    import zlib
    dest_dir.mkdir(parents=True, exist_ok=True)
    for py in sorted(src_dir.glob("*.py")):
        nguon = py.read_text(encoding="utf-8")
        for tpl in src_dir.glob("*_template.html"):
            dong_doc = f'(Path(__file__).parent / "{tpl.name}").read_text(encoding="utf-8")'
            if dong_doc in nguon:
                nen = zlib.compress(tpl.read_bytes(), 9)
                nguon = nguon.replace(dong_doc, f"__import__('zlib').decompress({nen!r}).decode('utf-8')")
        with tempfile.TemporaryDirectory() as tmp:
            tam = Path(tmp) / py.name
            tam.write_text(nguon, encoding="utf-8")
            py_compile.compile(str(tam), cfile=str(dest_dir / (py.stem + ".pyc")),
                               dfile=f"{src_dir.parent.name}/{src_dir.name}/{py.stem}", optimize=2, doraise=True,
                               invalidation_mode=py_compile.PycInvalidationMode.UNCHECKED_HASH)


def run(cmd, **kw):
    print("+", " ".join(str(c) for c in cmd), flush=True)
    subprocess.run([str(c) for c in cmd], check=True, **kw)


def pyinstaller(target, goi):
    icon = HERE / ("agvc.ico" if target == "windows" else "agvc.icns")
    cmd = [sys.executable, "-m", "PyInstaller", "--noconfirm", "--clean", "--onedir", "--console",
           "--name", "AGVC", "--distpath", DIST, "--workpath", BUILD, "--specpath", BUILD,
           "--collect-all", "streamlit", "--collect-all", "CoolProp", "--collect-all", "plotly",
           "--collect-submodules", "paho", "--collect-data", "certifi",
           "--copy-metadata", "streamlit", "--copy-metadata", "plotly", "--copy-metadata", "pandas",
           "--copy-metadata", "numpy", "--copy-metadata", "paho-mqtt",
           "--collect-submodules", "scipy.optimize", "--copy-metadata", "scipy",
           "--collect-submodules", "openpyxl", "--copy-metadata", "openpyxl"]
    if icon.exists() and target != "linux":
        cmd += ["--icon", icon]
    if target.startswith("macos"):
        cmd += ["--osx-bundle-identifier", GOI[goi]["bundle_id"]]
    cmd.append(HERE / "launcher.py")
    run(cmd)


def copy_apps(dest: Path, version: str, goi: str):
    """Chép các ứng dụng của gói; nếu có biến môi trường HIVEMQ_USERNAME / HIVEMQ_PASSWORD (secret của quy trình
    đóng gói) thì tạo sẵn config.json để người dùng không phải nhập mật khẩu."""
    import json
    user = os.environ.get("HIVEMQ_USERNAME", "").strip()
    pw = os.environ.get("HIVEMQ_PASSWORD", "").strip()
    print("Tài khoản HiveMQ đóng gói sẵn:", f"có ({user or 'giữ username mẫu'})" if pw else "KHÔNG (chỉ dùng Nhập tay)")
    for folder in GOI[goi]["apps"]:
        d = dest / "apps" / folder
        d.mkdir(parents=True, exist_ok=True)
        bien_dich_app(ROOT / folder / "app.py", d)
        if (ROOT / folder / "core").is_dir():
            bien_dich_goi(ROOT / folder / "core", d / "core")
            for sub in sorted((ROOT / folder / "core").iterdir()):   # thư mục dữ liệu của core (vd bang_trang_thai/)
                if sub.is_dir() and sub.name != "__pycache__":
                    shutil.copytree(sub, d / "core" / sub.name, dirs_exist_ok=True)
        for f in APP_FILES:
            if (ROOT / folder / f).exists():
                shutil.copy2(ROOT / folder / f, d / f)
        if pw and (ROOT / folder / "config.example.json").exists():
            cfg = json.loads((ROOT / folder / "config.example.json").read_text(encoding="utf-8"))
            cfg["password"] = ""
            if user:
                cfg["mqtt"]["username"] = user
            cfg["mqtt"]["password"] = pw
            (d / "config.json").write_text(json.dumps(cfg, ensure_ascii=False, indent=2), encoding="utf-8")
    (dest / "VERSION").write_text(version, encoding="utf-8")
    for f in ("agvc.ico", "agvc.png", "logo_truong.png"):
        if (HERE / f).exists():
            shutil.copy2(HERE / f, dest / f)
    shutil.copy2(HERE / GOI[goi]["huong_dan"], dest / "HUONG_DAN_CAI_DAT.txt")
    if (ROOT / "AGVC_Motcap" / "logo_truong.png").exists():
        shutil.copy2(ROOT / "AGVC_Motcap" / "logo_truong.png", dest / "logo_truong.png")


def build_windows(version, goi):
    iscc = None
    for p in (r"C:\Program Files (x86)\Inno Setup 6\ISCC.exe", r"C:\Program Files\Inno Setup 6\ISCC.exe"):
        if Path(p).exists():
            iscc = p
    if not iscc:
        iscc = shutil.which("iscc") or shutil.which("ISCC")
    if not iscc:
        sys.exit("Không tìm thấy Inno Setup 6 (ISCC.exe). Cài: choco install innosetup")
    run([iscc, f"/DMyAppVersion={version}", f"/DSourceDir={DIST / 'AGVC'}", f"/O{OUT}", HERE / GOI[goi]["iss"]])


def build_macos(version, target, goi):
    app = DIST / "AGVC"
    for key in (APPS[f] for f in GOI[goi]["apps"]):
        ten = TEN[key]
        f = app / f"AGVC - {ten}.command"
        f.write_text(
            "#!/bin/bash\n"
            'DIR="$(cd "$(dirname "$0")" && pwd)"\n'
            'xattr -dr com.apple.quarantine "$DIR" 2>/dev/null\n'
            f'"$DIR/AGVC" {key} "$@"\n', encoding="utf-8")
        f.chmod(f.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
    stage = BUILD / "dmg"
    shutil.rmtree(stage, ignore_errors=True)
    stage.mkdir(parents=True)
    shutil.copytree(app, stage / GOI[goi]["thu_muc_mac"], symlinks=True)
    os.symlink("/Applications", stage / "Applications")
    arch = "AppleSilicon" if target == "macos-arm64" else "Intel"
    dmg = OUT / f"{GOI[goi]['tien_to']}_macOS_{arch}_{version}.dmg"
    dmg.unlink(missing_ok=True)
    run(["hdiutil", "create", "-volname", f"{GOI[goi]['thu_muc_mac']} {version}", "-srcfolder", stage, "-ov", "-format", "UDZO", dmg])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--version", required=True)
    ap.add_argument("--target", required=True, choices=["windows", "macos-arm64", "macos-intel", "linux"])
    ap.add_argument("--goi", required=True, choices=list(GOI), help="ứng dụng cần đóng gói")
    ap.add_argument("--skip-pip", action="store_true")
    a = ap.parse_args()
    print(f"AGVC build {a.version} – gói {a.goi} – {a.target} – Python {platform.python_version()} {platform.machine()}")
    if not a.skip_pip:
        run([sys.executable, "-m", "pip", "install", "--upgrade", "pip"])
        run([sys.executable, "-m", "pip", "install", "-r", HERE / "requirements-build.txt"])
    for d in (BUILD, DIST):
        shutil.rmtree(d, ignore_errors=True)
    OUT.mkdir(exist_ok=True)
    pyinstaller(a.target, a.goi)
    copy_apps(DIST / "AGVC", a.version, a.goi)
    if a.target == "windows":
        build_windows(a.version, a.goi)
    elif a.target.startswith("macos"):
        build_macos(a.version, a.target, a.goi)
    else:
        shutil.make_archive(str(OUT / f"{GOI[a.goi]['tien_to']}_linux_{a.version}"), "gztar", DIST, "AGVC")
    print("Kết quả:", [p.name for p in OUT.iterdir()])


if __name__ == "__main__":
    main()
