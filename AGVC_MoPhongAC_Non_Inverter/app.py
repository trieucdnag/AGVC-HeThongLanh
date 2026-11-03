"""
AGVC_MoPhongAC_Non_Inverter – MÔ PHỎNG HOẠT ĐỘNG MÁY ĐIỀU HÒA KHÔNG KHÍ NON-INVERTER (TIẾT LƯU ỐNG MAO) KÈM REMOTE
Tác giả: ThS. Lê Vĩnh Triều - Bộ môn Điện lạnh, Khoa Điện, Trường Cao đẳng nghề An Giang

Chạy:  streamlit run app.py
"""
import random
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from core.mo_hinh import (MayMono, TinhTrang, KICH_BAN, MAC_DINH_SU_CO, GIOI_HAN, TEN_THONG_SO, MOI_CHAT,
                          QUAT_LANH, TEN_QUAT, LUOI_TP, LUOI_TN, LUOI_Q, TE_DM, TC_DM, SH_DM, SC_DM,
                          T_PHONG_DM, T_NGOAI_DM, diem_trang_thai)
from core.tinh_chat import vom_bao_hoa, P_ATM
from core import giao_dien as gd

TRUONG = "Trường Cao đẳng nghề An Giang"
DON_VI = "Khoa Điện – Bộ môn Điện lạnh"
TAC_GIA = "ThS. Lê Vĩnh Triều"
CHUC_VU = "Trưởng bộ môn Điện lạnh"
PHIEN_BAN = "1.0"
LOGO = Path(__file__).resolve().parent / "logo_truong.png"

st.set_page_config(page_title="AGVC – Mô phỏng AC Non-Inverter", layout="wide",
                   page_icon=str(LOGO) if LOGO.exists() else "❄️")
st.markdown("""<style>
  .block-container{padding-top:1.4rem;padding-bottom:1rem;}
  div[data-testid="stMetricValue"]{font-size:1.3rem;}
  div[data-testid="stMetricLabel"] p{font-size:.85rem;}
</style>""", unsafe_allow_html=True)

MONO = st.components.v2.component("agvc_mono", html="<div></div>", css=gd.CSS, js=gd.JS)


# --------------------------------------------------------------------------
@st.cache_resource(show_spinner=False)
def lay_may(moi_chat: str, cong_suat: int) -> MayMono:
    return MayMono(moi_chat, cong_suat)


@st.cache_data(max_entries=60, show_spinner="Đang lập bảng trạng thái xác lập của máy…")
def lay_luoi(moi_chat: str, cong_suat: int, tt: TinhTrang) -> dict:
    return lay_may(moi_chat, cong_suat).luoi(tt)


@st.cache_data(max_entries=400, show_spinner=False)
def giai(moi_chat: str, cong_suat: int, tp: float, tn: float, q: str, tt: TinhTrang) -> dict:
    r = lay_may(moi_chat, cong_suat).giai(tp, tn, QUAT_LANH[q], tt)
    return {k: (float(v) if isinstance(v, (float, np.floating)) else v) for k, v in r.items()}


@st.cache_data(show_spinner=False)
def logo_base64() -> str:
    import base64
    return base64.b64encode(LOGO.read_bytes()).decode() if LOGO.exists() else ""


def fmt(v, n=1):
    return f"{v:,.{n}f}".replace(",", "X").replace(".", ",").replace("X", ".")


# --------------------------------------------------------------------------
MAC_DINH = dict(
    kich_ban="Vận hành bình thường", che_do_kt=False, dap_an=None, su_co_an={}, ket_qua_kt=None, reset=0,
    dien_tich=16, so_nguoi=2, cach_nhiet="Trung bình", nang=False, tn_max=35.0, bien_thien=False,
    t_dau=31.0, rh_dau=70, gio_dau=13, vi_sai=2.0, pt_tp=27.0, pt_tn=35.0, pt_q="cao", chup=None,
    **{k: v for k, v in MAC_DINH_SU_CO.items()},
)
for k, v in MAC_DINH.items():
    st.session_state.setdefault(k, v)
ss = st.session_state


def ap_dung_kich_ban():
    for k, v in {**MAC_DINH_SU_CO, **KICH_BAN[ss.kich_ban]}.items():
        ss[k] = float(v)


def tao_su_co_ngau_nhien():
    ten = random.choice([k for k in KICH_BAN if k != "Vận hành bình thường"] + ["Vận hành bình thường"])
    an = {}
    for k, v in KICH_BAN[ten].items():
        goc = MAC_DINH_SU_CO[k]
        lo, hi = GIOI_HAN[k]
        an[k] = float(np.clip(goc + (v - goc) * random.uniform(0.85, 1.15), lo, hi))
    ss.update(che_do_kt=True, dap_an=ten, su_co_an=an, ket_qua_kt=None, reset=ss.reset + 1)


def thoat_kiem_tra():
    ss.update(che_do_kt=False, dap_an=None, su_co_an={}, ket_qua_kt=None, reset=ss.reset + 1)
    ss.kich_ban = "Vận hành bình thường"
    ap_dung_kich_ban()


def xu_ly_chup():
    v = (ss.get("mono") or {}).get("chup") or {}
    if not v:
        return
    ss.pt_tp = float(np.clip(round(v.get("tp", 27) * 2) / 2, 14, 36))
    ss.pt_tn = float(np.clip(round(v.get("tn", 35) * 2) / 2, 18, 46))
    ss.pt_q = v.get("q", "cao") if v.get("q") in QUAT_LANH else "cao"
    ss.chup = v


# --------------------------------------------------------------------------
# Thanh bên
# --------------------------------------------------------------------------
sb = st.sidebar
with sb:
    _logo = logo_base64()
    _img = f"<img src='data:image/png;base64,{_logo}' style='width:46px;height:46px;flex:0 0 46px'>" if _logo else ""
    st.markdown(
        f"<div style='display:flex;align-items:center;gap:10px;line-height:1.3'>{_img}"
        f"<div style='font-size:.86em'><b>{TRUONG}</b><br>{DON_VI}</div></div>"
        f"<div style='text-align:center;line-height:1.45;margin-top:10px'>"
        f"<span style='font-size:1.05em'><b>Mô phỏng máy điều hòa Non-Inverter – ống mao</b></span><br>"
        f"Tác giả: <b>{TAC_GIA}</b><br><span style='font-size:.9em'>{CHUC_VU}</span></div>", unsafe_allow_html=True)
    st.markdown(f"<div style='text-align:center;font-size:0.78em;opacity:0.7'>Phiên bản {PHIEN_BAN} · "
                f"© 2026 {TAC_GIA} – {TRUONG}.<br>Bảo lưu mọi quyền.</div>", unsafe_allow_html=True)
    st.divider()

sb.markdown("### ⚙️ Cấu hình máy")
moi_chat = sb.selectbox("Môi chất lạnh", MOI_CHAT, index=0)
cong_suat = sb.selectbox("Năng suất lạnh định mức", [9000, 12000, 18000, 24000], index=1,
                         format_func=lambda v: f"{v:,} BTU/h ({v * 0.000293071:.1f} kW)".replace(",", "."))
don_vi = sb.selectbox("Đơn vị áp suất hiển thị", ["bar", "psi", "kgf", "MPa"],
                      format_func={"bar": "bar (dư)", "psi": "psi (dư)", "kgf": "kgf/cm² (dư)", "MPa": "MPa (tuyệt đối)"}.get)
nen = sb.radio("Nền sơ đồ mô phỏng", ["trang", "den"], horizontal=True, key="nen_so_do",
               format_func=lambda v: "⬛ Đen" if v == "den" else "⬜ Trắng")

sb.markdown("### 🏠 Phòng và thời tiết")
sb.slider("Diện tích phòng (m²)", 8, 40, key="dien_tich", help="Trần cao 3 m. Máy 12.000 BTU/h phù hợp phòng 15–20 m².")
sb.slider("Số người trong phòng", 0, 8, key="so_nguoi")
sb.selectbox("Mức cách nhiệt phòng", list(gd.CACH_NHIET), key="cach_nhiet")
sb.toggle("Phòng hướng Tây (nắng chiều)", key="nang")
sb.slider("Nhiệt độ ngoài trời cao nhất (°C)", 25.0, 45.0, step=0.5, key="tn_max", format="%.1f")
sb.toggle("Nhiệt độ ngoài trời thay đổi theo giờ trong ngày", key="bien_thien",
          help="Cao nhất lúc 15 giờ, thấp hơn 8 K lúc 3 giờ sáng. Tắt: giữ không đổi.")
sb.slider("Vi sai thermostat (K)", 1.0, 3.0, step=0.5, key="vi_sai", format="%.1f",
          help="Máy nén ngắt khi phòng ≤ t đặt − vi sai/2, chạy lại khi phòng ≥ t đặt + vi sai/2 (sau trễ 3 phút).")
with sb.expander("Trạng thái ban đầu (áp dụng khi ↺ Khởi động lại)"):
    st.slider("Nhiệt độ phòng ban đầu (°C)", 24.0, 36.0, step=0.5, key="t_dau", format="%.1f")
    st.slider("Độ ẩm phòng ban đầu (%)", 40, 90, key="rh_dau")
    st.slider("Giờ bắt đầu mô phỏng", 0, 23, key="gio_dau")

kt = ss.che_do_kt
if not kt:
    sb.markdown("### 🛠️ Kịch bản sự cố")
    sb.selectbox("Chọn kịch bản", list(KICH_BAN), key="kich_ban", on_change=ap_dung_kich_ban)
    with sb.expander("Tình trạng thiết bị (điều chỉnh mức độ)"):
        for k, (lo, hi) in GIOI_HAN.items():
            st.slider(TEN_THONG_SO[k], float(lo), float(hi), step=1.0, key=k, format="%.0f")
    sb.markdown("### 🎓 Chế độ kiểm tra")
    sb.button("Tạo sự cố ngẫu nhiên (ẩn nguyên nhân)", on_click=tao_su_co_ngau_nhien, width="stretch")
else:
    sb.markdown("### 🎓 Chế độ kiểm tra đang bật")
    sb.info("Nguyên nhân sự cố đã được ẩn, mô phỏng khởi động lại. Bật máy bằng remote, quan sát đồng hồ áp thấp, "
            "ampe kìm, quạt, máy nén, nhiệt độ gió cấp… rồi chẩn đoán ở khung bên dưới.")
    sb.button("Thoát chế độ kiểm tra", on_click=thoat_kiem_tra, width="stretch")

# --------------------------------------------------------------------------
# Tính toán
# --------------------------------------------------------------------------
gia_tri = {**MAC_DINH_SU_CO, **ss.su_co_an} if kt else {k: float(ss[k]) for k in MAC_DINH_SU_CO}
tt = TinhTrang(**gia_tri)
tt_chuan = TinhTrang()
may = lay_may(moi_chat, cong_suat)
luoi = lay_luoi(moi_chat, cong_suat, tt)
phong = gd.thong_so_phong(ss.dien_tich, ss.so_nguoi, ss.cach_nhiet, ss.nang, ss.tn_max, ss.bien_thien,
                          ss.t_dau, ss.rh_dau, ss.gio_dau)

# --------------------------------------------------------------------------
st.markdown("## ❄️ Mô phỏng hoạt động máy điều hòa không khí Non-Inverter – tiết lưu bằng ống mao")
st.caption("Bấm **ON/OFF** trên remote để bật máy. Máy nén tốc độ cố định chạy – dừng theo thermostat (có trễ bảo vệ 3 phút); "
           "quạt dàn nóng 1 tốc độ chạy cùng máy nén; quạt dàn lạnh 3 tốc độ (L – M – H, Auto, Turbo). "
           "Đổi tình trạng thiết bị ở thanh bên khi máy đang chạy để quan sát phản ứng của hệ thống.")
MONO(key="mono", data=gd.du_lieu(may, luoi, phong, gia_tri, ss.vi_sai, kt, nen, don_vi, ss.reset),
     on_chup_change=xu_ly_chup)

if kt:
    with st.container(border=True):
        st.markdown("#### 🎓 Chẩn đoán của sinh viên")
        c1, c2 = st.columns([3, 1])
        chon = c1.selectbox("Theo em, máy đang gặp tình trạng nào?", list(KICH_BAN), index=None, placeholder="Chọn chẩn đoán…")
        if c2.button("Kiểm tra đáp án", width="stretch", disabled=chon is None):
            ss.ket_qua_kt = chon
        if ss.ket_qua_kt:
            if ss.ket_qua_kt == ss.dap_an:
                st.success(f"Chính xác: **{ss.dap_an}**.")
            else:
                st.error(f"Chưa đúng. Em chọn: {ss.ket_qua_kt}. Đáp án: **{ss.dap_an}**.")
            st.caption("Đối chiếu bảng «Dấu hiệu nhận biết sự cố» để rút kinh nghiệm.")


# --------------------------------------------------------------------------
# Các thẻ
# --------------------------------------------------------------------------
def doi_ap(P):
    if don_vi == "psi":
        return (P - P_ATM) / 6894.757
    if don_vi == "kgf":
        return (P - P_ATM) / 98066.5
    if don_vi == "MPa":
        return P / 1e6
    return (P - P_ATM) / 1e5


DV = {"bar": "bar", "psi": "psi", "kgf": "kgf/cm²", "MPa": "MPa"}[don_vi]
SO_LE = 0 if don_vi == "psi" else (3 if don_vi == "MPa" else 2)
fl = may.mc.fl

tab1, tab2, tab3, tab4, tab5 = st.tabs(["📈 Phân tích trạng thái xác lập (lgP-h)", "🧪 Đặc tính ống mao theo tải",
                                        "🔍 Dấu hiệu nhận biết sự cố", "🎛️ Remote và bo mạch điều khiển", "ℹ️ Về mô hình"])

with tab1:
    if ss.chup:
        st.info(f"Đã nhận trạng thái lúc **{ss.chup.get('gio', '')}** từ mô phỏng: gió hồi {fmt(ss.chup['tp'])} °C, "
                f"ngoài trời {fmt(ss.chup['tn'])} °C, quạt dàn lạnh {TEN_QUAT.get(ss.pt_q, '')}"
                + ("" if ss.chup.get("chay") else " (lúc đó máy nén không chạy – bảng dưới tính giả định máy nén đang chạy)") + ".")
    c = st.columns(3)
    c[0].slider("Nhiệt độ gió hồi – trong phòng (°C)", 14.0, 36.0, step=0.5, key="pt_tp", format="%.1f")
    c[1].slider("Nhiệt độ ngoài trời (°C)", 18.0, 46.0, step=0.5, key="pt_tn", format="%.1f")
    c[2].selectbox("Tốc độ quạt dàn lạnh", LUOI_Q, key="pt_q", format_func=TEN_QUAT.get)
    kq = giai(moi_chat, cong_suat, ss.pt_tp, ss.pt_tn, ss.pt_q, tt)
    k0 = giai(moi_chat, cong_suat, ss.pt_tp, ss.pt_tn, ss.pt_q, tt_chuan)
    Pe, Pc = may.mc.p_sat(kq["Te"]), may.mc.p_sat(kq["Tc"])
    Pe0, Pc0 = may.mc.p_sat(k0["Te"]), may.mc.p_sat(k0["Tc"])

    def met(cot, nhan, v, v0, dv, n=1):
        d = v - v0
        cot.metric(nhan, f"{fmt(v, n)} {dv}".strip(), f"{'+' if d >= 0 else ''}{fmt(d, n)} {dv}".strip(), delta_color="off")

    h1 = st.columns(6)
    met(h1[0], "Áp suất hút Po", doi_ap(Pe), doi_ap(Pe0), DV, SO_LE)
    met(h1[1], "Áp suất đẩy Pk", doi_ap(Pc), doi_ap(Pc0), DV, SO_LE)
    met(h1[2], "Độ quá nhiệt SH", kq["SH"], k0["SH"], "K")
    met(h1[3], "Độ quá lạnh SC", kq["SC"], k0["SC"], "K")
    met(h1[4], "Nhiệt độ đầu đẩy", kq["T2"], k0["T2"], "°C")
    met(h1[5], "Dòng điện máy nén", kq["I"], k0["I"], "A")
    h2 = st.columns(6)
    met(h2[0], "Nhiệt độ bay hơi to", kq["Te"], k0["Te"], "°C")
    met(h2[1], "Nhiệt độ ngưng tụ tk", kq["Tc"], k0["Tc"], "°C")
    met(h2[2], "Năng suất lạnh Qo", kq["Qo"], k0["Qo"], "kW", 2)
    met(h2[3], "Công suất điện máy nén", kq["W"], k0["W"], "kW", 2)
    met(h2[4], "Hệ số lạnh COP", kq["COP"], k0["COP"], "", 2)
    met(h2[5], "Nhiệt độ gió cấp", kq["t_cap"], k0["t_cap"], "°C")
    st.caption("Số nhỏ: chênh lệch so với máy chuẩn (cùng điều kiện, thiết bị không sự cố). Bảng tính giả định máy nén đang chạy "
               "ổn định ở điều kiện đã chọn.")
    if kq["vuot"]:
        st.warning("Điều kiện vượt miền tính của mô hình (áp suất ngưng tụ quá cao) – giá trị là giới hạn, chỉ xem xu hướng. "
                   "Thực tế OLP sẽ ngắt máy nén.")

    # đồ thị lgP-h
    vh, vp = vom_bao_hoa(fl)
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=vh, y=vp, mode="lines", line=dict(color="#495057", width=1.6), name="Đường bão hòa", hoverinfo="skip"))

    def chu_trinh(k, ten, mau, w, dash=None):
        Pe_, Pc_ = may.mc.p_sat(k["Te"]) / 1e5, may.mc.p_sat(k["Tc"]) / 1e5
        h = [k["h1"], k["h2"], k["h3"], k["h4"], k["h1"]]
        p = [Pe_, Pc_, Pc_, Pe_, Pe_]
        fig.add_trace(go.Scatter(x=h, y=p, mode="lines+markers" if not dash else "lines", name=ten,
                                 line=dict(color=mau, width=w, dash=dash), marker=dict(size=9),
                                 hovertemplate="h = %{x:.1f} kJ/kg<br>P = %{y:.2f} bar<extra></extra>"))
        return h, p

    chu_trinh(k0, "Chu trình máy chuẩn", "#adb5bd", 2, "dash")
    h, p = chu_trinh(kq, "Chu trình hiện tại", "#c92a2a", 3)
    for i, (n, vt) in enumerate(zip("1234", ["bottom right", "top right", "top left", "bottom left"])):
        fig.add_annotation(x=h[i], y=np.log10(p[i]), text=f"<b>{n}</b>", showarrow=False,
                           xshift=14 if "right" in vt else -14, yshift=-12 if "bottom" in vt else 12)
    fig.update_yaxes(type="log", title="Áp suất tuyệt đối P (bar) – thang log", gridcolor="#e9ecef")
    fig.update_xaxes(title="Entanpi h (kJ/kg)", range=[min(vh) + 40, max(vh) + 110], gridcolor="#e9ecef")
    fig.update_layout(height=520, template="plotly_white", margin=dict(l=10, r=10, t=40, b=10),
                      title=f"Đồ thị lgP-h – {moi_chat} – 1: hút · 2: đẩy · 3: vào ống mao · 4: ra ống mao",
                      legend=dict(orientation="h", y=-0.15))
    st.plotly_chart(fig, width="stretch")
    dtt = diem_trang_thai(fl, kq["Te"], kq["Tc"], {"1": kq["h1"], "2": kq["h2"], "3": kq["h3"], "4": kq["h4"]})
    ten_diem = {"1": "1 – Đầu hút máy nén", "2": "2 – Đầu đẩy máy nén", "3": "3 – Vào ống mao (sau phin lọc)",
                "4": "4 – Ra ống mao (vào dàn lạnh)"}
    st.dataframe(pd.DataFrame([{"Điểm": ten_diem[k], "t (°C)": round(v["T"], 1), "P tuyệt đối (MPa)": round(v["P"] / 1e6, 3),
                                f"P ({DV})": round(doi_ap(v["P"]), SO_LE), "h (kJ/kg)": round(v["h"], 1),
                                "s (kJ/kg.K)": round(v["s"], 4), "Độ khô x": "—" if v["x"] is None else fmt(v["x"], 3)}
                               for k, v in dtt.items()]), hide_index=True, width="stretch")
    c = st.columns(4)
    c[0].metric("q₀ = h₁ – h₄", f"{fmt(kq['h1'] - kq['h4'])} kJ/kg")
    c[1].metric("l = h₂ – h₁", f"{fmt(kq['h2'] - kq['h1'])} kJ/kg")
    c[2].metric("qk = h₂ – h₃", f"{fmt(kq['h2'] - kq['h3'])} kJ/kg")
    c[3].metric("Tỉ số nén Pk/Po", fmt(Pc / Pe, 2))

with tab2:
    st.markdown("Ống mao có **tiết diện cố định** – không tự điều chỉnh lưu lượng như van tiết lưu nhiệt (TXV) hay van điện tử (EEV). "
                "Lưu lượng qua ống mao gần như chỉ phụ thuộc áp suất ngưng tụ và độ quá lạnh môi chất vào ống, còn lưu lượng máy nén "
                "phụ thuộc áp suất hút. Vì vậy khi **tải nhiệt thay đổi**, độ quá nhiệt thay đổi theo:")
    c = st.columns(2)
    tn_xem = c[0].select_slider("Nhiệt độ ngoài trời (°C)", LUOI_TN, value=35.0 if 35.0 in LUOI_TN else LUOI_TN[len(LUOI_TN) // 2])
    so_sanh = c[1].toggle("So sánh với máy chuẩn (nét đứt)", value=kt is False and tt != tt_chuan)
    j = LUOI_TN.index(tn_xem)
    NP, NN = len(LUOI_TP), len(LUOI_TN)
    luoi0 = lay_luoi(moi_chat, cong_suat, tt_chuan) if so_sanh else None
    MAU_Q = {"thap": "#74c0fc", "vua": "#4c8dff", "cao": "#1c3d8f", "turbo": "#7048e8"}
    cot = st.columns(2)
    for o, (truong, ten, dv) in zip([cot[0], cot[1], cot[0], cot[1]],
                                    [("SH", "Độ quá nhiệt SH", "K"), ("Te", "Nhiệt độ bay hơi to", "°C"),
                                     ("Qo", "Năng suất lạnh Qo", "kW"), ("I", "Dòng điện máy nén", "A")]):
        f = go.Figure()
        for qi, q in enumerate(LUOI_Q):
            s0 = (qi * NN + j) * NP
            f.add_trace(go.Scatter(x=LUOI_TP, y=luoi[truong][s0:s0 + NP], name=TEN_QUAT[q], line=dict(color=MAU_Q[q], width=2.4)))
            if luoi0:
                f.add_trace(go.Scatter(x=LUOI_TP, y=luoi0[truong][s0:s0 + NP], name=TEN_QUAT[q] + " – chuẩn", showlegend=False,
                                       line=dict(color=MAU_Q[q], width=1.4, dash="dot")))
        if truong == "SH":
            f.add_hrect(y0=-3, y1=2, fillcolor="#ffa94d", opacity=0.12, line_width=0, annotation_text="nguy cơ về lỏng",
                        annotation_position="bottom right")
        f.update_layout(height=300, template="plotly_white", margin=dict(l=10, r=10, t=36, b=10), title=f"{ten} ({dv})",
                        xaxis_title="Nhiệt độ gió hồi – trong phòng (°C)", legend=dict(orientation="h", y=-0.3))
        o.plotly_chart(f, width="stretch")
    st.markdown("""
- **Phòng nóng, tải lớn** (mới bật máy, phòng nhiều người): áp suất hút tăng, máy nén hút nhiều hơn lượng ống mao cấp → dàn lạnh
  **thiếu môi chất**, độ quá nhiệt lớn, đầu đẩy nóng.
- **Phòng mát, quạt thấp, tải nhỏ** (ban đêm, chế độ Sleep, hút ẩm): áp suất hút giảm, ống mao cấp dư → **độ quá nhiệt về 0, có thể
  hút lỏng** về máy nén (bình tách lỏng bảo vệ máy nén). Nhiệt độ bay hơi thấp có thể làm dàn lạnh đóng tuyết → bo mạch
  **chống đóng băng** ngắt máy nén.
- Nhà sản xuất chọn đường kính, chiều dài ống mao cho **một điểm thiết kế** (phòng 27 °C, ngoài trời 35 °C, quạt cao) và nạp gas
  **theo khối lượng ghi trên nhãn máy** – hệ thống ống mao không có bình chứa nên rất nhạy với lượng gas nạp.
- Máy Non-Inverter (mono) không điều chỉnh năng suất: chỉ **chạy hết công suất hoặc dừng** – nhiệt độ phòng dao động quanh nhiệt độ đặt
  theo vi sai thermostat.""")

with tab3:
    st.markdown("**Dấu hiệu nhận biết sự cố – máy Non-Inverter ống mao** (so với máy chuẩn cùng điều kiện; đo áp thấp tại cửa nạp van 3 ngả, "
                "dòng điện bằng ampe kìm trên dây nguồn dàn nóng)")
    st.dataframe(pd.DataFrame([
        ["Thiếu gas (rò rỉ)", "↓↓", "↓", "↑↑", "≈ 0", "↓", "Gió cấp không đủ lạnh; ống nhỏ có thể đọng tuyết; máy chạy liên tục"],
        ["Dư gas (nạp quá)", "↑", "↑↑", "↓ (≈ 0, ẩm)", "↑↑", "↑", "Ống hút về máy nén lạnh, đọng sương/tuyết; nguy cơ hút lỏng"],
        ["Dàn nóng bám bẩn", "↑", "↑↑", "↓", "↓", "↑", "Gió ra dàn nóng không nóng nhiều dù tk cao; đầu đẩy nóng"],
        ["Tụ quạt dàn nóng hỏng", "↑", "↑↑↑", "↓", "≈ 0", "↑↑", "Quạt có điện nhưng không quay; OLP ngắt máy nén sau vài phút, quạt DN vẫn có điện"],
        ["Tụ quạt dàn nóng yếu", "↑", "↑↑", "↓", "↓", "↑", "Quạt dàn nóng quay chậm, gió yếu"],
        ["Tắc ống mao / phin lọc", "↓↓↓", "≈/↓", "↑↑↑", "↑↑", "↓", "Phin lọc/đầu ống mao đọng sương lạnh; đầu đẩy rất nóng; dàn đóng tuyết – chống đóng băng"],
        ["Ống mao quá ngắn", "↑", "≈", "↓↓ (≈ 0)", "↓", "≈/↑", "Hút lỏng; gió cấp không lạnh sâu; ống hút lạnh buốt"],
        ["Dàn lạnh bẩn / lọc gió tắc", "↓↓", "↓", "↓ (≈ 0)", "↓", "↓", "Gió cấp yếu, lạnh sâu; dàn lạnh dễ đóng tuyết"],
        ["Tụ quạt dàn lạnh yếu", "↓", "↓", "↓ (≈ 0)", "↓", "↓", "Quạt dàn lạnh quay chậm ở mọi tốc độ; gió yếu"],
        ["Máy nén yếu (hở van, mòn)", "↑↑", "↓", "↓ (≈ 0)", "≈ 0", "↓", "Chênh áp Pk – Po nhỏ; máy chạy liên tục mà phòng không lạnh"],
        ["Tụ máy nén hỏng", "= áp cân bằng", "= áp cân bằng", "–", "–", "↑↑↑ (dòng khóa rôto)", "Máy nén kêu ù không quay; OLP ngắt sau vài giây, đóng lại vài phút sau – lặp lại"],
    ], columns=["Tình trạng", "Áp hút", "Áp đẩy", "Độ quá nhiệt", "Độ quá lạnh", "Dòng điện", "Dấu hiệu khác"]),
        hide_index=True, width="stretch")
    st.markdown("""
**Phân biệt nhanh**
- *Áp hút thấp, độ quá nhiệt cao*: thiếu gas (dòng thấp, độ quá lạnh ≈ 0) hay tắc ống mao/phin (độ quá lạnh cao, áp đẩy không giảm,
  phin lọc lạnh). Tắc ống mao thường kèm dàn đóng tuyết và bo mạch chống đóng băng ngắt máy nén.
- *Áp hút cao*: dư gas (áp đẩy cao, dòng cao), máy nén yếu (áp đẩy thấp, dòng thấp), ống mao quá ngắn (độ quá nhiệt ≈ 0), dàn nóng giải
  nhiệt kém (áp đẩy rất cao).
- *Máy nén dừng mà quạt dàn nóng vẫn chạy, bo mạch vẫn báo đang làm lạnh*: OLP đã ngắt (máy nén quá nóng hoặc quá dòng) – máy mono
  không có tín hiệu OLP về bo mạch dàn lạnh. Kiểm tra quạt dàn nóng, tụ máy nén, độ sạch dàn nóng, điện áp nguồn.
- *Máy nén không chạy sau khi tắt rồi bật lại ngay*: bình thường – bo mạch đang **trễ bảo vệ 3 phút** để áp suất hai phía cân bằng
  qua ống mao (động cơ PSC mômen khởi động nhỏ không khởi động được khi chênh áp lớn).""")

with tab4:
    st.markdown("**Remote hồng ngoại** – mỗi lần nhấn phím, remote phát lại toàn bộ trạng thái (chế độ, nhiệt độ, quạt, đảo gió…); "
                "dàn lạnh nhận được thì kêu bíp và làm theo.")
    st.dataframe(pd.DataFrame([
        ["ON/OFF", "Bật/tắt máy. Tắt: ngắt máy nén, quạt hai dàn, đóng cánh đảo gió; hủy hẹn giờ tắt, Sleep, Turbo."],
        ["MODE", "AUTO → COOL (làm lạnh) → DRY (hút ẩm) → FAN (quạt) → AUTO. AUTO (máy 1 chiều): phòng ≥ 20 °C chạy làm lạnh, "
                 "dưới 20 °C chỉ chạy quạt."],
        ["TEMP ▲▼", "Nhiệt độ đặt 16 – 30 °C (không dùng ở chế độ FAN)."],
        ["FAN", "Auto → Thấp (L) → Vừa (M) → Cao (H). Auto: Δt = phòng − đặt > 2 K: Cao; > 1 K: Vừa; còn lại: Thấp."],
        ["SWING", "Bật/tắt đảo gió (động cơ bước cánh đảo gió)."],
        ["SLEEP", "Nhiệt độ đặt hiệu lực tăng 1 K sau 1 giờ, 2 K sau 2 giờ; quạt dàn lạnh chạy thấp – tiết kiệm điện, tránh lạnh về đêm."],
        ["TURBO", "Chỉ ở COOL: quạt tốc độ Turbo, nhiệt độ đặt hiệu lực 16 °C trong 20 phút để làm lạnh nhanh."],
        ["LIGHT", "Bật/tắt màn hình hiển thị trên dàn lạnh."],
        ["TIMER ON / OFF", "Mỗi lần nhấn +0,5 giờ (trên 10 giờ: +1 giờ), quá 12 giờ thì hủy. TIMER ON dùng khi máy đang tắt, TIMER OFF khi đang chạy."],
    ], columns=["Phím", "Chức năng"]), hide_index=True, width="stretch")
    st.markdown(f"""
**Bo mạch dàn lạnh (máy Non-Inverter)** đọc 2 cảm biến: **TH phòng** (ở cửa gió hồi) và **TH dàn** (gắn giữa dàn lạnh), điều khiển 3 ngõ ra:
rơ-le máy nén + quạt dàn nóng (cùng một dây cấp ra cầu đấu dàn nóng), rơ-le quạt dàn lạnh 3 tốc độ (đầu dây L – M – H), động cơ bước cánh đảo gió.

1. **Thermostat COOL:** máy nén chạy khi phòng ≥ t đặt + {fmt(ss.vi_sai / 2)} K, ngắt khi phòng ≤ t đặt − {fmt(ss.vi_sai / 2)} K (vi sai {fmt(ss.vi_sai)} K).
   Quạt dàn lạnh vẫn chạy khi máy nén nghỉ (thermo-OFF).
2. **Trễ bảo vệ 3 phút:** sau khi rơ-le máy nén mở, phải chờ đủ 3 phút mới đóng lại – để áp suất hai phía cân bằng qua ống mao.
3. **DRY (hút ẩm):** quạt dàn lạnh thấp; máy nén chạy 8 phút – nghỉ 6 phút (phòng nóng hơn đặt 2 K: chạy liên tục; lạnh hơn đặt 2 K: nghỉ);
   khi máy nén nghỉ, quạt dàn lạnh dừng để nước ngưng trên dàn không bay hơi trở lại phòng.
4. **Chống đóng băng dàn lạnh:** TH dàn < −1 °C liên tục 2 phút → ngắt máy nén; TH dàn ≥ 7 °C → cho chạy lại (vẫn tuân thủ trễ 3 phút).
5. **Dàn nóng Non-Inverter không có bo mạch:** máy nén được bảo vệ bằng **OLP** (rơ-le nhiệt lưỡng kim gắn trên đầu máy nén): ngắt khi
   nóng quá 115 °C (quá dòng, áp suất ngưng tụ và nhiệt độ đầu đẩy quá cao, thiếu môi chất làm mát động cơ), tự đóng lại khi nguội dưới 70 °C. Bo mạch dàn lạnh
   không biết OLP đã ngắt nên quạt dàn nóng, quạt dàn lạnh vẫn chạy.
6. **Tụ điện:** động cơ máy nén, quạt dàn nóng là động cơ 1 pha PSC – tụ ngâm tạo lệch pha cho cuộn đề. Tụ hỏng: động cơ có điện nhưng
   không tự quay (kêu ù), dòng điện bằng dòng khóa rôto (≈ 5,5 lần định mức).""")

with tab5:
    st.markdown(f"""
**Cấu trúc:** máy nén rôto 1 pha tốc độ cố định (2880 v/ph, lưới 50 Hz) – dàn ngưng giải nhiệt gió, quạt hướng trục 1 tốc độ – phin lọc –
**ống mao** Ø{fmt(may.ong_mao[0])} mm × {may.ong_mao[1]} mm (tham khảo) – ống nhỏ dẫn môi chất hạ áp vào dàn lạnh – dàn bay hơi, quạt
lồng sóc 3 tốc độ – ống lớn dẫn hơi hút về van 3 ngả – bình tách lỏng – máy nén. Ống mao đặt ở dàn nóng nên **ống nhỏ nối hai dàn chứa
môi chất hạ áp, lạnh** (cần bọc cách nhiệt cả hai ống).

**Hai tầng mô hình:**
1. *Trạng thái xác lập* (Python): giải đồng thời 3 phương trình cân bằng – lưu lượng máy nén = lưu lượng ống mao; năng suất lạnh phía
   môi chất = nhiệt nhận từ không khí (ε-NTU); nhiệt thải phía môi chất = nhiệt thải ra không khí – tìm **to, tk, độ quá nhiệt**; phân
   bố gas nạp giữa hai dàn quyết định độ quá lạnh. Lập bảng {len(LUOI_TP)} × {len(LUOI_TN)} × {len(LUOI_Q)} điểm theo nhiệt độ gió hồi,
   ngoài trời và tốc độ quạt dàn lạnh.
2. *Theo thời gian* (trình duyệt): remote, bo mạch, OLP, quá độ áp suất khi khởi động (≈ 1–2 phút) và cân bằng áp suất qua ống mao khi
   dừng (≈ 2–3 phút), phòng 2 nút nhiệt (không khí, kết cấu) + ẩm; dàn lạnh tách nhiệt hiện – ẩn theo điểm sương thiết bị.

**Hiệu chỉnh tại điểm định mức:** to = {fmt(TE_DM)} °C, tk = {fmt(TC_DM)} °C, SH = {fmt(SH_DM)} K, SC = {fmt(SC_DM)} K, gió hồi
{fmt(T_PHONG_DM)} °C, ngoài trời {fmt(T_NGOAI_DM)} °C, quạt cao. Với {moi_chat} {fmt(cong_suat, 0)} BTU/h: thể tích quét
**{fmt(may.Vd * 1e6)} cm³/vòng**, dòng điện định mức **{fmt(may.I_dm)} A**, công suất điện **{fmt(may.W_dm, 2)} kW**, lưu lượng gió dàn lạnh
(cao) **{fmt(may.V_lanh * 3600, 0)} m³/h**.

**Ống mao:** dòng chảy tới hạn – lưu lượng m = K·√(ρ·Pk)·(1 + 0,02·SC)·(1 − 0,3·Po/Pk), giảm mạnh khi môi chất vào ống có bọt hơi;
K tỉ lệ nghịch √(chiều dài) và giảm theo mức nghẹt.

**Giả thiết đơn giản hóa:** bỏ qua tổn thất áp trên đường ống; quá độ dùng khâu quán tính bậc nhất; bỏ qua đóng tuyết làm giảm gió;
OLP mô phỏng bằng nhiệt độ đĩa lưỡng kim theo bình phương dòng điện và nhiệt độ đầu đẩy. Kết quả **đúng xu hướng, gần đúng về trị số**,
phục vụ giảng dạy và luyện chẩn đoán.""")
