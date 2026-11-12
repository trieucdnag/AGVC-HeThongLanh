"""AGVC – Mô phỏng các thiết bị trao đổi nhiệt trong hệ thống lạnh (GUNT ET 431).

Hiển thị trang mô phỏng dựng sẵn (et431.html): hệ thống lạnh R513A có bốn thiết bị trao đổi nhiệt – dàn bay hơi
ống cánh (không khí / môi chất), dàn bay hơi tấm (nước / môi chất), bộ quá nhiệt ống lồng (môi chất / môi chất)
có đường bypass, dàn ngưng ống lồng xoắn giải nhiệt nước; mạch nước có bồn, bơm, bộ làm mát bằng nước máy; van
điện từ SV1, SV2, van tiết lưu nhiệt TXV1, TXV2, rơ-le áp suất PSH, PSL; đồng hồ số P1, P2, T1…T13, F1…F3, E1;
đổi cách nối nước ngược chiều / cùng chiều; dòng nhiệt trao đổi ở từng thiết bị (thế số), chu trình lgP-h,
đồ thị theo thời gian, bảng ghi số liệu thí nghiệm và xuất CSV.
Mô phỏng chạy theo thời gian ngay trong trình duyệt nên thao tác không làm tải lại trang.
Tác giả: ThS. Lê Vĩnh Triều – Bộ môn Điện lạnh, Khoa Điện, Trường Cao đẳng nghề An Giang.
Bảng tính chất R513A được tính trước bằng CoolProp trong tools/gen.py; lõi mô hình ở tools/phys.js.
"""
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

HERE = Path(__file__).parent

st.set_page_config(page_title="AGVC – Mô phỏng thiết bị trao đổi nhiệt ET 431", page_icon="❄️",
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
    return (HERE / "et431.html").read_text(encoding="utf-8")


# Streamlit mới: st.iframe tự co giãn theo chiều cao trang.
# Bản cũ chưa có st.iframe: dùng components.html với chiều cao cố định.
if hasattr(st, "iframe"):
    st.iframe(trang_mo_phong(), height="content")
else:
    components.html(trang_mo_phong(), height=3900, scrolling=True)
