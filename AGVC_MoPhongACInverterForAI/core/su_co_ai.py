"""Danh mục tình trạng máy dùng chung với dự án AI chẩn đoán máy điều hòa (AGVC_ChanDoanAC_MLP – huan_luyen/su_co.py).

6 tình trạng (đầu ra của MLP-1), 4 nhóm triệu chứng. Các nguyên nhân cho dấu hiệu giống nhau trên 4 cảm biến
(T gió hồi, T gió cấp, T dàn lạnh, công suất điện) được gộp chung một tình trạng:
- Thiếu gió dàn lạnh  = lưới lọc bẩn | dàn trao đổi nhiệt dàn lạnh bẩn | quạt lồng sóc bẩn | quạt dàn lạnh yếu: cả bốn làm
  lưu lượng gió qua dàn lạnh giảm, giảm trao đổi nhiệt giữa gas và gió (dàn bẩn còn giảm thêm hệ số truyền nhiệt);
- Giải nhiệt dàn nóng kém = dàn nóng bẩn | quạt dàn nóng yếu | quạt dàn nóng hỏng (động cơ, 0 % = không quay) | quẩn gió nóng.
Tách nguyên nhân giống app MophongACNonInverterforAI (thông số ban_loc, ban_dan_lanh, ban_long_soc, quat_lanh; quạt dàn nóng
yếu và hỏng cùng dùng thông số quat_nong – tốc độ tối đa còn đạt, chỉ khác dải mức).
Bỏ máy nén suy giảm (không thuộc phạm vi chẩn đoán). Hỏng tiết lưu (hư coil, kẹt thân van, hỏng board) mô phỏng bằng
mức nghẹt dòng môi chất qua van (van mở không đủ) – thông số nghet_tiet_luu, giữ tên khóa như dự án chẩn đoán.

Mức độ s ∈ [0, 1]: 0 = máy chuẩn, 1 = mức nặng nhất đã lập bảng. Giá trị thông số của mô hình nội suy tuyến tính theo
các mức muc (x = s·(n − 1)) – giống hệt su_co.tao_D của dự án chẩn đoán, nên số liệu app này sinh ra khớp với dữ liệu huấn luyện.
"""
from __future__ import annotations

import gzip
import hashlib
import json
import os
from pathlib import Path

DT_QUAN_GIO = 12.0       # K: gió vào dàn nóng nóng hơn ngoài trời ở s = 1 (khi máy nén chạy tần số tối đa)

LOP = [
    dict(ma="binh_thuong", nhom=0, ten="Bình thường", bien_the=[],
         khuyen="Máy hoạt động bình thường."),
    dict(ma="thieu_gas", nhom=1, ten="Thiếu gas (rò rỉ)",
         bien_the=[dict(ma="thieu_gas", ten="Thiếu gas", khoa="luong_gas", muc=[100, 90, 80, 70, 60, 50], dv="% định mức")],
         khuyen="Tìm điểm rò (mối loe, van dịch vụ, dàn), đo áp suất hút, xử lý rò rồi hút chân không, nạp gas theo khối lượng."),
    dict(ma="nghet_tiet_luu", nhom=1, ten="Hỏng tiết lưu (hư coil, kẹt thân van, hỏng board)",
         bien_the=[dict(ma="nghet_tiet_luu", ten="Hỏng tiết lưu (hư coil, kẹt thân van, hỏng board)", khoa="nghet_tiet_luu",
                        muc=[0, 20, 40, 60, 80], dv="% nghẹt (van mở không đủ)")],
         khuyen="Kiểm tra van EEV: đo điện trở các pha cuộn coil, nghe tiếng van chạy về khi cấp nguồn, kẹt thân / kim van; "
                "kiểm tra mạch điều khiển van trên board dàn nóng (nguồn 12 V, xung ra các pha)."),
    dict(ma="thieu_gio_dl", nhom=2,
         ten="Thiếu gió dàn lạnh (lưới lọc bẩn, dàn lạnh bẩn, lồng sóc bẩn hoặc quạt dàn lạnh yếu)",
         bien_the=[dict(ma="loc_ban", ten="Lưới lọc dàn lạnh bẩn", khoa="ban_loc", muc=[0, 20, 40, 60, 80, 100],
                        dv="% bẩn (100 % = bít gần kín)"),
                   dict(ma="dan_lanh_ban", ten="Dàn trao đổi nhiệt dàn lạnh bẩn (bụi, màng nhầy bám cánh)", khoa="ban_dan_lanh",
                        muc=[0, 20, 40, 60, 80, 100], dv="% bẩn"),
                   dict(ma="long_soc_ban", ten="Quạt lồng sóc bẩn (bụi bám cánh)", khoa="ban_long_soc",
                        muc=[0, 20, 40, 60, 80, 100], dv="% bẩn"),
                   dict(ma="quat_dl_yeu", ten="Quạt dàn lạnh yếu (động cơ quạt, mạch điều khiển quạt, tụ quạt)", khoa="quat_lanh",
                        muc=[100, 80, 60, 40, 20, 10], dv="% tốc độ tối đa còn đạt")],
         khuyen="Kiểm tra lần lượt: lưới lọc (vệ sinh); quạt lồng sóc (tháo vệ sinh cánh); dàn lạnh (xịt rửa, hóa chất vệ sinh "
                "dàn); tốc độ quạt dàn lạnh – quạt DC: đo nguồn 310 V DC, 15 V, tín hiệu điều khiển tốc độ Vsp và hồi tiếp FG "
                "trên board dàn lạnh; quạt AC: đo điện dung tụ quạt; quay nhẹ bằng tay kiểm tra bạc đạn. Dàn đã đóng băng: "
                "tắt máy nén, cho quạt chạy đến khi tan hết băng rồi mới kiểm tra."),
    dict(ma="giai_nhiet_kem", nhom=3,
         ten="Giải nhiệt dàn nóng kém (dàn nóng bẩn, quạt dàn nóng yếu, quạt dàn nóng hỏng hoặc quẩn gió nóng)",
         bien_the=[dict(ma="dan_nong_ban", ten="Dàn trao đổi nhiệt dàn nóng bẩn", khoa="ban_dan_nong", muc=[0, 20, 40, 60, 80],
                        dv="% bẩn"),
                   dict(ma="quat_dn_yeu", ten="Quạt dàn nóng yếu (board quạt DC, tụ quạt yếu)", khoa="quat_nong",
                        muc=[100, 85, 70, 55], dv="% tốc độ tối đa còn đạt"),
                   dict(ma="quat_dn_hong", ten="Quạt dàn nóng hỏng (động cơ kẹt bạc đạn, cháy cuộn dây, gãy cánh)",
                        khoa="quat_nong", muc=[100, 70, 40, 15, 0], dv="% tốc độ tối đa còn đạt (0 = không quay)"),
                   dict(ma="quan_gio", ten="Quẩn gió nóng (gió vào dàn nóng nóng hơn ngoài trời)", khoa="quan_gio",
                        muc=[0.0, DT_QUAN_GIO], dv="K (gió vào − ngoài trời, ở tần số tối đa)")],
         khuyen="Vệ sinh dàn nóng; kiểm tra quạt dàn nóng – quạt DC: đo nguồn 310 V DC, 15 V, tín hiệu Vsp, hồi tiếp FG trên "
                "board dàn nóng; quạt AC: đo điện dung tụ quạt; quay nhẹ bằng tay (kẹt bạc đạn), đo cuộn dây động cơ, xem cánh "
                "quạt; kiểm tra chỗ lắp: khoảng trống trước và sau dàn nóng, gió nóng dội tường quẩn lại, các dàn nóng thổi vào "
                "nhau, nắng chiếu trực tiếp."),
    dict(ma="du_gas", nhom=3, ten="Dư gas (nạp quá)",
         bien_the=[dict(ma="du_gas", ten="Dư gas", khoa="luong_gas", muc=[100, 110, 120], dv="% định mức")],
         khuyen="Đo áp suất, dòng điện; thu hồi và nạp lại đúng khối lượng định mức."),
]
NHOM = ["Bình thường", "Thiếu lưu lượng môi chất", "Thiếu gió dàn lạnh", "Áp suất ngưng tụ cao"]
TEN_LOP = [L["ten"] for L in LOP]
MA_LOP = [L["ma"] for L in LOP]
S_MIN = 0.15             # dưới mức này dự án chẩn đoán coi như chưa phân biệt được với máy chuẩn

# Thông số sự cố của mô hình ở máy chuẩn. may_nen_yeu, eev_ket luôn = 0 (app này không mô phỏng hai hư hỏng đó).
MAC_DINH = {"luong_gas": 100.0, "ban_dan_nong": 0.0, "ban_dan_lanh": 0.0, "ban_loc": 0.0, "ban_long_soc": 0.0,
            "nghet_tiet_luu": 0.0, "may_nen_yeu": 0.0, "quat_nong": 100.0, "quat_lanh": 100.0, "eev_ket": 0.0, "quan_gio": 0.0}


def lop(ma: str) -> dict:
    return next(L for L in LOP if L["ma"] == ma)


def bien_the(ma_lop: str, ma_bt: str | None = None) -> dict | None:
    L = lop(ma_lop)
    if not L["bien_the"]:
        return None
    return L["bien_the"][0] if ma_bt is None else next(b for b in L["bien_the"] if b["ma"] == ma_bt)


def muc_s(ma_lop: str, ma_bt: str | None = None) -> list[float]:
    """Các mức s đã lập bảng (s = i/(n − 1)); quẩn gió nóng: 4 bậc 0,25 ứng với các bảng 3, 6, 9, 12 K."""
    B = bien_the(ma_lop, ma_bt)
    if B is None:
        return [0.0]
    if B["khoa"] == "quan_gio":
        return [0.25, 0.5, 0.75, 1.0]
    n = len(B["muc"])
    return [round(i / (n - 1), 4) for i in range(1, n)]


def bang_muc(B: dict) -> list[float]:
    """Các giá trị thông số đã (hoặc sẽ) lập bảng trạng thái xác lập; giữa hai mức thì nội suy tuyến tính bảng.
    Quẩn gió nóng: lập bảng riêng mỗi 3 K (0–12 K), dùng chung cho app và dự án chẩn đoán AGVC_ChanDoanAC_MLP."""
    if B["khoa"] == "quan_gio":
        return [0.0, 3.0, 6.0, 9.0, DT_QUAN_GIO]
    return [float(v) for v in B["muc"]]


def gia_tri(ma_lop: str, ma_bt: str | None, s: float) -> float | None:
    """Giá trị thông số mô hình của nguyên nhân ở mức độ s (nội suy tuyến tính giữa các mức – như su_co.tao_D)."""
    B = bien_the(ma_lop, ma_bt)
    if B is None:
        return None
    muc = B["muc"]
    s = min(max(float(s), 0.0), 1.0)
    x = s * (len(muc) - 1)
    i = min(int(x), len(muc) - 2)
    a = x - i
    return float(muc[i] + a * (muc[i + 1] - muc[i]))


def su_co(ma_lop: str, ma_bt: str | None = None, s: float = 1.0) -> dict:
    """Dict thông số sự cố đầy đủ (theo MAC_DINH) cho mô hình."""
    sc = dict(MAC_DINH)
    B = bien_the(ma_lop, ma_bt)
    if B is not None and s > 0:
        sc[B["khoa"]] = round(gia_tri(ma_lop, ma_bt, s), 1)
    return sc


def mo_ta(ma_lop: str, ma_bt: str | None, s: float) -> str:
    """Chuỗi mô tả ngắn: «Thiếu gas · s = 0,60 · 70 % định mức»."""
    B = bien_the(ma_lop, ma_bt)
    if B is None:
        return "Bình thường"
    v = gia_tri(ma_lop, ma_bt, s)
    return f"{B['ten']} · s = {s:.2f} · {v:.0f} {B['dv']}".replace(".", ",", 1)


def nhom_cua(ma_lop: str) -> str:
    return NHOM[lop(ma_lop)["nhom"]]


# ------------------------------------------------------------ bộ đệm bảng trạng thái xác lập trên đĩa
THU_MUC_BANG = Path(__file__).parent / "bang_trang_thai"
_KHOA_GOC = ("luong_gas", "ban_dan_nong", "ban_dan_lanh", "nghet_tiet_luu", "may_nen_yeu", "quat_nong", "quat_lanh", "eev_ket")


def khoa_bang(mc: str, btu: int, sc: dict) -> str:
    """Tên tệp bảng trạng thái, cùng cách đặt tên với thư mục bang_trang_thai/ của dự án chẩn đoán
    (md5 của [môi chất, BTU/h, các mức sự cố]; quẩn gió, lưới lọc bẩn, lồng sóc bẩn chỉ đưa vào khóa khi khác 0) để dùng
    chung bảng đã lập – các bảng của những sự cố khác giữ nguyên tên."""
    d = {k: round(float(sc.get(k, MAC_DINH[k])), 1) for k in _KHOA_GOC}
    for k in ("quan_gio", "ban_loc", "ban_long_soc"):
        if abs(float(sc.get(k, 0.0))) > 1e-9:
            d[k] = round(float(sc[k]), 1)
    return f"{mc}_{int(btu)}_" + hashlib.md5(json.dumps([mc, int(btu), sorted(d.items())]).encode()).hexdigest()[:12]


def _thu_muc_ghi() -> list[Path]:
    ds = [THU_MUC_BANG]
    ds.append(Path(os.environ.get("AGVC_CACHE_DIR", Path.home() / ".agvc_cache")) / "MoPhongACInverterForAI")
    return ds


def doc_bang(mc: str, btu: int, sc: dict) -> dict | None:
    ten = khoa_bang(mc, btu, sc)
    for th in _thu_muc_ghi():
        for f, mo in ((th / f"{ten}.json.gz", gzip.open), (th / f"{ten}.json", open)):
            if f.exists():
                try:
                    with mo(f, "rt", encoding="utf-8") as fh:
                        return json.load(fh)
                except Exception:                    # noqa: BLE001 – tệp hỏng: lập lại
                    pass
    return None


def ghi_bang(mc: str, btu: int, sc: dict, luoi: dict) -> None:
    ten = khoa_bang(mc, btu, sc)
    for th in _thu_muc_ghi():
        try:
            th.mkdir(parents=True, exist_ok=True)
            with gzip.open(th / f"{ten}.json.gz", "wt", encoding="utf-8") as fh:
                json.dump(luoi, fh, separators=(",", ":"))
            return
        except OSError:                              # thư mục app chỉ đọc (bản đóng gói): ghi vào thư mục người dùng
            continue
