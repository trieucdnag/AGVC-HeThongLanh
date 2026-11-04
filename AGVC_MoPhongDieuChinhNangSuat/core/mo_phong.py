"""Mô phỏng theo thời gian hệ thống lạnh 2 buồng (buồng mát, buồng đông) có điều chỉnh năng suất.

Mỗi bước thời gian:
  1. Thermostat từng buồng → van điện từ; chu trình xả đá buồng đông (điện trở hoặc gas nóng).
  2. Điều khiển máy nén: theo thermostat (rơ-le trung gian) hoặc theo rơ-le áp suất thấp; bảo vệ HP/LP/nhiệt độ
     đầu đẩy; chống khởi động lặp.
  3. Giải tựa ổn định phía môi chất (áp suất hút, KVL, KVC + phun lỏng, KVP, hồi nhiệt, KVR).
  4. Động học: nhiệt độ không khí, mẫu thử, dàn lạnh, đá bám, nhiệt độ ngưng tụ.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

from . import tinh_chat as tc
from .mo_hinh import (BUONG, M_NAP, M_DAN_LANH, HP_NGAT, HP_DAT_LAI, TD_NGAT, VaoDan, giai_he, bar_du, eC_ngung,
                      ngap_can_cho_kvr, C_NGUNG, M_KVC_MAX, TON_THAT_VO)

T_DUNG_MIN = 180                 # s chống khởi động lặp
T_PUMP_DOWN = 60                 # s hút cạn tối đa khi dừng theo thermostat
UA_GAS_NONG = 0.030              # kW/K – gas nóng ngưng trong dàn đông khi xả đá

CHE_DO_TEN = {"lam_lanh": "LÀM LẠNH", "dat": "ĐẠT NHIỆT ĐỘ", "xa_da": "XẢ ĐÁ", "nho_giot": "NHỎ GIỌT",
              "tre_quat": "TRỄ QUẠT", "tat": "KHÔNG SỬ DỤNG"}
CHE_DO_MA = {"lam_lanh": 0, "dat": 1, "xa_da": 2, "nho_giot": 3, "tre_quat": 4, "tat": 5}

BAO_DONG = [
    ("HP", "Áp suất đẩy cao – rơ-le HP tác động"),
    ("LP", "Áp suất hút thấp – rơ-le LP ngắt máy nén"),
    ("TD", "Nhiệt độ đầu đẩy cao – bảo vệ máy nén"),
    ("NGAP", "Hơi ra dàn lạnh ẩm (SH ≈ 0) – nguy cơ ngập lỏng máy nén"),
    ("BOT", "Mắt ga có bọt – thiếu lỏng cấp cho van tiết lưu"),
    ("MAT_CAO", "Nhiệt độ buồng mát cao"),
    ("MAT_THAP", "Buồng mát quá lạnh (< −1 °C)"),
    ("DONG_CAO", "Nhiệt độ buồng đông cao"),
    ("XD_DONG", "Buồng đông: xả đá kết thúc do quá thời gian"),
    ("KD_NHIEU", "Máy nén khởi động quá nhiều lần (> 10 lần/giờ)"),
    ("T2_CAO", "Nhiệt độ đầu đẩy > 120 °C – cảnh báo"),
    ("BC_CAN", "Bình chứa cạn lỏng"),
]
BIT = {k: i for i, (k, _) in enumerate(BAO_DONG)}


@dataclass(frozen=True)
class CaiDat:
    thoi_gian: float = 6.0
    khoi_dong: str = "nong"            # "nong": khởi động từ nhiệt độ phòng | "dat": đang ổn định
    T_mt: float = 30.0
    sh_txv: float = 5.0
    che_do_buong: str = "song_song"    # "song_song" | "mat" | "dong"
    mat_dat: float = 2.0
    mat_vs: float = 2.0
    dong_dat: float = -18.0
    dong_vs: float = 2.0
    tai_mat: float = 150.0             # W điện trở tải giả
    tai_dong: float = 100.0
    hx_mat: bool = True
    hx_dong: bool = True
    te_kvp: float = -8.0
    kvc_bat: bool = True
    te_kvc: float = -32.0
    phun_long: bool = True
    te_kvl: float = -12.0
    tc_kvr: float = 30.0
    dk_may_nen: str = "thermostat"     # "thermostat" | "ap_suat"
    te_ngat: float = -40.0
    te_dong: float = -26.0
    xa_da: str = "dien_tro"            # "dien_tro" | "gas_nong"
    dong_chu_ky: float = 3.0
    dong_xd_max: float = 25.0
    dong_kt: float = 8.0
    dong_nho_giot: float = 2.0
    dong_tre_quat: float = 3.0
    dong_t_quat: float = -5.0
    su_co: str = "binh_thuong"
    muc: float = 0.0
    t_su_co: float = 1.0


def _hieu_luc(cd: CaiDat, t: float) -> dict:
    e = dict(M_nap=M_NAP, ban_ngung=0.0, quat_ngung_hong=False, nghet=0.0, van_dong_ket=False, ro_mat=0.0,
             lech_bau=0.0, kvp_ket=False, kvc_ket=False, kvl_tiet=0.0, quat_dong=True)
    t0 = cd.t_su_co * 3600
    if cd.su_co == "binh_thuong" or t < t0:
        return e
    k, m = cd.su_co, cd.muc
    if k == "thieu_gas":
        e["M_nap"] = M_NAP * (1 - min(1.0, (t - t0) / 5400) * (1 - m / 100))
    elif k == "du_gas":
        e["M_nap"] = M_NAP + m
    elif k == "ban_ngung":
        e["ban_ngung"] = m / 100
    elif k == "quat_ngung":
        e["quat_ngung_hong"] = True
    elif k == "nghet_phin":
        e["nghet"] = m / 100
    elif k == "van_dong_ket":
        e["van_dong_ket"] = True
    elif k == "ro_van_mat":
        e["ro_mat"] = m / 100
    elif k == "txv_dong":
        e["lech_bau"] = m
    elif k == "kvp_ket":
        e["kvp_ket"] = True
    elif k == "kvc_ket":
        e["kvc_ket"] = True
    elif k == "kvl_nghet":
        e["kvl_tiet"] = m / 100
    elif k == "quat_dong":
        e["quat_dong"] = False
    return e


def _tb(d, k, v):
    d.setdefault(k, []).append(v)


def mo_phong(cd: CaiDat) -> dict:
    DT = 5.0 if cd.thoi_gian <= 8 else 10.0
    N = int(cd.thoi_gian * 3600 / DT)
    kc_ghi = 15 if cd.thoi_gian <= 4 else (30 if cd.thoi_gian <= 12 else 60)
    buoc_ghi = max(1, int(kc_ghi / DT))
    dung_mat = cd.che_do_buong in ("song_song", "mat")
    dung_dong = cd.che_do_buong in ("song_song", "dong")
    nong = cd.khoi_dong == "nong"
    cfg = {"mat": dict(dat=cd.mat_dat, vs=cd.mat_vs, tai=cd.tai_mat / 1000, hx=cd.hx_mat, dung=dung_mat),
           "dong": dict(dat=cd.dong_dat, vs=cd.dong_vs, tai=cd.tai_dong / 1000, hx=cd.hx_dong, dung=dung_dong)}
    kho = {}
    for i, c in cfg.items():
        T0 = cd.T_mt if (nong or not c["dung"]) else c["dat"] + 0.5 * c["vs"]
        kho[i] = dict(T_kk=T0, T_hang=T0, T_dan=T0, da=0.0, M_du=0.0, che_do="dat" if c["dung"] else "tat",
                      nhu_cau=True, t_cd=0.0, t_xd_tiep=(cd.dong_chu_ky * (1.0 if nong else 0.5)) * 3600,
                      van_dt=False, quat=c["dung"], dien_tro=False, hg=False, Q=0.0, m=0.0, SH=0.0, x=1.0, mo=0.0,
                      Te=-30.0, h_ra=None, h5=None, h_txv=None, q_hx=0.0, t_vuot=None, xd_qua_tg=False, so_xd=0,
                      tg_xd=[], ly_do_xd=[], tg_lam_lanh=0.0, Q_hg=0.0)
    mn_chay, t_doi, so_kd, kd_gan = False, -1e4, 0, []
    lp_cat = False
    Te_hut = cd.T_mt - 8 if nong else cd.te_dong - 4
    Tc = cd.T_mt + 2
    T2 = cd.T_mt + 5
    ngap_kvr = 0.0
    hp_khoa, t_hp, td_den = False, -1e9, -1.0
    t_dung_lenh = None
    kq = None
    E_kwh = Q_kwh = E_bp = 0.0
    bd_truoc, ngap_tg = 0, 0.0
    su_kien, ghi = [], {}
    bat_dau_sc = False

    def sk(t, nhom, nd, muc="info"):
        su_kien.append((round(t), nhom, nd, muc))

    for buoc in range(N + 1):
        t = buoc * DT
        e = _hieu_luc(cd, t)
        if cd.su_co != "binh_thuong" and not bat_dau_sc and t >= cd.t_su_co * 3600:
            bat_dau_sc = True
            sk(t, "Sự cố", "Bắt đầu xuất hiện sự cố", "an")
        # ================= 1. Thermostat, xả đá =================
        for i, k in kho.items():
            c = cfg[i]
            ten = BUONG[i].ten
            if not c["dung"]:
                k.update(che_do="tat", van_dt=False, quat=False, dien_tro=False, hg=False)
                continue
            cu = k["che_do"]
            if k["che_do"] in ("lam_lanh", "dat"):
                if i == "dong" and t >= k["t_xd_tiep"]:
                    k.update(che_do="xa_da", t_cd=t)
                    k["t_xd_tiep"] += cd.dong_chu_ky * 3600
                    sk(t, ten, f"Bắt đầu xả đá bằng {'gas nóng' if cd.xa_da == 'gas_nong' else 'điện trở'} "
                               f"(đá bám ≈ {k['da'] * 1000:.0f} g)")
                else:
                    if k["T_kk"] >= c["dat"] + c["vs"]:
                        k["nhu_cau"] = True
                    elif k["T_kk"] <= c["dat"]:
                        k["nhu_cau"] = False
                    k["che_do"] = "lam_lanh" if k["nhu_cau"] else "dat"
            elif k["che_do"] == "xa_da":
                qua = t - k["t_cd"] >= cd.dong_xd_max * 60
                if k["T_dan"] >= cd.dong_kt or qua:
                    tg = (t - k["t_cd"]) / 60
                    k["tg_xd"].append(tg); k["so_xd"] += 1
                    k["xd_qua_tg"] = qua and k["T_dan"] < cd.dong_kt
                    k["ly_do_xd"].append("thời gian" if k["xd_qua_tg"] else "nhiệt độ")
                    if k["xd_qua_tg"]:
                        sk(t, ten, f"Kết thúc xả đá do QUÁ THỜI GIAN {tg:.0f} phút – dàn {k['T_dan']:.1f} °C", "alarm")
                    else:
                        sk(t, ten, f"Kết thúc xả đá: dàn đạt {k['T_dan']:.1f} °C sau {tg:.0f} phút")
                    k.update(che_do="nho_giot", t_cd=t)
            elif k["che_do"] == "nho_giot":
                if t - k["t_cd"] >= cd.dong_nho_giot * 60:
                    k.update(che_do="tre_quat" if cd.dong_tre_quat > 0 else "lam_lanh", t_cd=t, nhu_cau=True)
            elif k["che_do"] == "tre_quat":
                if k["T_dan"] <= cd.dong_t_quat or t - k["t_cd"] >= cd.dong_tre_quat * 60:
                    k.update(che_do="lam_lanh", t_cd=t, nhu_cau=True)
                    sk(t, ten, f"Quạt dàn lạnh chạy lại (dàn {k['T_dan']:.1f} °C)")
            if k["che_do"] != cu and {k["che_do"], cu} <= {"lam_lanh", "dat"}:
                if k["che_do"] == "lam_lanh":
                    sk(t, ten, f"Thermostat đóng ({k['T_kk']:.1f} °C ≥ {c['dat'] + c['vs']:.1f} °C): mở van điện từ")
                else:
                    sk(t, ten, f"Thermostat ngắt ({k['T_kk']:.1f} °C ≤ {c['dat']:.1f} °C): đóng van điện từ")
            lenh = k["che_do"] in ("lam_lanh", "tre_quat")
            k["van_dt"] = lenh and not (i == "dong" and e["van_dong_ket"])
            k["quat"] = k["che_do"] in ("lam_lanh", "dat") and not (i == "dong" and not e["quat_dong"])
            xd = k["che_do"] == "xa_da"
            k["dien_tro"] = xd and cd.xa_da == "dien_tro"
            k["hg"] = xd and cd.xa_da == "gas_nong"

        # ================= 2. Điều khiển máy nén =================
        hg = kho["dong"]["hg"]
        yeu_cau = any(k["van_dt"] for k in kho.values()) or hg
        if hp_khoa and bar_du(tc.p_sat(Tc)) < HP_DAT_LAI and t - t_hp >= 300:
            hp_khoa = False
            sk(t, "Bảo vệ", "Áp suất đẩy đã giảm: rơ-le HP tự phục hồi")
        if lp_cat and Te_hut > cd.te_dong:
            lp_cat = False
            if cd.dk_may_nen == "thermostat":
                sk(t, "Bảo vệ", f"Áp suất hút tăng ({Te_hut:.1f} °C bão hòa) – rơ-le LP đóng lại")
        khoa = hp_khoa or t < td_den or lp_cat
        if mn_chay:
            ly = None
            if cd.dk_may_nen == "thermostat" and not yeu_cau:
                if t_dung_lenh is None:
                    t_dung_lenh = t
                if t - t_dung_lenh >= T_PUMP_DOWN:
                    ly = "các buồng đã đạt nhiệt độ (rơ-le trung gian thermostat ngắt, hết thời gian hút cạn)"
            else:
                t_dung_lenh = None
            if Te_hut < cd.te_ngat:
                lp_cat = True
                ly = (f"rơ-le áp suất thấp ngắt ({Te_hut:.1f} °C bão hòa)" if cd.dk_may_nen == "thermostat"
                      else f"pump-down: áp suất hút đạt ngưỡng ngắt LP ({Te_hut:.1f} °C bão hòa)")
            if ly:
                mn_chay, t_doi, t_dung_lenh = False, t, None
                sk(t, "Máy nén", "Dừng – " + ly, "alarm" if "LP" in ly and cd.dk_may_nen == "thermostat" and yeu_cau else "info")
        else:
            muon = (yeu_cau if cd.dk_may_nen == "thermostat" else Te_hut > cd.te_dong)
            if muon and not khoa and t - t_doi >= T_DUNG_MIN:
                mn_chay, t_doi = True, t
                so_kd += 1; kd_gan.append(t)
                sk(t, "Máy nén", "Khởi động – " + ("có buồng gọi lạnh" if cd.dk_may_nen == "thermostat" else
                                                    f"áp suất hút vượt ngưỡng đóng LP ({Te_hut:.1f} °C)")
                   + (" / xả đá gas nóng" if hg else ""))
        quat_ngung = mn_chay and not e["quat_ngung_hong"]

        # ================= 3. Phía môi chất =================
        vao = {i: VaoDan(T_kk=k["T_kk"], quat=k["quat"], da=k["da"], mo_van_dt=k["van_dt"],
                         ro_van_dt=e["ro_mat"] if i == "mat" else 0.0, M_du=k["M_du"], sh_tinh=cd.sh_txv,
                         lech_bau=e["lech_bau"] if i == "dong" else 0.0, hx=cfg[i]["hx"])
               for i, k in kho.items()}
        W = 0.0
        if mn_chay:
            kq = giai_he(Tc, cd.T_mt, quat_ngung, e["ban_ngung"], vao, e["M_nap"], e["nghet"], cd.te_kvp, e["kvp_ket"],
                         cd.te_kvc, (not cd.kvc_bat) or e["kvc_ket"], cd.te_kvl, e["kvl_tiet"], ngap_kvr,
                         cd.phun_long, hg)
            # áp suất hút đáp ứng có quán tính (thể tích dàn + ống hút)
            Te_hut = kq["Te_hut"] + (Te_hut - kq["Te_hut"]) * math.exp(-DT / 25)
            W = kq["W"]
            # gas nóng xả đá: dàn đông làm dàn ngưng – nhiệt = điện năng vào môi chất + nhiệt các dàn đang làm lạnh
            Q_hg = 0.0
            if hg:
                Q_hg = min(0.85 * (W * (1 - TON_THAT_VO) + kq["dm"]["Q"]), UA_GAS_NONG * max(0.0, kq["Tc"] - kho["dong"]["T_dan"]))
            kho["dong"]["Q_hg"] = Q_hg
            Q_ng = max(0.0, kq["Q_ngung"] - Q_hg)
            eC = kq["eC_ngung"]                       # đã gồm phần dàn ngưng ngập do dư gas và do KVR
            Tc_eq = cd.T_mt + Q_ng / max(eC, 1e-3)
            # van KVR giữ áp suất ngưng tối thiểu: lỏng ngập dàn ngưng
            ng_can = ngap_can_cho_kvr(Q_ng, cd.T_mt, cd.tc_kvr, quat_ngung, e["ban_ngung"])
            ngap_kvr += (ng_can - ngap_kvr) * min(1.0, DT / 60)
            if ng_can > 0.01:
                Tc_eq = max(Tc_eq, cd.tc_kvr)
            Tc = Tc_eq + (Tc - Tc_eq) * math.exp(-DT * max(eC, 0.05) / C_NGUNG)
            T2 = kq["T2"] + (T2 - kq["T2"]) * math.exp(-DT / 60)
            for i, d in (("mat", kq["dm"]), ("dong", kq["dd"])):
                k = kho[i]
                k.update(Q=d["Q"], m=d["m"], SH=d["SH"], x=d["x"], mo=d["mo"], h_ra=d["h"], h5=d["h_ra"],
                         h_txv=d["h_txv"], q_hx=d["q_hx"], Te=kq["Te_mat"] if i == "mat" else kq["Te_dong"])
                if k["van_dt"]:
                    k["M_du"] = M_DAN_LANH[i]
                else:
                    ph = BUONG[i].p_dien_tro if k["dien_tro"] else 0.0
                    k["M_du"] = max(0.0, k["M_du"] - (d["m_du"] + 0.85 * ph / 200) * DT)
            if bar_du(kq["Pc"]) > HP_NGAT:
                mn_chay, t_doi, hp_khoa, t_hp = False, t, True, t
                sk(t, "Máy nén", f"Dừng – RƠ-LE ÁP SUẤT CAO tác động ({bar_du(kq['Pc']):.1f} bar)", "alarm")
            elif T2 > TD_NGAT:
                mn_chay, t_doi, td_den = False, t, t + 900
                sk(t, "Máy nén", f"Dừng – BẢO VỆ NHIỆT ĐỘ ĐẦU ĐẨY ({T2:.0f} °C)", "alarm")
        else:
            ngap_kvr *= math.exp(-DT / 300)
            muc_tieu, tau = cd.te_ngat - 4, 1200.0
            for i, k in kho.items():
                nguon = k["van_dt"] or (i == "mat" and e["ro_mat"] > 0)
                if nguon:
                    tm = k["T_kk"] - 3
                    if tm > muc_tieu:
                        muc_tieu, tau = tm, 40.0 if k["van_dt"] else 60 / e["ro_mat"]
            if not any(k["van_dt"] for k in kho.values()):
                tm = min(cd.T_mt, min(k["T_kk"] for k in kho.values()) + 2)    # cân bằng áp chậm qua van
                if tm > muc_tieu:
                    muc_tieu, tau = tm, 1800.0
            Te_hut = muc_tieu + (Te_hut - muc_tieu) * math.exp(-DT / tau)
            Tc = cd.T_mt + (Tc - cd.T_mt) * math.exp(-DT * eC_ngung(False, 0.0) / C_NGUNG)
            T2 = cd.T_mt + (T2 - cd.T_mt) * math.exp(-DT / 900)
            for i, k in kho.items():
                k.update(Q=0.0, m=0.0, mo=0.0, Q_hg=0.0)
                k["Te"] = (max(Te_hut, cd.te_kvp) if i == "mat" and not e["kvp_ket"] else Te_hut) + (1 if i == "dong" else 0)
                if k["van_dt"]:
                    k["M_du"] = M_DAN_LANH[i]

        # ================= 4. Động học buồng =================
        for i, k in kho.items():
            p = BUONG[i]
            c = cfg[i]
            P_h = p.p_dien_tro if k["dien_tro"] else 0.0
            P_tai = c["tai"] if c["dung"] else 0.0
            dang = k["Q"] > 0.01 and k["van_dt"]
            UA_kk = p.UA_dan / (1 + k["da"] / p.M_nua) * (1.0 if k["quat"] else 0.06)
            Q_vao_dan = 0.85 * P_h + k["Q_hg"]
            if dang:
                T_dan_moi = k["Te"] + 1.5
                Q_kk = -k["Q"]
                if k["Te"] < -1 and k["quat"]:
                    k["da"] += p.am * min(2.0, k["Q"] / p.q_dm) * DT / 3600
            else:
                T_eq = k["T_kk"] + (Q_vao_dan - k["Q"]) / UA_kk      # k["Q"] > 0: lỏng còn sót bay hơi
                T_dan_moi = T_eq + (k["T_dan"] - T_eq) * math.exp(-DT * UA_kk / p.C_dan)
                if k["Q"] > 0:
                    T_dan_moi = max(T_dan_moi, k["Te"])
                if T_dan_moi > 0 and k["da"] > 0:
                    thua = (T_dan_moi - max(0.0, k["T_dan"])) * p.C_dan if k["T_dan"] >= 0 else T_dan_moi * p.C_dan
                    tan = thua / 334
                    if tan >= k["da"]:
                        T_dan_moi = (tan - k["da"]) * 334 / p.C_dan
                        k["da"] = 0.0
                    else:
                        k["da"] -= tan
                        T_dan_moi = 0.0
                Q_kk = UA_kk * (k["T_dan"] - k["T_kk"])
            k["T_dan"] = T_dan_moi
            q_quat = p.q_quat if k["quat"] else 0.0
            dQ = (p.UA_vo * (cd.T_mt - k["T_kk"]) + P_tai + q_quat + Q_kk + 0.15 * P_h
                  + p.UA_hang * (k["T_hang"] - k["T_kk"]))
            k["T_kk"] += dQ * DT / p.C_kk
            k["T_hang"] += p.UA_hang * (k["T_kk"] - k["T_hang"]) * DT / p.C_hang
            if k["van_dt"]:
                k["tg_lam_lanh"] += DT

        E_kwh += W * DT / 3600
        Q_kwh += (kho["mat"]["Q"] + kho["dong"]["Q"]) * DT / 3600
        if mn_chay and kq is not None:
            E_bp += W * min(1.0, kq["m_bp"] / max(kq["m"], 1e-9)) * DT / 3600

        # ================= 5. Báo động =================
        bd = 0
        on = mn_chay and kq is not None
        if hp_khoa:
            bd |= 1 << BIT["HP"]
        if lp_cat and cd.dk_may_nen == "thermostat":
            bd |= 1 << BIT["LP"]
        if t < td_den:
            bd |= 1 << BIT["TD"]
        am = on and (kq["x_hut"] < 0.97 or any(kho[i]["van_dt"] and kho[i]["Q"] > 0.01 and kho[i]["x"] < 0.995
                                               for i in kho))
        ngap_tg = ngap_tg + DT if am else 0.0
        if ngap_tg >= 60:
            bd |= 1 << BIT["NGAP"]
        if on and kq["x_vao"] > 0.01:
            bd |= 1 << BIT["BOT"]
        if on and kq["muc_bc"] <= 0.0 and kq["x_vao"] > 0:
            bd |= 1 << BIT["BC_CAN"]
        if on and T2 > 120:
            bd |= 1 << BIT["T2_CAO"]
        for i, key in (("mat", "MAT_CAO"), ("dong", "DONG_CAO")):
            k, c = kho[i], cfg[i]
            if not c["dung"]:
                continue
            if k["T_kk"] > c["dat"] + c["vs"] + 4 and k["che_do"] not in ("xa_da", "nho_giot", "tre_quat"):
                k["t_vuot"] = t if k["t_vuot"] is None else k["t_vuot"]
                if t - k["t_vuot"] >= 2400:
                    bd |= 1 << BIT[key]
            else:
                k["t_vuot"] = None
        if dung_mat and kho["mat"]["T_kk"] < -1.0:
            bd |= 1 << BIT["MAT_THAP"]
        if kho["dong"]["xd_qua_tg"]:
            bd |= 1 << BIT["XD_DONG"]
        kd_gan = [x for x in kd_gan if t - x < 3600]
        if t >= 3600 and len(kd_gan) > 10:
            bd |= 1 << BIT["KD_NHIEU"]
        if bd != bd_truoc:
            for b, (_, ten_bd) in enumerate(BAO_DONG):
                if bd & (1 << b) and not bd_truoc & (1 << b):
                    sk(t, "Báo động", "⚠ " + ten_bd, "alarm")
                elif bd_truoc & (1 << b) and not bd & (1 << b):
                    sk(t, "Báo động", "Hết báo động: " + ten_bd)
            bd_truoc = bd

        # ================= 6. Ghi =================
        if buoc % buoc_ghi == 0:
            _tb(ghi, "t", t)
            for i, k in kho.items():
                s = "m" if i == "mat" else "d"
                chay_dan = on and k["Q"] > 0.01
                _tb(ghi, f"T_kk_{s}", round(k["T_kk"], 2))
                _tb(ghi, f"T_hang_{s}", round(k["T_hang"], 2))
                _tb(ghi, f"T_dan_{s}", round(k["T_dan"], 1))
                _tb(ghi, f"Te_{s}", round(k["Te"], 1))
                _tb(ghi, f"SH_{s}", round(k["SH"], 1) if chay_dan and k["van_dt"] else None)
                _tb(ghi, f"x_{s}", round(k["x"], 3))
                _tb(ghi, f"Q_{s}", round(k["Q"], 3))
                _tb(ghi, f"m_{s}", round(k["m"], 5))
                rho_l = tc.rho_l(kq["T_long"]) if on else 1100.0
                _tb(ghi, f"V_{s}", round(k["m"] / rho_l * 3.6e6, 1) if chay_dan and k["van_dt"] else 0.0)
                _tb(ghi, f"mo_{s}", round(k["mo"], 0))
                _tb(ghi, f"da_{s}", round(k["da"] * 1000, 0))
                _tb(ghi, f"cd_{s}", CHE_DO_MA[k["che_do"]])
                _tb(ghi, f"van_{s}", int(k["van_dt"]))
                _tb(ghi, f"quat_{s}", int(k["quat"]))
                _tb(ghi, f"dt_{s}", int(k["dien_tro"]))
                _tb(ghi, f"h_{s}", round(k["h_ra"], 1) if chay_dan and k["h_ra"] else None)     # sau hồi nhiệt
                _tb(ghi, f"h5_{s}", round(k["h5"], 1) if chay_dan and k["h5"] else None)       # ra dàn
                _tb(ghi, f"h3b_{s}", round(k["h_txv"], 1) if chay_dan and k["h_txv"] else None)  # vào TXV
                _tb(ghi, f"qhx_{s}", round(k["q_hx"], 1) if chay_dan else 0.0)
                _tb(ghi, f"Qhg_{s}", round(k["Q_hg"], 3))
            _tb(ghi, "hg", int(kho["dong"]["hg"]))
            _tb(ghi, "Te_hut", round(Te_hut, 2))
            _tb(ghi, "Te_mn", round(kq["Te_mn"], 2) if on else round(Te_hut, 2))
            _tb(ghi, "Tc", round(Tc, 2))
            _tb(ghi, "P_hut", round(bar_du(tc.p_sat(Te_hut)), 3))
            _tb(ghi, "P_mn", round(bar_du(tc.p_sat(kq["Te_mn"])), 3) if on else round(bar_du(tc.p_sat(Te_hut)), 3))
            _tb(ghi, "P_day", round(bar_du(tc.p_sat(Tc)), 3))
            _tb(ghi, "P_mat", round(bar_du(tc.p_sat(kho["mat"]["Te"])), 3))
            _tb(ghi, "P_dong", round(bar_du(tc.p_sat(kho["dong"]["Te"])), 3))
            _tb(ghi, "T_hut", round(kq["T_hut"], 1) if on else None)
            _tb(ghi, "T_day", round(T2, 1))
            _tb(ghi, "T_long", round(kq["T_long"], 1) if on else None)
            _tb(ghi, "SC", round(kq["SC"], 1) if on else None)
            _tb(ghi, "x_vao", round(kq["x_vao"], 3) if on else 0)
            _tb(ghi, "x_hut", round(min(kq["x_hut"], 1.0), 3) if on else 1)
            _tb(ghi, "muc_bc", round(kq["muc_bc"], 0) if kq is not None else 40)
            _tb(ghi, "ngap", round(kq["ngap"], 2) if kq is not None else 0)
            _tb(ghi, "ngap_kvr", round(ngap_kvr, 2))
            _tb(ghi, "h1", round(kq["h1"], 1) if on else None)
            _tb(ghi, "h2", round(kq["h2"], 1) if on else None)
            _tb(ghi, "h3", round(kq["hin"], 1) if on else None)
            _tb(ghi, "hdan", round(kq["h_dan"], 1) if on else None)
            _tb(ghi, "m", round(kq["m"], 5) if on else 0)
            _tb(ghi, "m_bp", round(kq["m_bp"], 5) if on else 0)
            _tb(ghi, "m_inj", round(kq["m_inj"], 5) if on else 0)
            _tb(ghi, "kvc", round(100 * kq["m_bp"] / M_KVC_MAX, 0) if on else 0)
            _tb(ghi, "W", round(W, 3))
            _tb(ghi, "I", round(W / (1.732 * 0.40 * 0.80), 2) if W > 0 else 0.0)
            _tb(ghi, "Q_ngung", round(kq["Q_ngung"], 3) if on else 0)
            Ql = kho["mat"]["Q"] + kho["dong"]["Q"]
            _tb(ghi, "COP", round(Ql / W, 2) if W > 0.05 else None)
            _tb(ghi, "quat_ngung", int(quat_ngung))
            _tb(ghi, "mn", 1 if mn_chay else (2 if hp_khoa or t < td_den or (lp_cat and cd.dk_may_nen == "thermostat")
                                               else 0))
            _tb(ghi, "kd", so_kd)
            _tb(ghi, "bd", bd)
            _tb(ghi, "hp", int(hp_khoa))
    tk = dict(E_kwh=E_kwh, Q_kwh=Q_kwh, COP=Q_kwh / E_kwh if E_kwh > 0 else None, so_kd=so_kd, E_bp=E_bp,
              buong={i: dict(so_xd=k["so_xd"], tg_xd=k["tg_xd"], ly_do_xd=k["ly_do_xd"],
                             ty_le=k["tg_lam_lanh"] / max(1.0, N * DT)) for i, k in kho.items()})
    return dict(ghi=ghi, su_kien=su_kien, thong_ke=tk, kc_ghi=kc_ghi, cai_dat=cd, DT=DT)
