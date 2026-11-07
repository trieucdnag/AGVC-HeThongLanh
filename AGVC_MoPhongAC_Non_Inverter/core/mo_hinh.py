"""
Mô hình nhiệt động tựa ổn định của máy điều hòa không khí NON-INVERTER – mono (máy nén tốc độ cố định) tiết lưu bằng ỐNG MAO.

Sơ đồ: máy nén rôto 1 pha (động cơ PSC, tụ ngâm) – dàn ngưng giải nhiệt gió (quạt 1 tốc độ) – phin lọc –
ống mao – dàn bay hơi (quạt lồng sóc 3 tốc độ) – van chặn/cửa nạp phía hút – bình tách lỏng – máy nén.

Ẩn số: nhiệt độ bay hơi Te, nhiệt độ ngưng tụ Tc, biến độ quá nhiệt u. Phương trình cân bằng:
    (1) lưu lượng qua máy nén = lưu lượng qua ống mao
    (2) năng suất lạnh phía môi chất = nhiệt nhận từ không khí qua dàn lạnh (ε-NTU)
    (3) nhiệt thải phía môi chất  = nhiệt thải ra không khí qua dàn nóng (ε-NTU)
Ống mao là tiết diện CỐ ĐỊNH, dòng chảy tới hạn (nghẹt): lưu lượng phụ thuộc chủ yếu áp suất và độ quá lạnh
môi chất vào ống, ít phụ thuộc áp suất bay hơi. Máy mono không tự chỉnh được lưu lượng như van EEV, nên độ quá
nhiệt thay đổi mạnh theo tải: phòng nóng (tải lớn) – dàn lạnh thiếu môi chất, SH lớn; phòng mát, quạt thấp
(tải nhỏ) – SH giảm, có thể về lỏng. Hệ thống ống mao nạp gas theo khối lượng (không có bình chứa) nên rất nhạy
với lượng gas nạp.
Các hệ số được hiệu chỉnh tại điểm định mức (Te = 8 °C, Tc = 47 °C, SH = 6 K, SC = 5 K, phòng 27 °C,
ngoài trời 35 °C, quạt dàn lạnh tốc độ cao). Mô hình phục vụ giảng dạy: đúng xu hướng, gần đúng về trị số.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np
from scipy.optimize import least_squares
import CoolProp.CoolProp as CP

from .tinh_chat import moi_chat as _mc, P_ATM

# --------------------------------------------------------------------------
MOI_CHAT = ("R32", "R410A", "R22")
BTU_H_TO_KW = 0.000293071
TE_DM, TC_DM, SH_DM, SC_DM = 8.0, 47.0, 6.0, 5.0
T_PHONG_DM, T_NGOAI_DM = 27.0, 35.0
VONG_QUAY = 2880 / 60          # vòng/s – động cơ 2 cực, lưới 50 Hz
U_NGUON, COS_PHI, ETA_DC = 220.0, 0.93, 0.86
K_GAS_DAN_LANH = 0.45
K_AM = 3.0
HO_VAN_RO, HO_VAN_MON = 0.30, 0.30
TON_THAT_VO = 0.12
SHR = 0.75
CP_KK, RHO_KK = 1.005, 1.18
# Quạt dàn lạnh 3 tốc độ (đầu dây động cơ L – M – H) và chế độ Turbo (Powerful)
QUAT_LANH = {"thap": 0.70, "vua": 0.85, "cao": 1.00, "turbo": 1.12}
TEN_QUAT = {"thap": "Thấp (L)", "vua": "Vừa (M)", "cao": "Cao (H)", "turbo": "Turbo"}
RPM_QUAT_LANH = 1200           # v/ph ở tốc độ cao
RPM_QUAT_NONG = 850            # v/ph (1 tốc độ)
P_QUAT_LANH, P_QUAT_NONG = 0.035, 0.065   # kW
# Lưới bảng trạng thái xác lập gửi sang giao diện
LUOI_TP = [float(v) for v in range(12, 39, 2)]   # nhiệt độ gió hồi (°C)
LUOI_TN = [float(v) for v in range(15, 48, 2)]   # nhiệt độ ngoài trời (°C)
LUOI_Q = ["thap", "vua", "cao", "turbo"]
# Chế độ Manual (t ngoài trời, t gió vào cố định): bảng theo tỉ lệ lưu lượng gió dàn lạnh (quạt đặt tay 30 – 110 %)
LUOI_QTAY = [0.30, 0.45, 0.60, 0.70, 0.85, 1.00, 1.12]
# ống mao tham khảo theo công suất: (đường kính trong mm, dài mm)
ONG_MAO = {9000: (1.2, 700), 12000: (1.4, 850), 18000: (1.6, 900), 24000: (1.8, 1000)}


@dataclass(frozen=True)
class TinhTrang:
    """Tình trạng thiết bị (sự cố) – giá trị 0 / 100 % là bình thường."""
    luong_gas: float = 100.0      # % lượng nạp định mức
    ban_dan_nong: float = 0.0     # % mức bẩn dàn nóng
    ban_dan_lanh: float = 0.0     # % mức bẩn dàn lạnh / lọc gió
    nghet: float = 0.0            # % nghẹt ống mao / phin lọc
    may_nen_yeu: float = 0.0      # % suy giảm máy nén
    quat_nong: float = 100.0      # % tốc độ quạt dàn nóng còn đạt (tụ quạt yếu/hỏng)
    quat_lanh: float = 100.0      # % lưu lượng gió dàn lạnh còn đạt (tụ quạt yếu)
    dai_ong_mao: float = 100.0    # % chiều dài ống mao so với chuẩn (thay sai ống)
    tu_may_nen: float = 0.0       # % hỏng tụ máy nén (100: không khởi động được)


def _phi(u: float) -> float:
    return min(0.98, max(u, 0.0) ** 1.5)


def _s_tu_u(u: float, dT: float) -> float:
    return u * dT if u >= 0 else u * 25.0


def _eps(UA: float, C: float) -> float:
    return 0.0 if C <= 1e-9 else 1.0 - math.exp(-max(UA, 0.0) / C)


class MayMono:
    """Máy điều hòa Non-Inverter (mono) đã hiệu chỉnh cho một môi chất và một cỡ công suất."""

    def __init__(self, moi_chat: str = "R32", cong_suat_btu: int = 12000):
        self.ten_mc = moi_chat
        self.mc = _mc(moi_chat)
        self.btu = cong_suat_btu
        self.Qo_dm = cong_suat_btu * BTU_H_TO_KW
        self.ong_mao = ONG_MAO.get(cong_suat_btu, (1.4, 850))
        self._hieu_chinh()

    # ---------------- các khâu ----------------
    def _h1(self, Te, s):
        mc = self.mc
        if s < 0:
            x = max(0.3, 1 + s / 40.0)
            return mc.h_l(Te) + x * (mc.h_v(Te) - mc.h_l(Te)), x
        return mc.h_v(Te) + mc.cp_hut(Te) * s, 1.0

    def _h3(self, Tc, SC, x3):
        mc = self.mc
        if x3 > 0:
            return mc.h_l(Tc) + x3 * (mc.h_v(Tc) - mc.h_l(Tc))
        return mc.h_l(Tc - SC)

    def _rho3(self, Tc, x3):
        mc = self.mc
        if x3 > 0:
            return 1.0 / (x3 / mc.rho_v(Tc) + (1 - x3) / mc.rho_l(Tc))
        return mc.rho_l(Tc)

    def _may_nen(self, Te, Tc, h1, yeu):
        """Máy nén rôto tốc độ cố định. Trả về (m, h2)."""
        mc = self.mc
        PR = mc.p_sat(Tc) / mc.p_sat(Te)
        lam = HO_VAN_RO * yeu
        eta_v = max(0.2, 0.98 - 0.03 * PR) * (1 - HO_VAN_MON * yeu)
        eta_is = max(0.45, 0.72 - 0.008 * (PR - 2.8) ** 2) * (1 - 0.12 * yeu)

        def nen(h_vao):
            t_vao = Te + max(0.0, (h_vao - mc.h_v(Te)) / mc.cp_hut(Te))
            return h_vao + mc.dh_is(Te, Tc, t_vao) / eta_is * (1 - TON_THAT_VO)

        h_vao = h1
        h2 = nen(h_vao)
        for _ in range(20 if lam > 0 else 0):
            h_moi = (1 - lam) * h1 + lam * h2
            if abs(h_moi - h_vao) < 0.01:
                break
            h_vao = h_moi
            h2 = nen(h_vao)
        if h_vao >= mc.h_v(Te):
            rho = mc.rho_hut(Te, Te + (h_vao - mc.h_v(Te)) / mc.cp_hut(Te))
        else:                                   # hơi ẩm: khối lượng riêng hỗn hợp đồng nhất
            x = (h_vao - mc.h_l(Te)) / (mc.h_v(Te) - mc.h_l(Te))
            rho = 1.0 / (x / mc.rho_v(Te) + (1 - x) / mc.rho_l(Te))
        m = (1 - lam) * rho * self.Vd * VONG_QUAY * eta_v
        return m, h2

    def _ong_mao(self, Tc, Te, SC, x3, rho3):
        """Lưu lượng qua ống mao (dòng tới hạn): phụ thuộc áp suất vào, độ quá lạnh; ít phụ thuộc áp suất ra."""
        Pc, Pe = self.mc.p_sat(Tc), self.mc.p_sat(Te)
        return (self.K_mao * math.sqrt(rho3 * Pc) * (1 + 0.02 * SC) * (1 - 0.3 * Pe / Pc)
                * max(0.05, 1 - 1.2 * x3))

    # ---------------- hiệu chỉnh ----------------
    def _hieu_chinh(self):
        mc = self.mc
        h1, _ = self._h1(TE_DM, SH_DM)
        h3 = self._h3(TC_DM, SC_DM, 0.0)
        m = self.Qo_dm / (h1 - h3)
        self.m_dm = m
        self.Vd = 1.0
        m1, h2 = self._may_nen(TE_DM, TC_DM, h1, 0.0)
        self.Vd = m / m1
        Qk = m * (h2 - h3)
        self.T2_dm = mc.t_day(TC_DM, h2)
        V_lanh = 0.060 * self.Qo_dm
        self.V_lanh = V_lanh
        self.C_lanh = V_lanh * RHO_KK * CP_KK / SHR
        eps = self.Qo_dm / (self.C_lanh * (T_PHONG_DM - TE_DM))
        UA2 = -math.log(1 - eps) * self.C_lanh
        self.UA_lanh = UA2 / (1 - _phi(SH_DM / (T_PHONG_DM - TE_DM)))
        V_nong = 0.140 * self.Qo_dm
        self.V_nong = V_nong
        self.C_nong = V_nong * RHO_KK * CP_KK
        eps = Qk / (self.C_nong * (TC_DM - T_NGOAI_DM))
        self.UA_nong = -math.log(1 - eps) * self.C_nong
        self.K_mao = 1.0
        self.K_mao = m / self._ong_mao(TC_DM, TE_DM, SC_DM, 0.0, self._rho3(TC_DM, 0.0))
        self.W_dm = self._cong_dien(m, h1, h2)
        self.I_dm = self.W_dm * 1000 / (U_NGUON * COS_PHI)

    def _cong_dien(self, m, h1, h2):
        return m * (h2 - h1) / (1 - TON_THAT_VO) / ETA_DC + 0.012 * self.Qo_dm

    # ---------------- giải trạng thái xác lập ----------------
    def giai(self, tp: float, tn: float, quat: float, tt: TinhTrang = TinhTrang(), z0=None) -> dict:
        """tp: nhiệt độ gió hồi; tn: ngoài trời; quat: tỉ lệ lưu lượng gió dàn lạnh (0,7 … 1,12)."""
        mc = self.mc
        c = tt.luong_gas / 100
        c0 = 1 - 5 / 45
        phi_dm = _phi(SH_DM / (T_PHONG_DM - TE_DM))

        def phan_bo_gas(u, x1):
            g = (1 - _phi(u)) / (1 - phi_dm) + K_AM * max(0.0, 1 - x1)
            c_hd = c - K_GAS_DAN_LANH * (g - 1)
            SC = float(np.clip(5 + (c_hd - 1) * 45, 0, 22))
            x3 = float(np.clip((c0 - c_hd) * 0.8, 0, 0.35))
            return (0.0 if x3 > 0 else SC), x3

        q_l = max(quat * tt.quat_lanh / 100, 0.03)
        q_n = max(tt.quat_nong / 100, 0.08)
        bl, bn = tt.ban_dan_lanh / 100, tt.ban_dan_nong / 100
        C_l = self.C_lanh * q_l * (1 - 0.6 * bl)
        UA_l = self.UA_lanh * q_l ** 0.6 * (1 - 0.5 * bl)
        C_n = self.C_nong * q_n * (1 - 0.3 * bn)
        UA_n0 = self.UA_nong * q_n ** 0.6 * (1 - 0.6 * bn)
        yeu = tt.may_nen_yeu / 100
        k_mao = (1 - 0.92 * tt.nghet / 100) / math.sqrt(max(tt.dai_ong_mao, 20) / 100)

        def UA_nong(SC):
            return UA_n0 * (1 - float(np.clip((SC - 5) / 35, 0, 0.6)))

        def he(z):
            Te, Tc, u = z
            s = _s_tu_u(u, tp - Te)
            h1, x1 = self._h1(Te, s)
            SC, x3 = phan_bo_gas(u, x1)
            h3 = self._h3(Tc, SC, x3)
            m_c, h2 = self._may_nen(Te, Tc, h1, yeu)
            m_v = self._ong_mao(Tc, Te, SC, x3, self._rho3(Tc, x3)) * k_mao
            phi = _phi(u)
            Qo_kk = _eps(UA_l * (1 - phi), C_l) * C_l * (tp - Te)
            Qk_kk = _eps(UA_nong(SC), C_n) * C_n * (Tc - tn)
            return [(m_c - m_v) / self.m_dm, (m_c * (h1 - h3) - Qo_kk) / self.Qo_dm,
                    (m_c * (h2 - h3) - Qk_kk) / self.Qo_dm]

        lo = [-28.0, tn + 0.3, -1.0]
        hi = [tp - 0.3, min(mc.Tcrit - 4.0, 64.0), 0.97]
        doan = [[tp - 19, tn + 12, 0.3], [tp - 26, tn + 18, 0.6], [tp - 12, tn + 7, 0.1],
                [tp - 30, tn + 22, 0.85], [tp - 14, tn + 14, -0.2]]
        if z0 is not None:
            doan = [list(z0)] + doan
        best = None
        for z in doan:
            z = [float(np.clip(z[i], lo[i] + 0.05, hi[i] - 0.05)) for i in range(3)]
            try:
                sol = least_squares(he, z, bounds=(lo, hi), xtol=1e-9, ftol=1e-10, gtol=1e-10,
                                    max_nfev=200, diff_step=1e-4)
            except Exception:
                continue
            if best is None or sol.cost < best.cost:
                best = sol
            if sol.cost < 1e-8:
                break
        Te, Tc, u = best.x
        hoi_tu = best.cost < 1e-5
        s = _s_tu_u(u, tp - Te)
        h1, x1 = self._h1(Te, s)
        SC, x3 = phan_bo_gas(u, x1)
        h3 = self._h3(Tc, SC, x3)
        m, h2 = self._may_nen(Te, Tc, h1, yeu)
        W = self._cong_dien(m, h1, h2)
        Qo, Qk = m * (h1 - h3), m * (h2 - h3)
        T2 = mc.t_day(Tc, h2)
        x4 = (h3 - mc.h_l(Te)) / (mc.h_v(Te) - mc.h_l(Te))
        return dict(
            Te=Te, Tc=Tc, SH=s, SC=SC if x3 == 0 else 0.0, x3=x3, x1=x1, x4=x4, m=m, Qo=Qo, Qk=Qk, W=W,
            I=W * 1000 / (U_NGUON * COS_PHI), T2=T2, T1=Te + max(0.0, s), T3=Tc - (SC if x3 == 0 else 0.0),
            h1=h1, h2=h2, h3=h3, h4=h3, COP=Qo / W if W > 0 else 0.0,
            t_cap=max(tp - Qo / C_l, Te + 0.5), t_nong_ra=min(tn + Qk / C_n, Tc - 0.5),
            phi=_phi(u), hoi_tu=bool(hoi_tu),
            vuot=bool((not hoi_tu) and Tc > hi[1] - 0.3), z=(float(Te), float(Tc), float(u)),
        )

    def luoi(self, tt: TinhTrang = TinhTrang()) -> dict:
        """Bảng trạng thái xác lập trên lưới (quạt, t ngoài trời, t gió hồi) cho bộ mô phỏng thời gian thực."""
        truong = ["Te", "Tc", "SH", "SC", "x3", "x1", "x4", "m", "Qo", "W", "I", "T2", "h1", "h2", "h3", "phi"]
        out = {k: [] for k in truong}
        vuot = []
        for q in LUOI_Q:
            z_cot = None
            for tn in LUOI_TN:
                z = z_cot
                for j, tp in enumerate(LUOI_TP):
                    r = self.giai(tp, tn, QUAT_LANH[q], tt, z)
                    z = r["z"]
                    if j == 0:
                        z_cot = z
                    for k in truong:
                        out[k].append(round(float(r[k]), 4))
                    vuot.append(int(r["vuot"] or not r["hoi_tu"]))
        out = {k: v for k, v in out.items()}
        out["vuot"] = vuot
        return out

    def luoi_tay(self, tp: float, tn: float, tt: TinhTrang = TinhTrang()) -> dict:
        """Chế độ Manual: bảng trạng thái xác lập tại t gió vào tp, t ngoài trời tn cố định, theo tỉ lệ lưu lượng gió
        dàn lạnh (LUOI_QTAY) – tình trạng thiết bị tt đã gồm độ bẩn hai dàn, tốc độ quạt dàn nóng đặt tay."""
        truong = ["Te", "Tc", "SH", "SC", "x3", "x1", "x4", "m", "Qo", "W", "I", "T2", "h1", "h2", "h3", "phi"]
        out = {k: [] for k in truong}
        vuot, z = [], None
        for q in reversed(LUOI_QTAY):                    # từ gió lớn về nhỏ: nghiệm trước làm điểm khởi động
            r = self.giai(tp, tn, q, tt, z)
            z = r["z"]
            for k in truong:
                out[k].append(round(float(r[k]), 4))
            vuot.append(int(r["vuot"] or not r["hoi_tu"]))
        out = {k: v[::-1] for k, v in out.items()}
        out["vuot"] = vuot[::-1]
        return out


# --------------------------------------------------------------------------
# Kịch bản sự cố
# --------------------------------------------------------------------------
KICH_BAN = {
    "Vận hành bình thường": {},
    "Thiếu gas (rò rỉ)": {"luong_gas": 60.0},
    "Dư gas (nạp quá)": {"luong_gas": 125.0},
    "Dàn nóng bám bẩn": {"ban_dan_nong": 75.0},
    "Tụ quạt dàn nóng hỏng (quạt không quay)": {"quat_nong": 0.0},
    "Tụ quạt dàn nóng yếu (quạt quay chậm)": {"quat_nong": 45.0},
    "Tắc ống mao / phin lọc": {"nghet": 70.0},
    "Ống mao quá ngắn (thay sai)": {"dai_ong_mao": 60.0},
    "Dàn lạnh bẩn / lọc gió tắc": {"ban_dan_lanh": 80.0},
    "Tụ quạt dàn lạnh yếu (gió yếu)": {"quat_lanh": 55.0},
    "Máy nén yếu (hở van, mòn)": {"may_nen_yeu": 60.0},
    "Tụ máy nén hỏng (không khởi động)": {"tu_may_nen": 100.0},
}
MAC_DINH_SU_CO = {f: v for f, v in TinhTrang().__dict__.items()}
GIOI_HAN = {"luong_gas": (40, 140), "ban_dan_nong": (0, 100), "ban_dan_lanh": (0, 100), "nghet": (0, 90),
            "may_nen_yeu": (0, 80), "quat_nong": (0, 100), "quat_lanh": (30, 100), "dai_ong_mao": (50, 160),
            "tu_may_nen": (0, 100)}
TEN_THONG_SO = {"luong_gas": "Lượng gas nạp (% định mức)", "ban_dan_nong": "Mức bẩn dàn nóng (%)",
                "ban_dan_lanh": "Mức bẩn dàn lạnh / lọc gió (%)", "nghet": "Mức nghẹt ống mao / phin lọc (%)",
                "may_nen_yeu": "Mức suy giảm máy nén (%)", "quat_nong": "Tốc độ quạt dàn nóng còn đạt (%)",
                "quat_lanh": "Lưu lượng gió dàn lạnh còn đạt (%)", "dai_ong_mao": "Chiều dài ống mao so với chuẩn (%)",
                "tu_may_nen": "Mức hỏng tụ máy nén (%)"}


def diem_trang_thai(fl: str, Te: float, Tc: float, h: dict) -> dict:
    """Thông số đầy đủ (CoolProp) của 4 điểm nút để hiển thị bảng: T, P, h, s, x."""
    Pe, Pc = CP.PropsSI("P", "T", Te + 273.15, "Q", 1, fl), CP.PropsSI("P", "T", Tc + 273.15, "Q", 1, fl)
    ra = {}
    for k, P in (("1", Pe), ("2", Pc), ("3", Pc), ("4", Pe)):
        hh = h[k] * 1000
        try:
            T = CP.PropsSI("T", "P", P, "H", hh, fl) - 273.15
            s = CP.PropsSI("S", "P", P, "H", hh, fl) / 1000
            x = CP.PropsSI("Q", "P", P, "H", hh, fl)
        except ValueError:
            T, s, x = float("nan"), float("nan"), -1
        ra[k] = dict(T=T, P=P, h=h[k], s=s, x=x if 0 <= x <= 1 else None)
    return ra


def ap_du(P: float) -> float:
    return (P - P_ATM) / 1e5
