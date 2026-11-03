"""Mô phỏng theo thời gian hệ VRV bơm nhiệt 2 ống (một chế độ chung) phục vụ tòa nhà 3 tầng, 14 dàn lạnh.

Mỗi bước 30 s:
  1. Lịch bật/tắt, chế độ mong muốn từng dàn, chọn chế độ hệ thống (tự động theo nhu cầu / theo dàn chủ / công tắc
     chọn chế độ), đảo van 4 ngả, xung đột chế độ, thermostat từng dàn.
  2. Bộ điều khiển dàn nóng: làm lạnh – dàn nóng là dàn ngưng, máy nén bám Te; sưởi – dàn nóng là dàn bay hơi,
     máy nén bám Tc; quạt dàn nóng, ghép mô-đun, bypass, hồi dầu, xả đá, bảo vệ, mã lỗi.
  3. Giải tựa ổn định phía môi chất.
  4. Cập nhật nhiệt độ các phòng.

Bộ điều khiển trung tâm (kiểu intelligent Touch Manager): danh sách lệnh có thời điểm trong CaiDat.lenh –
bật/tắt, chế độ, nhiệt độ đặt, khóa remote, giới hạn nhiệt độ đặt, setback, dừng khẩn cấp, hạn chế công suất.
Người dùng bấm remote theo lịch từng phòng (sự kiện bật lúc giờ bật, tắt lúc giờ tắt); lệnh trung tâm có thể
ghi đè, remote bị khóa thì thao tác của người dùng bị bỏ qua.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

from . import tinh_chat as tc
from .mo_hinh import (TS, TrangThaiDan, DieuKienHe, giai, F_MIN, F_MAX, BP_MAX)
from .thiet_bi import PHONG, DAN_NONG, kiem_tra_thiet_ke

PH = {p.so: p for p in PHONG}

DT = 30.0
SHR = 0.75                     # tỉ số nhiệt hiện khi làm lạnh
T_DAO_VAN = 180                # s, đảo van 4 ngả khi hệ thống đổi chế độ (máy nén dừng, cân bằng áp suất)
T_GIU_CHE_DO = 3600            # s, thời gian tối thiểu giữa 2 lần đổi chế độ tự động
T_NGHI_NEN = 180               # s, chống khởi động lại máy nén
CHU_KY_HOI_DAU = 4 * 3600      # s thời gian chạy máy nén giữa 2 lần hồi dầu
T_HOI_DAU = 360
W_DINH_MUC = 21.5               # kW, công suất điện định mức dàn nóng 30 HP (làm lạnh) – dùng cho hạn chế công suất
Q_MIN_DN = 0.003               # quạt dừng + cô lập dàn: chỉ còn trao đổi nhiệt tự nhiên rất nhỏ
QUAT = {"H": 1.0, "M": 0.8, "L": 0.6, "LL": 0.3, "0": 0.0}

# trạng thái dàn lạnh (mã ghi số liệu)
TT_DAN = ["TẮT", "LÀM LẠNH", "LẠNH – ĐẠT NHIỆT ĐỘ", "SƯỞI", "SƯỞI – ĐẠT NHIỆT ĐỘ",
          "XUNG ĐỘT CHẾ ĐỘ – CHỈ QUẠT", "LỖI", "CHỈ QUẠT", "XẢ ĐÁ – DỪNG QUẠT", "SƯỞI – KHỞI ĐỘNG NÓNG", "HỒI DẦU",
          "ĐỔI CHẾ ĐỘ HỆ THỐNG", "DỪNG KHẨN CẤP"]
CHE_DO_HE = {"auto": "Tự động theo nhu cầu (bộ điều khiển trung tâm)", "chu": "Theo remote dàn chủ",
             "lanh": "Công tắc chọn chế độ: LÀM LẠNH", "suoi": "Công tắc chọn chế độ: SƯỞI"}

MUA = {
    "he": ("Mùa hè (miền Nam)", 35.0, 8.0, 1.0),
    "chuyen": ("Mùa chuyển tiếp", 26.0, 8.0, 0.8),
    "dong": ("Mùa đông (miền Bắc)", 12.0, 9.0, 0.45),
}

BAO_DONG = [
    ("E3", "E3 – Áp suất cao: rơ-le áp suất cao tác động"),
    ("E4", "E4 – Áp suất thấp bất thường"),
    ("F3", "F3 – Nhiệt độ đầu đẩy máy nén quá cao"),
    ("U0", "U0 – Thiếu môi chất lạnh"),
    ("E5", "E5 – Máy nén inverter bị kẹt (mô-đun 2)"),
    ("E7", "E7 – Lỗi động cơ quạt dàn nóng (mô-đun 1)"),
    ("A3", "A3 – Lỗi mức nước xả (phao thoát nước)"),
    ("A6", "A6 – Lỗi động cơ quạt dàn lạnh"),
    ("C4", "C4 – Lỗi cảm biến nhiệt độ ống lỏng dàn lạnh"),
    ("U4", "U4 – Lỗi truyền tín hiệu dàn lạnh – dàn nóng"),
    ("HP_GH", "Đang giới hạn tần số do áp suất cao"),
    ("XA_DA", "Dàn nóng đang xả đá"),
    ("HOI_DAU", "Đang hồi dầu"),
    ("LOC", "Báo vệ sinh lọc gió"),
    ("DOI", "Đang đảo van 4 ngả – hệ thống đổi chế độ"),
    ("XUNG_DOT", "Có dàn lạnh đặt chế độ khác chế độ hệ thống (xung đột chế độ)"),
    ("KHAN", "Dừng khẩn cấp từ bộ điều khiển trung tâm (tín hiệu báo cháy)"),
    ("CS", "Đang hạn chế công suất dàn nóng (demand control)"),
]
BIT = {k: i for i, (k, _) in enumerate(BAO_DONG)}
MA_DAN_LANH = {"tac_thoat_nuoc": "A3", "quat_dl": "A6", "cb_ong_long": "C4", "truyen_thong": "U4"}

# ---- bộ điều khiển trung tâm ----
# lệnh: (thời điểm s, loại, (các dàn – rỗng = tất cả), giá trị)
#   "bat" / "tat" · "che_do" "Auto"|"Lạnh"|"Sưởi" · "t_dat" °C
#   "khoa" frozenset{"onoff" (cấm bật/tắt), "chi_tat" (chỉ cho tắt), "mode", "temp"}
#   "gioi_han" (lạnh min, lạnh max, sưởi min, sưởi max) – None = không giới hạn (cũ: (lạnh min, sưởi max))
#   "setback" (ngưỡng lạnh, ngưỡng sưởi) | None
#   "khan" True/False (dừng khẩn cấp – toàn hệ) · "cs" % công suất cho phép (100 = không hạn chế, toàn hệ)
LOAI_LENH = {"bat": "BẬT", "tat": "TẮT", "che_do": "Chế độ", "t_dat": "Nhiệt độ đặt", "khoa": "Khóa remote",
             "gioi_han": "Giới hạn nhiệt độ đặt", "setback": "Setback", "khan": "Dừng khẩn cấp", "cs": "Hạn chế công suất"}
KHOA_TEN = {"onoff": "bật/tắt", "chi_tat": "chỉ cho tắt", "mode": "chế độ", "temp": "nhiệt độ"}
KHOA_BIT = {"onoff": 1, "mode": 2, "temp": 4, "chi_tat": 8}


def gh4(gt) -> tuple:
    """Giới hạn nhiệt độ đặt dạng (lạnh min, lạnh max, sưởi min, sưởi max)."""
    if not gt:
        return (None, None, None, None)
    gt = tuple(gt)
    return (gt[0], None, None, gt[1]) if len(gt) == 2 else gt
# hành vi người dùng «lãng phí»: đặt nhiệt độ quá thấp (lạnh) / quá cao (sưởi) sau khi bật 30 phút; quên tắt máy
LP_DAT = {6: 20.0, 8: 20.0, 9: 21.0, 14: 20.0}
LP_DAT_SUOI = 28.0
LP_QUEN = {7, 12}


@dataclass(frozen=True)
class CaiDat:
    thoi_gian: float = 24.0
    mua: str = "chuyen"
    lech_ngoai: float = 0.0
    tai: float = 100.0                   # % nhiệt tỏa bên trong
    te_dat: float = 6.0
    tc_dat: float = 46.0
    vrt: bool = True
    che_do_he: str = "auto"              # auto | chu | lanh | suoi
    dan_chu: int = 1                     # dàn chủ (khi che_do_he = "chu")
    phong: tuple = ()                    # ((so, bat, che_do, t_dat, gio_bat, gio_tat), ...)
    dai: tuple = ()                      # chiều dài ống (cho kiểm tra thiết kế)
    su_co: str = "binh_thuong"
    muc: float = 0.0
    dan_sc: int = 0
    t_su_co: float = 9.0
    lenh: tuple = ()                     # lệnh từ bộ điều khiển trung tâm (xem LOAI_LENH)
    hanh_vi: str = "dung"                # "dung": người dùng đặt hợp lý · "lang_phi": đặt quá lạnh/nóng, quên tắt


def _vn(x: float, n: int = 1) -> str:
    return f"{x:.{n}f}".replace(".", ",")


def mo_ta_lenh(loai: str, gt) -> str:
    """Mô tả ngắn một lệnh trung tâm (dùng cho nhật ký)."""
    if loai in ("bat", "tat"):
        return LOAI_LENH[loai]
    if loai == "che_do":
        return f"đặt chế độ {gt}"
    if loai == "t_dat":
        return f"đặt nhiệt độ {_vn(float(gt))} °C"
    if loai == "khoa":
        return ("khóa remote: " + ", ".join(v for k, v in KHOA_TEN.items() if k in gt)) if gt else "mở khóa remote"
    if loai == "gioi_han":
        l0, l1, s0, s1 = gh4(gt)
        def doan(ten, a, b):
            if a is None and b is None:
                return ""
            if a is not None and b is not None:
                return f"{ten} {_vn(a)}–{_vn(b)} °C"
            return f"{ten} ≥ {_vn(a)} °C" if a is not None else f"{ten} ≤ {_vn(b)} °C"
        ds = [x for x in (doan("làm lạnh", l0, l1), doan("sưởi", s0, s1)) if x]
        return ("giới hạn nhiệt độ đặt: " + ", ".join(ds)) if ds else "bỏ giới hạn nhiệt độ đặt"
    if loai == "setback":
        return f"setback: tự chạy khi phòng > {gt[0]:.0f} °C hoặc < {gt[1]:.0f} °C" if gt else "tắt setback"
    if loai == "khan":
        return "DỪNG KHẨN CẤP" if gt else "hủy dừng khẩn cấp"
    if loai == "cs":
        return "không hạn chế công suất" if float(gt) >= 100 else f"hạn chế công suất {float(gt):.0f} %"
    return loai


def t_ngoai(cd: CaiDat, t: float) -> float:
    _, tmax, bien_do, _ = MUA[cd.mua]
    h = (t / 3600) % 24
    return tmax + cd.lech_ngoai - bien_do * (1 - math.cos(2 * math.pi * (h - 15) / 24)) / 2


def nang(cd: CaiDat, t: float, huong: str) -> float:
    """Hệ số bức xạ mặt trời 0–1 theo hướng và giờ."""
    h = (t / 3600) % 24
    if not 6 <= h <= 18:
        return 0.0
    base = math.sin(math.pi * (h - 6) / 12)
    dinh = {"Đ": 9.0, "N": 12.5, "T": 16.0}.get(huong)
    if dinh is None:
        return 0.25 * base
    return max(0.0, math.cos(math.pi * (h - dinh) / 9)) * 0.85 + 0.15 * base


def _su_co(cd: CaiDat, t: float) -> dict:
    e = dict(thieu=0.0, du=0.0, ban_dn=0.0, quat_dn_hong=False, nen_hong=False, van4=False)
    if cd.su_co == "binh_thuong" or t < cd.t_su_co * 3600:
        return e
    dt = t - cd.t_su_co * 3600
    k, m = cd.su_co, cd.muc
    if k == "thieu_gas":
        e["thieu"] = m / 100 * min(1.0, dt / 7200)
    elif k == "du_gas":
        e["du"] = m / 100
    elif k == "ban_dn":
        e["ban_dn"] = m / 100
    elif k == "quat_dn":
        e["quat_dn_hong"] = True
    elif k == "may_nen":
        e["nen_hong"] = True
    elif k == "van_4_nga":
        e["van4"] = True
    return e


def mo_phong(cd: CaiDat) -> dict:
    N = int(cd.thoi_gian * 3600 / DT)
    kc = 60 if cd.thoi_gian <= 24 else 120
    buoc_ghi = int(kc / DT)
    tk = kiem_tra_thiet_ke({k: dict(v) if isinstance(v, tuple) else v for k, v in cd.dai} if cd.dai else None)
    hs_lanh, hs_suoi = tk["hs_lanh"], tk["hs_suoi"]
    cai = {p.so: dict(bat=True, che_do=p.che_do, t_dat=p.t_dat, lich=p.lich) for p in PHONG}
    for so, bat, che_do, t_dat, g0, g1 in cd.phong:
        cai[so] = dict(bat=bat, che_do=che_do, t_dat=t_dat, lich=(g0, g1))
    for so, c in cai.items():
        g0, g1 = c["lich"]
        trong = (g0 <= 0 < g1) if g0 < g1 else True
        c.update(t_cai=c["t_dat"], on=bool(c["bat"] and trong), khoa=frozenset(), gh=(None, None, None, None), sb=None,
                 sbm=None, lp=None, ca_ngay=(g1 - g0) % 24 == 0)
    ds_lenh = sorted(cd.lenh, key=lambda x: x[0])
    i_lenh = 0
    khan = False
    cs = 100.0
    _, _, _, k_nang = MUA[cd.mua]
    # hệ số tải từng phòng: tải hiện đỉnh mùa hè (35 °C, nắng đỉnh, đủ người) ≈ 80 % năng suất hiện của dàn
    k_tai = {}
    for p in PHONG:
        if p.kieu_dan.gio_tuoi:
            continue
        UA0 = (0.003 if p.huong == "trong" else 0.012) * p.dien_tich
        dinh = UA0 * (35 - p.t_dat) + 0.07 * p.dien_tich * (0 if p.huong == "trong" else 0.95) \
            + p.nhiet_trong + p.nguoi * 0.1
        k_tai[p.so] = 0.8 * SHR * 0.88 * p.q_lanh / dinh

    # ---------------- trạng thái ----------------
    T0 = t_ngoai(cd, 0)
    phong = {}
    for p in PHONG:
        c = cai[p.so]
        T = (c["t_dat"] + min(1.5, max(-1.5, 0.3 * (T0 - c["t_dat"])))) if (c["lich"][0] == 0 and c["lich"][1] >= 24) \
            else 0.6 * c["t_dat"] + 0.4 * T0
        phong[p.so] = dict(T=T, Tk=T, mode=None, muon=None, xung_dot=False, thermo=False, ma="", quat="0",
                           tt=0, Q=0.0, eev=0.0, sh=0.0, sc=0.0, hot=0.0, nuoc=0.0, t_bat=-1e9)
    nen = [dict(chay=False, gio=[1830.0, 1810.0][i], t_doi=-1e9, so_kd=0) for i in range(2)]
    f = 0.0
    vai_tro = "ngung"
    u_dn = 0.9
    quat_dn = 0.6
    he = None            # chế độ hệ thống: "lanh" | "suoi"
    t_doi_he = -1e9
    t_yc = 0.0
    so_doi = 0
    z = None
    kq = None
    gio_nen = 0.0
    t_hoi_dau_den = -1.0
    bang = 0.0
    t_xa_da_den = -1.0
    so_xa_da = so_hoi_dau = 0
    loi_he = ""          # mã lỗi dàn nóng đang khóa máy
    dem_loi = {"E3": [], "F3": [], "E4": []}
    t_cho_lai = -1e9
    t_u0 = 0.0
    u0 = False
    Te_do, Tc_do = 8.0, 40.0
    t_tang, t_giam, t_du = 0.0, 0.0, 0.0
    bp = 0.0             # độ mở van bypass gas nóng
    t_kd = -1e9
    bd_truoc = 0
    su_kien, ghi = [], {}
    tong = dict(E=0.0, Ql=0.0, Qs=0.0, gio=0.0, gio_xung_dot=0.0)
    sc_bat_dau = False

    def sk(t, nhom, nd, muc="info"):
        su_kien.append((round(t), nhom, nd, muc))

    def g(k, v):
        ghi.setdefault(k, []).append(v)

    for buoc in range(N + 1):
        t = buoc * DT
        h = (t / 3600) % 24
        Tn = t_ngoai(cd, t)
        e = _su_co(cd, t)
        if cd.su_co != "binh_thuong" and not sc_bat_dau and t >= cd.t_su_co * 3600:
            sc_bat_dau = True
            sk(t, "Sự cố", "Bắt đầu xuất hiện sự cố", "an")
        dan_sc = cd.dan_sc if cd.su_co not in ("binh_thuong", "thieu_gas", "du_gas", "ban_dn", "quat_dn", "may_nen",
                                               "van_4_nga") else 0
        sc_dan_on = sc_bat_dau and dan_sc > 0
        xa_da = t < t_xa_da_den
        hoi_dau = t < t_hoi_dau_den

        # ================= 0. Remote người dùng, lệnh trung tâm =================
        giay = round(t) % 86400
        he_txt = "lanh" if he != "suoi" else "suoi"
        for p in PHONG:
            c = cai[p.so]
            if not c["bat"] or c["ca_ngay"] or t == 0:
                pass
            elif giay == round(c["lich"][0] * 3600) % 86400:
                if khan:
                    sk(t, p.ten, f"Remote dàn {p.so}: người dùng bấm BẬT – hệ đang DỪNG KHẨN CẤP, không chấp nhận", "tt")
                elif "onoff" in c["khoa"] or "chi_tat" in c["khoa"]:
                    sk(t, p.ten, f"Remote dàn {p.so}: người dùng bấm BẬT – remote bị " +
                       ("giới hạn «chỉ cho tắt»" if "chi_tat" in c["khoa"] else "khóa từ trung tâm") + ", bỏ qua", "tt")
                elif not c["on"]:
                    c["on"] = True
                    sk(t, p.ten, f"Remote dàn {p.so}: người dùng bấm BẬT (theo lịch {c['lich'][0]:02d}:00)")
                if cd.hanh_vi == "lang_phi" and p.so in LP_DAT:
                    c["lp"] = t + 1800
            elif giay == round(c["lich"][1] * 3600) % 86400:
                if cd.hanh_vi == "lang_phi" and p.so in LP_QUEN:
                    if c["on"]:
                        sk(t, p.ten, f"Dàn {p.so}: hết giờ làm việc nhưng người dùng QUÊN TẮT máy", "tt")
                elif "onoff" in c["khoa"]:
                    if c["on"]:
                        sk(t, p.ten, f"Remote dàn {p.so}: người dùng bấm TẮT – remote bị khóa từ trung tâm, bỏ qua", "tt")
                elif c["on"]:
                    c["on"] = False
                    sk(t, p.ten, f"Remote dàn {p.so}: người dùng bấm TẮT (theo lịch {c['lich'][1] % 24:02d}:00)")
            if c["lp"] is not None and t >= c["lp"]:
                c["lp"] = None
                if c["on"] and not khan:
                    muon_dat = LP_DAT[p.so] if he_txt == "lanh" else LP_DAT_SUOI
                    if "temp" in c["khoa"]:
                        sk(t, p.ten, f"Remote dàn {p.so}: người dùng chỉnh {muon_dat:.0f} °C – remote bị khóa nhiệt độ, bỏ qua", "tt")
                    else:
                        c["t_cai"] = muon_dat
                        sk(t, p.ten, f"Remote dàn {p.so}: người dùng đặt nhiệt độ {muon_dat:.0f} °C", "tt")
        while i_lenh < len(ds_lenh) and ds_lenh[i_lenh][0] <= t + 1e-6:
            _, loai, dt_, gt = ds_lenh[i_lenh]
            i_lenh += 1
            ds = [p for p in PHONG if (not dt_ or p.so in dt_)]
            pham_vi = "tất cả dàn" if not dt_ else ("dàn " + ", ".join(str(p.so) for p in ds))
            if loai == "khan":
                if gt and not khan:
                    khan = True
                    for c in cai.values():
                        c["on"], c["sbm"] = False, None
                    sk(t, "Trung tâm", "🚨 DỪNG KHẨN CẤP (tín hiệu báo cháy): tất cả dàn lạnh dừng, remote bị vô hiệu", "alarm")
                elif not gt and khan:
                    khan = False
                    sk(t, "Trung tâm", "Hủy dừng khẩn cấp – các dàn giữ trạng thái TẮT, bật lại bằng trung tâm hoặc remote", "tt")
                continue
            if loai == "cs":
                cs = float(gt)
                sk(t, "Trung tâm", "Hủy hạn chế công suất dàn nóng" if cs >= 100 else
                   f"Hạn chế công suất dàn nóng {cs:.0f} % (demand control) – giới hạn tần số, số mô-đun", "tt")
                continue
            if loai == "bat" and khan:
                sk(t, "Trung tâm", f"Lệnh BẬT {pham_vi} bị từ chối – hệ đang DỪNG KHẨN CẤP", "tt")
                continue
            for p in ds:
                c = cai[p.so]
                if loai == "bat":
                    c["on"] = True
                elif loai == "tat":
                    c["on"] = False
                elif loai == "che_do" and not p.kieu_dan.gio_tuoi:
                    c["che_do"] = gt
                elif loai == "t_dat" and not p.kieu_dan.gio_tuoi:
                    c["t_cai"] = float(gt)
                elif loai == "khoa":
                    c["khoa"] = frozenset(gt)
                elif loai == "gioi_han":
                    c["gh"] = gh4(gt)
                elif loai == "setback" and not p.kieu_dan.gio_tuoi:
                    c["sb"] = tuple(gt) if gt else None
                    if not gt:
                        c["sbm"] = None
            mo_ta = mo_ta_lenh(loai, gt)
            sk(t, "Trung tâm", f"Lệnh trung tâm – {pham_vi}: {mo_ta}", "tt")
        # nhiệt độ đặt hiệu lực: giới hạn từ trung tâm, setback
        for p in PHONG:
            c, r = cai[p.so], phong[p.so]
            l0, l1, s0, s1 = c["gh"]
            lo, hi = (s0, s1) if he == "suoi" else (l0, l1)      # giới hạn theo chế độ đang chạy
            t_hl = c["t_cai"]
            if lo is not None and t_hl < lo:
                t_hl = lo
            if hi is not None and t_hl > hi:
                t_hl = hi
            if c["sb"] and not c["on"] and not khan and not r["ma"]:
                sb_l, sb_s = c["sb"]
                if c["sbm"] == "lanh" and r["T"] <= sb_l - 2:
                    c["sbm"] = None
                    sk(t, p.ten, f"Dàn {p.so}: setback – phòng đã về {sb_l - 2:.0f} °C, dừng")
                elif c["sbm"] == "suoi" and r["T"] >= sb_s + 2:
                    c["sbm"] = None
                    sk(t, p.ten, f"Dàn {p.so}: setback – phòng đã lên {sb_s + 2:.0f} °C, dừng")
                elif c["sbm"] is None and r["T"] > sb_l:
                    c["sbm"] = "lanh"
                    sk(t, p.ten, f"Dàn {p.so} đang tắt nhưng phòng {r['T']:.1f} °C > ngưỡng setback {sb_l:.0f} °C – tự chạy", "tt")
                elif c["sbm"] is None and r["T"] < sb_s:
                    c["sbm"] = "suoi"
                    sk(t, p.ten, f"Dàn {p.so} đang tắt nhưng phòng {r['T']:.1f} °C < ngưỡng setback {sb_s:.0f} °C – tự chạy", "tt")
            elif c["sbm"] and (c["on"] or khan or not c["sb"]):
                c["sbm"] = None
            if c["sbm"]:
                t_hl = c["sb"][0] - 2 if c["sbm"] == "lanh" else c["sb"][1] + 2
            c["t_dat"] = t_hl

        # ================= 1. Dàn lạnh: lịch, chế độ mong muốn, chế độ hệ thống, thermostat =================
        nhu_cau_l = nhu_cau_s = 0.0
        T_cb = {}
        for p in PHONG:
            r, c = phong[p.so], cai[p.so]
            theo_lich = (c["on"] or bool(c["sbm"])) and not khan
            if r["ma"]:
                theo_lich = False
            Tc_b = r["T"] - (cd.muc if (sc_dan_on and cd.su_co == "cb_gio_hoi" and p.so == dan_sc) else 0.0)
            # lỗi dàn lạnh
            if sc_dan_on and p.so == dan_sc and not r["ma"] and cd.su_co in MA_DAN_LANH:
                if cd.su_co == "tac_thoat_nuoc":
                    if r["mode"] == "lanh" and r["thermo"] and not r["xung_dot"]:
                        r["nuoc"] += DT
                    if r["nuoc"] >= 600:
                        r["ma"] = "A3"
                else:
                    r["ma"] = MA_DAN_LANH[cd.su_co]
                if r["ma"]:
                    sk(t, p.ten, f"Dàn {p.so} {p.kieu} báo lỗi {r['ma']} – dàn lạnh dừng", "alarm")
                    theo_lich = False
            if not theo_lich:
                if r["mode"] is not None and not r["ma"]:
                    sk(t, p.ten, f"Dàn {p.so} tắt")
                r.update(mode=None, thermo=False, muon=None, xung_dot=False)
                continue
            T_cb[p.so] = Tc_b
            # chế độ dàn muốn chạy
            if p.kieu_dan.gio_tuoi:
                muon = r["muon"] or ("lanh" if Tn > 19 else "suoi")
                if muon == "lanh" and Tn < 17:
                    muon = "suoi"
                elif muon == "suoi" and Tn > 21:
                    muon = "lanh"
            elif c["che_do"] == "Lạnh":
                muon = "lanh"
            elif c["che_do"] == "Sưởi":
                muon = "suoi"
            else:
                muon = "lanh" if Tc_b > c["t_dat"] + 1 else ("suoi" if Tc_b < c["t_dat"] - 1 else (r["muon"] or he))
            r["muon"] = muon
        # ---- chọn chế độ hệ thống (hệ 2 ống: mọi dàn cùng một chế độ)
        w = {"lanh": 0.0, "suoi": 0.0}
        for so, Tc_b in T_cb.items():
            p, r, c = PH[so], phong[so], cai[so]
            if r["muon"] is None:
                continue
            if p.kieu_dan.gio_tuoi:
                continue                        # dàn gió tươi chạy theo chế độ hệ thống, không tham gia chọn chế độ
            elif c["che_do"] in ("Lạnh", "Sưởi"):
                lech = (Tc_b - c["t_dat"]) if r["muon"] == "lanh" else (c["t_dat"] - Tc_b)
                w[r["muon"]] += p.q_lanh * min(1.0, max(0.3, (lech + 0.5) / 2))
            else:
                lech = Tc_b - c["t_dat"]
                if lech > 0.5:
                    w["lanh"] += p.q_lanh * min(1.0, lech / 2)
                elif lech < -0.5:
                    w["suoi"] += p.q_lanh * min(1.0, -lech / 2)
        if cd.che_do_he in ("lanh", "suoi"):
            he_yc = cd.che_do_he
        elif cd.che_do_he == "chu":
            he_yc = phong[cd.dan_chu]["muon"] or he
        else:
            # tự động: chỉ đổi khi nhu cầu chế độ kia lớn hơn rõ rệt (trễ 1,5 lần + 1 kW) để tránh đổi qua lại
            khac = "suoi" if he == "lanh" else "lanh"
            he_yc = khac if (he and w[khac] > 1.5 * w[he] + 1.0) else he
            if he is None and max(w.values()) > 0:
                he_yc = max(w, key=w.get)
        if he is None:
            he = he_yc or ("lanh" if Tn >= 20 else "suoi")
            sk(t, "Hệ thống", f"Chế độ hệ thống ban đầu: {'LÀM LẠNH' if he == 'lanh' else 'SƯỞI'} ({CHE_DO_HE[cd.che_do_he]})")
            for so in T_cb:
                if phong[so]["muon"] is None:
                    phong[so]["muon"] = he
        elif he_yc and he_yc != he:
            t_yc += DT
            cho = 0 if cd.che_do_he in ("lanh", "suoi") else (300 if cd.che_do_he == "chu" else 600)
            giu = 0 if cd.che_do_he in ("lanh", "suoi", "chu") else T_GIU_CHE_DO
            if t_yc >= cho and t - t_doi_he >= giu:
                he, t_doi_he, t_yc = he_yc, t, 0.0
                so_doi += 1
                ly_do = {"auto": f"tổng nhu cầu {'lạnh' if he == 'lanh' else 'sưởi'} lớn hơn",
                         "chu": f"remote dàn chủ {cd.dan_chu} chuyển chế độ"}.get(cd.che_do_he, "công tắc chọn chế độ")
                sk(t, "Hệ thống", f"Đổi chế độ hệ thống sang {'LÀM LẠNH' if he == 'lanh' else 'SƯỞI'} ({ly_do}) – "
                                  f"máy nén dừng, đảo van 4 ngả, cân bằng áp suất {T_DAO_VAN // 60} phút")
                for i in range(2):
                    if nen[i]["chay"]:
                        nen[i].update(chay=False, t_doi=t)
                t_cho_lai = max(t_cho_lai, t + T_DAO_VAN)
        else:
            t_yc = 0.0
        dang_doi = t - t_doi_he < T_DAO_VAN
        # ---- áp chế độ hệ thống cho từng dàn, thermostat
        for so, Tc_b in T_cb.items():
            p, r, c = PH[so], phong[so], cai[so]
            xd = (not p.kieu_dan.gio_tuoi) and c["che_do"] in ("Lạnh", "Sưởi") and r["muon"] != he
            if r["mode"] is None:
                r["t_bat"] = t
                sk(t, p.ten, f"Dàn {p.so} chạy – hệ đang {'LÀM LẠNH' if he == 'lanh' else 'SƯỞI'}")
            if xd and not r["xung_dot"]:
                sk(t, p.ten, f"Dàn {p.so} đặt chế độ {c['che_do'].upper()} khác chế độ hệ thống – xung đột chế độ, "
                             f"dàn chỉ chạy quạt")
            if r["mode"] is not None and r["mode"] != he:
                r["thermo"] = False
            r.update(mode=he, xung_dot=xd)
            if xd:
                r["thermo"] = False
                tong["gio_xung_dot"] += DT / 3600
                continue
            if p.kieu_dan.gio_tuoi:
                r["thermo"] = (Tn > 18.5) if he == "lanh" else (Tn < 20.0)
            elif he == "lanh":
                if Tc_b >= c["t_dat"] + 0.5:
                    r["thermo"] = True
                elif Tc_b <= c["t_dat"] - 0.5:
                    r["thermo"] = False
            else:
                if Tc_b <= c["t_dat"] - 0.5:
                    r["thermo"] = True
                elif Tc_b >= c["t_dat"] + 0.5:
                    r["thermo"] = False
            if dang_doi:
                continue
            if r["thermo"]:
                if he == "lanh":
                    nhu_cau_l += TS[p.so].q_lanh
                else:
                    nhu_cau_s += TS[p.so].q_suoi

        # ================= 2. Dàn nóng =================
        kha_dung = [i for i in range(2) if not (i == 1 and e["nen_hong"]) and not (i == 0 and e["quat_dn_hong"])]
        if e["nen_hong"] and not any(x[2] == "E5" for x in su_kien[-50:]) and "E5" not in ghi.get("_e5", []):
            ghi.setdefault("_e5", []).append("E5")
            sk(t, "Dàn nóng", "E5 – máy nén inverter mô-đun 2 bị kẹt: mô-đun 2 bị khóa, chạy dự phòng bằng mô-đun 1", "alarm")
        if e["quat_dn_hong"] and "E7" not in ghi.get("_e7", []):
            ghi.setdefault("_e7", []).append("E7")
            sk(t, "Dàn nóng", "E7 – động cơ quạt mô-đun 1 lỗi: mô-đun 1 bị khóa, chạy dự phòng bằng mô-đun 2", "alarm")
        co_tai = ((nhu_cau_l + nhu_cau_s) > 0 or hoi_dau or xa_da) and not dang_doi
        if loi_he:
            co_tai = False
        chay = [i for i in range(2) if nen[i]["chay"]]
        for i in chay:
            if i not in kha_dung:
                nen[i].update(chay=False, t_doi=t)
        chay = [i for i in range(2) if nen[i]["chay"]]
        # vai trò dàn nóng: làm lạnh – dàn ngưng; sưởi – dàn bay hơi; xả đá – dàn ngưng
        vai_moi = "ngung" if (xa_da or he == "lanh") else "bay_hoi"
        if vai_moi != vai_tro:
            u_dn = 0.9 if vai_moi == "ngung" else 1.0
            if chay and not xa_da:
                f = max(F_MIN, 0.6 * f)
        vai_tro = vai_moi
        # van 4 ngả kẹt ở vị trí làm lạnh: bộ điều khiển chạy sưởi nhưng chu trình thực vẫn là làm lạnh
        dao_hong = e["van4"] and he == "suoi" and not xa_da
        vai_thuc = "ngung" if dao_hong else vai_tro
        # mục tiêu
        te_muc = cd.te_dat
        if cd.vrt and nhu_cau_l > 0:
            # VRT: nâng Te mục tiêu khi các phòng đã gần đạt nhiệt độ (sai lệch lớn nhất nhỏ)
            sai_max = max([phong[p.so]["T"] - cai[p.so]["t_dat"] for p in PHONG
                           if phong[p.so]["mode"] == "lanh" and phong[p.so]["thermo"] and not p.kieu_dan.gio_tuoi] or [0.0])
            te_muc = min(11.0, cd.te_dat + 5.0 * min(1.0, max(0.0, (2.0 - sai_max) / 2.0)))
        tc_muc = cd.tc_dat if he == "suoi" else 40.0
        # khởi động / dừng máy nén
        if co_tai and not chay and t >= t_cho_lai:
            ung = sorted((i for i in kha_dung if t - nen[i]["t_doi"] >= T_NGHI_NEN), key=lambda i: nen[i]["gio"])
            if ung:
                nen[ung[0]].update(chay=True, t_doi=t, so_kd=nen[ung[0]]["so_kd"] + 1)
                f = 25.0
                tong_yc = nhu_cau_l + nhu_cau_s
                bp = BP_MAX if tong_yc < 8 else (0.5 if tong_yc < 25 else 0.0)
                if he == "suoi":
                    bp = max(bp, 0.6)       # sưởi: các dàn đang khởi động nóng (quạt dừng) – khởi động êm
                u_dn = 0.75 if vai_tro == "ngung" else 1.0
                t_kd = t
                sk(t, "Dàn nóng", f"Máy nén mô-đun {ung[0] + 1} khởi động ({'làm lạnh' if he == 'lanh' else 'sưởi'})")
        elif not co_tai and chay:
            for i in chay:
                nen[i].update(chay=False, t_doi=t)
            bp = 0.0
            if not dang_doi:
                sk(t, "Dàn nóng", "Các dàn lạnh đều đạt nhiệt độ / tắt – máy nén dừng")
        chay = [i for i in range(2) if nen[i]["chay"]]
        gioi_han = ""
        if chay:
            f_truoc = f
            # sai > 0: thiếu năng suất; sai < 0: thừa năng suất
            sai = (Te_do - te_muc) if vai_tro == "ngung" else (tc_muc - Tc_do)
            if hoi_dau:
                # hồi dầu: tăng tần số, đóng bớt bypass để tăng vận tốc môi chất trong ống
                f = min(max(f, min(f + 10.0, 45.0) if vai_tro == "ngung" else 30.0), 70.0)
                bp = min(bp, 0.4)
            elif xa_da:
                f = 55.0
                bp = max(bp, 0.3)
            else:
                if bp > 0 and sai > -0.5:
                    # cần thêm năng suất: đóng bớt van bypass trước, giữ tần số tối thiểu
                    bp = max(0.0, bp - min(0.05, 0.01 + 0.01 * max(sai, 0.0)))
                elif f <= F_MIN + 0.5 and sai < -1.5:
                    # tần số tối thiểu vẫn thừa: mở van bypass gas nóng (kèm phun lỏng làm mát đường hút)
                    bp = min(BP_MAX, bp + min(0.05, 0.01 * (-sai - 1.0)))
                elif bp > 0 and f <= F_MIN + 0.5:
                    pass                                # vùng chết: giữ nguyên độ mở bypass
                else:
                    f += min(4.0, max(-6.0, 2.2 * sai * DT / 60))
            f = min(max(f, F_MIN), F_MAX)
            # giới hạn bảo vệ (ưu tiên hơn cả hồi dầu / xả đá)
            if kq is not None:
                if kq["Tc"] > 57.0:
                    f -= 6.0; gioi_han = "áp suất cao"
                if kq["T2"] > 108:
                    f -= 4.0; gioi_han = "nhiệt độ đầu đẩy"
                if kq["Te"] < -1.0 and vai_tro == "ngung" and not xa_da:
                    if f <= F_MIN + 0.5:
                        bp = min(BP_MAX, bp + 0.1)
                    f -= 4.0; gioi_han = "chống đóng băng dàn lạnh"
            f = max(f, F_MIN)
            # hạn chế công suất (demand control) từ trung tâm: giới hạn công suất điện dàn nóng
            if cs < 100:
                if cs <= 50 and len(chay) == 2:
                    j = max(chay, key=lambda i: nen[i]["gio"])
                    nen[j].update(chay=False, t_doi=t)
                    chay = [i for i in chay if i != j]
                    sk(t, "Dàn nóng", f"Hạn chế công suất {cs:.0f} % – dừng mô-đun {j + 1}")
                W_tran = cs / 100 * W_DINH_MUC
                if kq is not None and kq["W"] > W_tran:
                    f = max(F_MIN, min(f, f_truoc) - min(8.0, 2.0 + 3.0 * (kq["W"] - W_tran)))
                    gioi_han = gioi_han or "hạn chế công suất"
                elif kq is not None and kq["W"] > 0.95 * W_tran:
                    f = min(f, f_truoc)                 # sát giới hạn: không tăng tần số
            # tải quá nhỏ: tần số tối thiểu vẫn dư công suất -> dừng máy nén tạm thời
            if f <= F_MIN + 0.5 and bp >= BP_MAX - 0.01 and sai < -5:
                t_du += DT
            else:
                t_du = 0.0
            if (t_du >= 300 or (vai_tro == "ngung" and Te_do < -8 and f <= F_MIN + 0.5 and bp >= BP_MAX - 0.01
                                and t - t_kd >= 120)) and not hoi_dau and not xa_da:
                for i in chay:
                    nen[i].update(chay=False, t_doi=t)
                t_cho_lai = t + T_NGHI_NEN
                t_du = 0.0
                sk(t, "Dàn nóng", "Tải quá nhỏ (tần số tối thiểu vẫn dư công suất) – máy nén dừng tạm, chạy lại khi áp suất trở về")
            # ghép mô-đun
            t_tang = t_tang + DT if (f >= 95 and len(chay) == 1 and cs > 50) else 0.0
            t_giam = t_giam + DT if (f <= 30 and len(chay) == 2) else 0.0
            if t_tang >= 180:
                ung = [i for i in kha_dung if not nen[i]["chay"] and t - nen[i]["t_doi"] >= T_NGHI_NEN]
                if ung:
                    nen[ung[0]].update(chay=True, t_doi=t, so_kd=nen[ung[0]]["so_kd"] + 1)
                    f = f * 0.55
                    sk(t, "Dàn nóng", f"Tải lớn – ghép thêm mô-đun {ung[0] + 1}")
                t_tang = 0.0
            if t_giam >= 300:
                j = max((i for i in chay), key=lambda i: nen[i]["gio"])
                nen[j].update(chay=False, t_doi=t)
                f = min(F_MAX, f * 1.8)
                sk(t, "Dàn nóng", f"Tải nhỏ – dừng mô-đun {j + 1}")
                t_giam = 0.0
            chay = [i for i in range(2) if nen[i]["chay"]]
            # quạt dàn nóng (lệnh u_dn theo thang log: tốc độ quạt + số đoạn dàn tham gia; 0 = dàn cô lập)
            if vai_tro == "ngung":
                u_dn += 0.008 * min(6.0, max(-6.0, Tc_do - tc_muc))
                if Tc_do > 52:
                    u_dn += 0.12                        # áp suất cao: quạt dàn nóng tăng nhanh
            else:
                if f <= F_MIN + 0.5 and Tc_do > tc_muc + 2:
                    # sưởi tải nhỏ: tần số tối thiểu vẫn thừa nhiệt – giảm quạt dàn nóng để hạ năng suất nhận nhiệt
                    u_dn -= 0.01 * min(6.0, Tc_do - tc_muc - 2)
                else:
                    u_dn += 0.05
                if Te_do < -12:
                    u_dn += 0.12
            u_dn = min(max(u_dn, 0.0), 1.0)
        quat_dn = 0.0 if xa_da else Q_MIN_DN * (1 / Q_MIN_DN) ** u_dn
        # ================= 3. Phía môi chất =================
        dan = {}
        for p in PHONG:
            r = phong[p.so]
            if r["mode"] is None or r["ma"]:
                continue
            T_vao = Tn if p.kieu_dan.gio_tuoi else r["T"]
            sc_p = sc_dan_on and p.so == dan_sc
            m_hs = 0.04 if (sc_p and cd.su_co == "eev_ket_dong") else 1.0
            ep = 0.5 if (sc_p and cd.su_co == "eev_ket_mo") else 0.0
            loc = (1 - cd.muc / 100) if (sc_p and cd.su_co == "loc_ban") else 1.0
            if r["xung_dot"]:
                r.update(tt=5, quat="L")             # khác chế độ hệ thống: chỉ chạy quạt
                continue
            if dang_doi:
                r.update(tt=11, quat="L" if r["mode"] == "lanh" else "0", hot=0.0)
                continue
            q_yc = None
            if p.kieu_dan.gio_tuoi:
                C_gt = TS[p.so].q_lanh / 28.0
                q_yc = C_gt * (Tn - 18.0) * 1.6 if r["mode"] == "lanh" else C_gt * 1.2 * (25.0 - Tn)
                q_yc = max(q_yc, 0.0)
            if r["mode"] == "lanh":
                if r["thermo"]:
                    e_ = r["T"] - cai[p.so]["t_dat"]
                    r["quat"] = "H" if e_ > 1.5 or p.kieu_dan.gio_tuoi else ("M" if e_ > 0.7 else "L")
                    vt = "lanh"
                    r["tt"] = 10 if hoi_dau else 1
                else:
                    r["quat"] = "L" if not p.kieu_dan.gio_tuoi else "H"
                    vt = "lanh_nghi"
                    r["tt"] = 7 if p.kieu_dan.gio_tuoi else (10 if hoi_dau else 2)
                if hoi_dau:
                    ep = max(ep, 0.35)
                dan[p.so] = TrangThaiDan(vt, T_vao, QUAT[r["quat"]] * loc, q_yc=q_yc, m_max_hs=m_hs,
                                         eev_mo_cuong_buc=ep)
            else:
                if xa_da:
                    r["quat"] = "0"; r["tt"] = 8; r["hot"] = 0.0
                    dan[p.so] = TrangThaiDan("lanh_nghi", T_vao, 0.12, m_max_hs=1.0, eev_mo_cuong_buc=0.4)
                    continue
                if r["thermo"] and dao_hong:
                    # van 4 ngả kẹt: dàn không nóng lên, khởi động nóng không kết thúc; dàn thực chất đang bay hơi
                    r["quat"] = "0"; r["tt"] = 9; r["hot"] = 0.0
                    dan[p.so] = TrangThaiDan("lanh", T_vao, 0.03 * loc, m_max_hs=m_hs)
                    continue
                if dao_hong:
                    r["hot"] = 0.0; r["quat"] = "LL"; r["tt"] = 4
                    dan[p.so] = TrangThaiDan("lanh_nghi", T_vao, 0.3 * loc, m_max_hs=m_hs)
                    continue
                if r["thermo"]:
                    r["hot"] += DT
                    if r["hot"] < 90:
                        r["quat"] = "0"; r["tt"] = 9
                    else:
                        e_ = cai[p.so]["t_dat"] - r["T"]
                        r["quat"] = "H" if e_ > 1.5 or p.kieu_dan.gio_tuoi else ("M" if e_ > 0.7 else "L")
                        r["tt"] = 3
                    vt = "suoi"
                else:
                    r["hot"] = 0.0
                    r["quat"] = "LL" if not p.kieu_dan.gio_tuoi else "H"
                    vt = "suoi_nghi"
                    r["tt"] = 7 if p.kieu_dan.gio_tuoi else 4
                # khởi động nóng: quạt dừng nhưng dàn vẫn nhả nhiệt (đối lưu tự nhiên + tích nhiệt vỏ dàn)
                quat_mh = 0.3 if r["tt"] == 9 else max(QUAT[r["quat"]], 0.08)
                dan[p.so] = TrangThaiDan(vt, T_vao, quat_mh * loc, q_yc=q_yc, m_max_hs=m_hs)
        kq_moi = None
        if chay:
            x_them = max(0.0, (e["thieu"] - 0.08)) * 1.5
            for lan in range(3):
                dk = DieuKienHe(f=tuple(f if nen[i]["chay"] else 0.0 for i in range(2)), vai_tro_dn=vai_thuc,
                                quat_dn=0.3 if xa_da else quat_dn, dan_dn=(0 if e["quat_dn_hong"] else 1, 1),
                                T_ngoai=4.0 if xa_da else Tn, dan=dan,
                                k_ban_dn=1 - e["ban_dn"], x_long_them=x_them,
                                sc_dn_them=40 * e["du"] if vai_thuc == "ngung" else 0.0,
                                k_dn_ngap=(1 - 1.2 * e["du"]) if vai_thuc == "ngung" else 1.0,
                                bang=min(1.0, bang), hs_lanh=hs_lanh, hs_suoi=hs_suoi, bypass=bp)
                kq_moi, z_moi = giai(dk, z)
                if kq_moi is None or not kq_moi["hoi_tu"] or lan == 2:
                    break
                cao, nong, thap = kq_moi["Tc"] > 59.0, kq_moi["T2"] > 114.0, kq_moi["Te"] < -25.0
                if not (cao or nong or thap):
                    break
                # điều khiển bảo vệ tác động nhanh (trước khi rơ-le/cảm biến bảo vệ phải ngắt máy)
                if f > F_MIN + 0.5:
                    f = max(F_MIN, 0.6 * f)
                else:
                    bp = min(BP_MAX, bp + 0.3)
                if cao and not xa_da:
                    u_dn = 1.0 if vai_tro == "ngung" else max(0.0, u_dn - 0.3)
                    quat_dn = Q_MIN_DN * (1 / Q_MIN_DN) ** u_dn
                gioi_han = "áp suất cao" if cao else "nhiệt độ đầu đẩy" if nong else "áp suất thấp"
            if kq_moi is not None:
                z = z_moi if kq_moi["hoi_tu"] else None
                Te_do, Tc_do = kq_moi["Te"], kq_moi["Tc"]
                if not kq_moi["hoi_tu"]:
                    # máy nén dư công suất so với các dàn đang làm việc: giảm nhanh tần số, mở bypass
                    if f > F_MIN + 0.5:
                        f = max(F_MIN, f - 10.0)
                    else:
                        bp = min(BP_MAX, bp + 0.15)
                    gioi_han = "mất cân bằng tải"
                    kq_moi = None
            else:
                z = None
                if f > F_MIN + 0.5:
                    f = max(F_MIN, f - 10.0)
                else:
                    bp = min(BP_MAX, bp + 0.15)
        else:
            z = None
            Te_do += (min(Tn, 25) - 2 - Te_do) * (1 - math.exp(-DT / 600))
            Tc_do += (Tn + 1 - Tc_do) * (1 - math.exp(-DT / 600))
        kq = kq_moi

        # ================= 4. Bảo vệ, mã lỗi dàn nóng =================
        if kq is not None and not loi_he:
            ma_trip = None
            if kq["Tc"] >= 62.5:
                ma_trip = ("E3", f"rơ-le áp suất cao tác động ({(kq['Pc'] / 1e6 - 0.101):.2f} MPa)")
            elif kq["T2"] >= 120:
                ma_trip = ("F3", f"nhiệt độ đầu đẩy {kq['T2']:.0f} °C")
            elif kq["Te"] <= -30:
                ma_trip = ("E4", f"áp suất thấp ({kq['Pe'] / 1e6 - 0.101:.2f} MPa)")
            if ma_trip:
                ma, ly = ma_trip
                dem_loi[ma] = [x for x in dem_loi[ma] if t - x < 3600] + [t]
                for i in range(2):
                    if nen[i]["chay"]:
                        nen[i].update(chay=False, t_doi=t)
                if len(dem_loi[ma]) >= 3:
                    loi_he = ma
                    sk(t, "Dàn nóng", f"{ma} – {ly}: tác động 3 lần trong 60 phút – KHÓA HỆ THỐNG", "alarm")
                else:
                    t_cho_lai = t + 300
                    sk(t, "Dàn nóng", f"Bảo vệ: {ly} – dừng máy nén, tự khởi động lại sau 5 phút (lần {len(dem_loi[ma])})", "alarm")
                kq = None
        # phát hiện thiếu môi chất
        if kq is not None and vai_tro == "ngung" and nhu_cau_l > 0:
            mo_tb = [kq["bay"][s][5] for s in kq["bay"] if dan[s].vai_tro == "lanh"]
            if (mo_tb and f >= 30 and sum(x >= 0.95 for x in mo_tb) >= 0.5 * len(mo_tb)
                    and (kq["x_long"] > 0.02 or kq["T_hut"] - kq["Te"] > 12)):
                t_u0 += DT
            else:
                t_u0 = max(0.0, t_u0 - DT)
            if t_u0 >= 600 and not u0:
                u0 = True
                sk(t, "Dàn nóng", "U0 – phát hiện thiếu môi chất lạnh (EEV các dàn mở gần hết, độ quá nhiệt cao)", "alarm")

        # ================= 5. Hồi dầu, xả đá =================
        if chay:
            gio_nen += DT
            for i in chay:
                nen[i]["gio"] += DT / 3600
        if chay and not hoi_dau and not xa_da and gio_nen >= CHU_KY_HOI_DAU:
            t_hoi_dau_den = t + T_HOI_DAU
            gio_nen = 0.0
            so_hoi_dau += 1
            sk(t, "Dàn nóng", "Bắt đầu HỒI DẦU: tăng tần số, mở EEV các dàn lạnh làm lạnh để kéo dầu về máy nén (6 phút)")
        if kq is not None and vai_thuc == "bay_hoi" and not xa_da and Tn < 7.0 and kq["Te"] < -1.0:
            bang += (-1.0 - kq["Te"]) * (abs(kq["Q_dn"]) / 60.0) * DT / (3600 * 6)
        if bang >= 1.0 and not xa_da and chay:
            t_xa_da_den = t + 300 + 300 * min(1.0, bang - 1.0)
            so_xa_da += 1
            sk(t, "Dàn nóng", "XẢ ĐÁ dàn nóng: dàn nóng chuyển làm dàn ngưng, quạt dàn nóng dừng, "
                              "các dàn đang sưởi dừng quạt (remote hiện XẢ ĐÁ)")
        if xa_da:
            bang = max(0.0, bang - DT / 300)
            if t + DT >= t_xa_da_den:
                sk(t, "Dàn nóng", "Kết thúc xả đá – các dàn sưởi khởi động nóng lại")
                f, bp = F_MIN, 0.6
                for p in PHONG:
                    phong[p.so]["hot"] = 0.0

        # ================= 6. Nhiệt độ phòng =================
        Ql = Qs = 0.0
        for p in PHONG:
            r = phong[p.so]
            Q = 0.0
            r.update(eev=0.0, sh=None, sc=None)
            if kq is not None and p.so in kq["bay"]:
                rr = kq["bay"][p.so]
                Q = -rr[0]
                r.update(eev=rr[5], sh=rr[3], sc=None)
                Ql += rr[0]
            elif kq is not None and p.so in kq["ngung"]:
                rr = kq["ngung"][p.so]
                Q = rr[0]
                r.update(eev=rr[4], sc=rr[3], sh=None)
                Qs += rr[0]
            if r["mode"] is None or r["ma"]:
                r["tt"] = 6 if r["ma"] else (12 if khan else 0)
                r["quat"] = "0"
            r["Q"] = Q
            if p.kieu_dan.gio_tuoi:
                r["T"] = Tn + (Q * (0.6 if Q < 0 else 1.0)) / max(TS[p.so].q_lanh / 28.0, 0.1) if r["mode"] else Tn
                continue
            A = p.dien_tich
            UA = (0.003 if p.huong == "trong" else 0.012) * A
            co_nguoi = g0_ <= h < g1_ if (g0_ := p.lich[0]) < (g1_ := p.lich[1]) else True
            q_trong = (p.nhiet_trong * (1.0 if co_nguoi else 0.25) + p.nguoi * 0.1 * (1 if co_nguoi else 0)) * cd.tai / 100
            q_nang = 0.07 * A * nang(cd, t, p.huong) * k_nang * (0 if p.huong == "trong" else 1)
            q_quat = 0.05 * QUAT.get(r["quat"], 0) * TS[p.so].q_lanh / 5
            Q_kk = Q * (SHR if Q < 0 else 1.0)
            # 2 nút nhiệt: không khí + đồ đạc (nhanh) và kết cấu bao che (chậm, tích nhiệt lớn)
            Hk = 0.03 * A
            dQ = (0.5 * UA * (Tn - r["T"]) + Hk * (r["Tk"] - r["T"]) + 0.6 * q_trong + 0.4 * q_nang + q_quat
                  + Q_kk / k_tai[p.so])
            dQk = 0.5 * UA * (Tn - r["Tk"]) + Hk * (r["T"] - r["Tk"]) + 0.4 * q_trong + 0.6 * q_nang
            kk = k_tai[p.so]
            r["T"] += dQ * kk * DT / ((40.0 * A + 800) * kk ** 0.5)
            r["Tk"] += dQk * kk * DT / ((300.0 * A + 3000) * kk ** 0.5)
        tong["E"] += (kq["W"] if kq else 0.0) * DT / 3600
        tong["Ql"] += Ql * DT / 3600
        tong["Qs"] += Qs * DT / 3600
        if chay:
            tong["gio"] += DT / 3600

        # ================= 7. Báo động =================
        bd = 0
        if loi_he:
            bd |= 1 << BIT[loi_he]
        if u0:
            bd |= 1 << BIT["U0"]
        if e["nen_hong"]:
            bd |= 1 << BIT["E5"]
        if e["quat_dn_hong"]:
            bd |= 1 << BIT["E7"]
        for p in PHONG:
            m = phong[p.so]["ma"]
            if m in BIT:
                bd |= 1 << BIT[m]
        if gioi_han == "áp suất cao":
            bd |= 1 << BIT["HP_GH"]
        if xa_da:
            bd |= 1 << BIT["XA_DA"]
        if hoi_dau:
            bd |= 1 << BIT["HOI_DAU"]
        if sc_dan_on and cd.su_co == "loc_ban" and t - cd.t_su_co * 3600 > 1800:
            bd |= 1 << BIT["LOC"]
        if dang_doi:
            bd |= 1 << BIT["DOI"]
        if any(phong[p.so]["xung_dot"] for p in PHONG):
            bd |= 1 << BIT["XUNG_DOT"]
        if khan:
            bd |= 1 << BIT["KHAN"]
        if cs < 100:
            bd |= 1 << BIT["CS"]
        if bd != bd_truoc:
            for b, (ma, ten) in enumerate(BAO_DONG):
                if bd & (1 << b) and not bd_truoc & (1 << b) and ma not in ("XA_DA", "HOI_DAU", "DOI", "XUNG_DOT", "KHAN", "CS"):
                    sk(t, "Báo động", "⚠ " + ten, "alarm")
            bd_truoc = bd

        # ================= 8. Ghi =================
        if buoc % buoc_ghi == 0:
            on = kq is not None
            R = lambda v, n=1: None if v is None else round(float(v), n)
            g("t", t); g("Tn", R(Tn)); g("vai", 1 if vai_thuc == "ngung" else 2); g("he", 1 if he == "lanh" else 2)
            g("doi", int(dang_doi)); g("quat_dn", R(quat_dn * 100, 0))
            g("nen", [int(nen[i]["chay"]) * (1 if i in kha_dung else 0) + (2 if i not in kha_dung else 0) for i in range(2)])
            g("f", R(f if chay else 0, 0)); g("loi", loi_he); g("u0", int(u0)); g("bd", bd)
            g("hd", int(hoi_dau)); g("bp", R(bp * 100 if chay else 0, 0)); g("xd", int(xa_da)); g("bang", R(bang, 2)); g("gh", gioi_han)
            g("te_muc", R(te_muc)); g("tc_muc", R(tc_muc)); g("khan", int(khan)); g("cs", round(cs))
            for k in ("Te", "Tc", "T2", "T_hut", "W", "m", "Q_lanh", "Q_suoi", "Q_dn", "x_long", "h1", "h2", "h_long"):
                g(k, R(kq[k], 3 if k in ("m", "x_long") else 1) if on else None)
            g("Pe", R((kq["Pe"] / 1e6 - 0.101325), 3) if on else R(tc.p_sat(Te_do) / 1e6 - 0.101325, 3))
            g("Pc", R((kq["Pc"] / 1e6 - 0.101325), 3) if on else R(tc.p_sat(Tc_do) / 1e6 - 0.101325, 3))
            d = []
            for p in PHONG:
                r, c_ = phong[p.so], cai[p.so]
                hr = None
                if on and p.so in kq["bay"]:
                    hr = kq["bay"][p.so][2]
                elif on and p.so in kq["ngung"]:
                    hr = kq["ngung"][p.so][2]
                d.append([R(r["T"]), r["tt"], R(r["Q"], 2), r["quat"], round(r["eev"] * 2000) if r["eev"] else 0,
                          R(r["sh"]), R(r["sc"]), r["ma"], R(hr, 1),
                          {"lanh": 1, "suoi": 2}.get(r["muon"] if r["xung_dot"] else r["mode"], 0),
                          # bộ điều khiển trung tâm: nhiệt độ đặt hiệu lực, khóa remote (1 bật/tắt, 2 chế độ, 4 nhiệt độ),
                          # chế độ đặt (0 Auto, 1 Lạnh, 2 Sưởi, 3 gió tươi), lệnh bật, đang setback
                          R(c_["t_dat"]), sum(KHOA_BIT[k] for k in c_["khoa"] if k in KHOA_BIT),
                          3 if p.kieu_dan.gio_tuoi else {"Lạnh": 1, "Sưởi": 2}.get(c_["che_do"], 0), int(c_["on"]),
                          int(bool(c_["sbm"]))])
            g("dan", d)

    tk_out = dict(tong)
    tk_out.update(COP=(tong["Ql"] + tong["Qs"]) / tong["E"] if tong["E"] > 0.1 else None, so_xa_da=so_xa_da,
                  so_hoi_dau=so_hoi_dau, so_doi=so_doi, nen=[dict(gio=nen[i]["gio"], so_kd=nen[i]["so_kd"]) for i in range(2)],
                  thiet_ke=tk)
    ghi.pop("_e5", None); ghi.pop("_e7", None)
    for c in cai.values():
        c["t_dat"] = c["t_cai"]
    return dict(ghi=ghi, su_kien=su_kien, thong_ke=tk_out, kc_ghi=kc, cai_dat=cd, cai_phong=cai)
