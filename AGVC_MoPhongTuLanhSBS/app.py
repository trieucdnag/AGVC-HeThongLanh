"""AGVC – Mô phỏng tủ lạnh Side-by-Side Inverter, van tiết lưu điện tử 3 ngả.

Hiển thị trang mô phỏng dựng sẵn (tu_lanh_sbs.html): máy nén biến tần, dàn ngưng quạt gió,
ống sưởi chống đọng sương, hồi nhiệt lỏng – hơi, một van EEV động cơ bước 1 đầu vào – 2 đầu ra
cấp cho dàn lạnh ngăn đông và dàn lạnh ngăn mát, van một chiều trên ống hút dàn đông.
Năm tình huống: hoạt động 24 h, tủ mới chạy, tủ đạt độ ngăn đông, tủ đạt độ ngăn mát,
tủ đang xả đá; ba môi chất R600a, R134a, R290; sơ đồ mạch điện board mạch chính, 12 sự cố có mã lỗi. Mô phỏng chạy theo thời gian ngay trong
trình duyệt nên thao tác không làm tải lại trang.
Tác giả: ThS. Lê Vĩnh Triều – Bộ môn Điện lạnh, Khoa Điện, Trường Cao đẳng nghề An Giang.
Bảng tính chất môi chất được tính trước bằng CoolProp trong tools/gen.py.
"""
import re
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

HERE = Path(__file__).parent

st.set_page_config(page_title="AGVC – Tủ lạnh Side-by-Side", page_icon="❄️",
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
    html = (HERE / "tu_lanh_sbs.html").read_text(encoding="utf-8")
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
