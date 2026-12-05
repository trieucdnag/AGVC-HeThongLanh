# -*- coding: utf-8 -*-
"""
Menu đóng gói bộ cài Windows cho các ứng dụng AGVC – chạy trên máy Windows của người dùng.
Được gọi từ DONG_GOI_WINDOWS.bat (đã tạo sẵn môi trường Python riêng .venv-build).

    python packaging/dong_goi.py                        -> hiện menu
    python packaging/dong_goi.py --goi mo-phong-hap-thu --version 1.0.0
    python packaging/dong_goi.py --goi tat-ca --version 1.2.0
Kết quả: packaging/output/<Tên>_Setup_Windows_<phiên bản>.exe
"""
import argparse
import shutil
import subprocess
import sys
import time
from pathlib import Path

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from build import GOI, OUT  # noqa: E402

MO_TA = {
    "mot-cap": "Đồ thị lgP-h – Một cấp nén",
    "kho-lanh": "Đồ thị lgP-h – Kho đông, kho mát",
    "hai-cap": "Đồ thị lgP-h – Hai cấp nén",
    "ghep-tang": "Đồ thị lgP-h – Ghép tầng",
    "mo-phong-ac-inverter": "Mô phỏng máy điều hòa Inverter (EEV)",
    "mo-phong-kho-lanh": "Mô phỏng hệ thống lạnh kho mát – kho đông",
    "mo-phong-hap-thu": "Mô phỏng chiller hấp thụ LiBr – nước",
    "mo-phong-vrv": "Mô phỏng điều hòa trung tâm VRV bơm nhiệt",
    "mo-phong-ac-non-inverter": "Mô phỏng máy điều hòa Non-Inverter – ống mao, kèm remote",
    "dieu-khien-su-co-kho-lanh": "Mô hình điều khiển và giả lập sự cố hệ thống kho lạnh",
    "mo-phong-water-chiller": "Mô phỏng điều hòa trung tâm Water Chiller giải nhiệt nước",
    "mo-phong-may-da-vien": "Mô phỏng hệ thống lạnh máy sản xuất nước đá viên",
    "mo-phong-tu-lanh-sbs": "Mô phỏng tủ lạnh Side-by-Side Inverter – van EEV 3 ngả",
    "mo-phong-tu-lanh-mono": "Mô phỏng tủ lạnh mono 2 cửa – timer xả đá 4 chân",
    "mo-phong-tu-lanh-inverter": "Mô phỏng tủ lạnh 2 cửa Inverter – board mạch",
    "mo-phong-mo-hinh-kho-lanh": "Mô phỏng mô hình kho lạnh – đường đi môi chất trên bản vẽ",
    "mo-phong-nap-gas-tu-lanh": "Mô phỏng hút chân không – thử xì – nạp gas tủ lạnh mono",
    "mo-phong-nap-gas-ac": "Mô phỏng hút chân không – thử xì – nạp gas máy điều hòa mono",
    "mo-phong-wl230": "Mô phỏng mô hình thí nghiệm quá trình ngưng tụ GUNT WL 230",
    "mo-phong-et411c": "Mô phỏng mô hình hệ thống lạnh nén hơi GUNT ET 411C",
    "mo-phong-et422": "Mô phỏng mô hình điều chỉnh năng suất lạnh và sự cố GUNT ET 422",
    "mo-phong-wl102": "Mô phỏng mô hình thí nghiệm thay đổi trạng thái chất khí GUNT WL 102",
    "mo-phong-wl210": "Mô phỏng mô hình thí nghiệm quá trình bay hơi GUNT WL 210",
    "mo-phong-et431": "Mô phỏng các thiết bị trao đổi nhiệt trong hệ thống lạnh GUNT ET 431",
    "lap-rap-he-thong-lanh": "Lắp ráp hệ thống lạnh – kéo thả thiết bị, nối ống, xem môi chất tuần hoàn",
    "mo-phong-lap-dat-ra": "Mô phỏng lắp đặt máy điều hòa Room Air theo tiêu chuẩn Daikin – chấm điểm 50 tiêu chí",
    "mo-phong-lap-dat-sa": "Mô phỏng lắp đặt máy điều hòa SkyAir (cassette âm trần, RZF71) – thử kín nitơ, Tightfit, chấm điểm 43 tiêu chí",
    "mo-phong-bao-tri-sa": "Mô phỏng bảo trì máy điều hòa SkyAir theo 14 bước Daikin – chấm điểm 36 tiêu chí",
    "mo-phong-bao-tri-ra": "Mô phỏng bảo trì máy điều hòa Room Air theo 15 bước Daikin – chấm điểm 36 tiêu chí",
    "mo-phong-he-thong-lanh-co-ban": "Mô phỏng hệ thống lạnh cơ bản – dòng môi chất qua 4 thiết bị chính",
    "mo-phong-dong-chay-moi-chat": "Mô phỏng dòng chảy môi chất trong dàn bay hơi và dàn ngưng tụ",
    "mo-phong-thiet-bi-dien-tu-lanh": "Mô phỏng thiết bị điện tủ lạnh mono – cấu tạo và nguyên lý làm việc",
    "mo-phong-tinh-nhiet-luong": "Mô phỏng tính nhiệt lượng – luồng gió, luồng nhiệt, tính tải lạnh, chọn máy",
    "mo-phong-dien-nang-ac": "Mô phỏng tiêu hao điện năng máy lạnh Inverter và Non-Inverter",
    "mo-phong-sua-chua-sa": "Mô phỏng sửa chữa máy điều hòa SkyAir – chẩn đoán 9 bước, chu trình khi sự cố, A3, E4 – chấm điểm 29 tiêu chí",
    "mo-phong-vrf-toshiba": "Mô phỏng hệ thống VRF Toshiba Super MMS – hệ thống lạnh, điện, điều khiển",
    "mo-phong-dieu-khien-ai": "Mô phỏng hệ thống lạnh và hệ thống điều khiển AI-MLP máy điều hòa Inverter",
    "mo-phong-ac-inverter-for-ai": "MophongACInverterforAI – mô phỏng máy điều hòa Inverter phục vụ AI chẩn đoán",
}


def tim_inno() -> str | None:
    for p in (r"C:\Program Files (x86)\Inno Setup 6\ISCC.exe", r"C:\Program Files\Inno Setup 6\ISCC.exe"):
        if Path(p).exists():
            return p
    import os
    p = Path(os.environ.get("LOCALAPPDATA", "")) / "Programs" / "Inno Setup 6" / "ISCC.exe"
    if p.exists():
        return str(p)
    return shutil.which("iscc") or shutil.which("ISCC")


def chon_menu() -> tuple[list[str], str]:
    ds = list(GOI)
    print("\nCHỌN ỨNG DỤNG CẦN ĐÓNG GÓI")
    for i, k in enumerate(ds, 1):
        print(f"  {i}. {MO_TA.get(k, k)}   [{k}]")
    print(f"  {len(ds) + 1}. TẤT CẢ ({len(ds)} bộ cài)")
    print("  Có thể nhập nhiều số cách nhau bằng dấu phẩy, ví dụ: 6,7")
    while True:
        c = input("Lựa chọn: ").replace(" ", "")
        try:
            so = [int(x) for x in c.split(",") if x]
        except ValueError:
            continue
        if so == [len(ds) + 1]:
            chon = ds
            break
        if so and all(1 <= x <= len(ds) for x in so):
            chon = [ds[x - 1] for x in dict.fromkeys(so)]
            break
    while True:
        v = input("Phiên bản (ví dụ 1.0.0): ").strip()
        if v and all(p.isdigit() for p in v.split(".")) and 1 <= v.count(".") <= 3:
            return chon, v
        print("  Phiên bản gồm các số cách nhau bằng dấu chấm, ví dụ 1.2.0")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--goi", help="tên gói, nhiều gói cách nhau bằng dấu phẩy, hoặc tat-ca")
    ap.add_argument("--version")
    a = ap.parse_args()
    print("=" * 70)
    print(" ĐÓNG GÓI BỘ CÀI WINDOWS – PHẦN MỀM AGVC")
    print(" Trường Cao đẳng nghề An Giang – Khoa Điện – Bộ môn Điện lạnh")
    print("=" * 70)
    if sys.platform != "win32":
        sys.exit("Chương trình này chỉ chạy trên Windows.")
    if not tim_inno():
        sys.exit("\nCHƯA CÀI INNO SETUP 6.\n"
                 "Tải tại https://jrsoftware.org/isdl.php (bản innosetup-6.x.exe), cài đặt rồi chạy lại.\n"
                 "Hoặc mở PowerShell và gõ:  winget install JRSoftware.InnoSetup")
    if a.goi and a.version:
        chon = list(GOI) if a.goi == "tat-ca" else [g.strip() for g in a.goi.split(",")]
        sai = [g for g in chon if g not in GOI]
        if sai:
            sys.exit(f"Không có gói: {', '.join(sai)}. Các gói: {', '.join(GOI)}")
        version = a.version
    else:
        chon, version = chon_menu()

    print(f"\nSẽ đóng gói {len(chon)} bộ cài, phiên bản {version}: {', '.join(chon)}")
    print("Mỗi bộ cài mất khoảng 3–8 phút. Không tắt cửa sổ này.\n")
    ket_qua = []
    for i, goi in enumerate(chon):
        t0 = time.time()
        print(f"\n{'#' * 70}\n# [{i + 1}/{len(chon)}] {MO_TA.get(goi, goi)}\n{'#' * 70}")
        cmd = [sys.executable, str(HERE / "build.py"), "--version", version, "--target", "windows", "--goi", goi,
               "--skip-pip"]
        r = subprocess.run(cmd)
        exe = OUT / f"{GOI[goi]['tien_to']}_Setup_Windows_{version}.exe"
        ok = r.returncode == 0 and exe.exists()
        ket_qua.append((goi, ok, exe, time.time() - t0))

    print(f"\n{'=' * 70}\n KẾT QUẢ\n{'=' * 70}")
    for goi, ok, exe, tg in ket_qua:
        print(f"  {'OK ' if ok else 'LỖI'}  {MO_TA.get(goi, goi):45s} {tg / 60:4.1f} phút  {exe.name if ok else ''}")
    print(f"\nCác file cài đặt nằm trong thư mục:\n  {OUT}")
    if any(ok for _, ok, _, _ in ket_qua):
        try:
            subprocess.Popen(["explorer", str(OUT)])
        except OSError:
            pass
    if not all(ok for _, ok, _, _ in ket_qua):
        sys.exit(1)


if __name__ == "__main__":
    main()
