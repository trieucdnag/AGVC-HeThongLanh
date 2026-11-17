"""AGVC – Mô phỏng bảo trì máy điều hòa SkyAir theo «Tài liệu hướng dẫn bảo trì điều hòa không khí Sky Air – 14 bước bảo trì Daikin»
(Phòng Đào tạo Daikin Việt Nam). Máy mẫu: dàn lạnh cassette + dàn nóng RZF71 (R32).

Hiển thị trang dựng sẵn (bao_tri_sa.html): 4 bài thực hành (chuẩn bị – kiểm tra trước bảo trì – an toàn; bảo trì dàn lạnh
cassette; bảo trì dàn nóng; kiểm tra sau bảo trì – bàn giao) và bài thi toàn bộ quy trình 14 bước. Mỗi bài có chế độ luyện tập
(gợi ý, giải thích lỗi) và kiểm tra (không gợi ý); chấm điểm tự động theo 36 tiêu chí – 100 điểm do Bộ môn Điện lạnh xây dựng
từ tài liệu, lưu lịch sử kết quả trên trình duyệt, in bảng đánh giá.
Tác giả: ThS. Lê Vĩnh Triều – Bộ môn Điện lạnh, Khoa Điện, Trường Cao đẳng nghề An Giang.
"""
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

HERE = Path(__file__).parent

st.set_page_config(page_title="AGVC – Mô phỏng bảo trì máy điều hòa SkyAir", page_icon="🛠️",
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
    return (HERE / "bao_tri_sa.html").read_text(encoding="utf-8")


# Streamlit mới: st.iframe tự co giãn theo chiều cao trang.
# Bản cũ chưa có st.iframe: dùng components.html với chiều cao cố định.
if hasattr(st, "iframe"):
    st.iframe(trang_mo_phong(), height="content")
else:
    components.html(trang_mo_phong(), height=1900, scrolling=True)
