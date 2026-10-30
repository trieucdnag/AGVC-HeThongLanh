"""Mô hình chu trình máy lạnh hấp thụ LiBr – nước hai cấp, gia nhiệt bằng hơi 8 bar, sơ đồ nối tiếp (series flow).

Dòng dung dịch: bình hấp thụ → bơm dung dịch → trao đổi nhiệt nhiệt độ thấp (LTHX) → trao đổi nhiệt nhiệt độ cao (HTHX)
→ bình sinh hơi cao áp (HTG, gia nhiệt bằng hơi) → HTHX → bình sinh hơi thấp áp (LTG, gia nhiệt bằng hơi môi chất từ HTG)
→ LTHX → bình hấp thụ.
Môi chất (nước): hơi HTG ngưng trong ống LTG → bình ngưng; hơi LTG → bình ngưng; nước ngưng → bình bay hơi.
Nước giải nhiệt đi nối tiếp: bình hấp thụ → bình ngưng.

Lời giải tựa ổn định 6 ẩn: Te, Tc, T'htg (nhiệt độ bão hòa ứng với áp suất HTG), Xw (nồng độ dung dịch loãng),
m_v1 (hơi sinh ra ở HTG), m_v2 (hơi sinh ra ở LTG).
Đơn vị: °C, kW, kg/s, kPa (tuyệt đối), nồng độ % khối lượng.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, replace

import numpy as np
from scipy.optimize import fsolve

from . import tinh_chat as tc

# ---------------------------------------------------------------------------
# Điểm thiết kế (máy 300 RT)
# ---------------------------------------------------------------------------
RT = 3.517
Q_DM = 300 * RT                 # kW, năng suất lạnh định mức
T_LANH_VAO, T_LANH_RA = 12.0, 7.0
T_GN_VAO = 32.0
C_LANH = Q_DM / (T_LANH_VAO - T_LANH_RA)        # kW/K, lưu lượng nước lạnh định mức
M_GN = 100.0                                      # kg/s nước giải nhiệt (360 m³/h ≈ 1,2 m³/h.RT)
C_GN = M_GN * 4.18
P_HOI_DM = 8.0                                    # bar dư
TE_TK, TA_TK, TC_TK, TG1P_TK = 4.0, 38.0, 38.0, 98.0
EPS_HX = 0.78                                      # hiệu quả LTHX, HTHX tại điểm thiết kế


def t_hoi(p_bar_du: float) -> float:
    """Nhiệt độ bão hòa hơi cấp (°C) theo áp suất dư (bar)."""
    return tc.t_bh((p_bar_du + 1.01325) * 100)


def eps_nguoc_chieu(NTU: float, Cr: float) -> float:
    if NTU <= 0:
        return 0.0
    if abs(1 - Cr) < 1e-6:
        return NTU / (1 + NTU)
    e = math.exp(-NTU * (1 - Cr))
    return (1 - e) / (1 - Cr * e)


@dataclass(frozen=True)
class ThietBi:
    UA_bh: float        # bình bay hơi
    UA_ht: float        # bình hấp thụ
    UA_ng: float        # bình ngưng
    UA_ltg: float       # ống trao đổi nhiệt LTG (hơi HTG ngưng)
    UA_lthx: float
    UA_hthx: float
    UA_htg: float       # bề mặt gia nhiệt hơi ở HTG
    m_dd: float         # kg/s, lưu lượng dung dịch loãng định mức
    Q_htg: float        # kW, nhiệt cấp định mức


@dataclass
class DieuKien:
    Q_in: float                 # kW nhiệt cấp vào HTG
    m_dd: float                 # kg/s dung dịch loãng
    T_lanh_vao: float
    C_lanh: float
    T_gn_vao: float
    C_gn: float
    k_bh: float = 1.0           # hệ số UA bình bay hơi (bơm môi chất, bẩn)
    k_ht: float = 1.0           # hệ số UA bình hấp thụ (khí không ngưng, chất hoạt tính, cáu cặn)
    k_ng: float = 1.0
    dT_ncg: float = 0.0         # K, sai lệch cân bằng hấp thụ do khí không ngưng
    X_mc: float = 0.0           # % LiBr nhiễm trong nước môi chất
    k_lthx: float = 1.0         # 1 – mức kết tinh chặn LTHX
    tran_j: float = 0.0         # phần dung dịch đặc tràn ống J (không qua LTHX)


def _hx(UA, C_nong, C_lanh, T_nong, T_lanh):
    Cmin, Cmax = min(C_nong, C_lanh), max(C_nong, C_lanh)
    if Cmin <= 1e-9:
        return 0.0
    e = eps_nguoc_chieu(UA / Cmin, Cmin / Cmax)
    return e * Cmin * (T_nong - T_lanh)


def tinh_chu_trinh(tb: ThietBi, dk: DieuKien, z: np.ndarray):
    """Các đại lượng của chu trình ứng với vector ẩn z. Trả về (phần dư, dict)."""
    Te, Tc, Tg1p, Xw, mv1, mv2 = z[0], z[1], z[2], z[3], z[4] / 10, z[5] / 10
    Xw = min(max(Xw, 40.0), 68.0)
    mw = dk.m_dd
    mv1c, mv2c = max(mv1, 1e-6), max(mv2, 1e-6)
    mi = max(mw - mv1c, 0.2 * mw)
    ms = max(mi - mv2c, 0.15 * mw)
    Xi = Xw * mw / mi
    Xs = Xw * mw / ms
    Qn = tb.Q_htg

    # bình bay hơi
    T_mc = Te + 0.5 * dk.X_mc     # nước môi chất nhiễm LiBr sôi ở nhiệt độ cao hơn (độ tăng điểm sôi, phóng đại cho giảng dạy)
    eps_e = 1 - math.exp(-tb.UA_bh * dk.k_bh / dk.C_lanh)
    Q_e = eps_e * dk.C_lanh * (dk.T_lanh_vao - T_mc)
    mr = mv1 + mv2
    Q_e_mc = mr * (tc.h_hoi(Te) - tc.h_long(Tc))

    # bình hấp thụ: dung dịch loãng ra cân bằng với áp suất bay hơi (trừ sai lệch do khí không ngưng)
    Ta = tc.duhring(Xw, Te - dk.dT_ncg)
    T_ltg = tc.duhring(Xs, Tc)
    T_g1 = tc.duhring(Xi, Tg1p)
    # LTHX: phần dung dịch đặc tràn ống J không qua LTHX
    ms_hx = ms * (1 - dk.tran_j)
    C_s = ms_hx * tc.cp_dd(Xs, T_ltg)
    C_w = mw * tc.cp_dd(Xw, Ta)
    Q_l = _hx(tb.UA_lthx * dk.k_lthx, C_s, C_w, T_ltg, Ta)
    T_w1 = Ta + Q_l / C_w
    T_s2 = T_ltg - Q_l / C_s if C_s > 1e-9 else T_ltg
    # HTHX
    C_i = mi * tc.cp_dd(Xi, T_g1)
    Q_h = _hx(tb.UA_hthx, C_i, C_w, T_g1, T_w1)
    T_w2 = T_w1 + Q_h / C_w
    T_i2 = T_g1 - Q_h / C_i
    # HTG
    h_v1 = tc.h_hoi(Tg1p, T_g1)
    r3 = dk.Q_in + mw * tc.h_dd(Xw, T_w2) - mi * tc.h_dd(Xi, T_g1) - mv1 * h_v1
    # LTG: hơi HTG ngưng trong ống
    Q_ltg = mv1 * (h_v1 - tc.h_long(Tg1p))
    r4 = Q_ltg - tb.UA_ltg * (Tg1p - T_ltg)
    h_v2 = tc.h_hoi(Tc, T_ltg)
    r5 = mi * tc.h_dd(Xi, T_i2) + Q_ltg - ms * tc.h_dd(Xs, T_ltg) - mv2 * h_v2
    # bình hấp thụ – nhiệt thải
    h_s_vao = (ms_hx * tc.h_dd(Xs, T_s2) + (ms - ms_hx) * tc.h_dd(Xs, T_ltg)) / ms
    Q_a = ms * h_s_vao + mr * tc.h_hoi(Te) - mw * tc.h_dd(Xw, Ta)
    eps_a = 1 - math.exp(-tb.UA_ht * dk.k_ht / dk.C_gn)
    Q_a_n = eps_a * dk.C_gn * (Ta - dk.T_gn_vao)
    T_gn_giua = dk.T_gn_vao + Q_a / dk.C_gn
    # bình ngưng
    Q_c = mv2 * (h_v2 - tc.h_long(Tc)) + mv1 * (tc.h_long(Tg1p) - tc.h_long(Tc))
    eps_c = 1 - math.exp(-tb.UA_ng * dk.k_ng / dk.C_gn)
    Q_c_n = eps_c * dk.C_gn * (Tc - T_gn_giua)

    du = np.array([(Q_e - Q_e_mc) / Qn, (Q_a - Q_a_n) / Qn, r3 / Qn, r4 / Qn, r5 / Qn, (Q_c - Q_c_n) / Qn])
    kq = dict(Te=Te, Tc=Tc, Tg1p=Tg1p, Xw=Xw, Xi=Xi, Xs=Xs, mv1=mv1, mv2=mv2, mr=mr, mw=mw, mi=mi, ms=ms,
              T_mc=T_mc, Ta=Ta, T_w1=T_w1, T_w2=T_w2, T_g1=T_g1, T_i2=T_i2, T_ltg=T_ltg, T_s2=T_s2,
              Q_e=Q_e, Q_a=Q_a, Q_c=Q_c, Q_ltg=Q_ltg, Q_lthx=Q_l, Q_hthx=Q_h, Q_in=dk.Q_in,
              T_lanh_ra=dk.T_lanh_vao - Q_e / dk.C_lanh, T_gn_giua=T_gn_giua,
              T_gn_ra=T_gn_giua + Q_c / dk.C_gn,
              Pe=tc.p_bh(Te), Pc=tc.p_bh(Tc), P_htg=tc.p_bh(Tg1p),
              T_kt=tc.t_ket_tinh(Xs), du_tru_kt=T_s2 - tc.t_ket_tinh(Xs))
    return du, kq


Z0 = np.array([TE_TK, TC_TK, TG1P_TK, 57.5, 2.4, 2.1])


def giai(tb: ThietBi, dk: DieuKien, z0=None):
    """Giải chu trình. Trả về (dict kết quả, z) hoặc (None, None) khi không hội tụ."""
    z_dau = Z0 if z0 is None else np.asarray(z0, float)
    thu = [z_dau]
    if z0 is not None:
        thu.append(Z0)
    for z_bd in thu:
        z, info, ier, _ = fsolve(lambda z: tinh_chu_trinh(tb, dk, z)[0], z_bd, full_output=True, xtol=1e-7)
        du, kq = tinh_chu_trinh(tb, dk, z)
        if np.max(np.abs(du)) < 2e-4 and z[4] > -1e-3 and z[5] > -1e-3:
            return kq, z
    return None, None


# ---------------------------------------------------------------------------
# Hiệu chỉnh thiết bị theo điểm thiết kế
# ---------------------------------------------------------------------------
def thiet_ke() -> ThietBi:
    """Từ các nhiệt độ thiết kế suy ra UA các thiết bị và lưu lượng dung dịch."""
    Te, Ta, Tc, Tg1p = TE_TK, TA_TK, TC_TK, TG1P_TK
    Xw = tc.X_can_bang(Ta, Te)
    mr = Q_DM / (tc.h_hoi(Te) - tc.h_long(Tc))
    # chọn nồng độ dung dịch đặc 6,5 % cao hơn dung dịch loãng
    Xs = Xw + 6.5
    mw = mr * Xs / (Xs - Xw)
    ms = mw - mr
    T_ltg = tc.duhring(Xs, Tc)
    best = None
    # tìm phần hơi sinh ra ở HTG (mv1) sao cho cân bằng năng lượng LTG thỏa mãn
    for mv1 in np.linspace(0.30, 0.70, 401) * mr:
        mi = mw - mv1
        Xi = Xw * mw / mi
        T_g1 = tc.duhring(Xi, Tg1p)
        C_w = mw * tc.cp_dd(Xw, Ta)
        C_s = ms * tc.cp_dd(Xs, T_ltg)
        Q_l = EPS_HX * min(C_w, C_s) * (T_ltg - Ta)
        T_w1 = Ta + Q_l / C_w
        C_i = mi * tc.cp_dd(Xi, T_g1)
        Q_h = EPS_HX * min(C_w, C_i) * (T_g1 - T_w1)
        T_i2 = T_g1 - Q_h / C_i
        h_v1 = tc.h_hoi(Tg1p, T_g1)
        Q_ltg = mv1 * (h_v1 - tc.h_long(Tg1p))
        r = mi * tc.h_dd(Xi, T_i2) + Q_ltg - ms * tc.h_dd(Xs, T_ltg) - (mr - mv1) * tc.h_hoi(Tc, T_ltg)
        if best is None or abs(r) < abs(best[0]):
            best = (r, mv1, Xi, T_g1, T_w1, Q_l, Q_h, Q_ltg, C_w, C_s, C_i, mi)
    _, mv1, Xi, T_g1, T_w1, Q_l, Q_h, Q_ltg, C_w, C_s, C_i, mi = best
    mv2 = mr - mv1
    T_w2 = T_w1 + Q_h / C_w
    Q_in = mi * tc.h_dd(Xi, T_g1) + mv1 * tc.h_hoi(Tg1p, T_g1) - mw * tc.h_dd(Xw, T_w2)
    T_s2 = T_ltg - Q_l / C_s
    Q_a = ms * tc.h_dd(Xs, T_s2) + mr * tc.h_hoi(Te) - mw * tc.h_dd(Xw, Ta)
    Q_c = mv2 * (tc.h_hoi(Tc, T_ltg) - tc.h_long(Tc)) + mv1 * (tc.h_long(Tg1p) - tc.h_long(Tc))
    # UA các bình (ε-NTU, một phía đẳng nhiệt)
    eps = lambda Q, C, dT: min(0.98, Q / (C * dT))
    UA = lambda e, C: -C * math.log(1 - e)
    UA_bh = UA(eps(Q_DM, C_LANH, T_LANH_VAO - Te), C_LANH)
    UA_ht = UA(eps(Q_a, C_GN, Ta - T_GN_VAO), C_GN)
    T_giua = T_GN_VAO + Q_a / C_GN
    UA_ng = UA(eps(Q_c, C_GN, Tc - T_giua), C_GN)
    UA_ltg = Q_ltg / (Tg1p - T_ltg)
    # UA trao đổi nhiệt dung dịch tương ứng ε thiết kế (ngược chiều)

    def ua_hx(Ca, Cb):
        Cmin, Cmax = min(Ca, Cb), max(Ca, Cb)
        lo, hi = 0.0, Cmin * 20
        for _ in range(60):
            m = 0.5 * (lo + hi)
            if eps_nguoc_chieu(m / Cmin, Cmin / Cmax) < EPS_HX:
                lo = m
            else:
                hi = m
        return 0.5 * (lo + hi)
    UA_htg = Q_in / ((t_hoi(P_HOI_DM) - T_g1) * 0.70)       # dư 30 % diện tích gia nhiệt
    return ThietBi(UA_bh=UA_bh, UA_ht=UA_ht, UA_ng=UA_ng, UA_ltg=UA_ltg, UA_lthx=ua_hx(C_s, C_w),
                   UA_hthx=ua_hx(C_i, C_w), UA_htg=UA_htg, m_dd=mw, Q_htg=Q_in)


TB = thiet_ke()
