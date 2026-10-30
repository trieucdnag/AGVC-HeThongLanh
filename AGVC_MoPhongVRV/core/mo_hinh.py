"""Lời giải tựa ổn định phía môi chất của hệ VRV thu hồi nhiệt 3 ống (R410A).

Hai áp suất: hút (nhiệt độ bão hòa Te) và đẩy (Tc). Các bộ phận:
  - Máy nén inverter của từng mô-đun dàn nóng.
  - Dàn lạnh làm lạnh (bay hơi ở Te + tổn thất ống hút) – nối ống hút qua hộp BS, EEV giữ độ quá nhiệt SH.
  - Dàn lạnh sưởi (ngưng tụ ở Tc − tổn thất ống gas cao/hạ áp) – nhận hơi nóng qua hộp BS, EEV giữ độ quá lạnh SC.
  - Dàn trao đổi nhiệt dàn nóng: làm việc như dàn ngưng (vai trò "ngung") hoặc dàn bay hơi (vai trò "bay_hoi").
Cân bằng: lưu lượng máy nén = tổng lưu lượng qua các dàn ngưng = tổng lưu lượng qua các dàn bay hơi.
Đơn vị: °C, kW, kg/s, kJ/kg.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np
from scipy.optimize import fsolve

from . import tinh_chat as tc
from .thiet_bi import PHONG, DAN_NONG

DT_ONG_HUT = 1.5        # K, tổn thất áp ống hút (quy ra nhiệt độ bão hòa)
DT_ONG_DAY = 1.0        # K, tổn thất áp ống gas cao áp tới dàn sưởi
SC_DAN_NONG = 8.0       # K, quá lạnh sau dàn nóng + bộ quá lạnh
TON_THAT_NEN = 0.08
V_QUET = {0: 14 / 30 * 0.0166 / 90, 1: 16 / 30 * 0.0166 / 90}     # m³/vòng mỗi máy nén
F_MIN, F_MAX = 20.0, 110.0
BP_MAX = 0.9            # độ mở tối đa van bypass gas nóng (tỉ lệ lưu lượng)
UA_DN, C_DN = 20.0, 16.0          # kW/K, dàn nóng (2 mô-đun, quạt 100 %)


def eta_v(pr: float) -> float:
    return max(0.3, 0.96 - 0.012 * pr)


def eta_s(pr: float) -> float:
    return min(0.72, max(0.5, 0.72 - 0.008 * (pr - 2.8) ** 2))


def phi_qn(r: float) -> float:
    r = min(max(r, 0.0), 1.0)
    return 1 - 0.3 * r - 0.7 * r ** 4


def psi_ql(r: float) -> float:
    """Tỉ lệ năng suất dàn sưởi còn lại khi một phần dàn dùng để quá lạnh (r = SC/ΔT)."""
    r = min(max(r, 0.0), 1.0)
    return 1 - 0.45 * r - 0.5 * r ** 3


@dataclass
class ThongSoDan:
    q_lanh: float
    q_suoi: float
    k_lanh: float       # kW/K ở quạt H (εC tương đương, gồm cả ẩn nhiệt)
    k_suoi: float
    m_max: float        # kg/s, EEV mở 100 % (2000 xung)


def _tao_thong_so():
    ds = {}
    for p in PHONG:
        if p.kieu_dan.gio_tuoi:
            k_l = p.q_lanh / (33.0 - 7.5) / phi_qn(5 / 25.5)
            k_h = p.q_suoi / (45.0 - 0.0) / psi_ql(5 / 45)
        else:
            k_l = p.q_lanh / (27.0 - 7.5) / phi_qn(5 / 19.5)
            k_h = p.q_suoi / (45.0 - 20.0) / psi_ql(5 / 25)
        m = p.q_lanh / 160.0
        ds[p.so] = ThongSoDan(p.q_lanh, p.q_suoi, k_l, k_h, 1.6 * m)
    return ds


TS = _tao_thong_so()


@dataclass
class TrangThaiDan:
    """Lệnh và điều kiện của một dàn lạnh ở bước tính hiện tại."""
    vai_tro: str            # "lanh" | "suoi" | "nghi" | "lanh_nghi" (thermo-off làm lạnh) | "suoi_nghi"
    T_vao: float            # nhiệt độ gió vào dàn (gió hồi hoặc gió ngoài với dàn gió tươi)
    quat: float             # 0–1 hệ số lưu lượng gió
    sh_dat: float = 5.0
    sc_dat: float = 5.0
    q_yc: float | None = None     # kW, năng suất yêu cầu (dàn gió tươi điều chỉnh EEV theo nhiệt độ gió cấp)
    m_max_hs: float = 1.0         # hệ số năng suất EEV (sự cố kẹt)
    eev_mo_cuong_buc: float = 0.0  # 0–1: EEV bị kẹt mở / mở cưỡng bức khi hồi dầu
    co_hoi_nong: bool = True       # hộp BS cấp được hơi nóng (sự cố van BS kẹt)


def _dan_lanh_bay_hoi(s: ThongSoDan, t: TrangThaiDan, te_i: float, h_long: float, x_long: float, hs_ct: float):
    """Dàn lạnh làm lạnh. Trả về (Q, m, h_ra, SH, x_ra, độ mở EEV 0–1)."""
    dT = t.T_vao - te_i
    hv, hl = tc.h_v(te_i), tc.h_l(te_i)
    cp = tc.cp_hut(te_i)
    dh0 = max(hv - h_long, 5.0)
    fan = max(t.quat, 0.05)
    Q0 = s.k_lanh * fan ** 0.7 * hs_ct * max(dT, 0.0)
    m_cap = s.m_max * t.m_max_hs * (1 - x_long) ** 2
    if t.vai_tro == "lanh_nghi":
        # thermo-off: EEV đóng; nếu EEV kẹt mở thì môi chất vẫn qua dàn
        m = s.m_max * t.eev_mo_cuong_buc * (1 - x_long) ** 2
        if m <= 1e-6 or Q0 <= 0:
            return 0.0, 0.0, hv, 0.0, 1.0, 0.0
        Q = min(Q0, m * dh0)
        h = h_long + Q / m
        return Q, m, h, max(0.0, (h - hv) / cp), min(1.0, (h - hl) / (hv - hl)), t.eev_mo_cuong_buc
    if Q0 <= 0 or dT <= 0.3:
        return 0.0, 0.0, hv, 0.0, 1.0, 0.0
    sh = min(t.sh_dat, 0.9 * dT)
    Q = Q0 * phi_qn(sh / dT)
    if t.q_yc is not None:
        Q = min(Q, t.q_yc)
    m = Q / (dh0 + cp * sh)
    m_ep = s.m_max * t.eev_mo_cuong_buc * (1 - x_long) ** 2
    if m_ep > m:                     # EEV kẹt mở / hồi dầu: lỏng dư, hơi ra ẩm
        m = min(m_ep, 2 * Q0 / dh0)
        Q = min(Q0, m * dh0)
        h = h_long + Q / m
        x = min(1.0, (h - hl) / (hv - hl))
        return Q, m, h, 0.0, x, max(t.eev_mo_cuong_buc, m / max(m_cap, 1e-9))
    if m <= m_cap:
        return Q, m, hv + cp * sh, sh, 1.0, m / max(m_cap, 1e-9)
    # EEV mở hết vẫn thiếu lỏng: tìm SH
    m = m_cap
    lo, hi = sh, 0.97 * dT
    for _ in range(24):
        x_ = 0.5 * (lo + hi)
        if m * (dh0 + cp * x_) - Q0 * phi_qn(x_ / dT) > 0:
            hi = x_
        else:
            lo = x_
    sh = 0.5 * (lo + hi)
    Q = m * (dh0 + cp * sh)
    return Q, m, hv + cp * sh, sh, 1.0, 1.0


def _dan_lanh_ngung(s: ThongSoDan, t: TrangThaiDan, tc_i: float, h_vao: float):
    """Dàn lạnh sưởi (ngưng tụ). Trả về (Q, m, h_ra, SC, độ mở EEV)."""
    if not t.co_hoi_nong:
        return 0.0, 0.0, tc.h_l(tc_i), 0.0, 0.0
    dT = tc_i - t.T_vao
    fan = max(t.quat, 0.03)
    if dT <= 0.5:
        return 0.0, 0.0, tc.h_l(tc_i), 0.0, 0.0
    Q0 = s.k_suoi * fan ** 0.7 * dT
    if t.vai_tro == "suoi_nghi":
        # thermo-off sưởi: EEV hé mở để lỏng không đọng trong dàn
        sc = 0.8 * dT
        Q = 0.6 * Q0 * psi_ql(sc / dT) * 0.15
        hl = tc.h_l(tc_i - sc)
        m = Q / max(h_vao - hl, 50.0)
        return Q, m, hl, sc, 0.08
    sc = min(t.sc_dat, 0.9 * dT)
    Q = Q0 * psi_ql(sc / dT)
    if t.q_yc is not None:
        Q = min(Q, t.q_yc)
    hl = tc.h_l(tc_i - sc)
    m = Q / max(h_vao - hl, 50.0)
    m_cap = s.m_max * t.m_max_hs * 1.4
    if m > m_cap:            # EEV không đủ mở (kẹt đóng): lỏng đọng trong dàn, quá lạnh lớn
        m = m_cap
        lo, hi = sc, 0.97 * dT
        for _ in range(24):
            x_ = 0.5 * (lo + hi)
            hl_ = tc.h_l(tc_i - x_)
            if m * (h_vao - hl_) - Q0 * psi_ql(x_ / dT) > 0:
                hi = x_
            else:
                lo = x_
        sc = 0.5 * (lo + hi)
        hl = tc.h_l(tc_i - sc)
        Q = m * (h_vao - hl)
        return Q, m, hl, sc, 1.0
    return Q, m, hl, sc, m / m_cap


@dataclass
class DieuKienHe:
    f: tuple                    # tần số từng máy nén (0 = dừng)
    vai_tro_dn: str             # "ngung" | "bay_hoi"
    quat_dn: float              # 0–1
    dan_dn: tuple               # (hệ số mô-đun 1, mô-đun 2) diện tích dàn nóng tham gia (0 hoặc 1)
    T_ngoai: float
    dan: dict                   # so -> TrangThaiDan
    k_ban_dn: float = 1.0
    x_long_them: float = 0.0    # hơi lẫn đường lỏng do thiếu gas
    sc_dn_them: float = 0.0     # K quá lạnh thêm do dư gas (lỏng ngập dàn nóng)
    k_dn_ngap: float = 1.0
    bang: float = 0.0           # 0–1 lớp băng dàn nóng (sưởi)
    hs_lanh: float = 1.0        # hiệu chỉnh năng suất theo chiều dài ống
    hs_suoi: float = 1.0
    bypass: float = 0.0         # 0–BP_MAX: tỉ lệ lưu lượng qua van bypass gas nóng (kèm phun lỏng) về đường hút


def _dan_nong(dk: DieuKienHe):
    hs = sum(dk.dan_dn) / 2.0
    fan = dk.quat_dn
    # quạt 0 %: chỉ còn đối lưu tự nhiên, một phần dàn được van điện từ cô lập (dàn nóng thu hồi nhiệt)
    C = C_DN * hs * max(fan, 0.003)
    UA = UA_DN * hs * dk.k_ban_dn * dk.k_dn_ngap * (0.005 + 0.995 * fan ** 0.6) * (1 - 0.7 * dk.bang)
    if C <= 1e-6:
        return 0.0
    return (1 - math.exp(-UA / C)) * C


def tinh(dk: DieuKienHe, Te: float, Tc: float):
    """Các dòng năng lượng/khối lượng ứng với (Te, Tc). Trả về (phần dư 2 phương trình, chi tiết)."""
    Tc = min(max(Tc, -10.0), 72.0)
    Te = max(min(Te, Tc - 3), -40.0)
    eC_dn = _dan_nong(dk)
    pe, pc = tc.p_sat(Te), tc.p_sat(Tc)
    pr = pc / pe
    # lần lặp 1: giả định lỏng ra dàn ngưng ở Tc − 5 K
    h_long = tc.h_l(Tc - 5)
    h1 = tc.h_v(Te) + tc.cp_hut(Te) * 8
    for _ in range(2):
        t_hut = tc.t_tu_h_hut(Te, h1)
        dh = tc.dh_dang_entropi(Te, Tc, t_hut)
        h2 = h1 + dh / eta_s(pr) * (1 - TON_THAT_NEN)
        # ---- dàn ngưng ----
        ngung = {}
        Q_ng, m_ng, mh = 0.0, 0.0, 0.0
        for so, t in dk.dan.items():
            if t.vai_tro in ("suoi", "suoi_nghi"):
                r = _dan_lanh_ngung(TS[so], t, Tc - DT_ONG_DAY, h2 - 4.0)
                r = (r[0] * dk.hs_suoi, r[1] * dk.hs_suoi) + r[2:]
                ngung[so] = r
                Q_ng += r[0]; m_ng += r[1]; mh += r[1] * r[2]
        Q_dn = 0.0
        if dk.vai_tro_dn == "ngung":
            sc_dn = SC_DAN_NONG + dk.sc_dn_them
            Q_dn = eC_dn * max(Tc - dk.T_ngoai, 0.0)
            h_l_dn = tc.h_l(Tc - sc_dn)
            m_dn = Q_dn / max(h2 - h_l_dn, 50.0)
            m_ng += m_dn; mh += m_dn * h_l_dn
        h_long = mh / m_ng if m_ng > 1e-6 else tc.h_l(Tc - 5)
        x_long = min(0.5, dk.x_long_them)
        if x_long > 0:
            h_long = h_long + x_long * (tc.h_v(Tc - 5) - tc.h_l(Tc - 5)) * 0.5
        # ---- dàn bay hơi ----
        bay = {}
        m_bh, mh1 = 0.0, 0.0
        for so, t in dk.dan.items():
            if t.vai_tro in ("lanh", "lanh_nghi"):
                r = _dan_lanh_bay_hoi(TS[so], t, Te + DT_ONG_HUT, h_long, x_long, dk.hs_lanh)
                bay[so] = r
                m_bh += r[1]; mh1 += r[1] * r[2]
        Q_dn_bh = 0.0
        if dk.vai_tro_dn == "bay_hoi":
            Q_dn_bh = eC_dn * max(dk.T_ngoai - Te, 0.0)
            h_dn = tc.h_v(Te) + tc.cp_hut(Te) * 3
            m_dnb = Q_dn_bh / max(h_dn - h_long, 50.0)
            m_bh += m_dnb; mh1 += m_dnb * h_dn
        h1 = mh1 / m_bh + 3.0 if m_bh > 1e-6 else tc.h_v(Te) + tc.cp_hut(Te) * 10
    t_hut = tc.t_tu_h_hut(Te, h1)
    x_hut = tc.do_kho(Te, h1)
    rho = tc.rho_hut(Te, max(t_hut, Te)) / max(0.4, min(1.0, x_hut))
    m_nen = sum(V_QUET[i] * f for i, f in enumerate(dk.f)) * rho * eta_v(pr)
    m_vong = m_nen * (1 - dk.bypass)          # lưu lượng thực qua các dàn (phần còn lại đi tắt qua bypass)
    du = np.array([(m_ng - m_vong) / 0.5, (m_bh - m_vong) / 0.5])
    W = m_nen * dh / eta_s(pr) / 0.92 if m_nen > 0 else 0.0
    T2 = tc.t_tu_h_day(Tc, h2)
    ct = dict(Te=Te, Tc=Tc, Pe=pe, Pc=pc, pr=pr, m=m_nen, m_bp=m_nen - m_vong, W=W, h1=h1, h2=h2, T2=T2, T_hut=t_hut, x_hut=x_hut,
              h_long=h_long, x_long=x_long, ngung=ngung, bay=bay, Q_dn=Q_dn if dk.vai_tro_dn == "ngung" else -Q_dn_bh,
              Q_lanh=sum(r[0] for r in bay.values()), Q_suoi=sum(r[0] for r in ngung.values()))
    return du, ct


def giai(dk: DieuKienHe, z0=None):
    """Tìm (Te, Tc). Trả về (chi tiết, z) hoặc (None, None)."""
    if sum(dk.f) <= 0:
        return None, None
    thu = [np.array(z0, float)] if z0 is not None else []
    thu += [np.array([5.0, 45.0]), np.array([0.0, 40.0]), np.array([-8.0, 46.0]), np.array([8.0, 58.0]),
            np.array([2.0, 66.0])]
    tot, tot_du = None, 1e9
    for z in thu:
        try:
            z1, info, ier, _ = fsolve(lambda v: tinh(dk, v[0], v[1])[0], z, full_output=True, xtol=1e-6)
        except Exception:
            continue
        du, ct = tinh(dk, z1[0], z1[1])
        loi = float(np.max(np.abs(du)))
        if loi < tot_du:
            tot, tot_du = (ct, z1), loi
        if loi < 2e-3:
            ct["hoi_tu"] = True
            return ct, z1
    if tot is not None and tot_du < 0.15:
        tot[0]["hoi_tu"] = False
        return tot
    return None, None
