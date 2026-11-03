"""Bộ điều khiển trung tâm – giao diện kiểu Daikin Cloud Service (component hai chiều st.components.v2).

Python dựng dữ liệu trạng thái tại «giờ hệ thống» (đồng hồ bộ điều khiển); giao diện JavaScript gửi lệnh về Python
(setTriggerValue «cmd»), Python ghi lệnh kèm thời điểm, chạy lại mô phỏng và cập nhật giao diện.
"""
from __future__ import annotations

import re
from pathlib import Path

import numpy as np

from .mo_phong import BAO_DONG, mo_ta_lenh, W_DINH_MUC
from .thiet_bi import PHONG
from .trung_tam import (LIEN_DONG, phan_bo_dien, lich_su_loi, chi_so_khung, cai_dat_tai)

_TPL = (Path(__file__).parent / "dcs_template.html").read_text(encoding="utf-8")
CSS = re.search(r"<style>(.*?)</style>", _TPL, re.S).group(1)
JS = re.search(r"<script>(.*?)</script>", _TPL, re.S).group(1)

LICH_MAC_DINH = [dict(id=1, ten="Tắt toàn bộ cuối giờ làm việc", bat=False, gio=19, phut=0, thu=[0, 1, 2, 3, 4, 5, 6],
                      onoff="tat", che_do="", t_dat=None, dt=[])]


def _hm(s: float) -> str:
    m = int(round(s / 60))
    n, r = divmod(m, 1440)
    return ("N2 " if n == 1 and r else "") + (f"{24 * n:02d}:00" if n and not r else f"{r // 60:02d}:{r % 60:02d}")


def chuyen_gt(loai: str, gt):
    """Giá trị lệnh từ JSON (giao diện) → kiểu dùng trong mô phỏng (bất biến, băm được)."""
    if loai == "khoa":
        return frozenset(gt or [])
    if loai == "gioi_han":
        return tuple(None if x is None else float(x) for x in (gt or [None] * 4))
    if loai == "setback":
        return tuple(float(x) for x in gt) if gt else None
    if loai in ("t_dat", "cs"):
        return float(gt)
    if loai == "khan":
        return bool(gt)
    if loai == "che_do":
        return str(gt)
    return None


def du_lieu(kq: dict, t_phut: int, tmax_phut: int, lenh_nguon: list, lich: list, ld_bat: dict, vao: list,
            cb_tt: dict, su_kien: list, don_gia: float, mua_ten: str, tac_gia: str, che_do_kt: bool) -> dict:
    G = kq["ghi"]
    kc = kq["kc_ghi"]
    cd = kq["cai_dat"]
    t_s = t_phut * 60
    i = chi_so_khung(G, t_s)
    d_now = G["dan"][i]
    lenh_tat_ca = [x[:4] for x in lenh_nguon]
    cdt = cai_dat_tai(lenh_tat_ca, t_s)
    bit_loc = 1 << [m for m, _ in BAO_DONG].index("LOC")
    loc_on = bool(G["bd"][i] & bit_loc)
    units = []
    for p, d in zip(PHONG, d_now):
        c = cdt["dan"][p.so]
        gh = list(c["gh"])
        units.append(dict(
            so=p.so, ten=p.ten, tang=p.tang, kieu=p.kieu, chi_so=p.chi_so, kieu_ten=p.kieu_dan.ten, hinh=p.kieu_dan.hinh,
            gio_tuoi=p.kieu_dan.gio_tuoi, dc=f"{p.tang}-{p.so:02d}",
            T=d[0], tt=d[1], Q=d[2] or 0.0, quat=d[3], ma=d[7] or "", mode=d[9],
            tdat=d[10] if len(d) > 10 and d[10] is not None else p.t_dat, khoa=d[11] if len(d) > 11 else 0,
            cdo=d[12] if len(d) > 12 else 0, bat=bool(d[13]) if len(d) > 13 else bool(d[9]), sb=bool(d[14]) if len(d) > 14 else False,
            gh=gh, gh_on=any(x is not None for x in gh), sbv=list(c["sb"]) if c["sb"] else None,
            loc=loc_on and cd.su_co == "loc_ban" and p.so == cd.dan_sc))
    # điểm quản lý
    diem = dict(loc=0, loi=0, lanh=0, suoi=0, quat=0, tat=0, gio=0)
    for u in units:
        if u["ma"]:
            diem["loi"] += 1
        elif u["mode"] == 0:
            diem["tat"] += 1
        elif u["gio_tuoi"]:
            diem["gio"] += 1
        elif u["tt"] in (5, 7):
            diem["quat"] += 1
        elif u["mode"] == 1:
            diem["lanh"] += 1
        else:
            diem["suoi"] += 1
        diem["loc"] += int(u["loc"])
    # điện năng
    pb = phan_bo_dien(G, kc)
    n = i + 1
    h_kc = kc / 3600
    P_tong = pb["nen"][:n].sum(1) + pb["quat"][:n].sum(1)
    he = np.array(G["he"][:n])
    gio = (np.array(G["t"][:n]) // 3600).astype(int)
    so_gio = int(gio.max()) + 1 if n else 1
    lanh = np.zeros(so_gio); suoi = np.zeros(so_gio); tn = np.zeros(so_gio); dem = np.zeros(so_gio)
    for k in range(n):
        e = P_tong[k] * h_kc
        (lanh if he[k] == 1 else suoi)[gio[k]] += e
        tn[gio[k]] += G["Tn"][k]; dem[gio[k]] += 1
    e_dan = (pb["nen"][:n].sum(0) + pb["quat"][:n].sum(0)) * h_kc
    # nhiệt độ – mẫu 10 phút
    buoc = max(1, int(600 / kc))
    idx = list(range(0, n, buoc))
    nhiet = dict(t=[int(G["t"][k] // 60) for k in idx], Tn=[G["Tn"][k] for k in idx], dan={})
    for j, p in enumerate(PHONG):
        nhiet["dan"][p.so] = dict(
            T=[G["dan"][k][j][0] for k in idx],
            dat=[(G["dan"][k][j][10] if (len(G["dan"][k][j]) > 13 and (G["dan"][k][j][13] or G["dan"][k][j][9])
                                          and not p.kieu_dan.gio_tuoi) else None) for k in idx])
    # cảnh báo
    cb = []
    for k, (t0, t1, tb, ma, nd, loai) in enumerate(lich_su_loi(G, kc, su_kien)):
        if t0 > t_s:
            continue
        dang = t1 is None or t1 > t_s
        ket = None if dang else t1
        cb.append(dict(id=k, bd=_hm(t0), kt="" if ket is None else _hm(ket), tg=f"{round(((t_s if ket is None else ket) - t0) / 60)} phút",
                       tb=tb, ma=ma if ma != "–" else "", nd=nd, loai=loai, dang=bool(dang and loai != "Bảo vệ"),
                       tt=cb_tt.get(k, cb_tt.get(str(k), "Mở"))))
    # liên động
    trang_vao = {}
    vao_ls = []
    ten_vao = {l["vao"]: l for l in LIEN_DONG}
    for t, ma, tt in sorted(vao, key=lambda x: x[0]):
        if t > t_s:
            continue
        trang_vao[ma] = tt
        l = ten_vao[ma]
        bat = ld_bat.get(l["id"], l["mac_dinh"])
        kqv = {"chay": "Dừng khẩn cấp" if tt else "Hủy dừng khẩn cấp", "trom": "TẮT tất cả dàn" if tt else "–",
               "cua": "TẮT dàn 7" if tt else "BẬT dàn 7"}[l["id"]]
        vao_ls.append(dict(t=_hm(t), ten=l["vao_ten"], tt=l["on"] if tt else l["off"], kq=kqv if bat else "liên động đang tắt – không đáp ứng"))
    lien_dong = [dict(id=l["id"], ten=l["ten"], mo_ta=l["mo_ta"], vao=l["vao"], vao_ten=l["vao_ten"], on=l["on"], off=l["off"],
                      bat=bool(ld_bat.get(l["id"], l["mac_dinh"])), vao_tt=bool(trang_vao.get(l["vao"], False))) for l in LIEN_DONG]
    # nhật ký lệnh
    lenh = []
    for t, loai, dt, gt, nguon in sorted(lenh_nguon, key=lambda x: x[0]):
        if t > t_s:
            continue
        lenh.append(dict(t=_hm(t), nguon=nguon, dt="Toàn bộ tòa nhà" if not dt else "Dàn " + ", ".join(map(str, dt)),
                         nd=mo_ta_lenh(loai, gt)))
    phan_hoi = [dict(t=_hm(e[0]), noi=e[1], nd=e[2]) for e in su_kien if e[3] == "tt" and e[0] <= t_s][-200:]
    nen = G["nen"][i]
    return dict(
        t=t_phut, tmax=tmax_phut, he=G["he"][i], Tn=G["Tn"][i], mua=mua_ten, tac_gia=tac_gia,
        site="Tòa nhà AGVC – hệ VRV 30 HP", site_ngan="TÒA NHÀ AGVC", nguoi="GIẢNG VIÊN",
        dn=dict(f=G["f"][i] or 0, W=G["W"][i] or 0.0, Te=G["Te"][i], Tc=G["Tc"][i], cs=int(G["cs"][i]), khan=int(G["khan"][i]),
                so_md=sum(1 for x in nen if x == 1)),
        units=units, diem=diem, w_dm=W_DINH_MUC, don_gia=float(don_gia),
        e_gio=dict(x=[str(h) for h in range(so_gio)], lanh=[round(float(x), 3) for x in lanh], suoi=[round(float(x), 3) for x in suoi],
                   tong=[round(float(a + b), 3) for a, b in zip(lanh, suoi)],
                   Tn=[round(float(a / b), 1) if b else None for a, b in zip(tn, dem)]),
        e_dan=[round(float(x), 3) for x in e_dan], e_tong=round(float(e_dan.sum()), 3),
        nhiet=nhiet, canh_bao=cb, lien_dong=lien_dong, vao_ls=vao_ls, lich=lich, lenh=lenh, phan_hoi=phan_hoi, kt=che_do_kt)
