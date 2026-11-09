"""AGVC – Mô phỏng mô hình kho lạnh: đường đi môi chất trên bản vẽ mặt đứng mô hình thực hành.

Hiển thị trang mô phỏng dựng sẵn (mo_hinh_kho_lanh.html): bản vẽ mặt đứng khung 2420 × 780 × 1900 mm của
«Mô hình điều khiển và giả lập sự cố hệ thống kho lạnh» (BV-01) vẽ đúng tỉ lệ, đường ống – van – thiết bị đặt
đúng vị trí lắp; hoạt cảnh dòng môi chất R404A theo trạng thái (đẩy, ngưng tụ, lỏng, tiết lưu, hút, gas nóng
KVC, gas nóng xả đá, KVD), đồng hồ P1–P5, lưu lượng kế FI1/FI2, mức lỏng bình chứa; 9 tình huống vận hành và
điều khiển từng thiết bị (máy nén, quạt, SV1–SV3, điện trở xả đá), nhiệt độ phòng 10–40 °C; thu phóng, kéo bản vẽ.
Số liệu trạng thái xác lập tính trước bằng mô hình của app AGVC_DieuKhienSuCoKhoLanh (tools/gen.py, CoolProp).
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

CAO = {"Máy tính bảng 12,9\" (ngang)": 940, "Màn hình 24\" / máy chiếu": 1080, "Laptop 14–15\"": 760,
       "Máy tính bảng (dọc)": 1700}


@st.cache_data(show_spinner=False)
def trang_mo_phong() -> str:
    return (HERE / "mo_hinh_kho_lanh.html").read_text(encoding="utf-8")


cao = CAO[st.session_state.get("man_hinh", next(iter(CAO)))]
components.html(trang_mo_phong(), height=cao, scrolling=cao > 1200)
st.selectbox("Cỡ màn hình (chiều cao khung mô phỏng)", list(CAO), key="man_hinh",
             help="Bản vẽ tự co giãn vừa khung; chọn cỡ màn hình để khung cao vừa đủ, không phải cuộn trang.")
