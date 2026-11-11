"""AGVC – Mô phỏng mô hình thí nghiệm quá trình ngưng tụ (GUNT WL 230).

Hiển thị trang mô phỏng dựng sẵn (ngung_tu.html): bình thủy tinh đun sôi nước cất bằng điện trở 3 kW,
hai ống ngưng giải nhiệt nước – ống đồng mờ (ngưng tụ màng) và ống mạ vàng đánh bóng (ngưng tụ giọt),
bơm tia nước hút chân không, van thông khí, rơ-le áp suất, van an toàn; đồng hồ số T1…T7, F1, F2, P1
như trên bảng máy; tính nhiệt lượng ngưng tụ, mật độ dòng nhiệt, hệ số tỏa nhiệt khi ngưng (thế số),
đồ thị theo thời gian, bảng ghi số liệu thí nghiệm và xuất CSV.
Mô phỏng chạy theo thời gian ngay trong trình duyệt nên thao tác không làm tải lại trang.
Tác giả: ThS. Lê Vĩnh Triều – Bộ môn Điện lạnh, Khoa Điện, Trường Cao đẳng nghề An Giang.
Bảng tính chất nước – hơi nước được tính trước bằng CoolProp trong tools/gen.py.
"""
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

HERE = Path(__file__).parent

st.set_page_config(page_title="AGVC – Mô phỏng quá trình ngưng tụ WL 230", page_icon="❄️",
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
    return (HERE / "ngung_tu.html").read_text(encoding="utf-8")


# Streamlit mới: st.iframe tự co giãn theo chiều cao trang.
# Bản cũ chưa có st.iframe: dùng components.html với chiều cao cố định.
if hasattr(st, "iframe"):
    st.iframe(trang_mo_phong(), height="content")
else:
    components.html(trang_mo_phong(), height=2500, scrolling=True)
