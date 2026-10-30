"""Mô hình thiết bị và lời giải tựa ổn định phía môi chất của hệ thống lạnh kho mát – kho đông.

Sơ đồ: cụm 3 máy nén piston nửa kín ghép song song (tối đa 2 máy chạy, 1 máy dự phòng) – ống góp đẩy –
bình tách dầu – dàn ngưng giải nhiệt gió 2 quạt – bình chứa cao áp – phin lọc – mắt ga – ống góp lỏng – 2 nhánh:
  • Kho mát: van điện từ – van tiết lưu (TXV/EEV) – dàn lạnh – van điều áp bay hơi EPR – ống góp hút
  • Kho đông: van điện từ – van tiết lưu (TXV/EEV) – dàn lạnh – van một chiều – ống góp hút
Môi chất R404A. Đơn vị: nhiệt độ °C, công suất kW, lưu lượng kg/s, entanpi kJ/kg, áp suất Pa tuyệt đối.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

from . import tinh_chat as tc

# ---------------------------------------------------------------------------
# Thông số thiết bị (máy mẫu cho giảng dạy)
# ---------------------------------------------------------------------------
V_MAY_NEN = 30.0 / 3600          # thể tích quét mỗi máy nén, m³/s (30 m³/h)
SO_MAY_NEN = 3
SO_MAY_CHAY_MAX = 2
TON_THAT_VO = 0.15               # tỉ lệ nhiệt tỏa qua vỏ máy nén (có quạt giải nhiệt đầu máy)

UA_NGUNG = 2.6                   # kW/K
C_QUAT_NGUNG = 1.2               # kW/K mỗi quạt dàn ngưng
SC_CO_SO = 3.0                   # K, quá lạnh lỏng sau bình chứa
Q_ONG_HUT = 0.35                 # kW, nhiệt xâm nhập ống hút

# Nạp gas (kg)
M_NAP = 14.0
M_BINH_CHUA = 8.0                # dung tích chứa lỏng của bình chứa
M_DAN_NGUNG = 2.0
M_DUONG_ONG = 5.5
M_DAN_LANH = {"mat": 1.2, "dong": 1.0}
M_DAN_NGUNG_NGAP = 5.0           # lượng lỏng làm ngập toàn bộ dàn ngưng
C_NGUNG = 60.0                   # kJ/K, nhiệt dung dàn ngưng (kim loại + môi chất)

# Áp suất bảo vệ (bar dư) – R404A
HP_NGAT = 25.0
HP_DAT_LAI = 19.0
TD_NGAT = 125.0                  # °C, nhiệt độ đầu đẩy tác động bảo vệ


@dataclass(frozen=True)
class Kho:
    ten: str
    UA_vo: float        # kW/K, cách nhiệt vỏ kho
    q_trong: float      # kW, nhiệt tỏa bên trong (đèn, người, xe nâng – trung bình)
    C_kk: float         # kJ/K, không khí + kết cấu
    C_hang: float       # kJ/K, hàng hóa
    UA_hang: float      # kW/K, trao đổi nhiệt không khí – hàng
    UA_dan: float       # kW/K, dàn lạnh sạch
    C_gio: float        # kW/K, lưu lượng gió quạt dàn lạnh
    q_quat: float       # kW, nhiệt quạt dàn lạnh
    p_dien_tro: float   # kW, điện trở xả đá
    C_dan: float        # kJ/K, nhiệt dung dàn lạnh
    am: float           # kg/h, lượng ẩm đóng băng trên dàn khi chạy định mức
    M_nua: float        # kg đá làm UA giảm một nửa
    M_tac: float        # kg đá làm tắc gió
    q_dm: float         # kW, năng suất lạnh định mức (để tính tỉ lệ đóng băng)
    m_txv: float        # kg/s, năng suất van TXV tại ΔP định mức
    m_eev: float        # kg/s, năng suất van EEV mở 100 % tại ΔP định mức
    dP_dm: float        # Pa


KHO = {
    "mat": Kho("Kho mát", UA_vo=0.070, q_trong=0.45, C_kk=1800, C_hang=7200, UA_hang=0.25,
               UA_dan=1.20, C_gio=1.20, q_quat=0.25, p_dien_tro=2.0, C_dan=25, am=0.25,
               M_nua=4.0, M_tac=8.0, q_dm=5.5, m_txv=0.085, m_eev=0.13, dP_dm=14.0e5),
    "dong": Kho("Kho đông", UA_vo=0.055, q_trong=0.30, C_kk=1500, C_hang=4750, UA_hang=0.20,
                UA_dan=1.40, C_gio=1.30, q_quat=0.25, p_dien_tro=3.0, C_dan=25, am=0.30,
                M_nua=2.5, M_tac=5.0, q_dm=4.8, m_txv=0.085, m_eev=0.13, dP_dm=16.5e5),
}


def eta_v(pr: float) -> float:
    """Hiệu suất thể tích máy nén piston theo tỉ số nén."""
    return max(0.03, 0.95 * (1 - 0.048 * (max(pr, 1.0) ** (1 / 1.1) - 1)))


def eta_s(pr: float) -> float:
    """Hiệu suất nén đoạn nhiệt."""
    return min(0.70, max(0.45, 0.70 - 0.010 * (pr - 3)))


def phi_qn(r: float) -> float:
    """Tỉ lệ năng suất dàn còn lại khi một phần dàn dùng để quá nhiệt (r = SH/ΔT)."""
    r = min(max(r, 0.0), 1.0)
    return 1 - 0.3 * r - 0.7 * r ** 4


def bar_du(p: float) -> float:
    return (p - tc.P_ATM) / 1e5


def p_tu_bar_du(b: float) -> float:
    return b * 1e5 + tc.P_ATM


# ---------------------------------------------------------------------------
# Dàn lạnh + van tiết lưu
# ---------------------------------------------------------------------------
@dataclass
class VaoDan:
    """Điều kiện làm việc của một dàn lạnh tại một bước tính."""
    T_kk: float           # nhiệt độ không khí vào dàn (gió hồi)
    quat: bool            # quạt dàn lạnh chạy
    da: float             # kg đá bám dàn
    mo_van_dt: bool       # van điện từ mở (cấp lỏng)
    ro_van_dt: float      # 0–1, tỉ lệ rò khi van điện từ đóng
    M_du: float           # kg lỏng còn lại trong dàn (sau khi van điện từ đóng)
    van: str              # "TXV" | "EEV"
    che_do_eev: str       # "Auto" | "Manual"
    sh_dat: float         # K, SH đặt (TXV: SH tĩnh; EEV Auto: SH mục tiêu)
    mo_eev: float         # %, độ mở EEV Manual
    lech_bau: float       # K, sai lệch bầu cảm biến (TXV) / cảm biến ống hút (EEV)


def nang_suat_khong_khi(k: Kho, v: VaoDan) -> tuple[float, float]:
    """(εC kW/K, UA hiệu dụng) của dàn theo đá bám và quạt."""
    tac = min(1.0, v.da / k.M_tac)
    C = k.C_gio * max(0.2, 1 - 0.8 * tac) if v.quat else 0.12 * k.C_gio
    UA = k.UA_dan / (1 + v.da / k.M_nua) * (1.0 if v.quat else 0.25)
    eps = 1 - math.exp(-UA / C)
    return eps * C, UA


def _trang_thai_theo_m(m, Q0, dT, dh0, cp, hin, te):
    """Trạng thái ra dàn khi lưu lượng m do van quyết định (thiếu lỏng hoặc dư lỏng)."""
    hv, hl = tc.h_v(te), tc.h_l(te)
    if m <= 1e-7 or Q0 <= 0:
        return 0.0, 0.0, hv, (dT * 0.98 if dT > 0 else 0.0), 1.0
    if m * dh0 >= Q0:                       # dư lỏng: toàn bộ dàn ướt, hơi ra còn ẩm
        h = hin + Q0 / m
        x = (h - hl) / (hv - hl)
        return m, Q0, h, 0.0, min(1.0, x)
    lo, hi = 0.0, 0.98 * dT                 # thiếu lỏng: tìm SH sao cho m(Δh0 + cp.SH) = Q0.φ(SH/ΔT)
    for _ in range(28):
        sh = 0.5 * (lo + hi)
        if m * (dh0 + cp * sh) - Q0 * phi_qn(sh / dT) > 0:
            hi = sh
        else:
            lo = sh
    sh = 0.5 * (lo + hi)
    return m, m * (dh0 + cp * sh), hv + cp * sh, sh, 1.0


def tinh_dan(k: Kho, v: VaoDan, te: float, pc: float, hin: float, x_vao: float, nghet: float) -> dict:
    """Tính một dàn lạnh tại nhiệt độ bay hơi te. Trả về m, Q, h ra, SH, độ khô ra, độ mở van, nguồn cấp."""
    eC, _ = nang_suat_khong_khi(k, v)
    dT = v.T_kk - te
    Q0 = eC * dT if dT > 0.05 else 0.0
    hv = tc.h_v(te)
    dh0 = max(hv - hin, 5.0)
    cp = tc.cp_hut(te)
    pe = tc.p_sat(te)
    dP = max(pc - pe, 1e4)
    he_so = math.sqrt(dP / k.dP_dm) * (1 - x_vao) ** 2 * (1 - nghet)
    m_txv = k.m_txv * he_so
    m_eev = k.m_eev * he_so

    if not v.mo_van_dt:
        # van điện từ đóng: lỏng còn lại sôi hết (pump-down) + lỏng rò qua van
        m_ro = v.ro_van_dt * (m_txv if v.van == "TXV" else m_eev * 0.5)
        Q_du = 0.8 * Q0 * min(1.0, v.M_du / M_DAN_LANH["mat" if k is KHO["mat"] else "dong"])
        m_du = Q_du / max(hv - tc.h_l(te), 50.0)
        m = m_du + m_ro
        if m <= 1e-7:
            return dict(m=0.0, Q=0.0, h=hv + cp * min(dT, 15) * 0.5, SH=max(0.0, dT * 0.5), x=1.0, mo=0.0,
                        m_du=0.0, m_cap=m_txv if v.van == "TXV" else m_eev)
        Q = Q_du + m_ro * dh0
        return dict(m=m, Q=Q, h=hv, SH=0.0, x=1.0, mo=0.0, m_du=m_du,
                    m_cap=m_txv if v.van == "TXV" else m_eev)

    if v.van == "EEV" and v.che_do_eev == "Manual":
        m_van = m_eev * v.mo_eev / 100
        m, Q, h, sh, x = _trang_thai_theo_m(m_van, Q0, dT, dh0, cp, hin, te)
        return dict(m=m, Q=Q, h=h, SH=sh, x=x, mo=v.mo_eev, m_du=0.0, m_cap=m_eev)

    m_cap = m_txv if v.van == "TXV" else m_eev
    sh_t = (v.sh_dat + 1.0 if v.van == "TXV" else v.sh_dat) - v.lech_bau
    if Q0 <= 0:
        return dict(m=0.0, Q=0.0, h=hv, SH=0.0, x=1.0, mo=0.0, m_du=0.0, m_cap=m_cap)
    if sh_t <= 0.2:
        # bầu cảm biến báo sai (nóng hơn thực tế): van mở quá mức -> dư lỏng về máy nén
        m_van = min(m_cap, Q0 / dh0 * (1 + 0.06 * (0.2 - sh_t)))
        m, Q, h, sh, x = _trang_thai_theo_m(m_van, Q0, dT, dh0, cp, hin, te)
        return dict(m=m, Q=Q, h=h, SH=sh, x=x, mo=100 * m_van / m_cap, m_du=0.0, m_cap=m_cap)
    sh_t = min(sh_t, 0.95 * dT)
    Q = Q0 * phi_qn(sh_t / dT)
    m_can = Q / (dh0 + cp * sh_t)
    if m_can <= m_cap:
        return dict(m=m_can, Q=Q, h=hv + cp * sh_t, SH=sh_t, x=1.0, mo=100 * m_can / m_cap, m_du=0.0, m_cap=m_cap)
    m, Q, h, sh, x = _trang_thai_theo_m(m_cap, Q0, dT, dh0, cp, hin, te)   # van mở hết vẫn thiếu lỏng
    return dict(m=m, Q=Q, h=h, SH=sh, x=x, mo=100.0, m_du=0.0, m_cap=m_cap)


# ---------------------------------------------------------------------------
# Lời giải tựa ổn định toàn hệ thống khi máy nén chạy
# ---------------------------------------------------------------------------
def giai_he(n_chay: int, tc_doan: float, T_mt: float, quat_ngung: int, ban_ngung: float,
            vao: dict, M_nap: float, nghet: float, te_epr: float, epr_ket_mo: bool) -> dict:
    """Giải Te ống góp hút khi n_chay máy nén đang chạy, tại nhiệt độ ngưng tụ hiện thời tc_doan.

    vao: {"mat": VaoDan, "dong": VaoDan}. Trả về dict các đại lượng trạng thái."""
    # --- lượng gas trong bình chứa -> quá lạnh / hơi lẫn trong đường lỏng / ngập dàn ngưng ---
    M_dl = sum(M_DAN_LANH[i] if vao[i].mo_van_dt else min(M_DAN_LANH[i], vao[i].M_du) for i in vao)
    M_bc = M_nap - M_DAN_NGUNG - M_DUONG_ONG - M_dl
    if M_bc < 0:
        x_vao, ngap, muc_bc = min(0.45, 0.12 * (-M_bc)), 0.0, 0.0
    elif M_bc > M_BINH_CHUA:
        x_vao, ngap, muc_bc = 0.0, min(0.8, (M_bc - M_BINH_CHUA) / M_DAN_NGUNG_NGAP), 100.0
    else:
        x_vao, ngap, muc_bc = 0.0, 0.0, 100 * M_bc / M_BINH_CHUA
    x_vao = min(0.6, x_vao + 0.15 * nghet)
    sc = SC_CO_SO + 15 * ngap if x_vao == 0 else 0.0

    C_air = C_QUAT_NGUNG * quat_ngung if quat_ngung > 0 else 0.1 * C_QUAT_NGUNG
    UA = UA_NGUNG * (1 - ban_ngung) * (1 - ngap)
    eC = (1 - math.exp(-UA / C_air)) * C_air

    Tc = tc_doan          # nhiệt độ ngưng là biến trạng thái (dàn ngưng có quán tính nhiệt)
    pc = tc.p_sat(Tc)
    t_long = Tc - sc
    hl_bh = tc.h_l(t_long)
    hin = hl_bh + x_vao * (tc.h_v(t_long) - hl_bh)
    kq = _giai_hut(n_chay, Tc, pc, hin, x_vao, vao, nghet, te_epr, epr_ket_mo, T_mt)
    kq.update(Tc=Tc, Pc=pc, SC=sc, x_vao=x_vao, ngap=ngap, muc_bc=muc_bc, hin=hin, eC_ngung=eC,
              T_long=t_long, Q_ngung=kq["m"] * (kq["h2"] - hin))
    return kq


def eC_ngung(quat_ngung: int, ban_ngung: float, ngap: float = 0.0) -> float:
    C_air = C_QUAT_NGUNG * quat_ngung if quat_ngung > 0 else 0.1 * C_QUAT_NGUNG
    UA = UA_NGUNG * (1 - ban_ngung) * (1 - ngap)
    return (1 - math.exp(-UA / C_air)) * C_air


def _giai_hut(n, Tc, pc, hin, x_vao, vao, nghet, te_epr, epr_ket_mo, T_mt):
    kho_mat, kho_dong = KHO["mat"], KHO["dong"]

    def te_mat(te_hut):
        return te_hut + 1.0 if epr_ket_mo else max(te_epr, te_hut + 1.0)

    def tinh(te_hut):
        dm = tinh_dan(kho_mat, vao["mat"], te_mat(te_hut), pc, hin, x_vao, nghet)
        dd = tinh_dan(kho_dong, vao["dong"], te_hut + 1.0, pc, hin, x_vao, nghet)
        m_dan = dm["m"] + dd["m"]
        if m_dan > 1e-6:
            h_hon = (dm["m"] * dm["h"] + dd["m"] * dd["h"] + Q_ONG_HUT) / m_dan
        else:
            h_hon = tc.h_v(te_hut) + tc.cp_hut(te_hut) * 15
        x_hut = tc.do_kho(te_hut, h_hon)
        t_hut = tc.t_tu_h_hut(te_hut, h_hon) if x_hut >= 1 else te_hut
        t_hut = min(t_hut, T_mt)
        pr = pc / tc.p_sat(te_hut)
        rho = tc.rho_hut(te_hut, t_hut) / max(0.35, min(1.0, x_hut))
        m_mn = n * V_MAY_NEN * rho * eta_v(pr)
        return m_mn - m_dan, dict(dm=dm, dd=dd, m_dan=m_dan, h_hon=h_hon, x_hut=x_hut, t_hut=t_hut, pr=pr, m_mn=m_mn)

    lo = -55.0
    hi = min(max(vao["mat"].T_kk, vao["dong"].T_kk) - 0.3, Tc - 8)
    f_lo, _ = tinh(lo)
    if f_lo >= 0:          # máy nén hút mạnh hơn mọi nguồn cấp: áp suất hút xuống rất thấp
        te = lo
    else:
        f_hi, _ = tinh(hi)
        if f_hi <= 0:
            te = hi
        else:
            for _ in range(40):            # chia đôi + nội suy (regula falsi Illinois)
                te = hi - f_hi * (hi - lo) / (f_hi - f_lo)
                f, _ = tinh(te)
                if abs(f) < 1e-6 or hi - lo < 0.01:
                    break
                if f > 0:
                    hi, f_hi = te, f
                    f_lo *= 0.5
                else:
                    lo, f_lo = te, f
                    f_hi *= 0.5
    _, d = tinh(te)
    m = d["m_dan"] if lo < te < hi else min(d["m_dan"], d["m_mn"]) if d["m_dan"] > 0 else 0.0
    m = max(m, 0.0)
    h1 = d["h_hon"]
    dhis = tc.dh_dang_entropi(te, Tc, d["t_hut"]) if Tc > te + 5 else 1.0
    es = eta_s(d["pr"])
    W = m * dhis / es if m > 0 else 0.0
    h2 = h1 + dhis / es * (1 - TON_THAT_VO)
    T2 = tc.t_tu_h_day(Tc, h2)
    return dict(Te_hut=te, Te_mat=te_mat(te), Te_dong=te + 1.0, m=m, W=W, h1=h1, h2=h2, T2=T2,
                T_hut=d["t_hut"], x_hut=d["x_hut"], pr=d["pr"], dm=d["dm"], dd=d["dd"],
                eta_v=eta_v(d["pr"]), eta_s=es)
