"""AGVC – Mô phỏng lắp đặt máy điều hòa không khí Room Air (FTKC25UAVMV / RKC25UAVMV, R32) theo tiêu chuẩn Daikin.

Hiển thị trang dựng sẵn (lap_dat_ra.html): 4 bài thực hành từng công đoạn (dàn lạnh; dàn nóng; ống gas – dây điện –
ống nước xả; hút chân không – thử xì – nạp bổ sung – vận hành) và bài thi toàn bộ quy trình lắp đặt. Mỗi bài có chế độ
luyện tập (gợi ý, giải thích lỗi) và kiểm tra (không gợi ý); chấm điểm tự động theo Bảng đánh giá thực hành lắp đặt Room Air
của Daikin (50 tiêu chí – 100 điểm), lưu lịch sử kết quả trên trình duyệt, in bảng đánh giá.
Cùng bộ máy mô phỏng này được đóng gói SCORM 1.2 cho khóa học LMS «Lắp đặt máy điều hòa Room Air».
Tác giả: ThS. Lê Vĩnh Triều – Bộ môn Điện lạnh, Khoa Điện, Trường Cao đẳng nghề An Giang.
Bảng áp suất bão hòa R32 tính trước bằng CoolProp trong tools/gen.py.
"""
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

HERE = Path(__file__).parent

st.set_page_config(page_title="AGVC – Mô phỏng lắp đặt máy điều hòa Room Air", page_icon="🛠️",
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
    return (HERE / "lap_dat_ra.html").read_text(encoding="utf-8")


# Streamlit mới: st.iframe tự co giãn theo chiều cao trang.
# Bản cũ chưa có st.iframe: dùng components.html với chiều cao cố định.
if hasattr(st, "iframe"):
    st.iframe(trang_mo_phong(), height="content")
else:
    components.html(trang_mo_phong(), height=1900, scrolling=True)
