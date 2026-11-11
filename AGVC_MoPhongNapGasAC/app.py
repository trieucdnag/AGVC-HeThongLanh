"""AGVC – Mô phỏng hút chân không, thử xì, nạp gas máy điều hòa mono (Non-Inverter, tiết lưu ống mao).

Hiển thị trang mô phỏng dựng sẵn (nap_gas_dieu_hoa.html). Sơ đồ bố trí theo bản vẽ của tác giả: dàn lạnh (dàn bay hơi,
quạt lồng sóc) bên trái – ống nối (ống lỏng, ống hơi, rắc co) – van 2 ngả, van 3 ngả có cửa nạp – dàn nóng bên phải
(bình tách lỏng, máy nén rôto, quạt dàn nóng, dàn ngưng, phin lọc, ống mao); bộ đồng hồ nạp gas, đồng hồ chân không,
máy hút chân không, chai nitơ có van giảm áp, chai gas trên cân điện tử (nạp tay / tự động, nạp hơi / nạp lỏng).
Bốn tình huống: lắp đặt mới (dàn nóng có sẵn gas), nạp lại toàn bộ sau sửa chữa, nạp bổ sung khi thiếu gas,
thu hồi gas về dàn nóng (pump-down); sự cố ẩn rắc co xì; tự đánh giá quy trình, ghi lỗi thao tác.
Mô phỏng chạy theo thời gian ngay trong trình duyệt nên thao tác không làm tải lại trang.
Tác giả: ThS. Lê Vĩnh Triều – Bộ môn Điện lạnh, Khoa Điện, Trường Cao đẳng nghề An Giang.
Bảng tính chất môi chất được tính trước bằng CoolProp trong tools/gen.py.
"""
import re
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

HERE = Path(__file__).parent

st.set_page_config(page_title="AGVC – Hút chân không, nạp gas máy điều hòa", page_icon="❄️",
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
    html = (HERE / "nap_gas_dieu_hoa.html").read_text(encoding="utf-8")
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
    components.html(trang_mo_phong(), height=5200, scrolling=True)
