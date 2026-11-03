"""Danh mục sự cố của hệ VRV bơm nhiệt 2 ống: cơ chế mô phỏng, dấu hiệu nhận biết, cách kiểm tra – khắc phục."""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class MucDo:
    nhan: str
    min: float
    max: float
    mac_dinh: float
    buoc: float
    don_vi: str


@dataclass(frozen=True)
class SuCo:
    ten: str
    nhom: str
    co_che: str
    dau_hieu: tuple
    kiem_tra: str
    muc: MucDo | None = None
    dan: int = 0                # > 0: sự cố ở một dàn lạnh – số dàn mặc định
    mua: str = ""               # mùa nên chọn để thấy rõ sự cố
    ma: str = ""                # mã lỗi hiển thị (nếu có)


SU_CO: dict[str, SuCo] = {
    "binh_thuong": SuCo(
        "Vận hành bình thường", "—", "Hệ thống làm việc đúng thiết kế.",
        ("Các phòng dao động quanh nhiệt độ đặt ±0,5 K",
         "Te ≈ 6–11 °C khi làm lạnh (VRT nâng Te khi tải nhỏ), Tc ≈ 44–48 °C khi sưởi",
         "Độ quá nhiệt dàn lạnh 4–6 K, độ quá lạnh dàn sưởi ≈ 5 K",
         "Mọi dàn chạy cùng một chế độ của hệ thống; đổi chế độ thì máy nén dừng 3 phút để đảo van 4 ngả"), "—"),
    # ------------------------------------------------------------------ hệ thống
    "thieu_gas": SuCo(
        "Thiếu gas (rò rỉ môi chất)", "Môi chất",
        "Môi chất rò rỉ dần (mô phỏng giảm trong 2 giờ). Khi lượng gas thiếu, hơi lẫn vào đường lỏng, EEV các dàn "
        "lạnh phải mở lớn nhưng vẫn không cấp đủ lỏng; độ quá nhiệt tăng.",
        ("EEV các dàn lạnh mở gần hết (≈ 2000 xung), độ quá nhiệt cao",
         "Nhiệt độ hơi hút và nhiệt độ đầu đẩy tăng",
         "Năng suất lạnh giảm, các phòng không đạt nhiệt độ lúc tải đỉnh",
         "Bộ điều khiển dàn nóng báo U0 – thiếu môi chất"),
        "Chạy chế độ kiểm tra lượng gas (refrigerant check) của dàn nóng; dò rò rỉ ở rắc-co, mối hàn bộ chia REFNET; "
        "sửa chỗ rò, thử kín bằng N2 (4,0 MPa), hút chân không, nạp lại theo khối lượng đã tính.",
        MucDo("Lượng gas bị mất", 10, 50, 40, 5, "% lượng nạp"), mua="he", ma="U0"),
    "du_gas": SuCo(
        "Dư gas (nạp quá)", "Môi chất",
        "Nạp vượt lượng tính toán: lỏng đọng trong dàn nóng làm giảm diện tích ngưng tụ hữu ích.",
        ("Độ quá lạnh sau dàn nóng lớn",
         "Áp suất ngưng tụ cao hơn bình thường, quạt dàn nóng chạy cao",
         "Công suất điện tăng, COP giảm"),
        "So sánh khối lượng gas đã nạp với lượng nạp sẵn + lượng bổ sung theo chiều dài ống lỏng (thẻ Kiểm tra "
        "thiết kế); thu hồi bớt gas bằng máy thu hồi, cân lại.",
        MucDo("Lượng gas nạp dư", 10, 40, 30, 5, "%"), mua="he"),
    "ban_dn": SuCo(
        "Dàn nóng bám bẩn", "Dàn nóng",
        "Bụi bẩn bám lá tản nhiệt làm giảm hệ số truyền nhiệt và lưu lượng gió của dàn nóng.",
        ("Mùa hè: áp suất và nhiệt độ ngưng tụ cao, quạt dàn nóng chạy 100 %",
         "Nhiệt độ đầu đẩy cao, công suất điện tăng, COP giảm",
         "Mức nặng: tần số máy nén bị giới hạn do áp suất cao, có thể E3",
         "Mùa đông: Te thấp, dàn nóng bám tuyết nhanh, xả đá nhiều lần"),
        "Vệ sinh dàn nóng (thổi khí, phun nước áp lực thấp ngược chiều gió), chải thẳng lá tản nhiệt.",
        MucDo("Mức bám bẩn (giảm UA)", 20, 85, 70, 5, "%"), mua="he", ma="E3"),
    "quat_dn": SuCo(
        "Hỏng động cơ quạt dàn nóng mô-đun 1", "Dàn nóng",
        "Động cơ quạt mô-đun 1 bị kẹt/cháy. Bộ điều khiển khóa mô-đun 1, hệ chạy dự phòng (backup) bằng mô-đun 2.",
        ("Mã E7 trên remote / bảng điều khiển dàn nóng",
         "Chỉ còn mô-đun 2 làm việc, tần số tăng cao, năng suất tối đa giảm còn ≈ 16/30",
         "Áp suất ngưng tụ cao vì chỉ còn nửa diện tích dàn nóng",
         "Lúc tải đỉnh một số phòng không đạt nhiệt độ"),
        "Kiểm tra cánh quạt, đo điện trở cuộn dây và bo mạch điều khiển quạt (fan inverter); thay động cơ.",
        mua="he", ma="E7"),
    "van_4_nga": SuCo(
        "Van 4 ngả kẹt ở vị trí làm lạnh", "Dàn nóng",
        "Van đảo chiều 4 ngả của dàn nóng không chuyển được (cuộn dây hỏng, piston kẹt, chênh áp không đủ). Khi hệ "
        "thống chuyển sang SƯỞI, chu trình thực vẫn là làm lạnh: dàn nóng vẫn ngưng tụ, các dàn trong phòng vẫn bay hơi.",
        ("Chỉ thấy khi hệ thống ở chế độ SƯỞI (chọn mùa chuyển tiếp hoặc mùa đông)",
         "Remote báo SƯỞI nhưng dàn lạnh ở trạng thái khởi động nóng kéo dài, quạt không chạy, phòng không ấm",
         "Áp suất cao thấp, Tc gần nhiệt độ ngoài trời; áp suất hút thấp, máy nén tăng tần số tối đa",
         "Gió thổi qua dàn nóng là gió ẤM (dàn nóng đang thải nhiệt) thay vì gió lạnh",
         "Nặng: bảo vệ áp suất thấp tác động nhiều lần"),
        "Kiểm tra điện áp cấp cho cuộn dây van 4 ngả khi chuyển sang sưởi, đo điện trở cuộn dây; sờ nhiệt độ 4 ống nối "
        "van; thay cuộn dây hoặc thân van (hàn, thử kín, hút chân không, nạp lại gas).",
        mua="dong"),
    "may_nen": SuCo(
        "Máy nén inverter mô-đun 2 bị kẹt", "Dàn nóng",
        "Máy nén không quay được khi khởi động (kẹt cơ, thiếu dầu). Bộ điều khiển khóa mô-đun 2, chạy dự phòng "
        "bằng mô-đun 1.",
        ("Mã E5 trên remote / bảng điều khiển dàn nóng",
         "Mô-đun 1 chạy tần số tối đa lúc tải lớn",
         "Năng suất tối đa giảm còn ≈ 14/30, phòng nóng lên lúc tải đỉnh"),
        "Đo cách điện, điện trở cuộn dây máy nén; kiểm tra bo inverter; kiểm tra dầu; thay máy nén nếu kẹt cơ.",
        mua="he", ma="E5"),
    # ------------------------------------------------------------------ dàn lạnh
    "tac_thoat_nuoc": SuCo(
        "Tắc ống thoát nước ngưng", "Dàn lạnh",
        "Ống thoát nước ngưng bị tắc, nước dâng trong máng; phao báo mức nước tác động sau khoảng 10 phút "
        "làm lạnh, dàn lạnh dừng.",
        ("Dàn lạnh báo A3, dừng làm lạnh, phòng nóng dần",
         "Bơm nước ngưng (nếu có) chạy liên tục",
         "Các dàn khác vẫn làm việc bình thường"),
        "Thông ống thoát nước, kiểm tra độ dốc ống (≥ 1/100), kiểm tra bơm nước ngưng và phao báo mức.",
        dan=6, mua="he", ma="A3"),
    "quat_dl": SuCo(
        "Hỏng động cơ quạt dàn lạnh", "Dàn lạnh",
        "Động cơ quạt DC của dàn lạnh không quay (kẹt, hỏng bo). Dàn lạnh dừng để bảo vệ.",
        ("Dàn lạnh báo A6, quạt không quay", "Phòng tương ứng không được làm lạnh/sưởi"),
        "Kiểm tra cánh quạt, giắc cắm, đo cuộn dây động cơ, kiểm tra bo mạch dàn lạnh.",
        dan=3, mua="he", ma="A6"),
    "cb_ong_long": SuCo(
        "Hỏng cảm biến nhiệt độ ống lỏng (R2T)", "Dàn lạnh",
        "Cảm biến hở mạch/chập mạch. Bộ điều khiển dàn lạnh không tính được độ quá nhiệt/quá lạnh nên dừng dàn.",
        ("Dàn lạnh báo C4", "Phòng tương ứng không được điều hòa"),
        "Đo điện trở cảm biến so với bảng tra nhiệt độ – điện trở; kiểm tra giắc cắm; thay cảm biến.",
        dan=9, mua="he", ma="C4"),
    "truyen_thong": SuCo(
        "Lỗi truyền tín hiệu dàn lạnh – dàn nóng", "Dàn lạnh",
        "Dây tín hiệu F1/F2 bị đứt, lỏng hoặc nhiễu. Dàn lạnh mất liên lạc với dàn nóng nên dừng.",
        ("Dàn lạnh báo U4", "Dàn nóng không còn thấy dàn này trong danh sách (số dàn kết nối giảm)"),
        "Kiểm tra dây F1/F2 (không có điện áp nguồn, không chạy chung ống với dây động lực), đo thông mạch, "
        "kiểm tra địa chỉ dàn lạnh.",
        dan=12, mua="he", ma="U4"),
    "cb_gio_hoi": SuCo(
        "Cảm biến nhiệt độ gió hồi đo sai (lệch thấp)", "Dàn lạnh",
        "Cảm biến R1T bị lệch (bám bẩn, sai vị trí) đọc thấp hơn thực tế. Dàn lạnh tưởng phòng đã đủ lạnh nên "
        "tắt thermostat sớm.",
        ("Phòng nóng hơn nhiệt độ đặt nhưng dàn lạnh báo đạt nhiệt độ (thermo-off)",
         "Không có mã lỗi – chỉ phát hiện khi đo nhiệt độ phòng độc lập"),
        "Đo nhiệt độ gió hồi bằng nhiệt kế chuẩn, so sánh với giá trị trên remote (chế độ kiểm tra); "
        "chuyển sang dùng cảm biến trên remote hoặc thay R1T.",
        MucDo("Độ lệch cảm biến", 1, 6, 4, 0.5, "K"), dan=7, mua="he"),
    "eev_ket_dong": SuCo(
        "EEV dàn lạnh kẹt gần đóng", "Dàn lạnh",
        "Van tiết lưu điện tử của một dàn lạnh kẹt ở độ mở rất nhỏ (cuộn dây hỏng, bụi bẩn), lưu lượng môi chất "
        "qua dàn chỉ còn vài phần trăm.",
        ("Làm lạnh: độ quá nhiệt của dàn rất lớn, dàn lạnh gần như không lạnh, phòng nóng",
         "Sưởi: độ quá lạnh rất lớn, dàn không ấm",
         "Các dàn khác bình thường; Te gần như không đổi"),
        "Chế độ kiểm tra: đo nhiệt độ vào/ra dàn, nghe tiếng EEV khi bật nguồn; đo cuộn dây EEV; thay thân van "
        "hoặc cuộn dây.",
        dan=6, mua="he"),
    "eev_ket_mo": SuCo(
        "EEV dàn lạnh kẹt mở", "Dàn lạnh",
        "Van tiết lưu điện tử kẹt ở độ mở lớn: lỏng đi qua dàn ngay cả khi dàn tắt thermostat, hơi ra dàn ẩm.",
        ("Độ quá nhiệt dàn ≈ 0 K, ống hơi ra dàn lạnh đọng sương/đóng tuyết",
         "Phòng bị lạnh quá mức khi dàn đã thermo-off",
         "Nguy cơ hút lỏng về máy nén, nhiệt độ đầu đẩy thấp"),
        "Kiểm tra EEV bằng chế độ kiểm tra, đo nhiệt độ ống trước/sau dàn khi dàn tắt; thay EEV.",
        dan=12, mua="he"),
    "loc_ban": SuCo(
        "Lưới lọc gió dàn lạnh bẩn", "Dàn lạnh",
        "Lưới lọc bám bụi làm giảm lưu lượng gió qua dàn, giảm năng suất trao đổi nhiệt.",
        ("Lưu lượng gió yếu, năng suất dàn giảm, phòng chậm đạt nhiệt độ",
         "Remote hiện biểu tượng vệ sinh lọc sau một thời gian",
         "Làm lạnh: Te cục bộ thấp, dễ đọng sương/đóng băng dàn"),
        "Vệ sinh lưới lọc định kỳ (2 tuần – 1 tháng), reset tín hiệu báo lọc trên remote.",
        MucDo("Mức giảm lưu lượng gió", 20, 80, 70, 5, "%"), dan=3, mua="he"),
}

NHOM_HE = ("thieu_gas", "du_gas", "ban_dn", "quat_dn", "may_nen", "van_4_nga")
