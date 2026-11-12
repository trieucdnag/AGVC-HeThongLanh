"""AGVC – Lắp ráp hệ thống lạnh (kéo thả thiết bị, nối ống, xem môi chất tuần hoàn).

Hiển thị trang dựng sẵn (lap_rap.html): menu 13 hệ thống lạnh tổng hợp từ bộ phần mềm AGVC (một cấp nén,
máy điều hòa 1 chiều – 2 chiều Inverter, kho đông – kho mát, cụm 3 máy nén song song, kho lạnh có van KVP – KVC –
KVL – KVR, hai cấp nén, ghép tầng, tủ lạnh mono, tủ lạnh Side-by-Side, máy đá viên, Water Chiller, máy lạnh
hấp thụ LiBr – nước). Chọn hệ thống thì thiết bị chính, thiết bị phụ, đồng hồ áp suất có sẵn trên sơ đồ; sinh viên kéo sắp xếp,
nối các cửa bằng ống, lắp đồng hồ, kiểm tra theo nguyên lý, rồi vận hành để thấy môi chất tuần hoàn (màu theo
trạng thái, chiều dòng), đồng hồ chỉ áp suất – nhiệt độ bão hòa, nguyên lý từng bước.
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
