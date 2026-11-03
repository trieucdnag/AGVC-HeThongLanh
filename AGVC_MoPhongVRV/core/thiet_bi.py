"""Danh mục thiết bị của hệ VRV bơm nhiệt 2 ống (kiểu Daikin VRV IV Heat Pump, R410A) và kiểm tra thiết kế.

Số liệu dùng cho giảng dạy: chỉ số công suất, năng suất danh định, kích thước ống, giới hạn chiều dài và lượng gas
nạp bổ sung lấy theo các giá trị tham khảo thường gặp của dòng VRV R410A. Khi thiết kế thực tế phải tra
Engineering Data / Installation Manual của hãng cho đúng model.
"""
from __future__ import annotations

from dataclasses import dataclass, field

# ---------------------------------------------------------------------------
# Các kiểu dàn lạnh
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class KieuDan:
    ma: str             # mã dòng
    ten: str            # tên kiểu
    hinh: str           # khóa hình vẽ trên sơ đồ
    thoi: str           # mô tả hướng thổi / lắp đặt
    gio_tuoi: bool = False


KIEU = {
    "FXFQ": KieuDan("FXFQ", "Cassette âm trần thổi tròn 4 hướng", "cassette4", "Âm trần, thổi 360°"),
    "FXZQ": KieuDan("FXZQ", "Cassette âm trần 4 hướng 600×600", "cassette600", "Âm trần vừa ô trần 600×600"),
    "FXCQ": KieuDan("FXCQ", "Cassette âm trần 2 hướng", "cassette2", "Âm trần, thổi 2 phía"),
    "FXEQ": KieuDan("FXEQ", "Cassette âm trần 1 hướng", "cassette1", "Âm trần, thổi 1 phía"),
    "FXKQ": KieuDan("FXKQ", "Cassette góc", "goc", "Âm trần ở góc phòng, thổi chéo xuống"),
    "FXUQ": KieuDan("FXUQ", "Áp trần 4 hướng", "aptran4", "Treo dưới trần, thổi 4 hướng"),
    "FXHQ": KieuDan("FXHQ", "Áp trần", "aptran", "Treo dưới trần, thổi xa 1 hướng"),
    "FXAQ": KieuDan("FXAQ", "Treo tường", "treotuong", "Treo tường"),
    "FXDQ": KieuDan("FXDQ", "Nối ống gió mỏng (áp suất tĩnh thấp)", "ongmong", "Giấu trần, ống gió ngắn"),
    "FXSQ": KieuDan("FXSQ", "Nối ống gió áp suất tĩnh trung bình", "ongtb", "Giấu trần, ống gió vừa"),
    "FXMQ": KieuDan("FXMQ", "Nối ống gió áp suất tĩnh cao", "ongcao", "Giấu trần, ống gió dài, nhiều miệng gió"),
    "FXLQ": KieuDan("FXLQ", "Đặt sàn", "datsan", "Đặt sàn sát tường, thổi lên"),
    "FXNQ": KieuDan("FXNQ", "Đặt sàn giấu tường", "datsangiau", "Giấu trong hộc tường dưới cửa sổ"),
    "FXMQ-MF": KieuDan("FXMQ-MF", "Xử lý gió tươi", "giotuoi", "Xử lý 100 % gió ngoài trời cấp vào nhà", True),
}

# chỉ số công suất -> (năng suất lạnh kW, năng suất sưởi kW)
CONG_SUAT = {20: (2.2, 2.5), 25: (2.8, 3.2), 32: (3.6, 4.0), 40: (4.5, 5.0), 50: (5.6, 6.3), 63: (7.1, 8.0),
             71: (8.0, 9.0), 80: (9.0, 10.0), 100: (11.2, 12.5), 125: (14.0, 16.0), 140: (16.0, 18.0)}
# gió tươi FXMQ-MF: năng suất ứng với điều kiện gió ngoài thiết kế
CONG_SUAT_GT = {80: (14.0, 8.9), 125: (22.4, 13.9), 200: (28.0, 17.4), 250: (33.5, 21.0)}


@dataclass(frozen=True)
class Phong:
    so: int
    ten: str
    tang: int
    kieu: str
    chi_so: int
    huong: str                  # hướng ngoài: B, N, Đ, T, "trong"
    dien_tich: float            # m²
    nguoi: int                  # số người tối đa
    nhiet_trong: float          # kW thiết bị + đèn (tối đa)
    lich: tuple                 # (giờ bật, giờ tắt) – (0, 24) chạy suốt
    che_do: str = "Auto"        # "Auto" | "Lạnh" | "Sưởi"
    t_dat: float = 24.0

    @property
    def kieu_dan(self) -> KieuDan:
        return KIEU[self.kieu]

    @property
    def bo_chia(self) -> str:
        """Bộ chia gas REFNET chữ Y cấp cho dàn này (dàn cuối tuyến nối vào bộ chia cuối cùng của tầng)."""
        return BO_CHIA_DAN[self.so]

    @property
    def q_lanh(self) -> float:
        bang = CONG_SUAT_GT if self.kieu_dan.gio_tuoi else CONG_SUAT
        return bang[self.chi_so][0]

    @property
    def q_suoi(self) -> float:
        bang = CONG_SUAT_GT if self.kieu_dan.gio_tuoi else CONG_SUAT
        return bang[self.chi_so][1]


PHONG = [
    # Thứ tự trong mỗi tầng = thứ tự dọc tuyến ống tầng, tính từ trục ống đứng
    # ---- Tầng 1
    Phong(1, "Sảnh chính", 1, "FXFQ", 71, "N", 90, 15, 1.0, (6, 22)),
    Phong(2, "Phòng chờ", 1, "FXUQ", 71, "Đ", 70, 14, 0.8, (7, 21)),
    Phong(3, "Nhà hàng", 1, "FXMQ", 100, "T", 110, 40, 2.0, (6, 22)),
    Phong(4, "Phòng ăn nhân viên", 1, "FXHQ", 50, "B", 50, 15, 0.8, (10, 14)),
    Phong(5, "Cấp gió tươi", 1, "FXMQ-MF", 125, "ngoài", 0, 0, 0.0, (6, 22)),
    # ---- Tầng 2
    Phong(6, "Văn phòng mở", 2, "FXSQ", 63, "N", 70, 12, 2.2, (7, 18)),
    Phong(7, "Phòng họp", 2, "FXZQ", 32, "trong", 30, 12, 0.6, (8, 17)),
    Phong(8, "Phòng giám đốc", 2, "FXDQ", 32, "Đ", 30, 3, 0.5, (8, 17)),
    Phong(9, "Phòng kế toán", 2, "FXCQ", 40, "B", 40, 6, 1.2, (7, 17)),
    Phong(10, "Phòng bảo vệ", 2, "FXAQ", 25, "B", 15, 2, 0.4, (0, 24), t_dat=25.0),
    # ---- Tầng 3
    Phong(11, "Phòng nghỉ", 3, "FXNQ", 32, "B", 30, 2, 0.3, (0, 24), t_dat=25.0),
    Phong(12, "Thư viện", 3, "FXLQ", 32, "Đ", 35, 8, 0.5, (8, 20)),
    Phong(13, "Hành lang", 3, "FXEQ", 25, "trong", 40, 4, 0.3, (6, 22), t_dat=25.0),
    Phong(14, "Phòng góc", 3, "FXKQ", 40, "T", 35, 4, 0.6, (8, 20)),
]

# ---------------------------------------------------------------------------
# Bộ chia gas REFNET chữ Y (REFNET joint) – hệ 2 ống
# ---------------------------------------------------------------------------
# Sơ đồ: dàn nóng → ống chính → bộ chia R3 trên trục đứng tầng 3 (nhánh vào tầng 3, nhánh đi tiếp xuống)
# → bộ chia R2 trên trục tầng 2 → trục xuống tầng 1. Trên mỗi tầng, tuyến ống chạy trong trần, mỗi dàn lạnh
# rẽ từ một bộ chia Y{tầng}.{k}; dàn cuối tuyến nối vào bộ chia cuối cùng (không cần thêm bộ chia).
TANG = (3, 2, 1)
# Chọn kiểu bộ chia theo tổng chỉ số dàn lạnh phía sau (giá trị tham khảo dòng VRV IV bơm nhiệt R410A)
REFNET_Y = [(200, "KHRP26A22T"), (290, "KHRP26A33T"), (640, "KHRP26A72T"), (10 ** 6, "KHRP26A73T")]
REFNET_DAU = "KHRP26A73T"        # bộ chia đầu tiên sau dàn nóng chọn theo công suất dàn nóng (≥ 22 HP)


def kieu_refnet(chi_so: int) -> str:
    for gh, ma in REFNET_Y:
        if chi_so < gh:
            return ma
    return REFNET_Y[-1][1]


def tuyen_tang(t: int) -> list:
    """Các dàn lạnh của tầng t theo thứ tự dọc tuyến ống (gần trục đứng trước)."""
    return [p for p in PHONG if p.tang == t]


def _bo_chia_dan() -> dict:
    ra = {}
    for t in TANG:
        ds = tuyen_tang(t)
        for k, p in enumerate(ds, 1):
            ra[p.so] = f"Y{t}.{min(k, len(ds) - 1)}"
    return ra


BO_CHIA_DAN = _bo_chia_dan()


def danh_sach_bo_chia() -> list:
    """Danh sách bộ chia REFNET: dict(ma, vi_tri, tang, chi_so (phía sau), kieu)."""
    chi_so_tang = {t: sum(p.chi_so for p in tuyen_tang(t)) for t in TANG}
    tong = sum(chi_so_tang.values())
    ds = [dict(ma="R3", vi_tri="Trục đứng tầng 3 – bộ chia đầu tiên (nhánh vào tầng 3 / đi xuống)", tang=3,
               chi_so=tong, kieu=REFNET_DAU),
          dict(ma="R2", vi_tri="Trục đứng tầng 2 (nhánh vào tầng 2 / đi xuống tầng 1)", tang=2,
               chi_so=chi_so_tang[2] + chi_so_tang[1], kieu=kieu_refnet(chi_so_tang[2] + chi_so_tang[1]))]
    for t in TANG:
        dt = tuyen_tang(t)
        for k in range(1, len(dt)):
            sau = sum(p.chi_so for p in dt[k - 1:])
            nhanh = f"dàn {dt[k - 1].so}" + (f" và dàn {dt[k].so} (cuối tuyến)" if k == len(dt) - 1 else "")
            ds.append(dict(ma=f"Y{t}.{k}", vi_tri=f"Tuyến tầng {t} – rẽ nhánh {nhanh}", tang=t, chi_so=sau,
                           kieu=kieu_refnet(sau)))
    return ds


# ---------------------------------------------------------------------------
# Dàn nóng
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class DanNong:
    ten: str = "Dàn nóng bơm nhiệt 30 HP (mô-đun 14 HP + 16 HP)"
    hp: int = 30
    chi_so: int = 750
    q_lanh: float = 84.0            # kW
    q_suoi: float = 94.5            # kW
    modun: tuple = (("Mô-đun 1 – 14 HP", 14), ("Mô-đun 2 – 16 HP", 16))
    nap_san: float = 21.0           # kg R410A nạp sẵn tại nhà máy (giá trị giả định cho giảng dạy)


DAN_NONG = DanNong()

# ---------------------------------------------------------------------------
# Đường ống – kiểm tra thiết kế
# ---------------------------------------------------------------------------
# Kích thước ống (mm) theo tổng chỉ số dàn lạnh phía sau: (ống gas, ống lỏng)
BANG_ONG_2 = [(150, (15.9, 9.5)), (200, (19.1, 9.5)), (290, (22.2, 9.5)), (420, (28.6, 12.7)),
              (640, (28.6, 15.9)), (920, (34.9, 19.1)), (10 ** 6, (41.3, 19.1))]
# Nhánh từ bộ chia REFNET -> dàn lạnh: (ống gas, ống lỏng) theo chỉ số dàn
def ong_dan_lanh(chi_so: int) -> tuple:
    if chi_so <= 50:
        return 12.7, 6.4
    if chi_so <= 140:
        return 15.9, 9.5
    if chi_so <= 200:
        return 19.1, 9.5
    return 22.2, 9.5


# Ống chính từ dàn nóng (30 HP)
ONG_CHINH_30HP = (34.9, 19.1)
# kg gas bổ sung trên 1 m ống lỏng (R410A)
GAS_M = {22.2: 0.37, 19.1: 0.26, 15.9: 0.18, 12.7: 0.12, 9.5: 0.059, 6.4: 0.022}

GIOI_HAN = dict(
    ty_le_min=50, ty_le_max=130, ty_le_max_gio_tuoi=100, gio_tuoi_max=30,
    dai_thuc_max=165, dai_td_max=190, tong_max=1000, nhanh_dau_max=40, nhanh_dau_max_dk=90,
    cao_nd_max=50, cao_nd_max_dk=90, cao_dl_max=15, cao_dl_max_dk=30, nhanh_dl_max=40,
)
TD_CO = 0.5      # m chiều dài tương đương mỗi co 90°
TD_REFNET = 0.5  # m mỗi bộ chia gas REFNET (quy ước 0,5 m)


def ong_theo_chi_so(tong: int) -> tuple:
    for gh, kt in BANG_ONG_2:
        if tong < gh:
            return kt
    return BANG_ONG_2[-1][1]


@dataclass
class DoanOng:
    ten: str
    dai: float
    co: int
    chi_so: int
    truc: bool                      # True: ống chính / trục / tuyến tầng; False: nhánh bộ chia -> dàn lạnh
    chinh: bool = False


# Bố trí mặc định: dàn nóng trên mái, trục ống đứng xuống 3 tầng; mỗi tầng một tuyến ống trong trần với các bộ chia chữ Y
CHIEU_DAI_MAC_DINH = dict(
    chinh=12.0, co_chinh=4,           # dàn nóng -> bộ chia R3 (trên mái + xuống tầng 3)
    dung_23=4.0, dung_12=4.0,         # trục đứng R3 -> R2 -> tầng 1
    dau_tang={3: 3.0, 2: 3.0, 1: 3.0},   # trục đứng -> bộ chia đầu tuyến Y{t}.1
    # khoảng cách giữa hai bộ chia liên tiếp trên tuyến tầng (gán cho dàn rẽ ở bộ chia phía sau)
    doc={2: 6.0, 3: 7.0, 4: 6.0, 7: 6.0, 8: 6.0, 9: 6.0, 12: 7.0, 13: 7.0},
    # bộ chia -> dàn lạnh (dàn cuối tuyến: từ bộ chia cuối tới dàn)
    nhanh_dl={1: 3, 2: 4, 3: 5, 4: 4, 5: 6, 6: 3, 7: 3, 8: 4, 9: 3, 10: 6, 11: 3, 12: 4, 13: 3, 14: 7},
    cao_dn_tren=True, cao_dn=12.0,    # dàn nóng cao hơn dàn lạnh thấp nhất 12 m
    cao_tang=4.0,
)


def kiem_tra_thiet_ke(dai: dict | None = None) -> dict:
    """Kiểm tra tỉ lệ kết nối, chiều dài, chênh cao, chọn kích thước ống, bộ chia REFNET và tính lượng gas nạp bổ sung."""
    d = {**CHIEU_DAI_MAC_DINH, **(dai or {})}
    for k in ("dau_tang", "doc", "nhanh_dl"):
        d[k] = {**CHIEU_DAI_MAC_DINH[k], **{int(a): float(b) for a, b in dict(d.get(k) or {}).items()}}
    chi_so_tang = {t: sum(p.chi_so for p in tuyen_tang(t)) for t in TANG}
    tong = sum(p.chi_so for p in PHONG)
    gio_tuoi = sum(p.chi_so for p in PHONG if p.kieu_dan.gio_tuoi)
    # đoạn ống (hệ bơm nhiệt: 2 ống – ống gas và ống lỏng)
    doan = [DoanOng("Dàn nóng → bộ chia R3 (ống chính)", d["chinh"], d["co_chinh"], tong, True, True),
            DoanOng("R3 → R2 (trục đứng tầng 3 → 2)", d["dung_23"], 0, chi_so_tang[2] + chi_so_tang[1], True),
            DoanOng("R2 → tầng 1 (trục đứng tầng 2 → 1)", d["dung_12"], 1, chi_so_tang[1], True)]
    for t in TANG:
        ds = tuyen_tang(t)
        goc = {3: "R3", 2: "R2", 1: "trục đứng"}[t]
        doan.append(DoanOng(f"{goc} → Y{t}.1 (đầu tuyến tầng {t})", d["dau_tang"][t], 1, chi_so_tang[t], True))
        for k in range(2, len(ds)):
            p = ds[k - 1]
            doan.append(DoanOng(f"Y{t}.{k - 1} → Y{t}.{k} (tuyến tầng {t})", d["doc"][p.so], 0,
                                sum(x.chi_so for x in ds[k - 1:]), True))
        for p in ds:
            doan.append(DoanOng(f"{p.bo_chia} → dàn {p.so} {p.kieu} {p.chi_so} ({p.ten})", float(d["nhanh_dl"][p.so]),
                                2, p.chi_so, False))
    hang, gas = [], 0.0
    tong_dai = 0.0
    for o in doan:
        if o.chinh:
            ong_gas, long = ONG_CHINH_30HP
        elif o.truc:
            ong_gas, long = ong_theo_chi_so(o.chi_so)
        else:
            ong_gas, long = ong_dan_lanh(o.chi_so)
        kg = o.dai * GAS_M.get(long, 0.0)
        gas += kg
        tong_dai += o.dai
        hang.append(dict(doan=o.ten, dai=o.dai, chi_so=o.chi_so, gas_ong=ong_gas, long=long, gas=kg))

    # đường ống từ dàn nóng tới từng dàn lạnh
    def duong(p):
        ds = tuyen_tang(p.tang)
        k = ds.index(p) + 1
        thuc = d["chinh"] + d["dau_tang"][p.tang] + d["nhanh_dl"][p.so]
        so_bo_chia = 1                                  # R3
        co = d["co_chinh"] + 1 + 2                       # co đầu tuyến + 2 co nhánh
        if p.tang <= 2:
            thuc += d["dung_23"]; so_bo_chia += 1        # R2
        if p.tang <= 1:
            thuc += d["dung_12"]; co += 1
        kk = min(k, len(ds) - 1)                         # bộ chia mà dàn rẽ ra
        thuc += sum(d["doc"][ds[i - 1].so] for i in range(2, kk + 1))
        so_bo_chia += kk
        td = thuc + TD_CO * co + TD_REFNET * so_bo_chia
        return thuc, td, thuc - d["chinh"], so_bo_chia
    xa = max(PHONG, key=lambda p: duong(p)[0])
    thuc, td, nhanh_dau, so_bc = duong(xa)
    nhanh_max = max(PHONG, key=lambda p: d["nhanh_dl"][p.so])
    cao_dl = (max(p.tang for p in PHONG) - min(p.tang for p in PHONG)) * d["cao_tang"]
    ty_le = tong / DAN_NONG.chi_so * 100
    gh = GIOI_HAN
    co_gt = gio_tuoi > 0
    bo_chia = danh_sach_bo_chia()
    kiem = [
        ("Tỉ lệ kết nối (tổng chỉ số dàn lạnh / chỉ số dàn nóng)", f"{ty_le:.1f} %",
         f"{gh['ty_le_min']}–{gh['ty_le_max_gio_tuoi'] if co_gt else gh['ty_le_max']} %"
         + (" (có dàn xử lý gió tươi)" if co_gt else ""),
         gh["ty_le_min"] <= ty_le <= (gh["ty_le_max_gio_tuoi"] if co_gt else gh["ty_le_max"])),
        ("Công suất dàn xử lý gió tươi / dàn nóng", f"{gio_tuoi / DAN_NONG.chi_so * 100:.1f} %",
         f"≤ {gh['gio_tuoi_max']} %", gio_tuoi / DAN_NONG.chi_so * 100 <= gh["gio_tuoi_max"]),
        (f"Chiều dài thực ống xa nhất (dàn {xa.so} – {xa.ten}, qua {so_bc} bộ chia)", f"{thuc:.1f} m",
         f"≤ {gh['dai_thuc_max']} m", thuc <= gh["dai_thuc_max"]),
        ("Chiều dài tương đương ống xa nhất", f"{td:.1f} m", f"≤ {gh['dai_td_max']} m", td <= gh["dai_td_max"]),
        ("Tổng chiều dài ống (theo tuyến)", f"{tong_dai:.1f} m", f"≤ {gh['tong_max']} m", tong_dai <= gh["tong_max"]),
        ("Bộ chia REFNET đầu tiên (R3) → dàn lạnh xa nhất", f"{nhanh_dau:.1f} m",
         f"≤ {gh['nhanh_dau_max']} m (đến {gh['nhanh_dau_max_dk']} m nếu thỏa điều kiện)", nhanh_dau <= gh["nhanh_dau_max"]),
        (f"Bộ chia gần nhất → dàn lạnh (dài nhất: dàn {nhanh_max.so})", f"{d['nhanh_dl'][nhanh_max.so]:.1f} m",
         f"≤ {gh['nhanh_dl_max']} m", d["nhanh_dl"][nhanh_max.so] <= gh["nhanh_dl_max"]),
        ("Chênh cao dàn nóng – dàn lạnh", f"{d['cao_dn']:.1f} m",
         f"≤ {gh['cao_nd_max']} m (đến {gh['cao_nd_max_dk']} m nếu thỏa điều kiện)", d["cao_dn"] <= gh["cao_nd_max"]),
        ("Chênh cao giữa các dàn lạnh", f"{cao_dl:.1f} m",
         f"≤ {gh['cao_dl_max']} m (đến {gh['cao_dl_max_dk']} m nếu thỏa điều kiện)", cao_dl <= gh["cao_dl_max"]),
        ("Số bộ chia REFNET chữ Y", f"{len(bo_chia)}", f"= số dàn lạnh − 1 = {len(PHONG) - 1}",
         len(bo_chia) == len(PHONG) - 1),
    ]
    # hệ số hiệu chỉnh năng suất theo chiều dài tương đương (và độ cao khi dàn nóng đặt thấp hơn dàn lạnh)
    giam_cao = 0.0 if d["cao_dn_tren"] else 0.002 * max(0.0, d["cao_dn"])
    hs_lanh = max(0.75, 1 - 0.0010 * max(0.0, td - 7.5) - giam_cao)
    hs_suoi = max(0.85, 1 - 0.0005 * max(0.0, td - 7.5))
    return dict(doan=hang, kiem=kiem, ty_le=ty_le, gas_bo_sung=gas, nap_tong=DAN_NONG.nap_san + gas,
                thuc=thuc, td=td, xa=xa.so, hs_lanh=hs_lanh, hs_suoi=hs_suoi, tong_chi_so=tong,
                chi_so_tang=chi_so_tang, tong_dai=tong_dai, bo_chia=bo_chia)
