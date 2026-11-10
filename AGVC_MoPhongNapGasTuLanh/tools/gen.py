"""Tính trước bảng tính chất môi chất (CoolProp) cho trang mô phỏng tủ lạnh mono 2 cửa (ống mao, timer xả đá).

Kết quả: data.json – trang mô phỏng nội suy từ các bảng này (chạy trong trình duyệt,
không cần Python khi dùng).

    pip install CoolProp numpy
    python gen.py
"""
import json
import math
import os

import numpy as np
from CoolProp.CoolProp import PropsSI

os.chdir(os.path.dirname(os.path.abspath(__file__)))

MOI_CHAT = ["R600a", "R134a", "R290"]
TEN_CP = {"R600a": "IsoButane", "R134a": "R134a", "R290": "Propane"}
# Lượng nạp điển hình (g): tủ lạnh 2 cửa ~ 250 lít; tủ mát 1 cửa kính ~ 300 lít
LUONG_NAP = {"2cua": {"R600a": 45, "R134a": 110, "R290": 40},
             "mat": {"R600a": 65, "R134a": 160, "R290": 55}}
NHOM_AT = {"R600a": "A3 (dễ cháy)", "R134a": "A1 (không cháy)", "R290": "A3 (dễ cháy)"}
GWP = {"R600a": 3, "R134a": 1430, "R290": 3}

# Lưới bảng
T_SAT = np.arange(-50.0, 75.01, 1.0)                       # °C
T0_G = np.arange(-50.0, 12.01, 2.0)                        # °C, nhiệt độ bay hơi
SH_G = np.array([0, 2, 4, 6, 8, 10, 13, 16, 20, 25, 30, 35, 40, 45, 50, 55, 60, 65, 70, 80, 90], float)
TK_G = np.arange(15.0, 70.01, 2.5)                         # °C, nhiệt độ ngưng tụ
DH_G = np.arange(0.0, 160.01, 5.0)                         # kJ/kg, h - h" ở Pk

# Thông số mô hình dùng chung với trang (giữ thống nhất với template.html)
ETA_I = 0.72          # hiệu suất chỉ thị máy nén
LAM0, LAM_K = 0.92, 0.045   # λ = LAM0 - LAM_K·(π - 1)
EPS_HX = 0.55         # hiệu quả trao đổi nhiệt hồi nhiệt (ống lỏng – ống hút)
F_VO = 0.30           # tỉ lệ công nén tỏa ra qua vỏ máy nén kín (làm mát vỏ bằng gió khoang máy)
DM_F = dict(t0=-25.0, tk=42.0, sh=5.0, sc=3.0, n=2900, Q0=110.0)   # điểm định mức (máy nén 2 cực 50 Hz)
DM_R = dict(t0=-12.0, tk=45.0, sh=5.0, sc=3.0, n=2900, Q0=110.0)   # điểm so sánh khi tải nặng
DM_TU = {"2cua": DM_F,                                                  # tủ lạnh 2 cửa: dàn lạnh ngăn đông
         "mat": dict(t0=-10.0, tk=45.0, sh=5.0, sc=3.0, n=2900, Q0=250.0)}   # tủ mát: máy nén, ống mao chọn theo t0 −10 °C
MO_DM = 1.0           # ống mao: tiết diện cố định


def r(x, n=4):
    return float(round(x, n))


def bang_mot(fl):
    cp = TEN_CP[fl]
    sat = dict(T=[], P=[], hl=[], hv=[], sl=[], sv=[], rl=[], vv=[], cpv=[])
    for t in T_SAT:
        T = t + 273.15
        sat["T"].append(r(t, 2))
        sat["P"].append(r(PropsSI("P", "T", T, "Q", 0, cp) / 1e5, 5))
        sat["hl"].append(r(PropsSI("H", "T", T, "Q", 0, cp) / 1e3, 3))
        sat["hv"].append(r(PropsSI("H", "T", T, "Q", 1, cp) / 1e3, 3))
        sat["sl"].append(r(PropsSI("S", "T", T, "Q", 0, cp) / 1e3, 5))
        sat["sv"].append(r(PropsSI("S", "T", T, "Q", 1, cp) / 1e3, 5))
        sat["rl"].append(r(PropsSI("D", "T", T, "Q", 0, cp), 3))
        sat["vv"].append(r(1 / PropsSI("D", "T", T, "Q", 1, cp), 6))
        sat["cpv"].append(r(PropsSI("C", "T", T, "Q", 1, cp) / 1e3, 4))

    # hơi quá nhiệt ở P0: h, s, v theo (t0, SH)
    H1, S1, V1, H2S = [], [], [], []
    for t0 in T0_G:
        P0 = PropsSI("P", "T", t0 + 273.15, "Q", 1, cp)
        rh, rs, rv, r2 = [], [], [], []
        for sh in SH_G:
            if sh == 0:
                h = PropsSI("H", "P", P0, "Q", 1, cp); s = PropsSI("S", "P", P0, "Q", 1, cp)
                v = 1 / PropsSI("D", "P", P0, "Q", 1, cp)
            else:
                T1 = t0 + sh + 273.15
                h = PropsSI("H", "P", P0, "T", T1, cp); s = PropsSI("S", "P", P0, "T", T1, cp)
                v = 1 / PropsSI("D", "P", P0, "T", T1, cp)
            rh.append(r(h / 1e3, 3)); rs.append(r(s / 1e3, 5)); rv.append(r(v, 6))
            row = []
            for tk in TK_G:
                Pk = PropsSI("P", "T", tk + 273.15, "Q", 0, cp)
                row.append(r(PropsSI("H", "P", Pk, "S", s, cp) / 1e3, 3))
            r2.append(row)
        H1.append(rh); S1.append(rs); V1.append(rv); H2S.append(r2)

    # nhiệt độ hơi quá nhiệt ở Pk theo (tk, h - h")
    T2 = []
    for tk in TK_G:
        Pk = PropsSI("P", "T", tk + 273.15, "Q", 0, cp)
        hv = PropsSI("H", "P", Pk, "Q", 1, cp)
        T2.append([r(PropsSI("T", "P", Pk, "H", hv + dh * 1e3, cp) - 273.15, 3) for dh in DH_G])

    # vòm bão hòa cho đồ thị lgP-h
    Tc = PropsSI("Tcrit", cp); Pc = PropsSI("pcrit", cp)
    hl, hv, P = [], [], []
    for T in Tc - np.geomspace(Tc - 213.15, 0.08, 120):
        try:
            a = PropsSI("H", "T", T, "Q", 0, cp) / 1e3; b = PropsSI("H", "T", T, "Q", 1, cp) / 1e3
            p = PropsSI("P", "T", T, "Q", 0, cp) / 1e5
        except Exception:
            continue
        hl.append(r(a, 2)); hv.append(r(b, 2)); P.append(r(p, 5))
    hc = (hl[-1] + hv[-1]) / 2
    vom = dict(h=hl + [r(hc, 2)] + hv[::-1], P=P + [r(P[-1], 5)] + P[::-1])

    # đường đẳng nhiệt trong vùng hơi quá nhiệt (để đọc t2 trên đồ thị)
    dang_nhiet = []
    for tt in [-20, 0, 20, 40, 60, 80, 100]:
        hs, ps = [], []
        for p in np.geomspace(0.3, min(Pc / 1e5 * 0.95, 40), 40):
            try:
                Tsat = PropsSI("T", "P", p * 1e5, "Q", 1, cp)
                if tt + 273.15 <= Tsat + 0.2:
                    continue
                hs.append(r(PropsSI("H", "P", p * 1e5, "T", tt + 273.15, cp) / 1e3, 2)); ps.append(r(p, 4))
            except Exception:
                pass
        if len(hs) > 3:
            dang_nhiet.append(dict(t=tt, h=hs, P=ps))

    return dict(sat=sat, H1=H1, S1=S1, V1=V1, H2S=H2S, T2=T2, vom=vom, dang_nhiet=dang_nhiet,
                Tc=r(Tc - 273.15, 2), Pc=r(Pc / 1e5, 3))


def chu_trinh(fl, t0, tk, sh, sc, n=None, Vh=None):
    """Chu trình định mức có hồi nhiệt (tính chính xác bằng CoolProp)."""
    cp = TEN_CP[fl]
    P0 = PropsSI("P", "T", t0 + 273.15, "Q", 1, cp); Pk = PropsSI("P", "T", tk + 273.15, "Q", 0, cp)
    t1a = t0 + sh
    h1a = PropsSI("H", "P", P0, "T", t1a + 273.15, cp) if sh > 0 else PropsSI("H", "P", P0, "Q", 1, cp)
    t3 = tk - sc
    h3 = PropsSI("H", "T", t3 + 273.15, "Q", 0, cp)          # lỏng quá lạnh ≈ lỏng bão hòa cùng nhiệt độ
    t1 = t1a + EPS_HX * (t3 - t1a)
    h1 = PropsSI("H", "P", P0, "T", t1 + 273.15, cp)
    h3a = h3 - (h1 - h1a)
    s1 = PropsSI("S", "P", P0, "T", t1 + 273.15, cp)
    v1 = 1 / PropsSI("D", "P", P0, "T", t1 + 273.15, cp)
    h2s = PropsSI("H", "P", Pk, "S", s1, cp)
    l = (h2s - h1) / ETA_I                   # công nén riêng cấp cho môi chất
    h2 = h1 + (1 - F_VO) * l                 # phần còn lại tỏa qua vỏ máy nén
    t2 = PropsSI("T", "P", Pk, "H", h2, cp) - 273.15
    q0 = (h1a - h3a) / 1e3; l = l / 1e3; qk = (h2 - h3) / 1e3
    pi = Pk / P0
    lam = LAM0 - LAM_K * (pi - 1)
    rho3 = PropsSI("D", "T", t3 + 273.15, "Q", 0, cp)
    out = dict(P0=P0 / 1e5, Pk=Pk / 1e5, pi=pi, q0=q0, l=l, qk=qk, eps=q0 / l, t1=t1, t2=t2,
               v1=v1, qv=q0 / v1, lam=lam, rho3=rho3, h3a=h3a / 1e3)
    return out


def main():
    data = dict(moi_chat={}, so_sanh={}, luoi=dict(T_SAT=T_SAT.tolist(), T0=T0_G.tolist(), SH=SH_G.tolist(),
                                                  TK=TK_G.tolist(), DH=DH_G.tolist()),
                hang=dict(ETA_I=ETA_I, LAM0=LAM0, LAM_K=LAM_K, EPS_HX=EPS_HX, MO_DM=MO_DM, F_VO=F_VO))
    for fl in MOI_CHAT:
        print("…", fl)
        b = bang_mot(fl)
        cF = chu_trinh(fl, **{k: DM_F[k] for k in ("t0", "tk", "sh", "sc")})
        cR = chu_trinh(fl, **{k: DM_R[k] for k in ("t0", "tk", "sh", "sc")})
        # Dung tích xi lanh chọn sao cho chế độ ngăn đông đạt Q0 định mức ở số vòng định mức
        mF = DM_F["Q0"] / 1e3 / cF["q0"]                                  # kg/s
        Vh = mF * cF["v1"] / (cF["lam"] * DM_F["n"] / 60)                 # m³/vòng
        # Tiết diện tương đương lớn nhất của từng cửa van (k·A·√(2ρΔP) = m)
        dP_F = (cF["Pk"] - cF["P0"]) * 1e5
        kC = mF / (math.sqrt(2 * cF["rho3"] * dP_F) * (1 + 0.04 * DM_F["sc"]))   # hằng số ống mao
        b.update(Vh=r(Vh * 1e6, 3), kC=kC, nap=LUONG_NAP["2cua"][fl], nhom=NHOM_AT[fl], gwp=GWP[fl])
        # Theo loại tủ: dung tích xi lanh, hằng số ống mao, lượng nạp
        b["tu"] = {}
        for tu, dm in DM_TU.items():
            c = chu_trinh(fl, **{k: dm[k] for k in ("t0", "tk", "sh", "sc")})
            m_ = dm["Q0"] / 1e3 / c["q0"]
            Vh_ = m_ * c["v1"] / (c["lam"] * dm["n"] / 60)
            kC_ = m_ / (math.sqrt(2 * c["rho3"] * (c["Pk"] - c["P0"]) * 1e5) * (1 + 0.04 * dm["sc"]))
            b["tu"][tu] = dict(Vh=r(Vh_ * 1e6, 3), kC=kC_, nap=LUONG_NAP[tu][fl])
            print(f"   {tu}: Vh = {Vh_*1e6:.2f} cm³, kC = {kC_:.3e}, nạp {LUONG_NAP[tu][fl]} g")
        data["moi_chat"][fl] = b
        ss = {}
        for ten, c, dm in (("F", cF, DM_F), ("R", cR, DM_R)):
            m = c["lam"] * Vh * dm["n"] / 60 / c["v1"]
            ss[ten] = {k: r(v, 4) for k, v in c.items()} | dict(m=r(m * 3600, 4), Q0=r(m * c["q0"] * 1e3, 2),
                                                               N=r(m * c["l"] * 1e3, 2))
        ss["Vh"] = r(Vh * 1e6, 3)
        data["so_sanh"][fl] = ss
        print(f"   Vh = {Vh*1e6:.2f} cm³  ε={cF['eps']:.2f} t2={cF['t2']:.1f}  tải nặng: ε={cR['eps']:.2f} Q0={ss['R']['Q0']:.0f} W")
    data["dm"] = dict(F=DM_F, R=DM_R)
    with open("data.json", "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, separators=(",", ":"))
    print("data.json:", os.path.getsize("data.json") // 1024, "KB")


if __name__ == "__main__":
    main()
