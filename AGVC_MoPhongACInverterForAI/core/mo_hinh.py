"""
Mô hình nhiệt động tựa ổn định của hệ thống lạnh một cấp nén hơi
(máy nén – dàn ngưng – van tiết lưu – dàn bay hơi).

Ẩn số: nhiệt độ bay hơi Te, nhiệt độ ngưng tụ Tc, độ quá nhiệt s (s < 0: hơi ẩm về máy nén).
Phương trình cân bằng:
    (1) lưu lượng qua máy nén = lưu lượng qua van tiết lưu
    (2) năng suất lạnh phía môi chất = nhiệt nhận từ không khí qua dàn lạnh (ε-NTU)
    (3) nhiệt thải phía môi chất  = nhiệt thải ra không khí qua dàn nóng (ε-NTU)
Các hệ số UA, thể tích quét máy nén, tiết diện van được hiệu chỉnh tự động
tại điểm định mức (Te = 9 °C, Tc = 47 °C, SH = 6 K, SC = 5 K, 60 Hz).

Mô hình phục vụ giảng dạy: định tính đúng xu hướng, định lượng ở mức gần đúng.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field, replace

import numpy as np
from scipy.optimize import least_squares, brentq
import CoolProp.CoolProp as CP

# --------------------------------------------------------------------------
# Dữ liệu môi chất
# --------------------------------------------------------------------------
MOI_CHAT = {
    # ngưỡng ngắt áp cao/áp thấp (áp suất tuyệt đối, Pa) – giá trị điển hình
    "R32":   {"ten": "R32",   "hp_trip": 4.15e6, "lp_trip": 0.25e6},
    "R410A": {"ten": "R410A", "hp_trip": 4.15e6, "lp_trip": 0.25e6},
    "R22":   {"ten": "R22",   "hp_trip": 2.75e6, "lp_trip": 0.15e6},
}

BTU_H_TO_KW = 0.000293071
P_ATM = 101325.0

# Điểm định mức dùng để hiệu chỉnh
TE_DM, TC_DM, SH_DM, SC_DM, F_DM = 9.0, 47.0, 6.0, 5.0, 60.0
T_PHONG_DM, T_NGOAI_DM = 27.0, 35.0
# Van tiết lưu điện tử (EEV) dẫn động bằng động cơ bước
XUNG_MAX = 450             # xung, ứng với 4,5 vòng kim van (100 xung/vòng)
XUNG_CHET = 30             # xung, vùng kim van chưa rời đế (van còn đóng kín)
XUNG_DM = 270              # xung, độ mở tại điểm định mức (SH = 6 K)
K_GAS_DAN_LANH = 0.45      # tỉ lệ lượng gas nằm trong dàn lạnh ở điểm định mức
K_AM = 3.0                 # hệ số giữ lỏng khi hơi ẩm về máy nén
HO_VAN_RO = 0.30           # máy nén yếu: tỉ lệ hơi nén rò ngược tối đa
HO_VAN_MON = 0.30          # máy nén yếu: tỉ lệ hụt thể tích hút tối đa
TON_THAT_VO = 0.12         # tỉ lệ công nén tỏa nhiệt qua vỏ máy nén
TD_BAO_VE = 115.0          # °C, ngưỡng bảo vệ nhiệt độ đầu đẩy (cảm biến TD)
# Bộ điều khiển EEV chế độ Auto
SH_DAT_MD = 5.0            # K, độ quá nhiệt mục tiêu mặc định
TD_DK_MD = 100.0           # °C, nhiệt độ đầu đẩy bắt đầu mở thêm van (điều khiển hạ TD)
SH_MIN_TD = 1.0            # K, độ quá nhiệt nhỏ nhất cho phép khi mở van hạ TD
XUNG_MIN_AUTO = 50         # xung, độ mở nhỏ nhất khi máy nén chạy ở chế độ Auto
XUNG_CHO = 200             # xung, vị trí chờ khi máy nén dừng (Auto)
# Chế độ vận hành toàn hệ thống Auto (như điều khiển từ remote)
T_DAT_MD = 24.0            # °C, nhiệt độ phòng cài đặt mặc định
F_MIN_AUTO, F_MAX_AUTO = 20.0, 100.0   # Hz, giới hạn tần số máy nén khi chạy Auto
DT_MAX = 4.0               # K, phòng nóng hơn cài đặt từ 4 K trở lên: máy nén chạy tần số cao nhất
DT_TAT = -1.0              # K, phòng lạnh hơn cài đặt 1 K: máy nén tạm dừng (thermo-OFF)
QL_THERMO_OFF = 40.0       # %, quạt dàn lạnh khi thermo-OFF
# Remote điều khiển (chế độ vận hành Auto)
QUAT_RM = {"thap": 55.0, "vua": 75.0, "cao": 100.0}   # %, tốc độ quạt dàn lạnh chọn trên remote
F_MAX_ECO = 70.0           # Hz, ECO: giới hạn tần số máy nén (giảm công suất điện)
F_MAX_DRY = 45.0           # Hz, DRY: tần số tối đa khi hút ẩm
QL_DRY = 40.0              # %, DRY: quạt dàn lạnh chạy rất thấp để dàn lạnh sâu, ngưng ẩm nhiều
SLEEP_DT = 1.0             # K, SLEEP: nhiệt độ cài đặt hiệu lực tăng thêm (giai đoạn sau 1 giờ)
# Xung tiền định: x = XUNG_DM·K·(f/60)^n·(1 + a·Δt_ngoài)·(1 + b·Δt_phòng)·(1 + c·ΔSH) – lập từ trạng thái chuẩn
FF_K, FF_N, FF_TN, FF_TP, FF_SH = 1.01, 0.43, -0.0112, 0.0227, -0.0225
SHR = 0.75                 # hệ số nhiệt hiện, dùng cp tương đương cho không khí ẩm
CP_KK = 1.005              # kJ/kg.K
RHO_KK = 1.18              # kg/m3


# --------------------------------------------------------------------------
# Thông số đầu vào
# --------------------------------------------------------------------------
@dataclass
class ThongSo:
    moi_chat: str = "R32"
    cong_suat_btu: int = 12000
    tan_so: float = 60.0          # Hz, 0 = máy nén dừng
    quat_lanh: float = 100.0      # % tốc độ quạt dàn lạnh
    quat_nong: float = 100.0      # % tốc độ quạt dàn nóng
    t_phong: float = 27.0         # °C, nhiệt độ gió hồi
    t_ngoai: float = 35.0         # °C, nhiệt độ ngoài trời
    xung_eev: float = XUNG_DM     # Manual: xung điều khiển EEV, 0 … 450 (4,5 vòng)
    che_do_eev: str = "manual"    # "manual" | "auto"
    sh_dat: float = SH_DAT_MD     # Auto: độ quá nhiệt mục tiêu (K)
    td_dk: float = TD_DK_MD       # Auto: nhiệt độ đầu đẩy bắt đầu mở thêm van (°C)
    che_do_ht: str = "manual"     # chế độ vận hành toàn hệ thống: "manual" | "auto"
    t_dat: float = T_DAT_MD       # Auto hệ thống: nhiệt độ phòng cài đặt (°C)
    rm_mode: str = "cool"         # remote: "cool" | "dry" | "fan"
    rm_quat: str = "auto"         # remote: "auto" | "thap" | "vua" | "cao"
    rm_turbo: bool = False        # remote: TURBO (Powerful) – chạy tần số cao nhất, quạt cao
    rm_eco: bool = False          # remote: ECO – giới hạn tần số máy nén
    rm_sleep: bool = False        # remote: SLEEP – cài đặt hiệu lực +1 K, quạt thấp
    luong_gas: float = 100.0      # % lượng nạp định mức
    ban_dan_nong: float = 0.0     # % mức bẩn dàn nóng
    ban_dan_lanh: float = 0.0     # % mức bẩn dàn trao đổi nhiệt dàn lạnh (bụi, màng nhầy bám cánh: giảm gió + giảm truyền nhiệt)
    ban_loc: float = 0.0          # % mức bẩn lưới lọc dàn lạnh (tăng trở lực gió)
    ban_long_soc: float = 0.0     # % mức bẩn quạt lồng sóc (bụi bám cánh: quạt đủ vòng quay nhưng đẩy ít gió)
    nghet_tiet_luu: float = 0.0   # % mức nghẹt van tiết lưu / phin lọc
    may_nen_yeu: float = 0.0      # % suy giảm máy nén (hở van, mòn) – app cho AI không dùng (giữ để tương thích)
    quan_gio: float = 0.0         # K, quẩn gió nóng: gió vào dàn nóng nóng hơn ngoài trời (ở tần số tối đa)
    eev_ket: float = 0.0          # xung, van EEV hỏng (cuộn dây / động cơ bước): kim van kẹt tại vị trí này; 0 = bình thường


@dataclass
class DiemTrangThai:
    T: float      # °C
    P: float      # Pa (tuyệt đối)
    h: float      # kJ/kg
    s: float      # kJ/kg.K
    x: float | None  # độ khô (None nếu ngoài vùng hơi bão hòa)


@dataclass
class KetQua:
    dang_chay: bool
    hoi_tu: bool
    moi_chat: str
    Te: float = 0.0
    Tc: float = 0.0
    Pe: float = 0.0
    Pc: float = 0.0
    SH: float = 0.0               # K (âm = về lỏng)
    SC: float = 0.0               # K
    x_vao_van: float = 0.0        # độ khô môi chất trước van (bọt ở mắt ga)
    x_ra_dan_lanh: float = 1.0
    m: float = 0.0                # kg/s
    Qo: float = 0.0               # kW
    Qk: float = 0.0               # kW
    W: float = 0.0                # kW điện máy nén
    COP: float = 0.0
    I: float = 0.0                # A
    do_mo_van: float = 0.0        # 0..1
    t_gio_lanh_ra: float = 0.0    # °C
    t_gio_nong_ra: float = 0.0    # °C
    t_gio_vao_dn: float = 0.0     # °C gió vào dàn nóng (= ngoài trời + quẩn gió nóng)
    T_day: float = 0.0            # °C nhiệt độ đầu đẩy
    ngat: str = ""                # "" | "HP" | "LP": bảo vệ áp suất tác động
    vuot_mien: bool = False       # nghiệm chạm giới hạn miền tính
    z: tuple = ()                 # nghiệm (Te, Tc, u) – dùng khởi động lần giải sau
    # ---- van tiết lưu điện tử ----
    che_do_eev: str = "manual"    # "manual" | "auto"
    xung: float = 0.0             # số xung đang cấp cho EEV
    xung_ff: float = 0.0          # Auto: xung tiền định theo tần số, nhiệt độ
    sh_dat: float = 0.0           # Auto: độ quá nhiệt mục tiêu đang dùng
    td_bao_ve: bool = False       # Auto: đang mở thêm van để hạ nhiệt độ đầu đẩy
    van_bao_hoa: str = ""         # Auto: "max" | "min" – van chạm giới hạn, không đạt mục tiêu
    # ---- giá trị vận hành thực tế (Manual: theo người dùng đặt; Auto hệ thống: bộ điều khiển chọn) ----
    che_do_ht: str = "manual"
    f_tt: float = 0.0             # Hz
    t_phong_tt: float = 0.0       # °C nhiệt độ phòng (gió hồi)
    quat_lanh_tt: float = 0.0     # %
    quat_nong_tt: float = 0.0     # %
    t_dat: float = 0.0            # °C nhiệt độ cài đặt hiệu lực (Auto hệ thống, đã cộng SLEEP)
    t_dat_rm: float = 0.0         # °C nhiệt độ cài đặt trên remote
    trang_thai_ht: str = ""       # Auto: "max" | "giam" | "min" | "turbo" | "eco" | "dry" | "fan" | "thermo_off" | "off"
    diem: dict = field(default_factory=dict)
    canh_bao: list = field(default_factory=list)


# --------------------------------------------------------------------------
# Hàm phụ trợ
# --------------------------------------------------------------------------
def _softclip(v: float, lo: float, hi: float, k: float = 40.0) -> float:
    """Kẹp mềm v vào [lo, hi] (khả vi, giúp bộ giải hội tụ)."""
    def sp(z):
        z = k * z
        return (z if z > 30 else math.log1p(math.exp(z))) / k
    return lo + sp(v - lo) - sp(v - hi)


def _phi(u: float) -> float:
    """Tỉ lệ diện tích dàn lạnh dành cho quá nhiệt, u = SH / (t_phòng - Te)."""
    return min(0.98, max(u, 0.0) ** 1.5)


def _s_tu_u(u: float, dT: float) -> float:
    """Đổi biến: u>=0 -> độ quá nhiệt; u<0 -> hơi ẩm (s âm)."""
    return u * dT if u >= 0 else u * 25.0


def xung_thuc(ts) -> float:
    """Vị trí thực của kim van: bằng số xung bo mạch phát, trừ khi van hỏng (kim kẹt tại ts.eev_ket)."""
    return ts.eev_ket if getattr(ts, "eev_ket", 0.0) > 0 else ts.xung_eev


def do_mo_eev(xung: float) -> float:
    """Độ mở tương đối (0…1) của EEV theo số xung: đóng kín trong vùng chết, sau đó tuyến tính."""
    return min(1.0, max(0.0, (xung - XUNG_CHET) / (XUNG_MAX - XUNG_CHET)))


def t_gio_vao_dn(ts, f: float) -> float:
    """Nhiệt độ gió vào dàn nóng (°C). Quẩn gió nóng: một phần gió nóng thổi ra bị hút ngược lại (dàn nóng sát tường,
    các dàn nóng thổi vào nhau, bị che chắn) – độ tăng tỉ lệ với nhiệt thải, ở đây lấy theo tần số máy nén.
    Cảm biến nhiệt độ ngoài trời của dàn nóng đặt ở cửa gió vào nên cũng đọc giá trị này."""
    return ts.t_ngoai + ts.quan_gio * min(1.0, max(f, 0.0) / F_MAX_AUTO)


def _b(pct: float) -> float:
    return min(max(pct / 100, 0.0), 1.0)


def he_so_gio_lanh(ban_loc: float = 0.0, ban_dan: float = 0.0, ban_long_soc: float = 0.0) -> float:
    """Tỉ lệ lưu lượng gió dàn lạnh còn lại (cùng tốc độ quạt) theo mức bẩn (%) của lưới lọc, dàn trao đổi nhiệt, quạt lồng sóc
    (giống app MophongACNonInverterforAI). Quạt lồng sóc của dàn lạnh treo tường có đặc tính dốc: bẩn nhẹ giảm gió ít, bẩn
    nặng làm gió tụt nhanh. Lưới lọc 50 % → 0,71 · 80 % → 0,42 · 100 % (bít gần kín) → 0,15; dàn lạnh 50 % → 0,76 ·
    80 % → 0,53 · 100 % (bụi, màng nhầy bít khe cánh) → 0,30 (kèm giảm hệ số truyền nhiệt, xem HS_BAN_DAN_LANH);
    lồng sóc 50 % → 0,74 · 80 % → 0,51 · 100 % → 0,30 (cánh bám bụi dày mất biên dạng, quạt vẫn đủ vòng quay)."""
    a, b, c = _b(ban_loc), _b(ban_dan), _b(ban_long_soc)
    return (1 - 0.5 * a - 0.35 * a * a * a) * (1 - 0.4 * b - 0.3 * b * b * b) * (1 - 0.45 * c - 0.25 * c * c * c)


HS_BAN_DAN_LANH = 0.4      # bụi bám cánh dàn lạnh: hệ số truyền nhiệt × (1 − 0,4·mức bẩn) ngoài phần giảm theo lưu lượng gió


def _eps(UA: float, C: float) -> float:
    """Hiệu suất trao đổi nhiệt khi một phía chuyển pha (Cr = 0)."""
    if C <= 1e-9:
        return 0.0
    return 1.0 - math.exp(-max(UA, 0.0) / C)


class HeThongLanh:
    """Bộ mô hình đã hiệu chỉnh cho một môi chất và một cỡ công suất."""

    def __init__(self, moi_chat: str = "R32", cong_suat_btu: int = 12000):
        self.mc = moi_chat
        self.fl = MOI_CHAT[moi_chat]["ten"]
        self.Tcrit = CP.PropsSI("Tcrit", self.fl) - 273.15
        self.Qo_dm = cong_suat_btu * BTU_H_TO_KW
        self._hieu_chinh()

    # ---------------- tính chất ----------------
    def psat(self, T):
        return CP.PropsSI("P", "T", T + 273.15, "Q", 1, self.fl)

    def tsat(self, P):
        return CP.PropsSI("T", "P", P, "Q", 1, self.fl) - 273.15

    def _h1(self, Te, Pe, s):
        """Entanpi đầu hút theo độ quá nhiệt s (s<0: hơi ẩm, x = 1 + s/40)."""
        hg = CP.PropsSI("H", "P", Pe, "Q", 1, self.fl) / 1000
        if s < 0:
            hf = CP.PropsSI("H", "P", Pe, "Q", 0, self.fl) / 1000
            x = max(0.3, 1 + s / 40.0)
            return hf + x * (hg - hf), x
        if s < 0.3:
            h03 = CP.PropsSI("H", "P", Pe, "T", Te + 273.15 + 0.3, self.fl) / 1000
            return hg + (h03 - hg) * s / 0.3, 1.0
        return CP.PropsSI("H", "P", Pe, "T", Te + 273.15 + s, self.fl) / 1000, 1.0

    def _h3(self, Tc, Pc, SC, x3):
        if x3 > 0:
            return CP.PropsSI("H", "P", Pc, "Q", x3, self.fl) / 1000
        if SC < 0.2:
            hf = CP.PropsSI("H", "P", Pc, "Q", 0, self.fl) / 1000
            h02 = CP.PropsSI("H", "P", Pc, "T", Tc + 273.15 - 0.2, self.fl) / 1000
            return hf + (h02 - hf) * SC / 0.2
        return CP.PropsSI("H", "P", Pc, "T", Tc + 273.15 - SC, self.fl) / 1000

    def _rho_vao_van(self, Pc, Tc, SC, x3):
        if x3 > 0:
            rl = CP.PropsSI("D", "P", Pc, "Q", 0, self.fl)
            rg = CP.PropsSI("D", "P", Pc, "Q", 1, self.fl)
            return 1.0 / (x3 / rg + (1 - x3) / rl)
        return CP.PropsSI("D", "P", Pc, "Q", 0, self.fl)

    def _may_nen(self, Pe, Pc, h1, f, yeu):
        """Trả về (m, h2, eta_v, eta_is, rho_vao).

        Máy nén yếu (hở van, mòn rôto/cánh gạt) được mô phỏng bằng rò rỉ trong: một phần λ hơi
        đã nén ở áp suất cao lọt ngược về buồng hút (tiết lưu đẳng entanpi, mang theo h2), trộn với
        hơi hút rồi bị nén lại. Hệ quả: lưu lượng cấp ra giảm, hơi đầu nén nóng hơn nên nhiệt độ
        đầu đẩy tăng, công nén riêng tăng.
        """
        fl = self.fl
        PR = Pc / Pe
        lam = HO_VAN_RO * yeu                              # tỉ lệ lưu lượng rò ngược
        eta_v = max(0.2, 0.98 - 0.03 * PR) * (1 - HO_VAN_MON * yeu)   # mòn: hụt thể tích hút
        eta_is = max(0.45, 0.72 - 0.008 * (PR - 2.8) ** 2) * (1 - 0.12 * yeu)

        def nen(h_vao):
            s_vao = CP.PropsSI("S", "P", Pe, "H", h_vao * 1000, fl)
            h2s = CP.PropsSI("H", "P", Pc, "S", s_vao, fl) / 1000
            # một phần công nén tỏa ra môi trường qua vỏ máy nén
            return h_vao + (h2s - h_vao) / eta_is * (1 - TON_THAT_VO)

        h_vao = h1
        h2 = nen(h_vao)
        if lam > 0:
            for _ in range(30):                            # lặp điểm bất động: h_vao = (1-λ)h1 + λh2
                h_moi = (1 - lam) * h1 + lam * h2
                if abs(h_moi - h_vao) < 0.01:
                    break
                h_vao = h_moi
                h2 = nen(h_vao)
        rho_vao = CP.PropsSI("D", "P", Pe, "H", h_vao * 1000, fl)
        m = (1 - lam) * rho_vao * self.Vd * f * eta_v       # lưu lượng thực cấp vào hệ thống
        return m, h2, eta_v, eta_is, rho_vao

    # ---------------- hiệu chỉnh tại điểm định mức ----------------
    def _hieu_chinh(self):
        Pe = self.psat(TE_DM)
        Pc = self.psat(TC_DM)
        h1, _ = self._h1(TE_DM, Pe, SH_DM)
        h3 = self._h3(TC_DM, Pc, SC_DM, 0.0)
        m = self.Qo_dm / (h1 - h3)
        self.m_dm = m

        # máy nén: thể tích quét
        self.Vd = 1.0
        _, h2, eta_v, _, rho1 = self._may_nen(Pe, Pc, h1, F_DM, 0.0)
        self.Vd = m / (rho1 * F_DM * eta_v)      # m3/vòng
        Qk = m * (h2 - h3)

        # dàn lạnh
        V_lanh = 0.060 * self.Qo_dm               # m3/s
        self.C_lanh = V_lanh * RHO_KK * CP_KK / SHR
        eps = self.Qo_dm / (self.C_lanh * (T_PHONG_DM - TE_DM))
        UA2 = -math.log(1 - eps) * self.C_lanh
        phi = _phi(SH_DM / (T_PHONG_DM - TE_DM))
        self.UA_lanh = UA2 / (1 - phi)
        self.V_lanh = V_lanh

        # dàn nóng
        V_nong = 0.140 * self.Qo_dm
        self.C_nong = V_nong * RHO_KK * CP_KK
        eps = Qk / (self.C_nong * (TC_DM - T_NGOAI_DM))
        self.UA_nong = -math.log(1 - eps) * self.C_nong
        self.V_nong = V_nong

        # van tiết lưu điện tử: tiết diện lỗ tối đa sao cho tại XUNG_DM đạt SH định mức
        mo_dm = do_mo_eev(XUNG_DM)
        rho3 = self._rho_vao_van(Pc, TC_DM, SC_DM, 0.0)
        self.A_van = m / (mo_dm * math.sqrt(2 * rho3 * (Pc - Pe)))

    # ---------------- giải cân bằng ----------------
    def _tinh_co_dinh(self, ts: ThongSo, z_doan=None) -> KetQua:
        """Giải cân bằng hệ thống với số xung EEV cố định (ts.xung_eev). z_doan: nghiệm gần đúng để khởi động."""
        fl = self.fl

        if ts.tan_so <= 0.5:
            return self._trang_thai_dung(ts)

        # Thông số thiết bị theo tình trạng sự cố
        c = ts.luong_gas / 100
        nghet = ts.nghet_tiet_luu / 100
        c0 = 1 - 5 / 45
        phi_dm = _phi(SH_DM / (T_PHONG_DM - TE_DM))

        def phan_bo_gas(u, x1):
            """Phân bố lượng gas nạp giữa dàn lạnh và dàn nóng.

            Dàn lạnh ngập (độ quá nhiệt nhỏ, hơi ẩm về) giữ nhiều lỏng hơn định mức -> lượng gas
            còn lại cho dàn nóng giảm -> độ quá lạnh giảm, có thể có bọt trước van, tự hạn chế lưu
            lượng cấp. Dàn lạnh đói (độ quá nhiệt lớn) đẩy gas sang dàn nóng -> độ quá lạnh tăng.
            Trả về (SC, x3) – độ quá lạnh và độ khô môi chất trước van.
            """
            g = (1 - _phi(u)) / (1 - phi_dm) + K_AM * max(0.0, 1 - x1)
            c_hd = c - K_GAS_DAN_LANH * (g - 1)
            SC = float(np.clip(5 + (c_hd - 1) * 45, 0, 22))
            x3 = float(np.clip((c0 - c_hd) * 0.8, 0, 0.35))
            return (0.0 if x3 > 0 else SC), x3

        # gió dàn lạnh: tốc độ quạt × hệ số bẩn lưới lọc, dàn trao đổi nhiệt, quạt lồng sóc (cùng tốc độ quạt)
        q_l = max(ts.quat_lanh / 100 * he_so_gio_lanh(ts.ban_loc, ts.ban_dan_lanh, ts.ban_long_soc), 0.03)
        q_n = max(ts.quat_nong / 100, 0.08)
        bl = ts.ban_dan_lanh / 100
        bn = ts.ban_dan_nong / 100
        C_l = self.C_lanh * q_l
        UA_l = self.UA_lanh * q_l ** 0.6 * (1 - HS_BAN_DAN_LANH * bl)
        C_n = self.C_nong * q_n * (1 - 0.3 * bn)
        UA_n0 = self.UA_nong * q_n ** 0.6 * (1 - 0.6 * bn)

        def UA_nong(SC):
            return UA_n0 * (1 - float(np.clip((SC - 5) / 35, 0, 0.6)))   # dàn ngưng ngập lỏng

        f = ts.tan_so
        t_vao_dn = t_gio_vao_dn(ts, f)
        yeu = ts.may_nen_yeu / 100
        k_nghet = 1 - 0.92 * nghet
        mo_eev = max(do_mo_eev(xung_thuc(ts)), 0.005)   # van đóng vẫn rò rất nhỏ; van hỏng: kim kẹt, bỏ qua lệnh xung

        def van(s, Pc, Pe, rho3, x3):
            mo = mo_eev
            dP = max(Pc - Pe, 1.0)
            pen = 1 - 1.5 * x3
            return self.A_van * mo * k_nghet * pen * math.sqrt(2 * rho3 * dP), mo

        def he(z):
            Te, Tc, u = z
            s = _s_tu_u(u, ts.t_phong - Te)
            Pe = self.psat(Te)
            Pc = self.psat(Tc)
            h1, x1 = self._h1(Te, Pe, s)
            SC, x3 = phan_bo_gas(u, x1)
            h3 = self._h3(Tc, Pc, SC, x3)
            m_c, h2, *_ = self._may_nen(Pe, Pc, h1, f, yeu)
            rho3 = self._rho_vao_van(Pc, Tc, SC, x3)
            m_v, _ = van(s, Pc, Pe, rho3, x3)
            phi = _phi(u)
            Qo_kk = _eps(UA_l * (1 - phi), C_l) * C_l * (ts.t_phong - Te)
            Qk_kk = _eps(UA_nong(SC), C_n) * C_n * (Tc - t_vao_dn)
            return [
                (m_c - m_v) / self.m_dm,
                (m_c * (h1 - h3) - Qo_kk) / self.Qo_dm,
                (m_c * (h2 - h3) - Qk_kk) / self.Qo_dm,
            ]

        lo = [max(-45.0, CP.PropsSI("Ttriple", fl) - 273.15 + 5), t_vao_dn + 0.3, -1.0]
        hi = [ts.t_phong - 0.3, self.Tcrit - 2.0, 0.97]
        doan = [
            [ts.t_phong - 18, t_vao_dn + 12, 0.33],
            [ts.t_phong - 25, t_vao_dn + 20, 0.6],
            [ts.t_phong - 10, t_vao_dn + 6, 0.15],
            [ts.t_phong - 30, t_vao_dn + 25, 0.85],
            [ts.t_phong - 12, t_vao_dn + 15, -0.2],
        ]
        if z_doan is not None:
            doan = [list(z_doan)] + doan
        best = None
        for z0 in doan:
            z0 = [float(np.clip(z0[i], lo[i] + 0.1, hi[i] - 0.1)) for i in range(3)]
            try:
                sol = least_squares(he, z0, bounds=(lo, hi), xtol=1e-9, ftol=1e-10,
                                    gtol=1e-10, max_nfev=300, diff_step=1e-4)
            except Exception:
                continue
            if best is None or sol.cost < best.cost:
                best = sol
            if sol.cost < 1e-8:
                break
        if best is None:
            return KetQua(dang_chay=True, hoi_tu=False, moi_chat=self.mc,
                          canh_bao=["Mô hình không giải được ở điều kiện này."])

        Te, Tc, u = best.x
        s = _s_tu_u(u, ts.t_phong - Te)
        hoi_tu = best.cost < 1e-5
        vuot_mien = (not hoi_tu) and (Tc > hi[1] - 0.2 or Te < lo[0] + 0.2 or u < lo[2] + 0.01)

        # ---------------- hậu xử lý ----------------
        Pe, Pc = self.psat(Te), self.psat(Tc)
        h1, x1 = self._h1(Te, Pe, s)
        SC, x3 = phan_bo_gas(u, x1)
        h3 = self._h3(Tc, Pc, SC, x3)
        m, h2, eta_v, eta_is, rho1 = self._may_nen(Pe, Pc, h1, f, yeu)
        rho3 = self._rho_vao_van(Pc, Tc, SC, x3)
        _, mo = van(s, Pc, Pe, rho3, x3)
        h4 = h3
        Qo = m * (h1 - h4)
        Qk = m * (h2 - h3)
        # công điện = năng lượng môi chất nhận (đã gồm phần rò nén lại) + tỏa qua vỏ + tổn hao động cơ, biến tần
        W = m * (h2 - h1) / (1 - TON_THAT_VO) / 0.88 + 0.01 * self.Qo_dm
        I = W * 1000 / (220 * 0.95)

        def diem(P, h):
            T = CP.PropsSI("T", "P", P, "H", h * 1000, fl) - 273.15
            sx = CP.PropsSI("S", "P", P, "H", h * 1000, fl) / 1000
            x = CP.PropsSI("Q", "P", P, "H", h * 1000, fl)
            return DiemTrangThai(T=T, P=P, h=h, s=sx, x=(x if 0 <= x <= 1 else None))

        d = {"1": diem(Pe, h1), "2": diem(Pc, h2), "3": diem(Pc, h3), "4": diem(Pe, h4)}
        x4 = d["4"].x if d["4"].x is not None else 0.0

        kq = KetQua(
            dang_chay=True, hoi_tu=hoi_tu, moi_chat=self.mc,
            Te=Te, Tc=Tc, Pe=Pe, Pc=Pc, SH=s, SC=(SC if x3 == 0 else 0.0),
            x_vao_van=x3, x_ra_dan_lanh=x1, m=m, Qo=Qo, Qk=Qk, W=W,
            COP=Qo / W if W > 0 else 0, I=I, do_mo_van=mo,
            t_gio_lanh_ra=max(ts.t_phong - Qo / C_l, Te + 0.5),
            t_gio_nong_ra=min(t_vao_dn + Qk / C_n, Tc - 0.5), t_gio_vao_dn=t_vao_dn,
            T_day=d["2"].T, diem=d, vuot_mien=vuot_mien, z=tuple(best.x),
        )
        tt = MOI_CHAT[self.mc]
        if not hoi_tu and Te < -15:          # van gần đóng kín: phía hạ áp bị hút xuống quá sâu
            return self._trang_thai_ngat_lp(ts)
        if Pc >= tt["hp_trip"] or (vuot_mien and Tc > hi[1] - 0.2):
            kq.ngat = "HP"
        elif Pe <= tt["lp_trip"]:
            kq.ngat = "LP"
        elif kq.T_day >= TD_BAO_VE:
            kq.ngat = "TD"
        kq.canh_bao = self._canh_bao(kq, ts, x4)
        return kq

    # ---------------- điều khiển van tiết lưu điện tử ----------------
    def tinh(self, ts: ThongSo) -> KetQua:
        """Tính trạng thái hệ thống.
        Hệ thống Manual: người dùng đặt tần số, quạt; EEV Manual (số xung đặt tay) hoặc Auto (tự tìm số xung).
        Hệ thống Auto: bộ điều khiển chọn tần số, quạt, EEV để giữ nhiệt độ phòng cài đặt."""
        if ts.che_do_ht == "auto":
            return self._tinh_he_auto(ts)
        if ts.che_do_eev != "auto":
            kq = self._tinh_co_dinh(ts)
            kq.che_do_eev, kq.xung = "manual", ts.xung_eev
        else:
            kq = self._tinh_auto(ts)
        kq.f_tt = ts.tan_so if kq.dang_chay else 0.0
        kq.t_phong_tt, kq.quat_lanh_tt, kq.quat_nong_tt = ts.t_phong, ts.quat_lanh, ts.quat_nong
        return kq

    # ---------------- chế độ vận hành toàn hệ thống Auto ----------------
    @staticmethod
    def tan_so_auto(dt: float) -> float:
        """Tần số máy nén theo chênh lệch nhiệt độ phòng – cài đặt (trạng thái xác lập của vòng điều khiển):
        dt <= 0: giữ nhiệt ở tần số thấp nhất; 0 < dt < DT_MAX: tăng tuyến tính; dt >= DT_MAX: tần số cao nhất."""
        if dt <= 0:
            return F_MIN_AUTO
        return float(min(F_MAX_AUTO, F_MIN_AUTO + (F_MAX_AUTO - F_MIN_AUTO) * dt / DT_MAX))

    @staticmethod
    def quat_lanh_auto(ts: ThongSo, dt: float) -> float:
        """Quạt dàn lạnh Auto: 60 % khi phòng đạt cài đặt, tăng đến 100 % khi phòng nóng hơn 3 K.
        ts.quat_lanh là tốc độ tối đa quạt còn đạt được (sự cố quạt yếu)."""
        return min(ts.quat_lanh, float(np.clip(60 + 40 * dt / 3, 60, 100)))

    @staticmethod
    def quat_nong_auto(ts: ThongSo, f: float) -> float:
        """Quạt dàn nóng Auto: theo tần số máy nén và nhiệt độ ngoài trời. ts.quat_nong: tốc độ tối đa còn đạt được."""
        return min(ts.quat_nong, float(np.clip(35 + 65 * f / 90 + 2 * (t_gio_vao_dn(ts, f) - T_NGOAI_DM), 35, 100)))

    @staticmethod
    def quat_lanh_rm(ts: ThongSo, dt: float) -> float:
        """Quạt dàn lạnh theo remote: TURBO cao nhất; SLEEP thấp; chọn tay L – M – H; Auto 60–100 % theo Δt.
        ts.quat_lanh là tốc độ tối đa quạt còn đạt được (sự cố quạt yếu)."""
        if ts.rm_turbo:
            lenh = 100.0
        elif ts.rm_mode == "dry":
            lenh = QL_DRY
        elif ts.rm_sleep:
            lenh = QUAT_RM["thap"]
        elif ts.rm_quat in QUAT_RM:
            lenh = QUAT_RM[ts.rm_quat]
        elif ts.rm_mode == "fan":
            lenh = QUAT_RM["vua"]
        else:
            lenh = float(np.clip(60 + 40 * dt / 3, 60, 100))
        return min(ts.quat_lanh, lenh)

    def _tinh_he_auto(self, ts: ThongSo) -> KetQua:
        """Bộ điều khiển hệ thống: đọc cảm biến nhiệt độ phòng (gió hồi), so với nhiệt độ cài đặt trên remote,
        chọn tần số máy nén, tốc độ quạt dàn lạnh, quạt dàn nóng; van EEV ở chế độ Auto.
        Chức năng remote: COOL / DRY / FAN, quạt Auto – L – M – H, TURBO, ECO, SLEEP."""
        t_dat = ts.t_dat + (SLEEP_DT if ts.rm_sleep and ts.rm_mode != "fan" else 0.0)
        dt = ts.t_phong - t_dat

        def gan(kq, f, ql, qn, tt):
            kq.che_do_ht, kq.f_tt, kq.t_phong_tt, kq.quat_lanh_tt, kq.quat_nong_tt = "auto", f, ts.t_phong, ql, qn
            kq.t_dat, kq.t_dat_rm, kq.trang_thai_ht = t_dat, ts.t_dat, tt
            return kq

        tat = ts.tan_so <= 0.5
        if tat or ts.rm_mode == "fan" or (dt <= DT_TAT and not ts.rm_turbo):
            # remote OFF; chế độ QUẠT; hoặc phòng đã lạnh hơn cài đặt: máy nén dừng (thermo-OFF)
            if tat:
                ql, tt = 0.0, "off"
            elif ts.rm_mode == "fan":
                ql, tt = self.quat_lanh_rm(ts, dt), "fan"
            else:
                ql, tt = (0.0 if ts.rm_mode == "dry" else min(ts.quat_lanh, QL_THERMO_OFF)), "thermo_off"
            kq = self._tinh_auto(replace(ts, che_do_ht="manual", che_do_eev="auto", tan_so=0.0, quat_lanh=ql))
            kq = gan(kq, 0.0, ql, 0.0, tt)
            if tt == "fan":
                kq.canh_bao = [f"Chế độ QUẠT (FAN): máy nén, quạt dàn nóng dừng; quạt dàn lạnh {ql:.0f} % – chỉ đảo gió, không làm lạnh."]
            elif tt == "thermo_off":
                kq.canh_bao = [f"Phòng {ts.t_phong:.1f} °C đã thấp hơn cài đặt {t_dat:.1f} °C – máy nén tạm dừng "
                               f"(thermo-OFF), " + ("quạt dàn lạnh dừng (DRY) để nước ngưng không bay hơi lại."
                                                    if ts.rm_mode == "dry" else "quạt dàn lạnh chạy nhẹ.")
                               + " Máy nén chạy lại khi phòng ấm lên."]
            return kq

        f = round(self.tan_so_auto(dt), 1)
        tt = "max" if f >= F_MAX_AUTO else ("min" if dt <= 0 else "giam")
        if ts.rm_turbo:
            f, tt = F_MAX_AUTO, "turbo"
        else:
            if ts.rm_mode == "dry" and f > F_MAX_DRY:
                f, tt = F_MAX_DRY, "dry"
            elif ts.rm_mode == "dry":
                tt = "dry"
            if ts.rm_eco and f > F_MAX_ECO:
                f, tt = F_MAX_ECO, "eco"
        ql, qn = self.quat_lanh_rm(ts, dt), self.quat_nong_auto(ts, f)
        kq = self._tinh_auto(replace(ts, che_do_ht="manual", che_do_eev="auto", tan_so=f, quat_lanh=ql, quat_nong=qn))
        return gan(kq, f, ql, qn, tt)

    # ---------------- điều khiển van tiết lưu điện tử ----------------
    def tinh(self, ts: ThongSo) -> KetQua:
        """Tính trạng thái hệ thống.
        Hệ thống Manual: người dùng đặt tần số, quạt; EEV Manual (số xung đặt tay) hoặc Auto (tự tìm số xung).
        Hệ thống Auto: bộ điều khiển chọn tần số, quạt, EEV để giữ nhiệt độ phòng cài đặt."""
        if ts.che_do_ht == "auto":
            return self._tinh_he_auto(ts)
        if ts.che_do_eev != "auto":
            kq = self._tinh_co_dinh(ts)
            kq.che_do_eev, kq.xung = "manual", ts.xung_eev
        else:
            kq = self._tinh_auto(ts)
        kq.f_tt = ts.tan_so if kq.dang_chay else 0.0
        kq.t_phong_tt, kq.quat_lanh_tt, kq.quat_nong_tt = ts.t_phong, ts.quat_lanh, ts.quat_nong
        return kq

    def xung_tien_dinh(self, ts: ThongSo) -> float:
        """Xung tiền định (feed-forward): độ mở ban đầu theo tần số máy nén và nhiệt độ ngoài trời, trong phòng.
        Bảng tra gần đúng lập từ trạng thái chuẩn của chính hệ thống (thiết bị sạch, gas định mức)."""
        f = max(ts.tan_so, 15.0) / F_DM
        x = XUNG_DM * FF_K * f ** FF_N * (1 + FF_TN * (t_gio_vao_dn(ts, ts.tan_so) - T_NGOAI_DM)) \
            * (1 + FF_TP * (ts.t_phong - T_PHONG_DM)) * (1 + FF_SH * (ts.sh_dat - SH_DM))
        return float(np.clip(x, XUNG_MIN_AUTO, XUNG_MAX))

    def _tinh_auto(self, ts: ThongSo, x_doan: float | None = None, z_doan=None) -> KetQua:
        """Bộ điều khiển EEV tự động.

        Tín hiệu vào: cảm biến nhiệt độ giữa dàn lạnh (to), cảm biến ống hút (t1) -> SH = t1 - to;
        cảm biến nhiệt độ đầu đẩy TD; tần số máy nén, nhiệt độ ngoài trời, trong phòng (xung tiền định).
        Luật điều khiển (trạng thái xác lập của vòng PI): chỉnh số xung đến khi SH = SH mục tiêu.
        Nếu khi đó TD vượt ngưỡng điều khiển, mở thêm van để hạ TD, nhưng giữ SH >= SH_MIN_TD.
        """
        if ts.tan_so <= 0.5:
            kq = self._trang_thai_dung(replace(ts, xung_eev=XUNG_CHO))
            kq.che_do_eev, kq.xung, kq.sh_dat = "auto", XUNG_CHO, ts.sh_dat
            kq.canh_bao.append(f"Van EEV về vị trí chờ {XUNG_CHO} xung khi máy nén dừng.")
            return kq

        ff = self.xung_tien_dinh(ts)
        x_dau = ff if x_doan is None else float(np.clip(x_doan, XUNG_MIN_AUTO, XUNG_MAX))
        bo_nho: dict = {}

        def giai(x):
            x = float(np.clip(round(x, 1), XUNG_MIN_AUTO, XUNG_MAX))
            if x not in bo_nho:
                gan = min(bo_nho, key=lambda k: abs(k - x), default=None)
                z = bo_nho[gan].z if gan is not None and bo_nho[gan].z else z_doan
                bo_nho[x] = self._tinh_co_dinh(replace(ts, xung_eev=x), z_doan=z)
            return bo_nho[x]

        def sh(x):
            k = giai(x)
            return k.SH if k.dang_chay else 60.0           # rơ-le LP đã ngắt: coi như van quá nhỏ

        def td(x):
            k = giai(x)
            return k.T_day if k.dang_chay else 0.0

        def tim(g, x0, lo, hi):
            """Tìm x trong [lo, hi] để g(x) = 0, g giảm dần theo x. Trả về (x, bão hòa)."""
            x0 = float(np.clip(x0, lo, hi))
            g0 = g(x0)
            if abs(g0) < 0.05:
                return x0, ""
            buoc = (30.0 if g0 > 0 else -30.0) * (0.5 if x_doan is not None else 1.0)
            a, ga = x0, g0
            while True:
                b = float(np.clip(a + buoc, lo, hi))
                gb = g(b)
                if (gb <= 0) != (ga <= 0):
                    break
                if b in (lo, hi):
                    return b, ("max" if b == hi else "min")
                a, ga, buoc = b, gb, buoc * 1.6
            try:
                x = brentq(g, min(a, b), max(a, b), xtol=0.5, maxiter=12)
            except ValueError:
                x = b
            return float(x), ""

        k0 = giai(x_dau)
        if k0.vuot_mien:
            # điều kiện vượt miền tính (vd quạt dàn nóng hỏng, áp cao vượt ngưỡng): bảo vệ ngắt máy trước khi
            # vòng điều khiển kịp ổn định – giữ van ở xung tiền định
            x, bao_hoa = round(x_dau), ""
            kq = giai(x)
            kq.che_do_eev, kq.xung, kq.xung_ff, kq.sh_dat = "auto", float(x), ff, ts.sh_dat
            return kq
        x, bao_hoa = tim(lambda v: sh(v) - ts.sh_dat, x_dau, XUNG_MIN_AUTO, XUNG_MAX)
        sh_dung, bv = ts.sh_dat, False
        if td(x) > ts.td_dk and x < XUNG_MAX:
            x_td, _ = tim(lambda v: td(v) - ts.td_dk, x, x, XUNG_MAX)
            x_gh, _ = tim(lambda v: sh(v) - SH_MIN_TD, x, x, XUNG_MAX)
            x_moi = min(x_td, x_gh)
            if x_moi > x + 0.5:
                x, bv = x_moi, True
                bao_hoa = "max" if x >= XUNG_MAX - 0.5 else ""
        x = float(round(x))
        kq = giai(x)
        kq.che_do_eev, kq.xung, kq.xung_ff, kq.sh_dat, kq.td_bao_ve, kq.van_bao_hoa = \
            "auto", x, ff, sh_dung, bv, bao_hoa
        # cảnh báo riêng của chế độ Auto
        kq.canh_bao = [c for c in kq.canh_bao if "Van tiết lưu điện tử đã mở tối đa" not in c]
        if bao_hoa == "max":
            kq.canh_bao.append(f"EEV đã mở tối đa {XUNG_MAX} xung nhưng độ quá nhiệt vẫn cao hơn mục tiêu – "
                               "kiểm tra thiếu gas, nghẹt đường lỏng hoặc van EEV (cuộn dây, kim van kẹt).")
        elif bao_hoa == "min":
            kq.canh_bao.append(f"EEV đã đóng về mức nhỏ nhất {XUNG_MIN_AUTO} xung nhưng độ quá nhiệt vẫn thấp hơn "
                               "mục tiêu – kiểm tra dư gas, dàn lạnh bẩn, quạt dàn lạnh hoặc van EEV kẹt mở.")
        if bv:
            kq.canh_bao.append(f"Nhiệt độ đầu đẩy vượt {ts.td_dk:.0f} °C – bộ điều khiển mở thêm EEV để hạ TD "
                               f"(độ quá nhiệt giảm còn {kq.SH:.1f} K).")
        return kq

    def _trang_thai_ngat_lp(self, ts: ThongSo) -> KetQua:
        """Rơ-le áp thấp đã ngắt máy nén: phía hạ áp ở ngưỡng ngắt, van gần đóng nên
        phía cao áp không xả được sang, giữ ở áp suất bão hòa theo nhiệt độ ngoài trời."""
        fl = self.fl
        Pe = MOI_CHAT[self.mc]["lp_trip"]
        Pc = self.psat(ts.t_ngoai)
        Te = self.tsat(Pe)
        hv_e = CP.PropsSI("H", "P", Pe, "Q", 1, fl) / 1000
        hv_c = CP.PropsSI("H", "P", Pc, "Q", 1, fl) / 1000
        hl_c = CP.PropsSI("H", "P", Pc, "Q", 0, fl) / 1000

        def diem(P, h):
            T = CP.PropsSI("T", "P", P, "H", h * 1000, fl) - 273.15
            sx = CP.PropsSI("S", "P", P, "H", h * 1000, fl) / 1000
            x = CP.PropsSI("Q", "P", P, "H", h * 1000, fl)
            return DiemTrangThai(T=T, P=P, h=h, s=sx, x=(x if 0 <= x <= 1 else None))

        d = {"1": diem(Pe, hv_e), "2": diem(Pc, hv_c), "3": diem(Pc, hl_c), "4": diem(Pe, hl_c)}
        return KetQua(
            dang_chay=False, hoi_tu=True, moi_chat=self.mc, Te=Te, Tc=ts.t_ngoai, Pe=Pe, Pc=Pc,
            do_mo_van=do_mo_eev(xung_thuc(ts)), t_gio_lanh_ra=ts.t_phong, t_gio_nong_ra=ts.t_ngoai, t_gio_vao_dn=ts.t_ngoai,
            T_day=d["2"].T, diem=d, ngat="LP",
            canh_bao=["Rơ-le áp thấp đã ngắt máy nén: van tiết lưu gần như đóng kín, môi chất không cấp "
                      "đủ vào dàn lạnh nên áp suất hút tụt dưới ngưỡng bảo vệ. Phía cao áp vẫn giữ áp suất "
                      "do van không cho môi chất đi qua."],
        )

    def _trang_thai_dung(self, ts: ThongSo) -> KetQua:
        """Máy nén dừng: áp suất cân bằng theo nhiệt độ nơi lạnh hơn."""
        T = min(ts.t_phong, ts.t_ngoai)
        P = self.psat(T)
        hv = CP.PropsSI("H", "P", P, "Q", 1, self.fl) / 1000
        hl = CP.PropsSI("H", "P", P, "Q", 0, self.fl) / 1000
        sv = CP.PropsSI("S", "P", P, "Q", 1, self.fl) / 1000
        sl = CP.PropsSI("S", "P", P, "Q", 0, self.fl) / 1000
        d = {
            "1": DiemTrangThai(T, P, hv, sv, 1.0),
            "2": DiemTrangThai(T, P, hv, sv, 1.0),
            "3": DiemTrangThai(T, P, hl, sl, 0.0),
            "4": DiemTrangThai(T, P, hl, sl, 0.0),
        }
        return KetQua(
            dang_chay=False, hoi_tu=True, moi_chat=self.mc, Te=T, Tc=T, Pe=P, Pc=P,
            do_mo_van=do_mo_eev(xung_thuc(ts)), t_gio_lanh_ra=ts.t_phong, t_gio_nong_ra=ts.t_ngoai, t_gio_vao_dn=ts.t_ngoai,
            T_day=T, diem=d,
            canh_bao=["Máy nén dừng: áp suất hai phía cân bằng (áp suất tĩnh)."],
        )

    def _canh_bao(self, kq: KetQua, ts: ThongSo, x4: float) -> list[str]:
        cb = []
        tt = MOI_CHAT[self.mc]
        if kq.vuot_mien:
            cb.append("Điều kiện vận hành vượt miền tính của mô hình – giá trị hiển thị là giới hạn, chỉ để tham khảo xu hướng.")
        elif not kq.hoi_tu:
            cb.append("Mô hình chưa hội tụ hoàn toàn – kết quả chỉ mang tính tham khảo.")
        if kq.Pc >= tt["hp_trip"]:
            cb.append("Áp suất ngưng tụ vượt ngưỡng ngắt áp cao – thực tế bảo vệ sẽ ngắt máy nén.")
        if kq.Tc > self.Tcrit - 4:
            cb.append("Nhiệt độ ngưng tụ tiến sát nhiệt độ tới hạn của môi chất.")
        if kq.Pe <= tt["lp_trip"]:
            cb.append("Áp suất bay hơi dưới ngưỡng ngắt áp thấp.")
        if kq.T_day >= TD_BAO_VE:
            cb.append(f"Nhiệt độ đầu đẩy vượt ngưỡng bảo vệ {TD_BAO_VE:.0f} °C – bộ điều khiển sẽ ngắt máy nén.")
        elif kq.T_day > 100:
            cb.append("Nhiệt độ đầu đẩy cao (> 100 °C) – dầu bôi trơn dễ bị phân hủy, máy nén mau hỏng.")
        if kq.Te < 0:
            cb.append("Nhiệt độ bay hơi < 0 °C – dàn lạnh đóng tuyết/băng.")
        if kq.SH < 0 and kq.x_ra_dan_lanh < 0.97:
            cb.append(f"Hút lỏng về máy nén (độ khô hơi hút x = {kq.x_ra_dan_lanh:.2f}) – nguy cơ va đập thủy lực.")
        elif kq.SH < 2:
            cb.append("Độ quá nhiệt quá thấp – nguy cơ hút lỏng về máy nén.")
        elif kq.SH > 12:
            cb.append("Độ quá nhiệt cao – dàn lạnh thiếu môi chất cấp vào.")
        if kq.x_vao_van > 0:
            cb.append("Mắt ga có bọt – môi chất trước van tiết lưu không còn quá lạnh.")
        if ts.xung_eev <= XUNG_CHET:
            cb.append("Van tiết lưu điện tử đang đóng kín – môi chất không cấp vào dàn lạnh.")
        elif ts.xung_eev >= XUNG_MAX - 5 and kq.SH > 12:
            cb.append("Van tiết lưu điện tử đã mở tối đa (450 xung) nhưng độ quá nhiệt vẫn cao.")
        return cb


# --------------------------------------------------------------------------
# Kịch bản sự cố (giá trị áp vào các thanh điều chỉnh)
# --------------------------------------------------------------------------
# Kịch bản sự cố: app cho AI dùng danh mục của dự án chẩn đoán – xem core/su_co_ai.py
MAC_DINH_SU_CO = {
    "luong_gas": 100.0, "ban_dan_nong": 0.0, "ban_dan_lanh": 0.0, "ban_loc": 0.0, "ban_long_soc": 0.0,
    "nghet_tiet_luu": 0.0, "may_nen_yeu": 0.0, "quat_nong": 100.0, "quat_lanh": 100.0, "eev_ket": 0.0,
    "quan_gio": 0.0,
}
