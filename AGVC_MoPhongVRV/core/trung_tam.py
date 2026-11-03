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
