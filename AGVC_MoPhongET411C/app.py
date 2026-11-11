"""AGVC – Mô phỏng mô hình hệ thống lạnh nén hơi (GUNT ET 411C).

Hiển thị trang mô phỏng dựng sẵn (et411c.html): máy nén kín, dàn ngưng tụ và dàn bay hơi ống cánh trong suốt
có quạt, bình chứa cao áp, phin lọc – sấy, kính xem lỏng, lưu lượng kế, cụm tiết lưu gồm van tiết lưu nhiệt
và ba ống mao 1,5 m – 3 m – 6 m, bình tách lỏng, bình chứa dự trữ để nạp thêm / rút bớt môi chất R513A,
rơ-le áp suất cao – thấp; đồng hồ số P1, P2, T1…T5, F1, E1 như trên bảng máy; chu trình trên đồ thị lgP-h,
bảng điểm nút, tính năng suất lạnh, hệ số lạnh, hiệu suất máy nén (thế số), đồ thị theo thời gian,
bảng ghi số liệu thí nghiệm và xuất CSV.
Mô phỏng chạy theo thời gian ngay trong trình duyệt nên thao tác không làm tải lại trang.
Tác giả: ThS. Lê Vĩnh Triều – Bộ môn Điện lạnh, Khoa Điện, Trường Cao đẳng nghề An Giang.
Bảng tính chất R513A được tính trước bằng CoolProp trong tools/gen.py.
"""
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

HERE = Path(__file__).parent

st.set_page_config(page_title="AGVC – Mô phỏng hệ thống lạnh nén hơi ET 411C", page_icon="❄️",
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
    return (HERE / "et411c.html").read_text(encoding="utf-8")


# Streamlit mới: st.iframe tự co giãn theo chiều cao trang.
# Bản cũ chưa có st.iframe: dùng components.html với chiều cao cố định.
if hasattr(st, "iframe"):
    st.iframe(trang_mo_phong(), height="content")
else:
    components.html(trang_mo_phong(), height=3100, scrolling=True)
