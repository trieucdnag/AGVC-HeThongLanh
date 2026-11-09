"""Lập bảng trạng thái xác lập của mô hình kho lạnh 2 buồng cho mô phỏng theo thời gian trong trình duyệt.

Dùng chính mô hình tính của app AGVC_DieuKhienSuCoKhoLanh (core/mo_hinh.py, CoolProp R404A) nên số liệu khớp với
app đó. Bảng theo tổ hợp van điện từ (SV1, SV2, SV3) × quạt dàn ngưng × nhiệt độ phòng × nhiệt độ không khí buồng
đông × buồng mát; trình duyệt nội suy đa tuyến tính theo thời gian, thêm quán tính áp suất – nhiệt độ, buồng lạnh,
thermostat, xả đá. Kết quả ghi vào data.json, build.py nhúng vào trang mo_hinh_kho_lanh.html.
    python tools/gen.py
"""
from __future__ import annotations

import itertools
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "AGVC_DieuKhienSuCoKhoLanh"))

from core import tinh_chat as tc  # noqa: E402
from core.gia_lap import _t_long_tu_h  # noqa: E402
from core.mo_hinh import M_NAP, TON_THAT_VO, VaoDan, bar_du, giai_he, ngap_can_cho_kvr  # noqa: E402
from core.mo_phong import UA_GAS_NONG  # noqa: E402

TRUC = {"tmt": [10, 15, 20, 25, 30, 35, 40],
        "td": [-26, -20, -14, -8, 0, 10, 20, 30, 40],
        "tm": [-4, 0, 4, 8, 14, 20, 30, 40]}
TE_KVP, TE_KVC, TE_KVL, TC_KVR = -8.0, -32.0, -12.0, 30.0
TRUONG = ["P1", "P2", "P3", "P4", "P5", "Tc", "Te_m", "Te_d", "T2", "T_hut", "TT11", "TT3", "TT4", "TT5", "TT6", "TT7",
          "TT8", "SH_m", "SH_d", "mo_m", "mo_d", "W", "Q_m", "Q_d", "Q_hg", "m", "m_ng", "m_bp", "m_inj", "m_m", "m_d",
          "m_hg", "kvr", "muc_bc", "h1", "h2", "hin", "hd_txv", "hm_txv", "hd5", "hm5", "hd6", "hm6", "h_dan"]


def xac_lap(sv1: bool, sv2: bool, sv3: bool, qn: bool, T_mt: float, T_d: float, T_m: float) -> list:
    vao = {"mat": VaoDan(T_kk=T_m, quat=True, da=0.0, mo_van_dt=sv2, ro_van_dt=0.0, M_du=0.0, sh_tinh=5.0,
                         lech_bau=0.0, hx=True),
           "dong": VaoDan(T_kk=T_d, quat=not sv3, da=0.0, mo_van_dt=sv1 and not sv3, ro_van_dt=0.0, M_du=0.0,
                          sh_tinh=5.0, lech_bau=0.0, hx=True)}
    Tc, ngap, Q_hg, kq = T_mt + 10.0, 0.0, 0.0, None
    for _ in range(200):
        kq = giai_he(Tc, T_mt, qn, 0.0, vao, M_NAP, 0.0, TE_KVP, False, TE_KVC, False, TE_KVL, 0.0, ngap, True, sv3)
        Q_hg = min(0.85 * (kq["W"] * (1 - TON_THAT_VO) + kq["dm"]["Q"]), UA_GAS_NONG * max(0.0, kq["Tc"])) \
            if sv3 else 0.0
        Q_ng = max(0.0, kq["Q_ngung"] - Q_hg)
        Tc_eq = T_mt + Q_ng / max(kq["eC_ngung"], 1e-3)
        ng = ngap_can_cho_kvr(Q_ng, T_mt, TC_KVR, qn, 0.0)
        ngap += (ng - ngap) * 0.3
        if ng > 0.01:
            Tc_eq = max(Tc_eq, TC_KVR)
        Tc_moi = min(Tc + (Tc_eq - Tc) * 0.35, 80.0)
        if abs(Tc_moi - Tc) < 0.005 and abs(ng - ngap) < 1e-3:
            Tc = Tc_moi
            break
        Tc = Tc_moi
    dm, dd = kq["dm"], kq["dd"]
    m_hg = Q_hg / max(kq["h2"] - tc.h_l(0.0), 50.0) if sv3 else 0.0
    m_ng = max(0.0, kq["m"] - kq["m_bp"] - m_hg)

    def nhanh(d, Te):
        if d["m"] <= 1e-6 or d["x"] < 0.999:
            return None, None, None
        return Te + d["SH"], tc.t_tu_h_hut(Te, d["h"]), _t_long_tu_h(d["h_txv"], kq["Tc"])
    tt3, tt5, tt7 = nhanh(dd, kq["Te_dong"]) if not sv3 else (None, None, None)
    tt4, tt6, tt8 = nhanh(dm, kq["Te_mat"])
    h = 3600
    v = dict(P1=bar_du(kq["Pc"]), P2=bar_du(tc.p_sat(kq["Te_hut"])), P3=bar_du(tc.p_sat(kq["Te_mn"])),
             P4=bar_du(tc.p_sat(kq["Te_mat"])), P5=bar_du(tc.p_sat(kq["Te_dong"])),
             Tc=kq["Tc"], Te_m=kq["Te_mat"], Te_d=kq["Te_dong"], T2=kq["T2"], T_hut=kq["T_hut"], TT11=kq["T_long"],
             TT3=tt3, TT4=tt4, TT5=tt5, TT6=tt6, TT7=tt7, TT8=tt8, SH_m=dm["SH"], SH_d=dd["SH"], mo_m=dm["mo"],
             mo_d=dd["mo"], h1=kq["h1"], h2=kq["h2"], hin=kq["hin"],
             hd_txv=dd["h_txv"] if (dd["m"] > 1e-6 and not sv3) else None, hm_txv=dm["h_txv"] if dm["m"] > 1e-6 else None,
             hd5=dd["h_ra"] if (dd["m"] > 1e-6 and not sv3) else None, hm5=dm["h_ra"] if dm["m"] > 1e-6 else None,
             hd6=dd["h"] if (dd["m"] > 1e-6 and not sv3) else None, hm6=dm["h"] if dm["m"] > 1e-6 else None,
             h_dan=kq["h_dan"] if (dm["m"] + (0 if sv3 else dd["m"])) > 1e-6 else None, W=kq["W"], Q_m=dm["Q"], Q_d=dd["Q"] if not sv3 else 0.0, Q_hg=Q_hg, m=kq["m"] * h,
             m_ng=m_ng * h, m_bp=kq["m_bp"] * h, m_inj=kq["m_inj"] * h, m_m=dm["m"] * h,
             m_d=(dd["m"] if not sv3 else 0.0) * h, m_hg=m_hg * h, kvr=100 * (1 - ngap), muc_bc=kq["muc_bc"])
    return [None if v[k] is None else round(v[k], 3) for k in TRUONG]


TO_HOP = {  # (sv1, sv2, sv3): các trục nội suy có ảnh hưởng
    (1, 1, 0): ["tmt", "td", "tm"], (1, 0, 0): ["tmt", "td"], (0, 1, 0): ["tmt", "tm"], (0, 0, 0): ["tmt"],
    (0, 1, 1): ["tmt", "tm"], (0, 0, 1): ["tmt"]}


def main():
    out = {"truc": TRUC, "truong": TRUONG, "to_hop": {}}
    n = 0
    for (sv1, sv2, sv3), dims in TO_HOP.items():
        for qn in (1, 0):
            rows = []
            for vals in itertools.product(*[TRUC[d] for d in dims]):
                a = dict(zip(dims, vals))
                rows.append(xac_lap(bool(sv1), bool(sv2), bool(sv3), bool(qn), a["tmt"], a.get("td", -18.0),
                                    a.get("tm", 2.0)))
                n += 1
            out["to_hop"][f"{sv1}{sv2}{sv3}{qn}"] = {"dims": dims, "v": rows}
            print(f"{sv1}{sv2}{sv3}{qn}", len(rows), flush=True)
    out["psat"] = {"t0": -60, "p": [round(tc.p_sat(t) / 1e5, 4) for t in range(-60, 71)]}
    # vòm bão hòa R404A cho đồ thị lgP-h: [p bar tuyệt đối, h' kJ/kg, h" kJ/kg]
    out["vom"] = [[round(tc.p_sat(t) / 1e5, 4), round(tc.h_l(t), 2), round(tc.h_v(t), 2)] for t in range(-50, 71, 2)]
    (HERE / "data.json").write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(n, "trạng thái,", (HERE / "data.json").stat().st_size // 1024, "KB")


if __name__ == "__main__":
    main()
