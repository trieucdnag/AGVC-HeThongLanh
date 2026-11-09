"""Tính trước trạng thái xác lập của mô hình kho lạnh 2 buồng cho mọi tổ hợp van – quạt – nhiệt độ phòng.

Dùng chính mô hình tính của app AGVC_DieuKhienSuCoKhoLanh (core/mo_hinh.py, CoolProp R404A) nên số liệu
trên bản vẽ khớp với app đó. Kết quả ghi vào data.json, build.py nhúng vào trang mo_hinh_kho_lanh.html.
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
from core.mo_hinh import (M_NAP, TON_THAT_VO, HP_NGAT, VaoDan, bar_du, giai_he,  # noqa: E402
                          ngap_can_cho_kvr)
from core.mo_phong import UA_GAS_NONG  # noqa: E402

T_MT = [10, 15, 20, 25, 30, 35, 40]
TE_KVP, TE_KVC, TE_KVL, TC_KVR = -8.0, -32.0, -12.0, 30.0
CAI_DAT = dict(mat=2.0, dong=-18.0, am=25.0)


def xac_lap(sv1: bool, sv2: bool, sv3: bool, keo: bool, T_mt: float, qn: bool) -> dict:
    """Trạng thái xác lập khi máy nén chạy."""
    T_m = CAI_DAT["am"] if keo else CAI_DAT["mat"]
    T_d = CAI_DAT["am"] if keo else CAI_DAT["dong"]
    vao = {"mat": VaoDan(T_kk=T_m, quat=True, da=0.0, mo_van_dt=sv2, ro_van_dt=0.0, M_du=0.0, sh_tinh=5.0,
                         lech_bau=0.0, hx=True),
           "dong": VaoDan(T_kk=T_d, quat=not sv3, da=0.0, mo_van_dt=sv1 and not sv3, ro_van_dt=0.0, M_du=0.0,
                          sh_tinh=5.0, lech_bau=0.0, hx=True)}
    Tc, ngap, Q_hg, kq = T_mt + 10.0, 0.0, 0.0, None
    for _ in range(160):
        kq = giai_he(Tc, T_mt, qn, 0.0, vao, M_NAP, 0.0, TE_KVP, False, TE_KVC, False, TE_KVL, 0.0, ngap, True, sv3)
        Q_hg = min(0.85 * (kq["W"] * (1 - TON_THAT_VO) + kq["dm"]["Q"]), UA_GAS_NONG * max(0.0, kq["Tc"])) \
            if sv3 else 0.0
        Q_ng = max(0.0, kq["Q_ngung"] - Q_hg)
        Tc_eq = T_mt + Q_ng / max(kq["eC_ngung"], 1e-3)
        ng = ngap_can_cho_kvr(Q_ng, T_mt, TC_KVR, qn, 0.0)
        ngap += (ng - ngap) * 0.3
        if ng > 0.01:
            Tc_eq = max(Tc_eq, TC_KVR)
        Tc_moi = Tc + (Tc_eq - Tc) * 0.35
        if abs(Tc_moi - Tc) < 0.005 and abs(ng - ngap) < 1e-3:
            Tc = Tc_moi
            break
        Tc = Tc_moi
    dm, dd = kq["dm"], kq["dd"]
    h2 = kq["h2"]
    m_hg = Q_hg / max(h2 - tc.h_l(0.0), 50.0) if sv3 else 0.0      # gas nóng ngưng trong dàn đông (≈ 0 °C)
    m_ng = max(0.0, kq["m"] - kq["m_bp"] - m_hg)
    kvd = ngap > 0.01                                                 # KVR tiết lưu → KVD cấp gas nóng vào bình
    m_kvd = 0.12 * m_ng if kvd else 0.0
    h = lambda v: round(v * 3600, 2)  # noqa: E731
    r = dict(
        P1=bar_du(kq["Pc"]), P2=bar_du(tc.p_sat(kq["Te_hut"])), P3=bar_du(tc.p_sat(kq["Te_mn"])),
        P4=bar_du(tc.p_sat(kq["Te_mat"])), P5=bar_du(tc.p_sat(kq["Te_dong"])) if not sv3 else bar_du(tc.p_sat(
            min(kq["Tc"] - 8, 2.0))),
        Tc=kq["Tc"], Te_mat=kq["Te_mat"], Te_dong=kq["Te_dong"], Te_mn=kq["Te_mn"],
        T2=kq["T2"], T_hut=kq["T_hut"], T_long=kq["T_long"], SH_m=dm["SH"], SH_d=dd["SH"],
        W=kq["W"], I=2.2 * (0.55 + 0.45 * kq["W"] / 0.95), Q_m=dm["Q"], Q_d=dd["Q"], Q_hg=Q_hg, Q_ng=kq["Q_ngung"] - Q_hg,
        m=h(kq["m"]), m_ng=h(m_ng), m_bp=h(kq["m_bp"]), m_inj=h(kq["m_inj"]), m_m=h(dm["m"]), m_d=h(dd["m"]),
        m_hg=h(m_hg), m_kvd=h(m_kvd), kvr=round(100 * (1 - ngap), 0), kvd=kvd, muc_bc=kq["muc_bc"],
        kvl=kq["Te_hut"] > TE_KVL + 0.2, kvp=sv2 and kq["Te_mat"] > kq["Te_hut"] + 0.6,
        kvc=round(100 * kq["m_bp"] / (54 / 3600), 0), mo_m=dm["mo"], mo_d=dd["mo"],
        T_kk_m=T_m, T_kk_d=T_d,
    )
    r["hp"] = r["P1"] > HP_NGAT
    return {k: (round(v, 2) if isinstance(v, float) else v) for k, v in r.items()}


def dung(T_mt: float, keo: bool) -> dict:
    """Máy nén dừng: áp suất cân bằng dần, không có dòng môi chất."""
    T_m = CAI_DAT["am"] if keo else CAI_DAT["mat"]
    T_d = CAI_DAT["am"] if keo else CAI_DAT["dong"]
    p_th = bar_du(tc.p_sat(min(T_m, T_d) + 2))
    return dict(P1=round(bar_du(tc.p_sat(T_mt)), 2), P2=round(p_th, 2), P3=round(p_th, 2),
                P4=round(bar_du(tc.p_sat(T_m - 1)), 2), P5=round(p_th, 2), W=0.0, I=0.0, T_kk_m=T_m, T_kk_d=T_d,
                m=0, m_ng=0, m_bp=0, m_inj=0, m_m=0, m_d=0, m_hg=0, m_kvd=0, kvc=0, kvr=100, kvd=False, kvl=False,
                kvp=False, hp=False, Tc=T_mt, T2=T_mt, muc_bc=60.0)


def main():
    data = {}
    for sv1, sv2, sv3, keo, T_mt, qn in itertools.product((0, 1), (0, 1), (0, 1), (0, 1), T_MT, (1, 0)):
        if sv3 and (sv1 or keo):
            continue
        k = f"{sv1}{sv2}{sv3}{keo}{qn}_{T_mt}"
        data[k] = xac_lap(bool(sv1), bool(sv2), bool(sv3), bool(keo), T_mt, bool(qn))
        print(k, {x: data[k][x] for x in ("P1", "P2", "P3", "P4", "P5", "m", "m_bp", "m_inj", "m_m", "m_d",
                                          "m_hg", "kvr", "T2")}, flush=True)
    for keo, T_mt in itertools.product((0, 1), T_MT):
        data[f"dung{keo}_{T_mt}"] = dung(T_mt, bool(keo))
    (HERE / "data.json").write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(len(data), "trạng thái")


if __name__ == "__main__":
    main()
