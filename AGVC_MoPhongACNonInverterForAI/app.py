"""
AGVC_MoPhongACNonInverterForAI (MophongACNonInverterforAI) – MÔ PHỎNG MÁY ĐIỀU HÒA NON-INVERTER PHỤC VỤ DỰ ÁN AI CHẨN ĐOÁN
Nhân bản từ AGVC_MoPhongAC_Non_Inverter (máy mono tiết lưu ống mao, kèm remote); danh mục hư hỏng tinh chỉnh giống app
AGVC_MoPhongACInverterForAI: 6 tình trạng – 4 nhóm triệu chứng, mức độ s, thêm quẩn gió nóng; bổ sung tình trạng 6 «Tụ máy nén
yếu, hỏng» (nhóm Lỗi điện máy nén); bỏ máy nén suy giảm, ống mao sai chiều dài.
Tác giả: ThS. Lê Vĩnh Triều - Bộ môn Điện lạnh, Khoa Điện, Trường Cao đẳng nghề An Giang

Hai chế độ mô phỏng:
  ⏱️ Theo thời gian (mặc định) – remote, board mạch, phòng; Chế độ Auto (phòng tự diễn biến) / Manual (đặt điều kiện vận hành)
  📊 Trạng thái xác lập – mở bằng nút «📌 Phân tích trạng thái này»: lgP-h, điểm trạng thái, so sánh với máy chuẩn,
     4 cảm biến của bộ chẩn đoán, bảng dấu hiệu 7 tình trạng

Chạy:  streamlit run app.py
"""
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
import CoolProp.CoolProp as CP

from core.mo_hinh import (MayMono, TinhTrang, MOI_CHAT, QUAT_LANH, TEN_QUAT, LUOI_TP, LUOI_TN, LUOI_Q, LUOI_QTAY, LUOI_GIO,
                          he_so_gio_lanh,
                          TE_DM, TC_DM, SH_DM, SC_DM, T_PHONG_DM, T_NGOAI_DM, P_QUAT_LANH, P_QUAT_NONG, diem_trang_thai)
from core.tinh_chat import vom_bao_hoa, P_ATM
from core import giao_dien as gd_tg
from core import su_co_ai as sa
from core import giao_dien_su_co as gd

TRUONG = "Trường Cao đẳng nghề An Giang"
DON_VI = "Khoa Điện – Bộ môn Điện lạnh"
TAC_GIA = "ThS. Lê Vĩnh Triều"
CHUC_VU = "Trưởng bộ môn Điện lạnh"
PHIEN_BAN = "1.0"
TEN_APP = "MophongACNonInverterforAI"
LOGO = Path(__file__).resolve().parent / "logo_truong.png"

st.set_page_config(page_title="AGVC – MophongACNonInverterforAI", layout="wide",
                   page_icon=str(LOGO) if LOGO.exists() else "❄️", initial_sidebar_state="collapsed")
st.markdown("""<style>
  .block-container{padding-top:1.4rem;padding-bottom:1rem;}
  div[data-testid="stMetricValue"]{font-size:1.3rem;}
  div[data-testid="stMetricLabel"] p{font-size:.85rem;}
  /* không dùng thanh bên: mọi cài đặt nằm trên trang chính */
  [data-testid="stSidebar"], [data-testid="stSidebarCollapsedControl"], [data-testid="collapsedControl"] {display:none !important;}
</style>""", unsafe_allow_html=True)

MONO = st.components.v2.component("agvc_mono_ai", html="<div></div>", css=gd_tg.CSS, js=gd_tg.JS)

# Phòng của Chế độ Auto (như app Inverter): 16 m², 2 người, cách nhiệt trung bình, ngoài trời 35 °C
PHONG_MD = dict(dien_tich=16, so_nguoi=2, cach_nhiet="Trung bình", nang=False, tn_max=35.0, bien_thien=False,
                t_dau=31.0, rh_dau=70, gio_dau=13)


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


@st.cache_data(max_entries=200, show_spinner=False)
def lay_luoi_tay(moi_chat: str, cong_suat: int, tp: float, tn: float, tt: TinhTrang) -> dict:
    return lay_may(moi_chat, cong_suat).luoi_tay(tp, tn, tt)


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


def _giu_giao_dien():
    """Nút Sáng / Tối luôn giữ một lựa chọn (bấm lại lựa chọn đang chọn không bỏ chọn)."""
    ss_ = st.session_state
    if ss_.nen_so_do is None:
        ss_.nen_so_do = ss_.get("_nen_cu", "trang")
    ss_._nen_cu = ss_.nen_so_do


def agvc_header(ten, mo_ta=""):
    """Tiêu đề trang: logo, trường, khoa – bộ môn, tên ứng dụng | tác giả, dưới tên tác giả là nút giao diện Sáng / Tối."""
    import re as _re
    _logo = logo_base64()
    _img = f"<img src='data:image/png;base64,{_logo}' alt='Logo {TRUONG}'>" if _logo else ""
    mo_ta = _re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", mo_ta)
    _p = f"<p class='agvc-lede'>{mo_ta}</p>" if mo_ta else ""
    c_trai, c_phai = st.columns([5, 1.35], vertical_alignment="bottom")
    c_trai.markdown(AGVC_CSS + f"<div class='agvc-top'><div class='agvc-l'><div class='agvc-brand'>{_img}<div>"
                    f"<div class='agvc-school'>{TRUONG}</div><div class='agvc-eyebrow'>Khoa Điện – Bộ môn Điện lạnh · "
                    f"Bộ phần mềm AGVC</div></div></div><div class='agvc-h1' role='heading' aria-level='1'>{ten}</div>{_p}</div>"
                    f"</div>", unsafe_allow_html=True)
    with c_phai:
        st.markdown(f"<div class='agvc-credit'>Tác giả: <b>{TAC_GIA}</b><br>{CHUC_VU}</div>", unsafe_allow_html=True)
        with st.container(horizontal=True, horizontal_alignment="right"):
            st.segmented_control("Giao diện", ["trang", "den"], key="nen_so_do", on_change=_giu_giao_dien,
                                 format_func=lambda v: "🌙 Tối" if v == "den" else "☀️ Sáng", label_visibility="collapsed",
                                 help="Giao diện sáng / tối của sơ đồ mô phỏng (hệ thống lạnh, mạch điện, đồ thị).")


def fmt(v, n=1):
    return f"{v:,.{n}f}".replace(",", "X").replace(".", ",").replace("X", ".")


# --------------------------------------------------------------------------
MAC_DINH = dict(reset=0, vi_sai=2.0, pt_tp=27.0, pt_tn=35.0, pt_q="cao", che_do_mp="thoi_gian", tg_bao="", tg_tay=None,
                nen_so_do="trang")
for k, v in MAC_DINH.items():
    st.session_state.setdefault(k, v)
gd.khoi_tao(st.session_state)          # tình trạng máy (7 tình trạng – 5 nhóm, 0 – 5 theo dự án AI chẩn đoán)
ss = st.session_state


def xu_ly_chup():
    """📌 Phân tích trạng thái này: chuyển trạng thái đang chạy sang trang trạng thái xác lập."""
    v = (ss.get("mono") or {}).get("chup") or {}
    if not v:
        return
    ss.pt_tp = float(np.clip(round(v.get("tp", 27) * 2) / 2, 14, 36))
    ss.pt_tn = float(np.clip(round(v.get("tn", 35) * 2) / 2, 18, 46))
    ss.pt_q = v.get("q", "cao") if v.get("q") in QUAT_LANH else "cao"
    tay = ""
    if v.get("tay"):                          # Chế độ Manual: giữ độ bẩn hai dàn, quạt dàn nóng đặt tay
        ss.ban_them = {"bl": float(np.clip(round(v.get("bl", 0)), 0, 100)),
                       "bn": float(np.clip(round(v.get("bn", 0)), 0, 100)),
                       "qn": float(np.clip(round(v.get("qn", 100)), 0, 100))}
        tay = (f" Từ Chế độ Manual: bẩn dàn lạnh {ss.ban_them['bl']:.0f} %, bẩn dàn nóng {ss.ban_them['bn']:.0f} %, "
               f"quạt dàn nóng {ss.ban_them['qn']:.0f} % (giữ thêm vào tình trạng máy, lấy mức nặng hơn)"
               + (f"; quạt dàn lạnh đặt tay {v.get('ql_tay'):.0f} % – lấy mức gần nhất" if v.get("ql_tay") else "") + ".")
    ss.che_do_mp = "xac_lap"
    ss.tg_bao = (f"📌 Đã nhận trạng thái lúc **{v.get('gio', '')}** từ mô phỏng theo thời gian: gió hồi {fmt(ss.pt_tp)} °C, "
                 f"gió vào dàn nóng {fmt(ss.pt_tn)} °C, quạt dàn lạnh {TEN_QUAT.get(ss.pt_q, '')}"
                 + ("" if v.get("chay") else " (lúc đó máy nén không chạy – trang này tính giả định máy nén đang chạy)")
                 + "." + tay + " Bấm ⏱️ Quay lại mô phỏng theo thời gian để mô phỏng tiếp (mô phỏng bắt đầu lại từ đầu).")


def xu_ly_tay():
    """Chế độ Manual: trình duyệt yêu cầu bảng trạng thái tại (t gió vào, t ngoài trời, độ bẩn hai dàn, quạt dàn nóng)."""
    v = (ss.get("mono") or {}).get("tay") or {}
    if not v:
        return
    ss.tg_tay = None if v.get("tat") else tuple(round(float(v[k]) * 2) / 2 for k in ("tp", "tn", "bl", "bn", "qn"))


def ve_thoi_gian():
    ss.update(che_do_mp="thoi_gian", reset=ss.reset + 1, ban_them={})


# --------------------------------------------------------------------------
# Tiêu đề và khung cài đặt (trang chính – không dùng thanh bên)
# --------------------------------------------------------------------------
agvc_header('Mô phỏng máy điều hòa Non-Inverter phục vụ AI chẩn đoán')
nen = ss.nen_so_do or "trang"
don_vi = "bar"                           # áp suất hiển thị cố định bar (dư); đồng hồ ghi cả psi và bar
with st.container(border=True):
    _c = st.columns([0.95, 1.35, 2.3, 1.9, 1.95, 1.15])
    moi_chat = _c[0].selectbox("❄️ Môi chất lạnh", MOI_CHAT, index=0)
    cong_suat = _c[1].selectbox("Năng suất lạnh định mức", [9000, 12000, 18000, 24000], index=1,
                                format_func=lambda v: f"{v:,} BTU/h ({v * 0.000293071:.1f} kW)".replace(",", "."))
    gd.khung_tinh_trang(_c[2:5], ss)
    _c[5].slider("Vi sai thermostat (K)", 1.0, 3.0, step=0.5, key="vi_sai", format="%.1f",
                 help="Board mạch dàn lạnh ngắt máy nén khi phòng ≤ t đặt − vi sai/2, cho chạy lại khi phòng ≥ t đặt + vi sai/2 "
                      "(sau trễ 3 phút).")

XAC_LAP = ss.che_do_mp == "xac_lap"
may = lay_may(moi_chat, cong_suat)
tt_chuan = TinhTrang()


def board_mach():
    """Nguyên lý board mạch dàn lạnh máy Non-Inverter (dùng ở cả hai trang)."""
    st.markdown(f"""
**Board mạch dàn lạnh (máy Non-Inverter)** đọc 2 cảm biến: **TH phòng** (ở cửa gió hồi) và **TH dàn** (gắn giữa dàn lạnh), điều khiển 3 ngõ ra:
rơ-le máy nén + quạt dàn nóng (cùng một dây cấp ra cầu đấu dàn nóng), rơ-le quạt dàn lạnh 3 tốc độ (đầu dây L – M – H), động cơ bước cánh đảo gió.

1. **Thermostat COOL:** máy nén chạy khi phòng ≥ t đặt + {fmt(ss.vi_sai / 2)} K, ngắt khi phòng ≤ t đặt − {fmt(ss.vi_sai / 2)} K (vi sai {fmt(ss.vi_sai)} K).
   Quạt dàn lạnh vẫn chạy khi máy nén nghỉ (thermo-OFF).
2. **Trễ bảo vệ 3 phút:** sau khi rơ-le máy nén mở, phải chờ đủ 3 phút mới đóng lại – để áp suất hai phía cân bằng qua ống mao.
3. **DRY (hút ẩm):** quạt dàn lạnh thấp; máy nén chạy 8 phút – nghỉ 6 phút (phòng nóng hơn đặt 2 K: chạy liên tục; lạnh hơn đặt 2 K: nghỉ);
   khi máy nén nghỉ, quạt dàn lạnh dừng để nước ngưng trên dàn không bay hơi trở lại phòng.
4. **Chống đóng băng dàn lạnh:** TH dàn < −1 °C liên tục 2 phút → ngắt máy nén; TH dàn ≥ 7 °C → cho chạy lại (vẫn tuân thủ trễ 3 phút).
5. **Dàn nóng Non-Inverter không có board mạch:** máy nén được bảo vệ bằng **OLP** (rơ-le nhiệt lưỡng kim gắn trên đầu máy nén): ngắt khi
   nóng quá 115 °C (quá dòng, áp suất ngưng tụ và nhiệt độ đầu đẩy quá cao, thiếu môi chất làm mát động cơ), tự đóng lại khi nguội dưới 70 °C.
   Board mạch dàn lạnh không biết OLP đã ngắt nên quạt dàn nóng, quạt dàn lạnh vẫn chạy.
6. **Tụ điện:** động cơ máy nén, quạt dàn nóng là động cơ 1 pha PSC – tụ ngâm tạo lệch pha cho cuộn đề. Tụ quạt yếu: quạt quay chậm,
   gió yếu (nguyên nhân «quạt yếu» trong danh mục tình trạng máy). Tụ máy nén yếu: máy nén vẫn chạy nhưng dòng điện tăng, nóng hơn;
   tụ máy nén hỏng: máy nén kêu ù không quay, OLP ngắt – đóng lặp lại (tình trạng «Tụ máy nén yếu, hỏng»).""")


def bang_remote():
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


# ==========================================================================
# ⏱️ TRANG MÔ PHỎNG THEO THỜI GIAN (mặc định)
# ==========================================================================
if not XAC_LAP:
    gia_tri = sa.su_co(*gd.hien_tai(ss))                    # tình trạng máy đang chọn (không gồm phần giữ thêm từ Manual)
    tt = TinhTrang(**gia_tri)
    luoi = lay_luoi(moi_chat, cong_suat, tt)
    phong = gd_tg.thong_so_phong(**PHONG_MD)
    luoi_tay = None
    if ss.tg_tay:
        tp_, tn_, bl_, bn_, qn_ = ss.tg_tay
        hl = dict(ban_dan_lanh=bl_, ban_dan_nong=bn_, quat_nong=min(gia_tri["quat_nong"], qn_))
        tt_tay = TinhTrang(**{**gia_tri, **hl})
        luoi_tay = dict(tp=tp_, tn=tn_, bl=bl_, bn=bn_, qn=qn_, f=LUOI_QTAY,
                        v=lay_luoi_tay(moi_chat, cong_suat, tp_, tn_, tt_tay),
                        sc=dict(ban_lanh=hl["ban_dan_lanh"], quat_nong=hl["quat_nong"] * gia_tri["dc_quat_nong"] / 100))
    MONO(key="mono", data=gd_tg.du_lieu(may, luoi, phong, gia_tri, ss.vi_sai, False, nen, don_vi, ss.reset, luoi_tay),
         on_chup_change=xu_ly_chup, on_tay_change=xu_ly_tay)
    with st.expander("ℹ️ Board mạch điều khiển", expanded=False):
        board_mach()
    st.stop()


# ==========================================================================
# 📊 TRANG TRẠNG THÁI XÁC LẬP
# ==========================================================================
def doi_ap(P):
    return (P - P_ATM) / 1e5


DV, SO_LE = "bar", 2
fl = may.mc.fl

st.button("⏱️ Quay lại mô phỏng theo thời gian", on_click=ve_thoi_gian,
          help="Trang này phân tích trạng thái xác lập (lgP-h, điểm trạng thái, so sánh). Quay lại mô phỏng theo thời gian "
               "(remote, board mạch, Chế độ Auto / Manual) – mô phỏng bắt đầu lại từ đầu.")
if ss.tg_bao:
    st.info(ss.tg_bao)
    ss.tg_bao = ""

with st.container(border=True):
    _o = st.columns([1.2, 2, 2, 1.6])
    _o[0].markdown("**🎛️ Điều kiện vận hành**")
    _o[0].caption("Tính giả định máy nén đang chạy ổn định ở điều kiện đã chọn.")
    _o[1].slider("Nhiệt độ gió hồi – trong phòng (°C)", 14.0, 36.0, step=0.5, key="pt_tp", format="%.1f")
    _o[2].slider("Nhiệt độ gió vào dàn nóng – ngoài trời (°C)", 18.0, 46.0, step=0.5, key="pt_tn", format="%.1f",
                 help="Không khí vào giải nhiệt dàn nóng. Quẩn gió nóng (tình trạng máy) cộng thêm khi máy nén chạy.")
    _o[3].selectbox("Tốc độ quạt dàn lạnh", LUOI_Q, key="pt_q", format_func=TEN_QUAT.get)

gia_tri = gd.thong_so(ss)
tt = TinhTrang(**gia_tri)
luoi = lay_luoi(moi_chat, cong_suat, tt)
kq = giai(moi_chat, cong_suat, ss.pt_tp, ss.pt_tn, ss.pt_q, tt)
k0 = giai(moi_chat, cong_suat, ss.pt_tp, ss.pt_tn, ss.pt_q, tt_chuan)
Pe, Pc = may.mc.p_sat(kq["Te"]), may.mc.p_sat(kq["Tc"])
Pe0, Pc0 = may.mc.p_sat(k0["Te"]), may.mc.p_sat(k0["Tc"])


def met(cot, nhan, v, v0, dv, n=1):
    d = v - v0
    cot.metric(nhan, f"{fmt(v, n)} {dv}".strip(), f"{'+' if d >= 0 else ''}{fmt(d, n)} {dv}".strip(), delta_color="off")




def cam_bien_ai(k: dict, tt_: TinhTrang, q: str) -> dict:
    """4 cảm biến của bộ chẩn đoán AI ở trạng thái xác lập (cùng cách tính với mô phỏng theo thời gian):
    T gió hồi = t phòng, T gió cấp, T dàn lạnh ≈ to + 1,5 K (DS18B20 kẹp ống giữa dàn),
    công suất PZEM = máy nén + quạt dàn nóng + quạt dàn lạnh (theo lưu lượng gió thực)."""
    hs = cong_suat / 12000
    n = QUAT_LANH[q] * tt_.quat_lanh / 100                  # tốc độ quạt dàn lạnh (tỉ lệ)
    kg = he_so_gio_lanh(tt_.ban_loc, tt_.ban_dan_lanh, tt_.ban_long_soc)
    P = k["W"] + P_QUAT_NONG * hs + P_QUAT_LANH * hs * n ** 3 * (0.6 + 0.4 * kg)
    return dict(hoi=ss.pt_tp, cap=k["t_cap"], dan=k["Te"] + 1.5, P=P * 1000, dT=ss.pt_tp - k["t_cap"],
                dTP=(ss.pt_tp - k["t_cap"]) / P if P > 0.15 else 0.0)


def khong_chay(tp: float, tn: float, q: str, tt_: TinhTrang) -> dict:
    """Tụ máy nén hỏng: rơ-le đóng điện nhưng máy nén không quay – kêu ù với dòng khóa rôto (≈ 5,5 × định mức) đến khi OLP ngắt,
    OLP nguội thì đóng lại, lặp lại; quạt dàn nóng, quạt dàn lạnh vẫn chạy. Áp suất hai phía cân bằng, không có năng suất lạnh.
    Thời gian kêu ù và nghỉ tính theo mô hình OLP của mô phỏng theo thời gian (ngắt 115 °C, đóng 70 °C)."""
    hs = cong_suat / 12000
    Teq = min(tp, tn) + 0.3 * abs(tn - tp)
    I_lr = 5.5 * may.I_dm
    P_lr = I_lr * 220 * 0.55 / 1000
    A = tn + 28 * 5.5 ** 2
    t_lr = 300 * np.log((A - 70) / (A - 115))
    t_ng = 400 * np.log((115 - tn - 3) / max(0.5, 70 - tn - 3))
    duty = t_lr / (t_lr + t_ng)
    n = QUAT_LANH[q] * tt_.quat_lanh / 100
    kg = he_so_gio_lanh(tt_.ban_loc, tt_.ban_dan_lanh, tt_.ban_long_soc)
    P_q = P_QUAT_NONG * hs + P_QUAT_LANH * hs * n ** 3 * (0.6 + 0.4 * kg)
    return dict(Teq=Teq, Po=doi_ap(may.mc.p_sat(Teq)), I_lr=I_lr, P_lr=P_lr * 1000, t_lr=t_lr, t_ng=t_ng,
                ai=dict(hoi=tp, cap=tp, dan=tp, P=(P_q + duty * P_lr) * 1000, P_q=P_q * 1000, dT=0.0, dTP=0.0))


if sa.tu_hong(gia_tri):
    kc = khong_chay(ss.pt_tp, ss.pt_tn, ss.pt_q, tt)
    st.error(f"**Tụ máy nén hỏng (hở mạch): máy nén không khởi động – không có trạng thái xác lập.** Khi board mạch đóng rơ-le, "
             f"máy nén có điện nhưng rôto không quay, kêu ù; dòng khóa rôto ≈ **{fmt(kc['I_lr'])} A** (≈ 5,5 × định mức, "
             f"≈ {fmt(kc['P_lr'] / 1000, 1)} kW) chỉ qua cuộn chạy C – R trong ≈ {fmt(kc['t_lr'], 0)} s thì OLP ngắt; OLP nguội "
             f"≈ {fmt(kc['t_ng'] / 60, 1)} phút rồi đóng lại – lặp lại. Quạt dàn nóng, quạt dàn lạnh vẫn chạy; áp suất hai phía "
             f"cân bằng ≈ {fmt(kc['Po'], 1)} bar (bão hòa ≈ {fmt(kc['Teq'])} °C), không có năng suất lạnh.", icon="🚨")
    st.markdown("**Cảm biến của bộ chẩn đoán AI** (ESP32: 3 × DS18B20 + PZEM-004T)")
    h3 = st.columns(6)
    a0 = cam_bien_ai(k0, tt_chuan, ss.pt_q)
    met(h3[0], "T gió hồi", kc["ai"]["hoi"], a0["hoi"], "°C")
    met(h3[1], "T gió cấp", kc["ai"]["cap"], a0["cap"], "°C")
    met(h3[2], "T dàn lạnh", kc["ai"]["dan"], a0["dan"], "°C")
    met(h3[3], "Công suất TB (PZEM)", kc["ai"]["P"], a0["P"], "W", 0)
    met(h3[4], "ΔT gió hồi − cấp", 0.0, a0["dT"], "K")
    met(h3[5], "Xung khi kêu ù (PZEM)", kc["P_lr"] + kc["ai"]["P_q"], a0["P"], "W", 0)
    st.caption("Công suất TB: trung bình theo chu kỳ kêu ù – OLP ngắt (quạt hai dàn + xung khóa rôto). Dấu hiệu: ΔT gió ≈ 0, "
               "T dàn lạnh ≈ T gió hồi, công suất nền chỉ bằng quạt, xen kẽ xung rất lớn vài chục giây. Chọn mức s < 1 (tụ yếu) "
               "để xem đồ thị lgP-h, điểm trạng thái, bảng dấu hiệu.")
    st.stop()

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
ai, ai0 = cam_bien_ai(kq, tt, ss.pt_q), cam_bien_ai(k0, tt_chuan, ss.pt_q)
st.markdown("**Cảm biến của bộ chẩn đoán AI** (ESP32: 3 × DS18B20 + PZEM-004T)" +
            (f" · gió vào dàn nóng {fmt(kq['t_gio_vao_dn'])} °C" if kq["t_gio_vao_dn"] - ss.pt_tn > 0.05 else ""))
h3 = st.columns(6)
met(h3[0], "T gió hồi", ai["hoi"], ai0["hoi"], "°C")
met(h3[1], "T gió cấp", ai["cap"], ai0["cap"], "°C")
met(h3[2], "T dàn lạnh", ai["dan"], ai0["dan"], "°C")
met(h3[3], "Công suất điện (PZEM)", ai["P"], ai0["P"], "W", 0)
met(h3[4], "ΔT gió hồi − cấp", ai["dT"], ai0["dT"], "K")
met(h3[5], "Chỉ số làm lạnh ΔT/P", ai["dTP"], ai0["dTP"], "K/kW")
st.caption("Số nhỏ dưới mỗi thông số: chênh lệch so với máy chuẩn (cùng điều kiện vận hành, thiết bị không sự cố). "
           "Áp suất theo bar (dư).")

canh_bao = []
if kq["vuot"]:
    canh_bao.append(("e", "Điều kiện vượt miền tính của mô hình (áp suất ngưng tụ quá cao) – giá trị là giới hạn, chỉ xem xu hướng. "
                          "Thực tế OLP sẽ ngắt máy nén."))
if kq["SH"] < 0.5:
    canh_bao.append(("w", "Độ quá nhiệt ≈ 0: hơi hút ẩm, nguy cơ hút lỏng về máy nén (bình tách lỏng bảo vệ)."))
if kq["Te"] < -1:
    canh_bao.append(("w", "Nhiệt độ bay hơi dưới 0 °C: dàn lạnh có thể đóng tuyết – board mạch chống đóng băng ngắt máy nén."))
if kq["T2"] > 105:
    canh_bao.append(("w", f"Nhiệt độ đầu đẩy cao ({fmt(kq['T2'])} °C): dầu máy nén xuống cấp, OLP dễ tác động."))
for loai, nd in canh_bao:
    (st.error if loai == "e" else st.warning)(nd, icon="🚨" if loai == "e" else "⚠️")

t_lg, t_dt, t_ss, t_om, t_dh, t_rm, t_mh = st.tabs(
    ["📈 Đồ thị lgP-h", "📋 Điểm trạng thái", "⚖️ So sánh với máy chuẩn", "🧪 Đặc tính ống mao theo tải",
     "🔍 Dấu hiệu nhận biết sự cố", "🎛️ Remote và board mạch", "ℹ️ Về mô hình"])

dtt = diem_trang_thai(fl, kq["Te"], kq["Tc"], {"1": kq["h1"], "2": kq["h2"], "3": kq["h3"], "4": kq["h4"]})

with t_lg:
    vh, vp = vom_bao_hoa(fl)
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=vh, y=vp, mode="lines", line=dict(color="#495057", width=1.6),
                             name="Đường bão hòa x = 0 / x = 1", hoverinfo="skip"))

    def bh(P, Q):
        """Điểm bão hòa (h kJ/kg, t °C) tại áp suất P (Pa)."""
        return (CP.PropsSI("H", "P", P, "Q", Q, fl) / 1000, CP.PropsSI("T", "P", P, "Q", Q, fl) - 273.15)

    def doan(h, p, ten, mau, rong=3, dut=None):
        fig.add_trace(go.Scatter(x=h, y=p, mode="lines", name=ten, hoverinfo="skip",
                                 line=dict(color=mau, width=rong, dash=dut)))

    b0e, b0c = Pe0 / 1e5, Pc0 / 1e5
    doan([k0["h1"], k0["h2"], k0["h3"], k0["h4"], k0["h1"]], [b0e, b0c, b0c, b0e, b0e],
         "Chu trình máy chuẩn (đối chiếu)", "#adb5bd", 2, "dash")

    b_e, b_c = Pe / 1e5, Pc / 1e5
    h1_, h2_, h3_, h4_ = kq["h1"], kq["h2"], kq["h3"], kq["h4"]
    h1p, _ = bh(Pe, 1)            # 1': hơi bão hòa khô ở Po
    h2p, _ = bh(Pc, 1)            # 2': hơi bão hòa khô ở Pk
    h3p, _ = bh(Pc, 0)            # 3': lỏng bão hòa ở Pk
    co_qn = kq["SH"] > 0.2
    co_ql = kq["SC"] > 0.2 and kq["x3"] <= 0
    doan([h1_, h2_], [b_e, b_c], "Nén 1–2", "#212529", 3)
    doan([h2_, h2p], [b_c, b_c], "Làm mát hơi quá nhiệt 2–2'", "#e74c3c", 4)
    doan([h2p, h3p if co_ql else h3_], [b_c, b_c], "Ngưng tụ 2'–3'" if co_ql else "Ngưng tụ 2'–3", "#c0392b", 4)
    doan([h3_, h4_], [b_c, b_e], "Tiết lưu qua ống mao 3–4", "#212529", 3)
    doan([h4_, h1p if co_qn else h1_], [b_e, b_e], "Bay hơi 4–1'" if co_qn else "Bay hơi 4–1", "#2471a3", 4)
    if co_ql:
        doan([h3p, h3p], [b_c, b_e], "Tiết lưu khi không quá lạnh 3'–4'", "#95a5a6", 2, "dot")
        doan([h3p, h3_], [b_c, b_c], "Quá lạnh 3'–3", "#8e44ad", 9)
    if co_qn:
        doan([h1p, h1_], [b_e, b_e], "Quá nhiệt 1'–1", "#16a085", 9)
    ref = [("1'", h1p, b_e, "bottom left", co_qn), ("2'", h2p, b_c, "top center", True),
           ("3'", h3p, b_c, "top right", co_ql), ("4'", h3p, b_e, "bottom right", co_ql)]
    ref = [r for r in ref if r[4]]
    fig.add_trace(go.Scatter(
        x=[r[1] for r in ref], y=[r[2] for r in ref], mode="markers+text", text=[r[0] for r in ref],
        textposition=[r[3] for r in ref], textfont=dict(color="#e67700", size=12), marker=dict(color="orange", size=9),
        name="Điểm bão hòa (')", hovertemplate="Điểm %{text}<br>h = %{x:.1f} kJ/kg<br>P = %{y:.2f} bar<extra></extra>"))
    VI_TRI = {"1": "Hơi hút vào máy nén", "2": "Hơi đầu đẩy máy nén", "3": "Lỏng vào ống mao (sau phin lọc)",
              "4": "Ra ống mao (vào dàn lạnh)"}
    vt_chu = {"1": "bottom right", "2": "top right", "3": "top left", "4": "bottom left"}
    for n in "1234":
        pt = dtt[n]
        x_txt = "—" if pt["x"] is None else f"{pt['x']:.3f}"
        fig.add_trace(go.Scatter(
            x=[pt["h"]], y=[pt["P"] / 1e5], mode="markers+text", text=[f"<b>{n}</b><br>{pt['T']:.1f} °C"],
            textposition=vt_chu[n], textfont=dict(size=12, color="#495057"),
            marker=dict(color="darkred", size=12, line=dict(width=1, color="white")),
            hovertext=(f"<b>Điểm {n} – {VI_TRI[n]}</b><br>t = {pt['T']:.1f} °C<br>P = {pt['P'] / 1e5:.2f} bar"
                       f"<br>h = {pt['h']:.1f} kJ/kg<br>s = {pt['s']:.4f} kJ/kg.K<br>x = {x_txt}"),
            hoverinfo="text", showlegend=False))
    chu_thich = []
    if co_qn:
        chu_thich.append(((h1p + h1_) / 2, b_e, 0.07, -0.20, "<b>Quá nhiệt</b>"
                          f"<br>SH = {kq['SH']:.1f} K<br>q<sub>qn</sub> = {h1_ - h1p:.1f} kJ/kg", "#16a085"))
    else:
        chu_thich.append((h1_, b_e, 0.07, -0.20, "<b>1 – Hơi hút</b>"
                          + (f"<br>Hơi ẩm x = {kq['x1']:.3f}" if kq["SH"] < 0 else "<br>SH ≈ 0 K"), "#16a085"))
    if co_ql:
        chu_thich.append(((h3p + h3_) / 2, b_c, -0.13, 0.18, "<b>Quá lạnh</b>"
                          f"<br>SC = {kq['SC']:.1f} K<br>Δq0 = {h3p - h3_:.1f} kJ/kg", "#8e44ad"))
    else:
        chu_thich.append((h3_, b_c, -0.13, 0.18, "<b>3 – Vào ống mao</b>"
                          + (f"<br>Có bọt, x = {kq['x3']:.2f}" if kq["x3"] > 0 else "<br>SC ≈ 0 K"), "#8e44ad"))
    chu_thich.append((h2_, b_c, -0.02, 0.20, "<b>2 – Đầu đẩy</b>"
                      f"<br>t2 = {dtt['2']['T']:.1f} °C<br>l = h2 − h1 = {h2_ - h1_:.1f} kJ/kg", "#212529"))
    chu_thich.append((h4_, b_e, 0.10, -0.20, "<b>4 – Ra ống mao</b>"
                      f"<br>x4 = {max(kq['x4'], 0):.3f}<br>q0 = h1 − h4 = {h1_ - h4_:.1f} kJ/kg", "#2471a3"))
    h_lo = min(h4_, k0["h4"]) - 70
    h_hi = max(h2_, k0["h2"]) + 70
    p_lo = min(Pe, Pe0) / 1e5 * 0.35
    p_hi = max(max(vp) * 1.5, max(Pc, Pc0) / 1e5 * 1.6)
    y_lo, y_hi = np.log10(p_lo), np.log10(p_hi)
    sx, sy = h_hi - h_lo, y_hi - y_lo
    for x, yb, fx, fy, txt, mau in chu_thich:
        y = np.log10(yb)
        bx = min(max(x + fx * sx, h_lo + 0.10 * sx), h_hi - 0.10 * sx)
        by = min(max(y + fy * sy, y_lo + 0.10 * sy), y_hi - 0.10 * sy)
        fig.add_annotation(x=x, y=y, ax=bx, ay=by, axref="x", ayref="y", text=txt, align="center",
                           showarrow=True, arrowhead=0, arrowwidth=1.3, arrowcolor=mau,
                           font=dict(color=mau, size=12), bgcolor="rgba(255,255,255,0.93)",
                           bordercolor=mau, borderwidth=1.2, borderpad=4)
    ticks = [t for t in (0.5, 1, 2, 3, 5, 7, 10, 15, 20, 30, 50, 70, 100) if p_lo <= t <= p_hi]
    fig.update_yaxes(type="log", title="Áp suất tuyệt đối P (bar) – thang log", tickvals=ticks, range=[y_lo, y_hi],
                     gridcolor="#e9ecef")
    fig.update_xaxes(title="Entanpi h (kJ/kg)", range=[h_lo, h_hi], gridcolor="#e9ecef")
    fig.update_layout(height=640, template="plotly_white", margin=dict(l=10, r=10, t=50, b=10),
                      title=f"Đồ thị lgP-h – {moi_chat} – máy Non-Inverter tiết lưu ống mao",
                      legend=dict(orientation="h", y=-0.13, font=dict(size=11)))
    st.plotly_chart(fig, width="stretch")
    st.caption("Điểm 1' – hơi bão hòa khô ở Po (bắt đầu quá nhiệt) · 2' – hơi bão hòa khô ở Pk (bắt đầu ngưng tụ) · "
               "3' – lỏng bão hòa ở Pk (bắt đầu quá lạnh) · 4' – sau tiết lưu nếu không quá lạnh. "
               "Rê chuột vào điểm để xem t, P, h, s, x.")

with t_dt:
    ten_diem = {"1": "1 – Đầu hút máy nén", "2": "2 – Đầu đẩy máy nén", "3": "3 – Vào ống mao (sau phin lọc)",
                "4": "4 – Ra ống mao (vào dàn lạnh)"}
    st.dataframe(pd.DataFrame([{"Điểm": ten_diem[k], "t (°C)": round(v["T"], 1), "P tuyệt đối (MPa)": round(v["P"] / 1e6, 3),
                                "P (bar dư)": round(doi_ap(v["P"]), SO_LE), "h (kJ/kg)": round(v["h"], 1),
                                "s (kJ/kg.K)": round(v["s"], 4), "Độ khô x": "—" if v["x"] is None else fmt(v["x"], 3)}
                               for k, v in dtt.items()]), hide_index=True, width="stretch")
    c = st.columns(4)
    c[0].metric("q₀ = h₁ – h₄", f"{fmt(kq['h1'] - kq['h4'])} kJ/kg")
    c[1].metric("l = h₂ – h₁", f"{fmt(kq['h2'] - kq['h1'])} kJ/kg")
    c[2].metric("qk = h₂ – h₃", f"{fmt(kq['h2'] - kq['h3'])} kJ/kg")
    c[3].metric("Tỉ số nén Pk/Po", fmt(Pc / Pe, 2))
    st.caption(f"Lưu lượng môi chất {fmt(kq['m'] * 3600)} kg/h · Qo = m·q₀ = {fmt(kq['Qo'], 2)} kW · "
               f"Qk = m·qk = {fmt(kq['Qk'], 2)} kW.")

with t_ss:
    def dong(ten, v, v0, dv, nguong, n=1):
        d = v - v0
        xu = "≈" if abs(d) < nguong else ("↑" if d > 0 else "↓")
        if abs(d) >= 3 * nguong:
            xu *= 2
        return {"Thông số": ten, "Chuẩn": fmt(v0, n), "Hiện tại": fmt(v, n),
                "Chênh lệch": f"{'+' if d >= 0 else ''}{fmt(d, n)}", "Đơn vị": dv, "Xu hướng": xu}
    bang = [
        dong("Áp suất hút Po", doi_ap(Pe), doi_ap(Pe0), DV, abs(doi_ap(Pe0)) * 0.05 + 1e-9, SO_LE),
        dong("Áp suất đẩy Pk", doi_ap(Pc), doi_ap(Pc0), DV, abs(doi_ap(Pc0)) * 0.04 + 1e-9, SO_LE),
        dong("Nhiệt độ bay hơi to", kq["Te"], k0["Te"], "°C", 1.0),
        dong("Nhiệt độ ngưng tụ tk", kq["Tc"], k0["Tc"], "°C", 1.5),
        dong("Độ quá nhiệt SH", kq["SH"], k0["SH"], "K", 1.5),
        dong("Độ quá lạnh SC", kq["SC"], k0["SC"], "K", 1.5),
        dong("Nhiệt độ đầu đẩy", kq["T2"], k0["T2"], "°C", 4.0),
        dong("Dòng điện máy nén", kq["I"], k0["I"], "A", 0.25),
        dong("Nhiệt độ gió cấp", kq["t_cap"], k0["t_cap"], "°C", 1.0),
        dong("Năng suất lạnh Qo", kq["Qo"], k0["Qo"], "kW", 0.15, 2),
        dong("Hệ số lạnh COP", kq["COP"], k0["COP"], "", 0.15, 2),
        dong("Lưu lượng môi chất", kq["m"] * 3600, k0["m"] * 3600, "kg/h", 2.0),
    ]
    st.dataframe(pd.DataFrame(bang), hide_index=True, width="stretch", height=36 * (len(bang) + 1) + 4)
    st.caption("Máy chuẩn: cùng môi chất, công suất, nhiệt độ gió hồi, ngoài trời, tốc độ quạt dàn lạnh; thiết bị sạch, quạt bình thường, "
               "lượng gas nạp và ống mao đúng định mức. ↑↑/↓↓: chênh lệch lớn.")

with t_om:
    st.markdown("Ống mao có **tiết diện cố định** – không tự điều chỉnh lưu lượng như van tiết lưu nhiệt (TXV) hay van điện tử (EEV). "
                "Lưu lượng qua ống mao gần như chỉ phụ thuộc áp suất ngưng tụ và độ quá lạnh môi chất vào ống, còn lưu lượng máy nén "
                "phụ thuộc áp suất hút. Vì vậy khi **tải nhiệt thay đổi**, độ quá nhiệt thay đổi theo:")
    c = st.columns(2)
    tn_xem = c[0].select_slider("Nhiệt độ ngoài trời (°C)", LUOI_TN, value=35.0 if 35.0 in LUOI_TN else LUOI_TN[len(LUOI_TN) // 2])
    so_sanh = c[1].toggle("So sánh với máy chuẩn (nét đứt)", value=tt != tt_chuan)
    j = LUOI_TN.index(tn_xem)
    NP, NN = len(LUOI_TP), len(LUOI_TN)
    luoi0 = lay_luoi(moi_chat, cong_suat, tt_chuan) if so_sanh else None
    MAU_Q = {"thap": "#74c0fc", "vua": "#4c8dff", "cao": "#1c3d8f", "turbo": "#7048e8"}
    cot = st.columns(2)
    for o, (truong, ten, dv) in zip([cot[0], cot[1], cot[0], cot[1]],
                                    [("SH", "Độ quá nhiệt SH", "K"), ("Te", "Nhiệt độ bay hơi to", "°C"),
                                     ("Qo", "Năng suất lạnh Qo", "kW"), ("I", "Dòng điện máy nén", "A")]):
        f = go.Figure()
        for q in LUOI_Q:
            s0 = (LUOI_GIO.index(QUAT_LANH[q]) * NN + j) * NP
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

with t_dh:
    st.markdown("**Dấu hiệu của 7 tình trạng – 5 nhóm triệu chứng** (0 – 5 giống app MophongACInverterforAI và dự án AI chẩn đoán; "
                "6 – tụ máy nén bổ sung). Bảng tính trực tiếp bằng mô hình ở **điều kiện vận hành đang đặt**, mỗi nguyên nhân ở mức "
                "nặng nhất (s = 1), tụ máy nén thêm mức yếu s = 0,8; tụ hỏng: dòng điện là dòng khóa rôto, công suất là trung bình "
                "theo chu kỳ kêu ù – OLP ngắt; "
                "số trong ngoặc: chênh lệch so với máy bình thường. Áp thấp đo tại cửa nạp van 3 ngả, dòng điện bằng ampe kìm.")
    _hang, _k0 = [], None
    for _L in sa.LOP:
        for _B in (_L["bien_the"] or [None]):
            for _s in ([0.8, 1.0] if _L["ma"] == "tu_may_nen" else [1.0]):
                _sc = sa.su_co(_L["ma"], _B["ma"] if _B else None, _s)
                _tt = TinhTrang(**_sc)
                if sa.tu_hong(_sc):                 # máy nén không khởi động: áp cân bằng, dòng khóa rôto
                    _kc = khong_chay(ss.pt_tp, ss.pt_tn, ss.pt_q, _tt)
                    _v = dict(Po=_kc["Po"], Pk=_kc["Po"], to=_kc["Teq"], tk=_kc["Teq"], SH=0.0, SC=0.0, TD=ss.pt_tn + 3,
                              I=_kc["I_lr"], **{k: _kc["ai"][k] for k in ("cap", "dan", "P", "dT", "dTP")})
                    _hang.append((_L, dict(_B, ten="Tụ máy nén hỏng – hở mạch (máy nén kêu ù, không quay)"), _v, False))
                    continue
                try:
                    _k = giai(moi_chat, cong_suat, ss.pt_tp, ss.pt_tn, ss.pt_q, _tt)
                except ValueError:
                    continue
                _a = cam_bien_ai(_k, _tt, ss.pt_q)
                _v = dict(Po=doi_ap(may.mc.p_sat(_k["Te"])), Pk=doi_ap(may.mc.p_sat(_k["Tc"])), to=_k["Te"], tk=_k["Tc"],
                          SH=_k["SH"], SC=_k["SC"], TD=_k["T2"], I=_k["I"],
                          cap=_a["cap"], dan=_a["dan"], P=_a["P"], dT=_a["dT"], dTP=_a["dTP"])
                if _k0 is None:
                    _k0 = _v
                _B2 = _B if _s >= 1 else dict(_B, ten=f"Tụ máy nén yếu – mất {sa.gia_tri(_L['ma'], _B['ma'], _s):.0f} % điện dung (s = 0,8)")
                _hang.append((_L, _B2, _v, _k["vuot"]))
    _cot = [("Po", f"Áp hút ({DV})", SO_LE), ("Pk", f"Áp đẩy ({DV})", SO_LE), ("to", "to (°C)", 1), ("tk", "tk (°C)", 1),
            ("SH", "SH (K)", 1), ("SC", "SC (K)", 1), ("TD", "TD (°C)", 0), ("I", "Dòng (A)", 1),
            ("cap", "AI · T gió cấp (°C)", 1), ("dan", "AI · T dàn lạnh (°C)", 1), ("P", "AI · Công suất (W)", 0),
            ("dT", "AI · ΔT gió (K)", 1), ("dTP", "AI · ΔT/P (K/kW)", 1)]

    def _o(v, v0, n, goc):
        return fmt(v, n) if goc else f"{fmt(v, n)} ({'+' if v - v0 >= 0 else '−'}{fmt(abs(v - v0), n)})"

    st.dataframe(pd.DataFrame([{"Tình trạng": f"{sa.MA_LOP.index(L['ma'])}. {L['ten'].split(' (')[0]}",
                                "Nguyên nhân (s = 1)": (B["ten"].split(" (")[0] if B else "–") + (" ⚠" if vu else ""),
                                "Nhóm triệu chứng": sa.NHOM[L["nhom"]],
                                **{ten: _o(v[k], _k0[k], n, B is None) for k, ten, n in _cot}} for L, B, v, vu in _hang]),
                 hide_index=True, width="stretch")
    if any(vu for *_, vu in _hang):
        st.caption("⚠ Vượt miền tính của mô hình (áp suất ngưng tụ quá cao) – thực tế OLP ngắt máy nén; chỉ xem xu hướng.")
    st.markdown("""
**Phân biệt bằng 4 cảm biến của bộ chẩn đoán** (T gió hồi, T gió cấp, T dàn lạnh, công suất điện):
- **Nhóm Thiếu lưu lượng môi chất** (thiếu gas, nghẹt tiết lưu): dàn lạnh thiếu môi chất – năng suất lạnh giảm, **ΔT gió nhỏ**,
  T dàn lạnh thấp, công suất điện giảm, chỉ số ΔT/P giảm. Hai nguyên nhân rất giống nhau trên 4 cảm biến; phân biệt bằng đồng hồ và
  tay: thiếu gas có **SC ≈ 0**, áp đẩy giảm; nghẹt ống mao / phin lọc có **SC cao** (gas dồn về dàn nóng), áp đẩy không giảm, chỗ nghẹt
  (phin lọc, đầu vào ống mao) lạnh, đọng sương.
- **Nhóm Thiếu gió dàn lạnh** (lưới lọc bẩn; dàn trao đổi nhiệt dàn lạnh bẩn; quạt lồng sóc bẩn; quạt dàn lạnh yếu do tụ quạt yếu,
  động cơ quạt hỏng): cả bốn làm **lưu lượng gió qua dàn lạnh giảm** nên trao đổi nhiệt giữa gas và gió giảm (dàn bẩn còn giảm thêm
  hệ số truyền nhiệt do lớp bụi): **T dàn lạnh thấp**, **T gió cấp thấp**, ΔT gió lớn dù năng suất lạnh giảm; độ quá nhiệt về 0 – nguy cơ
  hút lỏng. Mức nặng làm **dàn lạnh đóng băng**: băng bám bít khe cánh, gió giảm tiếp, to giảm tiếp → bo mạch ngắt máy nén chống đóng
  băng (giống thiếu gas nặng). Bốn nguyên nhân cho dấu hiệu như nhau trên 4 cảm biến; phân biệt tại chỗ: lưới lọc, lồng sóc nhìn thấy
  bụi; quạt yếu – **tốc độ quạt thấp** (lồng sóc bẩn: quạt đủ vòng quay nhưng gió yếu); dàn bẩn – khe cánh bám bụi, màng nhầy.
- **Nhóm Áp suất ngưng tụ cao** (dàn nóng bẩn; quạt dàn nóng yếu do tụ quạt yếu; quạt dàn nóng hỏng – động cơ kẹt bạc đạn, cháy
  cuộn dây, gãy cánh, nặng nhất là không quay; quẩn gió nóng; dư gas): **tk, áp đẩy tăng → công suất điện tăng**.
  Giải nhiệt kém: công suất tăng rõ, ΔT/P giảm; chênh lệch tk – gió vào dàn nóng lớn (bẩn, quạt yếu) hoặc gió vào dàn nóng nóng hơn
  ngoài trời (quẩn gió – đo ở cửa gió vào dàn nóng). Dư gas: công suất tăng ít hơn, **SC cao**, độ quá nhiệt về 0 (ống hút lạnh, đọng sương).
- **Nhóm Lỗi điện máy nén** (tụ máy nén): **tụ yếu** – nhiệt độ, áp suất gần như máy chuẩn nhưng **dòng điện, công suất tăng**
  (hệ số công suất, hiệu suất động cơ giảm), ΔT/P giảm nhẹ, máy nén nóng hơn, OLP dễ ngắt khi tải nặng; phân biệt với nhóm áp suất
  ngưng tụ cao bằng áp đẩy, tk bình thường. **Tụ hỏng** – máy nén không quay: ΔT gió ≈ 0, công suất nền chỉ bằng quạt, xen kẽ
  **xung rất lớn** (dòng khóa rôto) vài chục giây rồi OLP ngắt vài phút – đo điện dung tụ để kết luận.

Máy mono không đổi tốc độ máy nén nên **lần kiểm tra chuẩn** của bộ chẩn đoán (làm lạnh, đặt 18 °C, quạt cao, 30 phút) giữ máy nén
chạy liên tục, lưu lượng gió biết trước. Mô phỏng lại ở chế độ ⏱️ theo thời gian: remote COOL, 18 °C, quạt cao; đọc nhóm «AI ·» ở
bảng chỉ số sau phút 20. Khác máy Inverter: máy Non-Inverter tự chạy – dừng theo thermostat, nên khi phòng đã đạt nhiệt độ đặt
các cảm biến dao động theo chu kỳ đóng ngắt – chỉ đọc khi máy nén đã chạy liên tục.""")
    st.caption("Ở trạng thái xác lập, T gió cấp tính theo toàn bộ năng suất lạnh (chưa tách ẩn nhiệt ngưng ẩm) nên ΔT gió lớn hơn "
               "chế độ theo thời gian (có mô hình ẩm phòng). Dùng bảng để so sánh xu hướng giữa các tình trạng.")

with t_rm:
    bang_remote()
    board_mach()

with t_mh:
    st.markdown(f"""
**Cấu trúc:** máy nén rôto 1 pha tốc độ cố định (2880 v/ph, lưới 50 Hz) – dàn ngưng giải nhiệt gió, quạt hướng trục 1 tốc độ – phin lọc –
**ống mao** Ø{fmt(may.ong_mao[0])} mm × {may.ong_mao[1]} mm (tham khảo) – ống nhỏ dẫn môi chất hạ áp vào dàn lạnh – dàn bay hơi, quạt
lồng sóc 3 tốc độ – ống lớn dẫn hơi hút về van 3 ngả – bình tách lỏng – máy nén. Ống mao đặt ở dàn nóng nên **ống nhỏ nối hai dàn chứa
môi chất hạ áp, lạnh** (cần bọc cách nhiệt cả hai ống).

**Hai tầng mô hình:**
1. *Trạng thái xác lập* (Python): giải đồng thời 3 phương trình cân bằng – lưu lượng máy nén = lưu lượng ống mao; năng suất lạnh phía
   môi chất = nhiệt nhận từ không khí (ε-NTU); nhiệt thải phía môi chất = nhiệt thải ra không khí – tìm **to, tk, độ quá nhiệt**; phân
   bố gas nạp giữa hai dàn quyết định độ quá lạnh. Lập bảng {len(LUOI_TP)} × {len(LUOI_TN)} × {len(LUOI_GIO)} điểm theo nhiệt độ gió hồi,
   ngoài trời và lưu lượng gió dàn lạnh (4 tốc độ quạt + 3 mức gió rất thấp khi băng bám).
2. *Theo thời gian* (trình duyệt): remote, board mạch, OLP, quá độ áp suất khi khởi động (≈ 1–2 phút) và cân bằng áp suất qua ống mao khi
   dừng (≈ 2–3 phút), phòng 2 nút nhiệt (không khí, kết cấu) + ẩm; dàn lạnh tách nhiệt hiện – ẩn theo điểm sương thiết bị.
   **Băng bám dàn lạnh:** khi to < 1 °C, nước ngưng trên phần dàn dưới 0 °C đóng băng (to ≤ −2 °C: cả dàn); băng bít khe cánh làm gió giảm
   (bít kín: gió còn 15 %, ≈ 0,18 kg băng/kW năng suất lạnh) nên to giảm tiếp; băng tan khi dàn ấm lên (máy nén nghỉ, quạt vẫn chạy) –
   cảm biến TH dàn giữ ≈ 0 °C đến khi tan hết. Lưu lượng gió dàn lạnh (cùng tốc độ quạt; quạt lồng sóc có đặc tính dốc nên bẩn nặng
   làm gió tụt nhanh): lưới lọc bẩn 50 % còn 71 %, 80 % còn 42 %, 100 % còn 15 %; dàn lạnh bẩn 50 % còn 76 %, 100 % còn 30 % (thêm
   hệ số truyền nhiệt giảm 40 % do lớp bụi); lồng sóc bẩn 50 % còn 74 %, 100 % còn 30 %; quạt yếu: gió tỉ lệ tốc độ quạt, điện năng
   quạt ∝ tốc độ³ (gió nghẽn ở cùng tốc độ thì quạt tốn ít điện hơn).
   **Nguyên nhân dàn lạnh bám tuyết, đóng băng** (kiểm tra trên mô hình máy R32 12.000 BTU/h): thiếu gió dàn lạnh – lưới lọc, dàn lạnh,
   lồng sóc bẩn 60 – 80 %, quạt dàn lạnh còn 40 – 60 % tốc độ: đóng băng khi tải nhỏ (đêm mát 24 – 26 °C, đặt 16 °C); lưới lọc, dàn
   lạnh bẩn 100 % hoặc quạt còn 20 % tốc độ: đóng băng cả khi trời nắng 35 °C (lồng sóc bẩn 100 %: chỉ khi trời mát); thiếu gas
   (thiếu 25 %: đóng băng khi trời mát, thiếu 35 %: cả khi trời nắng); nghẹt ống mao, phin lọc (40 %: bám tuyết, từ 60 %: đóng băng
   cả khi trời nắng); vận hành – đặt nhiệt độ quá thấp, quạt thấp, đêm mát, phòng nhỏ (máy tốt cũng đóng băng sau ≈ 1,5 giờ ở 26 °C
   ngoài trời, đặt 16 °C, quạt thấp). Không gây đóng băng: dàn nóng bẩn, quạt dàn nóng yếu – hỏng (áp cao, OLP ngắt), dư gas.
   Chế độ Auto: phòng {PHONG_MD['dien_tich']} m², {PHONG_MD['so_nguoi']} người, cách nhiệt trung bình, ngoài trời {fmt(PHONG_MD['tn_max'])} °C;
   nhiệt độ gió vào dàn nóng chỉnh trên thanh công cụ (chỉ dàn nóng nhận, tải nhiệt phòng vẫn theo ngoài trời);
   Chế độ Manual: nhiệt độ gió vào dàn nóng và gió vào dàn lạnh giữ cố định theo giá trị đặt.

**Hiệu chỉnh tại điểm định mức:** to = {fmt(TE_DM)} °C, tk = {fmt(TC_DM)} °C, SH = {fmt(SH_DM)} K, SC = {fmt(SC_DM)} K, gió hồi
{fmt(T_PHONG_DM)} °C, ngoài trời {fmt(T_NGOAI_DM)} °C, quạt cao. Với {moi_chat} {fmt(cong_suat, 0)} BTU/h: thể tích quét
**{fmt(may.Vd * 1e6)} cm³/vòng**, dòng điện định mức **{fmt(may.I_dm)} A**, công suất điện **{fmt(may.W_dm, 2)} kW**, lưu lượng gió dàn lạnh
(cao) **{fmt(may.V_lanh * 3600, 0)} m³/h**.

**Ống mao:** dòng chảy tới hạn – lưu lượng m = K·√ρ₃·Pk^0,15·(1 + 0,012·SC)·(1 − 0,3·Po/Pk): phụ thuộc chủ yếu độ quá lạnh môi chất
vào ống, ít phụ thuộc áp suất; giảm mạnh khi môi chất vào ống có bọt hơi; K tỉ lệ nghịch √(chiều dài) và giảm theo mức nghẹt.

**Máy nén rôto:** hiệu suất thể tích ηv = 1,11 − 0,075·PR (0,90 ở tỉ số nén 2,8), hiệu suất nén đoạn nhiệt ηis = 0,80 − 0,03·(PR − 3,3)²;
**dàn lạnh ướt:** tỉ số ẩn/hiện nhiệt tính theo độ chứa hơi của gió hồi (27 °C khô / 19 °C ướt ≈ 47 %) và điểm sương thiết bị to + 3 K –
dàn lạnh ấm lên thì ẩn nhiệt giảm, năng suất lạnh tổng giảm theo.

**Hiệu chỉnh, đối chiếu số liệu (12/2026), máy R32 12.000 BTU/h ở 27/35 °C:**

| Đại lượng | Mô hình | Số liệu đối chiếu |
|---|---|---|
| Công suất điện cả máy, EER | 1,06 kW · 3,32 | Panasonic CS-PN12WKH (Non-Inverter R32): 1,07 kW · 3,29 |
| Dòng điện cả máy | ≈ 5,0 A (220 V) | 4,8 A (230 V) |
| Lưu lượng gió dàn lạnh | 696 m³/h | 11,3 – 11,6 m³/ph (680 – 700 m³/h) |
| Mỗi 1 K ngoài trời: năng suất / điện cả máy | −0,65 % / +1,6 % | −0,9 % / +1,4 % (Setyawan và cs., máy R32 2,64 kW) |
| Mỗi 1 K ngoài trời: áp hút / áp đẩy | +0,055 / +0,61 bar | +0,060 / +0,53 bar |
| Nhiệt độ đầu đẩy, ngoài trời 36 °C (máy 9.000 BTU/h) | 94 °C | ≈ 97 °C |
| Thiếu gas 20 % | năng suất −18 % | −22 % (Farzad & O'Neal 1988, máy ống mao) |
| Dư gas 20 % | năng suất ≈ 0, COP −14 % | năng suất −3 … −12 %, EER ≈ −12 % |

Tài liệu: CoolProp (Bell và cs., 2014) – tính chất môi chất; Incropera – ε-NTU; Choi, Kim & Kim (2003) – lưu lượng ống mao;
Setyawan và cs. (IIETA) – máy R32 theo nhiệt độ ngoài trời; Farzad & O'Neal (1988, ESL-TR-88/07-01) – nạp gas máy ống mao;
Du, Domanski & Payne (2016, Applied Thermal Engineering 98) – ảnh hưởng sự cố theo kiểu tiết lưu; thông số kỹ thuật Panasonic,
Daikin; ASHRAE 55 – tiện nghi nhiệt; Stam (1999) – stable fluids. Hệ số tụ máy nén (dòng +18 % khi mất 40 % điện dung),
dòng khóa rôto 5,5 × định mức, OLP ngắt 115 °C / đóng 70 °C là ước lượng, chưa đối chiếu số đo.

**Danh mục hư hỏng (0 – 5 giống app MophongACInverterforAI, dự án AI chẩn đoán AGVC_ChanDoanAC_MLP; 6 – tụ máy nén bổ sung):** 7 tình trạng – 5 nhóm triệu chứng; mỗi nguyên nhân có mức độ s ∈ [0, 1], giá trị thông số nội suy tuyến tính giữa các mức (x = s·(n − 1)). Thiếu gas 100 → 50 % · nghẹt tiết lưu (ống mao, phin lọc) 0 → 80 % · lưới lọc bẩn 0 → 100 % · dàn lạnh bẩn 0 → 100 % · quạt lồng sóc bẩn 0 → 100 % · quạt dàn lạnh yếu (tụ quạt, động cơ) 100 → 10 % tốc độ · dàn nóng bẩn 0 → 80 % · quạt dàn nóng yếu do tụ 100 → 55 % tốc độ · quạt dàn nóng hỏng 100 → 0 % (không quay) · quẩn gió nóng 0 → {sa.DT_QUAN_GIO:.0f} K · dư gas 100 → 120 % · tụ máy nén mất 10 → 40 % điện dung (tụ yếu: dòng điện tăng ≈ 18 % ở 40 %), s = 1 hỏng – hở mạch (máy nén kêu ù, không khởi động, OLP ngắt – đóng lặp lại). Bỏ các hư hỏng ngoài phạm vi chẩn đoán của app gốc: máy nén suy giảm, ống mao sai chiều dài.

**🏠 Mô phỏng vận hành** (chế độ theo thời gian): mô hình dòng khí 2D mặt cắt đứng lấy từ app Mô phỏng tính nhiệt lượng – Navier–Stokes không nén, lưới 5 cm, lực nổi Boussinesq, dàn lạnh treo tường. Lưu lượng, nhiệt độ gió cấp, đảo gió lấy từ máy (quạt L – M – H – Turbo, quạt yếu, dàn lạnh bẩn, máy nén chạy – nghỉ); nguồn nhiệt theo tải của mô hình phòng (tường bao, mái – trần, người, thiết bị); nhiệt độ trung bình phòng bám theo mô phỏng chính. Số đo vùng làm việc: nhiệt độ, vận tốc, gió lùa, ΔT đầu – cổ chân (ASHRAE 55).

**Quẩn gió nóng:** một phần gió nóng thổi ra bị hút ngược vào dàn nóng (dàn nóng sát tường, bị che chắn, các dàn nóng thổi vào nhau). Máy mono chạy hết công suất hoặc dừng, nên khi máy nén chạy gió vào dàn nóng = ngoài trời + ΔT; máy nén dừng thì gió vào bằng ngoài trời. Phụ tải nhiệt của phòng vẫn theo nhiệt độ ngoài trời thật.

**Giả thiết đơn giản hóa:** bỏ qua tổn thất áp trên đường ống; quá độ dùng khâu quán tính bậc nhất; bỏ qua đóng tuyết làm giảm gió;
OLP mô phỏng bằng nhiệt độ đĩa lưỡng kim theo bình phương dòng điện và nhiệt độ đầu đẩy. Kết quả **đúng xu hướng, gần đúng về trị số**,
phục vụ giảng dạy và luyện chẩn đoán.""")
