"""AGVC – Mô phỏng tủ lạnh 2 cửa Inverter điều khiển bằng board mạch.

Hiển thị trang mô phỏng dựng sẵn (tu_lanh_inverter.html): tủ lạnh 2 cửa ngăn đông trên – ngăn mát dưới,
một dàn lạnh, máy nén BLDC biến tần (IPM), quạt dàn lạnh và quạt dàn ngưng DC điều tốc, damper điện,
4 cảm biến NTC, xả đá bằng relay – điện trở; mô phỏng đồng thời hệ thống lạnh và sơ đồ khối board mạch
(nguồn AC, bus DC 310 V, nguồn xung 12 V / 5 V, MCU, ngõ ra, điện áp chân cảm biến), mã lỗi, 9 sự cố.
Mô phỏng chạy theo thời gian ngay trong trình duyệt nên thao tác không làm tải lại trang.
Tác giả: ThS. Lê Vĩnh Triều – Bộ môn Điện lạnh, Khoa Điện, Trường Cao đẳng nghề An Giang.
Bảng tính chất môi chất được tính trước bằng CoolProp trong tools/gen.py.
"""
import re
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

HERE = Path(__file__).parent

st.set_page_config(page_title="AGVC – Tủ lạnh 2 cửa Inverter", page_icon="❄️",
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
    html = (HERE / "tu_lanh_inverter.html").read_text(encoding="utf-8")
    # Nhúng Plotly từ gói Python để đồ thị hiển thị cả khi không có Internet
    try:
        from plotly.offline import get_plotlyjs
        js = get_plotlyjs().replace("</script", "<\\/script")
        html = re.sub(r"<!--AGVC-LIBS-->.*?<!--/AGVC-LIBS-->",
                      lambda _: "<script>" + js + "</script>", html, flags=re.S)
    except Exception:
        pass  # không có gói plotly: dùng CDN như trang gốc
    return ("<!doctype html><html lang='vi'><head><meta charset='utf-8'>"
            "<meta name='viewport' content='width=device-width,initial-scale=1'></head>"
            "<body style='margin:0'>" + html + "</body></html>")


# Streamlit mới: st.iframe tự co giãn theo chiều cao trang.
# Bản cũ chưa có st.iframe: dùng components.html với chiều cao cố định.
if hasattr(st, "iframe"):
    st.iframe(trang_mo_phong(), height="content")
else:
    components.html(trang_mo_phong(), height=5600, scrolling=True)
