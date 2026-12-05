"""Tạo HTML sơ đồ hoạt cảnh từ kết quả mô hình."""
from __future__ import annotations

import json
from pathlib import Path

from .mo_hinh import KetQua, ThongSo, P_ATM, XUNG_MAX, XUNG_CHET
from .nhat_ky import tom_tat_remote

_TEMPLATE = (Path(__file__).parent / "so_do_template.html").read_text(encoding="utf-8")

RPM_QUAT_NONG = 850      # v/ph tại 100 %
RPM_QUAT_LANH = 1150

THANG_DONG_HO = {        # (thang áp thấp, thang áp cao) – psi
    "R32": (350, 800), "R410A": (350, 800), "R22": (150, 500),
}


def psi(P):
    return (P - P_ATM) / 6894.757


def bar(P):
    return (P - P_ATM) / 1e5


def du_lieu(kq: KetQua, ts: ThongSo, m_dm: float, an_nguyen_nhan: bool = False, nen: str = "trang",
            xem: str = "he_thong") -> dict:
    d = kq.diem
    dT = max(ts.t_phong - kq.Te, 0.01)
    phi = min(0.98, max(kq.SH, 0) / dT) ** 1.5 if kq.SH > 0 else 0.0
    thap, cao = THANG_DONG_HO.get(kq.moi_chat, (350, 800))
    x4 = d["4"].x if d["4"].x is not None else 0.0
    return {
        "chay": kq.dang_chay, "ngat": kq.ngat, "moi_chat": kq.moi_chat,
        "cong_suat": f"{ts.cong_suat_btu:,} BTU/h".replace(",", "."),
        "hz": ts.tan_so if kq.dang_chay else 0, "I": kq.I, "W": kq.W,
        "q_nong": ts.quat_nong, "q_lanh": ts.quat_lanh,
        "rpm_nong": RPM_QUAT_NONG * ts.quat_nong / 100,
        "rpm_lanh": RPM_QUAT_LANH * ts.quat_lanh / 100,
        # cảm biến TH ngoài trời đặt ở cửa gió vào dàn nóng: quẩn gió nóng làm nó đọc cao hơn nhiệt độ ngoài trời thật
        "t_ngoai": kq.t_gio_vao_dn if kq.t_gio_vao_dn else ts.t_ngoai, "t_phong": ts.t_phong,
        "t_nong_ra": kq.t_gio_nong_ra, "t_lanh_ra": kq.t_gio_lanh_ra,
        "pe_psi": psi(kq.Pe), "pc_psi": psi(kq.Pc), "pe_bar": bar(kq.Pe), "pc_bar": bar(kq.Pc),
        "thang_thap": thap, "thang_cao": cao,
        "Te": kq.Te, "Tc": kq.Tc,
        "T1": d["1"].T, "T2": d["2"].T, "T3": d["3"].T, "T4": d["4"].T,
        "SH": kq.SH, "SC": kq.SC, "x3": kq.x_vao_van, "x1": kq.x_ra_dan_lanh, "x4": x4,
        "mo": kq.do_mo_van, "xung": kq.xung, "xung_max": XUNG_MAX, "xung_chet": XUNG_CHET, "phi": phi,
        "m_rel": kq.m / m_dm if m_dm > 0 else 0, "nghet": ts.nghet_tiet_luu / 100,
        "an": an_nguyen_nhan, "nen": nen,
        "che_do": kq.che_do_eev, "sh_dat": kq.sh_dat, "td_bv": kq.td_bao_ve, "sat": kq.van_bao_hoa,
        "che_do_ht": kq.che_do_ht, "t_dat": kq.t_dat, "tt_ht": kq.trang_thai_ht,
        "rm": tom_tat_remote(ts) if kq.che_do_ht == "auto" else "",
        "Qo": kq.Qo, "xem": "md" if xem == "mach_dien" else "sd",
    }


def tao_html(kq: KetQua, ts: ThongSo, m_dm: float, an_nguyen_nhan: bool = False,
             nen: str = "trang", xem: str = "he_thong") -> str:
    """an_nguyen_nhan=True: chế độ kiểm tra, không hiển thị chữ nêu nguyên nhân sự cố.
    nen: "den" (nền đen) hoặc "trang" (nền trắng).
    xem: "he_thong" (sơ đồ hệ thống lạnh) hoặc "mach_dien" (sơ đồ mạch điện)."""
    du = du_lieu(kq, ts, m_dm, an_nguyen_nhan, nen, xem)
    return _TEMPLATE.replace("__DATA__", json.dumps(du, ensure_ascii=False))
