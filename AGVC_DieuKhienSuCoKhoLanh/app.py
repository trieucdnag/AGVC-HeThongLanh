"""
AGVC – MÔ HÌNH ĐIỀU KHIỂN VÀ GIẢ LẬP SỰ CỐ HỆ THỐNG KHO LẠNH
Mô hình thực hành 2 buồng (buồng mát + buồng đông), một máy nén kín 3 pha, R404A,
van điều chỉnh năng suất bypass gas nóng KVC, van phun lỏng, KVL, KVP, KVR/KVD, hồi nhiệt lỏng – hơi.
Tác giả: ThS. Lê Vĩnh Triều - Bộ môn Điện lạnh, Khoa Điện, Trường Cao đẳng nghề An Giang

Chạy:  streamlit run app.py
"""
import io
import json
import random
from datetime import timedelta
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
import streamlit.components.v1 as components
from plotly.subplots import make_subplots

from core.mo_hinh import BUONG, HP_NGAT, HP_DAT_LAI, TD_NGAT, M_NAP, M_BINH_CHUA, M_KVC_MAX, UA_NGUNG, I_RLA
from core.mo_phong import CaiDat, mo_phong, BAO_DONG, T_DUNG_MIN
from core.so_do import tao_html
from core.su_co import SU_CO
from core.thiet_ke import MAY_NEN, ThongSoTK, tinh_thiet_ke
from core.thuc_te import (KHOA, DON_VI_AP, MAC_DINH_MQTT, MqttFeed, dung_lai, chan_doan_cua_so, mqtt as _paho)

TRUONG = "Trường Cao đẳng nghề An Giang"
DON_VI = "Khoa Điện – Bộ môn Điện lạnh"
TAC_GIA = "ThS. Lê Vĩnh Triều"
CHUC_VU = "Trưởng bộ môn Điện lạnh"
PHIEN_BAN = "1.0"
APP_DIR = Path(__file__).resolve().parent
LOGO = APP_DIR / "logo_truong.png"

st.set_page_config(page_title="AGVC – Điều khiển và giả lập sự cố kho lạnh", layout="wide",
                   page_icon=str(LOGO) if LOGO.exists() else "❄️")
st.markdown("""
<style>
  .block-container{padding-top:1.4rem;padding-bottom:1rem;}
  div[data-testid="stMetricValue"]{font-size:1.3rem;}
  div[data-testid="stMetricLabel"] p{font-size:.85rem;}
</style>""", unsafe_allow_html=True)


def nhung_html(html: str, height: int, scrolling: bool = False):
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
def thiet_ke(ts: ThongSoTK) -> dict:
    return tinh_thiet_ke(ts)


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
# Cấu hình MQTT (config.json cạnh app.py – không đưa lên GitHub; mẫu: config.example.json)
# --------------------------------------------------------------------------
def doc_cau_hinh() -> dict:
    cfg = {"che_do_mac_dinh": "mo_phong", "mqtt": json.loads(json.dumps(MAC_DINH_MQTT))}
    f = APP_DIR / "config.json"
    if not f.exists():
        f = APP_DIR / "config.example.json"
    if f.exists():
        try:
            u = json.loads(f.read_text(encoding="utf-8"))
            cfg["che_do_mac_dinh"] = u.get("che_do_mac_dinh", cfg["che_do_mac_dinh"])
            cfg["mqtt"].update({k: v for k, v in u.get("mqtt", {}).items() if k != "keys"})
            cfg["mqtt"]["keys"].update(u.get("mqtt", {}).get("keys", {}))
        except Exception as e:
            st.warning(f"Không đọc được {f.name} ({e}) – dùng cấu hình mặc định.")
    try:                                   # Streamlit Cloud / .streamlit/secrets.toml
        if "mqtt" in st.secrets:
            m = dict(st.secrets["mqtt"])
            keys = dict(m.pop("keys", {}) or {})
            cfg["mqtt"].update(m)
            cfg["mqtt"]["keys"].update(keys)
    except Exception:
        pass
    return cfg


def luu_cau_hinh(mqtt_cfg: dict) -> tuple[bool, str]:
    f = APP_DIR / "config.json"
    try:
        data = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
    except Exception:
        data = {}
    data["che_do_mac_dinh"] = "thuc_te"
    data["mqtt"] = {**CFG["mqtt"], **mqtt_cfg}
    try:
        f.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        CFG["mqtt"].update(mqtt_cfg)
        return True, f"Đã lưu vào {f.name} – lần sau mở phần mềm tự điền."
    except OSError as e:
        return False, f"Không lưu được ({e}). Trên Streamlit Cloud hãy khai báo trong Secrets."


CFG = doc_cau_hinh()


@st.cache_resource
def get_feed() -> MqttFeed:
    return MqttFeed()


# --------------------------------------------------------------------------
# Trạng thái mặc định
# --------------------------------------------------------------------------
MD = CaiDat()
MAC_DINH = dict(
    thoi_gian=4, khoi_dong="nong", T_mt=MD.T_mt, sh_txv=MD.sh_txv, che_do_buong=MD.che_do_buong,
    mat_dat=MD.mat_dat, mat_vs=MD.mat_vs, tai_mat=int(MD.tai_mat), hx_mat=MD.hx_mat, te_kvp=MD.te_kvp,
    dong_dat=MD.dong_dat, dong_vs=MD.dong_vs, tai_dong=int(MD.tai_dong), hx_dong=MD.hx_dong,
    xa_da=MD.xa_da, dong_chu_ky=MD.dong_chu_ky, dong_xd_max=int(MD.dong_xd_max), dong_kt=MD.dong_kt,
    dong_nho_giot=int(MD.dong_nho_giot), dong_tre_quat=int(MD.dong_tre_quat), dong_t_quat=MD.dong_t_quat,
    kvc_bat=MD.kvc_bat, te_kvc=MD.te_kvc, phun_long=MD.phun_long, te_kvl=MD.te_kvl, tc_kvr=MD.tc_kvr,
    dk_may_nen=MD.dk_may_nen, te_ngat=MD.te_ngat, te_dong=MD.te_dong,
    su_co="binh_thuong", muc=0.0, t_su_co=1.0,
    che_do_kt=False, dap_an=None, an_muc=0.0, an_t=1.0, ket_qua_kt=None,
    che_do_app="thuc_te" if CFG.get("che_do_mac_dinh") == "thuc_te" else "mo_phong",
    tt_cua_so=60, tt_auto=True,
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
        muc = float(np.clip(m.mac_dinh + random.uniform(-0.1, 0.1) * (m.max - m.min), m.min, m.max))
        muc = float(round(muc / m.buoc) * m.buoc)
    t_max = max(0.5, float(ss.thoi_gian) - 1.5)
    ss.update(che_do_kt=True, dap_an=key, an_muc=muc, an_t=random.choice([x for x in (0.5, 1.0, 1.5, 2.0) if x <= t_max]),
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

sb.radio("Chế độ", ["mo_phong", "thuc_te"], key="che_do_app",
         format_func={"mo_phong": "🖥️ Chạy mô phỏng", "thuc_te": "📡 Thông số thực tế (MQTT – HiveMQ)"}.get,
         help="Chạy mô phỏng: phần mềm tự tính diễn biến hệ thống. Thông số thực tế: nhận số đo từ mô hình qua "
              "MQTT, dựng lại chu trình trên sơ đồ, so sánh với mô hình chuẩn và gợi ý chẩn đoán.")
THUC_TE = ss.che_do_app == "thuc_te"
kt = ss.che_do_kt and not THUC_TE
if THUC_TE:
    from core.giao_dien_thuc_te import che_do_thuc_te, thanh_ben_mqtt
    KET_NOI = thanh_ben_mqtt(st, ss, sb, CFG, luu_cau_hinh, get_feed(), _paho)
sb.markdown("### ⚙️ Cấu hình")
sb.caption("R404A · máy nén kín 3 pha 380 V (34,5 cm³) · buồng mát +2 °C và buồng đông −18 °C · "
           "tham khảo mô hình thực hành điều chỉnh năng suất ET 422")
sb.slider("Độ quá nhiệt tĩnh van TXV (K)", 2.0, 10.0, step=0.5, key="sh_txv", format="%.1f")
don_vi = sb.selectbox("Đơn vị áp suất", ["bar", "psi", "kgf", "MPa"],
                      format_func={"bar": "bar (dư)", "psi": "psi (dư)", "kgf": "kgf/cm² (dư)",
                                   "MPa": "MPa (tuyệt đối)"}.get)
nen = sb.radio("Nền sơ đồ", ["trang", "den"], horizontal=True, key="nen_so_do",
               format_func=lambda v: "⬛ Đen" if v == "den" else "⬜ Trắng")

sb.markdown("### 🕒 Mô phỏng" if not THUC_TE else "### 🏭 Mô hình – giá trị đặt")
if THUC_TE:
    sb.caption("Các giá trị đặt dưới đây dùng làm ngưỡng báo động và để giải mô hình chuẩn so sánh với số đo. "
               "Đặt đúng như trên thiết bị.")
else:
    sb.select_slider("Thời gian mô phỏng (giờ)", [2, 4, 6, 8, 12], key="thoi_gian")
    sb.radio("Trạng thái ban đầu", ["nong", "dat"], key="khoi_dong",
             format_func=lambda v: "Khởi động từ nhiệt độ phòng" if v == "nong" else "Đang vận hành ổn định")
sb.slider("Nhiệt độ phòng thực hành (°C)", 15.0, 40.0, step=0.5, key="T_mt", format="%.1f",
          help="Ở chế độ thực tế chỉ dùng khi mô hình không gửi TT12 (không khí vào dàn ngưng)." if THUC_TE else None)
sb.radio("Buồng sử dụng", ["song_song", "mat", "dong"], key="che_do_buong",
         format_func={"song_song": "Cả hai buồng", "mat": "Chỉ buồng mát", "dong": "Chỉ buồng đông"}.get)

with sb.expander("❄️ Buồng mát", expanded=False):
    st.slider("Nhiệt độ đặt (°C)", -2.0, 8.0, step=0.5, key="mat_dat", format="%.1f")
    st.slider("Vi sai thermostat (K)", 1.0, 5.0, step=0.5, key="mat_vs", format="%.1f")
    st.slider("Điện trở tải giả (W)", 0, 200, step=10, key="tai_mat")
    st.slider("KVP giữ nhiệt độ bay hơi ≥ (°C)", -16.0, -2.0, step=1.0, key="te_kvp", format="%.0f",
              help="Van điều chỉnh áp suất bay hơi KVP trên ống hút buồng mát.")
    st.checkbox("Dùng bộ hồi nhiệt lỏng – hơi (HX)", key="hx_mat")
with sb.expander("🧊 Buồng đông", expanded=False):
    st.slider("Nhiệt độ đặt (°C) ", -26.0, -12.0, step=0.5, key="dong_dat", format="%.1f")
    st.slider("Vi sai thermostat (K) ", 1.0, 5.0, step=0.5, key="dong_vs", format="%.1f")
    st.slider("Điện trở tải giả (W) ", 0, 200, step=10, key="tai_dong")
    st.checkbox("Dùng bộ hồi nhiệt lỏng – hơi (HX) ", key="hx_dong")
    st.radio("Xả đá", ["dien_tro", "gas_nong"], key="xa_da", horizontal=True,
             format_func={"dien_tro": "Điện trở", "gas_nong": "Gas nóng"}.get)
    st.slider("Chu kỳ xả đá (giờ)", 1.0, 8.0, step=0.5, key="dong_chu_ky", format="%.1f")
    st.slider("Thời gian xả đá tối đa (phút)", 5, 40, step=5, key="dong_xd_max")
    st.slider("Nhiệt độ dàn kết thúc xả đá (°C)", 2.0, 15.0, step=1.0, key="dong_kt", format="%.0f")
    st.slider("Thời gian nhỏ giọt (phút)", 0, 10, key="dong_nho_giot")
    st.slider("Trễ quạt tối đa sau xả đá (phút)", 0, 10, key="dong_tre_quat")
    st.slider("Quạt chạy lại khi dàn ≤ (°C)", -15.0, 0.0, step=1.0, key="dong_t_quat", format="%.0f")
with sb.expander("🎚️ Điều chỉnh năng suất – van điều chỉnh", expanded=True):
    st.checkbox("Van KVC bypass gas nóng làm việc", key="kvc_bat",
                help="Bỏ chọn = đóng van chặn trên đường bypass (thí nghiệm không có điều chỉnh năng suất).")
    st.slider("KVC mở khi áp suất hút (bão hòa) ≤ (°C)", -38.0, -24.0, step=1.0, key="te_kvc", format="%.0f")
    st.checkbox("Van phun lỏng làm mát hơi hút", key="phun_long")
    st.slider("KVL giới hạn áp suất vào máy nén (°C bão hòa)", -20.0, -5.0, step=1.0, key="te_kvl", format="%.0f")
    st.slider("KVR giữ nhiệt độ ngưng tụ ≥ (°C)", 20.0, 40.0, step=1.0, key="tc_kvr", format="%.0f")
with sb.expander("🔌 Điều khiển máy nén", expanded=False):
    st.radio("Máy nén chạy theo", ["thermostat", "ap_suat"], key="dk_may_nen",
             format_func={"thermostat": "Thermostat (rơ-le trung gian)", "ap_suat": "Rơ-le áp suất thấp (pump-down)"}.get)
    st.slider("LP ngắt khi bão hòa hút ≤ (°C)", -45.0, -34.0, step=1.0, key="te_ngat", format="%.0f")
    st.slider("LP đóng khi bão hòa hút ≥ (°C)", -32.0, -18.0, step=1.0, key="te_dong", format="%.0f")

ten_ds = {k: s.ten for k, s in SU_CO.items()}


def cai_dat_hien_tai(**them) -> CaiDat:
    return CaiDat(
        thoi_gian=float(ss.thoi_gian), khoi_dong=ss.khoi_dong, T_mt=float(ss.T_mt), sh_txv=float(ss.sh_txv),
        che_do_buong=ss.che_do_buong,
        mat_dat=float(ss.mat_dat), mat_vs=float(ss.mat_vs), dong_dat=float(ss.dong_dat), dong_vs=float(ss.dong_vs),
        tai_mat=float(ss.tai_mat), tai_dong=float(ss.tai_dong), hx_mat=bool(ss.hx_mat), hx_dong=bool(ss.hx_dong),
        te_kvp=float(ss.te_kvp), kvc_bat=bool(ss.kvc_bat), te_kvc=float(ss.te_kvc), phun_long=bool(ss.phun_long),
        te_kvl=float(ss.te_kvl), tc_kvr=float(ss.tc_kvr), dk_may_nen=ss.dk_may_nen,
        te_ngat=float(ss.te_ngat), te_dong=float(ss.te_dong),
        xa_da=ss.xa_da, dong_chu_ky=float(ss.dong_chu_ky), dong_xd_max=float(ss.dong_xd_max),
        dong_kt=float(ss.dong_kt), dong_nho_giot=float(ss.dong_nho_giot), dong_tre_quat=float(ss.dong_tre_quat),
        dong_t_quat=float(ss.dong_t_quat), **them)


if THUC_TE:
    che_do_thuc_te(st, ss, cai_dat_hien_tai(), KET_NOI, get_feed(),
                   dict(nen=nen, don_vi=don_vi, nhung_html=nhung_html, fmt=fmt, gio_phut=gio_phut,
                        tieu_de=agvc_header))
    st.stop()

if not kt:
    sb.markdown("### 🛠️ Sự cố")
    sb.selectbox("Kịch bản", list(SU_CO), key="su_co", format_func=ten_ds.get, on_change=chon_su_co)
    sc = SU_CO[ss.su_co]
    if sc.muc:
        m = sc.muc
        sb.slider(f"{m.nhan}" + (f" ({m.don_vi})" if m.don_vi else ""), float(m.min), float(m.max),
                  step=float(m.buoc), key="muc")
    if ss.su_co != "binh_thuong":
        sb.slider("Thời điểm xuất hiện (giờ thứ)", 0.0, float(ss.thoi_gian) - 0.5, step=0.25, key="t_su_co",
                  format="%.2f")
    sb.markdown("### 🎓 Chế độ kiểm tra")
    sb.button("Tạo sự cố ngẫu nhiên (ẩn nguyên nhân)", on_click=tao_su_co_ngau_nhien, width="stretch")
else:
    sb.markdown("### 🎓 Chế độ kiểm tra đang bật")
    sb.info("Tên và thời điểm xuất hiện sự cố đã được ẩn. Phát lại diễn biến, quan sát các đồng hồ áp suất, "
            "lưu lượng kế, mắt ga, độ mở KVC, chu kỳ máy nén… rồi chẩn đoán ở khung dưới sơ đồ.")
    sb.button("Thoát chế độ kiểm tra", on_click=thoat_kiem_tra, width="stretch")

# --------------------------------------------------------------------------
# Mô phỏng
# --------------------------------------------------------------------------
loi_cd = []
if ss.te_dong <= ss.te_ngat + 4:
    loi_cd.append("ngưỡng đóng LP phải cao hơn ngưỡng ngắt ít nhất 4 K")
if ss.kvc_bat and ss.te_kvc <= ss.te_ngat:
    loi_cd.append("KVC phải mở trước khi rơ-le LP ngắt (đặt KVC cao hơn ngưỡng ngắt LP)")
if ss.te_kvp <= ss.te_kvc:
    loi_cd.append("KVP buồng mát nên đặt cao hơn điểm đặt KVC")
su_co, muc, t_sc = (ss.dap_an, ss.an_muc, ss.an_t) if kt else (ss.su_co, float(ss.muc), float(ss.t_su_co))
cd = cai_dat_hien_tai(su_co=su_co, muc=muc, t_su_co=min(t_sc, float(ss.thoi_gian) - 0.25))
with st.spinner(f"Đang mô phỏng {ss.thoi_gian} giờ vận hành…"):
    kq = chay_mo_phong(cd)
g = pd.DataFrame(kq["ghi"])
g["gio"] = g["t"] / 3600
tk = kq["thong_ke"]
su_kien = [e for e in kq["su_kien"] if not (kt and e[3] == "an")]
dung_m, dung_d = cd.che_do_buong in ("song_song", "mat"), cd.che_do_buong in ("song_song", "dong")

# --------------------------------------------------------------------------
# Tiêu đề, chỉ số tổng hợp
# --------------------------------------------------------------------------
agvc_header('Mô hình điều khiển và giả lập sự cố hệ thống kho lạnh',
            f"Hai buồng (mát / đông) dùng chung một máy nén kín 3 pha · R404A · điều chỉnh năng suất bằng van bypass "
            f"gas nóng KVC + van phun lỏng · KVL, KVP, KVR/KVD · mô phỏng {ss.thoi_gian} giờ, bước tính {kq['DT']:.0f} s")
if loi_cd:
    st.warning("Cài đặt chưa hợp lý: " + "; ".join(loi_cd) + ".", icon="⚠️")

bd_tong = 0
for b in kq["ghi"]["bd"]:
    bd_tong |= b
nua = g[g.t >= g.t.iloc[-1] / 2]
c = st.columns(6)
for j, (s, ten, dung) in enumerate((("m", "Buồng mát", dung_m), ("d", "Buồng đông", dung_d))):
    if dung:
        c[j].metric(f"{ten} – TB nửa sau", f"{fmt(nua['T_kk_' + s].mean())} °C",
                    f"{fmt(nua['T_kk_' + s].min())} … {fmt(nua['T_kk_' + s].max())} °C", delta_color="off")
    else:
        c[j].metric(ten, "không dùng")
c[2].metric("Điện năng máy nén", f"{fmt(tk['E_kwh'], 2)} kWh", f"TB {fmt(tk['E_kwh'] / ss.thoi_gian, 2)} kW",
            delta_color="off")
c[3].metric("COP trung bình", fmt(tk["COP"], 2), f"năng suất lạnh {fmt(tk['Q_kwh'], 2)} kWh", delta_color="off")
c[4].metric("Điện năng cho gas bypass", f"{fmt(tk['E_bp'] / tk['E_kwh'] * 100 if tk['E_kwh'] else 0, 0)} %",
            f"{tk['so_kd']} lần khởi động máy nén", delta_color="off")
so_bd = bin(bd_tong).count("1")
c[5].metric("Loại báo động xuất hiện", f"{so_bd}", "xem nhật ký" if so_bd else "không có",
            delta_color="inverse" if so_bd else "off")

nhung_html(tao_html(kq, an=kt, nen=nen, don_vi=don_vi), height=1420, scrolling=True)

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
tab1, tab2, tab3, tab4, tab5, tab6, tab7 = st.tabs(
    ["📈 Diễn biến theo thời gian", "📊 Thống kê vận hành", "📜 Nhật ký sự kiện", "🔍 Dấu hiệu nhận biết sự cố",
     "🧭 Nguyên lý – bài thực hành", "📐 Tính toán thiết bị thực tế", "ℹ️ Về mô hình"])

with tab1:
    fig = make_subplots(rows=6, cols=1, shared_xaxes=True, vertical_spacing=0.025,
                        subplot_titles=["Nhiệt độ không khí và mẫu thử (°C)",
                                        "Nhiệt độ bão hòa: ngưng tụ, ống hút, vào máy nén, từng dàn (°C)",
                                        "Lưu lượng (kg/h): máy nén, qua dàn, gas nóng KVC, phun lỏng",
                                        "Độ quá nhiệt ra dàn lạnh (K)",
                                        "Công suất điện, năng suất lạnh (kW) và dòng điện (A)",
                                        "Nhiệt độ đầu đẩy và hơi hút vào máy nén (°C)"],
                        row_heights=[0.2, 0.2, 0.16, 0.13, 0.16, 0.15])
    x = g.gio
    for col, ten, mau, dash, dung in [("T_kk_m", "KK buồng mát", "#20c997", None, dung_m),
                                      ("T_hang_m", "Mẫu thử buồng mát", "#20c997", "dot", dung_m),
                                      ("T_kk_d", "KK buồng đông", "#4c8dff", None, dung_d),
                                      ("T_hang_d", "Mẫu thử buồng đông", "#4c8dff", "dot", dung_d)]:
        if dung:
            fig.add_trace(go.Scatter(x=x, y=g[col], name=ten, line=dict(color=mau, width=1.4, dash=dash)), 1, 1)
    for col, ten, mau in [("Tc", "tk ngưng tụ", "#ff6b6b"), ("Te_hut", "bão hòa ống hút", "#adb5bd"),
                          ("Te_mn", "bão hòa vào máy nén (sau KVL)", "#7048e8"),
                          ("Te_m", "to dàn mát", "#20c997"), ("Te_d", "to dàn đông", "#4c8dff")]:
        fig.add_trace(go.Scatter(x=x, y=g[col], name=ten, line=dict(color=mau, width=1.2)), 2, 1)
    for col, ten, mau in [("m", "Máy nén", "#ff922b"), ("m_bp", "Gas nóng KVC", "#e64980"),
                          ("m_inj", "Phun lỏng", "#fab005")]:
        fig.add_trace(go.Scatter(x=x, y=g[col] * 3600, name=ten, line=dict(color=mau, width=1.2)), 3, 1)
    fig.add_trace(go.Scatter(x=x, y=(g.m_m + g.m_d) * 3600, name="Qua 2 dàn", line=dict(color="#4dabf7", width=1.2)), 3, 1)
    if dung_m:
        fig.add_trace(go.Scatter(x=x, y=g.SH_m, name="SH buồng mát", line=dict(color="#20c997", width=1.2)), 4, 1)
    if dung_d:
        fig.add_trace(go.Scatter(x=x, y=g.SH_d, name="SH buồng đông", line=dict(color="#4c8dff", width=1.2)), 4, 1)
    fig.add_trace(go.Scatter(x=x, y=g.W, name="Điện máy nén (kW)", line=dict(color="#ff6b6b", width=1.2)), 5, 1)
    fig.add_trace(go.Scatter(x=x, y=g.Q_m + g.Q_d, name="Năng suất lạnh (kW)", line=dict(color="#4dabf7", width=1.2)), 5, 1)
    fig.add_trace(go.Scatter(x=x, y=g.I, name="Dòng điện (A)", line=dict(color="#868e96", width=1, dash="dot")), 5, 1)
    fig.add_trace(go.Scatter(x=x, y=g.T_day, name="Đầu đẩy", line=dict(color="#e03131", width=1.2)), 6, 1)
    fig.add_trace(go.Scatter(x=x, y=g.T_hut, name="Hơi hút vào máy nén", line=dict(color="#15aabf", width=1.2)), 6, 1)
    fig.update_xaxes(title_text="Thời gian (giờ)", row=6, col=1)
    fig.update_layout(height=1250, margin=dict(l=10, r=10, t=40, b=30), hovermode="x unified",
                      legend=dict(x=1.01, y=1, xanchor="left", font=dict(size=11)))
    st.plotly_chart(fig, width="stretch")
    buf = io.StringIO()
    g.drop(columns=["bd"]).to_csv(buf, index=False)
    st.download_button("⬇️ Tải số liệu mô phỏng (CSV)", buf.getvalue().encode("utf-8-sig"),
                       file_name="AGVC_DieuKhienSuCoKhoLanh_so_lieu.csv", mime="text/csv")

with tab2:
    chay = g[g.mn == 1]
    st.markdown("##### Máy nén")
    st.markdown(
        f"- Thời gian chạy {fmt(len(chay) / max(1, len(g)) * 100, 0)} % · {tk['so_kd']} lần khởi động "
        f"({fmt(tk['so_kd'] / ss.thoi_gian, 1)} lần/giờ)\n"
        f"- Khi chạy: công suất TB {fmt(chay.W.mean(), 2)} kW · dòng TB {fmt(chay.I.mean(), 2)} A (định mức {fmt(I_RLA, 1)} A) · "
        f"đầu đẩy cao nhất {fmt(g.T_day.max(), 0)} °C\n"
        f"- Lưu lượng máy nén TB {fmt(chay.m.mean() * 3600, 1)} kg/h, trong đó gas nóng KVC "
        f"{fmt(chay.m_bp.mean() * 3600, 1)} kg/h và phun lỏng {fmt(chay.m_inj.mean() * 3600, 1)} kg/h\n"
        f"- Điện năng {fmt(tk['E_kwh'], 2)} kWh, phần tiêu tốn cho gas bypass ≈ {fmt(tk['E_bp'], 2)} kWh → "
        f"COP {fmt(tk['COP'], 2)}")
    st.markdown("##### Hai buồng")
    hang = []
    for s, i, dung in (("m", "mat", dung_m), ("d", "dong", dung_d)):
        if not dung:
            continue
        k = tk["buong"][i]
        tg = k["tg_xd"]
        hang.append({
            "Buồng": BUONG[i].ten,
            "KK min / TB / max nửa sau (°C)": f"{fmt(nua['T_kk_' + s].min())} / {fmt(nua['T_kk_' + s].mean())} / {fmt(nua['T_kk_' + s].max())}",
            "Mẫu thử cuối kỳ (°C)": fmt(g['T_hang_' + s].iloc[-1]),
            "Thời gian van điện từ mở": f"{k['ty_le'] * 100:.0f} %",
            "SH TB (K)": fmt(g['SH_' + s].dropna().mean()),
            "Lưu lượng kế TB khi mở (L/h)": fmt(g['V_' + s][g['V_' + s] > 0].mean()),
            "Số lần xả đá": str(k["so_xd"]) if i == "dong" else "–",
            "Thời gian xả TB (phút)": fmt(np.mean(tg), 1) if tg else "–",
        })
    st.dataframe(pd.DataFrame(hang), hide_index=True, width="stretch")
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
                       file_name="AGVC_DieuKhienSuCoKhoLanh_nhat_ky.csv", mime="text/csv", width="stretch")
    dong_txt = ["NHẬT KÝ VẬN HÀNH – MÔ HÌNH ĐIỀU KHIỂN VÀ GIẢ LẬP SỰ CỐ HỆ THỐNG KHO LẠNH",
                f"{TRUONG} – {DON_VI} – {TAC_GIA}", ""]
    dong_txt += [f"{r['Thời điểm']}  [{r['Nhóm']}] {r['Nội dung']}" for _, r in df_sk.iterrows()]
    c2.download_button("⬇️ Nhật ký (TXT)", "\n".join(dong_txt).encode("utf-8"),
                       file_name="AGVC_DieuKhienSuCoKhoLanh_nhat_ky.txt", mime="text/plain", width="stretch")

with tab4:
    hien_tai = None if kt else cd.su_co
    for key, s in SU_CO.items():
        if key == "binh_thuong":
            continue
        with st.expander(f"{'▶ ' if key == hien_tai else ''}{s.ten}  ·  _{s.nhom}_", expanded=key == hien_tai):
            st.markdown(f"**Cơ chế:** {s.co_che}")
            st.markdown("**Dấu hiệu nhận biết:**\n" + "\n".join(f"- {d}" for d in s.dau_hieu))
            st.markdown(f"**Kiểm tra – xử lý:** {s.kiem_tra}")
            st.markdown(f"**Tạo sự cố trên thiết bị thực:** {s.gia_lap}")
    st.caption("Mẹo: dùng nút «⏭ sự kiện» trên sơ đồ để nhảy tới các thời điểm bộ điều khiển đổi trạng thái.")

with tab5:
    st.markdown(f"""
**1. Vì sao phải điều chỉnh năng suất?** Máy nén được chọn theo tải lớn nhất (kéo nhiệt cả hai buồng). Khi chỉ còn
một buồng hoặc tải nhỏ, máy nén hút nhiều hơn lượng hơi dàn lạnh sinh ra → áp suất hút giảm sâu, rơ-le LP ngắt, máy nén
chạy – dừng liên tục, nhiệt độ đầu đẩy tăng, dàn lạnh đóng băng.

**2. Van điều chỉnh năng suất KVC (bypass gas nóng)** – nối đường đẩy với đường hút, mở dần khi áp suất phía hút
xuống dưới giá trị đặt ({fmt(cd.te_kvc, 0)} °C bão hòa). Gas nóng bù vào phần lưu lượng mà dàn lạnh không dùng
→ áp suất hút được giữ, máy nén chạy liên tục êm. Đổi lại, điện năng cho phần gas bypass là năng lượng không sinh lạnh
(COP giảm). Năng suất bypass lớn nhất của van mô phỏng: {fmt(M_KVC_MAX * 3600, 0)} kg/h.

**3. Van phun lỏng** – gas nóng làm hơi hút rất nóng; van tiết lưu nhiệt phun lỏng vào đường hút, giữ hơi vào máy nén
≤ 10 °C, bảo vệ máy nén khỏi quá nhiệt.

**4. Van KVL (điều chỉnh áp suất khởi động / cacte)** – giới hạn áp suất vào máy nén ≤ {fmt(cd.te_kvl, 0)} °C bão hòa
khi khởi động buồng nóng hoặc sau xả đá, tránh quá tải động cơ.

**5. Van KVP (điều chỉnh áp suất bay hơi) buồng mát** – giữ to buồng mát ≥ {fmt(cd.te_kvp, 0)} °C dù ống hút chung
ở ≈ −30…−35 °C (do buồng đông), tránh dàn mát đóng băng và làm khô mẫu thử.

**6. Van KVR + KVD (giữ áp suất ngưng tụ)** – khi phòng lạnh, KVR tiết lưu cho lỏng ngập bớt dàn ngưng để giữ
tk ≥ {fmt(cd.tc_kvr, 0)} °C; KVD cấp gas nóng vào bình chứa giữ áp suất bình chứa, bảo đảm chênh áp cho van tiết lưu.

**7. Hồi nhiệt lỏng – hơi (HX)** – quá lạnh lỏng trước TXV và quá nhiệt hơi hút: tăng năng suất riêng q0, giảm hơi ẩm
về máy nén, nhưng làm tăng nhiệt độ hơi hút và đầu đẩy.

**8. Hai cách điều khiển máy nén**
- Thermostat: máy nén chỉ chạy khi có buồng gọi lạnh (thermostat → rơ-le trung gian), hút cạn 1 phút khi dừng.
- Rơ-le áp suất thấp (pump-down): thermostat chỉ đóng/mở van điện từ; máy nén chạy theo áp suất hút
  (ngắt ≤ {fmt(cd.te_ngat, 0)} °C, đóng ≥ {fmt(cd.te_dong, 0)} °C). **Có KVC, áp suất hút không xuống tới ngưỡng ngắt
  → máy nén chạy liên tục**; không có KVC → máy nén chạy ngắt liên tục.

**Gợi ý bài thực hành trên mô phỏng (và trên thiết bị thực)**
1. Song song 2 buồng, điều khiển bằng rơ-le áp suất: so sánh KVC làm việc / khóa KVC – số lần khởi động, áp suất hút, đầu đẩy, COP.
2. Chỉ buồng mát: quan sát độ mở KVC, lưu lượng gas nóng, van phun lỏng, phân chia lưu lượng máy nén.
3. Thay đổi điểm đặt KVP (−14 … −4 °C): ảnh hưởng tới tốc độ làm lạnh và tuyết bám dàn mát.
4. Bật / tắt bộ hồi nhiệt HX: độ quá lạnh, năng suất lạnh, nhiệt độ hơi hút (vẽ trên đồ thị lgP-h).
5. Hạ nhiệt độ phòng 15–20 °C: KVR giữ áp suất ngưng; thử đặt KVR thấp để thấy áp suất ngưng và lưu lượng TXV giảm.
6. Xả đá buồng đông bằng điện trở và bằng gas nóng: so sánh thời gian xả, tải máy nén.
7. Chế độ kiểm tra: sinh viên chẩn đoán 12 sự cố ẩn.
""")

with tab6:
    st.markdown("Tính toán thiết bị để chế tạo mô hình thực hành tương đương (tham khảo cấu hình mô hình ET 422). "
                "Thay đổi điều kiện thiết kế để tính lại.")
    c1, c2, c3, c4 = st.columns(4)
    t_mt_tk = c1.number_input("Nhiệt độ phòng thiết kế (°C)", 25.0, 40.0, 35.0, 1.0)
    dt_ng = c2.number_input("tk − t phòng (K)", 8.0, 16.0, 12.0, 1.0)
    tai_gia = c3.number_input("Tải giả lớn nhất mỗi buồng (W)", 0.0, 400.0, 200.0, 25.0)
    pu = c4.number_input("Chiều dày PU (mm)", 50.0, 120.0, 75.0, 5.0)
    tkq = thiet_ke(ThongSoTK(t_mt=t_mt_tk, dt_ngung=dt_ng, tai_gia_max=tai_gia, day_pu=pu / 1000))
    tsk = tkq["ts"]
    st.markdown("##### 1. Tải nhiệt hai buồng (W)")
    L = tkq["tai"]
    st.dataframe(pd.DataFrame([
        {"Thành phần": "Truyền qua vách PU", "Buồng mát": fmt(L["mat"]["Q1"], 0), "Buồng đông": fmt(L["dong"]["Q1"], 0)},
        {"Thành phần": "Cửa kính quan sát", "Buồng mát": fmt(L["mat"]["Q2"], 0), "Buồng đông": fmt(L["dong"]["Q2"], 0)},
        {"Thành phần": "Lọt khí, mở cửa", "Buồng mát": fmt(L["mat"]["Q3"], 0), "Buồng đông": fmt(L["dong"]["Q3"], 0)},
        {"Thành phần": "Quạt dàn lạnh", "Buồng mát": fmt(L["mat"]["Q4"], 0), "Buồng đông": fmt(L["dong"]["Q4"], 0)},
        {"Thành phần": "Mẫu thử", "Buồng mát": f"{fmt(L['mat']['Q5'], 0)} ({L['mat']['mau']})",
         "Buồng đông": f"{fmt(L['dong']['Q5'], 0)} ({L['dong']['mau']})"},
        {"Thành phần": f"Tổng × {fmt(tsk['du_phong'], 2)} + tải giả {fmt(tsk['tai_gia_max'], 0)} W",
         "Buồng mát": fmt(L["mat"]["Q_tk"], 0), "Buồng đông": fmt(L["dong"]["Q_tk"], 0)},
    ]), hide_index=True, width="stretch")
    st.markdown("##### 2. Chu trình và chọn máy nén")
    mn = tkq["mn"]
    st.markdown(
        f"- tk = {fmt(tkq['tc'], 0)} °C · to buồng mát {fmt(tkq['te_m'], 0)} °C (KVP) · to buồng đông {fmt(tkq['te_d'], 0)} °C "
        f"· ống hút {fmt(tkq['te_hut'], 0)} °C · SH {fmt(tsk['sh'], 0)} K · hồi nhiệt ε = {fmt(tsk['eps_hx'], 2)}\n"
        f"- Lưu lượng cần: buồng mát {fmt(tkq['m_m'] * 3600, 1)} kg/h, buồng đông {fmt(tkq['m_d'] * 3600, 1)} kg/h\n"
        f"- Máy nén chọn: **{MAY_NEN['ma']}** – {MAY_NEN['V_cm3']} cm³, {MAY_NEN['vong']} vg/ph, {MAY_NEN['nguon']}, "
        f"RLA {MAY_NEN['RLA']} A, LRA {MAY_NEN['LRA']} A\n"
        f"- Tại điểm thiết kế: {fmt(mn['m'] * 3600, 1)} kg/h, điện {fmt(mn['W'], 2)} kW, tỉ số nén {fmt(mn['pr'], 1)}, "
        f"đầu đẩy {fmt(mn['T2'], 0)} °C → **dư {fmt(tkq['du'] * 3600, 1)} kg/h** so với hai dàn: cần KVC.")
    st.dataframe(pd.DataFrame([{
        "Chế độ": ten, "Tải dàn (kW)": fmt(v["Q"], 2), "Qua dàn (kg/h)": fmt(v["m_dan"] * 3600, 1),
        "Máy nén tại điểm KVC (kg/h)": fmt(v["m_mn"] * 3600, 1), "Gas nóng KVC (kg/h)": fmt(v["bp"] * 3600, 1),
        "Tỉ lệ năng suất có ích": f"{v['ty_le'] * 100:.0f} %"} for ten, v in tkq["che_do"].items()]),
        hide_index=True, width="stretch")
    st.caption(f"KVC chọn loại có năng suất bypass ≥ {fmt(max(v['bp'] for v in tkq['che_do'].values()) * 3600, 0)} kg/h "
               f"(chế độ không tải) – ví dụ Danfoss KVC 12 (đầu nối 1/2\"). Mô hình máy nén hiệu chỉnh theo bảng hãng: "
               f"sai số năng suất < 2 %, điện < 4 %.")
    st.markdown("##### 3. Dàn ngưng, dàn lạnh, đường ống, lượng gas")
    o = tkq["ong"]
    st.dataframe(pd.DataFrame([
        {"Thiết bị": "Dàn ngưng gió", "Kết quả": f"Qk max {fmt(tkq['Qk_max'], 2)} kW (khi KVL giới hạn) · gió "
         f"{fmt(tkq['V_kk'], 0)} m³/h · LMTD {fmt(tkq['lmtd'], 1)} K · F ≈ {fmt(tkq['A_ngung'], 1)} m² (k = {fmt(tsk['k_ngung'], 0)} W/m²K)"},
        {"Thiết bị": "Dàn lạnh buồng mát", "Kết quả": f"F ≥ {fmt(tkq['A_dl']['mat'], 2)} m² · gió ≈ {fmt(tkq['V_dl']['mat'], 0)} m³/h"},
        {"Thiết bị": "Dàn lạnh buồng đông", "Kết quả": f"F ≥ {fmt(tkq['A_dl']['dong'], 2)} m² (bước cánh ≥ 6 mm) · gió ≈ {fmt(tkq['V_dl']['dong'], 0)} m³/h"},
        {"Thiết bị": "Ống hút chung", "Kết quả": f"{o['hut'][0]} – {fmt(o['hut'][2], 1)} m/s"},
        {"Thiết bị": "Ống đẩy", "Kết quả": f"{o['day'][0]} – {fmt(o['day'][2], 1)} m/s (dùng 3/8\" cho KVC, KVD rẽ nhánh)"},
        {"Thiết bị": "Ống lỏng", "Kết quả": f"{o['long'][0]} – {fmt(o['long'][2], 2)} m/s"},
        {"Thiết bị": "Ống hút nhánh mát / đông", "Kết quả": f"{o['hut_mat'][0]} ({fmt(o['hut_mat'][2], 1)} m/s) / {o['hut_dong'][0]} ({fmt(o['hut_dong'][2], 1)} m/s)"},
        {"Thiết bị": "Lượng gas nạp R404A", "Kết quả": f"≈ {fmt(tkq['M_nap'], 2)} kg · bình chứa ≥ {fmt(tkq['V_bc'], 1)} L → chọn 4 L"},
    ]), hide_index=True, width="stretch")
    st.markdown("##### 4. Giá trị đặt van và rơ-le")
    TEN_DAT = {"KVP": "KVP – áp suất bay hơi buồng mát", "KVC": "KVC – bắt đầu bypass gas nóng",
               "KVL": "KVL – giới hạn áp suất vào máy nén", "KVR": "KVR – áp suất ngưng tụ tối thiểu",
               "KVD": "KVD – áp suất bình chứa", "LP_ngat": "KP17W – LP ngắt", "LP_dong": "KP17W – LP đóng lại",
               "HP_ngat": "KP17W – HP ngắt"}
    st.dataframe(pd.DataFrame([{"Thiết bị": TEN_DAT.get(k, k), "Nhiệt độ bão hòa (°C)": fmt(v[0], 0), "Áp suất (bar dư)": fmt(v[1], 2)}
                               for k, v in tkq["cai_dat"].items()]), hide_index=True, width="stretch")
    st.markdown("##### 5. Phụ tải điện")
    st.dataframe(pd.DataFrame([{"Phụ tải": a, "Nguồn": b, "Dòng (A)": fmt(c_, 2), "Công suất (kW)": fmt(d, 2)}
                               for a, b, c_, d in tkq["tai_dien"]]), hide_index=True, width="stretch")
    st.caption("Bản thuyết minh đầy đủ (danh mục vật tư, sơ đồ điện, bố trí cảm biến, cách tạo 12 sự cố) xem tài liệu "
               "thiết kế kèm theo.")

with tab7:
    st.markdown(f"""
**Mô hình tính**
- Phía môi chất giải tựa ổn định mỗi bước {kq['DT']:.0f} s: cân bằng lưu lượng máy nén (hiệu chỉnh theo bảng hãng) với
  hai van TXV, KVP, KVL, gas nóng KVC (tỉ lệ theo áp suất) và van phun lỏng; áp suất hút có quán tính 25 s.
- Dàn lạnh tính theo ε-NTU, tuyết bám làm giảm truyền nhiệt và gió; dàn ngưng có quán tính nhiệt; KVR làm ngập bớt
  dàn ngưng khi phòng lạnh.
- Lượng gas phân bố giữa dàn ngưng, đường ống, dàn lạnh và bình chứa: thiếu gas → bình chứa cạn, hơi lẫn đường lỏng;
  dư gas → lỏng ngập dàn ngưng.
- Tính chất R404A: CoolProp, xấp xỉ đa thức để tính nhanh.

**Thông số mô hình**

| Thiết bị | Thông số |
|---|---|
| Máy nén | {MAY_NEN['ma']}, {MAY_NEN['V_cm3']} cm³, {MAY_NEN['nguon']} |
| Dàn ngưng | UA = {fmt(UA_NGUNG, 2)} kW/K, 1 quạt |
| Buồng mát / đông | 0,6 × 0,45 × 0,45 m trong, PU 75 mm, cửa kính; tải giả 0–200 W |
| Lượng gas nạp | {fmt(M_NAP, 2)} kg R404A; bình chứa 4 L (≈ {fmt(M_BINH_CHUA, 1)} kg lỏng ở mức an toàn) |
| Bảo vệ | HP {fmt(HP_NGAT, 1)} bar (tự phục hồi {fmt(HP_DAT_LAI, 0)} bar sau 5 phút) · đầu đẩy {fmt(TD_NGAT, 0)} °C · chống khởi động lặp {T_DUNG_MIN // 60} phút |

**Giới hạn:** không mô phỏng hồi dầu, quá trình quá độ của van TXV và độ trễ cảm biến. Kết quả đúng xu hướng, gần
đúng về trị số; dùng cho giảng dạy. Giá trị đặt là giá trị điển hình, cần đối chiếu tài liệu hãng khi lắp đặt thực tế.
""")
