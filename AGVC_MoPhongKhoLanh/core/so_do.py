"""Đóng gói kết quả mô phỏng thành trang HTML hoạt cảnh (phát lại theo thời gian)."""
from __future__ import annotations

import json
from dataclasses import asdict
from pathlib import Path

from .mo_hinh import HP_NGAT, TD_NGAT
from .mo_phong import BAO_DONG, T_DUNG_MIN
from .su_co import ten_su_co
from .tinh_chat import vom_bao_hoa

_TEMPLATE = (Path(__file__).parent / "so_do_template.html").read_text(encoding="utf-8")


def tao_html(kq: dict, an: bool = False, nen: str = "den", don_vi: str = "bar", bat_dau: float = 0.0) -> str:
    """kq: kết quả mo_phong(); an=True: chế độ kiểm tra, ẩn tên và thời điểm sự cố."""
    cd = kq["cai_dat"]
    h, P = vom_bao_hoa()
    su_kien = [e for e in kq["su_kien"] if not (an and e[3] == "an")]
    du = dict(
        g=kq["ghi"], ev=su_kien, kc=kq["kc_ghi"], vom=dict(h=h, P=P),
        cd=asdict(cd), cd_m=dict(dat=cd.mat_dat, vs=cd.mat_vs), cd_d=dict(dat=cd.dong_dat, vs=cd.dong_vs),
        van=cd.van, su_co=cd.su_co, ten_su_co=ten_su_co(cd.su_co, cd.van), muc=cd.muc, t_su_co=cd.t_su_co,
        an=an, nen=nen, don_vi=don_vi, bao_dong=[t for _, t in BAO_DONG],
        hp_ngat=HP_NGAT, td_ngat=TD_NGAT, t_dung_min=T_DUNG_MIN, bat_dau=bat_dau,
    )
    return _TEMPLATE.replace("__DATA__", json.dumps(du, ensure_ascii=False, separators=(",", ":")))
