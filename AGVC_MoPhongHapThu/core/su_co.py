"""Danh mục sự cố của chiller hấp thụ LiBr hai cấp: mức độ, cơ chế, dấu hiệu nhận biết, kiểm tra – xử lý."""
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


SU_CO: dict[str, SuCo] = {
    "binh_thuong": SuCo(
        "Vận hành bình thường", "—", "Hệ thống làm việc đúng thiết kế.",
        ("Nước lạnh ra bám nhiệt độ đặt", "COP 1,25–1,4", "Dự trữ kết tinh > 15 K", "Áp suất HTG < 90 kPa"), "—"),
    "thieu_hoi": SuCo(
        "Áp suất hơi cấp thấp", "Nguồn nhiệt",
        "Lò hơi giảm áp hoặc van giảm áp/đường hơi trở lực lớn: nhiệt độ hơi bão hòa thấp, van hơi mở hết vẫn không đủ nhiệt.",
        ("Van hơi mở 100 % nhưng nước lạnh ra cao hơn nhiệt độ đặt",
         "Nhiệt độ, áp suất bình sinh hơi cao áp thấp; nồng độ dung dịch đặc thấp",
         "Lưu lượng hơi tiêu thụ giảm, COP có thể tăng nhẹ (nhiệt độ làm việc thấp)",
         "Báo động áp suất hơi cấp thấp"),
        "Kiểm tra áp suất hơi trước/sau van giảm áp, lọc Y đường hơi, vận hành lò hơi.",
        MucDo("Áp suất hơi còn lại", 2.0, 7.0, 4.0, 0.5, "bar dư")),
    "bay_hoi": SuCo(
        "Bẫy hơi hỏng – nước ngưng đọng trong HTG", "Nguồn nhiệt",
        "Bẫy hơi kẹt đóng, nước ngưng không thoát, ngập dần bề mặt ống gia nhiệt của bình sinh hơi cao áp.",
        ("Van hơi mở lớn nhưng nhiệt cấp và nhiệt độ HTG thấp",
         "Lưu lượng hơi giảm dần, nước lạnh ra tăng ở tải cao",
         "Có thể nghe tiếng búa nước, ống nước ngưng nguội"),
        "Kiểm tra bẫy hơi (nhiệt độ trước/sau, kính xem), vệ sinh lọc, thay bẫy hơi.",
        MucDo("Bề mặt gia nhiệt bị ngập", 50, 95, 80, 5, "%")),
    "van_hoi_ket": SuCo(
        "Van điều khiển hơi kẹt mở", "Nguồn nhiệt",
        "Bộ truyền động van hơi hỏng, van kẹt ở độ mở lớn: máy không giảm được tải khi phụ tải tòa nhà giảm.",
        ("Van hơi không đổi độ mở dù nhiệt độ nước lạnh ra thấp",
         "Nước lạnh ra xuống rất thấp → bảo vệ chống đóng băng ngắt máy, sau đó khởi động lại liên tục",
         "Áp suất HTG cao, nồng độ dung dịch đặc tăng, dự trữ kết tinh giảm – có thể kết tinh"),
        "Kiểm tra tín hiệu điều khiển (4–20 mA) và hành trình thực của van, bộ truyền động, khí nén/điện cấp.",
        MucDo("Độ mở van bị kẹt", 60, 100, 100, 5, "%")),
    "lot_khi": SuCo(
        "Lọt không khí vào máy (mất chân không)", "Chân không",
        "Rò rỉ ở mặt bích, van, ống quan sát… không khí lọt vào bình hấp thụ (áp suất ≈ 1 kPa). Khí không ngưng bao "
        "phủ màng dung dịch, cản trở hấp thụ hơi môi chất.",
        ("Áp suất bình hấp thụ cao hơn áp suất bão hòa của nước môi chất",
         "Bộ điều khiển phải mở van hơi lớn hơn; nồng độ dung dịch, áp suất HTG tăng, COP giảm",
         "Bình chứa khí xả đầy nhanh, bơm chân không chạy thường xuyên",
         "Báo động khí không ngưng"),
        "Thử kín (tăng áp N₂, dò rò heli), siết lại mặt bích, thay gioăng; chạy bơm chân không; kiểm tra lượng H₂ (ăn mòn).",
        MucDo("Tốc độ lọt khí", 0.03, 0.30, 0.10, 0.01, "kPa/h")),
    "purge_hong": SuCo(
        "Hệ thống xả khí không hoạt động", "Chân không",
        "Bơm phun (ejector) của hệ thống xả khí nghẹt hoặc van xả khí đóng: khí không ngưng sinh ra hằng ngày "
        "(lọt khí nhỏ, H₂ do ăn mòn) không được rút ra mà tích tụ dần trong bình hấp thụ.",
        ("Áp suất bình chứa khí xả không tăng dù máy chạy",
         "Hiệu quả hấp thụ giảm dần theo thời gian: van hơi mở lớn dần, nồng độ, áp suất HTG tăng dần",
         "Báo động khí không ngưng sau vài giờ"),
        "Kiểm tra bơm phun, van xả khí, ống dẫn khí xả; rút khí bằng bơm chân không.", None),
    "ban_gn": SuCo(
        "Cáu cặn ống nước giải nhiệt (bình hấp thụ, bình ngưng)", "Nước giải nhiệt",
        "Xử lý nước tháp kém, cáu cặn bám trong ống làm giảm hệ số truyền nhiệt bình hấp thụ và bình ngưng.",
        ("Chênh lệch nhiệt độ ngưng tụ – nước giải nhiệt ra tăng",
         "Áp suất bình ngưng, nhiệt độ ngưng cao; dung dịch đặc hơn, áp suất HTG cao",
         "Lượng hơi tiêu thụ tăng, COP giảm"),
        "Vệ sinh ống (chổi, hóa chất), kiểm tra chất lượng nước và chế độ xả đáy tháp giải nhiệt.",
        MucDo("Mức giảm hệ số truyền nhiệt", 20, 70, 50, 5, "%")),
    "quat_thap": SuCo(
        "Hỏng quạt tháp giải nhiệt", "Nước giải nhiệt",
        "Động cơ hoặc dây curoa quạt tháp hỏng: tháp chỉ còn đối lưu tự nhiên.",
        ("Quạt tháp đứng yên dù nhiệt độ nước giải nhiệt cao hơn đặt",
         "Nước giải nhiệt vào tăng nhanh, áp suất bình ngưng và HTG tăng",
         "Máy giới hạn tải, ngắt do nước giải nhiệt quá nóng hoặc áp suất HTG cao"),
        "Kiểm tra nguồn, biến tần, động cơ, curoa, cánh quạt tháp.", None),
    "thieu_nuoc_gn": SuCo(
        "Thiếu lưu lượng nước giải nhiệt", "Nước giải nhiệt",
        "Lọc Y nghẹt, van đóng bớt hoặc bơm giải nhiệt yếu: lưu lượng qua bình hấp thụ và bình ngưng giảm.",
        ("Chênh lệch nhiệt độ nước giải nhiệt vào – ra lớn",
         "Nhiệt độ ngưng tụ và áp suất HTG cao; dung dịch đặc hơn",
         "Áp suất chênh qua bình ngưng/hấp thụ giảm"),
        "Đo chênh áp, lưu lượng; vệ sinh lọc Y, kiểm tra bơm, van.",
        MucDo("Lưu lượng còn lại", 40, 85, 55, 5, "% định mức")),
    "bom_dd": SuCo(
        "Bơm dung dịch yếu", "Dung dịch",
        "Bơm dung dịch (bơm kín) mòn ổ đỡ/cánh hoặc biến tần lỗi: lưu lượng dung dịch loãng đến bình sinh hơi giảm.",
        ("Nồng độ dung dịch đặc tăng cao, dự trữ kết tinh giảm – chống kết tinh phải giới hạn công suất",
         "Nhiệt độ HTG cao, công suất lạnh không đạt",
         "Có thể kết tinh khi tải cao"),
        "Đo dòng điện bơm, kiểm tra mức dung dịch, nhiệt độ cuộn dây; kiểm tra bộ lọc, biến tần.",
        MucDo("Lưu lượng còn lại", 40, 85, 60, 5, "% định mức")),
    "bom_mc": SuCo(
        "Bơm môi chất hỏng", "Môi chất",
        "Bơm môi chất (bơm phun nước môi chất lên chùm ống bay hơi) dừng: chỉ một phần ống được tưới ướt.",
        ("Chênh nhiệt độ nước lạnh ra – nhiệt độ môi chất lớn",
         "Nhiệt độ bay hơi giảm thấp, có thể ngắt bảo vệ nhiệt độ môi chất thấp",
         "Công suất lạnh giảm mạnh, nước lạnh ra cao"),
        "Kiểm tra nguồn, rơ-le nhiệt bơm môi chất, mức nước môi chất trong máng bình bay hơi.", None),
    "hoat_tinh": SuCo(
        "Thiếu chất hoạt tính bề mặt (octanol)", "Dung dịch",
        "Chất hoạt tính bề mặt (2-ethylhexanol) bị tiêu hao: màng dung dịch trong bình hấp thụ kém xáo trộn, "
        "tốc độ hấp thụ giảm.",
        ("Hiệu quả hấp thụ giảm: dung dịch loãng ra khỏi bình hấp thụ đặc hơn bình thường",
         "Van hơi mở lớn hơn, áp suất HTG cao, dự trữ kết tinh giảm",
         "Không có báo động riêng – phải so sánh với số liệu vận hành chuẩn"),
        "Lấy mẫu dung dịch kiểm tra mùi/nồng độ octanol, bổ sung theo hướng dẫn của hãng.", None),
    "nhiem_mc": SuCo(
        "Nước môi chất nhiễm LiBr", "Môi chất",
        "Dung dịch sôi trào từ bình sinh hơi sang bình ngưng (mức dung dịch cao, khởi động đột ngột): nước môi chất "
        "lẫn LiBr nên sôi ở nhiệt độ cao hơn.",
        ("Nhiệt độ bay hơi (bão hòa) thấp hơn bình thường để giữ nước lạnh ra",
         "Chênh nhiệt độ nước lạnh ra – nhiệt độ bay hơi lớn",
         "Tỉ trọng nước môi chất > 1,02 khi lấy mẫu"),
        "Đo tỉ trọng nước môi chất, xả môi chất về bình hấp thụ (refrigerant blow-down) cho đến khi sạch.",
        MucDo("Nồng độ LiBr trong nước môi chất", 2, 8, 6, 0.5, "%")),
    "mat_dien": SuCo(
        "Mất điện đột ngột (không chạy pha loãng)", "Điện",
        "Mất điện khi máy đang mang tải: bơm dừng ngay, không có chu trình pha loãng. Nhiệt tích trong HTG làm dung dịch "
        "đứng yên đặc thêm; dung dịch đặc trong LTHX nguội dần tới nhiệt độ phòng máy có thể kết tinh.",
        ("Máy dừng không qua PHA LOÃNG",
         "Sau khi có điện: báo động kết tinh, ống tràn J nóng, công suất thấp trong thời gian phá kết tinh",
         "Nước lạnh tăng nhiệt trong thời gian mất điện"),
        "Kiểm tra nguồn, UPS cho bộ điều khiển; khi có điện chạy pha loãng/phá kết tinh theo quy trình của hãng.",
        MucDo("Thời gian mất điện", 0.5, 3.0, 1.5, 0.5, "giờ")),
}
