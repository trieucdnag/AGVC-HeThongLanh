"""Đóng gói kết quả mô phỏng thành trang HTML hoạt cảnh (phát lại theo thời gian)."""
from __future__ import annotations

import json
from dataclasses import asdict
from pathlib import Path

from .mo_hinh import HP_NGAT, HP_DAT_LAI, TD_NGAT, M_KVC_MAX, bar_du
from .mo_phong import BAO_DONG, T_DUNG_MIN
from .su_co import SU_CO
from . import tinh_chat as tc

_TEMPLATE = (Path(__file__).parent / "so_do_template.html").read_text(encoding="utf-8")


def tao_html(kq: dict, an: bool = False, nen: str = "trang", don_vi: str = "bar", bat_dau: float = 0.0,
             nguon: str | None = None, t0: float | None = None) -> str:
    """kq: kết quả mo_phong(); an=True: chế độ kiểm tra, ẩn tên và thời điểm sự cố."""
    cd = kq["cai_dat"]
    h, P = tc.vom_bao_hoa()
    su_kien = [e for e in kq["su_kien"] if not (an and e[3] == "an")]
    dat = dict(kvp=bar_du(tc.p_sat(cd.te_kvp)), kvc=bar_du(tc.p_sat(cd.te_kvc)), kvl=bar_du(tc.p_sat(cd.te_kvl)),
               kvr=bar_du(tc.p_sat(cd.tc_kvr)), kvd=bar_du(tc.p_sat(cd.tc_kvr - 4)),
               lp_ngat=bar_du(tc.p_sat(cd.te_ngat)), lp_dong=bar_du(tc.p_sat(cd.te_dong)))
    du = dict(
        g=kq["ghi"], ev=su_kien, kc=kq["kc_ghi"], vom=dict(h=h, P=P),
        cd=asdict(cd), cd_m=dict(dat=cd.mat_dat, vs=cd.mat_vs), cd_d=dict(dat=cd.dong_dat, vs=cd.dong_vs),
        su_co=cd.su_co, ten_su_co=SU_CO[cd.su_co].ten, muc=cd.muc, t_su_co=cd.t_su_co,
        an=an, nen=nen, don_vi=don_vi, bao_dong=[t for _, t in BAO_DONG], dat=dat,
        hp_ngat=HP_NGAT, hp_dat_lai=HP_DAT_LAI, td_ngat=TD_NGAT, t_dung_min=T_DUNG_MIN, bat_dau=bat_dau,
        m_kvc=M_KVC_MAX, nguon=nguon, t0=t0,
    )
    return _TEMPLATE.replace("__DATA__", json.dumps(du, ensure_ascii=False, separators=(",", ":")))
