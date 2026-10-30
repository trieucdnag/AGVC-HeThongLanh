"""Danh mục thiết bị của hệ VRV thu hồi nhiệt (kiểu Daikin VRV IV Heat Recovery, R410A) và kiểm tra thiết kế.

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
    bs: str = ""                # hộp BS

    @property
    def kieu_dan(self) -> KieuDan:
        return KIEU[self.kieu]

    @property
    def q_lanh(self) -> float:
        bang = CONG_SUAT_GT if self.kieu_dan.gio_tuoi else CONG_SUAT
        return bang[self.chi_so][0]

    @property
    def q_suoi(self) -> float:
        bang = CONG_SUAT_GT if self.kieu_dan.gio_tuoi else CONG_SUAT
        return bang[self.chi_so][1]


PHONG = [
    # ---- Tầng 1: hộp BS1 (6 cổng)
    Phong(1, "Sảnh chính", 1, "FXFQ", 71, "N", 90, 15, 1.0, (6, 22), bs="BS1"),
    Phong(2, "Phòng chờ", 1, "FXUQ", 71, "Đ", 70, 14, 0.8, (7, 21), bs="BS1"),
    Phong(3, "Nhà hàng", 1, "FXMQ", 100, "T", 110, 40, 2.0, (6, 22), bs="BS1"),
    Phong(4, "Phòng ăn nhân viên", 1, "FXHQ", 50, "B", 50, 15, 0.8, (10, 14), bs="BS1"),
    Phong(5, "Cấp gió tươi", 1, "FXMQ-MF", 125, "ngoài", 0, 0, 0.0, (6, 22), bs="BS1"),
    # ---- Tầng 2: hộp BS2 (6 cổng)
    Phong(6, "Văn phòng mở", 2, "FXSQ", 63, "N", 70, 12, 2.2, (7, 18), bs="BS2"),
    Phong(7, "Phòng họp", 2, "FXZQ", 32, "trong", 30, 12, 0.6, (8, 17), bs="BS2"),
    Phong(8, "Phòng giám đốc", 2, "FXDQ", 32, "Đ", 30, 3, 0.5, (8, 17), bs="BS2"),
    Phong(9, "Phòng kế toán", 2, "FXCQ", 40, "B", 40, 6, 1.2, (7, 17), bs="BS2"),
    Phong(10, "Phòng máy chủ", 2, "FXAQ", 25, "trong", 15, 0, 2.6, (0, 24), che_do="Lạnh", t_dat=22.0, bs="BS2"),
    # ---- Tầng 3: hộp BS3 (4 cổng)
    Phong(11, "Phòng nghỉ", 3, "FXNQ", 32, "B", 30, 2, 0.3, (0, 24), t_dat=25.0, bs="BS3"),
    Phong(12, "Thư viện", 3, "FXLQ", 32, "Đ", 35, 8, 0.5, (8, 20), bs="BS3"),
    Phong(13, "Hành lang", 3, "FXEQ", 25, "trong", 40, 4, 0.3, (6, 22), t_dat=25.0, bs="BS3"),
    Phong(14, "Phòng góc", 3, "FXKQ", 40, "T", 35, 4, 0.6, (8, 20), bs="BS3"),
]

BS = {"BS1": ("BS6Q", 6, 1), "BS2": ("BS6Q", 6, 2), "BS3": ("BS4Q", 4, 3)}      # (kiểu, số cổng, tầng)


# ---------------------------------------------------------------------------
# Dàn nóng
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class DanNong:
    ten: str = "Dàn nóng thu hồi nhiệt 30 HP (mô-đun 14 HP + 16 HP)"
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
# Kích thước ống (mm) theo tổng chỉ số dàn lạnh phía sau: (ống hút, ống gas cao/hạ áp, ống lỏng)
BANG_ONG_3 = [(150, (15.9, 12.7, 9.5)), (200, (19.1, 15.9, 9.5)), (290, (22.2, 19.1, 9.5)),
              (420, (28.6, 19.1, 12.7)), (640, (28.6, 22.2, 15.9)), (920, (34.9, 28.6, 19.1)),
              (10 ** 6, (41.3, 34.9, 19.1))]
# BS -> dàn lạnh (2 ống): (ống gas, ống lỏng)
def ong_dan_lanh(chi_so: int) -> tuple:
    if chi_so <= 50:
        return 12.7, 6.4
    if chi_so <= 140:
        return 15.9, 9.5
    if chi_so <= 200:
        return 19.1, 9.5
    return 22.2, 9.5


# Ống chính từ dàn nóng (30 HP)
ONG_CHINH_30HP = (34.9, 28.6, 19.1)
# kg gas bổ sung trên 1 m ống lỏng (R410A)
GAS_M = {22.2: 0.37, 19.1: 0.26, 15.9: 0.18, 12.7: 0.12, 9.5: 0.059, 6.4: 0.022}

GIOI_HAN = dict(
    ty_le_min=50, ty_le_max=130, ty_le_max_gio_tuoi=100, gio_tuoi_max=30,
    dai_thuc_max=165, dai_td_max=190, tong_max=1000, nhanh_dau_max=40, nhanh_dau_max_dk=90,
    cao_nd_max=50, cao_nd_max_dk=90, cao_dl_max=15, cao_dl_max_dk=30,
    bs_dl_max=40,
)
TD_CO = 0.5      # m chiều dài tương đương mỗi co 90°
TD_REFNET = 0.5  # m mỗi bộ chia gas REFNET (quy ước 0,5 m)


def ong_theo_chi_so(tong: int) -> tuple:
    for gh, kt in BANG_ONG_3:
        if tong < gh:
            return kt
    return BANG_ONG_3[-1][1]


@dataclass
class DoanOng:
    ten: str
    dai: float
    co: int
    chi_so: int
    ba_ong: bool                    # True: 3 ống (dàn nóng – BS); False: 2 ống (BS – dàn lạnh)
    chinh: bool = False


# Bố trí mặc định: dàn nóng trên mái, ống đứng xuống 3 tầng; mỗi tầng một hộp BS nhiều cổng
CHIEU_DAI_MAC_DINH = dict(
    chinh=12.0, co_chinh=4,          # dàn nóng -> REFNET 1 (trên mái + xuống tầng 3)
    dung_23=4.0, dung_12=4.0,         # ống đứng giữa các REFNET tầng 3 -> 2 -> 1
    nhanh_bs={"BS3": 3.0, "BS2": 3.0, "BS1": 3.0},
    bs_dl={1: 14, 2: 8, 3: 20, 4: 24, 5: 6, 6: 12, 7: 6, 8: 15, 9: 20, 10: 25, 11: 10, 12: 16, 13: 8, 14: 22},
    cao_dn_tren=True, cao_dn=12.0,    # dàn nóng cao hơn dàn lạnh thấp nhất 12 m
    cao_tang=4.0,
)


def kiem_tra_thiet_ke(dai: dict | None = None) -> dict:
    """Kiểm tra tỉ lệ kết nối, chiều dài, chênh cao, chọn kích thước ống và tính lượng gas nạp bổ sung."""
    d = {**CHIEU_DAI_MAC_DINH, **(dai or {})}
    chi_so_bs = {b: sum(p.chi_so for p in PHONG if p.bs == b) for b in BS}
    tong = sum(p.chi_so for p in PHONG)
    gio_tuoi = sum(p.chi_so for p in PHONG if p.kieu_dan.gio_tuoi)
    # đoạn ống
    doan = [DoanOng("Dàn nóng → REFNET tầng 3 (ống chính)", d["chinh"], d["co_chinh"], tong, True, True)]
    doan.append(DoanOng("REFNET tầng 3 → REFNET tầng 2 (ống đứng)", d["dung_23"], 0,
                        chi_so_bs["BS2"] + chi_so_bs["BS1"], True))
    doan.append(DoanOng("REFNET tầng 2 → REFNET tầng 1 (ống đứng)", d["dung_12"], 0, chi_so_bs["BS1"], True))
    for b in ("BS3", "BS2", "BS1"):
        doan.append(DoanOng(f"REFNET → hộp {b} ({BS[b][0]})", d["nhanh_bs"][b], 2, chi_so_bs[b], True))
    for p in PHONG:
        doan.append(DoanOng(f"{p.bs} → dàn {p.so} {p.kieu} {p.chi_so} ({p.ten})", float(d["bs_dl"][p.so]), 2,
                            p.chi_so, False))
    hang, gas = [], 0.0
    tong_dai = 0.0
    for o in doan:
        if o.chinh:
            hut, cao_ha, long = ONG_CHINH_30HP
        elif o.ba_ong:
            hut, cao_ha, long = ong_theo_chi_so(o.chi_so)
        else:
            hut, long = ong_dan_lanh(o.chi_so)
            cao_ha = None
        kg = o.dai * GAS_M.get(long, 0.0)
        gas += kg
        tong_dai += o.dai
        hang.append(dict(doan=o.ten, dai=o.dai, chi_so=o.chi_so, hut=hut, cao_ha=cao_ha, long=long, gas=kg))
    # đường ống dài nhất: dàn nóng -> dàn lạnh xa nhất
    def duong(p):
        thuc = d["chinh"] + d["nhanh_bs"][p.bs] + d["bs_dl"][p.so]
        so_refnet = 1
        if p.tang <= 2:
            thuc += d["dung_23"]; so_refnet += 1
        if p.tang <= 1:
            thuc += d["dung_12"]; so_refnet += 1
        td = thuc + TD_CO * (d["co_chinh"] + 4) + TD_REFNET * so_refnet + 1.0   # + hộp BS ≈ 1 m
        nhanh_dau = thuc - d["chinh"]
        return thuc, td, nhanh_dau
    xa = max(PHONG, key=lambda p: duong(p)[0])
    thuc, td, nhanh_dau = duong(xa)
    cao_dl = (max(p.tang for p in PHONG) - min(p.tang for p in PHONG)) * d["cao_tang"]
    ty_le = tong / DAN_NONG.chi_so * 100
    gh = GIOI_HAN
    co_gt = gio_tuoi > 0
    kiem = [
        ("Tỉ lệ kết nối (tổng chỉ số dàn lạnh / chỉ số dàn nóng)", f"{ty_le:.1f} %",
         f"{gh['ty_le_min']}–{gh['ty_le_max_gio_tuoi'] if co_gt else gh['ty_le_max']} %"
         + (" (có dàn xử lý gió tươi)" if co_gt else ""),
         gh["ty_le_min"] <= ty_le <= (gh["ty_le_max_gio_tuoi"] if co_gt else gh["ty_le_max"])),
        ("Công suất dàn xử lý gió tươi / dàn nóng", f"{gio_tuoi / DAN_NONG.chi_so * 100:.1f} %",
         f"≤ {gh['gio_tuoi_max']} %", gio_tuoi / DAN_NONG.chi_so * 100 <= gh["gio_tuoi_max"]),
        (f"Chiều dài thực ống xa nhất (dàn {xa.so} – {xa.ten})", f"{thuc:.1f} m", f"≤ {gh['dai_thuc_max']} m",
         thuc <= gh["dai_thuc_max"]),
        ("Chiều dài tương đương ống xa nhất", f"{td:.1f} m", f"≤ {gh['dai_td_max']} m", td <= gh["dai_td_max"]),
        ("Tổng chiều dài ống (theo tuyến)", f"{tong_dai:.1f} m", f"≤ {gh['tong_max']} m", tong_dai <= gh["tong_max"]),
        ("REFNET đầu tiên → dàn lạnh xa nhất", f"{nhanh_dau:.1f} m",
         f"≤ {gh['nhanh_dau_max']} m (đến {gh['nhanh_dau_max_dk']} m nếu thỏa điều kiện)", nhanh_dau <= gh["nhanh_dau_max"]),
        ("Chênh cao dàn nóng – dàn lạnh", f"{d['cao_dn']:.1f} m",
         f"≤ {gh['cao_nd_max']} m (đến {gh['cao_nd_max_dk']} m nếu thỏa điều kiện)", d["cao_dn"] <= gh["cao_nd_max"]),
        ("Chênh cao giữa các dàn lạnh", f"{cao_dl:.1f} m",
         f"≤ {gh['cao_dl_max']} m (đến {gh['cao_dl_max_dk']} m nếu thỏa điều kiện)", cao_dl <= gh["cao_dl_max"]),
        ("Hộp BS → dàn lạnh dài nhất", f"{max(d['bs_dl'].values()):.1f} m", f"≤ {gh['bs_dl_max']} m",
         max(d["bs_dl"].values()) <= gh["bs_dl_max"]),
    ]
    for b, (kieu, cong, _) in BS.items():
        n = sum(1 for p in PHONG if p.bs == b)
        kiem.append((f"Số dàn lạnh nối hộp {b} ({kieu})", f"{n}", f"≤ {cong} cổng", n <= cong))
    # hệ số hiệu chỉnh năng suất theo chiều dài tương đương (và độ cao khi dàn nóng đặt thấp hơn dàn lạnh)
    giam_cao = 0.0 if d["cao_dn_tren"] else 0.002 * max(0.0, d["cao_dn"])
    hs_lanh = max(0.75, 1 - 0.0010 * max(0.0, td - 7.5) - giam_cao)
    hs_suoi = max(0.85, 1 - 0.0005 * max(0.0, td - 7.5))
    return dict(doan=hang, kiem=kiem, ty_le=ty_le, gas_bo_sung=gas, nap_tong=DAN_NONG.nap_san + gas,
                thuc=thuc, td=td, xa=xa.so, hs_lanh=hs_lanh, hs_suoi=hs_suoi, tong_chi_so=tong,
                chi_so_bs=chi_so_bs, tong_dai=tong_dai)
