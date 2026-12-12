"""
AGVC_MoPhongACInverterForAI (MophongACInverterforAI) – MÔ PHỎNG MÁY ĐIỀU HÒA INVERTER PHỤC VỤ DỰ ÁN AI CHẨN ĐOÁN
Nhân bản từ AGVC_MoPhongAC_Inverter; danh mục hư hỏng tinh chỉnh khớp với dự án AGVC_ChanDoanAC_MLP
(6 tình trạng – 4 nhóm triệu chứng, mức độ s, thêm quẩn gió nóng, bỏ máy nén suy giảm; hỏng tiết lưu: hư coil, kẹt thân van, hỏng board).
Tác giả: ThS. Lê Vĩnh Triều - Bộ môn Điện lạnh, Khoa Điện, Trường Cao đẳng nghề An Giang

Chạy:  streamlit run app.py
"""
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
import streamlit.components.v1 as components
import CoolProp.CoolProp as CP

from dataclasses import asdict, replace

from core.mo_hinh import (HeThongLanh, ThongSo, P_ATM, MOI_CHAT,
                          XUNG_MAX, XUNG_CHET, XUNG_DM, XUNG_MIN_AUTO, XUNG_CHO, SH_DAT_MD, TD_DK_MD,
                          SH_MIN_TD, TD_BAO_VE, T_DAT_MD, DT_MAX, DT_TAT, F_MAX_ECO, F_MAX_DRY, QL_DRY, QUAT_RM, SLEEP_DT,
                          F_MIN_AUTO, F_MAX_AUTO, do_mo_eev, he_so_gio_lanh)
from core.so_do import tao_html
from core.nhat_ky import ban_ghi, khoa_ban_ghi, giai_thich, xuat_txt, trang_thai, tom_tat_remote
from core import remote as rm
from core import su_co_ai as sa
from core import giao_dien_su_co as gd
from core.thoi_gian import P_QUAT_NONG, P_QUAT_LANH

# ---- Thông tin đơn vị, tác giả (thống nhất với bộ ứng dụng AGVC) ----
TRUONG = "Trường Cao đẳng nghề An Giang"
DON_VI = "Khoa Điện – Bộ môn Điện lạnh"
TAC_GIA = "ThS. Lê Vĩnh Triều"
CHUC_VU = "Trưởng bộ môn Điện lạnh"
PHIEN_BAN = "1.0"
TEN_APP = "MophongACInverterforAI"
LOGO = Path(__file__).resolve().parent / "logo_truong.png"

st.set_page_config(page_title="AGVC – MophongACInverterforAI", layout="wide",
                   page_icon=str(LOGO) if LOGO.exists() else "❄️", initial_sidebar_state="collapsed")

st.markdown("""
<style>
  .block-container{padding-top:1.4rem;padding-bottom:1rem;}
  div[data-testid="stMetricValue"]{font-size:1.35rem;}
  div[data-testid="stMetricLabel"] p{font-size:.85rem;}
  /* không dùng thanh bên: mọi cài đặt nằm trên trang chính */
  [data-testid="stSidebar"], [data-testid="stSidebarCollapsedControl"], [data-testid="collapsedControl"] {display:none !important;}
</style>""", unsafe_allow_html=True)


# --------------------------------------------------------------------------
# Bộ nhớ đệm
# --------------------------------------------------------------------------
@st.cache_resource(show_spinner=False)
def lay_he_thong(moi_chat: str, cong_suat: int) -> HeThongLanh:
    return HeThongLanh(moi_chat, cong_suat)


@st.cache_data(max_entries=400, show_spinner="Đang tính trạng thái hệ thống…")
def tinh_trang_thai(thong_so: tuple):
    ts_ = ThongSo(**dict(thong_so))
    return lay_he_thong(ts_.moi_chat, ts_.cong_suat_btu).tinh(ts_)


def nhung_html(html: str, height: int, scrolling: bool = False):
    """Nhúng trang HTML hoạt cảnh: st.iframe (Streamlit mới), dự phòng components.html (bản cũ)."""
    if hasattr(st, "iframe"):
        st.iframe(html, height=height)
    else:
        components.html(html, height=height, scrolling=scrolling)

def fmt(v, n=1):
    return f"{v:,.{n}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def khoa(ts_: ThongSo) -> tuple:
    return tuple(sorted(asdict(ts_).items()))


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
    che_do_ht="Manual", t_dat=T_DAT_MD,
    xung_eev=XUNG_DM, che_do_eev="Manual", sh_dat=SH_DAT_MD, td_dk=TD_DK_MD, rm_bao="",
    # mô phỏng theo thời gian
    che_do_mp="thoi_gian", tg_reset=0, tg_bao="", nen_so_do="trang",
    dien_tich=16, so_nguoi=2, cach_nhiet="Trung bình", nang=False, tn_max=35.0, bien_thien=False,
    t_dau=31.0, rh_dau=70, gio_dau=13,
    **rm.MAC_DINH,
)
for k, v in MAC_DINH.items():
    st.session_state.setdefault(k, v)
gd.khoi_tao(st.session_state)          # tình trạng máy (6 tình trạng của dự án AI chẩn đoán)


REMOTE = st.components.v2.component("agvc_remote_inverter", html="<div></div>", css=rm.CSS, js=rm.JS)


def xu_ly_remote():
    v = (st.session_state.get("remote") or {}).get("phim") or {}
    if v.get("k"):
        st.session_state.rm_bao = rm.nhan_phim(st.session_state, v["k"])


def ve_xung_dinh_muc():
    st.session_state.xung_eev = XUNG_DM


# --------------------------------------------------------------------------
# Tiêu đề và khung cài đặt (trang chính – không dùng thanh bên)
# --------------------------------------------------------------------------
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
                                 help="Giao diện sáng / tối của sơ đồ mô phỏng (hệ thống lạnh, bo mạch, mạch điện, đồ thị).")


agvc_header('Mô phỏng máy điều hòa Inverter phục vụ AI chẩn đoán',
            f'**{TEN_APP}** – bản nhân của app Mô phỏng AC Inverter, danh mục hư hỏng khớp với dự án AI chẩn đoán máy điều hòa '
            '(ESP32 + PZEM-004T + 3 × DS18B20): 6 tình trạng – 4 nhóm triệu chứng, mức độ s từ 0 đến 1, thêm quẩn gió nóng ở dàn nóng. '
            'Mô phỏng theo thời gian với remote, bo mạch, 4 cảm biến của bộ chẩn đoán; trạng thái xác lập với đồ thị lgP-h, bảng dấu hiệu 6 tình trạng.')
nen_so_do = st.session_state.nen_so_do or "trang"
don_vi = "bar (dư)"                     # đơn vị áp suất hiển thị cố định (đồng hồ hiển thị cả psi và bar)
with st.container(border=True):
    _c = st.columns([1.0, 1.35, 2.4, 2.0, 2.1])
    moi_chat = _c[0].selectbox("❄️ Môi chất lạnh", list(MOI_CHAT), index=0)
    cong_suat = _c[1].selectbox("Năng suất lạnh định mức", [9000, 12000, 18000, 24000], index=1,
                                format_func=lambda v: f"{v:,} BTU/h ({v * 0.000293071:.1f} kW)".replace(",", "."))
    gd.khung_tinh_trang(_c[2:], st.session_state)

if st.session_state.che_do_mp == "thoi_gian":
    from core.che_do_thoi_gian import hien_thi as _tg_hien_thi
    _tg_hien_thi(st, moi_chat, cong_suat, don_vi, nen_so_do, lay_he_thong)
    st.stop()

kt = st.session_state.che_do_kt
with st.container(border=True):
    c_ht, c_1, c_2, c_eev = st.columns([1.15, 1.45, 1.45, 1.6], gap="medium")
    c_ht.markdown("**🎛️ Chế độ vận hành**")
    c_ht.radio("Chế độ vận hành hệ thống", ["Manual", "Auto"], horizontal=True, key="che_do_ht",
               help="Manual: người vận hành đặt tần số máy nén, tốc độ quạt, van EEV. "
                    "Auto: như điều khiển bằng remote – cài nhiệt độ phòng, bộ điều khiển tự chọn tần số máy nén, "
                    "tốc độ quạt dàn nóng, quạt dàn lạnh và số xung EEV theo tải nhiệt của phòng.")
    HT_AUTO = st.session_state.che_do_ht == "Auto"
    o_trang_thai_ht = None
    if not HT_AUTO:
        c_ht.toggle("Máy nén chạy", key="chay")
        c_ht.slider("Tần số máy nén (Hz)", 15, 100, key="tan_so", disabled=not st.session_state.chay)
        c_1.slider("Tốc độ quạt dàn nóng (%)", 0, 100, key="quat_nong", disabled=kt)
        c_1.slider("Tốc độ quạt dàn lạnh (%)", 0, 100, key="quat_lanh", disabled=kt)
        c_2.slider("Nhiệt độ trong phòng – gió hồi (°C)", 18.0, 32.0, step=0.5, key="t_phong", format="%.1f")
        c_2.slider("Nhiệt độ ngoài trời (°C)", 20.0, 46.0, step=0.5, key="t_ngoai", format="%.1f")
    else:
        c_ht.toggle("Bật máy (remote ON/OFF)", key="chay")
        c_ht.slider("Nhiệt độ phòng cài đặt (°C)", 16.0, 30.0, step=0.5, key="t_dat", format="%.1f",
                    help="Nhiệt độ cài đặt trên remote. Cảm biến nhiệt độ phòng đặt ở cửa gió hồi dàn lạnh.")
        c_1.slider("Nhiệt độ trong phòng – gió hồi (°C)", 18.0, 32.0, step=0.5, key="t_phong", format="%.1f",
                   help=f"Nhiệt độ phòng đo ở cảm biến gió hồi dàn lạnh. Phòng nóng hơn cài đặt càng nhiều thì máy nén "
                        f"chạy tần số càng cao (từ {DT_MAX:.0f} K trở lên: tần số cao nhất); phòng lạnh hơn cài đặt "
                        f"{-DT_TAT:.0f} K thì máy nén tạm dừng (thermo-OFF).")
        c_1.slider("Nhiệt độ ngoài trời (°C)", 20.0, 46.0, step=0.5, key="t_ngoai", format="%.1f")
        o_trang_thai_ht = c_2.empty()
        c_2.caption("Chế độ vận hành Auto: bộ điều khiển tự chọn tốc độ quạt; sự cố quạt yếu giới hạn tốc độ tối đa còn đạt.")

    c_eev.markdown("**🔧 Van tiết lưu điện tử (EEV)**")
    if HT_AUTO:
        c_eev.caption("Chế độ vận hành Auto: van EEV luôn ở chế độ **Auto**.")
        AUTO = True
    else:
        c_eev.radio("Chế độ điều khiển", ["Manual", "Auto"], horizontal=True, key="che_do_eev",
                    help="Manual: người vận hành đặt số xung. Auto: bộ điều khiển tự tính số xung theo cảm biến nhiệt độ "
                         "dàn lạnh, ống hút, đầu đẩy và tần số máy nén, nhiệt độ trong phòng, ngoài trời.")
        AUTO = st.session_state.che_do_eev == "Auto"
    if not AUTO:
        c_eev.slider("Số xung điều khiển EEV", 0, XUNG_MAX, step=1, key="xung_eev",
                     help=f"0 – {XUNG_MAX} xung ứng với 0 – {XUNG_MAX / 100:.1f} vòng kim van (100 xung/vòng). "
                          f"Dưới {XUNG_CHET} xung kim van chưa rời đế, van đóng kín. "
                          f"Định mức {XUNG_DM} xung cho độ quá nhiệt khoảng 6 K.")
        _x = st.session_state.xung_eev
        c_eev.caption(f"**{fmt(_x / 100, 2)} vòng** · độ mở {do_mo_eev(_x) * 100:.0f} %"
                      + (" · van đóng kín" if _x <= XUNG_CHET else "")
                      + (f" · định mức {XUNG_DM} xung" if _x != XUNG_DM else " · đang ở định mức"))
        c_eev.button(f"Về định mức ({XUNG_DM} xung)", on_click=ve_xung_dinh_muc, width="stretch",
                     disabled=_x == XUNG_DM)
    else:
        c_eev.slider("Độ quá nhiệt mục tiêu SH (K)", 2.0, 10.0, step=0.5, key="sh_dat", format="%.1f",
                     help="SH = t ống hút (cảm biến TH hút) − t giữa dàn lạnh (cảm biến TH dàn). "
                          "Bộ điều khiển mở thêm van khi SH lớn hơn mục tiêu, đóng bớt khi SH nhỏ hơn.")
        c_eev.slider("Nhiệt độ đầu đẩy bắt đầu mở thêm van (°C)", 85.0, 110.0, step=1.0, key="td_dk", format="%.0f",
                     help=f"Khi cảm biến TD vượt ngưỡng này, bộ điều khiển mở thêm van để hạ nhiệt độ đầu đẩy "
                          f"(chấp nhận SH giảm, tối thiểu {SH_MIN_TD:.0f} K). Bảo vệ ngắt máy nén ở {TD_BAO_VE:.0f} °C.")
        o_trang_thai_eev = c_eev.empty()


# --------------------------------------------------------------------------
# Tính toán
# --------------------------------------------------------------------------
ss = st.session_state
gia_tri = gd.thong_so(ss)                              # thông số sự cố của tình trạng đang chọn (hoặc đang ẩn)
gh_qn, gh_ql = gia_tri.pop("quat_nong"), gia_tri.pop("quat_lanh")   # quạt yếu: giới hạn tốc độ tối đa còn đạt

ts = ThongSo(
    moi_chat=moi_chat, cong_suat_btu=cong_suat,
    tan_so=(float(ss.tan_so) if not HT_AUTO else 60.0) if ss.chay else 0.0,
    t_phong=float(ss.t_phong), t_ngoai=float(ss.t_ngoai),
    xung_eev=float(ss.xung_eev), che_do_eev="auto" if AUTO else "manual",
    sh_dat=float(ss.sh_dat), td_dk=float(ss.td_dk),
    che_do_ht="auto" if HT_AUTO else "manual", t_dat=float(ss.t_dat),
    rm_mode=ss.rm_mode, rm_quat=ss.rm_quat, rm_turbo=bool(ss.rm_turbo), rm_eco=bool(ss.rm_eco),
    rm_sleep=bool(ss.rm_sleep),
    quat_nong=gh_qn if HT_AUTO else min(float(ss.quat_nong), gh_qn),
    quat_lanh=gh_ql if HT_AUTO else min(float(ss.quat_lanh), gh_ql),
    **gia_tri,
)
ht = lay_he_thong(moi_chat, cong_suat)
try:
    kq = tinh_trang_thai(khoa(ts))
except ValueError as loi:
    st.error(f"Không tính được trạng thái ở tổ hợp thông số này (CoolProp: {loi}). "
             "Hãy giảm mức sự cố hoặc thay đổi điều kiện vận hành.")
    st.stop()
ts_chuan = ThongSo(moi_chat=moi_chat, cong_suat_btu=cong_suat,
                   tan_so=float(ss.tan_so) if ss.chay else 60.0,
                   t_phong=ts.t_phong, t_ngoai=ts.t_ngoai, xung_eev=ts.xung_eev,
                   che_do_eev=ts.che_do_eev, sh_dat=ts.sh_dat, td_dk=ts.td_dk,
                   che_do_ht=ts.che_do_ht, t_dat=ts.t_dat, rm_mode=ts.rm_mode, rm_quat=ts.rm_quat,
                   rm_turbo=ts.rm_turbo, rm_eco=ts.rm_eco, rm_sleep=ts.rm_sleep)
kq_chuan = tinh_trang_thai(khoa(ts_chuan))

# giá trị vận hành thực tế (Auto hệ thống: do bộ điều khiển chọn) – dùng để vẽ sơ đồ
ts_ve = replace(ts, tan_so=kq.f_tt, t_phong=kq.t_phong_tt, quat_lanh=kq.quat_lanh_tt,
                quat_nong=kq.quat_nong_tt, xung_eev=kq.xung)

if HT_AUTO:
    dt_p = kq.t_phong_tt - kq.t_dat
    if kq.trang_thai_ht == "off":
        o_trang_thai_ht.info("Máy đang tắt (remote OFF).")
    else:
        dong = (f"Remote: **{tom_tat_remote(ts)}**  \n"
                f"**Phòng: {fmt(kq.t_phong_tt)} °C** · cài đặt {fmt(kq.t_dat)} °C · Δt = {'+' if dt_p >= 0 else ''}{fmt(dt_p)} K  \n"
                f"Máy nén: **{fmt(kq.f_tt)} Hz** · năng suất lạnh {fmt(kq.Qo, 2)} kW  \n"
                f"Quạt dàn lạnh {kq.quat_lanh_tt:.0f} % · quạt dàn nóng {kq.quat_nong_tt:.0f} %")
        tt_chu = {"max": "Phòng còn nóng – chạy tần số cao nhất", "giam": "Đang hạ nhiệt độ phòng – tần số giảm dần khi gần đạt",
                  "min": "Đạt nhiệt độ cài đặt – giữ nhiệt ở tần số thấp nhất",
                  "thermo_off": "Phòng lạnh hơn cài đặt – máy nén tạm dừng (thermo-OFF)",
                  "turbo": "TURBO – chạy tần số cao nhất, quạt cao nhất",
                  "eco": f"ECO – tần số máy nén giới hạn {F_MAX_ECO:.0f} Hz",
                  "dry": "DRY – hút ẩm: tần số thấp, quạt dàn lạnh rất thấp",
                  "fan": "Chế độ QUẠT – máy nén không chạy"}.get(kq.trang_thai_ht, "")
        if kq.ngat:
            o_trang_thai_ht.error(dong + "  \n⚠ Bảo vệ tác động")
        elif kq.trang_thai_ht in ("thermo_off", "fan"):
            o_trang_thai_ht.info(dong + "  \n" + tt_chu)
        elif kq.trang_thai_ht in ("max", "turbo"):
            o_trang_thai_ht.warning(dong + "  \n" + tt_chu)
        else:
            o_trang_thai_ht.success(dong + "  \n" + tt_chu)

if AUTO:
    if not kq.dang_chay:
        o_trang_thai_eev.info(f"Máy nén dừng – EEV ở vị trí chờ **{XUNG_CHO} xung**." if kq.ngat != "LP"
                              else "Rơ-le áp thấp đã ngắt máy nén.")
    else:
        lech = kq.xung - kq_chuan.xung if kq_chuan.dang_chay else 0
        dong = (f"**Số xung: {kq.xung:.0f} / {XUNG_MAX}** ({fmt(kq.xung / 100, 2)} vòng)  \n"
                f"Xung tiền định theo tần số, nhiệt độ: {kq.xung_ff:.0f}  \n"
                f"Hiệu chỉnh theo SH: {kq.xung - kq.xung_ff:+.0f} xung  \n"
                f"SH = TH hút − TH dàn: {fmt(kq.SH)} K · mục tiêu {fmt(kq.sh_dat)} K  \n"
                f"SC = tk − TH lỏng: {fmt(kq.Tc)} − {fmt(kq.diem['3'].T)} = {fmt(kq.Tc - kq.diem['3'].T)} K  \n"
                f"So với chuẩn: {lech:+.0f} xung")
        if kq.van_bao_hoa or kq.td_bao_ve:
            o_trang_thai_eev.warning(dong + ("  \n⚠ Van mở tối đa" if kq.van_bao_hoa == "max" else
                                             "  \n⚠ Van đóng tối thiểu" if kq.van_bao_hoa == "min" else
                                             "  \n⚠ Đang mở thêm van để hạ TD"))
        else:
            o_trang_thai_eev.success(dong)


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


# --------------------------------------------------------------------------
# Giao diện chính
# --------------------------------------------------------------------------
def ve_thoi_gian():
    st.session_state.update(che_do_mp="thoi_gian", tg_reset=st.session_state.tg_reset + 1, ban_them={"bl": 0.0, "bn": 0.0})


st.button("⏱️ Quay lại mô phỏng theo thời gian", on_click=ve_thoi_gian,
          help="Trang này phân tích trạng thái xác lập (lgP-h, điểm trạng thái, so sánh). Quay lại mô phỏng theo thời gian "
               "(remote, bo mạch, chế độ Auto / Manual) – mô phỏng bắt đầu lại từ đầu.")
if ss.tg_bao:
    st.info(ss.tg_bao)
    ss.tg_bao = ""

c_sd, c_rm = st.columns([5, 1.1], gap="small")
with c_sd:
    xem_so_do = st.radio("Sơ đồ hiển thị", ["he_thong", "mach_dien"], horizontal=True, key="xem_so_do",
                         label_visibility="collapsed",
                         format_func={"he_thong": "❄️ Sơ đồ hệ thống lạnh", "mach_dien": "⚡ Sơ đồ mạch điện"}.get)
    nhung_html(tao_html(kq, ts_ve, ht.m_dm, an_nguyen_nhan=kt, nen=nen_so_do, xem=xem_so_do), height=640,
               scrolling=False)
with c_rm:
    REMOTE(key="remote", data=rm.du_lieu(ss), on_phim_change=xu_ly_remote)
    if ss.rm_bao:
        st.caption(ss.rm_bao)
        ss.rm_bao = ""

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
if HT_AUTO:
    h3 = st.columns(6)
    metric(h3[0], "Tần số máy nén", kq.f_tt, kq_chuan.f_tt, "Hz")
    metric(h3[1], "Nhiệt độ phòng", kq.t_phong_tt, kq_chuan.t_phong_tt, "°C")
    metric(h3[2], "Δt phòng − cài đặt", kq.t_phong_tt - kq.t_dat, kq_chuan.t_phong_tt - kq_chuan.t_dat, "K")
    metric(h3[3], "Quạt dàn lạnh", kq.quat_lanh_tt, kq_chuan.quat_lanh_tt, "%", 0)
    metric(h3[4], "Quạt dàn nóng", kq.quat_nong_tt, kq_chuan.quat_nong_tt, "%", 0)
    metric(h3[5], "Số xung EEV", kq.xung, kq_chuan.xung, "xung", 0)


def kg_cua(t) -> float:
    """Tỉ lệ gió dàn lạnh còn lại (cùng tốc độ quạt) theo độ bẩn lưới lọc, dàn lạnh, lồng sóc của ThongSo t."""
    return he_so_gio_lanh(t.ban_loc, t.ban_dan_lanh, t.ban_long_soc)


def cam_bien_ai(k, t_ql: float, t_qn: float, kg: float = 1.0) -> dict:
    """4 cảm biến của bộ chẩn đoán AI ở trạng thái xác lập (cùng cách tính với mô phỏng theo thời gian):
    T gió hồi = t phòng, T gió cấp, T dàn lạnh ≈ to + 1,5 K (DS18B20 kẹp ống giữa dàn), công suất PZEM = máy nén + 2 quạt DC + bo mạch.
    Quạt dàn lạnh: điện năng ∝ tốc độ³, gió nghẽn (bẩn) ở cùng tốc độ thì tốn ít điện hơn – × (0,6 + 0,4·kg)."""
    hs = cong_suat / 12000
    P = ((k.W if k.dang_chay else 0.0) + P_QUAT_NONG * hs * (t_qn / 100) ** 3
         + P_QUAT_LANH * hs * (t_ql / 100) ** 3 * (0.6 + 0.4 * kg) + 0.015)
    t_dan = k.Te + 1.5 if k.dang_chay else k.t_phong_tt
    return dict(hoi=k.t_phong_tt, cap=k.t_gio_lanh_ra, dan=t_dan, P=P * 1000, dT=k.t_phong_tt - k.t_gio_lanh_ra,
                dTP=(k.t_phong_tt - k.t_gio_lanh_ra) / P if k.dang_chay and P > 0.15 else 0.0)


ai = cam_bien_ai(kq, kq.quat_lanh_tt, kq.quat_nong_tt if kq.dang_chay else 0.0, kg_cua(ts))
ai0 = cam_bien_ai(kq_chuan, kq_chuan.quat_lanh_tt, kq_chuan.quat_nong_tt if kq_chuan.dang_chay else 0.0)
st.markdown("**Cảm biến của bộ chẩn đoán AI** (ESP32: 3 × DS18B20 + PZEM-004T)" +
            (f" · gió vào dàn nóng {fmt(kq.t_gio_vao_dn)} °C" if kq.dang_chay and kq.t_gio_vao_dn - ts.t_ngoai > 0.05 and not kt else ""))
h4 = st.columns(6)
metric(h4[0], "T gió hồi", ai["hoi"], ai0["hoi"], "°C")
metric(h4[1], "T gió cấp", ai["cap"], ai0["cap"], "°C")
metric(h4[2], "T dàn lạnh", ai["dan"], ai0["dan"], "°C")
metric(h4[3], "Công suất điện (PZEM)", ai["P"], ai0["P"], "W", 0)
metric(h4[4], "ΔT gió hồi − cấp", ai["dT"], ai0["dT"], "K")
metric(h4[5], "Chỉ số làm lạnh ΔT/P", ai["dTP"], ai0["dTP"], "K/kW")
if chay:
    st.caption("Số nhỏ dưới mỗi thông số: chênh lệch so với trạng thái chuẩn "
               "(cùng điều kiện vận hành, thiết bị không sự cố).")

# --------------------------------------------------------------------------
# Nhật ký điều khiển: ghi mỗi khi trạng thái vận hành thay đổi
# --------------------------------------------------------------------------
_ban_ghi = ban_ghi(kq, ts, gd.mo_ta(ss), an=kt)
st.session_state.setdefault("nhat_ky", [])
if st.session_state.get("nk_khoa") != khoa_ban_ghi(_ban_ghi):
    st.session_state.nk_khoa = khoa_ban_ghi(_ban_ghi)
    st.session_state.nhat_ky.append(_ban_ghi)
    del st.session_state.nhat_ky[:-500]


def xoa_nhat_ky():
    st.session_state.nhat_ky = []
    st.session_state.nk_khoa = None


# Cảnh báo
if kq.canh_bao:
    nang = [c for c in kq.canh_bao if ("ngắt" in c or "quá cao" in c or "Hơi ẩm" in c)]
    nhe = [c for c in kq.canh_bao if c not in nang]
    if nang:
        st.error("\n".join(f"- {c}" for c in nang), icon="🚨")
    if nhe:
        st.warning("\n".join(f"- {c}" for c in nhe), icon="⚠️")

# --------------------------------------------------------------------------
# Các thẻ chi tiết
# --------------------------------------------------------------------------
tab1, tab2, tab3, tab4, tab6, tab5 = st.tabs(
    ["📈 Đồ thị lgP-h", "📋 Điểm trạng thái", "⚖️ So sánh với trạng thái chuẩn",
     "🔍 Dấu hiệu nhận biết sự cố", "📜 Nhật ký điều khiển", "ℹ️ Về mô hình"])

with tab1:
    hv_bh, p_bh, h_tc, p_tc = vom_bao_hoa(moi_chat)
    p_bh = [x * 10 for x in p_bh]                        # MPa -> bar (tuyệt đối)
    p_tc *= 10
    fl_cp = MOI_CHAT[moi_chat]["ten"]
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=hv_bh, y=p_bh, mode="lines", line=dict(color="#495057", width=1.6),
                             name="Đường bão hòa x = 0 / x = 1", hoverinfo="skip"))
    fig.add_trace(go.Scatter(x=[h_tc], y=[p_tc], mode="markers", marker=dict(size=7, color="#495057"),
                             name="Điểm tới hạn", hoverinfo="skip"))

    def bh(P, Q):
        """Điểm bão hòa (h kJ/kg, t °C) tại áp suất P (Pa)."""
        return (CP.PropsSI("H", "P", P, "Q", Q, fl_cp) / 1000,
                CP.PropsSI("T", "P", P, "Q", Q, fl_cp) - 273.15)

    def doan(h, p, ten, mau, rong=3, dut=None, hien=True, nhom=None):
        fig.add_trace(go.Scatter(x=h, y=p, mode="lines", name=ten, showlegend=hien, hoverinfo="skip",
                                 legendgroup=nhom, line=dict(color=mau, width=rong, dash=dut)))

    def chu_trinh_chuan(k):
        d = k.diem
        h = [d[i].h for i in "12341"]
        p = [d[i].P / 1e5 for i in "12341"]
        doan(h, p, "Chu trình chuẩn (đối chiếu)", "#adb5bd", 2, "dash")

    if kq_chuan.dang_chay and kq.dang_chay:
        chu_trinh_chuan(kq_chuan)

    chu_thich = []          # (x, y, bx, by, nội dung, màu) – khung chú thích có đường dẫn
    if kq.dang_chay:
        d = kq.diem
        P_e, P_c = kq.Pe, kq.Pc
        b_e, b_c = P_e / 1e5, P_c / 1e5
        h1, h2, h3, h4 = d["1"].h, d["2"].h, d["3"].h, d["4"].h
        h1p, t1p = bh(P_e, 1)          # 1': hơi bão hòa khô ở Po
        h2p, t2p = bh(P_c, 1)          # 2': hơi bão hòa khô ở Pk
        h3p, t3p = bh(P_c, 0)          # 3': lỏng bão hòa ở Pk
        co_qn = kq.SH > 0.2
        co_ql = kq.SC > 0.2 and kq.x_vao_van <= 0

        # --- các quá trình ---
        doan([h1, h2], [b_e, b_c], "Nén 1–2", "#212529", 3)
        doan([h2, h2p], [b_c, b_c], "Làm mát hơi quá nhiệt 2–2'", "#e74c3c", 4)
        doan([h2p, h3p if co_ql else h3], [b_c, b_c], "Ngưng tụ 2'–3'" if co_ql else "Ngưng tụ 2'–3", "#c0392b", 4)
        doan([h3, h4], [b_c, b_e], "Tiết lưu 3–4", "#212529", 3)
        doan([h4, h1p if co_qn else h1], [b_e, b_e], "Bay hơi 4–1'" if co_qn else "Bay hơi 4–1", "#2471a3", 4)
        if co_ql:
            h4p = h3p
            doan([h3p, h4p], [b_c, b_e], "Tiết lưu khi không quá lạnh 3'–4'", "#95a5a6", 2, "dot")
            doan([h3p, h3], [b_c, b_c], "Quá lạnh 3'–3", "#8e44ad", 9)
        if co_qn:
            doan([h1p, h1], [b_e, b_e], "Quá nhiệt 1'–1", "#16a085", 9)

        # --- điểm bão hòa (') ---
        ref = [("1'", h1p, b_e, t1p, "bottom left", co_qn), ("2'", h2p, b_c, t2p, "top center", True),
               ("3'", h3p, b_c, t3p, "top right", co_ql), ("4'", h3p, b_e, kq.Te, "bottom right", co_ql)]
        ref = [r for r in ref if r[5]]
        fig.add_trace(go.Scatter(
            x=[r[1] for r in ref], y=[r[2] for r in ref], mode="markers+text",
            text=[r[0] for r in ref], textposition=[r[4] for r in ref],
            textfont=dict(color="#e67700", size=12), marker=dict(color="orange", size=9),
            name="Điểm bão hòa (')", hovertemplate="Điểm %{text}<br>h = %{x:.1f} kJ/kg<br>P = %{y:.2f} bar<extra></extra>"))

        # --- điểm nút chính ---
        VI_TRI = {"1": "Hơi hút vào máy nén", "2": "Hơi đầu đẩy máy nén",
                  "3": "Lỏng trước van tiết lưu", "4": "Sau van tiết lưu"}
        vt_chu = {"1": "bottom right", "2": "top right", "3": "top left", "4": "bottom left"}
        for n in "1234":
            pt = d[n]
            x_txt = "—" if pt.x is None else f"{pt.x:.3f}"
            fig.add_trace(go.Scatter(
                x=[pt.h], y=[pt.P / 1e5], mode="markers+text",
                text=[f"<b>{n}</b><br>{pt.T:.1f} °C"], textposition=vt_chu[n],
                textfont=dict(size=12, color="#495057"),
                marker=dict(color="darkred", size=12, line=dict(width=1, color="white")),
                hovertext=(f"<b>Điểm {n} – {VI_TRI[n]}</b><br>t = {pt.T:.1f} °C<br>P = {pt.P / 1e5:.2f} bar"
                           f"<br>h = {pt.h:.1f} kJ/kg<br>s = {pt.s:.4f} kJ/kg.K<br>x = {x_txt}"),
                hoverinfo="text", showlegend=False))

        # --- khung chú thích ---
        if co_qn:
            chu_thich.append(((h1p + h1) / 2, b_e, 0.07, -0.20, "<b>Quá nhiệt</b>"
                              f"<br>SH = {kq.SH:.1f} K<br>q<sub>qn</sub> = {h1 - h1p:.1f} kJ/kg", "#16a085"))
        else:
            chu_thich.append((h1, b_e, 0.07, -0.20, "<b>1 – Hơi hút</b>"
                              + (f"<br>Hơi ẩm x = {kq.x_ra_dan_lanh:.3f}" if kq.SH < 0 else "<br>SH ≈ 0 K"),
                              "#16a085"))
        if co_ql:
            chu_thich.append(((h3p + h3) / 2, b_c, -0.13, 0.18, "<b>Quá lạnh</b>"
                              f"<br>SC = {kq.SC:.1f} K<br>Δq0 = {h3p - h3:.1f} kJ/kg", "#8e44ad"))
        else:
            chu_thich.append((h3, b_c, -0.13, 0.18, "<b>3 – Lỏng trước van</b>"
                              + (f"<br>Có bọt, x = {kq.x_vao_van:.2f}" if kq.x_vao_van > 0 else "<br>SC ≈ 0 K"),
                              "#8e44ad"))
        chu_thich.append((h2, b_c, -0.02, 0.20, "<b>2 – Đầu đẩy</b>"
                          f"<br>t2 = {d['2'].T:.1f} °C<br>l = h2 − h1 = {h2 - h1:.1f} kJ/kg", "#212529"))
        chu_thich.append((h4, b_e, 0.10, -0.20, "<b>4 – Sau tiết lưu</b>"
                          f"<br>x4 = {(d['4'].x or 0):.3f}<br>q0 = h1 − h4 = {h1 - h4:.1f} kJ/kg", "#2471a3"))

    cac_kq = [k for k in (kq, kq_chuan) if k.dang_chay] or [kq]
    h_lo = min(k.diem["4"].h for k in cac_kq) - 70
    h_hi = max(k.diem["2"].h for k in cac_kq) + 70
    p_lo = min(k.Pe for k in cac_kq) / 1e5 * 0.35
    p_hi = max(p_tc * 1.5, max(k.Pc for k in cac_kq) / 1e5 * 1.6)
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
    fig.update_yaxes(type="log", title="Áp suất tuyệt đối P (bar) – thang log", tickvals=ticks,
                     range=[y_lo, y_hi], gridcolor="#e9ecef")
    fig.update_xaxes(title="Entanpi h (kJ/kg)", range=[h_lo, h_hi], gridcolor="#e9ecef")
    fig.update_layout(height=640, template="plotly_white", margin=dict(l=10, r=10, t=50, b=10),
                      title=f"Đồ thị lgP-h – {moi_chat}",
                      legend=dict(orientation="h", y=-0.13, font=dict(size=11)))
    st.plotly_chart(fig, width="stretch")
    if kq.dang_chay:
        st.caption("Điểm 1' – hơi bão hòa khô ở Po (bắt đầu quá nhiệt) · 2' – hơi bão hòa khô ở Pk (bắt đầu ngưng tụ) · "
                   "3' – lỏng bão hòa ở Pk (bắt đầu quá lạnh) · 4' – sau tiết lưu nếu không quá lạnh. "
                   "Rê chuột vào điểm để xem t, P, h, s, x.")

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
            dong("Số xung EEV" + (" (Auto)" if AUTO else " (Manual)"), kq.xung, kq_chuan.xung, "xung", 8, 0),
        ]
        if HT_AUTO:
            bang += [dong("Tần số máy nén (Auto)", kq.f_tt, kq_chuan.f_tt, "Hz", 2),
                     dong("Nhiệt độ phòng", kq.t_phong_tt, kq_chuan.t_phong_tt, "°C", 0.3)]
        st.dataframe(pd.DataFrame(bang), hide_index=True, width="stretch", height=36 * (len(bang) + 1) + 4)
        st.caption(("Trạng thái chuẩn: cùng môi chất, nhiệt độ cài đặt, nhiệt độ phòng, nhiệt độ ngoài trời"
                    if HT_AUTO else "Trạng thái chuẩn: cùng môi chất, cùng tần số, nhiệt độ")
                   + (", cùng cài đặt bộ điều khiển EEV Auto" if AUTO else " và cùng số xung EEV")
                   + "; thiết bị sạch, quạt 100 %, lượng gas định mức. ↑↑/↓↓: chênh lệch lớn.")

with tab4:
    st.markdown("**Dấu hiệu của 6 tình trạng – 4 nhóm triệu chứng** (danh mục của dự án AI chẩn đoán). Bảng tính trực tiếp "
                "bằng mô hình ở **điều kiện vận hành đang đặt**, mỗi nguyên nhân ở mức nặng nhất đã lập bảng (s = 1); "
                "số trong ngoặc: chênh lệch so với máy bình thường.")

    def _ts_su_co(ma_lop, ma_bt, s_):
        sc_ = sa.su_co(ma_lop, ma_bt, s_)
        qn_, ql_ = sc_.pop("quat_nong"), sc_.pop("quat_lanh")
        return replace(ts, quat_nong=qn_ if HT_AUTO else min(float(ss.quat_nong), qn_),
                       quat_lanh=ql_ if HT_AUTO else min(float(ss.quat_lanh), ql_), **sc_)

    _hang, _k0 = [], None
    for _L in sa.LOP:
        for _B in (_L["bien_the"] or [None]):
            _tsx = _ts_su_co(_L["ma"], _B["ma"] if _B else None, 1.0)
            try:
                _k = tinh_trang_thai(khoa(_tsx))
            except ValueError:
                continue
            _a = cam_bien_ai(_k, _k.quat_lanh_tt, _k.quat_nong_tt if _k.dang_chay else 0.0, kg_cua(_tsx))
            _v = dict(Po=doi_ap(_k.Pe), Pk=doi_ap(_k.Pc), to=_k.Te, tk=_k.Tc, SH=_k.SH, SC=_k.SC, TD=_k.T_day, I=_k.I,
                      cap=_a["cap"], dan=_a["dan"], P=_a["P"], dT=_a["dT"], dTP=_a["dTP"])
            if _k0 is None:
                _k0 = _v
            _hang.append((_L, _B, _v))
    _cot = [("Po", f"Áp hút ({DV})", SO_LE), ("Pk", f"Áp đẩy ({DV})", SO_LE), ("to", "to (°C)", 1), ("tk", "tk (°C)", 1),
            ("SH", "SH (K)", 1), ("SC", "SC (K)", 1), ("TD", "TD (°C)", 0), ("I", "Dòng (A)", 1),
            ("cap", "AI · T gió cấp (°C)", 1), ("dan", "AI · T dàn lạnh (°C)", 1), ("P", "AI · Công suất (W)", 0),
            ("dT", "AI · ΔT gió (K)", 1), ("dTP", "AI · ΔT/P (K/kW)", 1)]

    def _o(v, v0, n, goc):
        return fmt(v, n) if goc else f"{fmt(v, n)} ({'+' if v - v0 >= 0 else '−'}{fmt(abs(v - v0), n)})"

    if _hang and chay:
        _df = pd.DataFrame([{"Tình trạng": f"{sa.MA_LOP.index(L['ma'])}. {L['ten'].split(' (')[0]}",
                             "Nguyên nhân (s = 1)": B["ten"].split(" (")[0] if B else "–",
                             "Nhóm triệu chứng": sa.NHOM[L["nhom"]],
                             **{ten: _o(v[k], _k0[k], n, B is None) for k, ten, n in _cot}} for L, B, v in _hang])
        st.dataframe(_df, hide_index=True, width="stretch", height=36 * (len(_df) + 1) + 4)
    else:
        st.info("Bật máy nén (Manual: «Máy nén chạy»; Auto: bật máy, phòng nóng hơn nhiệt độ cài đặt) để xem bảng dấu hiệu.")
    st.markdown("""
**Phân biệt bằng 4 cảm biến của bộ chẩn đoán** (T gió hồi, T gió cấp, T dàn lạnh, công suất điện):
- **Nhóm Thiếu lưu lượng môi chất** (thiếu gas, hỏng tiết lưu): dàn lạnh thiếu môi chất – năng suất lạnh giảm,
  **ΔT gió nhỏ**, công suất điện giảm, chỉ số ΔT/P giảm. Hai nguyên nhân rất giống nhau trên 4 cảm biến; phân biệt bằng đồng hồ và mắt ga:
  thiếu gas có **SC ≈ 0**, mắt ga có bọt; hỏng tiết lưu (van mở không đủ) có **SC cao**, mắt ga trong – đo điện trở cuộn coil van EEV,
  nghe tiếng van chạy về khi cấp nguồn, kiểm tra kẹt thân van và mạch điều khiển van trên board dàn nóng.
- **Nhóm Thiếu gió dàn lạnh** (lưới lọc bẩn; dàn trao đổi nhiệt dàn lạnh bẩn; quạt lồng sóc bẩn; quạt dàn lạnh yếu do động cơ,
  mạch điều khiển quạt, tụ quạt): cả bốn làm **lưu lượng gió qua dàn lạnh giảm** nên trao đổi nhiệt giữa gas và gió giảm (dàn bẩn
  còn giảm thêm hệ số truyền nhiệt do lớp bụi): **T dàn lạnh thấp**, **T gió cấp thấp**, ΔT gió lớn dù năng suất lạnh giảm; nguy cơ
  đóng băng dàn lạnh (bo mạch ngắt máy nén chống đóng băng). Bốn nguyên nhân cho dấu hiệu như nhau trên 4 cảm biến; phân biệt tại
  chỗ: lưới lọc, lồng sóc nhìn thấy bụi; quạt yếu – **tốc độ quạt thấp** (lồng sóc bẩn: quạt đủ vòng quay nhưng gió yếu); dàn bẩn –
  khe cánh bám bụi, màng nhầy.
- **Nhóm Áp suất ngưng tụ cao** (dàn nóng bẩn; quạt dàn nóng yếu do board quạt DC, tụ quạt; quạt dàn nóng hỏng – động cơ kẹt bạc
  đạn, cháy cuộn dây, gãy cánh, nặng nhất là không quay; quẩn gió nóng; dư gas): **tk, áp đẩy tăng → công suất điện tăng**.
  Giải nhiệt kém: công suất tăng rõ, ΔT/P giảm; chênh lệch tk – gió vào dàn nóng lớn (bẩn, quạt yếu) hoặc gió vào dàn nóng nóng hơn
  ngoài trời (quẩn gió – đo ở cửa gió vào dàn nóng). Dư gas: công suất tăng ít hơn, ΔT/P gần như không đổi, **SC cao**.

Bộ chẩn đoán chạy **lần kiểm tra chuẩn** khi máy đang tắt: làm lạnh, đặt 18 °C, quạt cao, 30 phút – máy nén chạy gần tần số tối đa,
lưu lượng gió biết trước. Mô phỏng lại ở chế độ ⏱️ theo thời gian: remote COOL, 18 °C, quạt cao; đọc nhóm «AI ·» ở bảng chỉ số
sau phút 20.""")
    st.caption("Ở trạng thái xác lập, T gió cấp tính theo toàn bộ năng suất lạnh (chưa tách ẩn nhiệt ngưng ẩm) nên ΔT gió lớn hơn "
               "chế độ theo thời gian (có mô hình ẩm phòng). Dùng bảng để so sánh xu hướng giữa các tình trạng.")

with tab6:
    st.markdown("**Diễn giải quyết định của bộ điều khiển ở trạng thái hiện tại**")
    st.markdown(f"Trạng thái: **{trang_thai(kq)}**  \n" + "  \n".join(f"{i}. {g}" for i, g in enumerate(giai_thich(kq, ts), 1)))
    nk = st.session_state.nhat_ky
    st.markdown(f"**Nhật ký phiên làm việc** – {len(nk)} bản ghi (mới nhất ở trên; tự ghi mỗi khi thay đổi chế độ, "
                "thông số hoặc tình trạng thiết bị; tối đa 500 bản ghi)")
    if nk:
        bang_nk = pd.DataFrame(nk[::-1])
        st.dataframe(bang_nk.drop(columns=["Diễn giải điều khiển"]), hide_index=True, width="stretch", height=320)
        ten_file = f"AGVC_MoPhongACInverterForAI_nhat_ky_{nk[-1]['Thời gian'][:10].replace('/', '-')}"
        c1, c2, c3 = st.columns(3)
        c1.download_button("⬇️ Tải nhật ký CSV (Excel)", pd.DataFrame(nk).to_csv(index=False).encode("utf-8-sig"),
                           file_name=ten_file + ".csv", mime="text/csv", width="stretch")
        tieu_de = (f"NHẬT KÝ ĐIỀU KHIỂN – {TEN_APP}: MÔ PHỎNG MÁY ĐIỀU HÒA INVERTER PHỤC VỤ AI CHẨN ĐOÁN (phiên bản {PHIEN_BAN})\n"
                   f"{TRUONG} – {DON_VI} – Tác giả: {TAC_GIA}")
        c2.download_button("⬇️ Tải nhật ký TXT (diễn giải)", xuat_txt(nk, tieu_de).encode("utf-8"),
                           file_name=ten_file + ".txt", mime="text/plain", width="stretch")
        c3.button("🗑️ Xoá nhật ký", on_click=xoa_nhat_ky, width="stretch")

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

**Van tiết lưu điện tử – chế độ Auto:** bộ điều khiển nhận tín hiệu từ cảm biến **TH dàn** (giữa dàn lạnh, ≈ to),
**TH hút** (ống hút, t1) và **TD** (đầu đẩy), cùng tần số máy nén, nhiệt độ trong phòng, ngoài trời:
1. **Xung tiền định** (feed-forward) tra theo tần số và nhiệt độ – độ mở ban đầu khi đổi tần số;
2. **Hiệu chỉnh theo độ quá nhiệt** SH = t(TH hút) − t(TH dàn): mở thêm khi SH lớn hơn mục tiêu, đóng bớt khi nhỏ hơn
   (mô phỏng trạng thái xác lập của vòng điều khiển PI);
3. **Hạ nhiệt độ đầu đẩy:** TD vượt ngưỡng cài đặt thì mở thêm van, giữ SH ≥ {SH_MIN_TD:.0f} K;
4. Giới hạn {XUNG_MIN_AUTO} … {XUNG_MAX} xung khi máy nén chạy; máy nén dừng thì van về vị trí chờ {XUNG_CHO} xung.

**Chế độ vận hành Auto (toàn hệ thống):** bộ điều khiển đọc cảm biến nhiệt độ phòng (gió hồi), so với nhiệt độ cài
đặt trên remote: Δt ≤ 0 giữ nhiệt ở {F_MIN_AUTO:.0f} Hz; 0 < Δt < {DT_MAX:.0f} K tần số tăng tuyến tính; Δt ≥ {DT_MAX:.0f} K chạy
{F_MAX_AUTO:.0f} Hz; Δt ≤ {DT_TAT:.0f} K máy nén tạm dừng (thermo-OFF). Quạt dàn lạnh 60–100 % theo Δt, quạt dàn nóng theo
tần số máy nén và nhiệt độ ngoài trời, van EEV Auto. Mô hình tính trạng thái xác lập tại nhiệt độ phòng đang đặt.

**Remote (chế độ vận hành Auto):** nhấn phím bất kỳ trên remote thì hệ thống chuyển sang Auto.
**MODE** COOL → DRY → FAN; **TEMP ▲▼** 16 – 30 °C; **FAN** Auto (60–100 % theo Δt) → Thấp {QUAT_RM['thap']:.0f} % →
Vừa {QUAT_RM['vua']:.0f} % → Cao {QUAT_RM['cao']:.0f} %; **DRY** tần số ≤ {F_MAX_DRY:.0f} Hz, quạt dàn lạnh {QL_DRY:.0f} %
(dàn lạnh sâu, tách ẩm nhiều), thermo-OFF thì quạt dàn lạnh dừng; **FAN** chỉ chạy quạt dàn lạnh; **TURBO** (chỉ ở COOL)
chạy {F_MAX_AUTO:.0f} Hz, quạt cao nhất, bỏ qua Δt; **ECO** giới hạn tần số ≤ {F_MAX_ECO:.0f} Hz; **SLEEP** nhiệt độ cài
đặt hiệu lực + {SLEEP_DT:.0f} K (giai đoạn sau 1 giờ), quạt thấp; **SWING** chỉ đổi hướng gió, không ảnh hưởng mô hình.
Mô hình tính trạng thái xác lập (không có trục thời gian) nên không mô phỏng hẹn giờ.

**Phân bố gas nạp:** lượng gas trong dàn lạnh thay đổi theo mức ngập (độ quá nhiệt, độ khô hơi hút); phần còn lại
quyết định độ quá lạnh ở dàn nóng. Dàn lạnh ngập lỏng thì độ quá lạnh giảm, có thể xuất hiện bọt trước van; dàn lạnh đói
thì gas dồn về dàn nóng, độ quá lạnh tăng.

**Danh mục hư hỏng (6 tình trạng – 4 nhóm triệu chứng như dự án AI chẩn đoán AGVC_ChanDoanAC_MLP; nguyên nhân tách chi tiết hơn):** mỗi nguyên nhân có
các mức đã lập bảng trạng thái, mức độ s ∈ [0, 1] nội suy tuyến tính giữa các mức (x = s·(n − 1)) đúng như khi sinh dữ liệu huấn luyện.
Thiếu gas 100 → 50 % · hỏng tiết lưu (nghẹt) 0 → 80 % · lưới lọc bẩn 0 → 100 % · dàn lạnh bẩn 0 → 100 % · quạt lồng sóc bẩn
0 → 100 % · quạt dàn lạnh yếu 100 → 10 % tốc độ tối đa · dàn nóng bẩn 0 → 80 % · quạt dàn nóng yếu 100 → 55 % · quạt dàn nóng
hỏng 100 → 0 % (không quay) · quẩn gió nóng 0 → {sa.DT_QUAN_GIO:.0f} K · dư gas 100 → 120 %. Tách nguyên nhân thiếu gió dàn lạnh,
giải nhiệt dàn nóng kém giống app MophongACNonInverterforAI. Lưu lượng gió dàn lạnh (cùng tốc độ quạt; quạt lồng sóc có đặc tính
dốc nên bẩn nặng làm gió tụt nhanh): lưới lọc bẩn 50 % còn 71 %, 80 % còn 42 %, 100 % còn 15 %; dàn lạnh bẩn 50 % còn 76 %,
100 % còn 30 % (thêm hệ số truyền nhiệt giảm 40 % do lớp bụi); lồng sóc bẩn 50 % còn 74 %, 100 % còn 30 %; quạt yếu: gió tỉ lệ
tốc độ quạt, điện năng quạt ∝ tốc độ³ (gió nghẽn ở cùng tốc độ thì quạt tốn ít điện hơn). Bỏ máy nén suy giảm; van EEV kẹt ở số xung cố định của app gốc thay bằng hỏng tiết lưu.
Bảng trạng thái các mức của R32, R410A (9.000 – 24.000 BTU/h) đi kèm app (thư mục core/bang_trang_thai, cùng tên tệp với
dự án chẩn đoán); máy khác được lập bằng CoolProp ở lần chọn đầu rồi lưu đệm.

**Quẩn gió nóng:** một phần gió nóng thổi ra bị hút ngược vào dàn nóng (dàn nóng sát tường, bị che chắn, các dàn nóng thổi vào nhau):
gió vào dàn nóng = ngoài trời + ΔT·min(1, f / {F_MAX_AUTO:.0f} Hz) – tỉ lệ với nhiệt thải. Cảm biến TH ngoài trời của dàn nóng đặt ở
cửa gió vào nên đọc nhiệt độ này (quạt dàn nóng Auto và xung tiền định EEV theo đó); phụ tải nhiệt của phòng vẫn theo ngoài trời thật.

**Giả thiết đơn giản hóa:** bỏ qua tổn thất áp trên đường ống và dàn; ẩn nhiệt ở dàn lạnh tính gần đúng qua
hệ số nhiệt hiện SHR = 0,75; lượng gas nạp ảnh hưởng qua độ quá lạnh và mức ngập lỏng dàn ngưng; không mô phỏng
quá trình quá độ (khởi động, hồi dầu, phân bố gas khi dừng máy). Kết quả **đúng xu hướng, gần đúng về trị số**,
phù hợp mục đích giảng dạy và luyện chẩn đoán.
""")
