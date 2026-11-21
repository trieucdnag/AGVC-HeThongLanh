"""
AGVC – MÔ PHỎNG HOẠT ĐỘNG HỆ THỐNG LẠNH KHO MÁT – KHO ĐÔNG
Cụm 3 máy nén ghép song song (2 chạy – 1 dự phòng), R404A, van tiết lưu nhiệt TXV.
Sơ đồ hoạt cảnh gồm: hệ thống lạnh, mạch động lực, mạch điều khiển, tủ điện điều khiển (cùng dòng thời gian).
Tác giả: ThS. Lê Vĩnh Triều - Bộ môn Điện lạnh, Khoa Điện, Trường Cao đẳng nghề An Giang

Chạy:  streamlit run app.py
"""
import io
import random
from dataclasses import asdict
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
import streamlit.components.v1 as components
from plotly.subplots import make_subplots

from core.mo_hinh import (KHO, HP_NGAT, TD_NGAT, V_MAY_NEN, UA_NGUNG, C_QUAT_NGUNG, M_NAP, M_BINH_CHUA)
from core.mo_phong import CaiDat, mo_phong, BAO_DONG, T_CHAY_MIN, T_DUNG_MIN, T_TRE_TANG, T_TRE_GIAM, DT
from core.so_do import tao_html
from core.su_co import SU_CO

# ---- Thông tin đơn vị, tác giả (thống nhất với bộ ứng dụng AGVC) ----
TRUONG = "Trường Cao đẳng nghề An Giang"
DON_VI = "Khoa Điện – Bộ môn Điện lạnh"
TAC_GIA = "ThS. Lê Vĩnh Triều"
CHUC_VU = "Trưởng bộ môn Điện lạnh"
PHIEN_BAN = "1.3"
LOGO = Path(__file__).resolve().parent / "logo_truong.png"

st.set_page_config(page_title="AGVC – Mô phỏng kho lạnh", layout="wide",
                   page_icon=str(LOGO) if LOGO.exists() else "❄️")
st.markdown("""
<style>
  .block-container{padding-top:1.4rem;padding-bottom:1rem;}
  div[data-testid="stMetricValue"]{font-size:1.3rem;}
  div[data-testid="stMetricLabel"] p{font-size:.85rem;}
</style>""", unsafe_allow_html=True)


def nhung_html(html: str, height: int, scrolling: bool = False):
    """Nhúng trang HTML hoạt cảnh: st.iframe (Streamlit mới), dự phòng components.html (bản cũ)."""
    if hasattr(st, "iframe"):
        st.iframe(html, height=height)
    else:
        components.html(html, height=height, scrolling=scrolling)

def fmt(v, n=1):
    if v is None or (isinstance(v, float) and np.isnan(v)):
        return "–"
    return f"{v:,.{n}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def gio_phut(s: float) -> str:
    s = int(round(s))
    return f"{s // 3600:02d}:{(s % 3600) // 60:02d}:{s % 60:02d}"


@st.cache_data(max_entries=40, show_spinner=False)
def chay_mo_phong(cd: CaiDat) -> dict:
    return mo_phong(cd)


@st.cache_data(show_spinner=False)
def logo_base64() -> str:
    import base64
    return base64.b64encode(LOGO.read_bytes()).decode() if LOGO.exists() else ""


# Tiêu đề trang chính – thống nhất với các ứng dụng mô phỏng AGVC (logo, trường, khoa – bộ môn, tên ứng dụng, tác giả)
AGVC_CSS = ("<style>@import url('https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@600;700&display=swap');"
            ".agvc-top{display:flex;flex-wrap:wrap;align-items:flex-end;justify-content:space-between;gap:8px 24px;margin:0 0 10px}"
            ".agvc-top .agvc-l{min-width:0;flex:1 1 520px}"
            ".agvc-brand{display:flex;align-items:center;gap:12px;margin-bottom:10px}"
            ".agvc-brand img{width:56px;height:56px;object-fit:contain;flex:none}"
            ".agvc-school{font-family:'Barlow Condensed','Arial Narrow',sans-serif;font-weight:700;font-size:18px;"
            "letter-spacing:.04em;text-transform:uppercase;line-height:1.15}"
            ".agvc-eyebrow{font-size:12.5px;opacity:.72}"
            ".agvc-h1{font-family:'Barlow Condensed','Arial Narrow',sans-serif;font-weight:700;font-size:clamp(26px,3vw,38px);"
            "line-height:1.05;text-transform:uppercase;letter-spacing:.01em;margin:0;text-wrap:balance}"
            ".agvc-lede{margin:4px 0 0;opacity:.78;max-width:92ch;font-size:14px;line-height:1.5}"
            ".agvc-credit{font-size:12.5px;text-align:right;line-height:1.45;opacity:.85}"
            "@media(max-width:640px){.agvc-credit{text-align:left}}"
            "[data-testid='stMainBlockContainer'],.block-container{padding-top:3.5rem !important}</style>")


def agvc_header(ten, mo_ta=""):
    import re as _re
    _logo = logo_base64()
    _img = f"<img src='data:image/png;base64,{_logo}' alt='Logo {TRUONG}'>" if _logo else ""
    mo_ta = _re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", mo_ta)
    _p = f"<p class='agvc-lede'>{mo_ta}</p>" if mo_ta else ""
    st.markdown(AGVC_CSS + f"<div class='agvc-top'><div class='agvc-l'><div class='agvc-brand'>{_img}<div>"
                f"<div class='agvc-school'>{TRUONG}</div><div class='agvc-eyebrow'>Khoa Điện – Bộ môn Điện lạnh · "
                f"Bộ phần mềm AGVC</div></div></div><div class='agvc-h1' role='heading' aria-level='1'>{ten}</div>{_p}</div>"
                f"<div class='agvc-credit'>Tác giả: <b>{TAC_GIA}</b><br>{CHUC_VU}</div></div>", unsafe_allow_html=True)


# --------------------------------------------------------------------------
# Trạng thái mặc định
# --------------------------------------------------------------------------
MD = CaiDat()
MAC_DINH = dict(
    thoi_gian=24, khoi_dong="dat", T_mt=MD.T_mt, sh_txv=MD.sh_txv,
    mat_dat=MD.mat_dat, mat_vs=MD.mat_vs, mat_chu_ky=MD.mat_chu_ky, mat_xd_max=int(MD.mat_xd_max),
    mat_kt=MD.mat_kt, mat_nho_giot=int(MD.mat_nho_giot), te_epr=MD.te_epr,
    dong_dat=MD.dong_dat, dong_vs=MD.dong_vs, dong_chu_ky=MD.dong_chu_ky, dong_xd_max=int(MD.dong_xd_max),
    dong_kt=MD.dong_kt, dong_nho_giot=int(MD.dong_nho_giot), dong_tre_quat=int(MD.dong_tre_quat),
    dong_t_quat=MD.dong_t_quat,
    te_dat=MD.te_dat, vung_tt=MD.vung_tt, te_ngat=MD.te_ngat, te_dong=MD.te_dong, du_phong=MD.du_phong,
    bt1=False, bt2=False, bt3=False,
    su_co="binh_thuong", muc=0.0, t_su_co=1.0,
    che_do_kt=False, dap_an=None, an_muc=0.0, an_t=1.0, ket_qua_kt=None,
)
for k, v in MAC_DINH.items():
    st.session_state.setdefault(k, v)
ss = st.session_state


def chon_su_co():
    s = SU_CO[ss.su_co]
    ss.muc = float(s.muc.mac_dinh) if s.muc else 0.0


def tao_su_co_ngau_nhien():
    key = random.choice([k for k in SU_CO if k != "binh_thuong"])
    s = SU_CO[key]
    muc = 0.0
    if s.muc:
        m = s.muc
        muc = float(np.clip(m.mac_dinh + random.uniform(-0.15, 0.15) * (m.max - m.min), m.min, m.max))
        if m.buoc >= 1:
            muc = float(round(muc))
    ss.update(che_do_kt=True, dap_an=key, an_muc=muc, an_t=random.choice([0.5, 1.0, 1.5, 2.0, 3.0]),
              ket_qua_kt=None)


def thoat_kiem_tra():
    ss.update(che_do_kt=False, dap_an=None, ket_qua_kt=None, su_co="binh_thuong", muc=0.0)


# --------------------------------------------------------------------------
# Thanh điều khiển
# --------------------------------------------------------------------------
sb = st.sidebar
with sb:
    st.markdown(f"<div style='text-align:center;font-size:0.78em;opacity:0.7'>Phiên bản {PHIEN_BAN} · "
                f"© 2026 {TAC_GIA} – {TRUONG}.<br>Bảo lưu mọi quyền.</div>", unsafe_allow_html=True)
    st.divider()

kt = ss.che_do_kt
sb.markdown("### ⚙️ Cấu hình")
sb.caption("Môi chất **R404A** · cụm 3 máy nén piston nửa kín 30 m³/h ghép song song · 1 kho mát + 1 kho đông")
sb.slider("Độ quá nhiệt tĩnh van tiết lưu nhiệt TXV (K)", 2.0, 10.0, step=0.5, key="sh_txv", format="%.1f",
          help="Chỉnh bằng vít điều chỉnh lò xo của van. Độ quá nhiệt làm việc lớn hơn độ quá nhiệt tĩnh khoảng 1 K. "
               "Hai van TXV (kho mát, kho đông) cùng giá trị đặt.")
don_vi = sb.selectbox("Đơn vị áp suất", ["bar", "psi", "kgf", "MPa"],
                      format_func={"bar": "bar (dư)", "psi": "psi (dư)", "kgf": "kgf/cm² (dư)",
                                   "MPa": "MPa (tuyệt đối)"}.get)
nen = sb.radio("Nền sơ đồ", ["trang", "den"], horizontal=True, key="nen_so_do",
               format_func=lambda v: "⬛ Đen" if v == "den" else "⬜ Trắng")

sb.markdown("### 🕒 Mô phỏng")
sb.select_slider("Thời gian mô phỏng (giờ)", [6, 12, 24, 48], key="thoi_gian")
sb.radio("Trạng thái ban đầu", ["dat", "nong"], key="khoi_dong",
         format_func=lambda v: "Kho đang vận hành ổn định" if v == "dat" else "Khởi động kho trống từ nhiệt độ môi trường")
sb.slider("Nhiệt độ môi trường (°C)", 20.0, 43.0, step=0.5, key="T_mt", format="%.1f",
          help="Nhiệt độ không khí vào dàn ngưng và xung quanh vỏ kho.")

with sb.expander("❄️ Kho mát", expanded=False):
    st.slider("Nhiệt độ đặt (°C)", -2.0, 8.0, step=0.5, key="mat_dat", format="%.1f")
    st.slider("Vi sai thermostat (K)", 1.0, 5.0, step=0.5, key="mat_vs", format="%.1f",
              help="Van điện từ mở khi t kho ≥ đặt + vi sai, đóng khi t kho ≤ đặt.")
    st.slider("Van EPR giữ nhiệt độ bay hơi ≥ (°C)", -14.0, -2.0, step=1.0, key="te_epr", format="%.0f")
    st.slider("Chu kỳ xả đá (giờ)", 2.0, 12.0, step=1.0, key="mat_chu_ky", format="%.0f")
    st.slider("Thời gian xả đá tối đa (phút)", 10, 60, step=5, key="mat_xd_max")
    st.slider("Nhiệt độ dàn kết thúc xả đá (°C)", 4.0, 20.0, step=1.0, key="mat_kt", format="%.0f")
    st.slider("Thời gian nhỏ giọt (phút)", 0, 10, key="mat_nho_giot")
with sb.expander("🧊 Kho đông", expanded=False):
    st.slider("Nhiệt độ đặt (°C) ", -28.0, -15.0, step=0.5, key="dong_dat", format="%.1f")
    st.slider("Vi sai thermostat (K) ", 1.0, 5.0, step=0.5, key="dong_vs", format="%.1f")
    st.slider("Chu kỳ xả đá (giờ) ", 2.0, 12.0, step=1.0, key="dong_chu_ky", format="%.0f")
    st.slider("Thời gian xả đá tối đa (phút) ", 10, 60, step=5, key="dong_xd_max")
    st.slider("Nhiệt độ dàn kết thúc xả đá (°C) ", 4.0, 20.0, step=1.0, key="dong_kt", format="%.0f")
    st.slider("Thời gian nhỏ giọt (phút) ", 0, 10, key="dong_nho_giot")
    st.slider("Trễ quạt tối đa sau xả đá (phút)", 0, 10, key="dong_tre_quat")
    st.slider("Quạt chạy lại khi dàn ≤ (°C)", -15.0, 0.0, step=1.0, key="dong_t_quat", format="%.0f")
with sb.expander("🏭 Cụm máy nén", expanded=False):
    st.slider("Nhiệt độ bay hơi đặt – áp suất hút (°C)", -36.0, -24.0, step=1.0, key="te_dat", format="%.0f")
    st.slider("Vùng trung tính (K)", 2.0, 10.0, step=1.0, key="vung_tt", format="%.0f",
              help="Trong vùng trung tính bộ điều khiển giữ nguyên số máy nén đang chạy.")
    st.slider("Pump-down: ngắt khi bão hòa hút ≤ (°C)", -45.0, -34.0, step=1.0, key="te_ngat", format="%.0f")
    st.slider("Pump-down: đóng khi bão hòa hút ≥ (°C)", -30.0, -16.0, step=1.0, key="te_dong", format="%.0f")
    st.selectbox("Máy nén dự phòng", ["Luân phiên", "MN1", "MN2", "MN3"], key="du_phong",
                 help="Luân phiên: máy nào ít giờ chạy được khởi động trước, tối đa 2 máy chạy cùng lúc. "
                      "MNx: máy đó chỉ chạy khi một trong hai máy chính bị lỗi hoặc khóa bảo trì.")
    st.caption("Khóa bảo trì (cách ly máy nén):")
    c1, c2, c3 = st.columns(3)
    c1.checkbox("MN1", key="bt1"); c2.checkbox("MN2", key="bt2"); c3.checkbox("MN3", key="bt3")

ten_ds = {k: s.ten for k, s in SU_CO.items()}
if not kt:
    sb.markdown("### 🛠️ Sự cố")
    sb.selectbox("Kịch bản", list(SU_CO), key="su_co", format_func=ten_ds.get, on_change=chon_su_co)
    sc = SU_CO[ss.su_co]
    if sc.muc:
        m = sc.muc
        sb.slider(f"{m.nhan}" + (f" ({m.don_vi})" if m.don_vi else ""), float(m.min), float(m.max),
                  step=float(m.buoc), key="muc")
    if ss.su_co != "binh_thuong":
        sb.slider("Thời điểm xuất hiện (giờ thứ)", 0.0, float(ss.thoi_gian) - 1, step=0.5, key="t_su_co", format="%.1f")
    sb.markdown("### 🎓 Chế độ kiểm tra")
    sb.button("Tạo sự cố ngẫu nhiên (ẩn nguyên nhân)", on_click=tao_su_co_ngau_nhien, width="stretch")
else:
    sb.markdown("### 🎓 Chế độ kiểm tra đang bật")
    sb.info("Tên và thời điểm xuất hiện sự cố đã được ẩn. Phát lại diễn biến, quan sát đồng hồ, mắt ga, "
            "độ quá nhiệt, chu kỳ máy nén, xả đá… rồi chẩn đoán ở khung dưới sơ đồ.")
    sb.button("Thoát chế độ kiểm tra", on_click=thoat_kiem_tra, width="stretch")

# --------------------------------------------------------------------------
# Mô phỏng
# --------------------------------------------------------------------------
loi_cd = []
if ss.te_ngat >= ss.te_dat - ss.vung_tt / 2:
    loi_cd.append("ngưỡng ngắt pump-down phải thấp hơn cận dưới vùng trung tính")
if ss.te_dong <= ss.te_dat + ss.vung_tt / 2:
    loi_cd.append("ngưỡng đóng pump-down phải cao hơn cận trên vùng trung tính")
su_co, muc, t_sc = (ss.dap_an, ss.an_muc, ss.an_t) if kt else (ss.su_co, float(ss.muc), float(ss.t_su_co))
cd = CaiDat(
    thoi_gian=float(ss.thoi_gian), khoi_dong=ss.khoi_dong, T_mt=float(ss.T_mt),
    sh_txv=float(ss.sh_txv),
    mat_dat=float(ss.mat_dat), mat_vs=float(ss.mat_vs), mat_chu_ky=float(ss.mat_chu_ky),
    mat_xd_max=float(ss.mat_xd_max), mat_kt=float(ss.mat_kt), mat_nho_giot=float(ss.mat_nho_giot),
    dong_dat=float(ss.dong_dat), dong_vs=float(ss.dong_vs), dong_chu_ky=float(ss.dong_chu_ky),
    dong_xd_max=float(ss.dong_xd_max), dong_kt=float(ss.dong_kt), dong_nho_giot=float(ss.dong_nho_giot),
    dong_tre_quat=float(ss.dong_tre_quat), dong_t_quat=float(ss.dong_t_quat),
    te_dat=float(ss.te_dat), vung_tt=float(ss.vung_tt), te_ngat=float(ss.te_ngat), te_dong=float(ss.te_dong),
    te_epr=float(ss.te_epr), du_phong=ss.du_phong, bao_tri=(ss.bt1, ss.bt2, ss.bt3),
    su_co=su_co, muc=muc, t_su_co=min(t_sc, float(ss.thoi_gian) - 0.5),
)
with st.spinner(f"Đang mô phỏng {ss.thoi_gian} giờ vận hành…"):
    kq = chay_mo_phong(cd)
g = pd.DataFrame(kq["ghi"])
g["gio"] = g["t"] / 3600
tk = kq["thong_ke"]
su_kien = [e for e in kq["su_kien"] if not (kt and e[3] == "an")]

# --------------------------------------------------------------------------
# Tiêu đề, chỉ số tổng hợp
# --------------------------------------------------------------------------
agvc_header('Mô phỏng hoạt động hệ thống lạnh kho mát – kho đông',
            f"Cụm 3 máy nén ghép song song (tối đa 2 máy chạy, 1 máy dự phòng) · R404A · "
            f"van tiết lưu nhiệt TXV (độ quá nhiệt tĩnh {fmt(cd.sh_txv)} K) · "
            f"mô phỏng {ss.thoi_gian} giờ, bước tính {DT:.0f} s")
if loi_cd:
    st.warning("Cài đặt cụm máy nén chưa hợp lý: " + "; ".join(loi_cd) + ".", icon="⚠️")

bd_tong = 0
for b in kq["ghi"]["bd"]:
    bd_tong |= b
so_kd = sum(m["so_kd"] for m in tk["may_nen"])
c = st.columns(6)
c[0].metric("Kho mát – TB (min…max)", f"{fmt(g.T_kk_m.mean())} °C", f"{fmt(g.T_kk_m.min())} … {fmt(g.T_kk_m.max())} °C",
            delta_color="off")
c[1].metric("Kho đông – TB (min…max)", f"{fmt(g.T_kk_d.mean())} °C", f"{fmt(g.T_kk_d.min())} … {fmt(g.T_kk_d.max())} °C",
            delta_color="off")
c[2].metric("Điện năng máy nén", f"{fmt(tk['E_kwh'], 0)} kWh", f"{fmt(tk['E_kwh'] / ss.thoi_gian * 24, 0)} kWh/ngày",
            delta_color="off")
c[3].metric("COP trung bình", fmt(tk["COP"], 2), f"năng suất lạnh {fmt(tk['Q_kwh'], 0)} kWh", delta_color="off")
c[4].metric("Lần khởi động máy nén", f"{so_kd}", f"{fmt(so_kd / ss.thoi_gian, 1)} lần/giờ (cả cụm)", delta_color="off")
so_bd = bin(bd_tong).count("1")
c[5].metric("Loại báo động xuất hiện", f"{so_bd}", "xem nhật ký" if so_bd else "không có", delta_color="inverse" if so_bd else "off")

st.caption("Chọn thẻ **❄️ Sơ đồ hệ thống lạnh · ⚡ Mạch động lực · 🔌 Mạch điều khiển · 🗄️ Tủ điện điều khiển · "
           "📟 Bộ điều khiển A1 · TC1 · TC2** ngay trên sơ đồ – tất cả cùng phát lại một mô phỏng. Bấm vào thiết bị trên mạch điện, tủ điện để xem chức năng, trạng thái và giá trị đo.")
nhung_html(tao_html(kq, an=kt, nen=nen, don_vi=don_vi), height=1250, scrolling=True)

# --------------------------------------------------------------------------
# Chẩn đoán (chế độ kiểm tra)
# --------------------------------------------------------------------------
if kt:
    with st.container(border=True):
        st.markdown("#### 🎓 Chẩn đoán của sinh viên")
        c1, c2 = st.columns([3, 1])
        chon = c1.selectbox("Theo em, hệ thống đang gặp sự cố nào?", list(SU_CO), index=None,
                            format_func=ten_ds.get, placeholder="Chọn chẩn đoán…")
        if c2.button("Kiểm tra đáp án", width="stretch", disabled=chon is None):
            ss.ket_qua_kt = chon
        if ss.ket_qua_kt:
            if ss.ket_qua_kt == ss.dap_an:
                st.success(f"Chính xác: **{ten_ds[ss.dap_an]}** (xuất hiện lúc {gio_phut(ss.an_t * 3600)[:5]}).")
            else:
                st.error(f"Chưa đúng. Em chọn: {ten_ds[ss.ket_qua_kt]}. Đáp án: **{ten_ds[ss.dap_an]}** "
                         f"(xuất hiện lúc {gio_phut(ss.an_t * 3600)[:5]}).")
            st.caption("Đối chiếu thẻ «Dấu hiệu nhận biết sự cố» để rút kinh nghiệm.")

# --------------------------------------------------------------------------
# Các thẻ chi tiết
# --------------------------------------------------------------------------
tab1, tab2, tab3, tab4, tab5, tab7, tab6 = st.tabs(
    ["📈 Diễn biến theo thời gian", "📊 Thống kê vận hành", "📜 Nhật ký sự kiện",
     "🔍 Dấu hiệu nhận biết sự cố", "🧭 Nguyên lý điều khiển", "⚡ Mạch điện – tủ điện", "ℹ️ Về mô hình"])

with tab1:
    fig = make_subplots(rows=6, cols=1, shared_xaxes=True, vertical_spacing=0.025,
                        subplot_titles=["Nhiệt độ không khí và hàng hóa (°C)",
                                        "Nhiệt độ bão hòa: ngưng tụ, hút, bay hơi từng dàn (°C)",
                                        "Trạng thái máy nén và quạt dàn ngưng",
                                        "Độ quá nhiệt ra dàn lạnh (K)",
                                        "Công suất điện và năng suất lạnh (kW)",
                                        "Đá bám dàn lạnh (kg)"],
                        row_heights=[0.22, 0.2, 0.14, 0.14, 0.16, 0.14])
    x = g.gio
    for col, ten, mau, dash in [("T_kk_m", "KK kho mát", "#20c997", None), ("T_hang_m", "Hàng kho mát", "#20c997", "dot"),
                                ("T_kk_d", "KK kho đông", "#4c8dff", None), ("T_hang_d", "Hàng kho đông", "#4c8dff", "dot")]:
        fig.add_trace(go.Scatter(x=x, y=g[col], name=ten, line=dict(color=mau, width=1.4, dash=dash)), 1, 1)
    for col, ten, mau in [("Tc", "tk ngưng tụ", "#ff6b6b"), ("Te_m", "to dàn kho mát", "#20c997"),
                          ("Te_d", "to dàn kho đông", "#4c8dff"), ("Te_hut", "bão hòa ống góp hút", "#adb5bd")]:
        fig.add_trace(go.Scatter(x=x, y=g[col], name=ten, line=dict(color=mau, width=1.2)), 2, 1)
    for j, mau in zip(range(1, 4), ["#ff922b", "#fcc419", "#94d82d"]):
        y = np.where(g[f"mn{j}"] == 1, 4 - j + 0.35, 4 - j)
        fig.add_trace(go.Scatter(x=x, y=y, name=f"MN{j}", line=dict(color=mau, width=1.4, shape="hv")), 3, 1)
    fig.add_trace(go.Scatter(x=x, y=g.quat_ngung * 0.3, name="Quạt dàn ngưng (0–2)", line=dict(color="#868e96", width=1, shape="hv")), 3, 1)
    fig.add_trace(go.Scatter(x=x, y=g.SH_m, name="SH kho mát", line=dict(color="#20c997", width=1.2), connectgaps=False), 4, 1)
    fig.add_trace(go.Scatter(x=x, y=g.SH_d, name="SH kho đông", line=dict(color="#4c8dff", width=1.2), connectgaps=False), 4, 1)
    fig.add_trace(go.Scatter(x=x, y=g.W, name="Điện máy nén", line=dict(color="#ff6b6b", width=1.2)), 5, 1)
    fig.add_trace(go.Scatter(x=x, y=g.Q_m + g.Q_d, name="Năng suất lạnh", line=dict(color="#4dabf7", width=1.2)), 5, 1)
    fig.add_trace(go.Scatter(x=x, y=g.da_m, name="Đá – kho mát", line=dict(color="#20c997", width=1.2)), 6, 1)
    fig.add_trace(go.Scatter(x=x, y=g.da_d, name="Đá – kho đông", line=dict(color="#4c8dff", width=1.2)), 6, 1)
    fig.update_yaxes(tickvals=[1, 2, 3], ticktext=["MN3", "MN2", "MN1"], row=3, col=1)
    fig.update_xaxes(title_text="Thời gian (giờ)", row=6, col=1, dtick=2 if ss.thoi_gian <= 24 else 4)
    fig.update_layout(height=1250, margin=dict(l=10, r=10, t=40, b=30), hovermode="x unified",
                      legend=dict(x=1.01, y=1, xanchor="left", font=dict(size=11)))
    st.plotly_chart(fig, width="stretch")
    buf = io.StringIO()
    g.drop(columns=["bd"]).to_csv(buf, index=False)
    st.download_button("⬇️ Tải số liệu mô phỏng (CSV)", buf.getvalue().encode("utf-8-sig"),
                       file_name="mo_phong_kho_lanh.csv", mime="text/csv")

with tab2:
    st.markdown("##### Cụm máy nén")
    df_mn = pd.DataFrame([{
        "Máy nén": m["ten"] + (" (khóa bảo trì)" if m["bao_tri"] else ""),
        "Giờ chạy trong mô phỏng": fmt(m["gio_mp"], 2),
        "Tỉ lệ thời gian chạy": f"{m['gio_mp'] / ss.thoi_gian * 100:.0f} %",
        "Số lần khởi động": m["so_kd"],
        "Khởi động TB (lần/giờ)": fmt(m["so_kd"] / ss.thoi_gian, 1),
        "Giờ chạy tích lũy cuối kỳ": fmt(m["gio"], 1),
    } for m in tk["may_nen"]])
    st.dataframe(df_mn, hide_index=True, width="stretch")
    st.markdown("##### Hai kho")
    hang = []
    for s, i in (("m", "mat"), ("d", "dong")):
        k = tk["kho"][i]
        tg = k["tg_xd"]
        hang.append({
            "Kho": KHO[i].ten,
            "KK min / TB / max (°C)": f"{fmt(g['T_kk_' + s].min())} / {fmt(g['T_kk_' + s].mean())} / {fmt(g['T_kk_' + s].max())}",
            "Hàng min / max (°C)": f"{fmt(g['T_hang_' + s].min())} / {fmt(g['T_hang_' + s].max())}",
            "Thời gian cấp lỏng": f"{k['ty_le_lam_lanh'] * 100:.0f} %",
            "Số lần xả đá": k["so_xd"],
            "Thời gian xả TB (phút)": fmt(np.mean(tg), 1) if tg else "–",
            "Kết thúc do quá thời gian": sum(1 for r in k["ly_do_xd"] if r == "thời gian"),
            "Đá bám tối đa (kg)": fmt(g["da_" + s].max(), 2),
        })
    st.dataframe(pd.DataFrame(hang), hide_index=True, width="stretch")
    st.markdown("##### Năng lượng")
    st.markdown(f"- Điện năng máy nén: **{fmt(tk['E_kwh'], 1)} kWh** trong {ss.thoi_gian} giờ "
                f"(công suất TB {fmt(tk['E_kwh'] / ss.thoi_gian, 2)} kW)\n"
                f"- Năng suất lạnh cấp cho hai kho: **{fmt(tk['Q_kwh'], 1)} kWh** → COP trung bình **{fmt(tk['COP'], 2)}**\n"
                f"- Nhiệt độ ngưng tụ TB {fmt(g.Tc[g.W > 0.1].mean())} °C · nhiệt độ đầu đẩy cao nhất {fmt(g.T_day.max())} °C")
    st.markdown("##### Thời gian từng báo động")
    tg_bd = []
    for b, (_, ten) in enumerate(BAO_DONG):
        n = int(((g.bd.values >> b) & 1).sum())
        if n:
            tg_bd.append({"Báo động": ten, "Thời gian tồn tại (phút)": fmt(n * kq["kc_ghi"] / 60, 0)})
    if tg_bd:
        st.dataframe(pd.DataFrame(tg_bd), hide_index=True, width="stretch")
    else:
        st.success("Không có báo động trong suốt thời gian mô phỏng.")

with tab3:
    df_sk = pd.DataFrame([{"Thời điểm": gio_phut(e[0]), "Nhóm": e[1], "Nội dung": e[2],
                           "Mức": "Báo động" if e[3] == "alarm" else ("Sự cố" if e[3] == "an" else "Thông tin")}
                          for e in su_kien])
    nhom = st.multiselect("Lọc theo nhóm", sorted(df_sk["Nhóm"].unique()) if len(df_sk) else [],
                          placeholder="Tất cả các nhóm")
    xem = df_sk[df_sk["Nhóm"].isin(nhom)] if nhom else df_sk
    st.caption(f"{len(xem)} / {len(df_sk)} sự kiện")
    st.dataframe(xem, hide_index=True, width="stretch", height=480)
    c1, c2 = st.columns(2)
    c1.download_button("⬇️ Nhật ký (CSV – mở bằng Excel)", df_sk.to_csv(index=False).encode("utf-8-sig"),
                       file_name="nhat_ky_kho_lanh.csv", mime="text/csv", width="stretch")
    dong_txt = [f"NHẬT KÝ VẬN HÀNH – MÔ PHỎNG HỆ THỐNG LẠNH KHO MÁT – KHO ĐÔNG",
                f"{TRUONG} – {DON_VI} – {TAC_GIA}", ""]
    dong_txt += [f"{r['Thời điểm']}  [{r['Nhóm']}] {r['Nội dung']}" for _, r in df_sk.iterrows()]
    c2.download_button("⬇️ Nhật ký (TXT)", "\n".join(dong_txt).encode("utf-8"), file_name="nhat_ky_kho_lanh.txt",
                       mime="text/plain", width="stretch")

with tab4:
    hien_tai = None if kt else cd.su_co
    for key, s in SU_CO.items():
        if key == "binh_thuong":
            continue
        tieu_de = f"{'▶ ' if key == hien_tai else ''}{s.ten}  ·  _{s.nhom}_"
        with st.expander(tieu_de, expanded=key == hien_tai):
            st.markdown(f"**Cơ chế:** {s.co_che}")
            st.markdown("**Dấu hiệu nhận biết:**\n" + "\n".join(f"- {d}" for d in s.dau_hieu))
            st.markdown(f"**Kiểm tra – xử lý:** {s.kiem_tra}")
    st.caption("Mẹo: dùng nút «⏭ sự kiện» trên sơ đồ để nhảy tới các thời điểm bộ điều khiển đổi trạng thái.")

with tab5:
    st.markdown(f"""
**1. Bộ điều khiển kho (thermostat – van điện từ)**
- Kho mát: van điện từ mở khi t kho ≥ {fmt(cd.mat_dat + cd.mat_vs)} °C, đóng khi t kho ≤ {fmt(cd.mat_dat)} °C.
- Kho đông: van điện từ mở khi t kho ≥ {fmt(cd.dong_dat + cd.dong_vs)} °C, đóng khi t kho ≤ {fmt(cd.dong_dat)} °C.
- Quạt dàn lạnh chạy liên tục, kể cả khi van điện từ đóng; quạt dừng khi xả đá và nhỏ giọt.

**2. Pump-down và điều khiển cụm máy nén theo áp suất hút**
- Thermostat đóng van điện từ → máy nén hút hết môi chất trong dàn → áp suất hút giảm tới ngưỡng ngắt
  {fmt(cd.te_ngat, 0)} °C (bão hòa) → cụm máy nén dừng. Môi chất được giữ ở bình chứa.
- Van điện từ mở → lỏng vào dàn, áp suất hút tăng vượt ngưỡng đóng {fmt(cd.te_dong, 0)} °C → máy nén đầu tiên khởi động.
- Vùng trung tính {fmt(cd.te_dat - cd.vung_tt / 2, 0)} … {fmt(cd.te_dat + cd.vung_tt / 2, 0)} °C: giữ nguyên số máy.
  Cao hơn liên tục {T_TRE_TANG // 60} phút → thêm máy (tối đa 2); thấp hơn liên tục {T_TRE_GIAM // 60} phút → bớt máy.
- Chống khởi động lặp: mỗi máy chạy tối thiểu {T_CHAY_MIN // 60} phút trước khi bị cắt bớt, nghỉ tối thiểu {T_DUNG_MIN // 60} phút trước khi khởi động lại.
- Dự phòng: {"luân phiên – máy ít giờ chạy nhất được khởi động trước, máy nhiều giờ chạy nhất được dừng trước" if cd.du_phong == "Luân phiên" else cd.du_phong + " chỉ chạy khi một trong hai máy chính lỗi hoặc khóa bảo trì"}.

**3. Hai nhiệt độ bay hơi trên một cụm máy nén**
- Kho đông nối thẳng ống góp hút (qua van một chiều): to ≈ nhiệt độ bão hòa hút + 1 K.
- Kho mát qua van điều áp bay hơi EPR: giữ to kho mát ≥ {fmt(cd.te_epr, 0)} °C dù áp suất hút thấp hơn,
  tránh dàn quá lạnh làm khô và đóng băng hàng.

**4. Xả đá bằng điện trở**
- Theo chu kỳ (kho mát {fmt(cd.mat_chu_ky, 0)} giờ, kho đông {fmt(cd.dong_chu_ky, 0)} giờ, lệch pha nhau): đóng van điện từ, dừng quạt, bật điện trở.
- Kết thúc khi cảm biến dàn ≥ {fmt(cd.dong_kt, 0)} °C hoặc hết thời gian tối đa (kho đông {cd.dong_xd_max:.0f} phút) → báo động nếu kết thúc do thời gian.
- Nhỏ giọt {cd.dong_nho_giot:.0f} phút (kho đông) → mở van điện từ, quạt chờ tới khi dàn ≤ {fmt(cd.dong_t_quat, 0)} °C
  (tối đa {cd.dong_tre_quat:.0f} phút) để không thổi hơi nước và hơi nóng vào kho.

**5. Van tiết lưu nhiệt TXV**
- Bầu cảm biến kẹp trên ống hút ra dàn: áp suất hơi trong bầu (theo nhiệt độ ống hút) đẩy màng mở van, áp suất bay hơi và lò xo đẩy đóng van.
- Van giữ độ quá nhiệt làm việc ≈ độ quá nhiệt tĩnh ({fmt(cd.sh_txv)} K) + 1 K; tải tăng → độ quá nhiệt tăng → van mở thêm.
- Khi van đã mở hết vẫn thiếu lỏng (thiếu gas, nghẹt phin, hơi lẫn đường lỏng) thì độ quá nhiệt tăng cao.
- Bầu cảm biến tiếp xúc kém (nóng hơn ống hút) → van mở quá mức, độ quá nhiệt ≈ 0, hơi hút ẩm về máy nén.

**6. Bảo vệ**
- Rơ-le áp suất cao ngắt cả cụm khi áp suất đẩy > {fmt(HP_NGAT, 0)} bar, tự phục hồi khi < 19 bar sau 5 phút.
- Nhiệt độ đầu đẩy > {fmt(TD_NGAT, 0)} °C: ngắt máy nén 15 phút.
- Quạt dàn ngưng số 1 chạy cùng máy nén; quạt số 2 chạy khi tk > 42 °C, dừng khi tk < 36 °C.
""")

with tab7:
    st.markdown(f"""
Các thẻ **⚡ Mạch động lực · 🔌 Mạch điều khiển · 🗄️ Tủ điện điều khiển · 📟 Bộ điều khiển** trên sơ đồ hoạt cảnh phát lại cùng mô phỏng với sơ đồ
hệ thống lạnh: contactor, tiếp điểm, đèn báo, đồng hồ đổi trạng thái theo bộ điều khiển; dây có điện áp tô màu pha (R đỏ, S vàng, T xanh, N xanh lá),
dây có dòng điện có vạch chạy. Bấm vào thiết bị để xem chức năng, trạng thái, điện áp – dòng điện tại thời điểm đang xem.

**1. Mạch động lực** – nguồn 3P + N 380/220 V qua aptomat tổng MCCB, biến dòng CT1–CT3:
- Máy nén MN1–MN3 (3 pha 7,5 kW, khởi động trực tiếp): CB1–CB3 → contactor MC1–MC3 → rơ-le nhiệt OCR1–OCR3.
- Quạt dàn ngưng 1, 2 (1 pha): CB4, CB5 → MC4, MC5 → OCR4, OCR5. Quạt dàn lạnh kho mát, kho đông (1 pha): CB6, CB8 → MC6, MC8.
- Điện trở xả đá kho mát {fmt(KHO['mat'].p_dien_tro, 0)} kW, kho đông {fmt(KHO['dong'].p_dien_tro, 0)} kW (3 pha, đấu sao): CB7, CB9 → MC7, MC9.
- Mạch điều khiển 220 V lấy từ R – N qua CB10 và cầu chì F; tải 1 pha chia cho S, T để cân bằng pha.

**2. Mạch điều khiển 220 V AC** – vẽ kiểu bậc thang đứng giữa thanh nguồn **1** (pha R) và **0** (trung tính), ký hiệu kiểu JIS: tiếp điểm a (thường mở) thanh bên phải, tiếp điểm b (thường đóng) thanh bên trái có vấu, cuộn dây và đèn vẽ hình tròn ghi ký hiệu, thiết bị ngoài tủ (rơ-le áp suất, van điện từ) trong khung nét đứt kèm chiều tác động (UP-ON, UP-OFF, DOWN-OFF), băng chức năng dưới từng khối mạch:
- Chuỗi an toàn: nút dừng khẩn EMS – rơ-le áp suất cao HP – rơ-le áp suất thấp bảo vệ LP → rơ-le AX. AX mất điện thì cả cụm máy nén dừng.
- Máy nén MNx: ngõ ra DOx của bộ điều khiển cụm A1 → công tắc chọn COSx (AUT – OFF – MAN) → AX → OCRx (95-96) → mô-đun bảo vệ nhiệt độ
  đầu đẩy TDx → cuộn dây MCx, đèn chạy L1–L3 song song. Đèn sự cố L4–L6 sáng khi OCRx (97-98) hoặc TDx tác động.
- Sưởi các-te CHx qua tiếp điểm thường đóng MCx 21-22: có điện khi máy nén dừng.
- CX có điện khi bất kỳ MC1–MC3 đóng (tiếp điểm phụ 13-14 mắc song song) → MC4 (quạt ngưng 1); MC5 (quạt ngưng 2) thêm rơ-le áp suất PSF.
- Bộ điều khiển kho TC1, TC2: rơ-le LẠNH → van điện từ SV1, SV2; rơ-le QUẠT → MC6, MC8; rơ-le XẢ ĐÁ → MC7, MC9 (đèn L9, L10).
- Rơ-le báo động ALM của A1 → còi BZ và đèn L11.

**3. Tủ điện điều khiển**
- Mặt tủ: vôn kế, ampe kế có công tắc chuyển mạch (bấm để đổi điểm đo), đồng hồ đa năng (U, I, P, kWh), đèn pha; màn hình bộ điều khiển
  cụm A1 (áp suất hút – đẩy, số máy chạy, báo động) và TC1, TC2 (nhiệt độ kho, «dEF» khi xả đá); mô-đun từng máy nén: đèn chạy/sự cố,
  ampe kế, đồng hồ giờ chạy, số lần khởi động, công tắc chọn COS (AUT – OFF – MAN); đèn quạt – van – xả đá hai kho; dừng khẩn, còi, bảng báo lỗi.
- Bên trong tủ: aptomat, contactor (ô xanh «I» = đang hút), rơ-le nhiệt (cờ đỏ = đã tác động), rơ-le trung gian, mô-đun bảo vệ TD, cầu đấu X1.

**4. Sơ đồ đấu dây chi tiết bộ điều khiển (thẻ 📟)**
- **A1 – bộ điều khiển cụm máy nén:** cầu 1–2 nguồn 230 V; cầu 3 chung rơ-le, 4–7 ngõ ra DO1–DO4 (rơ-le K1–K4) → COS1–COS3 → MC1–MC3,
  DO4 dự phòng; cầu 8–10 rơ-le báo động KA (C – NO – NC) → còi BZ, đèn L11. Cầu 20–24: cảm biến áp suất 2 dây 4–20 mA
  PT1 (áp suất hút, −1…12 bar → AI1) và PT2 (áp suất đẩy, 0…30 bar → AI2), nguồn +24 V DC. Cầu 25–29: ngõ vào số DI1–DI3 nhận
  tiếp điểm báo lỗi từng máy nén (OCR 97-98 ∥ TD), DI4 nhận tiếp điểm phụ AX; cầu 30–32 RS-485 (dự phòng). Hiển thị dòng mA quy đổi
  theo áp suất, vị trí so với vùng trung tính, trạng thái từng ngõ vào/ra và bảng thông số cài đặt (SEt, nZ, PdL, PdH, tUP, tdn, Ont, OFt…).
- **TC1, TC2 – bộ điều khiển nhiệt độ kho:** cầu 1–2 nguồn, 3 chung rơ-le, 4 LẠNH (K1 → van điện từ SV), 5 QUẠT (K2 → MC6/MC8),
  6 XẢ ĐÁ (K3 → MC7/MC9 và đèn L9/L10); cầu 7–9 đầu dò NTC 10 kΩ: Pb1 không khí kho, Pb2 dàn lạnh (kết thúc xả đá, trễ quạt) –
  hiển thị nhiệt độ và điện trở tương ứng để sinh viên đối chiếu khi đo; cầu 10 công tắc cửa (không đấu). Bảng thông số SEt, Hy, IdF,
  MdF, dtE, Fdt, Fnd, FSt lấy theo cài đặt ở thanh bên.
""")
    st.markdown("##### Bảng kê thiết bị điện")
    TB_DIEN = [
        ("MCCB", "Aptomat tổng MCCB 3P", "63 A, 25 kA", "Tủ – hàng 1"),
        ("CT1–CT3", "Biến dòng đo lường", "50/5 A, cấp 1", "Tủ – hàng 1"),
        ("CB1–CB3", "Aptomat máy nén 3P", "25 A, đặc tính D", "Tủ – hàng 1"),
        ("CB4–CB6, CB8", "Aptomat quạt 1P+N", "6 A, đặc tính C", "Tủ – hàng 1"),
        ("CB7, CB9", "Aptomat điện trở xả đá 3P", "10 A, đặc tính C", "Tủ – hàng 1"),
        ("CB10, F", "Aptomat + cầu chì mạch điều khiển", "6 A / 2 A", "Tủ – hàng 1"),
        ("MC1–MC3", "Contactor máy nén", "25 A AC-3, cuộn dây 220 V AC, 1NO + 1NC phụ", "Tủ – hàng 2"),
        ("OCR1–OCR3", "Rơ-le nhiệt máy nén", "12–18 A, chỉnh 16 A", "Tủ – hàng 2"),
        ("MC4, MC5 / OCR4, OCR5", "Contactor + rơ-le nhiệt quạt dàn ngưng", "9 A AC-3 / 1,0–1,6 A", "Tủ – hàng 2"),
        ("MC6, MC8", "Contactor quạt dàn lạnh", "9 A AC-3", "Tủ – hàng 2"),
        ("MC7, MC9", "Contactor điện trở xả đá", "9 A AC-1", "Tủ – hàng 2"),
        ("AX, CX", "Rơ-le trung gian", "220 V AC, 2CO", "Tủ – hàng 3"),
        ("TD1–TD3", "Mô-đun bảo vệ nhiệt độ đầu đẩy (PTC)", f"tác động {fmt(TD_NGAT, 0)} °C, khóa 15 phút", "Tủ – hàng 3"),
        ("A1", "Bộ điều khiển cụm máy nén", "230 V; 2 ngõ vào 4–20 mA, 4 ngõ vào số, 4 rơ-le DO + 1 rơ-le báo động, RS-485", "Cửa tủ"),
        ("PT1, PT2", "Cảm biến áp suất 2 dây 4–20 mA", "hút −1…12 bar; đẩy 0…30 bar; nguồn 24 V DC", "Cụm máy nén"),
        ("TC1, TC2", "Bộ điều khiển nhiệt độ kho", "230 V; 3 rơ-le LẠNH – QUẠT – XẢ ĐÁ; 2 đầu dò, 1 ngõ vào số", "Cửa tủ"),
        ("Pb1, Pb2", "Đầu dò nhiệt độ NTC", "10 kΩ ở 25 °C, B = 3435; không khí kho / dàn lạnh", "Trong kho"),
        ("EMS", "Nút dừng khẩn cấp", "nấm đỏ, tự giữ, 1NC", "Cửa tủ"),
        ("COS1–COS3", "Công tắc chọn AUT – OFF – MAN", "3 vị trí", "Cửa tủ"),
        ("L0…L11, BZ", "Đèn báo Ø22, còi báo động", "220 V AC", "Cửa tủ"),
        ("HP, LP", "Rơ-le áp suất cao / thấp bảo vệ", f"HP ngắt {fmt(HP_NGAT, 0)} bar (tự phục hồi); LP thấp hơn ngưỡng pump-down", "Cụm máy nén"),
        ("PSF", "Rơ-le áp suất điều khiển quạt ngưng 2", "đóng tk 42 °C, mở tk 36 °C", "Cụm máy nén"),
        ("SV1, SV2", "Cuộn dây van điện từ đường lỏng", "220 V AC, 10 W", "Hai dàn lạnh"),
        ("CH1–CH3", "Điện trở sưởi các-te", "100 W, 220 V", "Máy nén"),
        ("X1", "Cầu đấu dây ra thiết bị", "tiết diện 2,5–6 mm², có cầu PE", "Tủ – hàng 4"),
    ]
    df_tb = pd.DataFrame(TB_DIEN, columns=["Ký hiệu", "Tên thiết bị", "Thông số", "Vị trí"])
    st.dataframe(df_tb, hide_index=True, width="stretch")
    st.download_button("⬇️ Bảng kê thiết bị (CSV)", df_tb.to_csv(index=False).encode("utf-8-sig"),
                       file_name="bang_ke_thiet_bi_dien_kho_lanh.csv", mime="text/csv")
    st.markdown("##### Sự cố nhìn từ mạch điện")
    st.dataframe(pd.DataFrame([
        ("Máy nén lỗi – bảo vệ quá tải", "OCRx cờ đỏ, đèn sự cố (L4–L6) sáng, MCx không hút; máy dự phòng tự chạy",
         "Đo dòng 3 pha, điện áp pha, cách điện cuộn dây (MΩ); reset OL sau khi khắc phục"),
        ("Hỏng quạt dàn ngưng số 1", "OCR4 tác động, MC4 không hút dù CX có điện; đèn QUẠT 1 tắt",
         "Đo điện trở cuộn dây, kiểm tra tụ, trục quạt kẹt; reset OCR4"),
        ("Đứt điện trở xả đá kho đông", "Khi xả đá: MC9 hút, có 380 V ở đầu điện trở nhưng dòng 0 A",
         "Cắt điện, đo điện trở từng thanh (Ω = ∞ là đứt)"),
        ("Hỏng quạt dàn lạnh kho đông", "MC8 hút, có 220 V ở động cơ nhưng dòng 0 A, quạt đứng yên",
         "Đo cuộn dây động cơ, kiểm tra tụ, cánh quạt bị đá kẹt"),
        ("Van điện từ kho đông không mở", "TC2 báo LẠNH, có 220 V ở hai đầu cuộn dây SV2 nhưng dòng 0 A",
         "Đo điện trở cuộn dây (∞ là đứt), thử từ trường bằng tua vít; thay cuộn dây"),
        ("Áp suất đẩy cao", "Tiếp điểm HP hở → AX mất điện → mọi MC nhả, A1 báo «HP», còi kêu",
         "Tìm nguyên nhân phía dàn ngưng trước khi cho chạy lại"),
        ("Nhiệt độ đầu đẩy cao", "Mô-đun TDx đèn đỏ, đèn sự cố (L4–L6) sáng, máy nén bị khóa 15 phút",
         "Kiểm tra độ quá nhiệt hút, thiếu gas, dàn ngưng"),
    ], columns=["Sự cố", "Dấu hiệu trên mạch điện / tủ điện", "Đo kiểm – xử lý"]), hide_index=True, width="stretch")
    st.caption("Thông số thiết bị là giá trị điển hình cho mục đích đào tạo; khi lắp đặt thực tế chọn theo dòng định mức "
               "của thiết bị và tài liệu của hãng.")

with tab6:
    st.markdown(f"""
**Mô hình tính**
- Phía môi chất giải tựa ổn định ở mỗi bước {DT:.0f} s: cân bằng lưu lượng máy nén – hai van tiết lưu tìm áp suất hút;
  dàn lạnh tính theo ε-NTU có hiệu chỉnh phần quá nhiệt; dàn ngưng có quán tính nhiệt.
- Tính chất R404A lấy từ CoolProp, xấp xỉ đa thức để tính nhanh (sai số < 0,3 %).
- Kho gồm hai khối nhiệt: không khí + kết cấu và hàng hóa; đá bám dàn làm giảm hệ số truyền nhiệt và lưu lượng gió.
- Lượng gas phân bố giữa dàn ngưng, đường ống, dàn lạnh và bình chứa: thiếu gas → bình chứa cạn, hơi lẫn đường lỏng;
  dư gas → lỏng ngập dàn ngưng.

**Thông số thiết bị mẫu**

| Thiết bị | Thông số |
|---|---|
| Máy nén (3 máy) | Piston nửa kín, {V_MAY_NEN * 3600:.0f} m³/h mỗi máy, tối đa 2 máy chạy |
| Dàn ngưng | UA = {fmt(UA_NGUNG)} kW/K, 2 quạt × {fmt(C_QUAT_NGUNG)} kW/K |
| Kho mát | Năng suất dàn ≈ {fmt(KHO['mat'].q_dm)} kW ở to −8 °C, điện trở xả đá {fmt(KHO['mat'].p_dien_tro)} kW |
| Kho đông | Năng suất dàn ≈ {fmt(KHO['dong'].q_dm)} kW ở to −28 °C, điện trở xả đá {fmt(KHO['dong'].p_dien_tro)} kW |
| Lượng gas nạp | {fmt(M_NAP)} kg R404A; bình chứa {fmt(M_BINH_CHUA)} kg lỏng |

**Giới hạn:** bỏ qua tổn thất áp trên đường ống (trừ ống hút 1 K), không mô phỏng hồi dầu, quá trình khởi động
của máy nén và sự dao động của van TXV. Kết quả đúng xu hướng, gần đúng về trị số; dùng cho giảng dạy.
Các ngưỡng điều khiển là giá trị điển hình cho mục đích đào tạo, cần đối chiếu tài liệu của hãng khi áp dụng thực tế.
""")
