"""AGVC – Mô phỏng nhiệt lượng điều hoà: luồng gió lạnh, luồng nhiệt và tải lạnh của không gian điều hoà, máy 2 cụm.

Hiển thị trang mô phỏng dựng sẵn (nhiet_luong_dieu_hoa.html): 8 kiểu dàn lạnh – treo tường, áp trần,
cassette âm trần, dấu trần nối ống gió, dấu trần không ống gió, tủ đứng, đặt sàn (console) và Multi.
Giải Navier–Stokes không nén 2D trên lưới so le 5 cm (stable fluids, áp suất giải bằng gradient liên hợp),
lực nổi Boussinesq; mặt cắt đứng và mặt bằng sát trần; bản đồ nhiệt độ / vận tốc, hạt gió, khói thử;
số đo vùng làm việc (nhiệt độ, vận tốc, gió lùa, ΔT đầu – cổ chân theo ASHRAE 55).
Luồng nhiệt qua kết cấu bao che và sinh ra bên trong; tính tải lạnh (rút gọn Carrier), chọn công suất máy;
máy inverter điều khiển PI theo nhiệt độ cài đặt.
Mô phỏng chạy ngay trong trình duyệt, không cần Internet.
Tác giả: ThS. Lê Vĩnh Triều – Bộ môn Điện lạnh, Khoa Điện, Trường Cao đẳng nghề An Giang.
"""
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

HERE = Path(__file__).parent

st.set_page_config(page_title="AGVC – Mô phỏng nhiệt lượng điều hoà", page_icon="🌬️",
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
    return (HERE / "nhiet_luong_dieu_hoa.html").read_text(encoding="utf-8")


# Streamlit mới: st.iframe tự co giãn theo chiều cao trang; bản cũ dùng components.html chiều cao cố định.
if hasattr(st, "iframe"):
    st.iframe(trang_mo_phong(), height="content")
else:
    components.html(trang_mo_phong(), height=2000, scrolling=True)
