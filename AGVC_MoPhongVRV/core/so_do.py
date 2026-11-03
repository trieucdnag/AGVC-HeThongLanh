"""Đóng gói kết quả mô phỏng VRV bơm nhiệt thành trang HTML hoạt cảnh (phát lại theo thời gian)."""
from __future__ import annotations

import json
from dataclasses import asdict
from pathlib import Path

from .mo_phong import BAO_DONG, TT_DAN, MUA
from .su_co import SU_CO
from .thiet_bi import PHONG, DAN_NONG, NHANH
from .tinh_chat import vom_bao_hoa

_TEMPLATE = (Path(__file__).parent / "so_do_template.html").read_text(encoding="utf-8")


def _cd_json(cd) -> dict:
    """Cài đặt dạng JSON được (lệnh trung tâm có frozenset)."""
    d = asdict(cd)
    d["lenh"] = [[l[0], l[1], list(l[2]), sorted(l[3]) if isinstance(l[3], frozenset) else l[3]] for l in cd.lenh]
    return d


def tao_html(kq: dict, an: bool = False, nen: str = "trang", don_vi: str = "MPa", bat_dau: float = 0.0,
             chon: int = 0) -> str:
    """kq: kết quả mo_phong(); an=True: chế độ kiểm tra, ẩn tên và thời điểm sự cố; chon: dàn lạnh xem chi tiết."""
    cd = kq["cai_dat"]
    h, P = vom_bao_hoa()
    cai = kq.get("cai_phong", {})
    su_kien = [e for e in kq["su_kien"] if not (an and e[3] == "an")]
    phong = []
    for p in PHONG:
        c = cai.get(p.so, {})
        phong.append(dict(so=p.so, ten=p.ten, tang=p.tang, kieu=p.kieu, kieu_ten=p.kieu_dan.ten, hinh=p.kieu_dan.hinh,
                          thoi=p.kieu_dan.thoi, chi_so=p.chi_so, q_lanh=p.q_lanh, q_suoi=p.q_suoi, nhanh=p.nhanh,
                          huong=p.huong, t_dat=c.get("t_dat", p.t_dat), che_do=c.get("che_do", p.che_do),
                          lich=list(c.get("lich", p.lich)), bat=c.get("bat", True), gio_tuoi=p.kieu_dan.gio_tuoi))
    sc = SU_CO[cd.su_co]
    du = dict(
        g=kq["ghi"], ev=su_kien, kc=kq["kc_ghi"], vom=dict(h=h, P=P), cd=_cd_json(cd),
        phong=phong, nhanh={k: list(v) for k, v in NHANH.items()}, dn=dict(ten=DAN_NONG.ten, hp=DAN_NONG.hp),
        tt=TT_DAN, mua=MUA[cd.mua][0], che_do_he={"auto": "tự động theo nhu cầu", "chu": f"theo dàn chủ {cd.dan_chu}",
                                                   "lanh": "công tắc – LẠNH", "suoi": "công tắc – SƯỞI"}[cd.che_do_he],
        su_co=cd.su_co, ten_su_co=sc.ten, dan_sc=cd.dan_sc if sc.dan else 0, t_su_co=cd.t_su_co,
        an=an, nen=nen, don_vi=don_vi, bao_dong=[t for _, t in BAO_DONG], bat_dau=bat_dau, chon=chon,
    )
    return _TEMPLATE.replace("__DATA__", json.dumps(du, ensure_ascii=False, separators=(",", ":")))
