"""Đóng gói kết quả mô phỏng chiller hấp thụ thành trang HTML hoạt cảnh."""
from __future__ import annotations

import json
from dataclasses import asdict
from pathlib import Path

from . import tinh_chat as tc
from .mo_hinh import TB, Q_DM, C_LANH, TE_TK, TC_TK
from .mo_phong import BAO_DONG
from .su_co import SU_CO

_TEMPLATE = (Path(__file__).parent / "so_do_template.html").read_text(encoding="utf-8")


def _dinh_muc():
    mr = Q_DM / (tc.h_hoi(TE_TK) - tc.h_long(TC_TK))
    return mr, 0.53 * mr


def tao_html(kq: dict, an: bool = False, nen: str = "trang", bat_dau: float = 0.0) -> str:
    cd = kq["cai_dat"]
    mr, mv1 = _dinh_muc()
    su_kien = [e for e in kq["su_kien"] if not (an and e[3] == "an")]
    thang_p = [(str(p).replace(".", ","), round(tc.t_bh(p), 2)) for p in (0.3, 0.5, 1, 2, 5, 10, 20, 50, 100)]
    du = dict(
        g=kq["ghi"], ev=su_kien, kc=kq["kc_ghi"], cd=asdict(cd), su_co=cd.su_co, ten_su_co=SU_CO[cd.su_co].ten,
        t_su_co=cd.t_su_co, an=an, nen=nen, bao_dong=[t for _, t in BAO_DONG], bat_dau=bat_dau,
        Q_htg=TB.Q_htg, Q_dm=Q_DM, m_dd=TB.m_dd, mr_dm=mr, mv1_dm=mv1, chw_m3h=C_LANH / 4.186 * 3.6,
        thang_p=thang_p, ket_tinh=tc.duong_ket_tinh(), kt_X=tc._KT_X.tolist(), kt_T=tc._KT_T.tolist(),
    )
    return _TEMPLATE.replace("__DATA__", json.dumps(du, ensure_ascii=False, separators=(",", ":"), default=float))
