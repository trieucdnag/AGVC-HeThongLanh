"""AGVC – Mô phỏng tiêu hao điện năng máy lạnh Inverter và Non-Inverter.

Hiển thị trang mô phỏng dựng sẵn (mophong_dien_nang_ac.html): hai máy điều hòa cùng công suất cho hai phòng giống nhau,
cùng thời tiết và lịch sử dụng – máy Non-Inverter đóng – ngắt máy nén theo thermostat, máy Inverter điều khiển PI tần số
máy nén. Phòng mô hình hai nút nhiệt (không khí + kết cấu), nhiệt độ ngoài trời theo biên độ ngày, bức xạ qua kính theo hướng;
COP tải từng phần, tổn thất đóng – ngắt; hoạt cảnh, đồ thị nhiệt độ – công suất – tần số – điện năng cộng dồn,
tiền điện theo biểu giá bậc thang EVN, CO₂, hoàn vốn, ảnh hưởng nhiệt độ cài đặt, tính toán thế số, xuất CSV.
Mô phỏng chạy ngay trong trình duyệt, không cần Internet.
Tác giả: ThS. Lê Vĩnh Triều – Bộ môn Điện lạnh, Khoa Điện, Trường Cao đẳng nghề An Giang.
"""
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

HERE = Path(__file__).parent

st.set_page_config(page_title="AGVC – Mô phỏng điện năng máy lạnh", page_icon="⚡",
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
    return (HERE / "mophong_dien_nang_ac.html").read_text(encoding="utf-8")


# Streamlit mới: st.iframe tự co giãn theo chiều cao trang; bản cũ dùng components.html chiều cao cố định.
if hasattr(st, "iframe"):
    st.iframe(trang_mo_phong(), height="content")
else:
    components.html(trang_mo_phong(), height=3600, scrolling=True)
