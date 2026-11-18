"""AGVC – Mô phỏng dòng chảy môi chất trong dàn bay hơi và dàn ngưng tụ (cơ học lưu chất dòng hai pha).

Hiển thị trang mô phỏng dựng sẵn (mophong_dongchay_dan.html): một nhánh ống của dàn ống cánh nằm ngang, hoạt cảnh dòng chảy
hai pha bên trong ống (phân tầng, gợn sóng, nút, gián đoạn, hình khuyên, khô vách, sương mù), đầu dò mặt cắt ống, bản đồ chế độ
dòng chảy G – x (Wojtan – Ursenbacher – Thome khi sôi, El Hajal – Thome – Cavallini khi ngưng), hệ số rỗng, vận tốc từng pha,
tổn thất áp suất ma sát – gia tốc – co chữ U (Müller-Steinhagen – Heck / Friedel / Lockhart – Martinelli), hệ số tỏa nhiệt dọc
ống, đồ thị lgP-h, khảo sát số nhánh – đường kính – chiều dài – năng suất, tính toán thế số.
Mô hình chạy ngay trong trình duyệt; bảng tính chất 10 môi chất tính trước bằng CoolProp (tools/gen.py).
Tác giả: ThS. Lê Vĩnh Triều – Bộ môn Điện lạnh, Khoa Điện, Trường Cao đẳng nghề An Giang.
"""
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

HERE = Path(__file__).parent

st.set_page_config(page_title="AGVC – Mô phỏng dòng chảy trong dàn bay hơi, dàn ngưng tụ", page_icon="❄️",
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
    return (HERE / "mophong_dongchay_dan.html").read_text(encoding="utf-8")


if hasattr(st, "iframe"):
    st.iframe(trang_mo_phong(), height="content")
else:
    components.html(trang_mo_phong(), height=4400, scrolling=True)
