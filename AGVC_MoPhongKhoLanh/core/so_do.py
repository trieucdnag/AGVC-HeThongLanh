"""Đóng gói kết quả mô phỏng thành trang HTML hoạt cảnh (phát lại theo thời gian)."""
from __future__ import annotations

import json
from dataclasses import asdict
from pathlib import Path

from .mo_hinh import HP_NGAT, TD_NGAT, KHO, SO_MAY_CHAY_MAX
from .mo_phong import (BAO_DONG, T_DUNG_MIN, T_CHAY_MIN, T_TRE_TANG, T_TRE_GIAM, T_TRE_CAP,
                       TC_QUAT2_BAT, TC_QUAT2_TAT)
from .su_co import SU_CO
from .tinh_chat import vom_bao_hoa

# Sơ đồ hệ thống lạnh, mạch động lực, mạch điều khiển, tủ điện điều khiển trong cùng một trang
_TEMPLATE = (Path(__file__).parent / "so_do_template.html").read_text(encoding="utf-8")

# Thông số điện của tủ điều khiển (máy mẫu cho giảng dạy)
DIEN = dict(
    U=380.0,                      # V, điện áp dây
    cos_mn=0.85,                  # hệ số công suất động cơ máy nén
    p_qn=0.25,                    # kW, mỗi quạt dàn ngưng (1 pha 220 V)
    p_qd_m=KHO["mat"].q_quat,     # kW, quạt dàn lạnh kho mát
    p_qd_d=KHO["dong"].q_quat,    # kW, quạt dàn lạnh kho đông
    p_xd_m=KHO["mat"].p_dien_tro, # kW, điện trở xả đá kho mát (3 pha)
    p_xd_d=KHO["dong"].p_dien_tro,
    p_rh=0.1,                     # kW, điện trở sưởi các-te mỗi máy nén
    i_van=0.05,                   # A, cuộn dây van điện từ 220 V 10 W
    tc_q2_bat=TC_QUAT2_BAT, tc_q2_tat=TC_QUAT2_TAT,
    t_chay_min=T_CHAY_MIN, t_tre_tang=T_TRE_TANG, t_tre_giam=T_TRE_GIAM, t_tre_cap=T_TRE_CAP,
    so_may_max=SO_MAY_CHAY_MAX,
)


def tao_html(kq: dict, an: bool = False, nen: str = "trang", don_vi: str = "bar", bat_dau: float = 0.0) -> str:
    """kq: kết quả mo_phong(); an=True: chế độ kiểm tra, ẩn tên và thời điểm sự cố."""
    cd = kq["cai_dat"]
    h, P = vom_bao_hoa()
    su_kien = [e for e in kq["su_kien"] if not (an and e[3] == "an")]
    du = dict(
        g=kq["ghi"], ev=su_kien, kc=kq["kc_ghi"], vom=dict(h=h, P=P),
        cd=asdict(cd), cd_m=dict(dat=cd.mat_dat, vs=cd.mat_vs), cd_d=dict(dat=cd.dong_dat, vs=cd.dong_vs),
        su_co=cd.su_co, ten_su_co=SU_CO[cd.su_co].ten, muc=cd.muc, t_su_co=cd.t_su_co,
        an=an, nen=nen, don_vi=don_vi, bao_dong=[t for _, t in BAO_DONG],
        hp_ngat=HP_NGAT, td_ngat=TD_NGAT, t_dung_min=T_DUNG_MIN, bat_dau=bat_dau, dien=DIEN,
    )
    return _TEMPLATE.replace("__DATA__", json.dumps(du, ensure_ascii=False, separators=(",", ":")))
