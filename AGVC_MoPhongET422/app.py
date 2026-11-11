"""AGVC – Mô phỏng mô hình điều chỉnh năng suất lạnh và sự cố trong hệ thống lạnh (GUNT ET 422).

Hiển thị trang mô phỏng dựng sẵn (et422.html): hệ thống lạnh thương nghiệp một máy nén – hai dàn bay hơi
(buồng lạnh, buồng đông), môi chất R449A; thermostat – van điện từ, rơ-le áp suất kép, van tiết lưu nhiệt,
thiết bị hồi nhiệt, van điều chỉnh áp suất bay hơi KVP, van điều chỉnh năng suất KVC, van điều chỉnh khởi động KVL,
van điều chỉnh áp suất ngưng tụ KVR; xả đá bằng điện trở và bằng gas nóng; 12 sự cố giả lập (có chế độ sự cố ẩn);
đồng hồ số P1…P5, T1…T11, F1, F2, E1; chu trình hai mức áp suất bay hơi trên đồ thị lgP-h, bảng điểm nút,
tính năng suất lạnh từng buồng (thế số), đồ thị theo thời gian, bảng ghi số liệu thí nghiệm và xuất CSV.
Mô phỏng chạy theo thời gian ngay trong trình duyệt nên thao tác không làm tải lại trang.
Tác giả: ThS. Lê Vĩnh Triều – Bộ môn Điện lạnh, Khoa Điện, Trường Cao đẳng nghề An Giang.
Bảng tính chất R449A được tính trước bằng CoolProp trong tools/gen.py.
"""
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

HERE = Path(__file__).parent

st.set_page_config(page_title="AGVC – Mô phỏng điều chỉnh năng suất lạnh và sự cố ET 422", page_icon="❄️",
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
    return (HERE / "et422.html").read_text(encoding="utf-8")


# Streamlit mới: st.iframe tự co giãn theo chiều cao trang.
# Bản cũ chưa có st.iframe: dùng components.html với chiều cao cố định.
if hasattr(st, "iframe"):
    st.iframe(trang_mo_phong(), height="content")
else:
    components.html(trang_mo_phong(), height=4300, scrolling=True)
