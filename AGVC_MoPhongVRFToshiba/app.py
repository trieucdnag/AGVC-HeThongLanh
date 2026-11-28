"""AGVC – Mô phỏng hệ thống VRF Toshiba Super MMS (R410A).

Hiển thị trang mô phỏng dựng sẵn (mophong_vrf_toshiba.html): hệ thống lạnh (1 – 4 module dàn nóng,
mỗi module 2 máy nén inverter, van 4 ngả, PMV, tối đa 8 dàn lạnh), hệ thống điện (nguồn 3 pha từng
module – chỉnh lưu – DC bus – IPM, nguồn 1 pha dàn lạnh), hệ thống điều khiển (bus U1…U6, A-B, remote,
điều khiển trung tâm) và phần cấu hình – thiết kế theo Design Manual Toshiba Super MMS R410A.
Mô phỏng chạy theo thời gian ngay trong trình duyệt nên thao tác không làm tải lại trang.
Tác giả: ThS. Lê Vĩnh Triều – Bộ môn Điện lạnh, Khoa Điện, Trường Cao đẳng nghề An Giang.
"""
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

HERE = Path(__file__).parent

st.set_page_config(page_title="AGVC – Mô phỏng VRF Toshiba", page_icon="❄️",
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
    return (HERE / "mophong_vrf_toshiba.html").read_text(encoding="utf-8")


# Streamlit mới: st.iframe tự co giãn theo chiều cao trang.
# Bản cũ chưa có st.iframe: dùng components.html với chiều cao cố định.
if hasattr(st, "iframe"):
    st.iframe(trang_mo_phong(), height="content")
else:
    components.html(trang_mo_phong(), height=2300, scrolling=True)
