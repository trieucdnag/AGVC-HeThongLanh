"""Danh mục tình trạng máy điều hòa Non-Inverter (ống mao) phục vụ AI chẩn đoán – cùng cấu trúc với app
AGVC_MoPhongACInverterForAI và dự án AGVC_ChanDoanAC_MLP (huan_luyen/su_co.py).

7 tình trạng, 5 nhóm triệu chứng (6 tình trạng đầu – 4 nhóm đầu giữ đúng thứ tự đầu ra MLP-1 của dự án; tình trạng 6
«Tụ máy nén yếu, hỏng» bổ sung riêng cho app này). Các nguyên nhân cho dấu hiệu giống nhau trên 4 cảm biến
(T gió hồi, T gió cấp, T dàn lạnh, công suất điện) được gộp chung một tình trạng:
- Thiếu gió dàn lạnh  = lưới lọc bẩn | dàn trao đổi nhiệt dàn lạnh bẩn | quạt lồng sóc bẩn | quạt dàn lạnh yếu (tụ quạt yếu,
  động cơ quạt hỏng): cả bốn làm lưu lượng gió qua dàn lạnh giảm, giảm trao đổi nhiệt giữa gas và gió (dàn bẩn còn giảm thêm
  hệ số truyền nhiệt); mức nặng làm dàn lạnh đóng băng (băng bám bít khe cánh, gió giảm tiếp) → bo mạch ngắt máy nén chống
  đóng băng, giống thiếu gas nặng;
- Giải nhiệt dàn nóng kém = dàn nóng bẩn | quạt dàn nóng yếu do tụ quạt yếu | quạt dàn nóng hỏng (động cơ) | quẩn gió nóng.
Tụ máy nén (tụ ngâm của động cơ PSC): mất điện dung 10 → 40 % – máy nén vẫn khởi động được (áp đã cân bằng qua ống mao)
nhưng dòng điện tăng, hệ số công suất, hiệu suất động cơ giảm, máy nén nóng; s = 1 – tụ hỏng (hở mạch): máy nén không khởi động,
kêu ù với dòng khóa rôto, OLP ngắt – đóng lặp lại.
Bỏ các hư hỏng ngoài phạm vi chẩn đoán của app gốc: máy nén suy giảm, ống mao sai chiều dài.
Nghẹt tiết lưu (ống mao, phin lọc) – thông số nghet của mô hình (mức nghẹt dòng môi chất qua ống mao).

Mức độ s ∈ [0, 1]: 0 = máy chuẩn, 1 = mức nặng nhất. Giá trị thông số nội suy tuyến tính theo các mức muc
(x = s·(n − 1)) – cùng cách với app Inverter ForAI và dự án chẩn đoán.
"""
from __future__ import annotations

DT_QUAN_GIO = 12.0       # K: gió vào dàn nóng nóng hơn ngoài trời ở s = 1 (khi máy nén chạy)
TU_HONG = 100.0          # % điện dung bị mất: tụ máy nén hỏng (hở mạch) – máy nén không khởi động

LOP = [
    dict(ma="binh_thuong", nhom=0, ten="Bình thường", bien_the=[],
         khuyen="Máy hoạt động bình thường."),
    dict(ma="thieu_gas", nhom=1, ten="Thiếu gas (rò rỉ)",
         bien_the=[dict(ma="thieu_gas", ten="Thiếu gas", khoa="luong_gas", muc=[100, 90, 80, 70, 60, 50], dv="% định mức")],
         khuyen="Tìm điểm rò (mối loe, van dịch vụ, dàn), đo áp suất hút, xử lý rò rồi hút chân không, nạp gas theo khối lượng "
                "ghi trên nhãn máy."),
    dict(ma="nghet_tiet_luu", nhom=1, ten="Nghẹt tiết lưu (ống mao, phin lọc)",
         bien_the=[dict(ma="nghet_tiet_luu", ten="Nghẹt tiết lưu (ống mao, phin lọc)", khoa="nghet",
                        muc=[0, 20, 40, 60, 80], dv="% nghẹt")],
         khuyen="Sờ phin lọc và đầu vào ống mao: chỗ nghẹt lạnh, đọng sương. Thay phin lọc, thông hoặc thay ống mao "
                "(cặn bẩn, dầu, ẩm đóng băng, ống bị bẹp gập), hút chân không kỹ rồi nạp lại gas theo khối lượng."),
    dict(ma="thieu_gio_dl", nhom=2,
         ten="Thiếu gió dàn lạnh (lưới lọc bẩn, dàn lạnh bẩn, lồng sóc bẩn hoặc quạt dàn lạnh yếu)",
         bien_the=[dict(ma="loc_ban", ten="Lưới lọc dàn lạnh bẩn", khoa="ban_loc", muc=[0, 20, 40, 60, 80, 100],
                        dv="% bẩn (100 % = bít gần kín)"),
                   dict(ma="dan_lanh_ban", ten="Dàn trao đổi nhiệt dàn lạnh bẩn (bụi, màng nhầy bám cánh)", khoa="ban_dan_lanh",
                        muc=[0, 20, 40, 60, 80, 100], dv="% bẩn"),
                   dict(ma="long_soc_ban", ten="Quạt lồng sóc bẩn (bụi bám cánh)", khoa="ban_long_soc",
                        muc=[0, 20, 40, 60, 80, 100], dv="% bẩn"),
                   dict(ma="quat_dl_yeu", ten="Quạt dàn lạnh yếu (tụ quạt yếu, động cơ quạt hỏng)", khoa="quat_lanh",
                        muc=[100, 80, 60, 40, 20, 10], dv="% tốc độ quạt còn đạt")],
         khuyen="Kiểm tra lần lượt: lưới lọc (vệ sinh); quạt lồng sóc (tháo vệ sinh cánh); dàn lạnh (xịt rửa, hóa chất vệ sinh "
                "dàn); tốc độ quạt dàn lạnh (đo điện dung tụ quạt, quay nhẹ bằng tay kiểm tra bạc đạn, đo cuộn dây động cơ). "
                "Dàn đã đóng băng: tắt máy nén, cho quạt chạy đến khi tan hết băng rồi mới kiểm tra."),
    dict(ma="giai_nhiet_kem", nhom=3,
         ten="Giải nhiệt dàn nóng kém (dàn nóng bẩn, quạt dàn nóng yếu do tụ, quạt dàn nóng hỏng hoặc quẩn gió nóng)",
         bien_the=[dict(ma="dan_nong_ban", ten="Dàn trao đổi nhiệt dàn nóng bẩn", khoa="ban_dan_nong", muc=[0, 20, 40, 60, 80],
                        dv="% bẩn"),
                   dict(ma="quat_dn_yeu", ten="Quạt dàn nóng yếu do tụ quạt yếu", khoa="quat_nong", muc=[100, 85, 70, 55],
                        dv="% tốc độ còn đạt"),
                   dict(ma="quat_dn_hong", ten="Quạt dàn nóng hỏng (động cơ kẹt bạc đạn, cháy cuộn dây, gãy cánh)",
                        khoa="dc_quat_nong", muc=[100, 70, 40, 15, 0], dv="% tốc độ còn đạt (0 = không quay)"),
                   dict(ma="quan_gio", ten="Quẩn gió nóng (gió vào dàn nóng nóng hơn ngoài trời)", khoa="quan_gio",
                        muc=[0.0, DT_QUAN_GIO], dv="K (gió vào − ngoài trời, khi máy nén chạy)")],
         khuyen="Vệ sinh dàn nóng; kiểm tra quạt dàn nóng: đo điện dung tụ quạt, quay nhẹ bằng tay (kẹt bạc đạn), đo cuộn dây "
                "động cơ, xem cánh quạt; kiểm tra chỗ lắp: khoảng trống trước và sau dàn nóng, gió nóng dội tường quẩn lại, "
                "các dàn nóng thổi vào nhau, nắng chiếu trực tiếp."),
    dict(ma="du_gas", nhom=3, ten="Dư gas (nạp quá)",
         bien_the=[dict(ma="du_gas", ten="Dư gas", khoa="luong_gas", muc=[100, 110, 120], dv="% định mức")],
         khuyen="Đo áp suất, dòng điện; thu hồi và nạp lại đúng khối lượng định mức."),
    dict(ma="tu_may_nen", nhom=4, ten="Tụ máy nén yếu, hỏng",
         bien_the=[dict(ma="tu_may_nen", ten="Tụ máy nén yếu → hỏng (giảm điện dung; s = 1: hở mạch)", khoa="tu_may_nen",
                        muc=[0, 10, 20, 30, 40, TU_HONG], dv="% điện dung bị mất")],
         khuyen="Cắt điện, xả tụ, đo điện dung bằng đồng hồ (sai lệch quá ±6 % ghi trên nhãn là phải thay); tụ phồng, chảy dầu, "
                "hở chân thì thay tụ cùng µF, điện áp ≥ 370 – 450 VAC. Kiểm tra lại dòng chạy của máy nén bằng ampe kìm."),
]
NHOM = ["Bình thường", "Thiếu lưu lượng môi chất", "Thiếu gió dàn lạnh", "Áp suất ngưng tụ cao", "Lỗi điện máy nén"]
TEN_LOP = [L["ten"] for L in LOP]
MA_LOP = [L["ma"] for L in LOP]
S_MIN = 0.15             # dưới mức này dự án chẩn đoán coi như chưa phân biệt được với máy chuẩn

# Thông số sự cố của mô hình (core/mo_hinh.TinhTrang) ở máy chuẩn. may_nen_yeu, dai_ong_mao luôn ở giá trị chuẩn
# (app này không mô phỏng các hư hỏng đó).
MAC_DINH = {"luong_gas": 100.0, "ban_dan_nong": 0.0, "ban_dan_lanh": 0.0, "ban_loc": 0.0, "ban_long_soc": 0.0, "nghet": 0.0,
            "may_nen_yeu": 0.0, "quat_nong": 100.0, "dc_quat_nong": 100.0, "quat_lanh": 100.0, "dai_ong_mao": 100.0,
            "tu_may_nen": 0.0, "quan_gio": 0.0}


def lop(ma: str) -> dict:
    return next(L for L in LOP if L["ma"] == ma)


def bien_the(ma_lop: str, ma_bt: str | None = None) -> dict | None:
    L = lop(ma_lop)
    if not L["bien_the"]:
        return None
    return L["bien_the"][0] if ma_bt is None else next(b for b in L["bien_the"] if b["ma"] == ma_bt)


def muc_s(ma_lop: str, ma_bt: str | None = None) -> list[float]:
    """Các mức s chọn được (s = i/(n − 1)); quẩn gió nóng: 4 bậc 0,25 ứng với 3, 6, 9, 12 K."""
    B = bien_the(ma_lop, ma_bt)
    if B is None:
        return [0.0]
    if B["khoa"] == "quan_gio":
        return [0.25, 0.5, 0.75, 1.0]
    n = len(B["muc"])
    return [round(i / (n - 1), 4) for i in range(1, n)]


def gia_tri(ma_lop: str, ma_bt: str | None, s: float) -> float | None:
    """Giá trị thông số mô hình của nguyên nhân ở mức độ s (nội suy tuyến tính giữa các mức)."""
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
    return f"{B['ten']} · s = {s:.2f} · {gia_tri_chu(B, v)}".replace(".", ",", 1)


def gia_tri_chu(B: dict, v: float) -> str:
    """«30 % điện dung bị mất»; tụ máy nén ở mức hỏng: «hỏng – hở mạch (máy nén không khởi động)»."""
    if B["khoa"] == "tu_may_nen" and v >= TU_HONG:
        return "hỏng – hở mạch (máy nén không khởi động)"
    return f"{v:.0f} {B['dv']}"


def tu_hong(sc: dict) -> bool:
    """Tụ máy nén hỏng: máy nén không khởi động được."""
    return sc.get("tu_may_nen", 0.0) >= TU_HONG


def nhom_cua(ma_lop: str) -> str:
    return NHOM[lop(ma_lop)["nhom"]]
