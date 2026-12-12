"""Mô phỏng THEO THỜI GIAN máy điều hòa Inverter (component hai chiều st.components.v2).

Python lập bảng trạng thái xác lập của hệ thống (van EEV tự động) trên lưới: tốc độ quạt dàn lạnh, tần số máy nén,
nhiệt độ ngoài trời, nhiệt độ gió hồi. JavaScript trong trình duyệt chạy mô phỏng theo thời gian: remote, bo mạch
dàn lạnh (đặt nhiệt độ, thermo-OFF, trễ 3 phút, Sleep, Turbo, ECO, Dry, hẹn giờ), bo mạch dàn nóng (đổi tần số có
giới hạn tốc độ tăng/giảm, khởi động mềm, bảo vệ áp thấp, áp cao, nhiệt độ đầu đẩy), van EEV, quạt DC, phòng nhiệt – ẩm.
"""
from __future__ import annotations

import math
import re
from dataclasses import replace
from pathlib import Path

from .mo_hinh import (HeThongLanh, ThongSo, MOI_CHAT, RHO_KK, he_so_gio_lanh, XUNG_MAX, XUNG_CHO, TD_BAO_VE, TD_DK_MD,
                      F_MIN_AUTO, F_MAX_AUTO, F_MAX_ECO, F_MAX_DRY, QL_DRY, QL_THERMO_OFF, QUAT_RM, DT_MAX, DT_TAT,
                      SLEEP_DT, SH_DAT_MD)
from .tinh_chat import he_so, vom_bao_hoa

_TPL = (Path(__file__).parent / "thoi_gian_template.html").read_text(encoding="utf-8")
CSS = re.search(r"<style>(.*?)</style>", _TPL, re.S).group(1)
JS = re.search(r"<script>(.*?)</script>", _TPL, re.S).group(1)
# 🏠 Mô phỏng vận hành (không gian điều hòa): luồng gió, nhiệt độ trong phòng (CFD 2D lấy từ app AGVC_MoPhongTinhNhietLuong,
# qua app MophongACNonInverterforAI)
JS += "\n" + (Path(__file__).parent / "khong_gian.js").read_text(encoding="utf-8")

# Lưới trạng thái xác lập
LUOI_QL = [40.0, 100.0]                          # % tốc độ quạt dàn lạnh
LUOI_F = [20.0, 40.0, 60.0, 80.0, 100.0]         # Hz
LUOI_TN = [24.0, 34.0, 44.0]                     # °C ngoài trời
LUOI_TP = [16.0, 21.0, 26.0, 31.0, 36.0]         # °C gió hồi
LUOI_X = [30.0, 60.0, 100.0, 150.0, 200.0, 250.0, 300.0, 375.0, 450.0]   # xung EEV (chế độ Manual, van đặt tay)
TRUONG = ["Te", "Tc", "SH", "SC", "x3", "x1", "m", "Qo", "W", "I", "T2", "phi", "xung", "lp", "vuot"]
SO_DIEM = len(LUOI_QL) * len(LUOI_F) * len(LUOI_TN) * len(LUOI_TP)

RPM_QUAT_NONG, RPM_QUAT_LANH = 850, 1150         # v/ph ở 100 %
P_QUAT_NONG, P_QUAT_LANH = 0.040, 0.025          # kW quạt DC ở 100 % (máy 12.000 BTU/h)
THANG_DONG_HO = {"R32": (350, 800), "R410A": (350, 800), "R22": (150, 500)}   # psi
THANG_BAR = {"R32": 45, "R410A": 45, "R22": 30}
CACH_NHIET = {"Tốt": 0.005, "Trung bình": 0.007, "Kém": 0.011}   # kW/K trên 1 m² sàn
SU_CO_LUOI = ("luong_gas", "ban_dan_nong", "ban_dan_lanh", "ban_loc", "ban_long_soc", "nghet_tiet_luu", "may_nen_yeu", "eev_ket",
              "quat_nong", "quat_lanh", "quan_gio")


def quat_nong_auto(f: float, tn: float, gioi_han: float, quan_gio: float = 0.0) -> float:
    return HeThongLanh.quat_nong_auto(ThongSo(t_ngoai=tn, quat_nong=gioi_han, quan_gio=quan_gio), f)


def _co_so(mc: str, btu: int, su_co: dict) -> ThongSo:
    return ThongSo(moi_chat=mc, cong_suat_btu=int(btu), che_do_eev="auto", sh_dat=SH_DAT_MD, td_dk=TD_DK_MD,
                   **{k: float(su_co.get(k, getattr(ThongSo, k))) for k in SU_CO_LUOI if k not in ("quat_nong", "quat_lanh")})


def _hang(ht: HeThongLanh, base: ThongSo, ql: float, f: float, gh_qn: float, gh_ql: float) -> list:
    """Một hàng của bảng (quạt DL, tần số cố định): các điểm theo (t ngoài, t gió hồi) – danh sách dict theo TRUONG."""
    kq = []
    for tn in LUOI_TN:
        z = None
        hang = []
        for tp in LUOI_TP:
            ts = replace(base, tan_so=f, t_ngoai=tn, t_phong=tp, quat_lanh=min(ql, gh_ql),
                         quat_nong=quat_nong_auto(f, tn, gh_qn, base.quan_gio))
            try:
                k = ht._tinh_auto(ts, z_doan=z)
            except Exception:                                    # noqa: BLE001 – điểm không giải được
                k = None
            if k is not None and k.z:
                z = k.z
            hang.append((tp, k))
        # điểm rơ-le áp thấp ngắt / không giải được: mượn giá trị điểm chạy gần nhất cùng hàng
        chay = [(tp, k) for tp, k in hang if k is not None and k.dang_chay]
        for tp, k in hang:
            lp = 0.0
            if k is None or not k.dang_chay:
                lp = 1.0
                k = min(chay, key=lambda a: abs(a[0] - tp))[1] if chay else None
            if k is None:                                         # cả hàng ngắt LP
                kq.append({key: {"lp": 1.0, "Te": -25.0, "Tc": tn, "x1": 1.0, "SH": 20.0}.get(key, 0.0) for key in TRUONG})
                continue
            dT = max(tp - k.Te, 0.01)
            phi = min(0.98, max(k.SH, 0) / dT) ** 1.5 if k.SH > 0 else 0.0
            v = dict(Te=k.Te, Tc=k.Tc, SH=k.SH, SC=k.SC, x3=k.x_vao_van, x1=k.x_ra_dan_lanh, m=k.m, Qo=k.Qo,
                     W=k.W, I=k.I, T2=k.T_day, phi=phi, xung=k.xung, lp=lp, vuot=1.0 if k.vuot_mien else 0.0)
            kq.append({key: round(float(v[key]), 5) for key in TRUONG})
    return kq


LUOI_QL_TAY = [20.0, 40.0, 70.0, 100.0]          # % quạt dàn lạnh (Chế độ Manual: quạt chỉnh tay xuống tới 20 %)


def lap_luoi_tay(ht: HeThongLanh, btu: int, su_co: dict, tn: float, tp: float, eev_tay: bool = True,
                 qn: float | None = None) -> dict:
    """Chế độ Manual: bảng trạng thái xác lập tại nhiệt độ ngoài trời tn, gió vào dàn lạnh tp cố định, theo
    (quạt DL, tần số, số xung EEV). su_co: tình trạng thiết bị (đã gồm độ bẩn hai dàn đặt ở Chế độ Manual).
    eev_tay=False: van EEV Auto – một điểm theo số xung, cột xung là số xung bo mạch chọn.
    qn: tốc độ quạt dàn nóng đặt tay (%); None = Auto theo tần số, nhiệt độ ngoài trời.
    Điểm rơ-le áp thấp ngắt: mượn điểm chạy gần nhất, đánh dấu lp = 1."""
    base = _co_so(ht.mc, btu, su_co)
    gh_qn, gh_ql = float(su_co.get("quat_nong", 100.0)), float(su_co.get("quat_lanh", 100.0))
    ds_x = LUOI_X if eev_tay else [0.0]
    out = {k: [] for k in TRUONG}
    for ql in LUOI_QL_TAY:
        for f in LUOI_F:
            q_n = min(qn, gh_qn) if qn is not None else quat_nong_auto(f, tn, gh_qn, base.quan_gio)
            hang, z = [], None
            for x in reversed(ds_x):                            # từ van mở lớn về nhỏ: nghiệm trước làm điểm khởi động
                ts = replace(base, che_do_eev="manual" if eev_tay else "auto", xung_eev=x, tan_so=f, t_ngoai=tn,
                             t_phong=tp, quat_lanh=min(ql, gh_ql), quat_nong=q_n)
                try:
                    k = ht._tinh_co_dinh(ts, z_doan=z) if eev_tay else ht._tinh_auto(ts)
                except Exception:                                # noqa: BLE001 – điểm không giải được
                    k = None
                if k is not None and k.dang_chay and k.z:
                    z = k.z
                hang.append((x, k))
            hang.reverse()
            chay = [(x, k) for x, k in hang if k is not None and k.dang_chay]
            for x, k in hang:
                lp = 0.0
                if k is None or not k.dang_chay:
                    lp = 1.0
                    k = min(chay, key=lambda a: abs(a[0] - x))[1] if chay else None
                if k is None:
                    v = {"lp": 1.0, "Te": -25.0, "Tc": tn, "x1": 1.0, "SH": 20.0, "xung": x}
                    for key in TRUONG:
                        out[key].append(v.get(key, 0.0))
                    continue
                dT = max(tp - k.Te, 0.01)
                phi = min(0.98, max(k.SH, 0) / dT) ** 1.5 if k.SH > 0 else 0.0
                v = dict(Te=k.Te, Tc=k.Tc, SH=k.SH, SC=k.SC, x3=k.x_vao_van, x1=k.x_ra_dan_lanh, m=k.m, Qo=k.Qo,
                         W=k.W, I=k.I, T2=k.T_day, phi=phi, xung=x if eev_tay else k.xung, lp=lp,
                         vuot=1.0 if k.vuot_mien else 0.0)
                for key in TRUONG:
                    out[key].append(round(float(v[key]), 5))
    return dict(tn=tn, tp=tp, q=LUOI_QL_TAY, f=LUOI_F, x=ds_x, v=out)


_HT_TIEN_TRINH = {}


def _hang_tien_trinh(mc: str, btu: int, su_co: dict, ql: float, f: float) -> list:
    """Chạy trong tiến trình con: mỗi tiến trình hiệu chỉnh mô hình một lần."""
    ht = _HT_TIEN_TRINH.get((mc, btu))
    if ht is None:
        ht = _HT_TIEN_TRINH[(mc, btu)] = HeThongLanh(mc, btu)
    return _hang(ht, _co_so(mc, btu, su_co), ql, f, float(su_co.get("quat_nong", 100.0)), float(su_co.get("quat_lanh", 100.0)))


def lap_luoi(ht: HeThongLanh, btu: int, su_co: dict, song_song: bool = False) -> dict:
    """Bảng trạng thái xác lập (EEV Auto) theo (quạt DL, tần số, t ngoài, t gió hồi). su_co: các mức sự cố.
    song_song=True: chia các hàng (quạt DL, tần số) cho nhiều tiến trình (máy nhiều nhân nhanh hơn nhiều lần);
    lỗi tiến trình thì tự tính tuần tự."""
    viec = [(ql, f) for ql in LUOI_QL for f in LUOI_F]
    hang = None
    if song_song:
        import multiprocessing
        import os
        import sys
        n = min(len(viec), max(1, (os.cpu_count() or 1)))
        if getattr(sys, "frozen", False) and os.environ.get("AGVC_SONG_SONG") != "1":
            n = 1                                                # bản đóng gói chưa bật freeze_support: tính tuần tự
        if n > 1:
            try:
                from concurrent.futures import ProcessPoolExecutor
                with ProcessPoolExecutor(max_workers=n, mp_context=multiprocessing.get_context("spawn")) as ex:
                    hang = list(ex.map(_hang_tien_trinh, [ht.mc] * len(viec), [int(btu)] * len(viec),
                                       [dict(su_co)] * len(viec), [a for a, _ in viec], [b for _, b in viec]))
            except Exception:                                    # noqa: BLE001 – không tạo được tiến trình con
                hang = None
    if hang is None:
        base = _co_so(ht.mc, btu, su_co)
        gh_qn, gh_ql = float(su_co.get("quat_nong", 100.0)), float(su_co.get("quat_lanh", 100.0))
        hang = [_hang(ht, base, ql, f, gh_qn, gh_ql) for ql, f in viec]
    out = {k: [] for k in TRUONG}
    for h in hang:
        for v in h:
            for k in TRUONG:
                out[k].append(v[k])
    return out


def thong_so_phong(dien_tich: float, so_nguoi: int, cach_nhiet: str, nang: bool, tn_max: float, bien_thien: bool,
                   t_dau: float, rh_dau: float, gio_dau: float) -> dict:
    """Mô hình phòng 2 nút nhiệt (không khí + đồ đạc, kết cấu) và 1 nút ẩm."""
    A = dien_tich
    V = A * 3.0
    p = 610.94 * math.exp(17.625 * (tn_max - 3) / (tn_max - 3 + 243.04))
    return dict(
        dien_tich=float(A), so_nguoi=int(so_nguoi), UA=A * CACH_NHIET[cach_nhiet], UA_m=A * 0.010, C_a=V * 1.2 * 1.005 * 5, C_m=A * 40.0,
        q_trong=0.075 * so_nguoi + 0.10, q_nang=0.020 * A if nang else 0.0,
        M_am=V * 1.2 * 3, g_am=so_nguoi * 0.055 / 2450 + 5e-6, m_inf=V * 1.2 * 1.0 / 3600,
        w_ngoai=0.622 * p / (101325 - p) * 0.62, tn_max=tn_max, bien_thien=bool(bien_thien), bien_do=8.0,
        t_dau=t_dau, rh_dau=rh_dau, gio_dau=gio_dau,
    )


def du_lieu(ht: HeThongLanh, kq_dm, luoi: dict, phong: dict, su_co: dict, an: bool, nen: str, don_vi: str,
            reset: int, btu: int, luoi_tay: dict | None = None) -> dict:
    k = btu / 12000
    mc = MOI_CHAT[ht.mc]
    # lưu lượng gió qua dàn lạnh (cùng tốc độ quạt) giảm theo độ bẩn lưới lọc, dàn lạnh, lồng sóc như mô hình xác lập;
    # gió nghẽn ở cùng tốc độ thì quạt tốn ít điện hơn: điện năng quạt × (0,6 + 0,4 · hệ số gió)
    kg = he_so_gio_lanh(float(su_co.get("ban_loc", 0.0)), float(su_co.get("ban_dan_lanh", 0.0)),
                        float(su_co.get("ban_long_soc", 0.0)))
    return dict(
        cfg=dict(mc=ht.mc, btu_txt=f"{btu:,} BTU/h".replace(",", "."), kw=ht.Qo_dm,
                 I_dm=kq_dm.I, W_dm=kq_dm.W, T2_dm=kq_dm.T_day, m_dm=ht.m_dm, rpm_n=RPM_QUAT_NONG, rpm_l=RPM_QUAT_LANH,
                 p_qn=P_QUAT_NONG * k, p_ql=P_QUAT_LANH * k * (0.6 + 0.4 * kg), c_nong=ht.C_nong,
                 m_gio=ht.V_lanh * RHO_KK * kg, kg=kg,
                 f_min=F_MIN_AUTO, f_max=F_MAX_AUTO, f_eco=F_MAX_ECO, f_dry=F_MAX_DRY, ql_rm=QUAT_RM, ql_dry=QL_DRY,
                 ql_off=QL_THERMO_OFF, dt_max=DT_MAX, dt_tat=DT_TAT, sleep_dt=SLEEP_DT, xung_max=XUNG_MAX,
                 xung_cho=XUNG_CHO, td_bv=TD_BAO_VE, hp=mc["hp_trip"], lp=mc["lp_trip"]),
        G=dict(q=LUOI_QL, f=LUOI_F, tn=LUOI_TN, tp=LUOI_TP, v=luoi), G2=luoi_tay,
        tc={kk: v for kk, v in he_so(ht.fl).items() if kk not in ("rv", "rl", "dhis")},
        vom=dict(zip(("h", "P"), vom_bao_hoa(ht.fl))),
        phong=phong,
        sc=dict(quat_nong=float(su_co.get("quat_nong", 100.0)), quat_lanh=float(su_co.get("quat_lanh", 100.0)),
                quan_gio=float(su_co.get("quan_gio", 0.0))),
        ban=dict(bl=0.0 if an else float(su_co.get("ban_dan_lanh", 0.0)), bn=0.0 if an else float(su_co.get("ban_dan_nong", 0.0))),
        an=bool(an), nen=nen, dv=don_vi, reset=int(reset),
        thang=list(THANG_DONG_HO.get(ht.mc, (350, 800))), thang_bar=THANG_BAR.get(ht.mc, 45),
    )


def luoi_chuan(mc: str, btu: int) -> dict | None:
    """Bảng trạng thái xác lập của máy chuẩn (không sự cố) đã lập sẵn – mở app không phải chờ."""
    try:
        from .luoi_chuan import LUOI
    except ImportError:
        return None
    s = LUOI.get(f"{mc}|{int(btu)}")
    if not s:
        return None
    import json
    return json.loads(s)
