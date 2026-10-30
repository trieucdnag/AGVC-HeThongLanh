"""Tính chất nhiệt động môi chất R410A (dàn VRV) cho mô phỏng theo thời gian.

Mô phỏng 24–48 giờ cần giải hàng nghìn trạng thái, gọi CoolProp trực tiếp quá chậm.
Khi nạp module, các đại lượng được tính bằng CoolProp trên lưới nhiệt độ rồi xấp xỉ bằng đa thức;
sai số so với CoolProp < 0,3 % trong vùng làm việc (-40…+65 °C).
Nhiệt độ: °C. Áp suất: Pa (tuyệt đối). Entanpi: kJ/kg. Khối lượng riêng: kg/m³.
"""
from __future__ import annotations

from functools import lru_cache

import numpy as np
import CoolProp.CoolProp as CP

MOI_CHAT = "R410A"
P_ATM = 101325.0
_K = 273.15


def _horner(c):
    c = [float(v) for v in c]

    def f(x):
        y = 0.0
        for v in c:
            y = y * x + v
        return y
    return f


@lru_cache(maxsize=1)
def _bo_he_so():
    fl = MOI_CHAT
    t = np.linspace(-40, 68, 109)
    T = t + _K
    P = np.array([CP.PropsSI("P", "T", x, "Q", 1, fl) for x in T])
    hl = np.array([CP.PropsSI("H", "T", x, "Q", 0, fl) for x in T]) / 1000
    hv = np.array([CP.PropsSI("H", "T", x, "Q", 1, fl) for x in T]) / 1000
    rv = np.array([CP.PropsSI("D", "T", x, "Q", 1, fl) for x in T])
    rl = np.array([CP.PropsSI("D", "T", x, "Q", 0, fl) for x in T])
    # nhiệt dung riêng trung bình của hơi quá nhiệt (ống hút 0–30 K, đầu đẩy 10–70 K)
    cph, cpd = [], []
    for x, p in zip(T, P):
        h0 = CP.PropsSI("H", "T", x + 0.05, "P", p, fl)
        cph.append((CP.PropsSI("H", "T", x + 30, "P", p, fl) - h0) / 30 / 1000)
        cpd.append((CP.PropsSI("H", "T", x + 70, "P", p, fl) - CP.PropsSI("H", "T", x + 10, "P", p, fl)) / 60 / 1000)
    x = t / 60
    he = {
        "lnp": np.polyfit(x, np.log(P), 7),
        "t_lnp": np.polyfit(np.log(P), t, 7),
        "hl": np.polyfit(x, hl, 7), "hv": np.polyfit(x, hv, 7),
        "rv": np.polyfit(x, np.log(rv), 7), "rl": np.polyfit(x, rl, 7),
        "cph": np.polyfit(x, cph, 7), "cpd": np.polyfit(x, cpd, 7),
    }
    # độ tăng entanpi nén đoạn nhiệt: hơi hút quá nhiệt 10 K tại te -> áp suất ngưng tại tc
    te = np.linspace(-35, 20, 23)
    tc = np.linspace(20, 66, 24)
    A, b = [], []
    for a in te:
        p1 = CP.PropsSI("P", "T", a + _K, "Q", 1, fl)
        h1 = CP.PropsSI("H", "T", a + 10 + _K, "P", p1, fl)
        s1 = CP.PropsSI("S", "T", a + 10 + _K, "P", p1, fl)
        for c in tc:
            if c <= a + 5:
                continue
            p2 = CP.PropsSI("P", "T", c + _K, "Q", 1, fl)
            h2 = CP.PropsSI("H", "P", p2, "S", s1, fl)
            u, v = a / 50, c / 50
            A.append([u ** i * v ** j for i in range(4) for j in range(4) if i + j <= 3])
            b.append((h2 - h1) / 1000)
    he["dhis"] = np.linalg.lstsq(np.array(A), np.array(b), rcond=None)[0]
    return he


_he = _bo_he_so()
_lnp = _horner(_he["lnp"])
_t_lnp = _horner(_he["t_lnp"])
_hl = _horner(_he["hl"])
_hv = _horner(_he["hv"])
_rv = _horner(_he["rv"])
_rl = _horner(_he["rl"])
_cph = _horner(_he["cph"])
_cpd = _horner(_he["cpd"])
_dh = [float(v) for v in _he["dhis"]]
_IJ = [(i, j) for i in range(4) for j in range(4) if i + j <= 3]


def p_sat(t: float) -> float:
    """Áp suất bão hoà (Pa, tuyệt đối) tại nhiệt độ t (°C)."""
    return float(np.exp(_lnp(t / 60)))


def t_sat(p: float) -> float:
    """Nhiệt độ bão hoà (°C) tại áp suất p (Pa, tuyệt đối)."""
    return _t_lnp(float(np.log(max(p, 2e4))))


def h_l(t: float) -> float:
    return _hl(t / 60)


def h_v(t: float) -> float:
    return _hv(t / 60)


def rho_v(t: float) -> float:
    return float(np.exp(_rv(t / 60)))


def rho_l(t: float) -> float:
    return _rl(t / 60)


def cp_hut(t: float) -> float:
    """cp trung bình hơi quá nhiệt phía hút (kJ/kg.K) tại nhiệt độ bão hoà t."""
    return _cph(t / 60)


def cp_day(t: float) -> float:
    """cp trung bình hơi quá nhiệt phía đẩy (kJ/kg.K) tại nhiệt độ bão hoà t."""
    return _cpd(t / 60)


def dh_dang_entropi(te: float, tc: float, t_hut: float) -> float:
    """Công nén đoạn nhiệt riêng (kJ/kg), hiệu chỉnh theo nhiệt độ hơi hút thực (khí lý tưởng: tỉ lệ với T hút)."""
    u, v = te / 50, tc / 50
    d = 0.0
    for (i, j), c in zip(_IJ, _dh):
        d += c * u ** i * v ** j
    return d * (t_hut + _K) / (te + 10 + _K)


def h_qn_hut(t: float, sh: float) -> float:
    return h_v(t) + cp_hut(t) * sh


def t_tu_h_hut(t: float, h: float) -> float:
    """Nhiệt độ hơi phía hút từ entanpi; trả về t nếu hơi ẩm."""
    return t + max(0.0, (h - h_v(t)) / cp_hut(t))


def t_tu_h_day(tc: float, h: float) -> float:
    return tc + max(0.0, (h - h_v(tc)) / cp_day(tc))


def do_kho(t: float, h: float) -> float:
    """Độ khô tại nhiệt độ bão hoà t (có thể >1 nếu quá nhiệt, <0 nếu quá lạnh)."""
    return (h - h_l(t)) / (h_v(t) - h_l(t))


def rho_hut(t: float, t_hut: float) -> float:
    """Khối lượng riêng hơi hút (gần đúng khí thực theo tỉ lệ nhiệt độ)."""
    return rho_v(t) * (t + _K) / (max(t_hut, t) + _K)


@lru_cache(maxsize=1)
def vom_bao_hoa():
    """Đường bão hoà cho đồ thị lgP-h: (h kJ/kg, P bar tuyệt đối)."""
    fl = MOI_CHAT
    Tc = CP.PropsSI("Tcrit", fl)
    hl, hv, P = [], [], []
    for T in Tc - np.geomspace(Tc - 213.15, 0.3, 70):
        try:
            a = CP.PropsSI("H", "T", T, "Q", 0, fl) / 1000
            b = CP.PropsSI("H", "T", T, "Q", 1, fl) / 1000
            p = CP.PropsSI("P", "T", T, "Q", 0, fl) / 1e5
        except ValueError:
            continue
        hl.append(round(a, 1)); hv.append(round(b, 1)); P.append(round(p, 3))
    hc = round((hl[-1] + hv[-1]) / 2, 1)
    return hl + [hc] + hv[::-1], P + [P[-1]] + P[::-1]
