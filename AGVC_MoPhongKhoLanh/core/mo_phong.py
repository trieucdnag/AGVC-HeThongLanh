"""Mô phỏng theo thời gian hệ thống lạnh kho mát – kho đông dùng cụm 3 máy nén ghép song song.

Mỗi bước thời gian (10 s):
  1. Bộ điều khiển kho (thermostat, xả đá, nhỏ giọt, trễ quạt) quyết định van điện từ, quạt, điện trở.
  2. Bộ điều khiển cụm máy nén (theo áp suất hút: pump-down, vùng trung tính, luân phiên, dự phòng).
  3. Giải tựa ổn định phía môi chất (Te hút, Tc, lưu lượng, năng suất từng dàn).
  4. Cập nhật động học: nhiệt độ không khí, hàng hoá, dàn lạnh, đá bám, giờ chạy.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

from . import tinh_chat as tc
from .mo_hinh import (KHO, M_NAP, M_DAN_LANH, SO_MAY_NEN, SO_MAY_CHAY_MAX, HP_NGAT, HP_DAT_LAI, TD_NGAT,
                      VaoDan, giai_he, bar_du, eC_ngung, C_NGUNG)

DT = 10.0                       # s
T_CHAY_MIN = 180                # s, thời gian chạy tối thiểu trước khi cắt bớt máy
T_DUNG_MIN = 180                # s, thời gian dừng tối thiểu (chống khởi động lặp)
T_TRE_CAP = 60                  # s, trễ tối thiểu giữa hai lần tăng/giảm cấp máy nén
T_TRE_TANG = 120                # s, áp suất hút phải cao hơn vùng trung tính liên tục mới tăng cấp
T_TRE_GIAM = 60                 # s, áp suất hút phải thấp hơn vùng trung tính liên tục mới giảm cấp
TC_QUAT2_BAT, TC_QUAT2_TAT = 42.0, 36.0
GIO_CHAY_DAU = (1236.0, 1234.0, 1232.0)

CHE_DO_TEN = {"lam_lanh": "LÀM LẠNH", "dat": "ĐẠT NHIỆT ĐỘ", "xa_da": "XẢ ĐÁ", "nho_giot": "NHỎ GIỌT",
              "tre_quat": "TRỄ QUẠT"}
CHE_DO_MA = {"lam_lanh": 0, "dat": 1, "xa_da": 2, "nho_giot": 3, "tre_quat": 4}

# Báo động (bit)
BAO_DONG = [
    ("HP", "Áp suất đẩy cao – rơ-le HP tác động"),
    ("TD", "Nhiệt độ đầu đẩy cao – bảo vệ máy nén"),
    ("NGAP", "Hơi hút ẩm – nguy cơ ngập lỏng máy nén"),
    ("BOT", "Mắt ga có bọt – thiếu lỏng cấp cho van tiết lưu"),
    ("MAT_CAO", "Nhiệt độ kho mát cao"),
    ("MAT_THAP", "Kho mát quá lạnh – nguy cơ đóng băng hàng"),
    ("DONG_CAO", "Nhiệt độ kho đông cao"),
    ("XD_MAT", "Kho mát: xả đá kết thúc do quá thời gian"),
    ("XD_DONG", "Kho đông: xả đá kết thúc do quá thời gian"),
    ("MN_LOI", "Máy nén lỗi – bảo vệ quá tải tác động"),
    ("KD_NHIEU", "Máy nén khởi động quá nhiều lần (> 8 lần/giờ)"),
    ("BC_CAN", "Bình chứa cạn lỏng"),
]
BIT = {k: i for i, (k, _) in enumerate(BAO_DONG)}


@dataclass(frozen=True)
class CaiDat:
    thoi_gian: float = 24.0             # giờ mô phỏng
    khoi_dong: str = "dat"              # "dat": kho đang vận hành ổn định | "nong": khởi động kho trống từ nhiệt độ môi trường
    T_mt: float = 32.0                  # nhiệt độ môi trường (dàn ngưng và xung quanh kho)
    van: str = "TXV"
    sh_txv: float = 5.0
    che_do_eev: str = "Auto"
    sh_eev: float = 6.0
    mo_eev_mat: float = 45.0
    mo_eev_dong: float = 45.0
    # kho mát
    mat_dat: float = 2.0
    mat_vs: float = 2.0
    mat_chu_ky: float = 6.0
    mat_xd_max: float = 30.0
    mat_kt: float = 10.0
    mat_nho_giot: float = 2.0
    # kho đông
    dong_dat: float = -20.0
    dong_vs: float = 2.0
    dong_chu_ky: float = 6.0
    dong_xd_max: float = 30.0
    dong_kt: float = 10.0
    dong_nho_giot: float = 3.0
    dong_tre_quat: float = 4.0
    dong_t_quat: float = -5.0
    # cụm máy nén
    te_dat: float = -30.0
    vung_tt: float = 6.0
    te_ngat: float = -40.0
    te_dong: float = -24.0
    te_epr: float = -8.0
    du_phong: str = "Luân phiên"
    bao_tri: tuple = (False, False, False)
    # sự cố
    su_co: str = "binh_thuong"
    muc: float = 0.0
    t_su_co: float = 1.0


# ---------------------------------------------------------------------------
def _hieu_luc_su_co(cd: CaiDat, t: float) -> dict:
    """Thông số sự cố có hiệu lực tại thời điểm t (s)."""
    e = dict(M_nap=M_NAP, ban_ngung=0.0, quat1_hong=False, nghet=0.0, dien_tro_dong=True, quat_dong=True,
             ro_mat=0.0, van_dong_ket=False, epr_ket=False, lech_bau=0.0, mn_hong=-1, cua_mat=0.0)
    t0 = cd.t_su_co * 3600
    if cd.su_co == "binh_thuong" or t < t0:
        return e
    k, m = cd.su_co, cd.muc
    if k == "thieu_gas":                   # rò rỉ: lượng gas giảm dần trong 3 giờ
        a = min(1.0, (t - t0) / 10800)
        e["M_nap"] = M_NAP * (1 - a * (1 - m / 100))
    elif k == "du_gas":
        e["M_nap"] = M_NAP * m / 100
    elif k == "ban_ngung":
        e["ban_ngung"] = m / 100
    elif k == "quat_ngung":
        e["quat1_hong"] = True
    elif k == "nghet_phin":
        e["nghet"] = m / 100
    elif k == "dien_tro_dong":
        e["dien_tro_dong"] = False
    elif k == "quat_dong":
        e["quat_dong"] = False
    elif k == "ro_van_mat":
        e["ro_mat"] = m / 100
    elif k == "van_dong_ket":
        e["van_dong_ket"] = True
    elif k == "epr_ket":
        e["epr_ket"] = True
    elif k == "lech_bau":
        e["lech_bau"] = m
    elif k == "mn_hong":
        e["mn_hong"] = int(round(m)) - 1
    elif k == "cua_mat":
        e["cua_mat"] = m
    return e


def _tb(d, k, v):
    d.setdefault(k, []).append(v)


def mo_phong(cd: CaiDat) -> dict:
    N = int(cd.thoi_gian * 3600 / DT)
    kc_ghi = 30 if cd.thoi_gian <= 12 else 60
    buoc_ghi = int(kc_ghi / DT)

    # ---------------- trạng thái ban đầu ----------------
    cfg = {
        "mat": dict(dat=cd.mat_dat, vs=cd.mat_vs, chu_ky=cd.mat_chu_ky, xd_max=cd.mat_xd_max, kt=cd.mat_kt,
                    nho_giot=cd.mat_nho_giot, tre_quat=0.0, t_quat=99.0, lech=0.35),
        "dong": dict(dat=cd.dong_dat, vs=cd.dong_vs, chu_ky=cd.dong_chu_ky, xd_max=cd.dong_xd_max, kt=cd.dong_kt,
                     nho_giot=cd.dong_nho_giot, tre_quat=cd.dong_tre_quat, t_quat=cd.dong_t_quat, lech=0.85),
    }
    nong = cd.khoi_dong == "nong"
    kho = {}
    for i, c in cfg.items():
        T0 = cd.T_mt if nong else c["dat"] + 0.5 * c["vs"]
        kho[i] = dict(
            T_kk=T0, T_hang=cd.T_mt if nong else c["dat"] + 0.4 * c["vs"], T_dan=T0,
            da=0.0 if nong else (0.6 if i == "mat" else 0.4), M_du=0.0,
            che_do="dat", nhu_cau=nong, t_cd=0.0,
            t_xd_tiep=(c["chu_ky"] if nong else c["lech"] * c["chu_ky"]) * 3600,
            van_dt=False, quat=True, dien_tro=False,
            Q=0.0, m=0.0, SH=0.0, x=1.0, mo=0.0, Te=-30.0, h_ra=0.0,
            t_vuot=None, xd_qua_tg=False, so_xd=0, tg_xd=[], ly_do_xd=[], tg_lam_lanh=0.0,
        )
    C_hang = {i: KHO[i].C_hang * (0.04 if nong else 1.0) for i in KHO}

    mn = [dict(chay=False, gio=GIO_CHAY_DAU[j], gio_mp=0.0, so_kd=0, t_doi=-1e4, loi_den=-1.0, khoi_dong=[])
          for j in range(SO_MAY_NEN)]
    Te_hut = cd.te_dong - 6
    Tc = cd.T_mt + 2
    T2 = cd.T_mt + 10
    quat2 = False
    hp_khoa, t_hp = False, -1e9
    t_cap = -1e9
    t_tren = t_duoi = None
    ngap_tg = 0.0
    kq = None
    E_kwh = Q_lanh_kwh = 0.0
    bd_truoc = 0
    su_kien = []
    ghi = {}
    bat_dau_su_co = False

    def sk(t, nhom, nd, muc="info"):
        su_kien.append((round(t), nhom, nd, muc))

    def ten_mn(j):
        return f"MN{j + 1}"

    def ung_vien(t, e):
        """Danh sách máy nén có thể khởi động, ưu tiên ít giờ chạy."""
        san_sang = []
        for j in range(SO_MAY_NEN):
            m_ = mn[j]
            if m_["chay"] or cd.bao_tri[j] or t < m_["loi_den"] or j == e["mn_hong"]:
                continue
            if t - m_["t_doi"] < T_DUNG_MIN:
                continue
            san_sang.append(j)
        if cd.du_phong != "Luân phiên":
            dp = int(cd.du_phong[-1]) - 1
            khac_ok = [j for j in range(SO_MAY_NEN) if j != dp and not cd.bao_tri[j]
                       and not j == e["mn_hong"] and t >= mn[j]["loi_den"]]
            if len(khac_ok) >= SO_MAY_CHAY_MAX:      # máy chính đủ: không dùng máy dự phòng
                san_sang = [j for j in san_sang if j != dp]
        return sorted(san_sang, key=lambda j: mn[j]["gio"])

    def khoi_dong(j, t, ly_do):
        mn[j].update(chay=True, t_doi=t, so_kd=mn[j]["so_kd"] + 1)
        mn[j]["khoi_dong"].append(t)
        sk(t, "Máy nén", f"{ten_mn(j)} khởi động – {ly_do}")

    def dung(j, t, ly_do, muc="info"):
        mn[j].update(chay=False, t_doi=t)
        sk(t, "Máy nén", f"{ten_mn(j)} dừng – {ly_do}", muc)

    for buoc in range(N + 1):
        t = buoc * DT
        e = _hieu_luc_su_co(cd, t)
        if cd.su_co != "binh_thuong" and not bat_dau_su_co and t >= cd.t_su_co * 3600:
            bat_dau_su_co = True
            sk(t, "Sự cố", "Bắt đầu xuất hiện sự cố", "an")

        # ================= 1. Bộ điều khiển kho =================
        for i, k in kho.items():
            c = cfg[i]
            ten = KHO[i].ten
            cd_cu = k["che_do"]
            if k["che_do"] in ("lam_lanh", "dat"):
                if t >= k["t_xd_tiep"]:
                    k.update(che_do="xa_da", t_cd=t)
                    k["t_xd_tiep"] += c["chu_ky"] * 3600
                    sk(t, ten, f"Bắt đầu xả đá (đá bám dàn ≈ {k['da']:.1f} kg)")
                else:
                    if k["T_kk"] >= c["dat"] + c["vs"]:
                        k["nhu_cau"] = True
                    elif k["T_kk"] <= c["dat"]:
                        k["nhu_cau"] = False
                    k["che_do"] = "lam_lanh" if k["nhu_cau"] else "dat"
            elif k["che_do"] == "xa_da":
                qua_tg = t - k["t_cd"] >= c["xd_max"] * 60
                if k["T_dan"] >= c["kt"] or qua_tg:
                    tg = (t - k["t_cd"]) / 60
                    k["tg_xd"].append(tg); k["so_xd"] += 1
                    k["ly_do_xd"].append("thời gian" if qua_tg and k["T_dan"] < c["kt"] else "nhiệt độ")
                    k["xd_qua_tg"] = qua_tg and k["T_dan"] < c["kt"]
                    if k["xd_qua_tg"]:
                        sk(t, ten, f"Kết thúc xả đá do QUÁ THỜI GIAN {tg:.0f} phút – dàn chỉ đạt {k['T_dan']:.1f} °C, "
                                   f"còn {k['da']:.1f} kg đá", "alarm")
                    else:
                        sk(t, ten, f"Kết thúc xả đá theo nhiệt độ dàn {k['T_dan']:.1f} °C sau {tg:.0f} phút")
                    k.update(che_do="nho_giot", t_cd=t)
            elif k["che_do"] == "nho_giot":
                if t - k["t_cd"] >= c["nho_giot"] * 60:
                    if c["tre_quat"] > 0:
                        k.update(che_do="tre_quat", t_cd=t, nhu_cau=True)
                    else:
                        k.update(che_do="lam_lanh", t_cd=t, nhu_cau=True)
            elif k["che_do"] == "tre_quat":
                if k["T_dan"] <= c["t_quat"] or t - k["t_cd"] >= c["tre_quat"] * 60:
                    k.update(che_do="lam_lanh", t_cd=t, nhu_cau=True)
                    sk(t, ten, f"Quạt dàn lạnh chạy lại (dàn {k['T_dan']:.1f} °C)")
            if k["che_do"] != cd_cu and k["che_do"] in ("lam_lanh", "dat") and cd_cu in ("lam_lanh", "dat"):
                if k["che_do"] == "lam_lanh":
                    sk(t, ten, f"Thermostat đóng ({k['T_kk']:.1f} °C ≥ {c['dat'] + c['vs']:.1f} °C): mở van điện từ")
                else:
                    sk(t, ten, f"Thermostat ngắt ({k['T_kk']:.1f} °C ≤ {c['dat']:.1f} °C): đóng van điện từ")
            elif k["che_do"] != cd_cu and k["che_do"] == "nho_giot":
                pass
            elif k["che_do"] != cd_cu and k["che_do"] == "tre_quat":
                sk(t, ten, "Hết nhỏ giọt: mở van điện từ, quạt dàn lạnh chờ dàn đủ lạnh")
            elif k["che_do"] != cd_cu and cd_cu == "nho_giot":
                sk(t, ten, "Hết nhỏ giọt: trở lại làm lạnh")

            van_lenh = k["che_do"] in ("lam_lanh", "tre_quat")
            k["van_dt"] = van_lenh and not (i == "dong" and e["van_dong_ket"])
            k["quat"] = k["che_do"] in ("lam_lanh", "dat") and not (i == "dong" and not e["quat_dong"])
            k["dien_tro"] = k["che_do"] == "xa_da" and not (i == "dong" and not e["dien_tro_dong"])

        # ================= 2. Bộ điều khiển cụm máy nén =================
        chay = [j for j in range(SO_MAY_NEN) if mn[j]["chay"]]
        # máy nén lỗi (quá tải) đang chạy -> dừng ngay
        if e["mn_hong"] >= 0 and mn[e["mn_hong"]]["chay"]:
            dung(e["mn_hong"], t, "BẢO VỆ QUÁ TẢI TÁC ĐỘNG (máy nén lỗi)", "alarm")
        for j in range(SO_MAY_NEN):
            if cd.bao_tri[j] and mn[j]["chay"]:
                dung(j, t, "khoá bảo trì")
        chay = [j for j in range(SO_MAY_NEN) if mn[j]["chay"]]
        if hp_khoa and kq is not None and bar_du(tc.p_sat(Tc)) < HP_DAT_LAI and t - t_hp >= 300:
            hp_khoa = False
            sk(t, "Bảo vệ", "Áp suất đẩy đã giảm: rơ-le HP tự phục hồi")
        if chay and Te_hut < cd.te_ngat:
            for j in chay:
                dung(j, t, f"pump-down: áp suất hút đạt ngưỡng ngắt ({Te_hut:.1f} °C bão hòa)")
            chay = []
        elif not hp_khoa:
            if not chay:
                if Te_hut > cd.te_dong:
                    uv = ung_vien(t, e)
                    if uv:
                        khoi_dong(uv[0], t, f"áp suất hút vượt ngưỡng đóng ({Te_hut:.1f} °C bão hòa)")
                        t_cap = t
            else:
                tren = Te_hut > cd.te_dat + cd.vung_tt / 2
                duoi = Te_hut < cd.te_dat - cd.vung_tt / 2
                t_tren = (t_tren if t_tren is not None else t) if tren else None
                t_duoi = (t_duoi if t_duoi is not None else t) if duoi else None
                # tăng cấp (máy dự phòng cũng tự khởi động khi máy đang chạy bị lỗi)
                if tren and len(chay) < SO_MAY_CHAY_MAX and t - t_tren >= T_TRE_TANG and t - t_cap >= T_TRE_CAP:
                    uv = ung_vien(t, e)
                    if uv:
                        khoi_dong(uv[0], t, f"tăng cấp – áp suất hút cao ({Te_hut:.1f} °C > {cd.te_dat + cd.vung_tt / 2:.0f} °C)")
                        t_cap, t_tren = t, None
                elif duoi and len(chay) > 1 and t - t_duoi >= T_TRE_GIAM and t - t_cap >= T_TRE_CAP:
                    j = max(chay, key=lambda j_: (t - mn[j_]["t_doi"] >= T_CHAY_MIN, mn[j_]["gio"]))
                    if t - mn[j]["t_doi"] >= T_CHAY_MIN:
                        dung(j, t, f"giảm cấp – áp suất hút thấp ({Te_hut:.1f} °C < {cd.te_dat - cd.vung_tt / 2:.0f} °C)")
                        t_cap, t_duoi = t, None
        chay = [j for j in range(SO_MAY_NEN) if mn[j]["chay"]]
        n = len(chay)

        # quạt dàn ngưng
        quat1 = n > 0 and not e["quat1_hong"]
        if n > 0:
            if Tc > TC_QUAT2_BAT and not quat2:
                quat2 = True
                sk(t, "Dàn ngưng", f"Quạt dàn ngưng số 2 chạy (tk = {Tc:.1f} °C)")
            elif Tc < TC_QUAT2_TAT and quat2:
                quat2 = False
                sk(t, "Dàn ngưng", f"Quạt dàn ngưng số 2 dừng (tk = {Tc:.1f} °C)")
        else:
            quat2 = False
        so_quat = int(quat1) + int(quat2)

        # ================= 3. Phía môi chất =================
        vao = {i: VaoDan(T_kk=k["T_kk"], quat=k["quat"], da=k["da"], mo_van_dt=k["van_dt"],
                         ro_van_dt=e["ro_mat"] if i == "mat" else 0.0, M_du=k["M_du"], van=cd.van,
                         che_do_eev=cd.che_do_eev, sh_dat=cd.sh_txv if cd.van == "TXV" else cd.sh_eev,
                         mo_eev=cd.mo_eev_mat if i == "mat" else cd.mo_eev_dong,
                         lech_bau=e["lech_bau"] if i == "dong" else 0.0)
               for i, k in kho.items()}
        if n > 0:
            kq = giai_he(n, Tc, cd.T_mt, so_quat, e["ban_ngung"], vao, e["M_nap"], e["nghet"], cd.te_epr, e["epr_ket"])
            Te_hut = max(kq["Te_hut"], cd.te_ngat - 2.5)    # rơ-le áp thấp tác động ngay khi chạm ngưỡng
            Tc_eq = cd.T_mt + kq["Q_ngung"] / kq["eC_ngung"]
            Tc = Tc_eq + (Tc - Tc_eq) * math.exp(-DT * kq["eC_ngung"] / C_NGUNG)
            T2_eq = kq["T2"]
            T2 = T2_eq + (T2 - T2_eq) * math.exp(-DT / 90)
            W = kq["W"]
            for i, d in (("mat", kq["dm"]), ("dong", kq["dd"])):
                kho[i].update(Q=d["Q"], m=d["m"], SH=d["SH"], x=d["x"], mo=d["mo"],
                              Te=kq["Te_mat"] if i == "mat" else kq["Te_dong"], h_ra=d["h"])
                if kho[i]["van_dt"]:
                    kho[i]["M_du"] = M_DAN_LANH[i]
                else:   # lỏng còn lại trong dàn sôi hết; điện trở xả đá làm sôi nhanh hơn
                    p_h = KHO[i].p_dien_tro if kho[i]["dien_tro"] else 0.0
                    kho[i]["M_du"] = max(0.0, kho[i]["M_du"] - (d["m_du"] + 0.85 * p_h / 200) * DT)
            # bảo vệ áp suất cao, nhiệt độ đầu đẩy
            if bar_du(kq["Pc"]) > HP_NGAT:
                for j in chay:
                    dung(j, t, f"RƠ-LE ÁP SUẤT CAO tác động ({bar_du(kq['Pc']):.1f} bar)", "alarm")
                hp_khoa, t_hp = True, t
            elif T2 > TD_NGAT:
                for j in chay:
                    mn[j]["loi_den"] = t + 900
                    dung(j, t, f"BẢO VỆ NHIỆT ĐỘ ĐẦU ĐẨY tác động ({T2:.0f} °C)", "alarm")
        else:
            W = 0.0
            # máy nén dừng: áp suất hút thay đổi theo nguồn cấp lỏng vào dàn
            muc_tieu, tau = cd.te_dong - 6, 900.0
            for i, k in kho.items():
                if k["van_dt"]:
                    tm = k["T_kk"] - 3
                    if tm > muc_tieu:
                        muc_tieu, tau = tm, 45.0
                elif i == "mat" and e["ro_mat"] > 0:
                    tm = k["T_kk"] - 3
                    if tm > muc_tieu:
                        muc_tieu, tau = tm, 60 / e["ro_mat"]
            Te_hut = muc_tieu + (Te_hut - muc_tieu) * math.exp(-DT / tau)
            Tc = cd.T_mt + (Tc - cd.T_mt) * math.exp(-DT * eC_ngung(0, 0.0) / C_NGUNG)
            T2 = cd.T_mt + (T2 - cd.T_mt) * math.exp(-DT / 900)
            for i, k in kho.items():
                k.update(Q=0.0, m=0.0, mo=0.0)
                k["Te"] = (max(Te_hut, cd.te_epr) if i == "mat" and not e["epr_ket"] else Te_hut) + (1 if i == "dong" else 0)
                if k["van_dt"]:
                    k["M_du"] = M_DAN_LANH[i]

        # ================= 4. Động học kho =================
        for i, k in kho.items():
            p = KHO[i]
            P_h = p.p_dien_tro if k["dien_tro"] else 0.0
            q_cua = e["cua_mat"] if i == "mat" else 0.0
            dang_lam_lanh = k["Q"] > 0.05 and (k["van_dt"] or k["M_du"] > 0.05)
            UA_kk = p.UA_dan / (1 + k["da"] / p.M_nua) * (1.0 if k["quat"] else 0.04)
            if dang_lam_lanh:
                T_dan_moi = k["Te"] + 1.5
                Q_kk = -k["Q"]
                # đá bám dàn
                if k["Te"] < -1 and k["quat"]:
                    he_so_am = 1 + 2.5 * q_cua if i == "mat" else 1.0
                    k["da"] += p.am * he_so_am * min(2.0, k["Q"] / p.q_dm) * DT / 3600
            else:
                T_eq = k["T_kk"] + 0.85 * P_h / UA_kk
                tau = p.C_dan / UA_kk
                T_dan_moi = T_eq + (k["T_dan"] - T_eq) * math.exp(-DT / tau)
                if T_dan_moi > 0 and k["da"] > 0:
                    nhiet_thua = (T_dan_moi - max(0.0, k["T_dan"])) * p.C_dan
                    if k["T_dan"] < 0:
                        nhiet_thua = T_dan_moi * p.C_dan
                    tan = nhiet_thua / 334
                    if tan >= k["da"]:
                        T_dan_moi = (tan - k["da"]) * 334 / p.C_dan
                        k["da"] = 0.0
                    else:
                        k["da"] -= tan
                        T_dan_moi = 0.0
                Q_kk = UA_kk * (k["T_dan"] - k["T_kk"])
            k["T_dan"] = T_dan_moi
            q_quat = p.q_quat if k["quat"] else 0.0
            dQ = (p.UA_vo * (cd.T_mt - k["T_kk"]) + p.q_trong + q_cua + q_quat + Q_kk + 0.15 * P_h
                  + p.UA_hang * (k["T_hang"] - k["T_kk"]))
            k["T_kk"] += dQ * DT / p.C_kk
            k["T_hang"] += p.UA_hang * (k["T_kk"] - k["T_hang"]) * DT / C_hang[i]
            if k["van_dt"]:
                k["tg_lam_lanh"] += DT

        # ================= 5. Giờ chạy, năng lượng =================
        for j in chay:
            if mn[j]["chay"]:
                mn[j]["gio"] += DT / 3600
                mn[j]["gio_mp"] += DT / 3600
        E_kwh += W * DT / 3600
        Q_lanh_kwh += (kho["mat"]["Q"] + kho["dong"]["Q"]) * DT / 3600

        # ================= 6. Báo động =================
        bd = 0
        n_chay = sum(m_["chay"] for m_ in mn)
        if hp_khoa:
            bd |= 1 << BIT["HP"]
        if any(t < m_["loi_den"] for m_ in mn):
            bd |= 1 << BIT["TD"]
        if n_chay and kq is not None and kq["x_hut"] < 0.97:
            ngap_tg += DT
        else:
            ngap_tg = 0.0
        if ngap_tg >= 60:
            bd |= 1 << BIT["NGAP"]
        if n_chay and kq is not None and kq["x_vao"] > 0.01:
            bd |= 1 << BIT["BOT"]
        if n_chay and kq is not None and kq["muc_bc"] <= 0.0 and kq["x_vao"] > 0:
            bd |= 1 << BIT["BC_CAN"]
        for i, key_cao in (("mat", "MAT_CAO"), ("dong", "DONG_CAO")):
            k, c = kho[i], cfg[i]
            gioi_han = c["dat"] + c["vs"] + (3 if i == "mat" else 4)
            if k["T_kk"] > gioi_han and k["che_do"] not in ("xa_da", "nho_giot", "tre_quat"):
                k["t_vuot"] = t if k["t_vuot"] is None else k["t_vuot"]
                if t - k["t_vuot"] >= 1800:
                    bd |= 1 << BIT[key_cao]
            else:
                k["t_vuot"] = None
        if kho["mat"]["T_kk"] < -1.0:
            bd |= 1 << BIT["MAT_THAP"]
        if kho["mat"]["xd_qua_tg"]:
            bd |= 1 << BIT["XD_MAT"]
        if kho["dong"]["xd_qua_tg"]:
            bd |= 1 << BIT["XD_DONG"]
        if e["mn_hong"] >= 0:
            bd |= 1 << BIT["MN_LOI"]
        for m_ in mn:
            m_["khoi_dong"] = [x for x in m_["khoi_dong"] if t - x < 3600]
        if t >= 3600 and max(len(m_["khoi_dong"]) for m_ in mn) > 8:
            bd |= 1 << BIT["KD_NHIEU"]
        if bd != bd_truoc:
            for b, (_, ten_bd) in enumerate(BAO_DONG):
                if bd & (1 << b) and not bd_truoc & (1 << b):
                    sk(t, "Báo động", "⚠ " + ten_bd, "alarm")
                elif bd_truoc & (1 << b) and not bd & (1 << b):
                    sk(t, "Báo động", "Hết báo động: " + ten_bd)
            bd_truoc = bd

        # ================= 7. Ghi số liệu =================
        if buoc % buoc_ghi == 0:
            _tb(ghi, "t", t)
            for i, k in kho.items():
                s = "m" if i == "mat" else "d"
                _tb(ghi, f"T_kk_{s}", round(k["T_kk"], 2))
                _tb(ghi, f"T_hang_{s}", round(k["T_hang"], 2))
                _tb(ghi, f"T_dan_{s}", round(k["T_dan"], 1))
                _tb(ghi, f"Te_{s}", round(k["Te"], 1))
                _tb(ghi, f"SH_{s}", round(k["SH"], 1) if k["Q"] > 0.05 and k["van_dt"] else None)
                _tb(ghi, f"x_{s}", round(k["x"], 3))
                _tb(ghi, f"Q_{s}", round(k["Q"], 2))
                _tb(ghi, f"m_{s}", round(k["m"], 4))
                _tb(ghi, f"mo_{s}", round(k["mo"], 0))
                _tb(ghi, f"da_{s}", round(k["da"], 2))
                _tb(ghi, f"cd_{s}", CHE_DO_MA[k["che_do"]])
                _tb(ghi, f"van_{s}", int(k["van_dt"]))
                _tb(ghi, f"quat_{s}", int(k["quat"]))
                _tb(ghi, f"dt_{s}", int(k["dien_tro"]))
                _tb(ghi, f"h_{s}", round(k["h_ra"], 1) if k["Q"] > 0.05 else None)
            _tb(ghi, "Te_hut", round(Te_hut, 2))
            _tb(ghi, "Tc", round(Tc, 2))
            _tb(ghi, "P_hut", round(bar_du(tc.p_sat(Te_hut)), 3))
            _tb(ghi, "P_day", round(bar_du(tc.p_sat(Tc)), 3))
            on = n_chay > 0 and kq is not None
            _tb(ghi, "P_mat", round(bar_du(tc.p_sat(kho["mat"]["Te"])), 3))
            _tb(ghi, "P_dong", round(bar_du(tc.p_sat(kho["dong"]["Te"])), 3))
            _tb(ghi, "T_hut", round(kq["T_hut"], 1) if on else None)
            _tb(ghi, "T_day", round(T2, 1))
            _tb(ghi, "T_long", round(kq["T_long"], 1) if on else None)
            _tb(ghi, "SC", round(kq["SC"], 1) if on else None)
            _tb(ghi, "x_vao", round(kq["x_vao"], 3) if on else 0)
            _tb(ghi, "x_hut", round(min(kq["x_hut"], 1.0), 3) if on else 1)
            _tb(ghi, "muc_bc", round(kq["muc_bc"], 0) if kq is not None else 50)
            _tb(ghi, "ngap", round(kq["ngap"], 2) if kq is not None else 0)
            _tb(ghi, "h1", round(kq["h1"], 1) if on else None)
            _tb(ghi, "h2", round(kq["h2"], 1) if on else None)
            _tb(ghi, "h3", round(kq["hin"], 1) if on else None)
            _tb(ghi, "m", round(kq["m"], 4) if on else 0)
            _tb(ghi, "W", round(W, 2))
            _tb(ghi, "Q_ngung", round(kq["Q_ngung"], 2) if on else 0)
            Ql = kho["mat"]["Q"] + kho["dong"]["Q"]
            _tb(ghi, "COP", round(Ql / W, 2) if W > 0.1 else None)
            _tb(ghi, "quat_ngung", so_quat)
            _tb(ghi, "quat1", int(quat1))
            _tb(ghi, "quat2", int(quat2))
            for j in range(SO_MAY_NEN):
                tt = 1 if mn[j]["chay"] else (2 if j == e["mn_hong"] or t < mn[j]["loi_den"]
                                              else 3 if cd.bao_tri[j] else 0)
                _tb(ghi, f"mn{j + 1}", tt)
                _tb(ghi, f"gio{j + 1}", round(mn[j]["gio"], 2))
                _tb(ghi, f"kd{j + 1}", mn[j]["so_kd"])
            _tb(ghi, "bd", bd)
            _tb(ghi, "hp", int(hp_khoa))

    # ---------------- thống kê ----------------
    tk = dict(
        E_kwh=E_kwh, Q_kwh=Q_lanh_kwh, COP=Q_lanh_kwh / E_kwh if E_kwh > 0 else None,
        may_nen=[dict(ten=ten_mn(j), gio_mp=mn[j]["gio_mp"], gio=mn[j]["gio"], so_kd=mn[j]["so_kd"],
                      bao_tri=cd.bao_tri[j]) for j in range(SO_MAY_NEN)],
        kho={i: dict(so_xd=k["so_xd"], tg_xd=k["tg_xd"], ly_do_xd=k["ly_do_xd"],
                     ty_le_lam_lanh=k["tg_lam_lanh"] / max(1.0, N * DT)) for i, k in kho.items()},
    )
    return dict(ghi=ghi, su_kien=su_kien, thong_ke=tk, kc_ghi=kc_ghi, cai_dat=cd)
