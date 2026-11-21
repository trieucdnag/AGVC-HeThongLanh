"""
AGVC – MÔ PHỎNG HỆ THỐNG ĐIỀU HÒA TRUNG TÂM DÙNG CHILLER HẤP THỤ LiBr – NƯỚC HAI CẤP (HƠI 8 BAR)
Tác giả: ThS. Lê Vĩnh Triều - Bộ môn Điện lạnh, Khoa Điện, Trường Cao đẳng nghề An Giang

Chạy:  streamlit run app.py
"""
import io
import random
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
import streamlit.components.v1 as components
from plotly.subplots import make_subplots

from core.mo_hinh import TB, Q_DM, C_LANH, M_GN, P_HOI_DM, T_LANH_VAO, T_LANH_RA, T_GN_VAO, t_hoi
from core.mo_phong import (CaiDat, mo_phong, BAO_DONG, TRANG_THAI, DT, T_TANG_TAI, T_PHA_LOANG, P_HTG_GH,
                           P_HTG_NGAT, DU_TRU_KT_GH, P_BINH_XA_DAY)
from core.so_do import tao_html
from core.su_co import SU_CO

TRUONG = "Trường Cao đẳng nghề An Giang"
DON_VI = "Khoa Điện – Bộ môn Điện lạnh"
TAC_GIA = "ThS. Lê Vĩnh Triều"
CHUC_VU = "Trưởng bộ môn Điện lạnh"
PHIEN_BAN = "1.1"
LOGO = Path(__file__).resolve().parent / "logo_truong.png"

st.set_page_config(page_title="AGVC – Mô phỏng chiller hấp thụ", layout="wide",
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
    return f"{s // 3600:02d}:{(s % 3600) // 60:02d}"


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


MD = CaiDat()
MAC_DINH = dict(
    thoi_gian=24, lich=(int(MD.gio_bat), int(MD.gio_tat)), chay_lien_tuc=False, t_dat=MD.t_dat, tai_max=int(MD.tai_max),
    t_uot=MD.t_uot, bien_do_uot=MD.bien_do_uot, t_phong_may=MD.t_phong_may, p_hoi=MD.p_hoi, gn_dat=MD.gn_dat,
    chong_kt=True, bom_ck_tu_dong=True, su_co="binh_thuong", muc=0.0, t_su_co=10.0,
    che_do_kt=False, dap_an=None, an_muc=0.0, an_t=10.0, ket_qua_kt=None,
)
for k, v in MAC_DINH.items():
    st.session_state.setdefault(k, v)
ss = st.session_state


def chon_su_co():
    s = SU_CO[ss.su_co]
    ss.muc = float(s.muc.mac_dinh) if s.muc else 0.0
    ss.t_su_co = 14.0 if ss.su_co == "mat_dien" else 10.0


def tao_su_co_ngau_nhien():
    key = random.choice([k for k in SU_CO if k != "binh_thuong"])
    s = SU_CO[key]
    muc = 0.0
    if s.muc:
        m = s.muc
        muc = float(np.clip(m.mac_dinh + random.uniform(-0.15, 0.15) * (m.max - m.min), m.min, m.max))
        muc = round(muc / m.buoc) * m.buoc
    t = random.choice([13.5, 14.0, 14.5]) if key == "mat_dien" else random.choice([8.0, 9.0, 10.0, 11.0, 12.0])
    ss.update(che_do_kt=True, dap_an=key, an_muc=muc, an_t=t, ket_qua_kt=None)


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
sb.caption(f"Chiller hấp thụ LiBr – nước **hai cấp**, gia nhiệt bằng **hơi {P_HOI_DM:.0f} bar**, sơ đồ nối tiếp · "
           f"**{Q_DM / 3.517:.0f} RT** ({fmt(Q_DM, 0)} kW) · nước lạnh {T_LANH_VAO:.0f}/{T_LANH_RA:.0f} °C · "
           f"nước giải nhiệt vào {T_GN_VAO:.0f} °C")
nen = sb.radio("Nền sơ đồ", ["trang", "den"], horizontal=True, key="nen_so_do",
               format_func=lambda v: "⬛ Đen" if v == "den" else "⬜ Trắng")

sb.markdown("### 🕒 Mô phỏng")
sb.select_slider("Thời gian mô phỏng (giờ)", [24, 48], key="thoi_gian")
sb.toggle("Chạy liên tục 24/24", key="chay_lien_tuc")
if not ss.chay_lien_tuc:
    sb.slider("Lịch vận hành (giờ bật – giờ tắt)", 0, 24, key="lich")

with sb.expander("🌤️ Phụ tải và thời tiết", expanded=False):
    st.slider("Phụ tải tòa nhà lúc cao điểm (% năng suất định mức)", 40, 120, step=5, key="tai_max")
    st.slider("Nhiệt độ bầu ướt cao nhất (°C)", 20.0, 30.0, step=0.5, key="t_uot", format="%.1f")
    st.slider("Biên độ dao động bầu ướt trong ngày (K)", 0.0, 6.0, step=0.5, key="bien_do_uot", format="%.1f")
    st.slider("Nhiệt độ phòng máy (°C)", 18.0, 35.0, step=1.0, key="t_phong_may", format="%.0f",
              help="Dung dịch đặc trong máy nguội dần tới nhiệt độ này khi máy dừng.")
    st.slider("Áp suất hơi cấp (bar dư)", 6.0, 9.0, step=0.5, key="p_hoi", format="%.1f")
with sb.expander("🎛️ Cài đặt điều khiển", expanded=False):
    st.slider("Nhiệt độ nước lạnh ra đặt (°C)", 5.0, 10.0, step=0.5, key="t_dat", format="%.1f")
    st.slider("Nhiệt độ nước giải nhiệt vào đặt (°C)", 24.0, 32.0, step=0.5, key="gn_dat", format="%.1f",
              help="Quạt tháp giải nhiệt điều khiển biến tần để giữ nhiệt độ này.")
    st.toggle("Bảo vệ chống kết tinh", key="chong_kt",
              help=f"Giới hạn van hơi khi dự trữ kết tinh tại đầu ra LTHX < {DU_TRU_KT_GH:.0f} K.")
    st.toggle("Bơm chân không tự động", key="bom_ck_tu_dong",
              help=f"Tự chạy khi bình chứa khí xả > {P_BINH_XA_DAY:.0f} kPa.")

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
        sb.slider("Thời điểm xuất hiện (giờ)", 0.0, float(ss.thoi_gian) - 1, step=0.5, key="t_su_co", format="%.1f")
    sb.markdown("### 🎓 Chế độ kiểm tra")
    sb.button("Tạo sự cố ngẫu nhiên (ẩn nguyên nhân)", on_click=tao_su_co_ngau_nhien, width="stretch")
else:
    sb.markdown("### 🎓 Chế độ kiểm tra đang bật")
    sb.info("Tên và thời điểm sự cố đã được ẩn. Phát lại diễn biến, quan sát áp suất, nhiệt độ, nồng độ dung dịch, "
            "dự trữ kết tinh, khí không ngưng… rồi chẩn đoán ở khung dưới sơ đồ.")
    sb.button("Thoát chế độ kiểm tra", on_click=thoat_kiem_tra, width="stretch")

# --------------------------------------------------------------------------
# Mô phỏng
# --------------------------------------------------------------------------
su_co, muc, t_sc = (ss.dap_an, ss.an_muc, ss.an_t) if kt else (ss.su_co, float(ss.muc), float(ss.t_su_co))
gio_bat, gio_tat = ss.lich
cd = CaiDat(
    thoi_gian=float(ss.thoi_gian), gio_bat=float(gio_bat), gio_tat=float(gio_tat), chay_lien_tuc=ss.chay_lien_tuc,
    t_dat=float(ss.t_dat), tai_max=float(ss.tai_max), t_uot=float(ss.t_uot), bien_do_uot=float(ss.bien_do_uot),
    t_phong_may=float(ss.t_phong_may), p_hoi=float(ss.p_hoi), gn_dat=float(ss.gn_dat), chong_kt=ss.chong_kt,
    bom_ck_tu_dong=ss.bom_ck_tu_dong, su_co=su_co, muc=muc, t_su_co=min(t_sc, float(ss.thoi_gian) - 0.5),
)
with st.spinner(f"Đang mô phỏng {ss.thoi_gian} giờ vận hành…"):
    kq = chay_mo_phong(cd)
g = pd.DataFrame(kq["ghi"])
g["gio"] = g["t"] / 3600
tk = kq["thong_ke"]
su_kien = [e for e in kq["su_kien"] if not (kt and e[3] == "an")]

agvc_header('Mô phỏng hệ thống điều hòa trung tâm dùng chiller hấp thụ',
            f"Chiller hấp thụ LiBr – nước hai cấp {Q_DM / 3.517:.0f} RT, gia nhiệt bằng hơi {fmt(cd.p_hoi)} bar · "
            f"tháp giải nhiệt · phụ tải tòa nhà theo giờ · mô phỏng {ss.thoi_gian} giờ, bước tính {DT:.0f} s")
if not ss.chay_lien_tuc and gio_bat >= gio_tat:
    st.warning("Giờ bật phải nhỏ hơn giờ tắt – chiller sẽ không chạy.", icon="⚠️")

bd_tong = 0
for b in kq["ghi"]["bd"]:
    bd_tong |= b
chay = g[(g.tt == 2) & g.Te.notna()]
c = st.columns(6)
c[0].metric("Năng suất lạnh đã cấp", f"{fmt(tk['Q_kwh'], 0)} kWh", f"{fmt(tk['Q_kwh'] / 3.517, 0)} RTh", delta_color="off")
c[1].metric("Hơi tiêu thụ", f"{fmt(tk['hoi_kg'] / 1000, 1)} tấn",
            f"{fmt(tk['hoi_kg'] / max(tk['Q_kwh'] / 3.517, 1), 2)} kg/RTh", delta_color="off")
c[2].metric("COP nhiệt trung bình", fmt(tk["COP"], 2), "nhiệt lạnh / nhiệt hơi cấp", delta_color="off")
c[3].metric("Điện bơm, quạt", f"{fmt(tk['dien_kwh'], 0)} kWh", f"{fmt(tk['gio_chay'], 1)} giờ chiller chạy", delta_color="off")
dat = (chay.T_lanh_ra - cd.t_dat).abs() <= 1.0
c[4].metric("Nước lạnh ra khi chạy", f"{fmt(chay.T_lanh_ra.mean())} °C" if len(chay) else "–",
            f"{dat.mean() * 100:.0f} % thời gian đạt đặt ± 1 K" if len(chay) else "", delta_color="off")
so_bd = bin(bd_tong).count("1")
c[5].metric("Loại báo động xuất hiện", f"{so_bd}", "xem nhật ký" if so_bd else "không có",
            delta_color="inverse" if so_bd else "off")

nhung_html(tao_html(kq, an=kt, nen=nen, bat_dau=12.0), height=1200, scrolling=True)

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
                st.success(f"Chính xác: **{ten_ds[ss.dap_an]}** (xuất hiện lúc {gio_phut(ss.an_t * 3600)}).")
            else:
                st.error(f"Chưa đúng. Em chọn: {ten_ds[ss.ket_qua_kt]}. Đáp án: **{ten_ds[ss.dap_an]}** "
                         f"(xuất hiện lúc {gio_phut(ss.an_t * 3600)}).")
            st.caption("Đối chiếu thẻ «Dấu hiệu nhận biết sự cố» để rút kinh nghiệm.")

tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs(
    ["📈 Diễn biến theo thời gian", "📊 Thống kê vận hành", "📜 Nhật ký sự kiện",
     "🔍 Dấu hiệu nhận biết sự cố", "🧭 Nguyên lý điều khiển", "ℹ️ Về mô hình"])

with tab1:
    fig = make_subplots(rows=6, cols=1, shared_xaxes=True, vertical_spacing=0.025,
                        subplot_titles=["Nước lạnh và nước giải nhiệt (°C)",
                                        "Phụ tải, năng suất lạnh, nhiệt cấp HTG (kW)",
                                        "Áp suất tuyệt đối (kPa, thang log)",
                                        "Nồng độ dung dịch LiBr (%)",
                                        "Dự trữ kết tinh tại đầu ra LTHX (K) và mức kết tinh (%)",
                                        "Khí không ngưng (kPa) và bình chứa khí xả (kPa)"],
                        row_heights=[0.2, 0.18, 0.16, 0.16, 0.15, 0.15],
                        specs=[[{}], [{"secondary_y": True}], [{}], [{}], [{"secondary_y": True}], [{"secondary_y": True}]])
    x = g.gio
    for col, ten, mau, dash in [("T_lanh_ra", "Nước lạnh ra", "#339af0", None), ("T_lanh_vao", "Nước lạnh hồi", "#74c0fc", "dot"),
                                ("T_gn_vao", "Giải nhiệt vào", "#20c997", None), ("T_gn_ra", "Giải nhiệt ra", "#63e6be", "dot"),
                                ("wb", "Bầu ướt", "#adb5bd", "dash")]:
        fig.add_trace(go.Scatter(x=x, y=g[col], name=ten, line=dict(color=mau, width=1.3, dash=dash)), 1, 1)
    fig.add_trace(go.Scatter(x=x, y=g.Load, name="Phụ tải", line=dict(color="#ffa94d", width=1.3)), 2, 1)
    fig.add_trace(go.Scatter(x=x, y=g.Q_e, name="Năng suất lạnh", line=dict(color="#339af0", width=1.3)), 2, 1)
    fig.add_trace(go.Scatter(x=x, y=g.Q_in, name="Nhiệt cấp HTG", line=dict(color="#ff6b6b", width=1.2)), 2, 1)
    fig.add_trace(go.Scatter(x=x, y=g.u, name="Van hơi (%)", line=dict(color="#ff6b6b", width=1, dash="dot")), 2, 1, secondary_y=True)
    for col, ten, mau in [("P_htg", "HTG", "#ff922b"), ("Pc", "Bình ngưng / LTG", "#20c997"), ("Pe", "Bình bay hơi", "#339af0")]:
        fig.add_trace(go.Scatter(x=x, y=g[col], name=f"P {ten}", line=dict(color=mau, width=1.3)), 3, 1)
    for col, ten, mau in [("Xw", "Dung dịch loãng", "#ffe066"), ("Xi", "Trung gian", "#fcc419"), ("Xs", "Dung dịch đặc", "#e8590c")]:
        fig.add_trace(go.Scatter(x=x, y=g[col], name=ten, line=dict(color=mau, width=1.3)), 4, 1)
    fig.add_trace(go.Scatter(x=x, y=g.du_tru_kt, name="Dự trữ kết tinh", line=dict(color="#e03131", width=1.3)), 5, 1)
    fig.add_hline(y=DU_TRU_KT_GH, line=dict(color="#e03131", dash="dash", width=1), row=5, col=1)
    fig.add_trace(go.Scatter(x=x, y=g.B * 100, name="Mức kết tinh (%)", line=dict(color="#868e96", width=1.2), fill="tozeroy"), 5, 1, secondary_y=True)
    fig.add_trace(go.Scatter(x=x, y=g.p_ncg, name="Khí không ngưng", line=dict(color="#b197fc", width=1.3)), 6, 1)
    fig.add_trace(go.Scatter(x=x, y=g.P_binh, name="Bình chứa khí xả", line=dict(color="#7048e8", width=1.1, dash="dot")), 6, 1, secondary_y=True)
    fig.update_yaxes(type="log", row=3, col=1)
    fig.update_xaxes(title_text="Thời gian (giờ)", row=6, col=1, dtick=2 if ss.thoi_gian <= 24 else 4)
    fig.update_layout(height=1350, margin=dict(l=10, r=10, t=40, b=30), hovermode="x unified",
                      legend=dict(x=1.06, y=1, xanchor="left", font=dict(size=11)))
    st.plotly_chart(fig, width="stretch")
    buf = io.StringIO()
    g.drop(columns=["bd"]).to_csv(buf, index=False)
    st.download_button("⬇️ Tải số liệu mô phỏng (CSV)", buf.getvalue().encode("utf-8-sig"),
                       file_name="mo_phong_chiller_hap_thu.csv", mime="text/csv")

with tab2:
    st.markdown("##### Vận hành")
    tg_tt = g.groupby("tt").size() * kq["kc_ghi"] / 3600
    st.dataframe(pd.DataFrame([{"Trạng thái": TRANG_THAI[i], "Thời gian (giờ)": fmt(v, 2)} for i, v in tg_tt.items()]),
                 hide_index=True, width="stretch")
    st.markdown(f"- Số lần khởi động: **{tk['so_kd']}** · số lần chạy pha loãng: **{tk['so_pha_loang']}**\n"
                f"- Năng suất lạnh cấp: **{fmt(tk['Q_kwh'], 0)} kWh** ({fmt(tk['Q_kwh'] / 3.517, 0)} RTh) · "
                f"nhiệt hơi cấp {fmt(tk['Q_in_kwh'], 0)} kWh · **COP {fmt(tk['COP'], 2)}**\n"
                f"- Hơi tiêu thụ **{fmt(tk['hoi_kg'], 0)} kg** · suất tiêu hao {fmt(tk['hoi_kg'] / max(tk['Q_kwh'] / 3.517, 1), 2)} kg/RTh\n"
                f"- Điện bơm nước lạnh, bơm giải nhiệt, quạt tháp, bơm dung dịch, bơm môi chất: **{fmt(tk['dien_kwh'], 0)} kWh**")
    if len(chay):
        st.markdown("##### Thông số khi chiller CHẠY (min / trung bình / max)")
        rows = []
        for col, ten, dv, n in [("T_lanh_ra", "Nước lạnh ra", "°C", 1), ("Q_e", "Năng suất lạnh", "kW", 0), ("u", "Van hơi", "%", 0),
                                ("Te", "Nhiệt độ bay hơi", "°C", 1), ("Tc", "Nhiệt độ ngưng tụ", "°C", 1),
                                ("P_htg", "Áp suất HTG", "kPa", 1), ("T_g1", "Nhiệt độ dung dịch HTG", "°C", 1),
                                ("Xw", "Nồng độ dung dịch loãng", "%", 2), ("Xs", "Nồng độ dung dịch đặc", "%", 2),
                                ("du_tru_kt", "Dự trữ kết tinh", "K", 1), ("COP", "COP", "", 2), ("p_ncg", "Khí không ngưng", "kPa", 3)]:
            v = chay[col].dropna()
            if len(v):
                rows.append({"Thông số": ten, "Đơn vị": dv, "Min": fmt(v.min(), n), "TB": fmt(v.mean(), n), "Max": fmt(v.max(), n)})
        st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")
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
    st.dataframe(xem, hide_index=True, width="stretch", height=460)
    c1, c2 = st.columns(2)
    c1.download_button("⬇️ Nhật ký (CSV – mở bằng Excel)", df_sk.to_csv(index=False).encode("utf-8-sig"),
                       file_name="nhat_ky_chiller_hap_thu.csv", mime="text/csv", width="stretch")
    txt = ["NHẬT KÝ VẬN HÀNH – MÔ PHỎNG CHILLER HẤP THỤ LiBr – NƯỚC HAI CẤP", f"{TRUONG} – {DON_VI} – {TAC_GIA}", ""]
    txt += [f"{r['Thời điểm']}  [{r['Nhóm']}] {r['Nội dung']}" for _, r in df_sk.iterrows()]
    c2.download_button("⬇️ Nhật ký (TXT)", "\n".join(txt).encode("utf-8"), file_name="nhat_ky_chiller_hap_thu.txt",
                       mime="text/plain", width="stretch")

with tab4:
    hien_tai = None if kt else cd.su_co
    for key, s in SU_CO.items():
        if key == "binh_thuong":
            continue
        with st.expander(f"{'▶ ' if key == hien_tai else ''}{s.ten}  ·  _{s.nhom}_", expanded=key == hien_tai):
            st.markdown(f"**Cơ chế:** {s.co_che}")
            st.markdown("**Dấu hiệu nhận biết:**\n" + "\n".join(f"- {d}" for d in s.dau_hieu))
            st.markdown(f"**Kiểm tra – xử lý:** {s.kiem_tra}")

with tab5:
    st.markdown(f"""
**1. Trình tự khởi động – dừng (theo lịch {gio_bat:02d}:00 – {gio_tat:02d}:00)**
- KHỞI ĐỘNG: chạy bơm nước lạnh, bơm nước giải nhiệt, quạt tháp; xác nhận lưu lượng (3 phút) → chạy bơm dung dịch,
  bơm môi chất → mở van hơi **tăng tải mềm** từ 0 đến 100 % trong {T_TANG_TAI // 60} phút.
- DỪNG: đóng van hơi, **chạy pha loãng {T_PHA_LOANG // 60} phút** – bơm dung dịch và bơm môi chất vẫn chạy, van pha loãng
  mở cho nước môi chất về bình hấp thụ, dung dịch được trộn đều và loãng ra để không kết tinh khi máy nguội.

**2. Điều khiển công suất**
- Van hơi điều khiển PI theo **nhiệt độ nước lạnh ra** (đặt {fmt(cd.t_dat)} °C).
- Bơm dung dịch chạy biến tần: lưu lượng 40–100 % tỉ lệ theo nhiệt cấp HTG.
- CHỜ TẢI: nước lạnh ra thấp hơn đặt 1,5 K khi van hơi ở mức nhỏ → đóng van hơi, bơm vẫn chạy; mở lại khi nước lạnh hồi > đặt + 1 K.
- Quạt tháp giải nhiệt chạy biến tần giữ nước giải nhiệt vào {fmt(cd.gn_dat)} °C; dừng quạt khi nước giải nhiệt thấp hơn đặt 4 K.

**3. Giới hạn và bảo vệ**
- Áp suất HTG > {P_HTG_GH:.0f} kPa hoặc nhiệt độ dung dịch HTG > 165 °C → giới hạn van hơi; > {P_HTG_NGAT:.0f} kPa → ngắt, pha loãng.
- **Chống kết tinh**: dự trữ kết tinh (nhiệt độ dung dịch đặc ra LTHX – nhiệt độ kết tinh ứng với nồng độ) < {DU_TRU_KT_GH:.0f} K → giảm van hơi.
- Kết tinh: dung dịch đặc không qua được LTHX, tràn qua **ống J** về bình hấp thụ; bộ điều khiển chạy chế độ phá kết tinh
  (van hơi 35–50 %) cho đến khi dung dịch nóng làm tan tinh thể.
- Nước lạnh ra < 3 °C hoặc nhiệt độ bay hơi < 1 °C → ngắt chống đóng băng. Nước giải nhiệt vào > 38 °C → ngắt.

**4. Chân không và khí không ngưng**
- Máy làm việc ở áp suất chân không (bình bay hơi ≈ 0,8 kPa, bình ngưng ≈ 7 kPa). Không khí lọt vào và H₂ sinh ra do ăn mòn
  tích tụ trong bình hấp thụ, cản trở hấp thụ hơi môi chất.
- Hệ thống xả khí dùng bơm phun (dòng dung dịch) hút khí về bình chứa; bơm chân không rút bình chứa khi > {P_BINH_XA_DAY:.0f} kPa.
""")

with tab6:
    st.markdown(f"""
**Mô hình tính**
- Chu trình hai cấp nối tiếp giải tựa ổn định ở mỗi bước {DT:.0f} s với 6 ẩn số (nhiệt độ bay hơi, ngưng tụ,
  nhiệt độ bão hòa áp suất HTG, nồng độ dung dịch loãng, lượng hơi sinh ra ở HTG và LTG) từ cân bằng năng lượng – khối lượng
  của bình bay hơi, bình hấp thụ, HTG, LTG, bình ngưng và hai bộ trao đổi nhiệt dung dịch (ε-NTU).
- Tính chất nước: CoolProp. Dung dịch LiBr: quan hệ Dühring và entanpi theo ASHRAE Handbook – Fundamentals.
  Đường kết tinh: độ hòa tan cân bằng gần đúng.
- Động học: vòng nước lạnh ({fmt(C_LANH / 4.186 * 3.6, 0)} m³/h, 60 m³), vòng nước giải nhiệt + tháp, quán tính nhiệt HTG (5 phút),
  khí không ngưng, kết tinh – phá kết tinh.

**Thông số thiết kế:** {Q_DM / 3.517:.0f} RT; nước lạnh {T_LANH_VAO:.0f} → {T_LANH_RA:.0f} °C; nước giải nhiệt {T_GN_VAO:.0f} °C,
{fmt(M_GN * 3.6, 0)} m³/h; hơi {P_HOI_DM:.0f} bar ({fmt(t_hoi(P_HOI_DM), 0)} °C); dung dịch loãng {fmt(TB.m_dd, 2)} kg/s;
nhiệt cấp HTG định mức {fmt(TB.Q_htg, 0)} kW → COP ≈ {fmt(Q_DM / TB.Q_htg, 2)}.

**Giới hạn:** bỏ qua tổn thất áp, động học mức dung dịch và nước môi chất trong từng bình, bình gia nhiệt nước ngưng; các ngưỡng
điều khiển, bảo vệ là giá trị điển hình cho đào tạo. Kết quả đúng xu hướng, gần đúng về trị số; cần đối chiếu tài liệu của hãng khi áp dụng thực tế.
""")
