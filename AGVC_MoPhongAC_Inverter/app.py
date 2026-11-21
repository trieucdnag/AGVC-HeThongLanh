"""
AGVC_MoPhongAC_Inverter – MÔ PHỎNG HOẠT ĐỘNG MÁY ĐIỀU HÒA KHÔNG KHÍ INVERTER (VAN TIẾT LƯU ĐIỆN TỬ EEV)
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

from dataclasses import asdict, replace

from core.mo_hinh import (HeThongLanh, ThongSo, KICH_BAN, MAC_DINH_SU_CO, P_ATM, MOI_CHAT,
                          XUNG_MAX, XUNG_CHET, XUNG_DM, XUNG_MIN_AUTO, XUNG_CHO, SH_DAT_MD, TD_DK_MD,
                          SH_MIN_TD, TD_BAO_VE, T_DAT_MD, DT_MAX, DT_TAT, F_MAX_ECO, F_MAX_DRY, QL_DRY, QUAT_RM, SLEEP_DT,
                          F_MIN_AUTO, F_MAX_AUTO, do_mo_eev)
from core.so_do import tao_html
from core.nhat_ky import ban_ghi, khoa_ban_ghi, giai_thich, xuat_txt, trang_thai, tom_tat_remote
from core import remote as rm

# ---- Thông tin đơn vị, tác giả (thống nhất với bộ ứng dụng AGVC) ----
TRUONG = "Trường Cao đẳng nghề An Giang"
DON_VI = "Khoa Điện – Bộ môn Điện lạnh"
TAC_GIA = "ThS. Lê Vĩnh Triều"
CHUC_VU = "Trưởng bộ môn Điện lạnh"
PHIEN_BAN = "2.3"
LOGO = Path(__file__).resolve().parent / "logo_truong.png"

st.set_page_config(page_title="AGVC – Mô phỏng AC Inverter", layout="wide",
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
    xung_eev=XUNG_DM, che_do_eev="Manual", sh_dat=SH_DAT_MD, td_dk=TD_DK_MD, luong_gas=100, ban_dan_nong=0, ban_dan_lanh=0,
    nghet_tiet_luu=0, may_nen_yeu=0, eev_ket=0, kich_ban="Vận hành bình thường",
    che_do_kt=False, dap_an=None, su_co_an={}, ket_qua_kt=None, rm_bao="",
    # mô phỏng theo thời gian
    che_do_mp="thoi_gian", tg_reset=0, tg_bao="", tg_qn=100, tg_ql=100,
    dien_tich=16, so_nguoi=2, cach_nhiet="Trung bình", nang=False, tn_max=35.0, bien_thien=False,
    t_dau=31.0, rh_dau=70, gio_dau=13,
    **rm.MAC_DINH,
)
for k, v in MAC_DINH.items():
    st.session_state.setdefault(k, v)

GIOI_HAN = {  # (min, max) của từng thanh trượt sự cố
    "luong_gas": (40, 140), "ban_dan_nong": (0, 100), "ban_dan_lanh": (0, 100),
    "nghet_tiet_luu": (0, 90), "may_nen_yeu": (0, 80), "quat_nong": (0, 100), "quat_lanh": (0, 100), "eev_ket": (0, 450),
}


REMOTE = st.components.v2.component("agvc_remote_inverter", html="<div></div>", css=rm.CSS, js=rm.JS)


def xu_ly_remote():
    v = (st.session_state.get("remote") or {}).get("phim") or {}
    if v.get("k"):
        st.session_state.rm_bao = rm.nhan_phim(st.session_state, v["k"])


def ap_dung_kich_ban():
    ten = st.session_state.kich_ban
    for k, v in {**MAC_DINH_SU_CO, **KICH_BAN[ten]}.items():
        st.session_state[k] = int(round(v))
    st.session_state.xung_eev = XUNG_DM
    st.session_state.tg_qn = int(round(KICH_BAN[ten].get("quat_nong", 100)))
    st.session_state.tg_ql = int(round(KICH_BAN[ten].get("quat_lanh", 100)))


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
                            quat_nong=100, quat_lanh=100, xung_eev=XUNG_DM,
                            tg_reset=st.session_state.tg_reset + 1)


def thoat_kiem_tra():
    st.session_state.update(che_do_kt=False, dap_an=None, su_co_an={}, ket_qua_kt=None,
                            tg_reset=st.session_state.tg_reset + 1)
    st.session_state.kich_ban = "Vận hành bình thường"
    ap_dung_kich_ban()


# --------------------------------------------------------------------------
# Thanh điều khiển
# --------------------------------------------------------------------------
sb = st.sidebar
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


with sb:
    st.markdown(f"<div style='text-align:center;font-size:0.78em;opacity:0.7'>Phiên bản {PHIEN_BAN} · "
                f"© 2026 {TAC_GIA} – {TRUONG}.<br>Bảo lưu mọi quyền.</div>", unsafe_allow_html=True)
    st.divider()

agvc_header('Mô phỏng hoạt động máy điều hòa không khí Inverter',
            'Hoạt cảnh máy điều hòa Inverter (máy nén biến tần, van tiết lưu điện tử EEV 0 – 450 xung): chế độ theo thời gian với remote, bo mạch dàn lạnh – dàn nóng, sơ đồ mạch điện và chế độ trạng thái xác lập với đồ thị lgP-h, kịch bản sự cố.')
sb.markdown("### ⚙️ Cấu hình hệ thống")
moi_chat = sb.selectbox("Môi chất lạnh", list(MOI_CHAT), index=0)
cong_suat = sb.selectbox("Năng suất lạnh định mức", [9000, 12000, 18000, 24000], index=1,
                         format_func=lambda v: f"{v:,} BTU/h ({v * 0.000293071:.1f} kW)".replace(",", "."))
don_vi = "bar (dư)"                     # đơn vị áp suất hiển thị cố định (đồng hồ hiển thị cả psi và bar)
nen_so_do = sb.radio("Nền sơ đồ mô phỏng", ["trang", "den"], horizontal=True, key="nen_so_do",
                     format_func=lambda v: "⬛ Đen" if v == "den" else "⬜ Trắng")

if st.session_state.che_do_mp == "thoi_gian":
    from core.che_do_thoi_gian import hien_thi as _tg_hien_thi
    _tg_hien_thi(st, sb, moi_chat, cong_suat, don_vi, nen_so_do, lay_he_thong, KICH_BAN, GIOI_HAN,
                 tao_su_co_ngau_nhien, thoat_kiem_tra, ap_dung_kich_ban)
    st.stop()

sb.markdown("### 🎛️ Chế độ vận hành")
kt = st.session_state.che_do_kt
sb.radio("Chế độ vận hành hệ thống", ["Manual", "Auto"], horizontal=True, key="che_do_ht",
         help="Manual: người vận hành đặt tần số máy nén, tốc độ quạt, van EEV. "
              "Auto: như điều khiển bằng remote – cài nhiệt độ phòng, bộ điều khiển tự chọn tần số máy nén, "
              "tốc độ quạt dàn nóng, quạt dàn lạnh và số xung EEV theo tải nhiệt của phòng.")
HT_AUTO = st.session_state.che_do_ht == "Auto"
o_trang_thai_ht = None
if not HT_AUTO:
    sb.toggle("Máy nén chạy", key="chay")
    sb.slider("Tần số máy nén (Hz)", 15, 100, key="tan_so", disabled=not st.session_state.chay)
    sb.slider("Tốc độ quạt dàn nóng (%)", 0, 100, key="quat_nong", disabled=kt)
    sb.slider("Tốc độ quạt dàn lạnh (%)", 0, 100, key="quat_lanh", disabled=kt)
    sb.slider("Nhiệt độ trong phòng – gió hồi (°C)", 18.0, 32.0, step=0.5, key="t_phong", format="%.1f")
    sb.slider("Nhiệt độ ngoài trời (°C)", 20.0, 46.0, step=0.5, key="t_ngoai", format="%.1f")
else:
    sb.toggle("Bật máy (remote ON/OFF)", key="chay")
    sb.slider("Nhiệt độ phòng cài đặt (°C)", 16.0, 30.0, step=0.5, key="t_dat", format="%.1f",
              help="Nhiệt độ cài đặt trên remote. Cảm biến nhiệt độ phòng đặt ở cửa gió hồi dàn lạnh.")
    sb.slider("Nhiệt độ trong phòng – gió hồi (°C)", 18.0, 32.0, step=0.5, key="t_phong", format="%.1f",
              help=f"Nhiệt độ phòng đo ở cảm biến gió hồi dàn lạnh. Phòng nóng hơn cài đặt càng nhiều thì máy nén "
                   f"chạy tần số càng cao (từ {DT_MAX:.0f} K trở lên: tần số cao nhất); phòng lạnh hơn cài đặt "
                   f"{-DT_TAT:.0f} K thì máy nén tạm dừng (thermo-OFF).")
    sb.slider("Nhiệt độ ngoài trời (°C)", 20.0, 46.0, step=0.5, key="t_ngoai", format="%.1f")
    o_trang_thai_ht = sb.empty()

sb.markdown("### 🔧 Van tiết lưu điện tử (EEV)")
if HT_AUTO:
    sb.caption("Chế độ vận hành Auto: van EEV luôn ở chế độ **Auto**.")
    AUTO = True
else:
    sb.radio("Chế độ điều khiển", ["Manual", "Auto"], horizontal=True, key="che_do_eev",
             help="Manual: người vận hành đặt số xung. Auto: bộ điều khiển tự tính số xung theo cảm biến nhiệt độ "
                  "dàn lạnh, ống hút, đầu đẩy và tần số máy nén, nhiệt độ trong phòng, ngoài trời.")
    AUTO = st.session_state.che_do_eev == "Auto"
if not AUTO:
    sb.slider("Số xung điều khiển EEV", 0, XUNG_MAX, step=1, key="xung_eev",
              help=f"0 – {XUNG_MAX} xung ứng với 0 – {XUNG_MAX / 100:.1f} vòng kim van (100 xung/vòng). "
                   f"Dưới {XUNG_CHET} xung kim van chưa rời đế, van đóng kín. "
                   f"Định mức {XUNG_DM} xung cho độ quá nhiệt khoảng 6 K.")
    _x = st.session_state.xung_eev
    sb.caption(f"**{fmt(_x / 100, 2)} vòng** · độ mở {do_mo_eev(_x) * 100:.0f} %"
               + (" · van đóng kín" if _x <= XUNG_CHET else "")
               + (f" · định mức {XUNG_DM} xung" if _x != XUNG_DM else " · đang ở định mức"))
    sb.button(f"Về định mức ({XUNG_DM} xung)", on_click=ve_xung_dinh_muc, width="stretch",
              disabled=_x == XUNG_DM)
else:
    sb.slider("Độ quá nhiệt mục tiêu SH (K)", 2.0, 10.0, step=0.5, key="sh_dat", format="%.1f",
              help="SH = t ống hút (cảm biến TH hút) − t giữa dàn lạnh (cảm biến TH dàn). "
                   "Bộ điều khiển mở thêm van khi SH lớn hơn mục tiêu, đóng bớt khi SH nhỏ hơn.")
    sb.slider("Nhiệt độ đầu đẩy bắt đầu mở thêm van (°C)", 85.0, 110.0, step=1.0, key="td_dk", format="%.0f",
              help=f"Khi cảm biến TD vượt ngưỡng này, bộ điều khiển mở thêm van để hạ nhiệt độ đầu đẩy "
                   f"(chấp nhận SH giảm, tối thiểu {SH_MIN_TD:.0f} K). Bảo vệ ngắt máy nén ở {TD_BAO_VE:.0f} °C.")
    o_trang_thai_eev = sb.empty()

if not kt:
    sb.markdown("### 🛠️ Kịch bản sự cố")
    sb.selectbox("Chọn kịch bản", list(KICH_BAN), key="kich_ban", on_change=ap_dung_kich_ban)
    with sb.expander("Tình trạng thiết bị (điều chỉnh mức độ)", expanded=False):
        st.slider("Lượng gas nạp (% định mức)", 40, 140, key="luong_gas")
        st.slider("Mức bẩn dàn nóng (%)", 0, 100, key="ban_dan_nong")
        st.slider("Mức bẩn dàn lạnh / lọc gió (%)", 0, 100, key="ban_dan_lanh")
        st.slider("Mức nghẹt van tiết lưu / phin lọc (%)", 0, 90, key="nghet_tiet_luu")
        st.slider("Mức suy giảm máy nén (%)", 0, 80, key="may_nen_yeu")
        st.slider("Van EEV hỏng – kim van kẹt tại (xung)", 0, 450, step=5, key="eev_ket",
                  help="Cuộn dây / động cơ bước của van EEV hỏng: kim van đứng yên tại vị trí này, bo mạch vẫn phát xung "
                       "nhưng van không đổi độ mở. 0 = van bình thường.")
        if HT_AUTO:
            st.slider("Quạt dàn nóng – tốc độ tối đa còn đạt (%)", 0, 100, key="quat_nong",
                      help="Chế độ Auto tự chọn tốc độ quạt; giá trị này mô phỏng quạt hỏng/yếu (giới hạn tốc độ).")
            st.slider("Quạt dàn lạnh – tốc độ tối đa còn đạt (%)", 0, 100, key="quat_lanh",
                      help="Chế độ Auto tự chọn tốc độ quạt; giá trị này mô phỏng quạt hỏng/yếu (giới hạn tốc độ).")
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
    tan_so=(float(ss.tan_so) if not HT_AUTO else 60.0) if ss.chay else 0.0,
    t_phong=float(ss.t_phong), t_ngoai=float(ss.t_ngoai),
    xung_eev=float(ss.xung_eev), che_do_eev="auto" if AUTO else "manual",
    sh_dat=float(ss.sh_dat), td_dk=float(ss.td_dk),
    che_do_ht="auto" if HT_AUTO else "manual", t_dat=float(ss.t_dat),
    rm_mode=ss.rm_mode, rm_quat=ss.rm_quat, rm_turbo=bool(ss.rm_turbo), rm_eco=bool(ss.rm_eco),
    rm_sleep=bool(ss.rm_sleep),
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
    st.session_state.update(che_do_mp="thoi_gian", tg_reset=st.session_state.tg_reset + 1)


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
if chay:
    st.caption("Số nhỏ dưới mỗi thông số: chênh lệch so với trạng thái chuẩn "
               "(cùng điều kiện vận hành, thiết bị không sự cố).")

# --------------------------------------------------------------------------
# Nhật ký điều khiển: ghi mỗi khi trạng thái vận hành thay đổi
# --------------------------------------------------------------------------
TEN_SU_CO = {"luong_gas": ("Lượng gas", "%", 100), "ban_dan_nong": ("Bẩn dàn nóng", "%", 0),
             "ban_dan_lanh": ("Bẩn dàn lạnh", "%", 0), "nghet_tiet_luu": ("Nghẹt tiết lưu", "%", 0),
             "may_nen_yeu": ("Máy nén yếu", "%", 0), "quat_nong": ("Quạt DN tối đa", "%", 100),
             "quat_lanh": ("Quạt DL tối đa", "%", 100), "eev_ket": ("EEV kẹt tại", "xung", 0)}
_su_co = [f"{TEN_SU_CO[k][0]} {gia_tri[k]:.0f} {TEN_SU_CO[k][1]}" for k in TEN_SU_CO
          if abs(gia_tri[k] - TEN_SU_CO[k][2]) > 0.5 and not (k in ("quat_nong", "quat_lanh") and not HT_AUTO)]
_ban_ghi = ban_ghi(kq, ts, "; ".join(_su_co) if _su_co else "Bình thường", an=kt)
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
    if HT_AUTO:
        st.info("Chế độ vận hành Auto: ở cùng nhiệt độ phòng, bộ điều khiển chọn cùng tần số máy nén như khi bình thường, "
                "nên dấu hiệu sự cố giống bảng van EEV Auto dưới đây. Trong thực tế, sự cố làm giảm năng suất lạnh nên phòng "
                "lâu đạt nhiệt độ cài đặt – máy chạy tần số cao lâu hơn, tốn điện hơn.")
    if AUTO:
        st.markdown("**Van EEV chế độ Auto** – bộ điều khiển giữ độ quá nhiệt ở mục tiêu, nên dấu hiệu sự cố "
                    "chuyển sang **số xung EEV** (đọc ở chế độ kiểm tra/bảo trì của máy).")
        st.dataframe(pd.DataFrame([
            ["Thiếu gas (rò rỉ)", "↓", "↓", "↑ (không giữ được)", "↓↓ (≈ 0)", "↓", "↑↑ (450)", "Mắt ga có bọt; đầu đẩy nóng"],
            ["Dư gas (nạp quá)", "≈", "↑↑", "≈ mục tiêu", "↑↑", "↑", "↓", "Dàn nóng ngập lỏng các lượt cuối"],
            ["Dàn nóng bám bẩn", "↑", "↑↑", "≈ mục tiêu", "≈", "↑", "↓", "Chênh lệch tk – t ngoài trời lớn"],
            ["Quạt dàn nóng hỏng", "↑", "↑↑↑", "↓", "↓", "↑↑", "↓", "Quạt không quay; rơ-le áp cao tác động"],
            ["Nghẹt van tiết lưu / phin lọc", "↓↓", "≈", "↑↑ (không giữ được)", "↑↑", "≈", "↑↑ (450)", "Mắt ga trong; phin lọc đọng sương; TD rất cao"],
            ["Dàn lạnh bẩn / lọc gió tắc", "↓↓", "↓", "≈ mục tiêu", "↓", "↓", "↓↓", "Gió cấp yếu, lạnh sâu"],
            ["Quạt dàn lạnh yếu", "↓↓", "↓", "≈ mục tiêu", "↓", "↓", "↓↓", "Gió cấp yếu; dàn lạnh đóng tuyết"],
            ["Máy nén yếu (hở van, mòn)", "↑", "↓", "≈ mục tiêu", "≈", "↓", "↓", "Chênh áp Pk – Po nhỏ; năng suất lạnh giảm"],
            ["Hư hỏng van EEV (kẹt gần đóng)", "↓↓", "≈", "↑↑ (không giữ được)", "↑", "↓", "↑↑ (450)",
             "Bo mạch phát xung nhưng SH không đổi; không nghe tiếng tích tích khi bật/tắt máy; đo cuộn dây EEV hở mạch hoặc lệch điện trở; TD rất cao"],
        ], columns=["Tình trạng", "Áp hút", "Áp đẩy", "Độ quá nhiệt", "Độ quá lạnh", "Dòng điện", "Xung EEV", "Dấu hiệu khác"]),
            hide_index=True, width="stretch")
        st.caption("EEV mở tối đa mà độ quá nhiệt vẫn cao: thiếu gas (độ quá lạnh ≈ 0, mắt ga có bọt) hoặc nghẹt đường lỏng "
                   "(độ quá lạnh cao, mắt ga trong). EEV đóng bớt so với bình thường: phía dàn lạnh thiếu tải (dàn bẩn, quạt yếu – "
                   "áp hút thấp) hoặc phía dàn nóng giải nhiệt kém / dư gas (áp đẩy cao) hoặc máy nén yếu (áp hút cao, áp đẩy thấp).")
    else:
        st.markdown("**Van EEV chế độ Manual** – giữ nguyên số xung, van không tự bám độ quá nhiệt.")
        st.dataframe(pd.DataFrame([
            ["Thiếu gas (rò rỉ)", "↓", "↓", "↑↑", "↓↓ (≈ 0)", "↓", "Mắt ga có bọt; đầu đẩy nóng; dàn lạnh chỉ lạnh phần đầu"],
            ["Dư gas (nạp quá)", "≈", "↑↑", "↓", "↑↑", "↑", "Dàn nóng ngập lỏng ở các lượt cuối; đường hút lạnh, đọng sương"],
            ["Dàn nóng bám bẩn", "↑", "↑↑", "↓", "↓", "↑", "Chênh lệch tk – t ngoài trời lớn; gió qua dàn yếu"],
            ["Quạt dàn nóng hỏng", "↑", "↑↑↑", "↓↓", "↓", "↑↑", "Quạt không quay; rơ-le áp cao tác động"],
            ["Nghẹt van tiết lưu / phin lọc", "↓↓", "↓", "↑↑", "↑↑", "↓", "Mắt ga trong; phin lọc lạnh, đọng sương đầu ra; đầu đẩy rất nóng"],
            ["Dàn lạnh bẩn / lọc gió tắc", "↓", "↓", "↓↓ (≈ 0)", "↓", "↓", "Gió cấp yếu; đường hút đọng sương"],
            ["Quạt dàn lạnh yếu", "↓↓", "↓", "↓↓ (≈ 0)", "↓", "↓", "Gió cấp yếu, lạnh sâu; dàn lạnh đóng tuyết"],
            ["Máy nén yếu (hở van, mòn)", "↑↑", "↓", "↓ (≈ 0)", "↓ (≈ 0)", "↓", "Chênh áp Pk – Po nhỏ; năng suất lạnh, COP giảm; đầu đẩy không nóng"],
            ["Hư hỏng van EEV (kẹt gần đóng)", "↓↓", "≈", "↑↑", "↑", "↓", "Đổi số xung nhưng áp hút, SH không đổi; đo cuộn dây EEV hở mạch / lệch điện trở; TD rất cao"],
        ], columns=["Tình trạng", "Áp hút", "Áp đẩy", "Độ quá nhiệt", "Độ quá lạnh", "Dòng điện", "Dấu hiệu khác"]),
            hide_index=True, width="stretch")
        st.caption("Thiếu gas và nghẹt tiết lưu đều có áp hút thấp, độ quá nhiệt cao: thiếu gas có độ quá lạnh ≈ 0, mắt ga có bọt; "
                   "nghẹt tiết lưu có độ quá lạnh cao, mắt ga trong. Thiếu gas và máy nén yếu đều có độ quá lạnh ≈ 0, dòng điện thấp: "
                   "thiếu gas có áp hút thấp, độ quá nhiệt cao; máy nén yếu có áp hút cao, áp đẩy thấp, độ quá nhiệt ≈ 0. "
                   "Dư gas có áp đẩy và độ quá lạnh cao; dàn lạnh bẩn có cả áp hút và áp đẩy giảm.")

with tab6:
    st.markdown("**Diễn giải quyết định của bộ điều khiển ở trạng thái hiện tại**")
    st.markdown(f"Trạng thái: **{trang_thai(kq)}**  \n" + "  \n".join(f"{i}. {g}" for i, g in enumerate(giai_thich(kq, ts), 1)))
    nk = st.session_state.nhat_ky
    st.markdown(f"**Nhật ký phiên làm việc** – {len(nk)} bản ghi (mới nhất ở trên; tự ghi mỗi khi thay đổi chế độ, "
                "thông số hoặc tình trạng thiết bị; tối đa 500 bản ghi)")
    if nk:
        bang_nk = pd.DataFrame(nk[::-1])
        st.dataframe(bang_nk.drop(columns=["Diễn giải điều khiển"]), hide_index=True, width="stretch", height=320)
        ten_file = f"AGVC_MoPhongAC_Inverter_nhat_ky_{nk[-1]['Thời gian'][:10].replace('/', '-')}"
        c1, c2, c3 = st.columns(3)
        c1.download_button("⬇️ Tải nhật ký CSV (Excel)", pd.DataFrame(nk).to_csv(index=False).encode("utf-8-sig"),
                           file_name=ten_file + ".csv", mime="text/csv", width="stretch")
        tieu_de = (f"NHẬT KÝ ĐIỀU KHIỂN – MÔ PHỎNG HOẠT ĐỘNG MÁY ĐIỀU HÒA KHÔNG KHÍ INVERTER (phiên bản {PHIEN_BAN})\n"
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

**Máy nén yếu:** mô phỏng bằng rò rỉ trong (hơi nén lọt ngược về buồng hút rồi bị nén lại) và hụt thể tích hút do mòn:
lưu lượng cấp giảm, áp hút tăng, áp đẩy giảm, dòng điện và COP giảm.

**Giả thiết đơn giản hóa:** bỏ qua tổn thất áp trên đường ống và dàn; ẩn nhiệt ở dàn lạnh tính gần đúng qua
hệ số nhiệt hiện SHR = 0,75; lượng gas nạp ảnh hưởng qua độ quá lạnh và mức ngập lỏng dàn ngưng; không mô phỏng
quá trình quá độ (khởi động, hồi dầu, phân bố gas khi dừng máy). Kết quả **đúng xu hướng, gần đúng về trị số**,
phù hợp mục đích giảng dạy và luyện chẩn đoán.
""")
