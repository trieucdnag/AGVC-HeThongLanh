"""Mô phỏng theo thời gian hệ thống điều hòa trung tâm dùng chiller hấp thụ LiBr hai cấp gia nhiệt bằng hơi.

Mỗi bước 20 s:
  1. Lịch vận hành và máy trạng thái chiller (tắt – khởi động – chạy – chờ tải – pha loãng – dừng sự cố – mất điện).
  2. Điều khiển: van hơi (PI theo nhiệt độ nước lạnh ra, tăng tải mềm, giới hạn áp suất HTG, chống kết tinh),
     biến tần bơm dung dịch, quạt tháp giải nhiệt, bình xả khí và bơm chân không.
  3. Giải chu trình hấp thụ tựa ổn định.
  4. Động học: vòng nước lạnh (tải tòa nhà), vòng nước giải nhiệt (tháp), nhiệt dung HTG, khí không ngưng,
     kết tinh dung dịch.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, replace

import numpy as np

from . import tinh_chat as tc
from .mo_hinh import TB, DieuKien, giai, C_LANH, C_GN, P_HOI_DM, t_hoi, Q_DM

DT = 20.0
TAU_HTG = 300.0                 # s, quán tính nhiệt bình sinh hơi cao áp
C_VONG_LANH = 60 * 4186.0       # kJ/K, 60 m³ nước trong vòng nước lạnh
C_VONG_GN = 35 * 4186.0         # kJ/K, bể tháp + đường ống giải nhiệt
NTU_THAP = 0.75                 # tháp giải nhiệt ở tốc độ quạt 100 %
Q_VAN_MAX = 1.20 * TB.Q_htg     # kW, năng suất van hơi mở 100 % ở 8 bar
T_TANG_TAI = 20 * 60            # s, tăng tải mềm 0 → 100 %
T_PHA_LOANG = 15 * 60           # s
P_HTG_GH = 98.0                 # kPa, bắt đầu giới hạn van hơi
P_HTG_NGAT = 103.0              # kPa, ngắt
T_HTG_GH = 165.0
DU_TRU_KT_GH = 6.0              # K, bắt đầu giới hạn chống kết tinh
P_BINH_XA_DAY = 10.0            # kPa, bình chứa khí xả đầy
M_DD_BINH = 1500.0              # kg dung dịch trong các bình sinh hơi và LTHX
DIEN = dict(bom_lanh=30.0, bom_gn=37.0, bom_dd=5.5, bom_mc=1.5, quat_thap=15.0, bom_ck=0.75, dieu_khien=0.5)

TRANG_THAI = ["TẮT", "KHỞI ĐỘNG", "CHẠY", "CHỜ TẢI", "PHA LOÃNG", "DỪNG SỰ CỐ", "MẤT ĐIỆN"]
TAT, KHOI_DONG, CHAY, CHO_TAI, PHA_LOANG, DUNG_SC, MAT_DIEN = range(7)

BAO_DONG = [
    ("P_HTG", "Áp suất bình sinh hơi cao áp cao – đang giới hạn van hơi"),
    ("HTG_NGAT", "Áp suất bình sinh hơi cao áp vượt ngưỡng – ngắt máy"),
    ("KT_GAN", "Dự trữ kết tinh thấp – đang giới hạn công suất"),
    ("KT", "KẾT TINH dung dịch – ống tràn J hoạt động"),
    ("NCG", "Khí không ngưng tích tụ – hiệu quả hấp thụ giảm"),
    ("BINH_XA", "Bình chứa khí xả đầy – cần chạy bơm chân không"),
    ("LANH_THAP", "Nước lạnh ra thấp – bảo vệ chống đóng băng"),
    ("LANH_CAO", "Không đạt nhiệt độ nước lạnh"),
    ("GN_CAO", "Nước giải nhiệt vào cao (> 34 °C)"),
    ("TIEP_CAN", "Chênh nhiệt độ bình bay hơi lớn (nước lạnh ra – môi chất)"),
    ("MAT_DIEN", "Mất điện – máy dừng không pha loãng"),
    ("HOI_THAP", "Áp suất hơi cấp thấp"),
]
BIT = {k: i for i, (k, _) in enumerate(BAO_DONG)}

# phụ tải tòa nhà theo giờ (tỉ lệ phụ tải đỉnh)
_GIO = np.arange(0, 25)
_TAI = np.array([0.18, 0.16, 0.15, 0.15, 0.15, 0.18, 0.35, 0.60, 0.72, 0.80, 0.86, 0.90, 0.92, 0.96, 1.00,
                 1.00, 0.97, 0.92, 0.82, 0.70, 0.60, 0.48, 0.32, 0.22, 0.18])


@dataclass(frozen=True)
class CaiDat:
    thoi_gian: float = 24.0
    gio_bat: float = 6.0
    gio_tat: float = 22.0
    chay_lien_tuc: bool = False
    t_dat: float = 7.0
    tai_max: float = 90.0               # % năng suất định mức ở giờ cao điểm
    t_uot: float = 27.0                 # °C nhiệt độ bầu ướt cao nhất trong ngày
    bien_do_uot: float = 3.0
    t_phong_may: float = 28.0
    p_hoi: float = 8.0                  # bar dư
    gn_dat: float = 30.0                # nhiệt độ nước giải nhiệt vào máy đặt
    chong_kt: bool = True
    bom_ck_tu_dong: bool = True
    su_co: str = "binh_thuong"
    muc: float = 0.0
    t_su_co: float = 9.0


def phu_tai(cd: CaiDat, t: float) -> float:
    h = (t / 3600) % 24
    return cd.tai_max / 100 * Q_DM * float(np.interp(h, _GIO, _TAI))


def bau_uot(cd: CaiDat, t: float) -> float:
    h = (t / 3600) % 24
    return cd.t_uot - cd.bien_do_uot * (1 - math.cos(2 * math.pi * (h - 15) / 24)) / 2


def lich_chay(cd: CaiDat, t: float) -> bool:
    if cd.chay_lien_tuc:
        return True
    h = (t / 3600) % 24
    return cd.gio_bat <= h < cd.gio_tat


def _su_co(cd: CaiDat, t: float) -> dict:
    e = dict(p_hoi=cd.p_hoi, k_htg=1.0, van_ket=None, ro_khi=0.003, purge=True, k_ban=1.0, quat_hong=False,
             k_gn=1.0, k_dd=1.0, k_mc=1.0, k_hoat_tinh=1.0, X_mc=0.0, mat_dien=False)
    t0 = cd.t_su_co * 3600
    if cd.su_co == "binh_thuong" or t < t0:
        return e
    k, m, dt = cd.su_co, cd.muc, t - t0
    a10, a60 = min(1.0, dt / 600), min(1.0, dt / 3600)
    if k == "thieu_hoi":
        e["p_hoi"] = cd.p_hoi - (cd.p_hoi - m) * a10
    elif k == "bay_hoi":
        e["k_htg"] = 1 - m / 100 * a60
    elif k == "van_hoi_ket":
        e["van_ket"] = m / 100
    elif k == "lot_khi":
        e["ro_khi"] = m
    elif k == "purge_hong":
        e["purge"] = False
        e["ro_khi"] = 0.01
    elif k == "ban_gn":
        e["k_ban"] = 1 - m / 100
    elif k == "quat_thap":
        e["quat_hong"] = True
    elif k == "thieu_nuoc_gn":
        e["k_gn"] = m / 100
    elif k == "bom_dd":
        e["k_dd"] = m / 100
    elif k == "bom_mc":
        e["k_mc"] = 0.30
    elif k == "hoat_tinh":
        e["k_hoat_tinh"] = 1 - (1 - 0.45) * a60
    elif k == "nhiem_mc":
        e["X_mc"] = m * a60
    elif k == "mat_dien":
        e["mat_dien"] = dt < m * 3600
    return e


def mo_phong(cd: CaiDat) -> dict:
    N = int(cd.thoi_gian * 3600 / DT)
    kc_ghi = 60 if cd.thoi_gian <= 24 else 120
    buoc_ghi = int(kc_ghi / DT)

    # ---------------- trạng thái ban đầu (0 giờ: máy tắt) ----------------
    tt = TAT
    t_tt = 0.0
    T_lanh = 13.0               # nhiệt độ nước lạnh hồi (vòng nước lạnh)
    T_gn = bau_uot(cd, 0) + 3   # nhiệt độ nước giải nhiệt trong bể tháp
    Q_eff = 0.0
    u = 0.0                     # độ mở van hơi
    u_tang = 0.0                # giới hạn tăng tải mềm
    quat = 0.0
    p_ncg = 0.004               # kPa, khí không ngưng trong bình hấp thụ
    P_binh = 1.0                # kPa, bình chứa khí xả
    bom_ck = False
    B = 0.0                     # mức kết tinh chặn LTHX (0–1)
    X_nghi, T_nghi = 57.0, cd.t_phong_may   # dung dịch đặc trong LTHX khi máy nghỉ
    z = None
    kq = None
    Xw_cuoi = 56.0
    T_g1 = 120.0
    lanh_cao_tg = 0.0
    sai_truoc = 0.0
    t_bat_dau = 0.0
    ly_do_ngat = ""
    tre_reset = 0.0
    bd_truoc = 0
    su_kien, ghi = [], {}
    tong = dict(hoi_kg=0.0, Q_kwh=0.0, Q_in_kwh=0.0, dien_kwh=0.0, gio_chay=0.0, so_kd=0, so_pha_loang=0)
    bat_dau_sc = False

    def sk(t, nhom, nd, muc="info"):
        su_kien.append((round(t), nhom, nd, muc))

    def doi_tt(t, moi, ly_do, muc="info"):
        nonlocal tt, t_tt
        if moi != tt:
            sk(t, "Chiller", f"{TRANG_THAI[tt]} → {TRANG_THAI[moi]}: {ly_do}", muc)
            tt, t_tt = moi, t

    def ghi_(k, v):
        ghi.setdefault(k, []).append(v)

    for buoc in range(N + 1):
        t = buoc * DT
        e = _su_co(cd, t)
        if cd.su_co != "binh_thuong" and not bat_dau_sc and t >= cd.t_su_co * 3600:
            bat_dau_sc = True
            sk(t, "Sự cố", "Bắt đầu xuất hiện sự cố", "an")
        Load = phu_tai(cd, t)
        wb = bau_uot(cd, t)
        yeu_cau = lich_chay(cd, t)

        # ================= 1. Máy trạng thái =================
        if e["mat_dien"]:
            if tt != MAT_DIEN:
                doi_tt(t, MAT_DIEN, "MẤT ĐIỆN – mọi bơm dừng, KHÔNG chạy pha loãng", "alarm")
                # nhiệt tích trong HTG tiếp tục làm bay hơi dung dịch đứng yên → dung dịch đặc thêm
                m_bay = 0.5 * Q_eff * TAU_HTG / 2300
                if m_bay > 1:
                    X_cu = X_nghi
                    X_nghi = X_nghi * M_DD_BINH / (M_DD_BINH - m_bay)
                    sk(t, "Kết tinh", f"Nhiệt tích trong HTG làm bay hơi thêm ≈ {m_bay:.0f} kg nước: dung dịch đặc "
                                      f"{X_cu:.1f} → {X_nghi:.1f} % (nhiệt độ kết tinh {tc.t_ket_tinh(X_nghi):.0f} °C)", "alarm")
        elif tt == MAT_DIEN:
            doi_tt(t, TAT, "có điện trở lại")
        if tt == TAT and yeu_cau and t >= tre_reset:
            doi_tt(t, KHOI_DONG, "đến giờ vận hành theo lịch" if not cd.chay_lien_tuc else "lệnh chạy")
            tong["so_kd"] += 1
            u_tang = 0.0
            t_bat_dau = t
        elif tt in (KHOI_DONG, CHAY, CHO_TAI) and not yeu_cau:
            doi_tt(t, PHA_LOANG, "hết giờ vận hành – đóng van hơi, chạy pha loãng dung dịch")
            tong["so_pha_loang"] += 1
        elif tt == KHOI_DONG and t - t_tt >= 180:
            doi_tt(t, CHAY, "đã xác nhận lưu lượng nước lạnh, nước giải nhiệt – bơm dung dịch, bơm môi chất chạy, mở van hơi tăng tải mềm")
        elif tt == PHA_LOANG and (t - t_tt >= T_PHA_LOANG):
            doi_tt(t, TAT if not tre_reset > t else DUNG_SC, "kết thúc pha loãng – dừng bơm dung dịch, bơm môi chất")
        elif tt == DUNG_SC and t >= tre_reset:
            doi_tt(t, TAT, "tự phục hồi sau dừng sự cố")

        bom_chay = tt in (KHOI_DONG, CHAY, CHO_TAI, PHA_LOANG, DUNG_SC) and tt != MAT_DIEN
        bom_nuoc = tt in (KHOI_DONG, CHAY, CHO_TAI, PHA_LOANG)
        bom_dd_chay = tt in (CHAY, CHO_TAI, PHA_LOANG)
        bom_mc_chay = tt in (CHAY, CHO_TAI, PHA_LOANG)

        # ================= 2. Điều khiển van hơi =================
        T_ra_do = kq["T_lanh_ra"] if kq is not None and bom_dd_chay else T_lanh
        gioi_han = []
        if tt == CHAY:
            u_tang = min(1.0, u_tang + DT / T_TANG_TAI)
            sai = T_ra_do - cd.t_dat
            u += 0.08 * sai * DT / 240 + 0.15 * (sai - sai_truoc)      # PI dạng vận tốc
            sai_truoc = sai
            u = min(max(u, 0.0), 1.0)
            if u > u_tang:
                u = u_tang
                gioi_han.append("tăng tải mềm")
            if kq is not None:
                if kq["P_htg"] > P_HTG_GH or kq["T_g1"] > T_HTG_GH:
                    u = max(0.0, u - 0.03)
                    gioi_han.append("áp suất HTG")
                if cd.chong_kt and kq["du_tru_kt"] < DU_TRU_KT_GH and B <= 0.05:
                    u = max(0.0, u - 0.03 * (DU_TRU_KT_GH - kq["du_tru_kt"]))
                    gioi_han.append("chống kết tinh")
            if B > 0.05:
                # phá kết tinh: giữ công suất vừa phải, dung dịch đặc nóng tràn ống J làm tan tinh thể trong LTHX
                u = min(max(u, 0.35), 0.5, u_tang)
                gioi_han.append("phá kết tinh")
            # chờ tải khi nước lạnh quá thấp
            if T_ra_do < cd.t_dat - 1.5 and u < 0.12:
                doi_tt(t, CHO_TAI, f"nước lạnh ra {T_ra_do:.1f} °C thấp hơn đặt 1,5 K ở tải nhỏ nhất – đóng van hơi")
                u = 0.0
        elif tt == CHO_TAI:
            u = 0.0
            if T_lanh > cd.t_dat + 1.0:
                doi_tt(t, CHAY, f"nước lạnh hồi {T_lanh:.1f} °C > đặt + 1 K – mở lại van hơi")
                u_tang = 0.15
        else:
            u = 0.0
        if e["van_ket"] is not None and tt not in (MAT_DIEN,):
            u_thuc = e["van_ket"]          # van hơi kẹt: không theo lệnh điều khiển
        else:
            u_thuc = u

        # nhiệt cấp vào HTG
        T_hoi_bh = t_hoi(e["p_hoi"])
        if u_thuc > 0 and tt not in (MAT_DIEN, TAT):
            Q_van = u_thuc * Q_VAN_MAX * (e["p_hoi"] + 1.01325) / (P_HOI_DM + 1.01325)
            Q_be_mat = TB.UA_htg * e["k_htg"] * max(0.0, T_hoi_bh - T_g1)
            Q_cap = min(Q_van, Q_be_mat)
        else:
            Q_cap = 0.0
        Q_eff += (Q_cap - Q_eff) * (1 - math.exp(-DT / TAU_HTG))
        hoi_kg_h = Q_cap / tc.r_hoa_hoi(T_hoi_bh) * 3600

        # ================= 3. Quạt tháp giải nhiệt =================
        if bom_nuoc:
            sai_gn = T_gn - cd.gn_dat
            quat = min(1.0, max(0.0, quat + 0.10 * sai_gn * DT / 60))
            if T_gn < cd.gn_dat - 4:
                quat = 0.0
        else:
            quat = 0.0
        quat_thuc = 0.0 if e["quat_hong"] else quat

        # ================= 4. Khí không ngưng =================
        k_purge = (1 / 5400) if (e["purge"] and bom_dd_chay) else 0.0
        rut = p_ncg * k_purge * DT
        p_ncg += e["ro_khi"] * DT / 3600 - rut
        P_binh += rut * 60
        if cd.bom_ck_tu_dong and P_binh > P_BINH_XA_DAY and not bom_ck:
            bom_ck = True
            sk(t, "Xả khí", f"Bình chứa khí xả {P_binh:.1f} kPa – bơm chân không tự chạy")
        if bom_ck:
            P_binh -= 40 * DT / 3600
            if P_binh <= 1.0:
                P_binh, bom_ck = 1.0, False
                sk(t, "Xả khí", "Bơm chân không dừng – bình chứa khí xả đã rút về 1 kPa")
        p_ncg = max(p_ncg, 0.0)

        # ================= 5. Chu trình =================
        C_gn = C_GN * e["k_gn"] if bom_nuoc else 0.0
        k_ht = e["k_ban"] * e["k_hoat_tinh"] / (1 + p_ncg / 0.12)
        k_ng = e["k_ban"] / (1 + p_ncg / 0.6)
        dT_ncg = min(4.0, 8 * p_ncg)
        m_dd = TB.m_dd * min(1.05, max(0.4, 0.4 + 0.6 * Q_eff / TB.Q_htg)) * e["k_dd"]
        chay_ct = bom_dd_chay and bom_nuoc and Q_eff > 0.04 * TB.Q_htg
        if chay_ct:
            dk = DieuKien(Q_in=Q_eff, m_dd=m_dd, T_lanh_vao=T_lanh, C_lanh=C_LANH, T_gn_vao=T_gn, C_gn=C_gn,
                          k_bh=e["k_mc"], k_ht=k_ht, k_ng=k_ng, dT_ncg=dT_ncg, X_mc=e["X_mc"],
                          k_lthx=max(0.05, 1 - B), tran_j=0.8 * B)
            kq_moi, z_moi = giai(TB, dk, z)
            if kq_moi is not None:
                kq, z = kq_moi, z_moi
            else:
                # không có trạng thái làm việc ổn định (dung dịch quá đặc): giảm van hơi, coi như không sinh lạnh
                chay_ct = False
                u = max(0.0, u - 0.05)
                kq, z = None, None
        if not chay_ct:
            kq = None
        else:
            Xw_cuoi = kq["Xw"]
        if chay_ct and kq is not None:
            Q_e = kq["Q_e"]
            Q_thai = kq["Q_a"] + kq["Q_c"]
            T_g1 = kq["T_g1"]
            T_ra = kq["T_lanh_ra"]
            T_gn_ra = kq["T_gn_ra"]
        else:
            Q_e = 0.0
            Q_thai = 0.0
            T_g1 = T_g1 + (cd.t_phong_may + 20 - T_g1) * (1 - math.exp(-DT / 3600)) if Q_eff < 1 else T_g1
            T_ra = T_lanh
            T_gn_ra = T_gn
            if not bom_dd_chay:
                z = None

        # ================= 6. Bảo vệ =================
        if tt in (CHAY, CHO_TAI) and kq is not None and chay_ct:
            if kq["P_htg"] > P_HTG_NGAT:
                tre_reset = t + 1800
                ly_do_ngat = "HTG"
                doi_tt(t, PHA_LOANG, f"ÁP SUẤT HTG {kq['P_htg']:.0f} kPa VƯỢT NGƯỠNG – ngắt van hơi, pha loãng", "alarm")
            elif T_gn > 38.0:
                tre_reset = t + 1800
                ly_do_ngat = "GN"
                doi_tt(t, PHA_LOANG, f"NƯỚC GIẢI NHIỆT VÀO {T_gn:.1f} °C QUÁ CAO – ngắt van hơi, pha loãng", "alarm")
            elif T_ra < 3.0 or kq["Te"] < 1.0:
                tre_reset = t + 1200
                ly_do_ngat = "LANH"
                doi_tt(t, PHA_LOANG, f"NƯỚC LẠNH RA {T_ra:.1f} °C QUÁ THẤP – bảo vệ chống đóng băng, pha loãng", "alarm")

        # ================= 7. Kết tinh =================
        if chay_ct and kq is not None:
            X_nghi, T_nghi = kq["Xs"], kq["T_s2"]
            du_tru = kq["du_tru_kt"]
            if du_tru < -2.0:          # cần quá bão hòa khoảng 2 K mới tạo mầm tinh thể
                B = min(1.0, B + (-du_tru - 2.0) / 8 * DT / 600)
            elif B > 0:
                B = max(0.0, B - (Q_eff / TB.Q_htg) * DT / 2400)
                if B == 0:
                    sk(t, "Kết tinh", "Đã phá xong kết tinh – LTHX thông, máy trở lại điều khiển bình thường")
        elif tt == PHA_LOANG and bom_dd_chay:
            X_dich = Xw_cuoi - 0.8
            X_nghi += (X_dich - X_nghi) * (1 - math.exp(-DT / 240))
            T_nghi += (35 - T_nghi) * (1 - math.exp(-DT / 600))
        else:
            T_nghi += (cd.t_phong_may - T_nghi) * (1 - math.exp(-DT / 2700))
        if not chay_ct:
            du_tru_nghi = T_nghi - tc.t_ket_tinh(X_nghi)
            if du_tru_nghi < -2.0 and B < 1:
                B_cu = B
                B = min(1.0, B + (-du_tru_nghi - 2.0) / 5 * DT / 900)
                if B_cu == 0:
                    sk(t, "Kết tinh", f"Dung dịch đặc {X_nghi:.1f} % nguội tới {T_nghi:.1f} °C < nhiệt độ kết tinh "
                                      f"{tc.t_ket_tinh(X_nghi):.1f} °C – bắt đầu kết tinh trong LTHX", "alarm")

        # ================= 8. Động học vòng nước =================
        if bom_nuoc:
            # AHU không lấy được nhiều nhiệt khi nước lạnh ấm (gió hồi ≈ 26 °C)
            Load = Load * min(1.0, max(0.0, (26.0 - T_lanh) / 14.0))
            T_lanh += (Load - Q_e) * DT / C_VONG_LANH
            T_ra_thap = T_gn_ra - (1 - math.exp(-NTU_THAP * (0.15 + 0.85 * quat_thuc ** 0.6) / max(e["k_gn"], 0.3) ** 0.4)) * (T_gn_ra - wb)
            T_gn += C_gn * (T_ra_thap - T_gn) * DT / C_VONG_GN
        else:
            T_lanh += Load * 0.12 * DT / C_VONG_LANH        # AHU dừng: chỉ còn nhiệt xâm nhập đường ống
            T_gn += (wb + 2 - T_gn) * (1 - math.exp(-DT / 7200))

        # ================= 9. Tổng hợp =================
        if chay_ct:
            tong["gio_chay"] += DT / 3600
        tong["hoi_kg"] += hoi_kg_h * DT / 3600
        tong["Q_kwh"] += Q_e * DT / 3600
        tong["Q_in_kwh"] += Q_cap * DT / 3600
        P_dien = 0.0
        if bom_nuoc:
            P_dien += DIEN["bom_lanh"] + DIEN["bom_gn"] * e["k_gn"] + DIEN["quat_thap"] * quat_thuc ** 3
        if bom_dd_chay:
            P_dien += DIEN["bom_dd"] * (m_dd / TB.m_dd) ** 2 + DIEN["bom_mc"] * (e["k_mc"] > 0.5)
        if bom_ck:
            P_dien += DIEN["bom_ck"]
        P_dien += DIEN["dieu_khien"] if tt != MAT_DIEN else 0
        tong["dien_kwh"] += P_dien * DT / 3600

        # ================= 10. Báo động =================
        bd = 0
        if "áp suất HTG" in gioi_han:
            bd |= 1 << BIT["P_HTG"]
        if tre_reset > t and tt in (PHA_LOANG, DUNG_SC, TAT) and ly_do_ngat == "HTG":
            bd |= 1 << BIT["HTG_NGAT"]
        if chay_ct and kq is not None and kq["du_tru_kt"] < DU_TRU_KT_GH:
            bd |= 1 << BIT["KT_GAN"]
        if B > 0.02:
            bd |= 1 << BIT["KT"]
        if p_ncg > 0.05:
            bd |= 1 << BIT["NCG"]
        if P_binh > P_BINH_XA_DAY:
            bd |= 1 << BIT["BINH_XA"]
        if bom_nuoc and T_ra < 3.5:
            bd |= 1 << BIT["LANH_THAP"]
        if tt == CHAY and T_ra > cd.t_dat + 2 and t - t_bat_dau > 3600:
            lanh_cao_tg += DT
        else:
            lanh_cao_tg = 0.0
        if lanh_cao_tg >= 1800:
            bd |= 1 << BIT["LANH_CAO"]
        if bom_nuoc and T_gn > 34.0:
            bd |= 1 << BIT["GN_CAO"]
        if chay_ct and kq is not None and Q_e > 0.3 * Q_DM and (kq["T_lanh_ra"] - kq["Te"]) > 5.0:
            bd |= 1 << BIT["TIEP_CAN"]
        if tt == MAT_DIEN:
            bd |= 1 << BIT["MAT_DIEN"]
        if e["p_hoi"] < cd.p_hoi - 1.5:
            bd |= 1 << BIT["HOI_THAP"]
        if bd != bd_truoc:
            for b, (_, ten) in enumerate(BAO_DONG):
                if bd & (1 << b) and not bd_truoc & (1 << b):
                    sk(t, "Báo động", "⚠ " + ten, "alarm")
                elif bd_truoc & (1 << b) and not bd & (1 << b):
                    sk(t, "Báo động", "Hết báo động: " + ten)
            bd_truoc = bd

        # ================= 11. Ghi =================
        if buoc % buoc_ghi == 0:
            on = chay_ct and kq is not None
            r = lambda v, n=2: round(float(v), n)
            ghi_("t", t)
            ghi_("tt", tt)
            ghi_("u", r(u_thuc * 100, 1))
            ghi_("Q_in", r(Q_eff, 1))
            ghi_("hoi", r(hoi_kg_h, 0))
            ghi_("Q_e", r(Q_e, 1))
            ghi_("Load", r(Load, 1))
            ghi_("T_lanh_vao", r(T_lanh))
            ghi_("T_lanh_ra", r(T_ra))
            ghi_("T_gn_vao", r(T_gn))
            ghi_("T_gn_ra", r(T_gn_ra))
            ghi_("quat", r(quat_thuc * 100, 0))
            ghi_("wb", r(wb, 1))
            ghi_("p_hoi", r(e["p_hoi"], 2))
            ghi_("p_ncg", r(p_ncg, 4))
            ghi_("P_binh", r(P_binh, 2))
            ghi_("bom_ck", int(bom_ck))
            ghi_("B", r(B, 3))
            ghi_("X_mc", r(e["X_mc"], 2))
            ghi_("m_dd", r(m_dd if bom_dd_chay else 0, 2))
            ghi_("bom_nuoc", int(bom_nuoc))
            ghi_("bom_dd", int(bom_dd_chay))
            ghi_("bom_mc", int(bom_mc_chay and e["k_mc"] > 0.5))
            ghi_("pha_loang", int(tt == PHA_LOANG))
            ghi_("gh", "; ".join(gioi_han))
            ghi_("bd", bd)
            ghi_("P_dien", r(P_dien, 1))
            ghi_("X_nghi", r(X_nghi))
            ghi_("T_nghi", r(T_nghi, 1))
            for k in ("Te", "Tc", "Tg1p", "Xw", "Xi", "Xs", "Ta", "T_w1", "T_w2", "T_g1", "T_i2", "T_ltg", "T_s2",
                      "T_kt", "du_tru_kt", "Pe", "Pc", "P_htg", "mv1", "mv2", "Q_a", "Q_c", "T_gn_giua", "T_mc"):
                ghi_(k, r(kq[k], 3) if on else None)
            ghi_("COP", r(Q_e / Q_eff, 3) if on and Q_eff > 50 else None)

    tk = dict(tong)
    tk["COP"] = tong["Q_kwh"] / tong["Q_in_kwh"] if tong["Q_in_kwh"] > 1 else None
    return dict(ghi=ghi, su_kien=su_kien, thong_ke=tk, kc_ghi=kc_ghi, cai_dat=cd)
