"""Danh mục sự cố của hệ thống lạnh kho mát – kho đông: thông số mô phỏng và dấu hiệu nhận biết."""
from __future__ import annotations

from dataclasses import dataclass, field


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
    ten_eev: str | None = None       # tên hiển thị khi dùng van EEV


SU_CO: dict[str, SuCo] = {
    "binh_thuong": SuCo(
        "Vận hành bình thường", "—", "Hệ thống làm việc đúng thiết kế.",
        ("Hai kho dao động trong vùng vi sai của thermostat", "Mắt ga trong, bình chứa có lỏng",
         "SH hai dàn 4–7 K", "Máy nén luân phiên, mỗi máy < 8 lần khởi động/giờ"), "—"),
    "thieu_gas": SuCo(
        "Thiếu gas (rò rỉ môi chất)", "Môi chất",
        "Môi chất rò rỉ dần (mô phỏng giảm trong 3 giờ). Khi bình chứa cạn, hơi lẫn vào đường lỏng, van tiết lưu "
        "không cấp đủ lỏng cho dàn lạnh.",
        ("Mắt ga có bọt, bình chứa cạn lỏng, độ quá lạnh ≈ 0 K",
         "Độ quá nhiệt hai dàn tăng cao, van tiết lưu mở lớn/mở hết",
         "Áp suất hút thấp, máy nén ngắt theo áp suất thấp và khởi động lại liên tục",
         "Nhiệt độ đầu đẩy tăng, COP giảm",
         "Kho đông không đạt nhiệt độ trước, sau đó đến kho mát"),
        "Dò rò rỉ (bọt xà phòng, máy dò điện tử), sửa chỗ rò, hút chân không, nạp lại đúng lượng gas.",
        MucDo("Lượng gas còn lại", 40, 95, 50, 5, "% định mức")),
    "du_gas": SuCo(
        "Dư gas (nạp quá)", "Môi chất",
        "Lượng gas vượt dung tích bình chứa, lỏng dâng lên ngập một phần dàn ngưng, làm giảm diện tích ngưng tụ.",
        ("Bình chứa đầy lỏng, độ quá lạnh lớn (> 8 K)",
         "Áp suất ngưng tụ cao, quạt dàn ngưng số 2 chạy nhiều",
         "Công suất điện tăng, COP giảm",
         "Kho vẫn đạt nhiệt độ (ở mức dư vừa phải)"),
        "Thu hồi bớt gas vào bình chứa ngoài cho đến khi độ quá lạnh và áp suất ngưng trở lại bình thường.",
        MucDo("Lượng gas nạp", 110, 160, 140, 5, "% định mức")),
    "ban_ngung": SuCo(
        "Dàn ngưng bám bẩn", "Dàn ngưng",
        "Bụi bẩn bám lá tản nhiệt làm giảm hệ số truyền nhiệt và lưu lượng gió của dàn ngưng.",
        ("Áp suất và nhiệt độ ngưng tụ cao, chênh lệch tk – t môi trường lớn",
         "Quạt dàn ngưng số 2 chạy liên tục",
         "Nhiệt độ đầu đẩy cao, công suất điện tăng, COP giảm",
         "Mức nặng: rơ-le áp suất cao tác động, máy nén dừng – kho ấm dần"),
        "Vệ sinh dàn ngưng (thổi khí, phun nước áp lực thấp ngược chiều gió), kiểm tra lá tản nhiệt.",
        MucDo("Mức bám bẩn (giảm UA)", 20, 85, 60, 5, "%")),
    "quat_ngung": SuCo(
        "Hỏng quạt dàn ngưng số 1", "Dàn ngưng",
        "Quạt dàn ngưng số 1 không chạy (cháy động cơ, đứt tụ, hỏng contactor). Chỉ còn quạt số 2 chạy theo áp suất.",
        ("Quạt số 1 đứng yên khi máy nén chạy",
         "Áp suất ngưng tăng nhanh mỗi lần máy nén khởi động, quạt số 2 chạy liên tục",
         "Nhiệt độ đầu đẩy và công suất điện tăng",
         "Trời nóng, đầy tải: rơ-le áp suất cao có thể tác động"),
        "Kiểm tra nguồn, tụ, cuộn dây quạt, contactor và rơ-le nhiệt quạt.", None),
    "nghet_phin": SuCo(
        "Nghẹt phin lọc đường lỏng", "Đường lỏng",
        "Phin lọc bị bẩn/ẩm, tạo tổn thất áp lớn; lỏng sôi một phần sau phin nên van tiết lưu thiếu lỏng.",
        ("Phin lọc lạnh, đọng sương; nhiệt độ sau phin thấp hơn trước phin rõ rệt",
         "Mắt ga có bọt dù bình chứa vẫn còn lỏng",
         "SH hai dàn cao, áp suất hút thấp, nhiệt độ đầu đẩy cao",
         "Áp suất ngưng thấp hoặc bình thường; hai kho không đạt nhiệt độ"),
        "Đo nhiệt độ trước và sau phin, thu hồi gas vào bình chứa (pump-down), thay phin lọc.",
        MucDo("Mức nghẹt", 30, 90, 70, 5, "%")),
    "dien_tro_dong": SuCo(
        "Đứt điện trở xả đá kho đông", "Xả đá",
        "Điện trở xả đá dàn lạnh kho đông bị đứt; chu kỳ xả đá vẫn diễn ra nhưng không làm tan đá.",
        ("Xả đá kho đông kết thúc do QUÁ THỜI GIAN, nhiệt độ dàn không lên tới ngưỡng kết thúc",
         "Lớp đá trên dàn dày dần sau mỗi chu kỳ, gió qua dàn giảm",
         "Nhiệt độ bay hơi kho đông giảm, thời gian chạy tăng",
         "Kho đông ấm dần sau nhiều chu kỳ"),
        "Đo điện trở (thông mạch, Ω), kiểm tra contactor và đầu nối, thay điện trở; xả đá thủ công dàn.", None),
    "quat_dong": SuCo(
        "Hỏng quạt dàn lạnh kho đông", "Dàn lạnh",
        "Quạt dàn lạnh kho đông không chạy; trao đổi nhiệt dàn chỉ còn đối lưu tự nhiên.",
        ("Quạt dàn kho đông đứng yên ở chế độ LÀM LẠNH",
         "Kho đông không đạt nhiệt độ, van điện từ mở gần như liên tục",
         "Nhiệt độ bay hơi kho đông thấp, máy nén chạy nhiều",
         "Không khí trong kho phân tầng nhiệt"),
        "Kiểm tra nguồn, tụ, động cơ quạt, cánh quạt bị đá kẹt; kiểm tra rơ-le trễ quạt.", None),
    "ro_van_mat": SuCo(
        "Van điện từ kho mát đóng không kín", "Van điện từ",
        "Đế van/kim van điện từ kho mát mòn hoặc kẹt bẩn: khi thermostat ngắt, lỏng vẫn rò vào dàn kho mát.",
        ("Kho mát đã đạt nhiệt độ nhưng áp suất hút vẫn tăng trở lại sau pump-down",
         "Máy nén khởi động lại liên tục (chu kỳ ngắn), báo động khởi động quá nhiều",
         "Dàn kho mát vẫn lạnh khi kho nghỉ; SH kho mát thấp",
         "Nguy cơ hơi hút ẩm về máy nén"),
        "Cô lập, kiểm tra kim và đế van, cuộn dây; thay ruột van hoặc thay van.",
        MucDo("Mức rò", 5, 40, 20, 5, "% năng suất van")),
    "van_dong_ket": SuCo(
        "Van điện từ kho đông không mở", "Van điện từ",
        "Cuộn dây van điện từ kho đông cháy (hoặc mất nguồn): thermostat gọi lạnh nhưng van không mở.",
        ("Bộ điều khiển kho đông báo LÀM LẠNH nhưng dàn không lạnh, quạt thổi gió không lạnh",
         "Kho đông ấm dần liên tục",
         "Máy nén chỉ chạy theo nhu cầu kho mát",
         "Không nghe tiếng 'tách' của van khi thermostat đóng"),
        "Đo điện áp và điện trở cuộn dây, dùng nam châm/tua vít kiểm tra từ trường; thay cuộn dây.", None),
    "epr_ket": SuCo(
        "Van điều áp bay hơi EPR kẹt mở", "Van EPR",
        "Van EPR kho mát kẹt ở vị trí mở: dàn kho mát bay hơi ở áp suất hút chung (≈ −30 °C) thay vì −8 °C.",
        ("Áp suất bay hơi kho mát bằng áp suất hút chung",
         "Dàn kho mát rất lạnh, đóng tuyết dày; van tiết lưu kho mát không đủ năng suất (SH lớn)",
         "Kho mát đạt nhiệt độ nhanh, chu kỳ ngắn; hàng gần dàn có thể đóng băng, hao hụt ẩm",
         "Không khí kho mát khô"),
        "Đo áp suất trước và sau EPR, chỉnh lại vít đặt; vệ sinh hoặc thay van.", None),
    "lech_bau": SuCo(
        "Bầu cảm biến TXV kho đông tiếp xúc kém", "Van tiết lưu",
        "Bầu cảm biến lỏng đai, không áp sát ống hút (hoặc cảm biến ống hút EEV lệch): van cảm nhận nhiệt độ "
        "cao hơn thực tế nên mở quá mức.",
        ("Độ quá nhiệt kho đông ≈ 0 K, ống hút đóng tuyết đến tận máy nén",
         "Nhiệt độ đầu đẩy thấp bất thường",
         "Báo động hơi hút ẩm – nguy cơ va đập thủy lực, hỏng van máy nén",
         "Kho vẫn đạt nhiệt độ"),
        "Bắt chặt bầu cảm biến đúng vị trí (giờ 4 hoặc 8 trên ống nằm ngang), bọc cách nhiệt; hiệu chỉnh cảm biến EEV.",
        MucDo("Sai lệch nhiệt độ cảm biến", 3, 15, 8, 1, "K"),
        ten_eev="Cảm biến ống hút EEV kho đông lệch"),
    "mn_hong": SuCo(
        "Máy nén bị lỗi – bảo vệ quá tải tác động", "Máy nén",
        "Một máy nén bị lỗi (quá dòng, mất pha, bảo vệ động cơ tác động) và bị khóa khỏi cụm.",
        ("Đèn lỗi máy nén sáng, máy đó không khởi động",
         "Máy dự phòng tự khởi động thay thế; hai kho vẫn đạt nhiệt độ",
         "Giờ chạy của hai máy còn lại tăng"),
        "Kiểm tra dòng điện, điện áp pha, cách điện cuộn dây, rơ-le nhiệt/module bảo vệ, áp suất dầu.",
        MucDo("Máy nén số", 1, 3, 3, 1, "")),
    "cua_mat": SuCo(
        "Cửa kho mát đóng không kín / mở lâu", "Kho",
        "Gioăng cửa hỏng hoặc cửa mở lâu: không khí nóng ẩm xâm nhập, tăng tải nhiệt và lượng ẩm đóng băng trên dàn.",
        ("Thời gian chạy kho mát tăng, nhiệt độ kho dao động lớn",
         "Đá bám dàn nhanh, xả đá lâu hoặc kết thúc do quá thời gian",
         "Có thể không đạt nhiệt độ; COP giảm"),
        "Kiểm tra gioăng, bản lề, công tắc cửa, rèm nhựa; nhắc nhở quy trình ra vào kho.",
        MucDo("Nhiệt xâm nhập thêm", 0.5, 3.0, 1.5, 0.25, "kW")),
}


def ten_su_co(key: str, van: str) -> str:
    s = SU_CO[key]
    return s.ten_eev if van == "EEV" and s.ten_eev else s.ten
