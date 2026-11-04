"""Mô hình thiết bị và lời giải tựa ổn định phía môi chất của hệ thống lạnh 2 buồng có điều chỉnh năng suất.

Sơ đồ (thiết bị chế tạo, R404A):
  máy nén kín 1 cấp (TAJ2464Z) → dàn ngưng gió 1 quạt → van điều áp ngưng tụ KVR → bình chứa (van điều áp
  bình chứa KVD cấp gas nóng khi cần) → phin lọc → mắt ga → 2 nhánh song song:
    • Buồng mát : lưu lượng kế – van điện từ – trao đổi nhiệt hồi nhiệt – TXV – dàn lạnh – (hồi nhiệt) – van điều áp
                  bay hơi KVP
    • Buồng đông: lưu lượng kế – van điện từ – trao đổi nhiệt hồi nhiệt – TXV – dàn lạnh – (hồi nhiệt) – van một chiều;
                  xả đá điện trở hoặc gas nóng (van điện từ gas nóng từ đầu đẩy, chảy ngược qua dàn)
  → ống hút chung → van khởi động KVL (giới hạn áp suất hút vào máy nén) → máy nén.
  Van điều chỉnh năng suất KVC: bypass gas nóng đầu đẩy về ống hút khi áp suất hút thấp hơn giá trị đặt,
  kèm van phun lỏng giữ nhiệt độ hơi hút. Rơ-le áp suất kép (HP/LP).
Đơn vị: °C, kW, kg/s, kJ/kg, Pa tuyệt đối.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

from . import tinh_chat as tc
from .thiet_ke import V_QUET, EV_A, EV_B, ET_C, TON_THAT_VO

# ---------------------------------------------------------------------------
# Thông số thiết bị (theo thuyết minh tính toán – core/thiet_ke.py)
# ---------------------------------------------------------------------------
UA_NGUNG = 0.48                  # kW/K dàn ngưng (≈ 17 m² × 28 W/m²K)
C_QUAT_NGUNG = 0.44              # kW/K gió dàn ngưng (≈ 1360 m³/h)
C_NGUNG = 8.0                    # kJ/K nhiệt dung dàn ngưng
SC_CO_SO = 2.0                   # K quá lạnh sau bình chứa
Q_ONG_HUT = 0.025                # kW nhiệt xâm nhập ống hút chung
EPS_HX = 0.45                    # hiệu suất trao đổi nhiệt hồi nhiệt
# Nạp gas (kg R404A)
M_NAP = 2.45
M_BINH_CHUA = 3.2                # bình chứa 4 L, mức nạp an toàn 80 % ≈ 3,2 kg lỏng
M_DAN_NGUNG = 0.45
M_DUONG_ONG = 0.46
M_DAN_LANH = {"mat": 0.06, "dong": 0.06}
M_DAN_NGUNG_NGAP = 1.1           # lượng lỏng làm ngập toàn bộ dàn ngưng
# Van điều chỉnh
M_KVC_MAX = 54.0 / 3600          # kg/s – KVC 12: ≈ 2,1 kW (R404A, −30 °C) ở độ lệch 0,1 bar
DP_KVC = 0.1e5                   # Pa – độ lệch áp suất ứng với M_KVC_MAX (phần đầu P-band)
T_HUT_PHUN = 10.0                # °C – van phun lỏng giữ hơi hút vào máy nén ≤ giá trị này khi có bypass
# Bảo vệ (bar dư)
HP_NGAT = 24.8
HP_DAT_LAI = 20.8               # KP17W: vi sai HP cố định 4 bar
TD_NGAT = 135.0                  # °C nhiệt độ đầu đẩy bảo vệ
I_RLA = 2.2                      # A dòng định mức máy nén


@dataclass(frozen=True)
class Buong:
    ten: str
    UA_vo: float        # kW/K vỏ + kính + lọt khí
    C_kk: float         # kJ/K không khí + vỏ trong + giá
    C_hang: float       # kJ/K mẫu thử
    UA_hang: float      # kW/K
    UA_dan: float       # kW/K dàn lạnh sạch
    C_gio: float        # kW/K lưu lượng gió quạt dàn lạnh
    q_quat: float       # kW nhiệt quạt
    p_dien_tro: float   # kW điện trở xả đá
    C_dan: float        # kJ/K nhiệt dung dàn lạnh
    am: float           # kg/h ẩm đóng băng khi chạy định mức
    M_nua: float        # kg đá làm UA giảm một nửa
    M_tac: float        # kg đá làm tắc gió
    q_dm: float         # kW năng suất thiết kế
    m_txv: float        # kg/s năng suất TXV mở hết tại ΔP định mức
    dP_dm: float        # Pa


BUONG = {
    "mat": Buong("Buồng mát", UA_vo=0.0011, C_kk=25.0, C_hang=8.4, UA_hang=0.0025, UA_dan=0.040, C_gio=0.090,
                 q_quat=0.015, p_dien_tro=0.0, C_dan=3.0, am=0.010, M_nua=0.15, M_tac=0.35, q_dm=0.30,
                 m_txv=0.0050, dP_dm=14.0e5),
    "dong": Buong("Buồng đông", UA_vo=0.0010, C_kk=25.0, C_hang=4.2, UA_hang=0.0018, UA_dan=0.046, C_gio=0.090,
                  q_quat=0.015, p_dien_tro=0.150, C_dan=2.5, am=0.008, M_nua=0.12, M_tac=0.28, q_dm=0.32,
                  m_txv=0.0070, dP_dm=17.0e5),
}


def eta_v(pr: float) -> float:
    return max(0.03, EV_A * (1 - EV_B * (max(pr, 1.0) ** (1 / 1.15) - 1)))


def eta_tp(pr: float) -> float:
    c0, c1, c2 = ET_C
    return max(0.25, c0 + c1 * pr + c2 * pr * pr)


def phi_qn(r: float) -> float:
    r = min(max(r, 0.0), 1.0)
    return 1 - 0.3 * r - 0.7 * r ** 4


def bar_du(p: float) -> float:
    return (p - tc.P_ATM) / 1e5


def p_tu_bar_du(b: float) -> float:
    return b * 1e5 + tc.P_ATM


# ---------------------------------------------------------------------------
# Dàn lạnh + TXV + trao đổi nhiệt hồi nhiệt
# ---------------------------------------------------------------------------
@dataclass
class VaoDan:
    T_kk: float
    quat: bool
    da: float
    mo_van_dt: bool
    ro_van_dt: float
    M_du: float
    sh_tinh: float
    lech_bau: float
    hx: bool              # dùng bộ trao đổi nhiệt hồi nhiệt
    P_nhiet: float = 0.0  # kW nhiệt cấp trực tiếp vào dàn (xả đá gas nóng)


def nang_suat_khong_khi(k: Buong, v: VaoDan) -> tuple[float, float]:
    tac = min(1.0, v.da / k.M_tac)
    C = k.C_gio * max(0.2, 1 - 0.8 * tac) if v.quat else 0.05 * k.C_gio
    UA = k.UA_dan / (1 + v.da / k.M_nua) * (1.0 if v.quat else 0.25)
    return (1 - math.exp(-UA / C)) * C, UA


def _theo_m(m, Q0, dT, dh0, cp, hin, te):
    hv, hl = tc.h_v(te), tc.h_l(te)
    if m <= 1e-8 or Q0 <= 0:
        return 0.0, 0.0, hv, (dT * 0.98 if dT > 0 else 0.0), 1.0
    if m * dh0 >= Q0:
        h = hin + Q0 / m
        return m, Q0, h, 0.0, min(1.0, (h - hl) / (hv - hl))
    lo, hi = 0.0, 0.98 * dT
    for _ in range(26):
        sh = 0.5 * (lo + hi)
        if m * (dh0 + cp * sh) - Q0 * phi_qn(sh / dT) > 0:
            hi = sh
        else:
            lo = sh
    sh = 0.5 * (lo + hi)
    return m, m * (dh0 + cp * sh), hv + cp * sh, sh, 1.0


def tinh_dan(i: str, v: VaoDan, te: float, pc: float, hin: float, t_long: float, x_vao: float, nghet: float) -> dict:
    """Một dàn lạnh ở nhiệt độ bay hơi te. hin: entanpi lỏng trước bộ hồi nhiệt (t_long)."""
    k = BUONG[i]
    eC, _ = nang_suat_khong_khi(k, v)
    dT = v.T_kk - te
    Q0 = eC * dT if dT > 0.05 else 0.0
    hv, cp = tc.h_v(te), tc.cp_hut(te)
    pe = tc.p_sat(te)
    he_so = math.sqrt(max(pc - pe, 1e4) / k.dP_dm) * (1 - x_vao) ** 2 * (1 - nghet)
    m_cap = k.m_txv * he_so
    if not v.mo_van_dt:
        m_ro = v.ro_van_dt * m_cap
        Q_du = 0.8 * Q0 * min(1.0, v.M_du / M_DAN_LANH[i])
        m_du = Q_du / max(hv - tc.h_l(te), 50.0)
        m = m_du + m_ro
        if m <= 1e-8:
            return dict(m=0.0, Q=0.0, h=hv + cp * min(max(dT, 0), 15) * 0.5, h_ra=hv, SH=max(0.0, dT * 0.5), x=1.0,
                        mo=0.0, m_du=0.0, q_hx=0.0, h_txv=hin, Q0=Q0)
        dh0 = max(hv - hin, 5.0)
        return dict(m=m, Q=Q_du + m_ro * dh0, h=hv, h_ra=hv, SH=0.0, x=1.0, mo=0.0, m_du=m_du, q_hx=0.0, h_txv=hin, Q0=Q0)
    if Q0 <= 0:
        return dict(m=0.0, Q=0.0, h=hv, h_ra=hv, SH=0.0, x=1.0, mo=0.0, m_du=0.0, q_hx=0.0, h_txv=hin, Q0=Q0)
    sh_t = v.sh_tinh + 1.0 - v.lech_bau
    q_hx = 0.0
    for _ in range(3):           # lặp: độ quá lạnh do hồi nhiệt phụ thuộc nhiệt độ hơi ra dàn
        h_txv = hin - q_hx
        dh0 = max(hv - h_txv, 5.0)
        if sh_t <= 0.2:
            m_van = min(m_cap, Q0 / dh0 * (1 + 0.15 * (0.2 - sh_t)))
            m, Q, h, sh, x = _theo_m(m_van, Q0, dT, dh0, cp, h_txv, te)
            mo = 100 * m_van / m_cap
        else:
            s_ = min(sh_t, 0.95 * dT)
            Q = Q0 * phi_qn(s_ / dT)
            m_can = Q / (dh0 + cp * s_)
            if m_can <= m_cap:
                m, h, sh, x, mo = m_can, hv + cp * s_, s_, 1.0, 100 * m_can / m_cap
            else:
                m, Q, h, sh, x = _theo_m(m_cap, Q0, dT, dh0, cp, h_txv, te)
                mo = 100.0
        t_ra = te + sh
        q_moi = EPS_HX * cp * max(0.0, t_long - t_ra) if (v.hx and x >= 0.999) else (
            EPS_HX * 0.5 * cp * max(0.0, t_long - te) if v.hx else 0.0)
        if abs(q_moi - q_hx) < 0.05:
            q_hx = q_moi
            break
        q_hx = q_moi
    return dict(m=m, Q=Q, h=h + q_hx, h_ra=h, SH=sh, x=x, mo=mo, m_du=0.0, q_hx=q_hx, h_txv=hin - q_hx, Q0=Q0)


# ---------------------------------------------------------------------------
# Máy nén, van điều chỉnh, toàn hệ thống
# ---------------------------------------------------------------------------
def may_nen(te_vao: float, Tc: float, t_vao: float, x_vao: float = 1.0) -> dict:
    pe, pc = tc.p_sat(te_vao), tc.p_sat(Tc)
    pr = pc / pe
    rho = tc.rho_hut(te_vao, t_vao) / max(0.35, min(1.0, x_vao))
    m = rho * V_QUET * eta_v(pr)
    dhis = tc.dh_dang_entropi(te_vao, Tc, t_vao) if Tc > te_vao + 5 else 1.0
    W = m * dhis / eta_tp(pr)
    return dict(m=m, W=W, dh=W * (1 - TON_THAT_VO) / max(m, 1e-9), pr=pr, eta_v=eta_v(pr), eta_tp=eta_tp(pr))


def kvc_bypass(te_mn: float, te_kvc: float, ket: bool) -> float:
    """Lưu lượng gas nóng qua van điều chỉnh năng suất (kg/s) theo áp suất phía hút."""
    if ket:
        return 0.0
    dp = tc.p_sat(te_kvc) - tc.p_sat(te_mn)
    return M_KVC_MAX * min(1.0, max(0.0, dp / DP_KVC))


def giai_he(tc_doan: float, T_mt: float, quat_ngung: bool, ban_ngung: float, vao: dict, M_nap: float, nghet: float,
            te_kvp: float, kvp_ket: bool, te_kvc: float, kvc_ket: bool, te_kvl: float, kvl_tiet: float,
            ngap_kvr: float, phun_long: bool, hg_dong: bool) -> dict:
    """Giải áp suất ống hút chung khi máy nén chạy, tại nhiệt độ ngưng tụ hiện thời tc_doan."""
    M_dl = sum(M_DAN_LANH[i] if vao[i].mo_van_dt else min(M_DAN_LANH[i], vao[i].M_du) for i in vao)
    # KVR giữ áp suất ngưng: khi trời mát, lỏng bị giữ lại trong dàn ngưng (ngập) để tk ≥ tc_kvr
    C_air = C_QUAT_NGUNG if quat_ngung else 0.05 * C_QUAT_NGUNG
    eC0 = (1 - math.exp(-UA_NGUNG * (1 - ban_ngung) / C_air)) * C_air
    M_bc = M_nap - M_DAN_NGUNG - M_DUONG_ONG - M_dl - ngap_kvr * M_DAN_NGUNG_NGAP
    if M_bc < 0:
        x_vao, ngap, muc_bc = min(0.45, 0.4 * (-M_bc)), 0.0, 0.0
    elif M_bc > M_BINH_CHUA:
        x_vao, ngap, muc_bc = 0.0, min(0.8, (M_bc - M_BINH_CHUA) / M_DAN_NGUNG_NGAP), 100.0
    else:
        x_vao, ngap, muc_bc = 0.0, 0.0, 100 * M_bc / M_BINH_CHUA
    x_vao = min(0.6, x_vao + 0.15 * nghet)
    sc = SC_CO_SO + 12 * (ngap + ngap_kvr) if x_vao == 0 else 0.0
    UA = UA_NGUNG * (1 - ban_ngung) * (1 - min(0.9, ngap + ngap_kvr))
    eC = (1 - math.exp(-UA / C_air)) * C_air
    Tc = tc_doan
    pc = tc.p_sat(Tc)
    t_long = Tc - sc
    hl = tc.h_l(t_long)
    hin = hl + x_vao * (tc.h_v(t_long) - hl)
    mat, dong = vao["mat"], vao["dong"]

    def te_mat(te_hut):
        return te_hut + 0.5 if kvp_ket else max(te_kvp, te_hut + 0.5)

    def tinh(te_hut):
        dm = tinh_dan("mat", mat, te_mat(te_hut), pc, hin, t_long, x_vao, nghet)
        dd = tinh_dan("dong", dong, te_hut + 1.0, pc, hin, t_long, x_vao, nghet) if not hg_dong else \
            dict(m=0.0, Q=0.0, h=tc.h_v(te_hut), h_ra=tc.h_v(te_hut), SH=0.0, x=1.0, mo=0.0, m_du=0.0, q_hx=0.0,
                 h_txv=hin, Q0=0.0)
        m_dan = dm["m"] + dd["m"]
        h_dan = ((dm["m"] * dm["h"] + dd["m"] * dd["h"] + Q_ONG_HUT) / m_dan) if m_dan > 1e-7 else \
            tc.h_v(te_hut) + tc.cp_hut(te_hut) * 15
        # van khởi động KVL: áp suất vào máy nén ≤ te_kvl; kẹt/nghẹt làm tụt áp
        te_mn = min(te_hut, te_kvl) - 0.3
        if kvl_tiet > 0:
            te_mn = tc.t_sat(tc.p_sat(te_mn) * (1 - kvl_tiet))
        m_bp = kvc_bypass(te_mn, te_kvc, kvc_ket)
        # trộn hơi về + gas nóng bypass (h2 ≈ hơi đầu đẩy ước tính) + phun lỏng
        h2_uoc = tc.h_v(Tc) + tc.cp_day(Tc) * 45
        m_tr = m_dan + m_bp
        h_tr = (m_dan * h_dan + m_bp * h2_uoc) / m_tr if m_tr > 1e-8 else h_dan
        m_inj = 0.0
        if phun_long and m_bp > 1e-6:
            h_set = tc.h_v(te_mn) + tc.cp_hut(te_mn) * max(0.0, T_HUT_PHUN - te_mn)
            if h_tr > h_set:
                m_inj = m_tr * (h_tr - h_set) / max(h_set - hin, 20.0)
                h_tr = h_set
        m_v = m_tr + m_inj
        x_hut = tc.do_kho(te_mn, h_tr)
        t_hut = tc.t_tu_h_hut(te_mn, h_tr) if x_hut >= 1 else te_mn
        t_hut = min(t_hut, 90.0)
        r = may_nen(te_mn, Tc, t_hut, x_hut)
        return r["m"] - m_v, dict(dm=dm, dd=dd, m_dan=m_dan, m_bp=m_bp, m_inj=m_inj, h1=h_tr, x_hut=x_hut,
                                  t_hut=t_hut, te_mn=te_mn, r=r, h_dan=h_dan)

    lo = -55.0
    hi = min(max(mat.T_kk, dong.T_kk) - 0.3, Tc - 8)
    f_lo, _ = tinh(lo)
    if f_lo >= 0:
        te = lo
    else:
        f_hi, _ = tinh(hi)
        if f_hi <= 0:
            te = hi
        else:
            for _ in range(40):
                te = hi - f_hi * (hi - lo) / (f_hi - f_lo)
                f, _ = tinh(te)
                if abs(f) < 1e-7 or hi - lo < 0.01:
                    break
                if f > 0:
                    hi, f_hi = te, f
                    f_lo *= 0.5
                else:
                    lo, f_lo = te, f
                    f_hi *= 0.5
    _, d = tinh(te)
    r = d["r"]
    m = r["m"]
    h1 = d["h1"]
    h2 = h1 + r["dh"]
    T2 = tc.t_tu_h_day(Tc, h2)
    Q_ngung = (m - d["m_bp"]) * (h2 - hin)          # gas nóng bypass quay về ống hút, không qua dàn ngưng
    return dict(Te_hut=te, Te_mn=d["te_mn"], Te_mat=te_mat(te), Te_dong=te + 1.0, m=m, m_dan=d["m_dan"],
                m_bp=d["m_bp"], m_inj=d["m_inj"], W=r["W"], h1=h1, h2=h2, T2=T2, T_hut=d["t_hut"], x_hut=d["x_hut"],
                pr=r["pr"], dm=d["dm"], dd=d["dd"], eta_v=r["eta_v"], Tc=Tc, Pc=pc, SC=sc, x_vao=x_vao, ngap=ngap,
                ngap_kvr=ngap_kvr, muc_bc=muc_bc, hin=hin, T_long=t_long, eC_ngung=eC, eC0=eC0, Q_ngung=Q_ngung,
                h_dan=d["h_dan"])


def eC_ngung(quat: bool, ban: float, ngap: float = 0.0) -> float:
    C_air = C_QUAT_NGUNG if quat else 0.05 * C_QUAT_NGUNG
    return (1 - math.exp(-UA_NGUNG * (1 - ban) * (1 - ngap) / C_air)) * C_air


def ngap_can_cho_kvr(Q: float, T_mt: float, tc_kvr: float, quat: bool, ban: float) -> float:
    """Tỉ lệ dàn ngưng phải ngập lỏng để tk = tc_kvr (van KVR tiết lưu giữ áp suất ngưng)."""
    if tc_kvr <= T_mt + 0.5 or Q <= 0.01:
        return 0.0
    C_air = C_QUAT_NGUNG if quat else 0.05 * C_QUAT_NGUNG
    eC = Q / (tc_kvr - T_mt)
    if eC >= eC_ngung(quat, ban):
        return 0.0
    UA_can = -C_air * math.log(max(1e-6, 1 - eC / C_air))
    return float(min(0.85, max(0.0, 1 - UA_can / (UA_NGUNG * (1 - ban)))))
