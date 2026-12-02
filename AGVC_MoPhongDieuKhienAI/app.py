"""AGVC – Mô phỏng hệ thống lạnh và hệ thống điều khiển AI-MLP máy điều hòa Inverter.

Hiển thị trang mô phỏng dựng sẵn (mophong_dieu_khien_ai.html): máy điều hòa Inverter R32 12.000 BTU/h – hệ thống lạnh
lấy từ mô hình của AGVC_MoPhongAC_Inverter (bảng trạng thái xác lập tính bằng CoolProp, bo mạch dàn nóng: khởi động mềm,
giới hạn tần số, EEV, bảo vệ LP · HP · TD, trễ 3 phút; phòng 2 nút nhiệt + 1 nút ẩm) – được điều khiển bởi bộ điều khiển
ESP32: cảm biến SHT31, DS18B20, ADS1115 + cảm biến áp suất, PZEM-004T, LD2410; mạng nơ-ron MLP dự báo 10 phút cho
27 phương án (tần số × quạt dàn lạnh), chọn phương án có hàm mục tiêu J nhỏ nhất; logic mờ dự phòng khi ngoài vùng
tin cậy; so sánh song song với bo mạch dàn lạnh gốc; 6 kịch bản sự cố. Mô phỏng chạy ngay trong trình duyệt.
Tác giả: ThS. Lê Vĩnh Triều – Bộ môn Điện lạnh, Khoa Điện, Trường Cao đẳng nghề An Giang.
"""
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

HERE = Path(__file__).parent

st.set_page_config(page_title="AGVC – Mô phỏng điều khiển AI máy điều hòa", page_icon="🤖",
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
    return (HERE / "mophong_dieu_khien_ai.html").read_text(encoding="utf-8")


# Streamlit mới: st.iframe tự co giãn theo chiều cao trang; bản cũ dùng components.html chiều cao cố định.
if hasattr(st, "iframe"):
    st.iframe(trang_mo_phong(), height="content")
else:
    components.html(trang_mo_phong(), height=3200, scrolling=True)
