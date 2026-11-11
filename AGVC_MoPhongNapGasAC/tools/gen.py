"""Tính trước bảng tính chất môi chất (CoolProp) cho trang mô phỏng hút chân không – nạp gas máy điều hòa mono
(máy nén rôto tốc độ cố định, tiết lưu ống mao, van 2 ngả – van 3 ngả có cửa nạp).

Kết quả: data.json – trang mô phỏng nội suy từ các bảng này (chạy trong trình duyệt, không cần Python khi dùng).

    pip install CoolProp numpy
    python gen.py
"""
import json
import math
import os

import numpy as np
from CoolProp.CoolProp import PropsSI

os.chdir(os.path.dirname(os.path.abspath(__file__)))

MOI_CHAT = ["R32", "R410A", "R22"]
CONG_SUAT = [9000, 12000, 18000, 24000]                     # BTU/h
BTU_KW = 0.000293071
# Lượng nạp sẵn trong dàn nóng (g) cho chiều dài ống chuẩn 5 m – tham khảo, theo nhãn máy
LUONG_NAP = {"R32": {9000: 450, 12000: 580, 18000: 850, 24000: 1100},
             "R410A": {9000: 700, 12000: 900, 18000: 1250, 24000: 1600},
             "R22": {9000: 650, 12000: 850, 18000: 1150, 24000: 1500}}
# Gas bổ sung cho mỗi mét ống vượt chiều dài chuẩn (g/m)
BO_SUNG = {"R32": {9000: 15, 12000: 15, 18000: 20, 24000: 20},
           "R410A": {9000: 20, 12000: 20, 18000: 25, 24000: 25},
           "R22": {9000: 20, 12000: 20, 18000: 30, 24000: 30}}
NHOM_AT = {"R32": "A2L (cháy yếu)", "R410A": "A1 (không cháy)", "R22": "A1 (không cháy)"}
GWP = {"R32": 675, "R410A": 2088, "R22": 1810}
ODP = {"R32": 0, "R410A": 0, "R22": 0.055}
MOL = {"R32": 0.05202, "R410A": 0.07258, "R22": 0.08647}

# Lưới bảng
T_SAT = np.arange(-50.0, 68.01, 1.0)                       # °C (R410A: tới hạn 71,3 °C)
T0_G = np.arange(-50.0, 16.01, 2.0)                        # °C, nhiệt độ bay hơi
SH_G = np.array([0, 2, 4, 6, 8, 10, 13, 16, 20, 25, 30, 35, 40, 45, 50, 55, 60], float)
TK_G = np.arange(15.0, 67.51, 2.5)                         # °C, nhiệt độ ngưng tụ
DH_G = np.arange(0.0, 120.01, 5.0)                         # kJ/kg, h - h" ở Pk

# Thông số mô hình dùng chung với trang (giữ thống nhất với template.html)
ETA_I = 0.70          # hiệu suất chỉ thị máy nén rôto
LAM0, LAM_K = 0.95, 0.03    # λ = LAM0 - LAM_K·(π - 1)
EPS_HX = 0.0          # điều hòa: không hồi nhiệt lỏng – hơi
F_VO = 0.12           # tỉ lệ công nén tỏa ra qua vỏ máy nén
DM = dict(t0=8.0, tk=47.0, sh=6.0, sc=5.0, n=2880)          # điểm định mức: phòng 27 °C, ngoài trời 35 °C


def r(x, n=4):
    return float(round(x, n))


def bang_mot(fl):
    sat = dict(T=[], P=[], hl=[], hv=[], rl=[], vv=[], cpv=[])
    for t in T_SAT:
        T = t + 273.15
        sat["T"].append(r(t, 2))
        sat["P"].append(r(PropsSI("P", "T", T, "Q", 0, fl) / 1e5, 5))
        sat["hl"].append(r(PropsSI("H", "T", T, "Q", 0, fl) / 1e3, 3))
        sat["hv"].append(r(PropsSI("H", "T", T, "Q", 1, fl) / 1e3, 3))
        sat["rl"].append(r(PropsSI("D", "T", T, "Q", 0, fl), 3))
        sat["vv"].append(r(1 / PropsSI("D", "T", T, "Q", 1, fl), 6))
        sat["cpv"].append(r(PropsSI("C", "T", T, "Q", 1, fl) / 1e3, 4))
    H1, V1, H2S = [], [], []
    for t0 in T0_G:
        P0 = PropsSI("P", "T", t0 + 273.15, "Q", 1, fl)
        rh, rv, r2 = [], [], []
        for sh in SH_G:
            if sh == 0:
                h = PropsSI("H", "P", P0, "Q", 1, fl); s = PropsSI("S", "P", P0, "Q", 1, fl)
                v = 1 / PropsSI("D", "P", P0, "Q", 1, fl)
            else:
                T1 = t0 + sh + 273.15
                h = PropsSI("H", "P", P0, "T", T1, fl); s = PropsSI("S", "P", P0, "T", T1, fl)
                v = 1 / PropsSI("D", "P", P0, "T", T1, fl)
            rh.append(r(h / 1e3, 3)); rv.append(r(v, 6))
            row = []
            for tk in TK_G:
                Pk = PropsSI("P", "T", tk + 273.15, "Q", 0, fl)
                row.append(r(PropsSI("H", "P", Pk, "S", s, fl) / 1e3, 3))
            r2.append(row)
        H1.append(rh); V1.append(rv); H2S.append(r2)
    T2 = []
    for tk in TK_G:
        Pk = PropsSI("P", "T", tk + 273.15, "Q", 0, fl)
        hv = PropsSI("H", "P", Pk, "Q", 1, fl)
        T2.append([r(PropsSI("T", "P", Pk, "H", hv + dh * 1e3, fl) - 273.15, 3) for dh in DH_G])
    return dict(sat=sat, H1=H1, V1=V1, H2S=H2S, T2=T2)


def chu_trinh(fl, t0, tk, sh, sc):
    P0 = PropsSI("P", "T", t0 + 273.15, "Q", 1, fl); Pk = PropsSI("P", "T", tk + 273.15, "Q", 0, fl)
    t1 = t0 + sh
    h1 = PropsSI("H", "P", P0, "T", t1 + 273.15, fl)
    t3 = tk - sc
    h3 = PropsSI("H", "T", t3 + 273.15, "Q", 0, fl)
    s1 = PropsSI("S", "P", P0, "T", t1 + 273.15, fl)
    v1 = 1 / PropsSI("D", "P", P0, "T", t1 + 273.15, fl)
    h2s = PropsSI("H", "P", Pk, "S", s1, fl)
    l = (h2s - h1) / ETA_I
    h2 = h1 + (1 - F_VO) * l
    q0 = (h1 - h3) / 1e3
    pi = Pk / P0
    lam = LAM0 - LAM_K * (pi - 1)
    rho3 = PropsSI("D", "T", t3 + 273.15, "Q", 0, fl)
    return dict(P0=P0 / 1e5, Pk=Pk / 1e5, q0=q0, l=l / 1e3, qk=(h2 - h3) / 1e3, v1=v1, lam=lam, rho3=rho3)


def main():
    data = dict(moi_chat={}, luoi=dict(T_SAT=T_SAT.tolist(), T0=T0_G.tolist(), SH=SH_G.tolist(),
                                      TK=TK_G.tolist(), DH=DH_G.tolist()),
                hang=dict(ETA_I=ETA_I, LAM0=LAM0, LAM_K=LAM_K, EPS_HX=EPS_HX, F_VO=F_VO), dm=DM)
    for fl in MOI_CHAT:
        print("…", fl)
        b = bang_mot(fl)
        c = chu_trinh(fl, DM["t0"], DM["tk"], DM["sh"], DM["sc"])
        b["may"] = {}
        for btu in CONG_SUAT:
            Q0 = btu * BTU_KW                                         # kW
            m = Q0 / c["q0"]                                          # kg/s
            Vh = m * c["v1"] / (c["lam"] * DM["n"] / 60)              # m³/vòng
            kC = m / (math.sqrt(2 * c["rho3"] * (c["Pk"] - c["P0"]) * 1e5) * (1 + 0.04 * DM["sc"]))
            N = m * c["l"]
            b["may"][str(btu)] = dict(Vh=r(Vh * 1e6, 3), kC=kC, nap=LUONG_NAP[fl][btu], bs=BO_SUNG[fl][btu],
                                      Q0=r(Q0 * 1000, 1), N=r(N * 1000, 1), Qk=r(m * c["qk"] * 1000, 1))
            print(f"   {btu}: Vh = {Vh*1e6:.2f} cm³, kC = {kC:.3e}, N = {N*1000:.0f} W, nạp {LUONG_NAP[fl][btu]} g")
        b.update(nhom=NHOM_AT[fl], gwp=GWP[fl], odp=ODP[fl], mol=MOL[fl], Tc=r(PropsSI("Tcrit", fl) - 273.15, 2))
        data["moi_chat"][fl] = b
    with open("data.json", "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, separators=(",", ":"))
    print("data.json:", os.path.getsize("data.json") // 1024, "KB")


if __name__ == "__main__":
    main()
