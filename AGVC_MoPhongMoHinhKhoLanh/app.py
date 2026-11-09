"""AGVC – Mô phỏng mô hình kho lạnh: đường đi môi chất trên bản vẽ mặt đứng mô hình thực hành, chạy theo thời gian.

Hiển thị trang mô phỏng dựng sẵn (mo_hinh_kho_lanh.html): bản vẽ mặt đứng khung 2420 × 780 × 1900 mm của
«Mô hình điều khiển và giả lập sự cố hệ thống kho lạnh» (BV-01) vẽ đúng tỉ lệ, đường ống – van – thiết bị đúng vị trí;
mô phỏng theo thời gian ngay trong trình duyệt (tốc độ ×1 thời gian thực … ×180, tạm dừng, chạy nhanh +10 phút / +1 giờ):
thermostat ĐK1, ĐK2, chu kỳ xả đá điện trở / gas nóng, máy nén chạy liên tục (KVC) hoặc theo thermostat, chống khởi động
lặp, KP17W; nhiệt độ – áp suất tại các điểm đo P1–P5, TT1–TT12 hiện ngay trên đường ống và trong hai buồng; đèn, nút
START/STOP/RESET, công tắc COS AUTO/MAN, SA1–SA8 trên mặt tủ điện; công tắc sự cố S1–S3, núm tải giả R1/R2 trên tấm
thiết bị; đồ thị lgP-h chu trình đang chạy, đồ thị diễn biến, nhật ký; sơ đồ mạch động lực và mạch điều khiển (kiểu JIS)
mô phỏng cùng thời điểm. Bảng trạng thái xác lập tính trước bằng mô hình của app AGVC_DieuKhienSuCoKhoLanh (tools/gen.py).
Tác giả: ThS. Lê Vĩnh Triều – Bộ môn Điện lạnh, Khoa Điện, Trường Cao đẳng nghề An Giang.
"""
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

HERE = Path(__file__).parent

st.set_page_config(page_title="AGVC – Mô phỏng mô hình kho lạnh", page_icon="🧊",
                   layout="wide", initial_sidebar_state="collapsed")

# Bỏ thanh bên, thu gọn lề trang để bản vẽ chiếm trọn màn hình máy tính bảng
st.markdown(
    """<style>
    [data-testid="stSidebar"], [data-testid="stSidebarCollapsedControl"],
    [data-testid="collapsedControl"] {display:none !important;}
    .block-container {padding-top:0.6rem; padding-bottom:0; padding-left:0.6rem; padding-right:0.6rem; max-width:100%;}
    header[data-testid="stHeader"] {background:transparent; height:0;}
    </style>""",
    unsafe_allow_html=True,
)

@st.cache_data(show_spinner=False)
def trang_mo_phong() -> str:
    return (HERE / "mo_hinh_kho_lanh.html").read_text(encoding="utf-8")


# Trang gồm: bản vẽ + bảng điều khiển (cao 860 px) · đồ thị lgP-h + diễn biến · sơ đồ mạch điện
components.html(trang_mo_phong(), height=2560, scrolling=True)
