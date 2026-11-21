"""
AGVC_MoPhongAC_Non_Inverter – MÔ PHỎNG HOẠT ĐỘNG MÁY ĐIỀU HÒA KHÔNG KHÍ NON-INVERTER (TIẾT LƯU ỐNG MAO) KÈM REMOTE
Tác giả: ThS. Lê Vĩnh Triều - Bộ môn Điện lạnh, Khoa Điện, Trường Cao đẳng nghề An Giang

Hai chế độ mô phỏng (bố cục giống app AGVC_MoPhongAC_Inverter):
  ⏱️ Theo thời gian (mặc định) – remote, bo mạch, phòng; Chế độ Auto (phòng tự diễn biến) / Manual (đặt điều kiện vận hành)
  📊 Trạng thái xác lập – mở bằng nút «📌 Phân tích trạng thái này»: lgP-h, điểm trạng thái, so sánh với máy chuẩn

Chạy:  streamlit run app.py
"""
import random
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
import CoolProp.CoolProp as CP

from core.mo_hinh import (MayMono, TinhTrang, KICH_BAN, MAC_DINH_SU_CO, GIOI_HAN, TEN_THONG_SO, MOI_CHAT,
                          QUAT_LANH, TEN_QUAT, LUOI_TP, LUOI_TN, LUOI_Q, LUOI_QTAY, TE_DM, TC_DM, SH_DM, SC_DM,
                          T_PHONG_DM, T_NGOAI_DM, diem_trang_thai)
from core.tinh_chat import vom_bao_hoa, P_ATM
from core import giao_dien as gd

TRUONG = "Trường Cao đẳng nghề An Giang"
DON_VI = "Khoa Điện – Bộ môn Điện lạnh"
TAC_GIA = "ThS. Lê Vĩnh Triều"
CHUC_VU = "Trưởng bộ môn Điện lạnh"
PHIEN_BAN = "2.0"
LOGO = Path(__file__).resolve().parent / "logo_truong.png"

st.set_page_config(page_title="AGVC – Mô phỏng AC Non-Inverter", layout="wide",
                   page_icon=str(LOGO) if LOGO.exists() else "❄️")
st.markdown("""<style>
  .block-container{padding-top:1.4rem;padding-bottom:1rem;}
  div[data-testid="stMetricValue"]{font-size:1.3rem;}
  div[data-testid="stMetricLabel"] p{font-size:.85rem;}
</style>""", unsafe_allow_html=True)

MONO = st.components.v2.component("agvc_mono", html="<div></div>", css=gd.CSS, js=gd.JS)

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


def fmt(v, n=1):
    return f"{v:,.{n}f}".replace(",", "X").replace(".", ",").replace("X", ".")


# --------------------------------------------------------------------------
MAC_DINH = dict(
    kich_ban="Vận hành bình thường", che_do_kt=False, dap_an=None, su_co_an={}, ket_qua_kt=None, reset=0,
    vi_sai=2.0, pt_tp=27.0, pt_tn=35.0, pt_q="cao", che_do_mp="thoi_gian", tg_bao="", tg_tay=None,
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
    """📌 Phân tích trạng thái này: chuyển trạng thái đang chạy sang trang trạng thái xác lập."""
    v = (ss.get("mono") or {}).get("chup") or {}
    if not v:
        return
    ss.pt_tp = float(np.clip(round(v.get("tp", 27) * 2) / 2, 14, 36))
    ss.pt_tn = float(np.clip(round(v.get("tn", 35) * 2) / 2, 18, 46))
    ss.pt_q = v.get("q", "cao") if v.get("q") in QUAT_LANH else "cao"
    tay = ""
    if v.get("tay") and not ss.che_do_kt:          # Chế độ Manual: chuyển độ bẩn hai dàn, quạt dàn nóng sang tình trạng thiết bị
        ss.ban_dan_lanh = float(np.clip(round(v.get("bl", 0)), 0, 100))
        ss.ban_dan_nong = float(np.clip(round(v.get("bn", 0)), 0, 100))
        ss.quat_nong = float(np.clip(round(min(v.get("qn", 100), ss.quat_nong)), 0, 100))
        tay = (f" Từ Chế độ Manual: bẩn dàn lạnh {ss.ban_dan_lanh:.0f} %, bẩn dàn nóng {ss.ban_dan_nong:.0f} %, "
               f"quạt dàn nóng {ss.quat_nong:.0f} % (ghi vào Tình trạng thiết bị ở thanh bên)"
               + (f"; quạt dàn lạnh đặt tay {v.get('ql_tay'):.0f} % – lấy mức gần nhất" if v.get("ql_tay") else "") + ".")
    ss.che_do_mp = "xac_lap"
    ss.tg_bao = (f"📌 Đã nhận trạng thái lúc **{v.get('gio', '')}** từ mô phỏng theo thời gian: gió hồi {fmt(ss.pt_tp)} °C, "
                 f"ngoài trời {fmt(ss.pt_tn)} °C, quạt dàn lạnh {TEN_QUAT.get(ss.pt_q, '')}"
                 + ("" if v.get("chay") else " (lúc đó máy nén không chạy – trang này tính giả định máy nén đang chạy)")
                 + "." + tay + " Bấm ⏱️ Quay lại mô phỏng theo thời gian để mô phỏng tiếp (mô phỏng bắt đầu lại từ đầu).")


def xu_ly_tay():
    """Chế độ Manual: trình duyệt yêu cầu bảng trạng thái tại (t gió vào, t ngoài trời, độ bẩn hai dàn, quạt dàn nóng)."""
    v = (ss.get("mono") or {}).get("tay") or {}
    if not v:
        return
    ss.tg_tay = None if v.get("tat") else tuple(round(float(v[k]) * 2) / 2 for k in ("tp", "tn", "bl", "bn", "qn"))


def ve_thoi_gian():
    ss.update(che_do_mp="thoi_gian", reset=ss.reset + 1)


# --------------------------------------------------------------------------
# Thanh bên
# --------------------------------------------------------------------------
sb = st.sidebar
with sb:
    st.markdown(f"<div style='text-align:center;font-size:0.78em;opacity:0.7'>Phiên bản {PHIEN_BAN} · "
                f"© 2026 {TAC_GIA} – {TRUONG}.<br>Bảo lưu mọi quyền.</div>", unsafe_allow_html=True)
    st.divider()

agvc_header('Mô phỏng hoạt động máy điều hòa không khí Non-Inverter',
            'Hoạt cảnh máy điều hòa Non-Inverter (mono) tiết lưu ống mao: máy nén rôto tốc độ cố định, quạt dàn nóng 1 tốc độ, quạt dàn lạnh 3 tốc độ, remote; chế độ theo thời gian và trạng thái xác lập, so sánh với máy chuẩn, kịch bản sự cố.')

sb.markdown("### ⚙️ Cấu hình hệ thống")
moi_chat = sb.selectbox("Môi chất lạnh", MOI_CHAT, index=0)
cong_suat = sb.selectbox("Năng suất lạnh định mức", [9000, 12000, 18000, 24000], index=1,
                         format_func=lambda v: f"{v:,} BTU/h ({v * 0.000293071:.1f} kW)".replace(",", "."))
don_vi = "bar"                           # áp suất hiển thị cố định bar (dư); đồng hồ ghi cả psi và bar
nen = sb.radio("Nền sơ đồ mô phỏng", ["trang", "den"], horizontal=True, key="nen_so_do",
               format_func=lambda v: "⬛ Đen" if v == "den" else "⬜ Trắng")
sb.slider("Vi sai thermostat (K)", 1.0, 3.0, step=0.5, key="vi_sai", format="%.1f",
          help="Bo mạch dàn lạnh ngắt máy nén khi phòng ≤ t đặt − vi sai/2, cho chạy lại khi phòng ≥ t đặt + vi sai/2 "
               "(sau trễ 3 phút).")

kt = ss.che_do_kt
XAC_LAP = ss.che_do_mp == "xac_lap"
if XAC_LAP:
    sb.markdown("### 🎛️ Điều kiện vận hành")
    sb.slider("Nhiệt độ gió hồi – trong phòng (°C)", 14.0, 36.0, step=0.5, key="pt_tp", format="%.1f")
    sb.slider("Nhiệt độ ngoài trời (°C)", 18.0, 46.0, step=0.5, key="pt_tn", format="%.1f")
    sb.selectbox("Tốc độ quạt dàn lạnh", LUOI_Q, key="pt_q", format_func=TEN_QUAT.get)
    sb.caption("Trang trạng thái xác lập tính giả định máy nén đang chạy ổn định ở điều kiện đã chọn.")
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
            "dòng điện máy nén, quạt, máy nén, nhiệt độ gió cấp… rồi chẩn đoán ở khung bên dưới.")
    sb.button("Thoát chế độ kiểm tra", on_click=thoat_kiem_tra, width="stretch")

# --------------------------------------------------------------------------
# Tính toán
# --------------------------------------------------------------------------
gia_tri = {**MAC_DINH_SU_CO, **ss.su_co_an} if kt else {k: float(ss[k]) for k in MAC_DINH_SU_CO}
tt = TinhTrang(**gia_tri)
tt_chuan = TinhTrang()
may = lay_may(moi_chat, cong_suat)
luoi = lay_luoi(moi_chat, cong_suat, tt)


def khung_chan_doan():
    if not kt:
        return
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
            st.caption("Đối chiếu thẻ «Dấu hiệu nhận biết sự cố» ở trang 📊 Trạng thái xác lập để rút kinh nghiệm.")


def bo_mach_remote():
    """Bảng phím remote và nguyên lý bo mạch dàn lạnh (dùng ở cả hai trang)."""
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


# ==========================================================================
# ⏱️ TRANG MÔ PHỎNG THEO THỜI GIAN (mặc định)
# ==========================================================================
if not XAC_LAP:
    phong = gd.thong_so_phong(**PHONG_MD)
    luoi_tay = None
    if ss.tg_tay:
        tp_, tn_, bl_, bn_, qn_ = ss.tg_tay
        hl = dict(ban_dan_lanh=max(gia_tri["ban_dan_lanh"], bl_) if kt else bl_,
                  ban_dan_nong=max(gia_tri["ban_dan_nong"], bn_) if kt else bn_,
                  quat_nong=min(gia_tri["quat_nong"], qn_))
        tt_tay = TinhTrang(**{**gia_tri, **hl})
        luoi_tay = dict(tp=tp_, tn=tn_, bl=bl_, bn=bn_, qn=qn_, f=LUOI_QTAY,
                        v=lay_luoi_tay(moi_chat, cong_suat, tp_, tn_, tt_tay),
                        sc=dict(ban_lanh=hl["ban_dan_lanh"], quat_nong=hl["quat_nong"]))
    st.caption("Bấm **ON/OFF** trên remote để bật máy. Máy nén tốc độ cố định chạy – dừng theo thermostat (có trễ bảo vệ 3 phút); "
               "quạt dàn nóng 1 tốc độ chạy cùng máy nén; quạt dàn lạnh 3 tốc độ (L – M – H, Auto, Turbo); tiết lưu bằng ống mao. "
               "Đổi tình trạng thiết bị ở thanh bên khi máy đang chạy để quan sát phản ứng của hệ thống. "
               "Chọn **Chế độ Manual – Đặt điều kiện vận hành** trên thanh công cụ của mô phỏng để tự đặt nhiệt độ ngoài trời và "
               "nhiệt độ gió vào dàn lạnh (giữ cố định).")
    MONO(key="mono", data=gd.du_lieu(may, luoi, phong, gia_tri, ss.vi_sai, kt, nen, don_vi, ss.reset, luoi_tay),
         on_chup_change=xu_ly_chup, on_tay_change=xu_ly_tay)
    khung_chan_doan()
    with st.expander("ℹ️ Remote, bo mạch điều khiển và mô hình theo thời gian", expanded=False):
        bo_mach_remote()
        st.markdown(f"""
**Chế độ Auto – Vận hành tự động** (mặc định): phòng {PHONG_MD['dien_tich']} m², {PHONG_MD['so_nguoi']} người, cách nhiệt trung bình,
ngoài trời {fmt(PHONG_MD['tn_max'])} °C, phòng ban đầu {fmt(PHONG_MD['t_dau'])} °C – {PHONG_MD['rh_dau']} %; nhiệt độ phòng tự diễn biến theo tải nhiệt.

**Chế độ Manual – Đặt điều kiện vận hành** (ô chọn trên thanh công cụ của mô phỏng): nhiệt độ ngoài trời (24 – 44 °C) và nhiệt độ
gió vào dàn lạnh – gió hồi (16 – 36 °C) giữ cố định theo thanh trượt, phòng không còn tự diễn biến; đặt độ bẩn dàn lạnh, dàn nóng
(0 – 100 %); quạt dàn lạnh Auto (remote, bo mạch) hoặc Manual 30 – 110 % (L ≈ 70 %, M ≈ 85 %, H = 100 %, Turbo ≈ 110 %); quạt dàn
nóng Auto (chạy cùng máy nén) hoặc Manual 0 – 100 %. Remote, thermostat, trễ 3 phút, OLP vẫn hoạt động như thường. Gió vào ≥ t đặt + vi sai/2: máy nén chạy liên tục; gió vào ≤ t đặt − vi sai/2: thermo-OFF.
Dùng để quan sát **đặc tính ống mao** – độ quá nhiệt, áp suất thay đổi theo tải (đổi gió vào, ngoài trời, tốc độ quạt) mà không
phải chờ phòng thay đổi.

**Sơ đồ cấp nguồn cục lạnh / 2** (nút phía trên khung sơ đồ): sơ đồ cấp nguồn cục lạnh – nguồn cấp ở dàn lạnh, RY1 đưa pha L qua dây 1 sang dàn nóng;
sơ đồ cấp nguồn cục nóng – nguồn cấp ở dàn nóng qua CB, dây 1 – 2 cấp điện cho dàn lạnh, RY1 đưa 220 V ra dây S điều khiển cuộn hút rơ-le dàn nóng,
tiếp điểm rơ-le dàn nóng cấp điện cho máy nén (qua OLP) và quạt dàn nóng.

**Mô hình:** Python lập bảng {len(LUOI_TP)} × {len(LUOI_TN)} × {len(LUOI_Q)} trạng thái xác lập (gió hồi × ngoài trời × tốc độ quạt
dàn lạnh) cho tình trạng thiết bị đang chọn; trình duyệt nội suy theo thời gian, thêm quá độ áp suất khi khởi động – dừng, cân bằng
áp suất qua ống mao, OLP, phòng 2 nút nhiệt + ẩm. Nút **📌 Phân tích trạng thái này** chuyển trạng thái đang chạy sang trang
📊 Trạng thái xác lập để xem đồ thị lgP-h, điểm trạng thái, so sánh với máy chuẩn.""")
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
               "(remote, bo mạch, Chế độ Auto / Manual) – mô phỏng bắt đầu lại từ đầu.")
if ss.tg_bao:
    st.info(ss.tg_bao)
    ss.tg_bao = ""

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
st.caption("Số nhỏ dưới mỗi thông số: chênh lệch so với máy chuẩn (cùng điều kiện vận hành, thiết bị không sự cố). "
           "Áp suất theo bar (dư).")

canh_bao = []
if kq["vuot"]:
    canh_bao.append(("e", "Điều kiện vượt miền tính của mô hình (áp suất ngưng tụ quá cao) – giá trị là giới hạn, chỉ xem xu hướng. "
                          "Thực tế OLP sẽ ngắt máy nén."))
if tt.tu_may_nen >= 50:
    canh_bao.append(("e", "Tụ máy nén hỏng: thực tế máy nén không tự khởi động (kêu ù, dòng khóa rôto, OLP ngắt – đóng lặp lại). "
                          "Bảng dưới tính giả định máy nén vẫn quay – xem diễn biến ở mô phỏng theo thời gian."))
if tt.quat_nong <= 5:
    canh_bao.append(("e", "Quạt dàn nóng không quay: áp suất ngưng tụ, nhiệt độ đầu đẩy rất cao – OLP ngắt máy nén sau vài phút."))
if kq["SH"] < 0.5:
    canh_bao.append(("w", "Độ quá nhiệt ≈ 0: hơi hút ẩm, nguy cơ hút lỏng về máy nén (bình tách lỏng bảo vệ)."))
if kq["Te"] < -1:
    canh_bao.append(("w", "Nhiệt độ bay hơi dưới 0 °C: dàn lạnh có thể đóng tuyết – bo mạch chống đóng băng ngắt máy nén."))
if kq["T2"] > 105:
    canh_bao.append(("w", f"Nhiệt độ đầu đẩy cao ({fmt(kq['T2'])} °C): dầu máy nén xuống cấp, OLP dễ tác động."))
if kt:                                    # chế độ kiểm tra: không lộ nguyên nhân
    canh_bao = [c for c in canh_bao if "Tụ máy nén" not in c[1] and "Quạt dàn nóng" not in c[1]]
for loai, nd in canh_bao:
    (st.error if loai == "e" else st.warning)(nd, icon="🚨" if loai == "e" else "⚠️")

khung_chan_doan()

t_lg, t_dt, t_ss, t_om, t_dh, t_rm, t_mh = st.tabs(
    ["📈 Đồ thị lgP-h", "📋 Điểm trạng thái", "⚖️ So sánh với máy chuẩn", "🧪 Đặc tính ống mao theo tải",
     "🔍 Dấu hiệu nhận biết sự cố", "🎛️ Remote và bo mạch", "ℹ️ Về mô hình"])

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

with t_dh:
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


with t_rm:
    bo_mach_remote()

with t_mh:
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
   Chế độ Auto: phòng {PHONG_MD['dien_tich']} m², {PHONG_MD['so_nguoi']} người, cách nhiệt trung bình, ngoài trời {fmt(PHONG_MD['tn_max'])} °C;
   Chế độ Manual: nhiệt độ ngoài trời và gió vào dàn lạnh giữ cố định theo giá trị đặt.

**Hiệu chỉnh tại điểm định mức:** to = {fmt(TE_DM)} °C, tk = {fmt(TC_DM)} °C, SH = {fmt(SH_DM)} K, SC = {fmt(SC_DM)} K, gió hồi
{fmt(T_PHONG_DM)} °C, ngoài trời {fmt(T_NGOAI_DM)} °C, quạt cao. Với {moi_chat} {fmt(cong_suat, 0)} BTU/h: thể tích quét
**{fmt(may.Vd * 1e6)} cm³/vòng**, dòng điện định mức **{fmt(may.I_dm)} A**, công suất điện **{fmt(may.W_dm, 2)} kW**, lưu lượng gió dàn lạnh
(cao) **{fmt(may.V_lanh * 3600, 0)} m³/h**.

**Ống mao:** dòng chảy tới hạn – lưu lượng m = K·√(ρ·Pk)·(1 + 0,02·SC)·(1 − 0,3·Po/Pk), giảm mạnh khi môi chất vào ống có bọt hơi;
K tỉ lệ nghịch √(chiều dài) và giảm theo mức nghẹt.

**Giả thiết đơn giản hóa:** bỏ qua tổn thất áp trên đường ống; quá độ dùng khâu quán tính bậc nhất; bỏ qua đóng tuyết làm giảm gió;
OLP mô phỏng bằng nhiệt độ đĩa lưỡng kim theo bình phương dòng điện và nhiệt độ đầu đẩy. Kết quả **đúng xu hướng, gần đúng về trị số**,
phục vụ giảng dạy và luyện chẩn đoán.""")
