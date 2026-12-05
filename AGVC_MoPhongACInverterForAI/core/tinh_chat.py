"""Tính chất nhiệt động môi chất (R32, R410A, R22) dạng đa thức cho tính toán nhanh.

Mô phỏng máy mono cần lập bảng trạng thái xác lập (hàng trăm điểm) mỗi khi đổi môi chất, công suất hoặc tình trạng
thiết bị. Gọi CoolProp trực tiếp quá chậm, nên khi nạp lần đầu, các đại lượng bão hòa được tính bằng CoolProp trên
lưới nhiệt độ rồi xấp xỉ bằng đa thức (sai số < 0,3 % trong vùng -30…+65 °C). Hệ số đa thức cũng được gửi sang
giao diện (JavaScript) để vẽ đồ thị lgP-h trực tiếp.
Nhiệt độ: °C. Áp suất: Pa (tuyệt đối). Entanpi: kJ/kg. Khối lượng riêng: kg/m³.
"""
from __future__ import annotations

import math
from functools import lru_cache

import numpy as np
import CoolProp.CoolProp as CP

P_ATM = 101325.0
_K = 273.15
T_MIN, T_MAX = -30.0, 65.0
_IJ = [(i, j) for i in range(4) for j in range(4) if i + j <= 3]


def _horner(c):
    c = [float(v) for v in c]

    def f(x):
        y = 0.0
        for v in c:
            y = y * x + v
        return y
    return f


@lru_cache(maxsize=4)
def he_so(fl: str) -> dict:
    """Hệ số đa thức của môi chất fl (biến x = t/60)."""
    t = np.linspace(T_MIN, T_MAX, 96)
    T = t + _K
    P = np.array([CP.PropsSI("P", "T", x, "Q", 1, fl) for x in T])
    hl = np.array([CP.PropsSI("H", "T", x, "Q", 0, fl) for x in T]) / 1000
    hv = np.array([CP.PropsSI("H", "T", x, "Q", 1, fl) for x in T]) / 1000
    rv = np.array([CP.PropsSI("D", "T", x, "Q", 1, fl) for x in T])
    rl = np.array([CP.PropsSI("D", "T", x, "Q", 0, fl) for x in T])
    cph, cpd = [], []
    for x, p in zip(T, P):
        h0 = CP.PropsSI("H", "T", x + 0.05, "P", p, fl)
        cph.append((CP.PropsSI("H", "T", x + 20, "P", p, fl) - h0) / 20 / 1000)
        cpd.append((CP.PropsSI("H", "T", x + 60, "P", p, fl) - CP.PropsSI("H", "T", x + 5, "P", p, fl)) / 55 / 1000)
    x = t / 60
    he = {
        "lnp": np.polyfit(x, np.log(P), 7), "t_lnp": np.polyfit(np.log(P), t, 7),
        "hl": np.polyfit(x, hl, 7), "hv": np.polyfit(x, hv, 7),
        "rv": np.polyfit(x, np.log(rv), 7), "rl": np.polyfit(x, rl, 7),
        "cph": np.polyfit(x, cph, 7), "cpd": np.polyfit(x, cpd, 7),
    }
    # công nén đoạn nhiệt riêng: hơi hút quá nhiệt 10 K tại te -> áp suất ngưng tại tc
    A, b = [], []
    for a in np.linspace(-28, 22, 21):
        p1 = CP.PropsSI("P", "T", a + _K, "Q", 1, fl)
        h1 = CP.PropsSI("H", "T", a + 10 + _K, "P", p1, fl)
        s1 = CP.PropsSI("S", "T", a + 10 + _K, "P", p1, fl)
        for c in np.linspace(18, 64, 24):
            if c <= a + 5:
                continue
            p2 = CP.PropsSI("P", "T", c + _K, "Q", 1, fl)
            h2 = CP.PropsSI("H", "P", p2, "S", s1, fl)
            A.append([(a / 50) ** i * (c / 50) ** j for i, j in _IJ])
            b.append((h2 - h1) / 1000)
    he["dhis"] = np.linalg.lstsq(np.array(A), np.array(b), rcond=None)[0]
    return {k: [float(v) for v in c] for k, c in he.items()}


class MoiChat:
    """Bộ hàm tính chất nhanh của một môi chất."""

    def __init__(self, fl: str):
        self.fl = fl
        he = he_so(fl)
        self.he = he
        self._lnp, self._t_lnp = _horner(he["lnp"]), _horner(he["t_lnp"])
        self._hl, self._hv = _horner(he["hl"]), _horner(he["hv"])
        self._rv, self._rl = _horner(he["rv"]), _horner(he["rl"])
        self._cph, self._cpd = _horner(he["cph"]), _horner(he["cpd"])
        self._dh = he["dhis"]
        self.Tcrit = CP.PropsSI("Tcrit", fl) - _K

    def p_sat(self, t):
        return math.exp(self._lnp(t / 60))

    def t_sat(self, p):
        return self._t_lnp(math.log(max(p, 2e4)))

    def h_l(self, t):
        return self._hl(t / 60)

    def h_v(self, t):
        return self._hv(t / 60)

    def rho_v(self, t):
        return math.exp(self._rv(t / 60))

    def rho_l(self, t):
        return self._rl(t / 60)

    def cp_hut(self, t):
        return self._cph(t / 60)

    def cp_day(self, t):
        return self._cpd(t / 60)

    def dh_is(self, te, tc, t_hut):
        """Công nén đoạn nhiệt riêng (kJ/kg), hiệu chỉnh theo nhiệt độ hơi hút thực."""
        u, v = te / 50, tc / 50
        d = sum(c * u ** i * v ** j for (i, j), c in zip(_IJ, self._dh))
        return d * (t_hut + _K) / (te + 10 + _K)

    def rho_hut(self, te, t_hut):
        return self.rho_v(te) * (te + _K) / (max(t_hut, te) + _K)

    def t_day(self, tc, h):
        return tc + max(0.0, (h - self.h_v(tc)) / self.cp_day(tc))


@lru_cache(maxsize=4)
def moi_chat(fl: str) -> MoiChat:
    return MoiChat(fl)


@lru_cache(maxsize=4)
def vom_bao_hoa(fl: str):
    """Đường bão hòa cho đồ thị lgP-h: (h kJ/kg, P bar tuyệt đối)."""
    Tc = CP.PropsSI("Tcrit", fl)
    hl, hv, P = [], [], []
    for T in Tc - np.geomspace(Tc - 223.15, 0.3, 70):
        try:
            a = CP.PropsSI("H", "T", T, "Q", 0, fl) / 1000
            b = CP.PropsSI("H", "T", T, "Q", 1, fl) / 1000
            p = CP.PropsSI("P", "T", T, "Q", 0, fl) / 1e5
        except ValueError:
            continue
        hl.append(round(a, 1)); hv.append(round(b, 1)); P.append(round(p, 3))
    hc = round((hl[-1] + hv[-1]) / 2, 1)
    return hl + [hc] + hv[::-1], P + [P[-1]] + P[::-1]
