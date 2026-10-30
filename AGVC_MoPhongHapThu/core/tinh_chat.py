"""Tính chất nước (môi chất lạnh) và dung dịch LiBr – nước.

- Nước: CoolProp (IAPWS-95), xấp xỉ đa thức khi nạp module để tính nhanh.
- Dung dịch LiBr: tương quan ASHRAE Handbook – Fundamentals
    * Quan hệ Dühring:  t = A(X)·t' + B(X)     (t: nhiệt độ dung dịch, t': nhiệt độ bão hòa của nước cùng áp suất)
    * Entanpi: h(X, t), 40 % < X < 70 %, 15 < t < 165 °C, cùng gốc với entanpi nước lỏng
- Đường kết tinh: độ hòa tan cân bằng LiBr trong nước (gần đúng, dùng cho giảng dạy).
X: nồng độ LiBr theo khối lượng (%). Nhiệt độ °C, áp suất kPa tuyệt đối, entanpi kJ/kg.
"""
from __future__ import annotations

from functools import lru_cache

import numpy as np
import CoolProp.CoolProp as CP

_K = 273.15

# ---------------------------------------------------------------- nước --
def _horner(c):
    c = [float(v) for v in c]

    def f(x):
        y = 0.0
        for v in c:
            y = y * x + v
        return y
    return f


@lru_cache(maxsize=1)
def _he_so_nuoc():
    t = np.linspace(0.5, 190, 160)
    T = t + _K
    P = np.array([CP.PropsSI("P", "T", x, "Q", 0, "Water") for x in T]) / 1000
    hl = np.array([CP.PropsSI("H", "T", x, "Q", 0, "Water") for x in T]) / 1000
    hv = np.array([CP.PropsSI("H", "T", x, "Q", 1, "Water") for x in T]) / 1000
    x = t / 100
    return dict(lnp=np.polyfit(x, np.log(P), 8), t_lnp=np.polyfit(np.log(P), t, 8),
                hl=np.polyfit(x, hl, 5), hv=np.polyfit(x, hv, 5))


_hn = _he_so_nuoc()
_lnp = _horner(_hn["lnp"])
_tlnp = _horner(_hn["t_lnp"])
_hl = _horner(_hn["hl"])
_hv = _horner(_hn["hv"])
CP_HOI = 1.90     # kJ/kg.K, nhiệt dung riêng hơi nước quá nhiệt áp suất thấp


def p_bh(t: float) -> float:
    """Áp suất bão hòa của nước (kPa tuyệt đối) tại t (°C)."""
    return float(np.exp(_lnp(t / 100)))


def t_bh(p: float) -> float:
    """Nhiệt độ bão hòa của nước (°C) tại p (kPa tuyệt đối)."""
    return _tlnp(float(np.log(max(p, 0.3))))


def h_long(t: float) -> float:
    return _hl(t / 100)


def h_hoi(t_bh_: float, t: float | None = None) -> float:
    """Entanpi hơi nước ở áp suất bão hòa t_bh_, nhiệt độ t (hơi quá nhiệt khi rời dung dịch nóng)."""
    h = _hv(t_bh_ / 100)
    if t is not None and t > t_bh_:
        h += CP_HOI * (t - t_bh_)
    return h


def r_hoa_hoi(t: float) -> float:
    return _hv(t / 100) - _hl(t / 100)


# ------------------------------------------------------ dung dịch LiBr --
_A = (-2.00755, 0.16976, -3.133362e-3, 1.97668e-5)
_B = (124.937, -7.71649, 0.152286, -7.95090e-4)
_HA = (-2024.33, 163.309, -4.88161, 6.302948e-2, -2.913705e-4)
_HB = (18.2829, -1.1691757, 3.248041e-2, -4.034184e-4, 1.8520569e-6)
_HC = (-3.7008214e-2, 2.8877666e-3, -8.1313015e-5, 9.9116628e-7, -4.4441207e-9)


def _da(c, X):
    y = 0.0
    for v in reversed(c):
        y = y * X + v
    return y


def duhring(X: float, t_nuoc: float) -> float:
    """Nhiệt độ cân bằng của dung dịch nồng độ X (%) tại áp suất bão hòa của nước ở t_nuoc (°C)."""
    return _da(_A, X) * t_nuoc + _da(_B, X)


def t_nuoc_tu_dd(X: float, t_dd: float) -> float:
    """Nhiệt độ bão hòa của nước cùng áp suất với dung dịch X ở t_dd (ngược Dühring)."""
    return (t_dd - _da(_B, X)) / _da(_A, X)


def X_can_bang(t_dd: float, t_nuoc: float) -> float:
    """Nồng độ cân bằng (%) của dung dịch ở t_dd và áp suất bão hòa t_nuoc (giải ngược Dühring)."""
    lo, hi = 35.0, 75.0
    for _ in range(40):
        m = 0.5 * (lo + hi)
        if duhring(m, t_nuoc) < t_dd:
            lo = m
        else:
            hi = m
    return 0.5 * (lo + hi)


def h_dd(X: float, t: float) -> float:
    """Entanpi dung dịch LiBr (kJ/kg)."""
    return _da(_HA, X) + t * _da(_HB, X) + t * t * _da(_HC, X)


def cp_dd(X: float, t: float) -> float:
    return _da(_HB, X) + 2 * t * _da(_HC, X)


def t_tu_h_dd(X: float, h: float, t0: float = 60.0) -> float:
    t = t0
    for _ in range(6):
        t -= (h_dd(X, t) - h) / cp_dd(X, t)
    return t


# ------------------------------------------------------ đường kết tinh --
_KT_X = np.array([55.0, 57.0, 58.8, 60.0, 61.0, 62.5, 63.0, 64.0, 65.0, 66.0, 67.0, 68.0, 69.0, 70.0, 71.0])
_KT_T = np.array([-25.0, -12.0, 0.0, 6.0, 11.0, 20.0, 24.0, 31.0, 39.0, 47.0, 55.0, 63.0, 72.0, 80.0, 86.0])


def t_ket_tinh(X: float) -> float:
    """Nhiệt độ bắt đầu kết tinh (°C) của dung dịch nồng độ X (%) – gần đúng."""
    return float(np.interp(X, _KT_X, _KT_T, left=-40.0, right=95.0))


def duong_ket_tinh():
    """Các điểm (t dung dịch, t' nước) của đường kết tinh để vẽ trên đồ thị Dühring."""
    out = []
    for X in np.linspace(60.0, 70.5, 43):
        t = t_ket_tinh(X)
        tp = t_nuoc_tu_dd(X, t)
        if tp >= -20:
            out.append((round(t, 2), round(tp, 2), round(float(X), 2)))
    return out
