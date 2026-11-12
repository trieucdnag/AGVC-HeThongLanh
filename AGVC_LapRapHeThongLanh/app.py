"""AGVC – Lắp ráp hệ thống lạnh (kéo thả thiết bị, nối ống, xem môi chất tuần hoàn).

Hiển thị trang dựng sẵn (lap_rap.html): menu 13 hệ thống lạnh, thiết bị và sơ đồ lấy theo các ứng dụng mô phỏng
trong bộ AGVC (một cấp nén, máy điều hòa Non-Inverter – Inverter, kho đông – kho mát, cụm 3 máy nén song song,
kho lạnh có điều chỉnh năng suất ET 422, hai cấp nén, ghép tầng, tủ lạnh mono, tủ lạnh Side-by-Side, máy đá viên,
Water Chiller, chiller hấp thụ LiBr – nước hai cấp). Chọn hệ thống thì thiết bị chính, thiết bị phụ có sẵn trên sơ đồ;
sinh viên kéo sắp xếp, xoay, lật, nối các cửa bằng ống, kiểm tra theo nguyên lý, rồi vận hành để thấy môi chất tuần
hoàn (màu theo trạng thái, dải trắng chạy theo chiều dòng) và nguyên lý từng bước.
Tác giả: ThS. Lê Vĩnh Triều – Bộ môn Điện lạnh, Khoa Điện, Trường Cao đẳng nghề An Giang.
Áp suất các mức tính trước bằng CoolProp trong tools/gen.py.
"""
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

HERE = Path(__file__).parent

st.set_page_config(page_title="AGVC – Lắp ráp hệ thống lạnh", page_icon="🔧",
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
    return (HERE / "lap_rap.html").read_text(encoding="utf-8")


# Streamlit mới: st.iframe tự co giãn theo chiều cao trang.
# Bản cũ chưa có st.iframe: dùng components.html với chiều cao cố định.
if hasattr(st, "iframe"):
    st.iframe(trang_mo_phong(), height="content")
else:
    components.html(trang_mo_phong(), height=1900, scrolling=True)
