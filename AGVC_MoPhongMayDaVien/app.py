"""AGVC – Mô phỏng hệ thống lạnh máy sản xuất nước đá viên R404A.

Hiển thị trang mô phỏng dựng sẵn (may_da_vien.html): sơ đồ động, đồ thị lgP-h,
bảng điểm nút, công thức thế số, biểu đồ nhiệt lượng và chẩn đoán cho
ba giai đoạn làm đá và chế độ ra đá (xả gas nóng).
Tác giả: ThS. Lê Vĩnh Triều – Bộ môn Điện lạnh, Khoa Điện, Trường Cao đẳng nghề An Giang.
Số liệu được tính trước bằng CoolProp trong tools/gen.py.

Thư viện Plotly được nhúng thẳng từ gói Python `plotly` để đồ thị luôn hiển thị,
không phụ thuộc vào việc trình duyệt tải được CDN.
"""
import re
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

HERE = Path(__file__).parent

st.set_page_config(page_title="AGVC – Máy đá viên", page_icon="🧊",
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
    html = (HERE / "may_da_vien.html").read_text(encoding="utf-8")
    try:
        from plotly.offline import get_plotlyjs
        js = get_plotlyjs().replace("</script", "<\\/script")
        html = re.sub(r"<!--AGVC-LIBS-->.*?<!--/AGVC-LIBS-->",
                      lambda _: "<script>" + js + "</script>", html, flags=re.S)
    except Exception:
        pass  # không có gói plotly: dùng CDN như trang gốc
    return ("<!doctype html><html><head><meta charset='utf-8'>"
            "<meta name='viewport' content='width=device-width,initial-scale=1'></head>"
            "<body style='margin:0'>" + html + "</body></html>")


components.html(trang_mo_phong(), height=5300, scrolling=True)
