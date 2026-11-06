"""AGVC – Mô phỏng tủ lạnh mono 2 cửa, xả đá tự động bằng timer 4 chân.

Hiển thị trang mô phỏng dựng sẵn (tu_lanh_mono.html): tủ lạnh 2 cửa ngăn đông trên – ngăn mát dưới,
một dàn lạnh có quạt và cửa gió chỉnh tay, máy nén tốc độ cố định, ống mao hàn ống hút, thermostat cơ,
timer xả đá 4 chân, sò xả đá, cầu chì nhiệt, điện trở xả đá; mô phỏng đồng thời hệ thống lạnh và
sơ đồ mạch điện (trạng thái tiếp điểm, điện áp chân timer, dòng điện từng nhánh), 8 sự cố (mạch điện, thiếu gas, xì hết gas).
Mô phỏng chạy theo thời gian ngay trong trình duyệt nên thao tác không làm tải lại trang.
Tác giả: ThS. Lê Vĩnh Triều – Bộ môn Điện lạnh, Khoa Điện, Trường Cao đẳng nghề An Giang.
Bảng tính chất môi chất được tính trước bằng CoolProp trong tools/gen.py.
"""
import re
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

HERE = Path(__file__).parent

st.set_page_config(page_title="AGVC – Tủ lạnh mono 2 cửa", page_icon="❄️",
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
    html = (HERE / "tu_lanh_mono.html").read_text(encoding="utf-8")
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
