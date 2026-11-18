"""AGVC – Mô phỏng hệ thống lạnh cơ bản (dòng môi chất trong hệ thống lạnh 4 thiết bị).

Hiển thị trang mô phỏng dựng sẵn (mophong_hethonglanh_coban.html): máy nén (pittông / rô-to lăn / xoắn ốc, có mặt cắt bên trong),
dàn ngưng tụ giải nhiệt gió, van tiết lưu tay, dàn bay hơi làm lạnh không khí; màu ống theo trạng thái môi chất,
áp suất – nhiệt độ từng điểm; chỉnh quạt, độ bẩn dàn, độ mở van, nhiệt độ không khí vào; đồ thị lgP-h, bảng điểm nút,
so sánh với chế độ chuẩn, tính toán nhiệt thế số, chẩn đoán.
Mô hình chạy ngay trong trình duyệt; bảng tính chất R410A, R32, R22, R134a tính trước bằng CoolProp (tools/gen.py).
Tác giả: ThS. Lê Vĩnh Triều – Bộ môn Điện lạnh, Khoa Điện, Trường Cao đẳng nghề An Giang.
"""
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

HERE = Path(__file__).parent

st.set_page_config(page_title="AGVC – Mô phỏng hệ thống lạnh cơ bản", page_icon="❄️",
                   layout="wide", initial_sidebar_state="collapsed")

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
    return (HERE / "mophong_hethonglanh_coban.html").read_text(encoding="utf-8")


if hasattr(st, "iframe"):
    st.iframe(trang_mo_phong(), height="content")
else:
    components.html(trang_mo_phong(), height=3000, scrolling=True)
