"""Danh mục 12 sự cố của mô hình điều chỉnh năng suất: cơ chế, dấu hiệu, cách kiểm tra và cách tạo sự cố trên
thiết bị thực (công tắc sự cố trong tủ điện / van tay đặt sẵn trên mô hình)."""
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
    gia_lap: str
    muc: MucDo | None = None


SU_CO: dict[str, SuCo] = {
    "binh_thuong": SuCo(
        "Vận hành bình thường", "—", "Hệ thống làm việc đúng thiết kế.",
        ("Hai buồng dao động trong vùng vi sai của thermostat",
         "Mắt ga trong, bình chứa có lỏng, độ quá nhiệt hai dàn 5–8 K",
         "Áp suất hút được van KVC giữ quanh giá trị đặt khi tải nhỏ",
         "Nhiệt độ hơi hút vào máy nén ≤ 10 °C khi có bypass (van phun lỏng làm việc)"), "—", "—"),
    "thieu_gas": SuCo(
        "Thiếu gas (rò rỉ môi chất)", "Môi chất",
        "Môi chất rò rỉ dần (mô phỏng giảm trong 1,5 giờ). Khi bình chứa cạn, hơi lẫn vào đường lỏng, van tiết lưu "
        "không cấp đủ lỏng cho dàn lạnh.",
        ("Mắt ga có bọt, bình chứa cạn, độ quá lạnh ≈ 0 K",
         "Khi thiếu nhiều: độ quá nhiệt các dàn tăng, van tiết lưu mở lớn; lưu lượng kế chỉ thấp",
         "Áp suất hút thấp, van KVC bypass nhiều, rơ-le LP có thể ngắt",
         "Nhiệt độ đầu đẩy tăng; buồng đông không đạt nhiệt độ trước"),
        "Quan sát mắt ga, đo độ quá lạnh sau bình chứa; dò rò (bọt xà phòng, máy dò điện tử); sửa, hút chân không, "
        "nạp lại theo khối lượng.",
        "Thu hồi một phần gas vào bình thu hồi qua van nạp đặt sẵn (cân bình để biết lượng đã rút).",
        MucDo("Lượng gas còn lại", 15, 90, 25, 5, "% định mức")),
    "du_gas": SuCo(
        "Dư gas (nạp quá)", "Môi chất",
        "Lượng gas vượt dung tích bình chứa, lỏng dâng ngập một phần dàn ngưng, giảm diện tích ngưng tụ.",
        ("Bình chứa đầy, độ quá lạnh lớn (> 8 K)", "Áp suất ngưng tụ cao, nhiệt độ đầu đẩy và dòng điện tăng",
         "COP giảm; mức nặng – rơ-le HP tác động"),
        "Đo độ quá lạnh và áp suất ngưng; so sánh lượng nạp với nhãn máy; thu hồi bớt gas.",
        "Nạp thêm gas từ bình nạp qua van nạp đường hút (cân bình nạp).",
        MucDo("Lượng gas nạp thêm", 0.5, 3.0, 2.6, 0.1, "kg")),
    "ban_ngung": SuCo(
        "Dàn ngưng bám bẩn / thiếu gió", "Dàn ngưng",
        "Bụi bẩn làm giảm hệ số truyền nhiệt và lưu lượng gió của dàn ngưng.",
        ("Áp suất và nhiệt độ ngưng tụ cao, tk – t môi trường lớn", "Nhiệt độ đầu đẩy cao, dòng điện tăng, COP giảm",
         "Mức nặng: rơ-le HP tác động, máy nén dừng"),
        "Đo chênh lệch nhiệt độ gió vào/ra dàn ngưng; vệ sinh lá tản nhiệt.",
        "Che một phần mặt dàn ngưng bằng tấm che có thang chia % diện tích.",
        MucDo("Mức bám bẩn (giảm UA)", 20, 95, 85, 5, "%")),
    "quat_ngung": SuCo(
        "Hỏng quạt dàn ngưng", "Dàn ngưng",
        "Quạt dàn ngưng không chạy, chỉ còn đối lưu tự nhiên.",
        ("Áp suất ngưng tăng nhanh trong vài phút", "Rơ-le áp suất cao tác động, máy nén dừng – tự phục hồi rồi lặp lại",
         "Buồng lạnh ấm dần"),
        "Kiểm tra nguồn, tụ, cuộn dây, cánh quạt; kiểm tra rơ-le HP tác động đúng giá trị đặt.",
        "Công tắc sự cố S1 trong tủ điện cắt nguồn quạt dàn ngưng.", None),
    "nghet_phin": SuCo(
        "Nghẹt phin lọc đường lỏng", "Đường lỏng",
        "Phin lọc bị bẩn/ẩm gây tổn thất áp suất, lỏng bị chớp hơi sau phin.",
        ("Phin lọc lạnh (đọng sương) – chênh nhiệt độ trước/sau phin", "Mắt ga có bọt dù bình chứa đầy",
         "Áp suất hút thấp, độ quá nhiệt cao, lưu lượng kế chỉ thấp"),
        "Đo nhiệt độ trước và sau phin lọc (> 2 K là nghẹt); thay phin lọc.",
        "Van kim V1 lắp nối tiếp sau phin lọc (mở hết khi vận hành bình thường), đóng bớt dần để tạo tổn thất áp suất.",
        MucDo("Mức nghẹt", 20, 90, 60, 5, "%")),
    "van_dong_ket": SuCo(
        "Van điện từ buồng đông không mở", "Van điện từ",
        "Cuộn dây van điện từ buồng đông hỏng (hoặc kẹt): thermostat gọi lạnh nhưng không có lỏng vào dàn.",
        ("Buồng đông tăng nhiệt độ dù thermostat đóng, lưu lượng kế buồng đông = 0",
         "Dàn đông ấm, không bám tuyết", "Áp suất hút giảm, van KVC bypass nhiều (máy nén chỉ còn tải buồng mát)"),
        "Kiểm tra điện áp cuộn dây (230 V), dùng nam châm thử từ trường; đo nhiệt độ trước/sau van.",
        "Công tắc sự cố S2 cắt cuộn dây van điện từ buồng đông.", None),
    "ro_van_mat": SuCo(
        "Van điện từ buồng mát đóng không kín", "Van điện từ",
        "Đế van mòn/bẩn: khi thermostat ngắt, môi chất vẫn lọt qua van vào dàn buồng mát.",
        ("Buồng mát tiếp tục lạnh dưới giá trị đặt, có thể < 0 °C", "Lưu lượng kế buồng mát vẫn có dòng khi van đóng",
         "Khi máy dừng, áp suất hút tăng nhanh – máy nén khởi động lại sớm"),
        "Đóng van, đo nhiệt độ sau van; nghe tiếng chảy; thay lõi/đế van.",
        "Van tay V2 lắp song song van điện từ buồng mát, mở hé theo mức.",
        MucDo("Mức lọt qua van", 10, 80, 50, 5, "%")),
    "txv_dong": SuCo(
        "Bầu cảm biến TXV buồng đông tiếp xúc kém", "Van tiết lưu",
        "Bầu cảm biến lỏng/không bọc cách nhiệt, cảm nhận nhiệt độ cao hơn thực tế, van mở quá lớn.",
        ("Độ quá nhiệt buồng đông ≈ 0 K, đường hút đọng sương/đóng tuyết đến máy nén",
         "Hơi hút ẩm – nguy cơ ngập lỏng (búa lỏng)", "Nhiệt độ đầu đẩy thấp bất thường"),
        "Đo độ quá nhiệt tại vị trí bầu cảm biến; siết lại kẹp, bọc cách nhiệt bầu cảm biến; chỉnh lại vít SH.",
        "Bầu cảm biến TXV buồng đông lắp trên giá kẹp có thể nới ra (hoặc vặn vít chỉnh SH về nhỏ nhất).",
        MucDo("Sai lệch nhiệt độ bầu cảm biến", 3, 12, 9, 1, "K")),
    "kvp_ket": SuCo(
        "Van KVP buồng mát hỏng (mở hoàn toàn)", "Van điều chỉnh",
        "Van điều chỉnh áp suất bay hơi KVP không giữ được áp suất: dàn buồng mát bay hơi ở áp suất hút chung.",
        ("Nhiệt độ bay hơi buồng mát giảm từ −8 °C xuống ≈ −30 °C", "Dàn buồng mát đóng băng dày, buồng mát làm lạnh rất nhanh",
         "Thực phẩm/mẫu thử buồng mát có thể bị đông", "Áp kế buồng mát = áp kế ống hút"),
        "So sánh áp suất trước và sau KVP; chỉnh lại vít đặt; thay van.",
        "Van tay V3 lắp song song KVP – mở hoàn toàn để nối tắt van.", None),
    "kvc_ket": SuCo(
        "Van KVC điều chỉnh năng suất không mở", "Van điều chỉnh",
        "Van bypass gas nóng KVC kẹt đóng: năng suất máy nén không được giảm khi tải nhỏ.",
        ("Áp suất hút giảm sâu khi chỉ một buồng làm lạnh", "Rơ-le LP ngắt – máy nén chạy ngắt liên tục (> 10 lần/giờ)",
         "Nhiệt độ đầu đẩy cao do tỉ số nén lớn"),
        "Sờ/đo nhiệt độ đường bypass (phải nóng khi áp suất hút < giá trị đặt); chỉnh vít đặt KVC; thay van.",
        "Van chặn V4 trên đường bypass gas nóng – đóng lại.", None),
    "kvl_nghet": SuCo(
        "Van KVL (điều chỉnh áp suất khởi động) bị nghẹt", "Van điều chỉnh",
        "Van giới hạn áp suất cacte KVL bẩn/chỉnh sai: áp suất vào máy nén thấp hơn nhiều so với áp suất ống hút.",
        ("Áp kế máy nén thấp hơn áp kế ống hút (chênh > 1 bar)", "Lưu lượng môi chất và năng suất lạnh giảm",
         "Rơ-le LP có thể ngắt dù dàn lạnh đủ áp suất", "Nhiệt độ đầu đẩy tăng"),
        "Đo chênh áp trước và sau KVL; chỉnh lại vít đặt; vệ sinh hoặc thay van.",
        "Van tay V5 lắp nối tiếp sau KVL được tiết lưu dần.",
        MucDo("Mức nghẹt (giảm áp suất)", 20, 70, 50, 5, "%")),
    "quat_dong": SuCo(
        "Hỏng quạt dàn lạnh buồng đông", "Dàn lạnh",
        "Quạt dàn lạnh buồng đông không chạy, trao đổi nhiệt chỉ còn đối lưu tự nhiên.",
        ("Buồng đông không đạt nhiệt độ", "Áp suất hút giảm, dàn đông đóng tuyết dày ở phần đầu",
         "Độ quá nhiệt buồng đông giảm, hơi hút ẩm", "Van KVC bypass nhiều"),
        "Kiểm tra quạt, rơ-le trễ quạt sau xả đá; kiểm tra công tắc cửa.",
        "Công tắc sự cố S3 cắt nguồn quạt dàn lạnh buồng đông.", None),
}
