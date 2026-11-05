"""AGVC – Mô phỏng hệ thống điều hòa trung tâm Water Chiller giải nhiệt nước.

Hiển thị trang mô phỏng dựng sẵn (water_chiller.html): chiller máy nén ly tâm R134a,
tháp giải nhiệt, bơm nước giải nhiệt và bơm nước lạnh (1 chạy – 1 dự phòng), AHU, FCU,
không gian điều hòa và tủ điện điều khiển (trình tự khởi động – dừng, liên động, bảo vệ,
thử sự cố). Mô phỏng chạy theo thời gian ngay trong trình duyệt nên thao tác trên tủ điện
không làm tải lại trang.
Tác giả: ThS. Lê Vĩnh Triều – Bộ môn Điện lạnh, Khoa Điện, Trường Cao đẳng nghề An Giang.
"""
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

HERE = Path(__file__).parent

st.set_page_config(page_title="AGVC – Water Chiller", page_icon="❄️",
                   layout="wide", initial_sidebar_state="collapsed")

# Bỏ thanh bên, thu gọn lề trang
st.markdown(
    """<style>
    [data-testid="stSidebar"], [data-testid="stSidebarCollapsedControl"],
    [data-testid="collapsedControl"] {display:none !important;}
    .block-container {padding-top:1rem; padding-bottom:0; max-width:100%;}
    header[data-testid="stHeader"] {background:transparent;}
    </style>""",
    unsafe_allow_html=True,
)


@st.cache_data(show_spinner=False)
def trang_mo_phong() -> str:
    return (HERE / "water_chiller.html").read_text(encoding="utf-8")


# Streamlit mới: st.iframe tự co giãn theo chiều cao trang.
# Bản cũ chưa có st.iframe: dùng components.html với chiều cao cố định.
if hasattr(st, "iframe"):
    st.iframe(trang_mo_phong(), height="content")
else:
    components.html(trang_mo_phong(), height=2450, scrolling=True)
