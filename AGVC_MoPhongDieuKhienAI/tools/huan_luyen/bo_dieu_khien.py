"""
bo_dieu_khien.py
-----------------------------------------------------------------------------
Kịch bản vận hành và các bộ điều khiển dùng chung cho huấn luyện – so sánh:
  - tao_moi_truong(): phòng 16 m² có nắng, nhiệt độ ngoài trời đổi theo giờ và theo ngày,
                      số người đổi theo lịch (ngẫu nhiên theo seed)
  - BoAI_MLP        : MLP dự báo 10 phút + chọn (tần số, quạt) có hàm mục tiêu J nhỏ nhất
                      (cùng thuật toán với bộ điều khiển trong mophong_dieu_khien_ai.html / tools/sim.js)
Bộ điều khiển gốc của máy (bo mạch dàn lạnh) chạy sẵn trong môi trường khi dieu_khien="bo_mach".
-----------------------------------------------------------------------------
"""
from __future__ import annotations

import random

import numpy as np

from moi_truong_ac_inverter import MoiTruongACInverter, tao_du_lieu

T_SET = 25.0                                        # nhiệt độ đặt (mặc định của app)
DT_DK = 60                                          # chu kỳ ra quyết định của AI (s)
F_SET = [0, 20, 30, 40, 50, 60, 70, 80, 100]        # Hz – lệnh tần số AI được chọn (0 = dừng)
QL_SET = [55, 75, 100]                              # % quạt dàn lạnh: Thấp – Vừa – Cao (như remote)
RH_MAX = 65.0
# Vùng tiện nghi: [T_đặt − DUNG_LANH, T_đặt + DUNG_NONG] (gần với dải thermostat của bo mạch gốc: −1 … +0,5 K)
DUNG_NONG, DUNG_LANH = 0.3, 1.0
# Trọng số hàm mục tiêu J (giống DK.W trong tools/sim.js)
W = {"E": 1.0,    # điện năng: / kW trung bình
     "T": 3.0,    # nóng hơn vùng tiện nghi: / K²
     "TC": 1.0,   # lạnh hơn vùng tiện nghi: / K²
     "H": 1.0,    # RH vượt 65 %: / (10 %)²  (RH tính tối đa 100 %)
     "S": 0.05,   # đổi tần số: / 30 Hz
     "F": 0.1,    # đổi quạt dàn lạnh: / 25 %
     "ST": 0.3}   # mỗi lần đóng/ngắt máy nén


def chi_phi_tien_nghi(T, RH, tset, w=W):
    """Phần chi phí tiện nghi của hàm mục tiêu J."""
    nong = max(0.0, T - tset - DUNG_NONG)
    lanh = max(0.0, tset - DUNG_LANH - T)
    am = max(0.0, min(RH, 100.0) - RH_MAX) / 10
    return w["T"] * nong ** 2 + w["TC"] * lanh ** 2 + w["H"] * am ** 2

_D_CACHE = {}


def tao_moi_truong(seed=0, so_ngay=7, dieu_khien="ngoai", su_co=None, dt=5.0):
    """Môi trường với thời tiết, số người thay đổi theo seed (để có dữ liệu đa dạng)."""
    rng = random.Random(seed)
    phong = dict(dien_tich=16, so_nguoi=2, cach_nhiet="Trung bình", nang=True, tn_max=35.0, bien_thien=True,
                 t_dau=30.0, rh_dau=70, gio_dau=0)
    khoa = tuple(sorted((su_co or {}).items()))
    if khoa not in _D_CACHE:
        _D_CACHE[khoa] = tao_du_lieu("R32", 12000, su_co, phong)
    env = MoiTruongACInverter(dieu_khien=dieu_khien, dt=dt, D=_D_CACHE[khoa])
    env.tn_max_ngay = [rng.uniform(32.0, 38.0) for _ in range(so_ngay + 1)]
    lich = []
    for d in range(so_ngay + 1):
        gio = []
        for h in range(24):
            if h < 6 or h >= 22:
                n = 2                                        # ban đêm: 2 người ngủ
            elif d % 7 >= 5:
                n = rng.choice([0, 1, 2, 3, 3])              # cuối tuần
            elif 8 <= h < 17:
                n = rng.choice([0, 0, 1, 1, 2])              # giờ hành chính: thường vắng
            else:
                n = rng.choice([1, 2, 3, 3])
            gio.append(n)
        lich.append(gio)
    env.lich_nguoi = lambda t, L=lich: L[int(t // 86400) % len(L)][int(t // 3600) % 24]
    env.reset(t_dau=rng.uniform(27, 32), rh_dau=rng.uniform(60, 80), gio_dau=0)
    return env


class LichSu5Phut:
    """Bộ đệm 5 phút (61 mẫu × 5 s) – giống firmware: dT5, run5."""

    def __init__(self):
        self.T, self.C = [], []

    def them(self, T, comp):
        self.T.append(T); self.C.append(1.0 if comp else 0.0)
        if len(self.T) > 61:
            self.T.pop(0); self.C.pop(0)

    def dT5(self):
        return self.T[-1] - self.T[0] if len(self.T) >= 2 else 0.0

    def run5(self):
        c = self.C[-60:]
        return sum(c) / len(c) if c else 0.0


def ql_auto(T_room, tset, chay):
    """Quạt dàn lạnh theo quy luật Auto của bo mạch gốc."""
    return max(60.0, min(100.0, 60 + 40 * (T_room - tset) / 3)) if chay else 40.0


# ----------------------------------------------------------------------------- MLP
class MoHinhMLP:
    def __init__(self, npz_path):
        z = np.load(npz_path)
        self.x_mean, self.x_scale = z["x_mean"], z["x_scale"]
        self.y_mean, self.y_scale = z["y_mean"], z["y_scale"]
        self.x_min, self.x_max = z["x_min"], z["x_max"]
        nl = int(z["n_layers"])
        self.Wl = [z[f"W{i}"] for i in range(nl)]
        self.bl = [z[f"b{i}"] for i in range(nl)]

    def du_bao(self, X):
        a = (np.atleast_2d(X) - self.x_mean) / self.x_scale
        for i, (Wm, b) in enumerate(zip(self.Wl, self.bl)):
            a = a @ Wm + b
            if i < len(self.Wl) - 1:
                a = np.maximum(a, 0.0)
        return a * self.y_scale + self.y_mean


class BoAI_MLP:
    def __init__(self, mo_hinh: MoHinhMLP, w=None):
        self.m, self.w = mo_hinh, dict(W if w is None else w)
        self.f, self.ql = 0.0, 55.0

    def quyet_dinh(self, o, ls: LichSu5Phut, tset, kha_thi_bat=True):
        cands = [(f, q) for f in F_SET for q in QL_SET if (f == 0 or kha_thi_bat or o["comp"])]
        X = np.array([[o["T_room"], o["RH_room"], o["T_out"], ls.dT5(), ls.run5(), f, q, o["presence"]]
                      for f, q in cands])
        Y = self.m.du_bao(X)
        w, best, bJ = self.w, None, 1e18
        for (f, q), y in zip(cands, Y):
            tp, rp, pp = o["T_room"] + y[0], o["RH_room"] + y[1], max(0.0, y[2])
            J = (w["E"] * pp / 1000 + chi_phi_tien_nghi(tp, rp, tset, w) + w["S"] * abs(f - self.f) / 30
                 + w["F"] * abs(q - self.ql) / 25 + w["ST"] * (1.0 if (f > 0) != bool(o["cmd"]) else 0.0))
            if J < bJ:
                bJ, best = J, (f, q)
        self.f, self.ql = best
        return best
