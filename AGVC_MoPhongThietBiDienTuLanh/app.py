"""AGVC – Mô phỏng thiết bị điện tủ lạnh mono: cấu tạo và nguyên lý làm việc.

Hiển thị trang mô phỏng dựng sẵn (thiet_bi_dien_tu_lanh.html), 8 thiết bị điện của tủ lạnh mono 2 cửa
(cùng mạch với AGVC_MoPhongTuLanhMono): thermostat, timer xả đá 4 chân, cảm biến nóng (cầu chì nhiệt),
cảm biến lạnh (sò lạnh), thermic PTC, rơ le khởi động kiểu dòng điện, capa chạy, capa đề.
Mỗi thiết bị: hình cắt cấu tạo chuyển động theo trạng thái, đặc tính làm việc, đồng hồ vạn năng, hư hỏng.
Mạch khởi động máy nén: mô hình động cơ một pha hai cuộn dây (lý thuyết hai từ trường quay) với 4 kiểu
khởi động PTC, PTC + capa chạy, rơ le dòng, rơ le dòng + capa đề; OLP, chênh áp lúc khởi động, điện áp nguồn.
Mô phỏng chạy theo thời gian ngay trong trình duyệt, không cần Internet.
Tác giả: ThS. Lê Vĩnh Triều – Bộ môn Điện lạnh, Khoa Điện, Trường Cao đẳng nghề An Giang.
"""
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

HERE = Path(__file__).parent

st.set_page_config(page_title="AGVC – Thiết bị điện tủ lạnh mono", page_icon="⚡",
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
    html = (HERE / "thiet_bi_dien_tu_lanh.html").read_text(encoding="utf-8")
    return ("<!doctype html><html lang='vi'><head><meta charset='utf-8'>"
            "<meta name='viewport' content='width=device-width,initial-scale=1'></head>"
            "<body style='margin:0'>" + html + "</body></html>")


# Streamlit mới: st.iframe tự co giãn theo chiều cao trang; bản cũ dùng components.html chiều cao cố định.
if hasattr(st, "iframe"):
    st.iframe(trang_mo_phong(), height="content")
else:
    components.html(trang_mo_phong(), height=6200, scrolling=True)
