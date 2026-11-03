"""Bộ điều khiển trung tâm (kiểu intelligent Touch Manager): phân bổ điện năng từng dàn, lịch sử lỗi, trạng thái tức thời.

Phân bổ điện năng dàn nóng cho từng dàn lạnh (tương tự chức năng PPD – Power Proportional Distribution):
  - mỗi khung ghi, công suất điện máy nén W chia cho các dàn theo tỉ lệ nhiệt lượng trao đổi |Q| của dàn
    (≈ độ mở van tiết lưu × thời gian thermo-on); khi không dàn nào trao đổi nhiệt (hồi dầu, xả đá…), chia theo
    năng suất định mức của các dàn đang bật;
  - cộng điện quạt dàn lạnh ước tính theo tốc độ quạt.
"""
from __future__ import annotations

import numpy as np

from .mo_phong import BAO_DONG, QUAT
from .thiet_bi import PHONG

# công suất quạt dàn lạnh ở tốc độ cao (kW) ≈ hệ số × năng suất lạnh định mức
K_QUAT = 0.010
K_QUAT_GIO_TUOI = 0.025
MA_HE = ("E3", "E4", "F3", "U0", "E5", "E7")
TRANG_THAI_HE = ("LOC", "KHAN", "CS")


def p_quat(p, q: str) -> float:
    return (K_QUAT_GIO_TUOI if p.kieu_dan.gio_tuoi else K_QUAT) * p.q_lanh * QUAT.get(q, 0.0)


def phan_bo_dien(G: dict, kc_s: float) -> dict:
    """Trả về mảng [khung, dàn] công suất phân bổ (kW): nén, quạt; kèm năng lượng (kWh) từng dàn."""
    n = len(G["t"])
    m = len(PHONG)
    W = np.array([x or 0.0 for x in G["W"]], dtype=float)
    Q = np.array([[abs(d[2] or 0.0) for d in r] for r in G["dan"]], dtype=float)
    dang_bat = np.array([[1.0 if (d[9] or (len(d) > 13 and d[13])) else 0.0 for d in r] for r in G["dan"]])
    dinh = np.array([p.q_lanh for p in PHONG])
    nen = np.zeros((n, m))
    for k in range(n):
        if W[k] <= 0:
            continue
        s = Q[k].sum()
        if s > 0.05:
            nen[k] = W[k] * Q[k] / s
        else:
            w = dang_bat[k] * dinh
            nen[k] = W[k] * w / w.sum() if w.sum() > 0 else W[k] * dinh / dinh.sum()
    quat = np.array([[p_quat(p, d[3]) for p, d in zip(PHONG, r)] for r in G["dan"]])
    h = kc_s / 3600
    lanh = np.array([[max(0.0, -(d[2] or 0.0)) for d in r] for r in G["dan"]])
    suoi = np.array([[max(0.0, d[2] or 0.0) for d in r] for r in G["dan"]])
    return dict(nen=nen, quat=quat, E_nen=nen.sum(0) * h, E_quat=quat.sum(0) * h,
                Q_lanh=lanh.sum(0) * h, Q_suoi=suoi.sum(0) * h,
                gio_chay=(Q > 0.05).sum(0) * h, gio_bat=(dang_bat > 0).sum(0) * h)


def lich_su_loi(G: dict, kc_s: float, su_kien: list) -> list:
    """Danh sách lỗi / thông báo: (t_bat_dau, t_ket_thuc | None, thiết bị, mã, nội dung, loại)."""
    ds = []
    ten_bd = dict(BAO_DONG)
    bd = np.array(G["bd"], dtype=np.int64)
    t = np.array(G["t"], dtype=float)
    bit = {ma: i for i, (ma, _) in enumerate(BAO_DONG)}

    def doan(mask):
        """Các đoạn liên tục True: [(i_bat_dau, i_ket_thuc | None)]."""
        out, i0 = [], None
        for i, v in enumerate(mask):
            if v and i0 is None:
                i0 = i
            elif not v and i0 is not None:
                out.append((i0, i)); i0 = None
        if i0 is not None:
            out.append((i0, None))
        return out

    for ma in MA_HE + TRANG_THAI_HE:
        mask = (bd >> bit[ma]) & 1
        for a, b in doan(mask):
            ds.append((float(t[a]), None if b is None else float(t[b]), "Dàn nóng" if ma not in ("KHAN", "CS", "LOC") else
                       ("Hệ thống" if ma != "LOC" else "Dàn lạnh"), ma if ma in MA_HE else "–", ten_bd[ma],
                       "Lỗi" if ma in MA_HE else "Trạng thái"))
    for k, p in enumerate(PHONG):
        ma = [r[k][7] or "" for r in G["dan"]]
        for code in sorted(set(ma) - {""}):
            for a, b in doan([x == code for x in ma]):
                ds.append((float(t[a]), None if b is None else float(t[b]), f"Dàn {p.so} – {p.ten}", code,
                           ten_bd.get(code, code), "Lỗi"))
    # tác động bảo vệ tức thời (dừng máy nén rồi tự chạy lại) – lấy từ nhật ký
    for e in su_kien:
        if e[3] == "alarm" and e[1] == "Dàn nóng" and e[2].startswith(("Bảo vệ", "E3", "F3", "E4")) and "KHÓA" not in e[2]:
            ds.append((float(e[0]), float(e[0]), "Dàn nóng", e[2][:2] if e[2][:2] in MA_HE else "–", e[2], "Bảo vệ"))
    ds.sort(key=lambda x: x[0])
    return ds


def chi_so_khung(G: dict, t_s: float) -> int:
    kc = (G["t"][1] - G["t"][0]) if len(G["t"]) > 1 else 60
    return int(min(len(G["t"]) - 1, max(0, round(t_s / kc))))


# ---------------------------------------------------------------------------
# Lịch vận hành (chương trình theo giờ, theo thứ) và liên động (interlocking) → lệnh có thời điểm
# ---------------------------------------------------------------------------
THU = ["T2", "T3", "T4", "T5", "T6", "T7", "CN"]      # ngày mô phỏng thứ nhất là Thứ Hai

LIEN_DONG = [
    dict(id="chay", vao="bao_chay", ten="Báo cháy → DỪNG KHẨN CẤP toàn bộ dàn lạnh",
         mo_ta="Ngõ vào số từ tủ báo cháy. Khi tác động: mọi dàn dừng, remote vô hiệu; khi phục hồi: hủy dừng khẩn "
               "(các dàn vẫn tắt, phải bật lại).", vao_ten="Tủ báo cháy", on="Có cháy", off="Bình thường", mac_dinh=True),
    dict(id="trom", vao="bao_trom", ten="Báo trộm BẬT (tòa nhà không người) → TẮT tất cả dàn lạnh",
         mo_ta="Hệ thống báo trộm được bật khi nhân viên đã về hết – không cần chạy điều hòa.",
         vao_ten="Hệ thống báo trộm", on="Đã bật", off="Đã tắt", mac_dinh=False),
    dict(id="cua", vao="cua_hop", ten="Cửa phòng họp MỞ → TẮT dàn 7; ĐÓNG → BẬT lại dàn 7",
         mo_ta="Tiếp điểm cửa (công tắc từ). Mở cửa lâu thì dừng dàn để tránh lãng phí.",
         vao_ten="Tiếp điểm cửa phòng họp", on="Mở", off="Đóng", mac_dinh=True),
]


def lich_thanh_lenh(lich: list, thoi_gian_h: float) -> list:
    """Chương trình lịch → lệnh: {id, ten, bat, gio, phut, thu[0..6], onoff 'bat'|'tat'|'', t_dat|None, che_do|'', dt[]}."""
    out = []
    so_ngay = int(np.ceil(thoi_gian_h / 24))
    for pr in lich:
        if not pr.get("bat", True):
            continue
        for d in range(so_ngay):
            if (d % 7) not in pr.get("thu", []):
                continue
            t = d * 86400 + int(pr.get("gio", 0)) * 3600 + int(pr.get("phut", 0)) * 60
            if t > thoi_gian_h * 3600:
                continue
            dt = tuple(sorted(int(x) for x in pr.get("dt", [])))
            if pr.get("onoff") in ("bat", "tat"):
                out.append((t, pr["onoff"], dt, None))
            if pr.get("che_do"):
                out.append((t, "che_do", dt, pr["che_do"]))
            if pr.get("t_dat") not in (None, ""):
                out.append((t, "t_dat", dt, float(pr["t_dat"])))
    return out


def lien_dong_thanh_lenh(bat: dict, vao: list) -> list:
    """Sự kiện ngõ vào [(t, ma_vao, trang_thai)] + liên động đang bật → lệnh."""
    out = []
    for t, ma, tt in vao:
        for ld in LIEN_DONG:
            if ld["vao"] != ma or not bat.get(ld["id"], ld["mac_dinh"]):
                continue
            if ld["id"] == "chay":
                out.append((t, "khan", (), bool(tt)))
            elif ld["id"] == "trom" and tt:
                out.append((t, "tat", (), None))
            elif ld["id"] == "cua":
                out.append((t, "tat" if tt else "bat", (7,), None))
    return out


def cai_dat_tai(lenh: list, t_s: float) -> dict:
    """Các cài đặt trung tâm hiệu lực tại thời điểm t_s (phát lại danh sách lệnh)."""
    from .mo_phong import gh4
    dv = {p.so: dict(gh=(None, None, None, None), khoa=frozenset(), sb=None) for p in PHONG}
    he = dict(cs=100.0, khan=False)
    for t, loai, dt, gt in sorted(lenh, key=lambda x: x[0]):
        if t > t_s + 1e-6:
            break
        if loai == "cs":
            he["cs"] = float(gt)
            continue
        if loai == "khan":
            he["khan"] = bool(gt)
            continue
        for so in (dt or dv.keys()):
            if loai == "gioi_han":
                dv[so]["gh"] = gh4(gt)
            elif loai == "khoa":
                dv[so]["khoa"] = frozenset(gt)
            elif loai == "setback":
                dv[so]["sb"] = tuple(gt) if gt else None
    return dict(dan=dv, **he)
