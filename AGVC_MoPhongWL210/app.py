"""AGVC – Mô phỏng mô hình thí nghiệm quá trình bay hơi (GUNT WL 210).

Hiển thị trang mô phỏng dựng sẵn (wl210.html): ống bay hơi thủy tinh hai lớp, môi chất R1233zd(E) đi từ dưới lên,
nước nóng chảy ngược chiều trong vỏ bọc (bình nước nóng có điện trở 2 kW, bơm 3 cấp), bình góp có ống xoắn đồng
ngưng tụ giải nhiệt nước, van điều chỉnh lưu lượng môi chất, bơm tia nước hút chân không, rơ-le áp suất, van an toàn.
Các dạng dòng chảy khi bay hơi (lỏng chưa sôi, sôi quá lạnh, dòng bọt, dòng nút, dòng hình khuyên, dòng phân tán,
hơi quá nhiệt) và khủng hoảng sôi (sôi màng, khô vách) tính theo mô hình chia đoạn dọc ống; biên dạng nhiệt độ,
mật độ dòng nhiệt, tính toán thế số, đồ thị theo thời gian, bảng ghi số liệu thí nghiệm và xuất CSV.
Mô phỏng chạy theo thời gian ngay trong trình duyệt nên thao tác không làm tải lại trang.
Tác giả: ThS. Lê Vĩnh Triều – Bộ môn Điện lạnh, Khoa Điện, Trường Cao đẳng nghề An Giang.
Bảng tính chất R1233zd(E) được tính trước bằng CoolProp trong tools/gen.py.
"""
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

HERE = Path(__file__).parent

st.set_page_config(page_title="AGVC – Mô phỏng quá trình bay hơi WL 210", page_icon="❄️",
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
    return (HERE / "wl210.html").read_text(encoding="utf-8")


# Streamlit mới: st.iframe tự co giãn theo chiều cao trang.
# Bản cũ chưa có st.iframe: dùng components.html với chiều cao cố định.
if hasattr(st, "iframe"):
    st.iframe(trang_mo_phong(), height="content")
else:
    components.html(trang_mo_phong(), height=4700, scrolling=True)
