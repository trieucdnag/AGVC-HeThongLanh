"""Tính toán thiết kế mô hình thực hành hệ thống lạnh 2 buồng có điều chỉnh năng suất và mô phỏng sự cố
(tham khảo cấu hình mô hình ET 422 – thiết bị chế tạo dùng R404A, nguồn 3 pha 380–400 V, máy nén kín).

Toàn bộ trạng thái môi chất tính bằng CoolProp. Máy nén: Tecumseh TAJ2464Z (piston kín LBP, 34,5 cm³, 3~400 V) –
hiệu suất thể tích và hiệu suất toàn phần được hiệu chỉnh từ bảng công suất EN 12900 của hãng (tk 30 °C và 40 °C,
hơi hút 20 °C, quá lạnh 0 K): sai lệch < 2 %.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, asdict

import CoolProp.CoolProp as CP

FL = "R404A"
K = 273.15
P_ATM = 101325.0

# ---------------------------------------------------------------------------
# Máy nén chọn: Tecumseh TAJ2464Z (dữ liệu hãng)
# ---------------------------------------------------------------------------
MAY_NEN = dict(
    ma="Tecumseh TAJ2464Z", loai="Piston kín, LBP (nhiệt độ bay hơi thấp)", hp=1.5, V_cm3=34.5, vong=2900,
    nguon="400–440 V / 3 pha / 50 Hz", RLA=2.2, LRA=15.9, moi_chat="R404A",
    bang={30: ([752, 1030, 1365, 1765, 2234, 2780, 3408], [650, 770, 892, 1015, 1141, 1270, 1405]),
          40: ([578, 820, 1108, 1449, 1850, 2317, 2855], [636, 778, 920, 1066, 1215, 1369, 1529])},
    te_bang=[-40, -35, -30, -25, -20, -15, -10],
)
V_QUET = MAY_NEN["V_cm3"] * 1e-6 * MAY_NEN["vong"] / 60          # m³/s
# hiệu chỉnh từ bảng hãng (xem kiem_tra_may_nen())
EV_A, EV_B = 0.8189, 0.04586          # η_v = A·[1 − B·(π^(1/1,15) − 1)]
ET_C = (0.43462, 0.020750, -0.0012930)  # η_tp = c0 + c1·π + c2·π²   (W = m·Δh_s / η_tp)
TON_THAT_VO = 0.35                     # tỉ lệ điện năng tỏa qua vỏ máy nén kín có quạt làm mát (không vào môi chất)


def p_sat(t: float, q: int = 1) -> float:
    return CP.PropsSI("P", "T", t + K, "Q", q, FL)


def t_sat(p: float) -> float:
    return CP.PropsSI("T", "P", p, "Q", 1, FL) - K


def bar_du(p: float) -> float:
    return (p - P_ATM) / 1e5


def eta_v(pr: float) -> float:
    return max(0.05, EV_A * (1 - EV_B * (max(pr, 1.0) ** (1 / 1.15) - 1)))


def eta_tp(pr: float) -> float:
    c0, c1, c2 = ET_C
    return max(0.25, c0 + c1 * pr + c2 * pr * pr)


def may_nen(te: float, tc: float, t_hut: float) -> dict:
    """Lưu lượng, công suất điện, trạng thái đầu đẩy của máy nén ở (te, tc, nhiệt độ hơi hút)."""
    pe, pc = p_sat(te), p_sat(tc, 0)
    t_hut = max(t_hut, te + 0.5)
    h1 = CP.PropsSI("H", "P", pe, "T", t_hut + K, FL) / 1000
    s1 = CP.PropsSI("S", "P", pe, "T", t_hut + K, FL)
    rho = CP.PropsSI("D", "P", pe, "T", t_hut + K, FL)
    pr = pc / pe
    m = rho * V_QUET * eta_v(pr)
    dhs = CP.PropsSI("H", "P", pc, "S", s1, FL) / 1000 - h1
    W = m * dhs / eta_tp(pr)                            # kW
    h2 = h1 + W * (1 - TON_THAT_VO) / m
    T2 = CP.PropsSI("T", "P", pc, "H", h2 * 1000, FL) - K
    return dict(m=m, W=W, h1=h1, h2=h2, T2=T2, pr=pr, eta_v=eta_v(pr), eta_tp=eta_tp(pr), pe=pe, pc=pc)


def kiem_tra_may_nen() -> list:
    """So sánh mô hình với bảng công suất hãng (hơi hút 20 °C, quá lạnh 0 K)."""
    ra = []
    for tc, (Q, W) in MAY_NEN["bang"].items():
        h3 = CP.PropsSI("H", "T", tc + K, "Q", 0, FL) / 1000
        for te, q, w in zip(MAY_NEN["te_bang"], Q, W):
            r = may_nen(te, tc, 20.0)
            ra.append(dict(tc=tc, te=te, Q_hang=q, Q_mh=r["m"] * (r["h1"] - h3) * 1000, W_hang=w, W_mh=r["W"] * 1000))
    return ra


# ---------------------------------------------------------------------------
# Thông số thiết kế
# ---------------------------------------------------------------------------
@dataclass
class ThongSoTK:
    t_mt: float = 35.0          # °C nhiệt độ môi trường thiết kế (phòng thực hành mùa nóng)
    phi_mt: float = 0.65        # độ ẩm môi trường
    dt_ngung: float = 12.0      # K, tk − tmt
    # buồng mát
    t_mat: float = 2.0
    dt_mat: float = 10.0        # K, t buồng − te
    # buồng đông
    t_dong: float = -18.0
    dt_dong: float = 10.0
    # kích thước trong mỗi buồng (m) và cách nhiệt
    rong: float = 0.60
    sau: float = 0.45
    cao: float = 0.45
    day_pu: float = 0.075       # m, PU
    lam_pu: float = 0.024       # W/m.K (kể cả lão hóa)
    kinh_r: float = 0.35        # m, cửa sổ kính quan sát
    kinh_c: float = 0.30
    U_kinh_mat: float = 2.8     # W/m²K kính hộp 2 lớp
    U_kinh_dong: float = 1.7    # W/m²K kính hộp 3 lớp có sấy
    lan_trao_doi: float = 3.0   # lần/h – lọt khí khi mở cửa nạp/lấy mẫu thử
    p_quat_dl: float = 15.0     # W quạt dàn lạnh mỗi buồng
    tai_gia_max: float = 200.0  # W điện trở tải giả điều chỉnh được mỗi buồng (thí nghiệm thay đổi tải)
    du_phong: float = 1.20
    # chu trình
    sh: float = 6.0             # K độ quá nhiệt ra dàn (TXV)
    sc: float = 3.0             # K quá lạnh ra dàn ngưng / bình chứa
    eps_hx: float = 0.45        # hiệu suất bộ trao đổi nhiệt hồi nhiệt (lỏng – hơi)
    dp_hut: float = 0.15e5      # Pa tổn thất áp đường hút + EPR (kho mát quy đổi riêng)
    k_mat: float = 30.0         # W/m²K dàn lạnh có quạt (theo diện tích ngoài)
    k_dong: float = 22.0        # W/m²K có tính đá bám
    k_ngung: float = 28.0       # W/m²K dàn ngưng gió
    dt_kk_ngung: float = 8.0    # K độ tăng nhiệt độ gió qua dàn ngưng
    te_kvl: float = -12.0       # °C bão hòa – van khởi động KVL giới hạn áp suất hút vào máy nén
    te_kvc: float = -32.0       # °C bão hòa – van điều chỉnh năng suất KVC bắt đầu mở
    tc_kvr: float = 30.0        # °C bão hòa – van điều áp ngưng tụ KVR giữ áp suất ngưng tối thiểu


def _h_kk(t, phi):
    ps = 610.94 * math.exp(17.625 * t / (t + 243.04))
    w = 0.622 * phi * ps / (101325 - phi * ps)
    return 1.006 * t + w * (2501 + 1.86 * t), w


def tai_nhiet(ts: ThongSoTK, buong: str) -> dict:
    """Tải nhiệt một buồng (W)."""
    t_b = ts.t_mat if buong == "mat" else ts.t_dong
    dT = ts.t_mt - t_b
    a, b, c, d = ts.rong, ts.sau, ts.cao, ts.day_pu
    A_trong = 2 * (a * b + a * c + b * c)
    A_ngoai = 2 * ((a + 2 * d) * (b + 2 * d) + (a + 2 * d) * (c + 2 * d) + (b + 2 * d) * (c + 2 * d))
    A_kinh = ts.kinh_r * ts.kinh_c
    A_vach = (A_trong + A_ngoai) / 2 - A_kinh
    U_vach = 1 / (1 / 8 + d / ts.lam_pu + 1 / 20)
    Q1 = U_vach * A_vach * dT
    U_k = ts.U_kinh_mat if buong == "mat" else ts.U_kinh_dong
    Q2 = U_k * A_kinh * dT
    V = a * b * c
    h_ngoai, _ = _h_kk(ts.t_mt, ts.phi_mt)
    h_trong, _ = _h_kk(t_b, 0.90)
    rho = 1.2
    Q3 = ts.lan_trao_doi * V * rho * (h_ngoai - h_trong) * 1000 / 3600
    Q4 = ts.p_quat_dl
    if buong == "mat":       # mẫu thử: 2 kg nước 30 → 4 °C trong 2 giờ
        Q5 = 2.0 * 4.19 * (30 - 4) * 1000 / 7200
        mau = "2 kg nước 30 → 4 °C trong 2 h"
    else:                    # 1 kg nước 30 °C → đá −15 °C trong 4 giờ
        Q5 = 1.0 * (4.19 * 30 + 334 + 2.1 * 15) * 1000 / (4 * 3600)
        mau = "1 kg nước 30 °C → đá −15 °C trong 4 h"
    Q_co_so = Q1 + Q2 + Q3 + Q4 + Q5
    Q_tk = Q_co_so * ts.du_phong + ts.tai_gia_max
    return dict(t_b=t_b, dT=dT, A_vach=A_vach, U_vach=U_vach, A_kinh=A_kinh, U_kinh=U_k, V=V,
                Q1=Q1, Q2=Q2, Q3=Q3, Q4=Q4, Q5=Q5, mau=mau, Q_co_so=Q_co_so, Q_tk=Q_tk)


def chu_trinh(te_dan: float, te_hut: float, tc: float, ts: ThongSoTK, hx: bool = True) -> dict:
    """Chu trình 1 dàn: dàn bay hơi ở te_dan, máy nén hút ở te_hut (sau EPR), trao đổi nhiệt hồi nhiệt."""
    pc = p_sat(tc, 0)
    t3 = tc - ts.sc
    h3 = CP.PropsSI("H", "P", pc, "T", t3 + K, FL) / 1000
    pe = p_sat(te_dan)
    t5 = te_dan + ts.sh                                 # hơi ra dàn (bầu TXV)
    h5 = CP.PropsSI("H", "P", pe, "T", t5 + K, FL) / 1000
    cp_v = CP.PropsSI("C", "P", pe, "T", t5 + K, FL) / 1000
    cp_l = CP.PropsSI("C", "P", pc, "T", t3 + K, FL) / 1000
    q_hx = 0.0
    if hx:
        q_hx = ts.eps_hx * cp_v * (t3 - t5)              # phía hơi có C nhỏ hơn
    h3b = h3 - q_hx                                     # lỏng sau trao đổi nhiệt, vào TXV
    t3b = t3 - q_hx / cp_l
    h1d = h5 + q_hx                                     # hơi sau trao đổi nhiệt
    ph = p_sat(te_hut)
    t1 = CP.PropsSI("T", "P", ph, "H", h1d * 1000, FL) - K
    q0 = h5 - h3b
    return dict(pc=pc, pe=pe, ph=ph, h3=h3, h3b=h3b, t3=t3, t3b=t3b, h5=h5, t5=t5, h1=h1d, t1=t1, q0=q0, q_hx=q_hx)


def ong(m: float, rho: float) -> list:
    """Vận tốc trong các cỡ ống đồng (OD inch, chiều dày 0,8 mm)."""
    ra = []
    for ten, od in (("1/4\"", 6.35), ("3/8\"", 9.52), ("1/2\"", 12.7), ("5/8\"", 15.88), ("3/4\"", 19.05)):
        di = (od - 1.6) / 1000
        v = m / rho / (math.pi * di * di / 4)
        ra.append((ten, od, v))
    return ra


def chon_ong(m: float, rho: float, v_min: float, v_max: float) -> tuple:
    ds = ong(m, rho)
    for ten, od, v in reversed(ds):          # ống lớn nhất còn đạt v ≥ v_min
        if v_min <= v <= v_max:
            return ten, od, v
    best = min(ds, key=lambda x: abs(x[2] - (v_min + v_max) / 2))
    return best


def tinh_thiet_ke(ts: ThongSoTK | None = None) -> dict:
    ts = ts or ThongSoTK()
    tc = ts.t_mt + ts.dt_ngung
    te_m = ts.t_mat - ts.dt_mat
    te_d = ts.t_dong - ts.dt_dong
    te_hut = te_d - 2.0                       # tổn thất áp đường hút quy ra nhiệt độ bão hòa
    L = {b: tai_nhiet(ts, b) for b in ("mat", "dong")}
    Qm, Qd = L["mat"]["Q_tk"] / 1000, L["dong"]["Q_tk"] / 1000
    # chu trình chế độ song song (EPR giữ te buồng mát)
    cm = chu_trinh(te_m, te_hut, tc, ts)
    cdg = chu_trinh(te_d, te_hut, tc, ts)
    m_m, m_d = Qm / cm["q0"], Qd / cdg["q0"]
    m_dan = m_m + m_d
    h1 = (m_m * cm["h1"] + m_d * cdg["h1"]) / m_dan
    ph = p_sat(te_hut)
    t1 = CP.PropsSI("T", "P", ph, "H", h1 * 1000, FL) - K
    mn = may_nen(te_hut, tc, t1)
    Q_mn = mn["m"] * (h1 - cm["h3b"] * m_m / m_dan - cdg["h3b"] * m_d / m_dan)
    du = mn["m"] - m_dan                       # dư lưu lượng máy nén -> cần bypass gas nóng (KVC)
    # Máy nén dư năng suất so với tải -> áp suất hút giảm tới khi van điều chỉnh năng suất KVC mở (te_kvc):
    # lưu lượng gas nóng KVC phải bypass = lưu lượng máy nén tại te_kvc − lưu lượng các dàn đang làm việc.
    h3k = cm["h3"]
    hv_kvc = CP.PropsSI("H", "T", ts.te_kvc + K, "Q", 1, FL) / 1000
    che_do = {}
    for ten, Q, ds in (("Song song 2 buồng", Qm + Qd, (cm, cdg)), ("Chỉ buồng mát", Qm, (cm,)),
                       ("Chỉ buồng đông", Qd, (cdg,)), ("Không tải (cả 2 van điện từ đóng)", 0.0, ())):
        r = may_nen(ts.te_kvc, tc, 10.0)               # hơi hút được phun lỏng giữ ≈ 10 °C
        if ten.startswith("Song"):
            m_e = m_dan
        elif ds:
            m_e = Q / ds[0]["q0"]
        else:
            m_e = 0.0
        Q_mn = r["m"] * (hv_kvc + 1.0 - h3k)           # năng suất máy nén quy đổi tại te_kvc
        bp = max(0.0, r["m"] - m_e)
        che_do[ten] = dict(Q=Q, m_dan=m_e, m_mn=r["m"], bp=bp, Q_bp=bp * (hv_kvc - h3k), Q_mn=Q_mn, W=r["W"], T2=r["T2"],
                           ty_le=m_e / r["m"])
    # dàn ngưng: tải lớn nhất khi áp suất hút cao nhất (KVL) – sau xả đá, khởi động buồng nóng
    r_max = may_nen(ts.te_kvl, tc, ts.te_kvl + 15)
    h3 = CP.PropsSI("H", "P", p_sat(tc, 0), "T", tc - ts.sc + K, FL) / 1000
    Qk_max = r_max["m"] * (r_max["h2"] - h3)
    Qk_tk = mn["m"] * (mn["h2"] - h3)
    rho_kk, cp_kk = 1.15, 1.006
    V_kk = Qk_max / (rho_kk * cp_kk * ts.dt_kk_ngung) * 3600
    t_ra = ts.t_mt + ts.dt_kk_ngung
    lmtd = ((tc - ts.t_mt) - (tc - t_ra)) / math.log((tc - ts.t_mt) / (tc - t_ra))
    A_ngung = Qk_max * 1000 / (ts.k_ngung * lmtd)
    # dàn lạnh
    A_dl = {b: (L[b]["Q_tk"] / ((ts.k_mat if b == "mat" else ts.k_dong) * (ts.dt_mat if b == "mat" else ts.dt_dong)))
            for b in L}
    V_dl = {b: L[b]["Q_tk"] / 1000 / (1.25 * 1.006 * 4.0) * 3600 for b in L}   # Δt gió 4 K
    # ống
    rho_hut = CP.PropsSI("D", "P", ph, "T", t1 + K, FL)
    rho_day = CP.PropsSI("D", "P", p_sat(tc, 0), "H", mn["h2"] * 1000, FL)
    rho_long = CP.PropsSI("D", "P", p_sat(tc, 0), "T", tc - ts.sc + K, FL)
    ong_kq = dict(
        hut=chon_ong(mn["m"], rho_hut, 6.0, 15.0),
        day=chon_ong(mn["m"], rho_day, 2.5, 15.0),
        long=chon_ong(mn["m"], rho_long, 0.2, 1.2),
        hut_mat=chon_ong(m_m, CP.PropsSI("D", "P", p_sat(te_m), "H", cm["h1"] * 1000, FL), 4.0, 15.0),
        hut_dong=chon_ong(m_d, CP.PropsSI("D", "P", p_sat(te_d), "H", cdg["h1"] * 1000, FL), 4.0, 15.0),
    )
    # nạp gas (ước tính theo thể tích trong)
    rl = rho_long
    rv_c = CP.PropsSI("D", "T", tc + K, "Q", 1, FL)
    nap = [
        ("Dàn ngưng (≈ 1,2 L, 30 % lỏng)", 1.2e-3 * (0.30 * rl + 0.70 * rv_c)),
        ("Bình chứa 4 L (lỏng 30 % khi chạy)", 4.0e-3 * 0.30 * rl),
        ("Ống lỏng 3/8\" dài 4 m", 4 * math.pi * (7.92e-3) ** 2 / 4 * rl),
        ("Ống lỏng 1/4\" 2 nhánh × 1,5 m", 3 * math.pi * (4.75e-3) ** 2 / 4 * rl),
        ("Phin lọc, mắt ga, trao đổi nhiệt, lưu lượng kế", 0.25e-3 * rl),
        ("2 dàn lạnh (≈ 0,5 L mỗi dàn, 25 % lỏng)", 2 * 0.5e-3 * 0.25 * CP.PropsSI("D", "T", te_m + K, "Q", 0, FL)),
        ("Ống hút, ống đẩy (hơi)", 0.10),
    ]
    M_nap = sum(v for _, v in nap)
    V_bc = (M_nap * 0.9 / rl) * 1.25 * 1000      # L – chứa được toàn bộ gas khi bảo trì (pump-down)
    # điện
    tai_dien = [
        ("Máy nén TAJ2464Z (3~400 V)", "3 pha", MAY_NEN["RLA"], mn["W"]),
        ("Quạt dàn ngưng Ø300–350 mm", "1 pha 220 V", 0.45, 0.090),
        ("Quạt dàn lạnh × 2", "1 pha 220 V", 0.14, 2 * ts.p_quat_dl / 1000),
        ("Điện trở xả đá buồng đông", "1 pha 220 V", 0.68, 0.150),
        ("Điện trở tải giả × 2 (điều chỉnh)", "1 pha 220 V", 1.82, 2 * ts.tai_gia_max / 1000),
        ("Van điện từ × 3, bộ điều khiển, PC, cảm biến", "1 pha 220 V", 0.9, 0.20),
    ]
    return dict(ts=asdict(ts), tc=tc, te_m=te_m, te_d=te_d, te_hut=te_hut, tai=L, Qm=Qm, Qd=Qd,
                cm=cm, cd=cdg, m_m=m_m, m_d=m_d, m_dan=m_dan, t1=t1, h1=h1, mn=mn, Q_mn=Q_mn, du=du,
                che_do=che_do, Qk_max=Qk_max, Qk_tk=Qk_tk, V_kk=V_kk, lmtd=lmtd, A_ngung=A_ngung,
                A_dl=A_dl, V_dl=V_dl, ong=ong_kq, nap=nap, M_nap=M_nap, V_bc=V_bc, tai_dien=tai_dien,
                rl=rl, kiem_mn=kiem_tra_may_nen(),
                cai_dat=dict(
                    KVP=(te_m, bar_du(p_sat(te_m))), KVC=(ts.te_kvc, bar_du(p_sat(ts.te_kvc))),
                    KVL=(ts.te_kvl, bar_du(p_sat(ts.te_kvl))), KVR=(ts.tc_kvr, bar_du(p_sat(ts.tc_kvr, 0))),
                    KVD=(ts.tc_kvr - 4, bar_du(p_sat(ts.tc_kvr - 4, 0))),
                    LP_ngat=(-40.0, bar_du(p_sat(-40.0))), LP_dong=(-30.0, bar_du(p_sat(-30.0))),
                    HP_ngat=(55.0, bar_du(p_sat(55.0, 0))),
                ))
