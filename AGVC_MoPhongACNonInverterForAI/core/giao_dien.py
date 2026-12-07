"""Dữ liệu cho giao diện mô phỏng thời gian thực (component hai chiều st.components.v2) – app MophongACNonInverterforAI.

Python lập bảng trạng thái xác lập của máy (theo nhiệt độ gió hồi, ngoài trời, tốc độ quạt dàn lạnh) và thông số
phòng; JavaScript trong trình duyệt chạy mô phỏng theo thời gian: remote, bo mạch dàn lạnh (thermostat, trễ 3 phút,
chống đóng băng, hẹn giờ, Sleep, Turbo, Dry), OLP máy nén, quá độ áp suất khi khởi động/dừng, nhiệt – ẩm phòng.
"""
from __future__ import annotations

import math
import re
from pathlib import Path

from .mo_hinh import (MayMono, QUAT_LANH, LUOI_TP, LUOI_TN, LUOI_Q, LUOI_GIO, RPM_QUAT_LANH, RPM_QUAT_NONG,
                      P_QUAT_LANH, P_QUAT_NONG, RHO_KK)
from .tinh_chat import he_so, vom_bao_hoa

_TPL = (Path(__file__).parent / "mono_template.html").read_text(encoding="utf-8")
CSS = re.search(r"<style>(.*?)</style>", _TPL, re.S).group(1)
JS = re.search(r"<script>(.*?)</script>", _TPL, re.S).group(1)
# 🏠 Mô phỏng vận hành (không gian điều hòa): luồng gió, nhiệt độ trong phòng (CFD 2D lấy từ app AGVC_MoPhongTinhNhietLuong)
JS += "\n" + (Path(__file__).parent / "khong_gian.js").read_text(encoding="utf-8")

THANG_DONG_HO = {"R32": (350, 800), "R410A": (350, 800), "R22": (150, 500)}   # psi
THANG_BAR = {"R32": 45, "R410A": 45, "R22": 30}
TU_MAY_NEN = {9000: 25, 12000: 30, 18000: 40, 24000: 45}     # µF
TU_QUAT = {9000: 1.5, 12000: 2.0, 18000: 2.5, 24000: 3.0}    # µF
CACH_NHIET = {"Tốt": 0.005, "Trung bình": 0.007, "Kém": 0.011}   # kW/K trên 1 m² sàn


def w_bao_hoa(T: float) -> float:
    p = 610.94 * math.exp(17.625 * T / (T + 243.04))
    return 0.622 * p / (101325 - p)


def thong_so_phong(dien_tich: float, so_nguoi: int, cach_nhiet: str, nang: bool, tn_max: float, bien_thien: bool,
                   t_dau: float, rh_dau: float, gio_dau: float) -> dict:
    """Mô hình phòng 2 nút nhiệt (không khí + đồ đạc, kết cấu) và 1 nút ẩm."""
    A = dien_tich
    V = A * 3.0
    return dict(
        dien_tich=float(A), so_nguoi=int(so_nguoi), UA=A * CACH_NHIET[cach_nhiet], UA_m=A * 0.010, C_a=V * 1.2 * 1.005 * 5, C_m=A * 40.0,
        q_trong=0.075 * so_nguoi + 0.10, q_nang=0.020 * A if nang else 0.0,
        M_am=V * 1.2 * 3, g_am=so_nguoi * 0.055 / 2450 + 5e-6, m_inf=V * 1.2 * 1.0 / 3600,
        w_ngoai=w_bao_hoa(tn_max - 3) * 0.62, tn_max=tn_max, bien_thien=bool(bien_thien), bien_do=8.0,
        t_dau=t_dau, rh_dau=rh_dau, gio_dau=gio_dau,
    )


def du_lieu(may: MayMono, luoi: dict, phong: dict, su_co: dict, vi_sai: float, an: bool, nen: str,
            don_vi: str, reset: int, luoi_tay: dict | None = None) -> dict:
    btu = may.btu
    return dict(
        cfg=dict(mc=may.ten_mc, btu_txt=f"{btu:,} BTU/h".replace(",", "."), kw=may.Qo_dm, ong_mao=list(may.ong_mao),
                 I_dm=may.I_dm, W_dm=may.W_dm, T2_dm=may.T2_dm, m_dm=may.m_dm, rpm_n=RPM_QUAT_NONG, rpm_l=RPM_QUAT_LANH,
                 p_qn=P_QUAT_NONG * btu / 12000, p_ql=P_QUAT_LANH * btu / 12000, quat=QUAT_LANH,
                 m_gio=may.V_lanh * RHO_KK, c_nong=may.C_nong, tu_nen=TU_MAY_NEN.get(btu, 30),
                 tu_quat=TU_QUAT.get(btu, 2.0)),
        G=dict(tp=LUOI_TP, tn=LUOI_TN, qf=LUOI_GIO, f=luoi), G2=luoi_tay,
        tc={k: v for k, v in he_so(may.mc.fl).items() if k != "rv" and k != "rl" and k != "dhis"},
        vom=dict(zip(("h", "P"), vom_bao_hoa(may.mc.fl))),
        phong=phong,
        sc=dict(tu=su_co.get("tu_may_nen", 0.0),
                quat_nong=su_co.get("quat_nong", 100.0) * su_co.get("dc_quat_nong", 100.0) / 100,   # tốc độ quạt dàn nóng thực
                tu_qn=su_co.get("quat_nong", 100.0), dc_qn=su_co.get("dc_quat_nong", 100.0),
                quat_lanh=su_co.get("quat_lanh", 100.0), ban_lanh=su_co.get("ban_dan_lanh", 0.0),
                ban_loc=su_co.get("ban_loc", 0.0), ban_ls=su_co.get("ban_long_soc", 0.0),
                ban_nong=0.0 if an else su_co.get("ban_dan_nong", 0.0),
                dai_ong_mao=su_co.get("dai_ong_mao", 100.0), quan_gio=su_co.get("quan_gio", 0.0)),
        vs=float(vi_sai), an=bool(an), nen=nen, dv=don_vi, reset=int(reset),
        thang=list(THANG_DONG_HO.get(may.ten_mc, (350, 800))), thang_bar=THANG_BAR.get(may.ten_mc, 45),
    )
