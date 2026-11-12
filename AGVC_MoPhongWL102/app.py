"""AGVC – Mô phỏng mô hình thí nghiệm thay đổi trạng thái chất khí (GUNT WL 102).

Hiển thị trang mô phỏng dựng sẵn (wl102.html): bình 1 trong suốt nén – giãn nở không khí bằng dầu thủy lực
(máy nén / bơm chân không 90 W, van 5/2, van tiết lưu dầu, bình chứa dầu) – quá trình đẳng nhiệt, định luật
Boyle–Mariotte; bình 2 đun nóng không khí bằng điện trở 300 W có bộ điều khiển PID (giới hạn 70 °C) – quá trình
đẳng tích, định luật Gay-Lussac. Đồng hồ số nhiệt độ, áp suất, thể tích như trên bảng máy; tính toán thế số,
đồ thị theo thời gian, đồ thị p–V, p–1/V, p–t (ngoại suy độ không tuyệt đối), bảng ghi số liệu và xuất CSV.
Mô phỏng chạy theo thời gian ngay trong trình duyệt nên thao tác không làm tải lại trang.
Tác giả: ThS. Lê Vĩnh Triều – Bộ môn Điện lạnh, Khoa Điện, Trường Cao đẳng nghề An Giang.
"""
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

HERE = Path(__file__).parent

st.set_page_config(page_title="AGVC – Mô phỏng thay đổi trạng thái chất khí WL 102", page_icon="❄️",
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
    return (HERE / "wl102.html").read_text(encoding="utf-8")


# Streamlit mới: st.iframe tự co giãn theo chiều cao trang.
# Bản cũ chưa có st.iframe: dùng components.html với chiều cao cố định.
if hasattr(st, "iframe"):
    st.iframe(trang_mo_phong(), height="content")
else:
    components.html(trang_mo_phong(), height=3700, scrolling=True)
