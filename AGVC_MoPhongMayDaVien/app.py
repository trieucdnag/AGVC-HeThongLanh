"""AGVC – Mô phỏng hệ thống lạnh máy sản xuất nước đá viên R404A.

Hiển thị trang mô phỏng dựng sẵn (may_da_vien.html): sơ đồ động, đồ thị lgP-h,
bảng điểm nút, công thức thế số, biểu đồ nhiệt lượng và chẩn đoán cho 5 kịch bản.
Số liệu được tính trước bằng CoolProp trong tools/gen.py.
"""
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

HERE = Path(__file__).parent

st.set_page_config(page_title="AGVC – Máy đá viên", page_icon="🧊", layout="wide")

with st.sidebar:
    logo = HERE / "logo_truong.png"
    if logo.exists():
        st.image(str(logo), width=90)
    st.markdown("**Trường Cao đẳng nghề An Giang**  \nKhoa Điện – Bộ môn Điện lạnh")
    st.caption("Máy đá viên R404A một cấp nén, 1000 kg/ngày. Chọn kịch bản ngay trên trang mô phỏng.")

html = (HERE / "may_da_vien.html").read_text(encoding="utf-8")
page = (
    "<!doctype html><html><head><meta charset='utf-8'>"
    "<meta name='viewport' content='width=device-width,initial-scale=1'></head><body style='margin:0'>"
    + html + "</body></html>"
)
components.html(page, height=5200, scrolling=True)
