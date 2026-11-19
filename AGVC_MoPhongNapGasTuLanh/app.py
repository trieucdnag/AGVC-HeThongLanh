"""AGVC – Mô phỏng hút chân không, thử xì, nạp gas tủ lạnh mono.

Hiển thị trang mô phỏng dựng sẵn (nap_gas_tu_lanh.html): hệ thống lạnh tủ lạnh mono 2 cửa (máy nén tốc độ cố định,
dàn ngưng đối lưu tự nhiên, phin lọc, ống mao hàn ống hút, dàn lạnh có quạt) sau khi sửa chữa, cùng bộ đồng hồ nạp gas,
đồng hồ chân không (micron), bơm chân không, bình nitơ có van giảm áp, bình gas đặt trên cân điện tử.
Sáu nút thao tác: kết nối đồng hồ, thử xì bằng nitơ, hút chân không, sạc gas, chạy test hệ thống, hàn bấm ống;
4 tình huống (kín – khô, xì mối hàn phin lọc, xì dàn lạnh, hệ thống bị ẩm) và chế độ ngẫu nhiên ẩn; đánh giá quy trình.
Máy hút chân không 1,5 – 10 CFM (1/4 – 1 HP), 1 / 2 cấp, ống 1/4" + lõi van hoặc 3/8" tháo lõi; lượng nước đọng 0 – 30 g:
nước sôi trong chân không theo cân bằng nhiệt hóa hơi, bảng dự tính thời gian hút hết nước – đạt 500 micron.
Mô phỏng chạy theo thời gian ngay trong trình duyệt nên thao tác không làm tải lại trang.
Tác giả: ThS. Lê Vĩnh Triều – Bộ môn Điện lạnh, Khoa Điện, Trường Cao đẳng nghề An Giang.
Bảng tính chất môi chất được tính trước bằng CoolProp trong tools/gen.py.
"""
import re
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

HERE = Path(__file__).parent

st.set_page_config(page_title="AGVC – Hút chân không, nạp gas tủ lạnh", page_icon="❄️",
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
    html = (HERE / "nap_gas_tu_lanh.html").read_text(encoding="utf-8")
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


if hasattr(st, "iframe"):
    st.iframe(trang_mo_phong(), height="content")
else:
    components.html(trang_mo_phong(), height=4600, scrolling=True)
