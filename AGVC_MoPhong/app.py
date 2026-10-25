"""
AGVC – MÔ PHỎNG HOẠT ĐỘNG HỆ THỐNG LẠNH MỘT CẤP
Tác giả: ThS. Lê Vĩnh Triều - Bộ môn Điện lạnh, Khoa Điện, Trường Cao đẳng nghề An Giang

Chạy:  streamlit run app.py
"""
import random
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
import streamlit.components.v1 as components
import CoolProp.CoolProp as CP

from core.mo_hinh import (HeThongLanh, ThongSo, KICH_BAN, MAC_DINH_SU_CO, P_ATM, MOI_CHAT,
                          XUNG_MAX, XUNG_CHET, XUNG_DM, do_mo_eev)
from core.so_do import tao_html

# ---- Thông tin đơn vị, tác giả (thống nhất với bộ ứng dụng AGVC) ----
TRUONG = "Trường Cao đẳng nghề An Giang"
DON_VI = "Khoa Điện – Bộ môn Điện lạnh"
TAC_GIA = "ThS. Lê Vĩnh Triều"
CHUC_VU = "Trưởng bộ môn Điện lạnh"
PHIEN_BAN = "1.1"
LOGO = Path(__file__).resolve().parent / "logo_truong.png"

st.set_page_config(page_title="AGVC – Mô phỏng hệ thống lạnh", layout="wide",
                   page_icon=str(LOGO) if LOGO.exists() else "❄️")

st.markdown("""
<style>
  .block-container{padding-top:1.4rem;padding-bottom:1rem;}
  div[data-testid="stMetricValue"]{font-size:1.35rem;}
  div[data-testid="stMetricLabel"] p{font-size:.85rem;}
</style>""", unsafe_allow_html=True)


# --------------------------------------------------------------------------
# Bộ nhớ đệm
# --------------------------------------------------------------------------
@st.cache_resource(show_spinner=False)
def lay_he_thong(moi_chat: str, cong_suat: int) -> HeThongLanh:
    return HeThongLanh(moi_chat, cong_suat)


@st.cache_data(show_spinner=False)
def vom_bao_hoa(moi_chat: str):
    """Đường bão hòa liền mạch: lỏng bão hòa -> điểm tới hạn -> hơi bão hòa."""
    fl = MOI_CHAT[moi_chat]["ten"]
    Tc = CP.PropsSI("Tcrit", fl)
    hl, hv, P = [], [], []
    for t in Tc - np.geomspace(Tc - 223.15, 0.05, 160):
        try:
            a, b_, p = (CP.PropsSI("H", "T", t, "Q", 0, fl) / 1000,
                        CP.PropsSI("H", "T", t, "Q", 1, fl) / 1000,
                        CP.PropsSI("P", "T", t, "Q", 0, fl) / 1e6)
        except ValueError:      # sát điểm tới hạn CoolProp có thể không hội tụ
            continue
        hl.append(a); hv.append(b_); P.append(p)
    # đỉnh vòm: lấy trung bình hai nhánh tại điểm sát tới hạn (an toàn cho cả hỗn hợp R410A)
    hc = (hl[-1] + hv[-1]) / 2
    pc = P[-1]
    return hl + [hc] + hv[::-1], P + [pc] + P[::-1], hc, pc


# --------------------------------------------------------------------------
# Trạng thái mặc định của các điều khiển
# --------------------------------------------------------------------------
MAC_DINH = dict(
    chay=True, tan_so=60, quat_nong=100, quat_lanh=100, t_phong=27.0, t_ngoai=35.0,
    xung_eev=XUNG_DM, luong_gas=100, ban_dan_nong=0, ban_dan_lanh=0,
    nghet_tiet_luu=0, may_nen_yeu=0, kich_ban="Vận hành bình thường",
    che_do_kt=False, dap_an=None, su_co_an={}, ket_qua_kt=None,
)
for k, v in MAC_DINH.items():
    st.session_state.setdefault(k, v)

GIOI_HAN = {  # (min, max) của từng thanh trượt sự cố
    "luong_gas": (40, 140), "ban_dan_nong": (0, 100), "ban_dan_lanh": (0, 100),
    "nghet_tiet_luu": (0, 90), "may_nen_yeu": (0, 80), "quat_nong": (0, 100), "quat_lanh": (0, 100),
}


def ap_dung_kich_ban():
    ten = st.session_state.kich_ban
    for k, v in {**MAC_DINH_SU_CO, **KICH_BAN[ten]}.items():
        st.session_state[k] = int(round(v))
    st.session_state.xung_eev = XUNG_DM


def ve_xung_dinh_muc():
    st.session_state.xung_eev = XUNG_DM


def tao_su_co_ngau_nhien():
    ten = random.choice(list(KICH_BAN))
    an = {}
    for k, v in KICH_BAN[ten].items():
        goc = MAC_DINH_SU_CO[k]
        lo, hi = GIOI_HAN[k]
        an[k] = float(np.clip(goc + (v - goc) * random.uniform(0.75, 1.15), lo, hi))
    st.session_state.update(che_do_kt=True, dap_an=ten, su_co_an=an, ket_qua_kt=None,
                            quat_nong=100, quat_lanh=100, xung_eev=XUNG_DM)


def thoat_kiem_tra():
    st.session_state.update(che_do_kt=False, dap_an=None, su_co_an={}, ket_qua_kt=None)
    st.session_state.kich_ban = "Vận hành bình thường"
    ap_dung_kich_ban()


# --------------------------------------------------------------------------
# Thanh điều khiển
# --------------------------------------------------------------------------
sb = st.sidebar
with sb:
    if LOGO.exists():
        _, c_logo, _ = st.columns([1, 1.5, 1])
        c_logo.image(str(LOGO), width="stretch")
    st.markdown(f"<div style='text-align:center;line-height:1.45'><b>{TRUONG}</b><br>{DON_VI}<br>"
                f"<span style='font-size:1.05em'><b>Mô phỏng hệ thống lạnh một cấp</b></span><br>"
                f"Tác giả: <b>{TAC_GIA}</b><br><span style='font-size:.9em'>{CHUC_VU}</span></div>",
                unsafe_allow_html=True)
    st.markdown(f"<div style='text-align:center;font-size:0.78em;opacity:0.7'>Phiên bản {PHIEN_BAN} · "
                f"© 2026 {TAC_GIA} – {TRUONG}.<br>Bảo lưu mọi quyền.</div>", unsafe_allow_html=True)
    st.divider()
sb.markdown("### ⚙️ Cấu hình hệ thống")
moi_chat = sb.selectbox("Môi chất lạnh", list(MOI_CHAT), index=0)
cong_suat = sb.selectbox("Năng suất lạnh định mức", [9000, 12000, 18000, 24000], index=1,
                         format_func=lambda v: f"{v:,} BTU/h ({v * 0.000293071:.1f} kW)".replace(",", "."))
don_vi = sb.selectbox("Đơn vị áp suất hiển thị", ["bar (dư)", "psi (dư)", "kgf/cm² (dư)", "MPa (tuyệt đối)"])
nen_so_do = sb.radio("Nền sơ đồ mô phỏng", ["den", "trang"], horizontal=True, key="nen_so_do",
                     format_func=lambda v: "⬛ Đen" if v == "den" else "⬜ Trắng")

sb.markdown("### 🎛️ Điều kiện vận hành")
kt = st.session_state.che_do_kt
sb.toggle("Máy nén chạy", key="chay")
sb.slider("Tần số máy nén (Hz)", 15, 100, key="tan_so", disabled=not st.session_state.chay)
sb.slider("Tốc độ quạt dàn nóng (%)", 0, 100, key="quat_nong", disabled=kt)
sb.slider("Tốc độ quạt dàn lạnh (%)", 0, 100, key="quat_lanh", disabled=kt)
sb.slider("Nhiệt độ trong phòng – gió hồi (°C)", 18.0, 32.0, step=0.5, key="t_phong", format="%.1f")
sb.slider("Nhiệt độ ngoài trời (°C)", 20.0, 46.0, step=0.5, key="t_ngoai", format="%.1f")

sb.markdown("### 🔧 Van tiết lưu điện tử (EEV)")
sb.slider("Số xung điều khiển EEV", 0, XUNG_MAX, step=1, key="xung_eev",
          help=f"0 – {XUNG_MAX} xung ứng với 0 – {XUNG_MAX / 100:.1f} vòng kim van (100 xung/vòng). "
               f"Dưới {XUNG_CHET} xung kim van chưa rời đế, van đóng kín. "
               f"Định mức {XUNG_DM} xung cho độ quá nhiệt khoảng 6 K.")
_x = st.session_state.xung_eev
sb.caption(f"**{_x / 100:.2f} vòng** · độ mở {do_mo_eev(_x) * 100:.0f} %"
           + (" · van đóng kín" if _x <= XUNG_CHET else "")
           + (f" · định mức {XUNG_DM} xung" if _x != XUNG_DM else " · đang ở định mức"))
sb.button(f"Về định mức ({XUNG_DM} xung)", on_click=ve_xung_dinh_muc, width="stretch",
          disabled=_x == XUNG_DM)

if not kt:
    sb.markdown("### 🛠️ Kịch bản sự cố")
    sb.selectbox("Chọn kịch bản", list(KICH_BAN), key="kich_ban", on_change=ap_dung_kich_ban)
    with sb.expander("Tình trạng thiết bị (điều chỉnh mức độ)", expanded=False):
        st.slider("Lượng gas nạp (% định mức)", 40, 140, key="luong_gas")
        st.slider("Mức bẩn dàn nóng (%)", 0, 100, key="ban_dan_nong")
        st.slider("Mức bẩn dàn lạnh / lọc gió (%)", 0, 100, key="ban_dan_lanh")
        st.slider("Mức nghẹt van tiết lưu / phin lọc (%)", 0, 90, key="nghet_tiet_luu")
        st.slider("Mức suy giảm máy nén (%)", 0, 80, key="may_nen_yeu")
    sb.markdown("### 🎓 Chế độ kiểm tra")
    sb.button("Tạo sự cố ngẫu nhiên (ẩn nguyên nhân)", on_click=tao_su_co_ngau_nhien, width="stretch")
else:
    sb.markdown("### 🎓 Chế độ kiểm tra đang bật")
    sb.info("Nguyên nhân sự cố đã được ẩn. Quan sát đồng hồ, mắt ga, độ quá nhiệt, độ quá lạnh, "
            "dòng điện… rồi đưa ra chẩn đoán ở khung bên dưới sơ đồ.")
    sb.button("Thoát chế độ kiểm tra", on_click=thoat_kiem_tra, width="stretch")


# --------------------------------------------------------------------------
# Tính toán
# --------------------------------------------------------------------------
ss = st.session_state
gia_tri = {k: float(ss[k]) for k in GIOI_HAN}
if kt:
    gia_tri = {**MAC_DINH_SU_CO, **ss.su_co_an}

ts = ThongSo(
    moi_chat=moi_chat, cong_suat_btu=cong_suat,
    tan_so=float(ss.tan_so) if ss.chay else 0.0,
    t_phong=float(ss.t_phong), t_ngoai=float(ss.t_ngoai),
    xung_eev=float(ss.xung_eev),
    **gia_tri,
)
ht = lay_he_thong(moi_chat, cong_suat)
try:
    kq = ht.tinh(ts)
except ValueError as loi:
    st.error(f"Không tính được trạng thái ở tổ hợp thông số này (CoolProp: {loi}). "
             "Hãy giảm mức sự cố hoặc thay đổi điều kiện vận hành.")
    st.stop()
ts_chuan = ThongSo(moi_chat=moi_chat, cong_suat_btu=cong_suat,
                   tan_so=float(ss.tan_so) if ss.chay else 60.0,
                   t_phong=ts.t_phong, t_ngoai=ts.t_ngoai, xung_eev=ts.xung_eev)
kq_chuan = ht.tinh(ts_chuan)


def doi_ap(P: float) -> float:
    if don_vi.startswith("bar"):
        return (P - P_ATM) / 1e5
    if don_vi.startswith("psi"):
        return (P - P_ATM) / 6894.757
    if don_vi.startswith("kgf"):
        return (P - P_ATM) / 98066.5
    return P / 1e6


DV = don_vi.split(" ")[0]
SO_LE = 0 if DV == "psi" else (3 if DV == "MPa" else 2)


def fmt(v, n=1):
    return f"{v:,.{n}f}".replace(",", "X").replace(".", ",").replace("X", ".")


# --------------------------------------------------------------------------
# Giao diện chính
# --------------------------------------------------------------------------
st.markdown("## ❄️ Mô phỏng hoạt động máy điều hoà không khí")

components.html(tao_html(kq, ts, ht.m_dm, an_nguyen_nhan=kt, nen=nen_so_do), height=728, scrolling=False)

chay = kq.dang_chay


def metric(cot, nhan, v, v0, dv, n=1):
    delta = None
    if chay and kq_chuan.dang_chay:
        d = v - v0
        delta = f"{'+' if d >= 0 else ''}{fmt(d, n)} {dv}".strip()
    cot.metric(nhan, f"{fmt(v, n)} {dv}".strip(), delta, delta_color="off")


h1 = st.columns(6)
metric(h1[0], "Áp suất hút Po", doi_ap(kq.Pe), doi_ap(kq_chuan.Pe), DV, SO_LE)
metric(h1[1], "Áp suất đẩy Pk", doi_ap(kq.Pc), doi_ap(kq_chuan.Pc), DV, SO_LE)
metric(h1[2], "Độ quá nhiệt SH", kq.SH, kq_chuan.SH, "K")
metric(h1[3], "Độ quá lạnh SC", kq.SC, kq_chuan.SC, "K")
metric(h1[4], "Nhiệt độ đầu đẩy", kq.T_day, kq_chuan.T_day, "°C")
metric(h1[5], "Dòng điện máy nén", kq.I, kq_chuan.I, "A")
h2 = st.columns(6)
metric(h2[0], "Nhiệt độ bay hơi to", kq.Te, kq_chuan.Te, "°C")
metric(h2[1], "Nhiệt độ ngưng tụ tk", kq.Tc, kq_chuan.Tc, "°C")
metric(h2[2], "Năng suất lạnh Qo", kq.Qo, kq_chuan.Qo, "kW", 2)
metric(h2[3], "Công suất điện máy nén", kq.W, kq_chuan.W, "kW", 2)
metric(h2[4], "Hệ số lạnh COP", kq.COP, kq_chuan.COP, "", 2)
metric(h2[5], "Lưu lượng môi chất", kq.m * 3600, kq_chuan.m * 3600, "kg/h")
if chay:
    st.caption("Số nhỏ dưới mỗi thông số: chênh lệch so với trạng thái chuẩn "
               "(cùng điều kiện vận hành, thiết bị không sự cố).")

# Cảnh báo
if kq.canh_bao:
    nang = [c for c in kq.canh_bao if ("ngắt" in c or "quá cao" in c or "Hơi ẩm" in c)]
    nhe = [c for c in kq.canh_bao if c not in nang]
    if nang:
        st.error("\n".join(f"- {c}" for c in nang), icon="🚨")
    if nhe:
        st.warning("\n".join(f"- {c}" for c in nhe), icon="⚠️")

# Khung chẩn đoán ở chế độ kiểm tra
if kt:
    with st.container(border=True):
        st.markdown("#### 🎓 Chẩn đoán của sinh viên")
        c1, c2 = st.columns([3, 1])
        chon = c1.selectbox("Theo em, hệ thống đang gặp tình trạng nào?", list(KICH_BAN), index=None,
                            placeholder="Chọn chẩn đoán…")
        if c2.button("Kiểm tra đáp án", width="stretch", disabled=chon is None):
            ss.ket_qua_kt = chon
        if ss.ket_qua_kt:
            if ss.ket_qua_kt == ss.dap_an:
                st.success(f"Chính xác: **{ss.dap_an}**.")
            else:
                st.error(f"Chưa đúng. Em chọn: {ss.ket_qua_kt}. Đáp án: **{ss.dap_an}**.")
            st.caption("Đối chiếu dấu hiệu ở thẻ «Dấu hiệu nhận biết sự cố» để rút kinh nghiệm.")

# --------------------------------------------------------------------------
# Các thẻ chi tiết
# --------------------------------------------------------------------------
tab1, tab2, tab3, tab4, tab5 = st.tabs(
    ["📈 Đồ thị lgP-h", "📋 Điểm trạng thái", "⚖️ So sánh với trạng thái chuẩn",
     "🔍 Dấu hiệu nhận biết sự cố", "ℹ️ Về mô hình"])

with tab1:
    hv_bh, p_bh, h_tc, p_tc = vom_bao_hoa(moi_chat)
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=hv_bh, y=p_bh, mode="lines", line=dict(color="#868e96", width=1.6),
                             name="Đường bão hòa (x = 0 và x = 1)"))
    fig.add_trace(go.Scatter(x=[h_tc], y=[p_tc], mode="markers", marker=dict(size=7, color="#868e96"),
                             name="Điểm tới hạn"))

    def chu_trinh(k, ten, dut):
        d = k.diem
        h = [d["1"].h, d["2"].h, d["3"].h, d["4"].h, d["1"].h]
        p = [d["1"].P / 1e6, d["2"].P / 1e6, d["3"].P / 1e6, d["4"].P / 1e6, d["1"].P / 1e6]
        mau = ["#e03131", "#f08c00", "#fab005", "#1c7ed6"]
        ten_qt = ["Nén 1–2", "Ngưng tụ 2–3", "Tiết lưu 3–4", "Bay hơi 4–1"]
        for i in range(4):
            fig.add_trace(go.Scatter(
                x=h[i:i + 2], y=p[i:i + 2], mode="lines",
                line=dict(color="#adb5bd" if dut else mau[i], width=2 if dut else 3.5, dash="dash" if dut else "solid"),
                name=f"{ten}" if dut else ten_qt[i], showlegend=(not dut) or i == 0, legendgroup=ten))
        if not dut:
            fig.add_trace(go.Scatter(x=h[:4], y=p[:4], mode="markers+text", text=["1", "2", "3", "4"],
                                     textposition=["bottom right", "top right", "top left", "bottom left"],
                                     marker=dict(size=9, color="#212529"), textfont=dict(size=14),
                                     showlegend=False, hoverinfo="skip"))

    if kq_chuan.dang_chay and kq.dang_chay:
        chu_trinh(kq_chuan, "Chu trình chuẩn (đối chiếu)", True)
    if kq.dang_chay:
        chu_trinh(kq, "Chu trình hiện tại", False)
    fig.update_yaxes(type="log", title="Áp suất tuyệt đối P (MPa) – thang log")
    fig.update_xaxes(title="Entanpi h (kJ/kg)")
    cac_kq = [k for k in (kq, kq_chuan) if k.dang_chay] or [kq]
    h_lo = min(k.diem["4"].h for k in cac_kq) - 60
    h_hi = max(k.diem["2"].h for k in cac_kq) + 60
    p_lo = min(k.Pe for k in cac_kq) / 1e6 * 0.45
    p_hi = max(p_tc * 1.4, max(k.Pc for k in cac_kq) / 1e6 * 1.3)
    fig.update_layout(height=520, margin=dict(l=10, r=10, t=40, b=10),
                      title=f"Đồ thị lgP-h – {moi_chat}",
                      xaxis_range=[h_lo, h_hi], yaxis_range=[np.log10(p_lo), np.log10(p_hi)],
                      legend=dict(orientation="h", y=-0.18))
    st.plotly_chart(fig, width="stretch")

with tab2:
    hang = []
    ten_diem = {"1": "1 – Đầu hút máy nén", "2": "2 – Đầu đẩy máy nén",
                "3": "3 – Trước van tiết lưu", "4": "4 – Sau van tiết lưu"}
    for k in "1234":
        d = kq.diem[k]
        hang.append({
            "Điểm": ten_diem[k], "t (°C)": round(d.T, 1),
            "P tuyệt đối (MPa)": round(d.P / 1e6, 3), f"P ({don_vi})": round(doi_ap(d.P), SO_LE),
            "h (kJ/kg)": round(d.h, 1), "s (kJ/kg.K)": round(d.s, 4),
            "Độ khô x": "—" if d.x is None else fmt(d.x, 3),
        })
    st.dataframe(pd.DataFrame(hang), hide_index=True, width="stretch")
    if kq.dang_chay:
        c = st.columns(4)
        c[0].metric("q₀ = h₁ – h₄", f"{fmt(kq.diem['1'].h - kq.diem['4'].h)} kJ/kg")
        c[1].metric("l = h₂ – h₁", f"{fmt(kq.diem['2'].h - kq.diem['1'].h)} kJ/kg")
        c[2].metric("qk = h₂ – h₃", f"{fmt(kq.diem['2'].h - kq.diem['3'].h)} kJ/kg")
        c[3].metric("Tỉ số nén Pk/Po", fmt(kq.Pc / kq.Pe, 2))

with tab3:
    if not (kq.dang_chay and kq_chuan.dang_chay):
        st.info("Bật máy nén để so sánh.")
    else:
        def dong(ten, v, v0, dv, nguong, n=1):
            d = v - v0
            xu = "≈" if abs(d) < nguong else ("↑" if d > 0 else "↓")
            if abs(d) >= 3 * nguong:
                xu *= 2
            return {"Thông số": ten, "Chuẩn": fmt(v0, n), "Hiện tại": fmt(v, n),
                    "Chênh lệch": f"{'+' if d >= 0 else ''}{fmt(d, n)}", "Đơn vị": dv, "Xu hướng": xu}
        bang = [
            dong("Áp suất hút Po", doi_ap(kq.Pe), doi_ap(kq_chuan.Pe), DV, abs(doi_ap(kq_chuan.Pe) - doi_ap(P_ATM)) * 0.05 + 1e-9, SO_LE),
            dong("Áp suất đẩy Pk", doi_ap(kq.Pc), doi_ap(kq_chuan.Pc), DV, abs(doi_ap(kq_chuan.Pc) - doi_ap(P_ATM)) * 0.04 + 1e-9, SO_LE),
            dong("Nhiệt độ bay hơi to", kq.Te, kq_chuan.Te, "°C", 1.0),
            dong("Nhiệt độ ngưng tụ tk", kq.Tc, kq_chuan.Tc, "°C", 1.5),
            dong("Độ quá nhiệt SH", kq.SH, kq_chuan.SH, "K", 1.5),
            dong("Độ quá lạnh SC", kq.SC, kq_chuan.SC, "K", 1.5),
            dong("Nhiệt độ đầu đẩy", kq.T_day, kq_chuan.T_day, "°C", 4.0),
            dong("Dòng điện máy nén", kq.I, kq_chuan.I, "A", 0.25),
            dong("Nhiệt độ gió cấp", kq.t_gio_lanh_ra, kq_chuan.t_gio_lanh_ra, "°C", 1.0),
            dong("Năng suất lạnh Qo", kq.Qo, kq_chuan.Qo, "kW", 0.15, 2),
            dong("Hệ số lạnh COP", kq.COP, kq_chuan.COP, "", 0.15, 2),
        ]
        st.dataframe(pd.DataFrame(bang), hide_index=True, width="stretch", height=36 * (len(bang) + 1) + 4)
        st.caption("Trạng thái chuẩn: cùng môi chất, cùng tần số, nhiệt độ và cùng số xung EEV; thiết bị sạch, "
                   "quạt 100 %, lượng gas định mức. ↑↑/↓↓: chênh lệch lớn.")

with tab4:
    st.dataframe(pd.DataFrame([
        ["Thiếu gas (rò rỉ)", "↓", "↓", "↑↑", "↓↓ (≈ 0)", "↓", "Mắt ga có bọt; đầu đẩy nóng; dàn lạnh chỉ lạnh phần đầu"],
        ["Dư gas (nạp quá)", "≈", "↑↑", "↓", "↑↑", "↑", "Dàn nóng ngập lỏng ở các lượt cuối; đường hút lạnh, đọng sương"],
        ["Dàn nóng bám bẩn", "↑", "↑↑", "↓", "↓", "↑", "Chênh lệch tk – t ngoài trời lớn; gió qua dàn yếu"],
        ["Quạt dàn nóng hỏng", "↑", "↑↑↑", "↓↓", "↓", "↑↑", "Quạt không quay; rơ-le áp cao tác động"],
        ["Nghẹt van tiết lưu / phin lọc", "↓↓", "↓", "↑↑", "↑↑", "↓", "Mắt ga trong; phin lọc lạnh, đọng sương đầu ra; đầu đẩy rất nóng"],
        ["Dàn lạnh bẩn / lọc gió tắc", "↓", "↓", "↓↓ (≈ 0)", "↓", "↓", "Gió cấp yếu; đường hút đọng sương"],
        ["Quạt dàn lạnh yếu", "↓↓", "↓", "↓↓ (≈ 0)", "↓", "↓", "Gió cấp yếu, lạnh sâu; dàn lạnh đóng tuyết"],
        ["Máy nén yếu (hở van, mòn)", "↑↑", "↓", "↓ (≈ 0)", "↓ (≈ 0)", "↓", "Chênh áp Pk – Po nhỏ; năng suất lạnh, COP giảm; đầu đẩy không nóng"],
    ], columns=["Tình trạng", "Áp hút", "Áp đẩy", "Độ quá nhiệt", "Độ quá lạnh", "Dòng điện", "Dấu hiệu khác"]),
        hide_index=True, width="stretch")
    st.caption("Bảng áp dụng khi giữ nguyên số xung EEV (van không tự bám độ quá nhiệt). "
               "Thiếu gas và nghẹt tiết lưu đều có áp hút thấp, độ quá nhiệt cao: thiếu gas có độ quá lạnh ≈ 0, mắt ga có bọt; "
               "nghẹt tiết lưu có độ quá lạnh cao, mắt ga trong. Thiếu gas và máy nén yếu đều có độ quá lạnh ≈ 0, dòng điện thấp: "
               "thiếu gas có áp hút thấp, độ quá nhiệt cao; máy nén yếu có áp hút cao, áp đẩy thấp, độ quá nhiệt ≈ 0. "
               "Dư gas có áp đẩy và độ quá lạnh cao; dàn lạnh bẩn có cả áp hút và áp đẩy giảm.")

with tab5:
    st.markdown(f"""
**Cấu trúc mô hình** – hệ thống một cấp gồm máy nén rôto biến tần, dàn ngưng giải nhiệt gió, van tiết lưu
điện tử (EEV) điều khiển bằng số xung, dàn bay hơi có quạt. Ở mỗi tổ hợp thông số, chương trình giải đồng thời ba phương trình cân bằng
để tìm **to**, **tk** và **độ quá nhiệt**:

1. Lưu lượng môi chất qua máy nén = lưu lượng qua van tiết lưu;
2. Năng suất lạnh phía môi chất = nhiệt nhận từ không khí qua dàn lạnh (phương pháp ε-NTU);
3. Nhiệt thải phía môi chất = nhiệt thải ra không khí qua dàn nóng (ε-NTU).

**Hiệu chỉnh tự động** tại điểm định mức to = 9 °C, tk = 47 °C, SH = 6 K, SC = 5 K, 60 Hz, gió hồi 27 °C,
ngoài trời 35 °C. Thông số sau hiệu chỉnh ({moi_chat}, {fmt(cong_suat, 0)} BTU/h):
thể tích quét máy nén **{fmt(ht.Vd * 1e6)} cm³/vòng**, tiết diện lỗ van tối đa **{fmt(ht.A_van * 1e6, 2)} mm²**,
lưu lượng gió dàn lạnh **{fmt(ht.V_lanh * 3600, 0)} m³/h**, dàn nóng **{fmt(ht.V_nong * 3600, 0)} m³/h**.

**Van tiết lưu điện tử:** động cơ bước {XUNG_MAX} xung tương ứng {fmt(XUNG_MAX / 100, 1)} vòng kim van (100 xung/vòng).
Từ 0 đến {XUNG_CHET} xung kim van chưa rời đế (đóng kín); từ {XUNG_CHET} đến {XUNG_MAX} xung tiết diện lưu thông tăng
tuyến tính đến tối đa. Lưu lượng qua van tính theo m = Cd·A·√(2·ρ·ΔP), có hiệu chỉnh khi môi chất vào van là hơi ẩm.
Tại {XUNG_DM} xung hệ thống đạt điểm định mức (SH ≈ 6 K).

**Phân bố gas nạp:** lượng gas trong dàn lạnh thay đổi theo mức ngập (độ quá nhiệt, độ khô hơi hút); phần còn lại
quyết định độ quá lạnh ở dàn nóng. Dàn lạnh ngập lỏng thì độ quá lạnh giảm, có thể xuất hiện bọt trước van; dàn lạnh đói
thì gas dồn về dàn nóng, độ quá lạnh tăng.

**Máy nén yếu:** mô phỏng bằng rò rỉ trong (hơi nén lọt ngược về buồng hút rồi bị nén lại) và hụt thể tích hút do mòn:
lưu lượng cấp giảm, áp hút tăng, áp đẩy giảm, dòng điện và COP giảm.

**Giả thiết đơn giản hóa:** bỏ qua tổn thất áp trên đường ống và dàn; ẩn nhiệt ở dàn lạnh tính gần đúng qua
hệ số nhiệt hiện SHR = 0,75; lượng gas nạp ảnh hưởng qua độ quá lạnh và mức ngập lỏng dàn ngưng; không mô phỏng
quá trình quá độ (khởi động, hồi dầu, phân bố gas khi dừng máy). Kết quả **đúng xu hướng, gần đúng về trị số**,
phù hợp mục đích giảng dạy và luyện chẩn đoán.
""")
