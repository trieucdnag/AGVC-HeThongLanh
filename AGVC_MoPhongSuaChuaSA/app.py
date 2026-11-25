"""AGVC – Mô phỏng sửa chữa máy điều hòa SkyAir theo tài liệu đào tạo sửa chữa máy Sky Air của Daikin Việt Nam (khóa 2 ngày)
và «Phiếu đánh giá thực hành sửa chữa – mã lỗi A3».

Hiển thị trang dựng sẵn (sua_chua_sa.html): 6 bài thực hành (chuẩn bị – kiểm tra sơ bộ – nguồn điện; đồng hồ ga – đo thông số –
chẩn đoán chu trình lạnh; remote – PCB – thu hồi ga – chạy khẩn cấp; chẩn đoán – sửa chữa A3; chẩn đoán E4; kiểm tra lý thuyết)
và bài thi chẩn đoán toàn diện theo sơ đồ 9 bước. Tình trạng máy, nguyên nhân sự cố được chọn ngẫu nhiên mỗi lần làm; chế độ luyện
tập (gợi ý, giải thích lỗi) và kiểm tra (không gợi ý); chấm điểm tự động theo 29 tiêu chí – 100 điểm, lưu lịch sử, in bảng đánh giá.
Tác giả: ThS. Lê Vĩnh Triều – Bộ môn Điện lạnh, Khoa Điện, Trường Cao đẳng nghề An Giang.
"""
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

HERE = Path(__file__).parent

st.set_page_config(page_title="AGVC – Mô phỏng sửa chữa máy điều hòa SkyAir", page_icon="🔧",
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
    return (HERE / "sua_chua_sa.html").read_text(encoding="utf-8")


# Streamlit mới: st.iframe tự co giãn theo chiều cao trang.
# Bản cũ chưa có st.iframe: dùng components.html với chiều cao cố định.
if hasattr(st, "iframe"):
    st.iframe(trang_mo_phong(), height="content")
else:
    components.html(trang_mo_phong(), height=1900, scrolling=True)
