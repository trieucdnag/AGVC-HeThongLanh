"""
AGVC – MÔ PHỎNG HOẠT ĐỘNG HỆ THỐNG ĐIỀU HÒA KHÔNG KHÍ TRUNG TÂM VRV (KIỂU DAIKIN VRV IV – BƠM NHIỆT)
Dàn nóng 30 HP (2 mô-đun), hệ 2 ống, 14 dàn lạnh – mỗi kiểu dàn lạnh một dàn, R410A.
Tác giả: ThS. Lê Vĩnh Triều - Bộ môn Điện lạnh, Khoa Điện, Trường Cao đẳng nghề An Giang

Chạy:  streamlit run app.py
"""
import copy
import io
import random
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
import streamlit.components.v1 as components
from plotly.subplots import make_subplots

from core.mo_hinh import F_MIN, F_MAX, BP_MAX, TS
from core.mo_phong import (CaiDat, mo_phong, BAO_DONG, MUA, DT, T_DAO_VAN, T_GIU_CHE_DO, CHE_DO_HE, T_NGHI_NEN, CHU_KY_HOI_DAU,
                           T_HOI_DAU, TT_DAN, LOAI_LENH, mo_ta_lenh, LP_DAT, LP_QUEN, W_DINH_MUC)
from core.trung_tam import (phan_bo_dien, lich_su_loi, chi_so_khung, lich_thanh_lenh, lien_dong_thanh_lenh, LIEN_DONG)
from core import dcs
from core.so_do import tao_html
from core.su_co import SU_CO, NHOM_HE
from core.thiet_bi import (PHONG, KIEU, DAN_NONG, CHIEU_DAI_MAC_DINH, GIOI_HAN, GAS_M, REFNET_Y, REFNET_DAU, TANG,
                           tuyen_tang, kiem_tra_thiet_ke)

# ---- Thông tin đơn vị, tác giả (thống nhất với bộ ứng dụng AGVC) ----
TRUONG = "Trường Cao đẳng nghề An Giang"
DON_VI = "Khoa Điện – Bộ môn Điện lạnh"
TAC_GIA = "ThS. Lê Vĩnh Triều"
CHUC_VU = "Trưởng bộ môn Điện lạnh"
PHIEN_BAN = "1.1"
LOGO = Path(__file__).resolve().parent / "logo_truong.png"

st.set_page_config(page_title="AGVC – Mô phỏng VRV", layout="wide",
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


def hhmm(phut: int) -> str:
    """Phút kể từ 0 giờ → «HH:MM» (ngày thứ hai ghi thêm «N2»)."""
    n, r = divmod(int(phut), 1440)
    if n and r == 0:
        return f"{24 * n:02d}:00"
    return ("N2 " if n == 1 else "") + f"{r // 60:02d}:{r % 60:02d}"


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


DCS = (st.components.v2.component("agvc_dcs", html="<div></div>", css=dcs.CSS, js=dcs.JS)
       if hasattr(st, "components") and hasattr(st.components, "v2") else None)
TEN_PHONG = {p.so: f"{p.so}. {p.ten} – {p.kieu} {p.chi_so}" for p in PHONG}
DAN_THUONG = [p.so for p in PHONG if not p.kieu_dan.gio_tuoi]


def bang_phong_mac_dinh() -> pd.DataFrame:
    return pd.DataFrame([{
        "Dàn": p.so, "Phòng": p.ten, "Tầng": p.tang, "Kiểu dàn": f"{p.kieu} {p.chi_so}", "Bộ chia": p.bo_chia,
        "Bật": True, "Chế độ": "Gió tươi" if p.kieu_dan.gio_tuoi else p.che_do, "Nhiệt độ đặt (°C)": p.t_dat,
        "Giờ bật": int(p.lich[0]), "Giờ tắt": int(p.lich[1]),
    } for p in PHONG])


def bang_ong_mac_dinh() -> pd.DataFrame:
    d = CHIEU_DAI_MAC_DINH
    hang = [("chinh", "Dàn nóng → bộ chia R3 (ống chính)", d["chinh"]),
            ("dung_23", "R3 → R2 (trục đứng tầng 3 → 2)", d["dung_23"]),
            ("dung_12", "R2 → tầng 1 (trục đứng tầng 2 → 1)", d["dung_12"])]
    for t in TANG:
        ds = tuyen_tang(t)
        hang.append((f"dau:{t}", f"{ {3: 'R3', 2: 'R2', 1: 'Trục đứng'}[t]} → Y{t}.1 (đầu tuyến tầng {t})", d["dau_tang"][t]))
        hang += [(f"doc:{ds[k - 1].so}", f"Y{t}.{k - 1} → Y{t}.{k} (tuyến tầng {t})", d["doc"][ds[k - 1].so])
                 for k in range(2, len(ds))]
        hang += [(f"dl:{p.so}", f"{p.bo_chia} → dàn {p.so} {p.kieu} ({p.ten})", float(d["nhanh_dl"][p.so])) for p in ds]
    hang += [("cao_dn", "Chênh cao dàn nóng – dàn lạnh thấp nhất (m)", d["cao_dn"])]
    return pd.DataFrame([{"Mã": k, "Đoạn ống": t, "Chiều dài (m)": float(v)} for k, t, v in hang])


# --------------------------------------------------------------------------
# Trạng thái mặc định
# --------------------------------------------------------------------------
MD = CaiDat()
MAC_DINH = dict(
    thoi_gian=24, mua="he", lech_ngoai=0.0, tai=100, te_dat=MD.te_dat, tc_dat=MD.tc_dat, vrt=True,
    dn_tren=True, che_do_he="auto", dan_chu=1, su_co="binh_thuong", muc=0.0, dan_sc=0, t_su_co=9.0,
    che_do_kt=False, dap_an=None, an_muc=0.0, an_t=9.0, an_dan=0, ket_qua_kt=None,
    hanh_vi="dung", t_tt=480, lenh=[], lich=copy.deepcopy(dcs.LICH_MAC_DINH), ld_bat={}, vao=[], cb_tt={}, don_gia=2500,
)
for k, v in MAC_DINH.items():
    st.session_state.setdefault(k, v)
ss = st.session_state
if "bang_phong" not in ss:
    ss.bang_phong = bang_phong_mac_dinh()
if "bang_ong" not in ss:
    ss.bang_ong = bang_ong_mac_dinh()


def chon_su_co():
    s = SU_CO[ss.su_co]
    ss.muc = float(s.muc.mac_dinh) if s.muc else 0.0
    ss.dan_sc = s.dan
    if s.mua and s.mua != ss.mua and s.mua == "dong":
        ss.mua = "dong"


def tao_su_co_ngau_nhien():
    ds = [k for k in SU_CO if k != "binh_thuong" and not (k == "van_4_nga" and ss.mua == "he")]
    key = random.choice(ds)
    s = SU_CO[key]
    muc = 0.0
    if s.muc:
        m = s.muc
        muc = float(np.clip(m.mac_dinh + random.uniform(-0.15, 0.15) * (m.max - m.min), m.min, m.max))
        if m.buoc >= 1:
            muc = float(round(muc))
    dan = 0
    if s.dan:
        bat = [int(r["Dàn"]) for _, r in ss.bang_phong.iterrows() if r["Bật"] and int(r["Dàn"]) in DAN_THUONG]
        dan = random.choice(bat or DAN_THUONG)
    t_max = max(1.0, float(ss.thoi_gian) - 6)
    ss.update(che_do_kt=True, dap_an=key, an_muc=muc, an_dan=dan,
              an_t=random.choice([x for x in (7.0, 8.0, 9.0, 10.0, 11.0) if x <= t_max] or [1.0]), ket_qua_kt=None)


def thoat_kiem_tra():
    ss.update(che_do_kt=False, dap_an=None, ket_qua_kt=None, su_co="binh_thuong", muc=0.0)


def khoi_phuc_ong():
    ss.bang_ong = bang_ong_mac_dinh()
    ss.pop("ed_ong", None)


# --------------------------------------------------------------------------
# Thanh điều khiển
# --------------------------------------------------------------------------
sb = st.sidebar
with sb:
    st.markdown(f"<div style='text-align:center;font-size:0.78em;opacity:0.7'>Phiên bản {PHIEN_BAN} · "
                f"© 2026 {TAC_GIA} – {TRUONG}.<br>Bảo lưu mọi quyền.</div>", unsafe_allow_html=True)
    st.divider()

kt = ss.che_do_kt
sb.markdown("### ⚙️ Hiển thị")
don_vi = sb.selectbox("Đơn vị áp suất (đồng hồ)", ["MPa", "bar", "psi", "kgf"],
                      format_func={"MPa": "MPa (dư)", "bar": "bar (dư)", "psi": "psi (dư)",
                                   "kgf": "kgf/cm² (dư)"}.get)
nen = sb.radio("Nền sơ đồ", ["trang", "den"], horizontal=True, key="nen_so_do",
               format_func=lambda v: "⬛ Đen" if v == "den" else "⬜ Trắng")

sb.markdown("### 🕒 Mô phỏng")
sb.select_slider("Thời gian mô phỏng (giờ)", [12, 24, 48], key="thoi_gian",
                 help="Bắt đầu lúc 0 giờ. Mỗi phòng bật/tắt theo lịch vận hành mặc định.")
sb.radio("Thời tiết", list(MUA), key="mua", format_func=lambda k: MUA[k][0],
         help="Mùa hè: chỉ làm lạnh. Mùa chuyển tiếp: đêm và sáng sớm sưởi, trưa – chiều làm lạnh, hệ thống đổi "
              "chế độ trong ngày. Mùa đông: sưởi.")
sb.slider("Hiệu chỉnh nhiệt độ ngoài trời (K)", -12.0, 5.0, step=1.0, key="lech_ngoai", format="%+.0f",
          help="Cộng thêm vào biểu đồ nhiệt độ ngày của mùa đã chọn. Âm nhiều về mùa đông để thấy xả đá dàn nóng.")
sb.slider("Nhiệt tỏa bên trong các phòng (%)", 50, 130, step=10, key="tai",
          help="Người, đèn, thiết bị – 100 % là giá trị thiết kế.")
sb.radio("Người dùng remote", ["dung", "lang_phi"], key="hanh_vi",
         format_func={"dung": "Đặt hợp lý, tắt đúng giờ", "lang_phi": "Lãng phí: đặt quá lạnh/nóng, quên tắt máy"}.get,
         help=f"Lãng phí: sau khi bật 30 phút, người dùng các dàn {', '.join(map(str, LP_DAT))} đặt nhiệt độ quá thấp "
              f"(20–21 °C khi làm lạnh, 28 °C khi sưởi); dàn {', '.join(map(str, sorted(LP_QUEN)))} quên tắt khi hết giờ. "
              "Dùng bộ điều khiển trung tâm (khóa remote, giới hạn nhiệt độ, tắt theo giờ) để khắc phục.")

sb.markdown("### 🔀 Chế độ hệ thống")
sb.radio("Chọn chế độ LẠNH / SƯỞI cho cả hệ", list(CHE_DO_HE), key="che_do_he", format_func=CHE_DO_HE.get,
         help="Hệ VRV bơm nhiệt 2 ống: mọi dàn lạnh chạy cùng một chế độ. Dàn đặt chế độ khác chế độ hệ thống "
              "chỉ chạy quạt (xung đột chế độ). Đổi chế độ: máy nén dừng 3 phút để đảo van 4 ngả.")
if ss.che_do_he == "chu":
    sb.selectbox("Dàn chủ (remote có quyền chọn chế độ)", [p.so for p in PHONG if not p.kieu_dan.gio_tuoi],
                 key="dan_chu", format_func=lambda so: TEN_PHONG[so])

with sb.expander("🏭 Dàn nóng – bộ điều khiển", expanded=False):
    st.slider("Te mục tiêu khi làm lạnh (°C)", 3.0, 10.0, step=0.5, key="te_dat", format="%.1f",
              help="Nhiệt độ bay hơi mục tiêu – máy nén inverter điều chỉnh tần số để giữ Te.")
    st.checkbox("VRT – tự nâng Te khi các phòng đã gần đạt nhiệt độ (Variable Refrigerant Temperature)", key="vrt")
    st.slider("Tc mục tiêu khi sưởi (°C)", 42.0, 50.0, step=0.5, key="tc_dat", format="%.1f",
              help="Nhiệt độ ngưng tụ mục tiêu – quyết định nhiệt độ gió thổi ra của các dàn sưởi.")
    st.caption(f"{DAN_NONG.ten} · chỉ số {DAN_NONG.chi_so} · lạnh {fmt(DAN_NONG.q_lanh)} kW / "
               f"sưởi {fmt(DAN_NONG.q_suoi)} kW · tần số {F_MIN:.0f}–{F_MAX:.0f} Hz")

ten_ds = {k: s.ten for k, s in SU_CO.items()}
if not kt:
    sb.markdown("### 🛠️ Sự cố")
    sb.selectbox("Kịch bản", list(SU_CO), key="su_co", format_func=ten_ds.get, on_change=chon_su_co)
    sc = SU_CO[ss.su_co]
    if sc.dan:
        if ss.dan_sc not in [p.so for p in PHONG]:
            ss.dan_sc = sc.dan
        sb.selectbox("Dàn lạnh bị sự cố", [p.so for p in PHONG], key="dan_sc", format_func=TEN_PHONG.get)
    if sc.muc:
        m = sc.muc
        sb.slider(f"{m.nhan}" + (f" ({m.don_vi})" if m.don_vi else ""), float(m.min), float(m.max),
                  step=float(m.buoc), key="muc")
    if ss.su_co != "binh_thuong":
        sb.slider("Thời điểm xuất hiện (giờ thứ)", 0.0, float(ss.thoi_gian) - 1, step=0.5, key="t_su_co", format="%.1f")
        if sc.mua == "dong" and ss.mua == "he":
            sb.warning("Sự cố này chỉ thấy rõ khi dàn ở chế độ SƯỞI – chọn mùa chuyển tiếp hoặc mùa đông.")
    sb.markdown("### 🎓 Chế độ kiểm tra")
    sb.button("Tạo sự cố ngẫu nhiên (ẩn nguyên nhân)", on_click=tao_su_co_ngau_nhien, width="stretch")
else:
    sb.markdown("### 🎓 Chế độ kiểm tra đang bật")
    sb.info("Tên và thời điểm xuất hiện sự cố đã được ẩn. Phát lại diễn biến, quan sát đồng hồ áp suất, "
            "tần số máy nén, độ mở EEV, độ quá nhiệt, mã lỗi trên remote… rồi chẩn đoán ở khung dưới sơ đồ.")
    sb.button("Thoát chế độ kiểm tra", on_click=thoat_kiem_tra, width="stretch")

# --------------------------------------------------------------------------
# Tiêu đề
# --------------------------------------------------------------------------
agvc_header('Mô phỏng hoạt động hệ thống điều hòa không khí trung tâm VRV',
            f"Kiểu Daikin VRV IV bơm nhiệt · dàn nóng 30 HP (mô-đun 14 HP + 16 HP) · hệ 2 ống, bộ chia gas REFNET chữ Y · "
            f"14 dàn lạnh – mỗi kiểu dàn lạnh một dàn · R410A · mô phỏng {ss.thoi_gian} giờ, bước tính {DT:.0f} s")

bang = ss.bang_phong   # dàn lạnh chạy theo cài đặt mặc định (bật/tắt, chế độ, nhiệt độ đặt, lịch)

phong_cd = []
for _, r in bang.iterrows():
    so = int(r["Dàn"])
    p = next(x for x in PHONG if x.so == so)
    che_do = p.che_do if (p.kieu_dan.gio_tuoi or r["Chế độ"] == "Gió tươi") else str(r["Chế độ"])
    g0 = int(r["Giờ bật"]) if pd.notna(r["Giờ bật"]) else p.lich[0]
    g1 = int(r["Giờ tắt"]) if pd.notna(r["Giờ tắt"]) else p.lich[1]
    t_dat = float(r["Nhiệt độ đặt (°C)"]) if pd.notna(r["Nhiệt độ đặt (°C)"]) else p.t_dat
    phong_cd.append((so, bool(r["Bật"]), che_do, t_dat, g0, g1 if g1 != g0 else g0 + 1))

ong = ss.bang_ong
dai = dict(CHIEU_DAI_MAC_DINH)
dai["dau_tang"] = dict(dai["dau_tang"]); dai["doc"] = dict(dai["doc"]); dai["nhanh_dl"] = dict(dai["nhanh_dl"])
for _, r in ong.iterrows():
    k, v = str(r["Mã"]), float(r["Chiều dài (m)"]) if pd.notna(r["Chiều dài (m)"]) else 0.0
    if k.startswith("dau:"):
        dai["dau_tang"][int(k[4:])] = v
    elif k.startswith("doc:"):
        dai["doc"][int(k[4:])] = v
    elif k.startswith("dl:"):
        dai["nhanh_dl"][int(k[3:])] = v
    elif k in CHIEU_DAI_MAC_DINH:
        dai[k] = v
dai["cao_dn_tren"] = bool(ss.dn_tren)
dai_tuple = tuple((k, tuple(sorted(v.items())) if isinstance(v, dict) else v) for k, v in sorted(dai.items()))

# --------------------------------------------------------------------------
# Mô phỏng
# --------------------------------------------------------------------------
if kt:
    su_co, muc, t_sc, dan_sc = ss.dap_an, ss.an_muc, ss.an_t, ss.an_dan
else:
    su_co, muc, t_sc = ss.su_co, float(ss.muc), float(ss.t_su_co)
    dan_sc = int(ss.dan_sc) if SU_CO[su_co].dan else 0
LENH_NGUON = ([(*l, "Trung tâm") for l in ss.lenh]
              + [(*l, "Lịch vận hành") for l in lich_thanh_lenh(ss.lich, float(ss.thoi_gian))]
              + [(*l, "Liên động") for l in lien_dong_thanh_lenh(ss.ld_bat, ss.vao)])
cd = CaiDat(thoi_gian=float(ss.thoi_gian), mua=ss.mua, lech_ngoai=float(ss.lech_ngoai), tai=float(ss.tai),
            te_dat=float(ss.te_dat), tc_dat=float(ss.tc_dat), vrt=bool(ss.vrt), che_do_he=ss.che_do_he,
            dan_chu=int(ss.dan_chu), phong=tuple(phong_cd), dai=dai_tuple, hanh_vi=ss.hanh_vi,
            lenh=tuple(sorted((x[:4] for x in LENH_NGUON), key=lambda x: x[0])),
            su_co=su_co, muc=float(muc), dan_sc=int(dan_sc), t_su_co=min(float(t_sc), float(ss.thoi_gian) - 0.5))
with st.spinner(f"Đang mô phỏng {ss.thoi_gian} giờ vận hành của 14 dàn lạnh…"):
    kq = chay_mo_phong(cd)
G = kq["ghi"]
tk = kq["thong_ke"]
tkk = tk["thiet_ke"]
su_kien = [e for e in kq["su_kien"] if not (kt and e[3] == "an")]
gio = np.array(G["t"]) / 3600
nphong = len(PHONG)
T_ph = np.array([[d[0] if d[0] is not None else np.nan for d in row] for row in G["dan"]])     # [khung, dàn]
Q_ph = np.array([[d[2] or 0.0 for d in row] for row in G["dan"]])
TT_ph = np.array([[d[1] for d in row] for row in G["dan"]])
kc = kq["kc_ghi"] / 3600

# --- mức độ đạt nhiệt độ (trong giờ chạy, sau 1 giờ khởi động)
cai_p = kq["cai_phong"]
dat_tl = []
for k, p in enumerate(PHONG):
    if p.kieu_dan.gio_tuoi:
        continue
    c = cai_p[p.so]
    g0, g1 = c["lich"]
    h = gio % 24
    chay_lich = (h >= g0 + 1) & (h < g1) if g0 < g1 else ((h >= g0 + 1) | (h < g1))
    if not c["bat"] or chay_lich.sum() == 0:
        continue
    lech = np.abs(T_ph[chay_lich, k] - c["t_dat"])
    dat_tl.append(np.mean(lech <= 1.5))
ty_le_dat = float(np.mean(dat_tl)) * 100 if dat_tl else 0.0

bd_tong = 0
for b in G["bd"]:
    bd_tong |= b
so_bd = sum(1 for b, (ma, _) in enumerate(BAO_DONG) if bd_tong & (1 << b) and ma not in ("XA_DA", "HOI_DAU", "DOI", "CS"))
c = st.columns(6)
c[0].metric("Ngoài trời (min…max)", f"{fmt(min(G['Tn']))} … {fmt(max(G['Tn']))} °C", MUA[cd.mua][0], delta_color="off")
c[1].metric("Phòng đạt nhiệt độ (±1,5 K)", f"{ty_le_dat:.0f} %", "trong giờ chạy, sau 1 giờ khởi động", delta_color="off")
c[2].metric("Điện năng dàn nóng", f"{fmt(tk['E'], 0)} kWh", f"{fmt(tk['E'] / ss.thoi_gian * 24, 0)} kWh/ngày", delta_color="off")
c[3].metric("COP hệ thống", fmt(tk["COP"], 2), f"lạnh {fmt(tk['Ql'], 0)} + sưởi {fmt(tk['Qs'], 0)} kWh", delta_color="off")
c[4].metric("Số lần đổi chế độ hệ", f"{tk['so_doi']}", f"xung đột chế độ {fmt(tk['gio_xung_dot'], 1)} giờ·dàn",
            delta_color="off")
c[5].metric("Loại báo động / mã lỗi", f"{so_bd}", "xem nhật ký" if so_bd else "không có",
            delta_color="inverse" if so_bd else "off")
if any(not ok for *_, ok in tkk["kiem"]):
    st.warning("Thiết kế đường ống/kết nối có hạng mục **không đạt** – xem thẻ «📐 Kiểm tra thiết kế».", icon="⚠️")

# --------------------------------------------------------------------------
# Bộ điều khiển trung tâm – giao diện kiểu Daikin Cloud Service (component hai chiều)
# --------------------------------------------------------------------------
T_MAX_PH = int(ss.thoi_gian * 60)
if ss.t_tt > T_MAX_PH:
    ss.t_tt = T_MAX_PH


def xu_ly_dcs():
    """Nhận thao tác từ giao diện bộ điều khiển trung tâm (chạy trước lần chạy lại script)."""
    c = (ss.get("dcs") or {}).get("cmd")
    if not c:
        return
    k, t = c.get("k"), ss.t_tt * 60
    if k == "gio":
        ss.t_tt = int(min(T_MAX_PH, max(0, round(float(c["v"]) / 5) * 5)))
    elif k in ("lenh", "nhieu"):
        ds = [c] if k == "lenh" else c.get("ds", [])
        ss.lenh = ss.lenh + [(t, x["loai"], tuple(sorted(int(s) for s in (x.get("dt") or []))),
                              dcs.chuyen_gt(x["loai"], x.get("gt"))) for x in ds]
    elif k == "lich_luu":
        pr = dict(c["pr"])
        pr.update(gio=int(pr.get("gio", 0)) % 24, phut=int(pr.get("phut", 0)) % 60, thu=sorted(int(x) for x in pr.get("thu", [])),
                  dt=sorted(int(x) for x in pr.get("dt", [])), bat=bool(pr.get("bat", True)),
                  t_dat=None if pr.get("t_dat") in (None, "") else float(pr["t_dat"]), ten=str(pr.get("ten") or "Chương trình"))
        if pr.get("id") in (None, ""):
            pr["id"] = max([int(x["id"]) for x in ss.lich] + [0]) + 1
            ss.lich = ss.lich + [pr]
        else:
            ss.lich = [pr if str(x["id"]) == str(pr["id"]) else x for x in ss.lich]
    elif k == "lich_xoa":
        ss.lich = [x for x in ss.lich if str(x["id"]) != str(c["id"])]
    elif k == "lich_bat":
        ss.lich = [dict(x, bat=not x["bat"]) if str(x["id"]) == str(c["id"]) else x for x in ss.lich]
    elif k == "ld_bat":
        mac = next(l["mac_dinh"] for l in LIEN_DONG if l["id"] == c["id"])
        ss.ld_bat = dict(ss.ld_bat, **{c["id"]: not ss.ld_bat.get(c["id"], mac)})
    elif k == "vao":
        ss.vao = ss.vao + [(t, c["vao"], bool(c["tt"]))]
    elif k == "cb_tt":
        ss.cb_tt = dict(ss.cb_tt, **{int(c["id"]): c["tt"]})
    elif k == "huy_lenh" and ss.lenh:
        ss.lenh = ss.lenh[:-1]
    elif k == "xoa_lenh":
        ss.lenh = []


st.markdown("### 🖥️ Bộ điều khiển trung tâm")
st.caption("Giao diện mô phỏng theo bố cục **Daikin Cloud Service** (tài liệu 4P529062-1G): danh sách thiết bị theo vùng, bảng "
           "điều khiển chung, giới hạn nhiệt độ đặt, hạn chế thao tác remote, lịch vận hành, liên động, theo dõi nhiệt độ, "
           "điện năng, lịch sử cảnh báo. **Giờ hệ thống** (thanh trên cùng) là thời điểm đang xem và ra lệnh; mỗi thao tác "
           "được ghi kèm thời điểm, mô phỏng tính lại (vài giây) và sơ đồ bên dưới phát tiếp từ giờ hệ thống.")
if DCS is None:
    st.warning("Bộ điều khiển trung tâm cần Streamlit 1.51 trở lên. Cập nhật: `pip install -U streamlit`.")
else:
    du_dcs = dcs.du_lieu(kq, ss.t_tt, T_MAX_PH, LENH_NGUON, ss.lich, ss.ld_bat, ss.vao, ss.cb_tt, su_kien, ss.don_gia,
                         MUA[cd.mua][0], f"{TAC_GIA} – {TRUONG}", kt)
    DCS(key="dcs", data=du_dcs, on_cmd_change=xu_ly_dcs)

with st.expander("⬇️ Xuất báo cáo: điện năng từng dàn, lịch sử cảnh báo, nhật ký lệnh", expanded=False):
    e1, e2 = st.columns([1, 3])
    e1.number_input("Đơn giá điện (đ/kWh)", 500, 10000, step=100, key="don_gia")
    kc_s = kq["kc_ghi"]
    i_tt = chi_so_khung(G, ss.t_tt * 60)
    pb = phan_bo_dien(G, kc_s)
    n_cat = i_tt + 1
    h_kc = kc_s / 3600
    E_n = pb["nen"][:n_cat].sum(0) * h_kc
    E_q = pb["quat"][:n_cat].sum(0) * h_kc
    Q_arr = np.array([[d[2] or 0.0 for d in r] for r in G["dan"][:n_cat]])
    df_dien = pd.DataFrame([{
        "Dàn": p.so, "Phòng": p.ten, "Tầng": p.tang, "Kiểu": f"{p.kieu} {p.chi_so}",
        "Giờ chạy (thermo-on)": round(float((np.abs(Q_arr[:, k]) > 0.05).sum() * h_kc), 2),
        "Lạnh cấp (kWh)": round(float(-Q_arr[:, k][Q_arr[:, k] < 0].sum() * h_kc), 1),
        "Sưởi cấp (kWh)": round(float(Q_arr[:, k][Q_arr[:, k] > 0].sum() * h_kc), 1),
        "Điện dàn nóng phân bổ (kWh)": round(float(E_n[k]), 2), "Điện quạt dàn lạnh (kWh)": round(float(E_q[k]), 2),
        "Tổng điện (kWh)": round(float(E_n[k] + E_q[k]), 2),
        "Tiền điện (đ)": int(round((E_n[k] + E_q[k]) * ss.don_gia, -2))} for k, p in enumerate(PHONG)])
    e2.caption(f"Số liệu từ 0 giờ đến giờ hệ thống **{hhmm(ss.t_tt)}** · tổng {fmt(df_dien['Tổng điện (kWh)'].sum(), 1)} kWh · "
               f"{fmt(df_dien['Tiền điện (đ)'].sum(), 0)} đ.")
    df_cb = pd.DataFrame([{"Phát sinh": gio_phut(r[0]), "Khôi phục": "đang tồn tại" if (r[1] is None or r[1] > ss.t_tt * 60) else gio_phut(r[1]),
                           "Thiết bị": r[2], "Mã": r[3], "Nội dung": r[4], "Loại": r[5],
                           "Trạng thái xử lý": ss.cb_tt.get(k, "Mở")}
                          for k, r in enumerate(lich_su_loi(G, kc_s, su_kien)) if r[0] <= ss.t_tt * 60])
    df_lenh = pd.DataFrame([{"Thời điểm": gio_phut(l[0]), "Nguồn": l[4], "Đối tượng": "Toàn bộ" if not l[2] else ", ".join(map(str, l[2])),
                             "Lệnh": mo_ta_lenh(l[1], l[3])} for l in sorted(LENH_NGUON, key=lambda x: x[0])])
    d1, d2, d3, d4 = st.columns(4)
    d1.download_button("Điện năng (CSV)", df_dien.to_csv(index=False).encode("utf-8-sig"), file_name="dien_nang_tung_dan.csv",
                       mime="text/csv", width="stretch")
    try:
        buf_x = io.BytesIO()
        with pd.ExcelWriter(buf_x, engine="openpyxl") as wx:
            df_dien.to_excel(wx, sheet_name="Điện năng từng dàn", index=False)
            (df_cb if len(df_cb) else pd.DataFrame([{"Ghi chú": "Không có cảnh báo"}])).to_excel(wx, sheet_name="Cảnh báo", index=False)
            (df_lenh if len(df_lenh) else pd.DataFrame([{"Ghi chú": "Không có lệnh"}])).to_excel(wx, sheet_name="Lệnh", index=False)
        d2.download_button("Báo cáo tổng hợp (Excel)", buf_x.getvalue(), file_name="bao_cao_trung_tam_vrv.xlsx",
                           mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", width="stretch")
    except ImportError:
        d2.caption("Cài gói openpyxl để xuất Excel.")
    d3.download_button("Lịch sử cảnh báo (CSV)", df_cb.to_csv(index=False).encode("utf-8-sig"), file_name="lich_su_canh_bao.csv",
                       mime="text/csv", width="stretch", disabled=not len(df_cb))
    d4.download_button("Nhật ký lệnh (CSV)", df_lenh.to_csv(index=False).encode("utf-8-sig"), file_name="nhat_ky_lenh.csv",
                       mime="text/csv", width="stretch", disabled=not len(df_lenh))

chon_mac_dinh = dan_sc if (dan_sc and not kt) else 10
st.caption(f"▶ Sơ đồ phát lại từ **{hhmm(ss.t_tt)}** – thời điểm trên đồng hồ bộ điều khiển trung tâm "
           "(dùng thanh thời gian trên sơ đồ để tua lại hoặc xem tiếp).")
nhung_html(tao_html(kq, an=kt, nen=nen, don_vi=don_vi, chon=chon_mac_dinh, bat_dau=ss.t_tt / 60),
           height=1560, scrolling=True)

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
            vi_tri = f", dàn {TEN_PHONG[ss.an_dan]}" if ss.an_dan else ""
            if ss.ket_qua_kt == ss.dap_an:
                st.success(f"Chính xác: **{ten_ds[ss.dap_an]}**{vi_tri} (xuất hiện lúc {gio_phut(ss.an_t * 3600)[:5]}).")
            else:
                st.error(f"Chưa đúng. Em chọn: {ten_ds[ss.ket_qua_kt]}. Đáp án: **{ten_ds[ss.dap_an]}**{vi_tri} "
                         f"(xuất hiện lúc {gio_phut(ss.an_t * 3600)[:5]}).")
            st.caption("Đối chiếu thẻ «🔍 Dấu hiệu nhận biết sự cố» để rút kinh nghiệm.")

# --------------------------------------------------------------------------
# Các thẻ chi tiết
# --------------------------------------------------------------------------
tabs = st.tabs(["📈 Diễn biến theo thời gian", "📊 Thống kê vận hành", "📐 Kiểm tra thiết kế", "📜 Nhật ký sự kiện",
                "🔍 Dấu hiệu nhận biết sự cố", "🧭 Nguyên lý điều khiển VRV", "ℹ️ Về mô hình"])

def cot(k):
    return np.array([np.nan if v is None else v for v in G[k]], dtype=float)


with tabs[0]:
    chon_ph = st.multiselect("Phòng hiển thị trên biểu đồ nhiệt độ", list(TEN_PHONG), default=[1, 6, 10, 11, 14],
                             format_func=TEN_PHONG.get)
    fig = make_subplots(rows=5, cols=1, shared_xaxes=True, vertical_spacing=0.03,
                        subplot_titles=["Nhiệt độ phòng và ngoài trời (°C)",
                                        "Nhiệt độ bão hòa bay hơi Te, ngưng tụ Tc và mục tiêu (°C)",
                                        "Tần số máy nén (Hz), quạt dàn nóng và van bypass (%)",
                                        "Năng suất lạnh, sưởi, nhiệt dàn nóng và điện (kW)",
                                        "Nhiệt độ hơi hút và đầu đẩy (°C)"],
                        row_heights=[0.26, 0.2, 0.18, 0.2, 0.16])
    fig.add_trace(go.Scatter(x=gio, y=G["Tn"], name="Ngoài trời", line=dict(color="#ff922b", width=1.6, dash="dash")), 1, 1)
    mau = ["#4dabf7", "#20c997", "#f06595", "#fcc419", "#845ef7", "#ff6b6b", "#94d82d", "#22b8cf", "#e64980",
           "#5c7cfa", "#fd7e14", "#51cf66", "#cc5de8", "#adb5bd"]
    for j, so in enumerate(chon_ph):
        k = next(i for i, p in enumerate(PHONG) if p.so == so)
        fig.add_trace(go.Scatter(x=gio, y=T_ph[:, k], name=TEN_PHONG[so].split(" – ")[0],
                                 line=dict(color=mau[j % len(mau)], width=1.3)), 1, 1)
    for k_, ten, m_, dash in [("Te", "Te", "#4c8dff", None), ("te_muc", "Te mục tiêu", "#4c8dff", "dot"),
                              ("Tc", "Tc", "#ff6b6b", None), ("tc_muc", "Tc mục tiêu", "#ff6b6b", "dot")]:
        fig.add_trace(go.Scatter(x=gio, y=cot(k_), name=ten, line=dict(color=m_, width=1.2, dash=dash)), 2, 1)
    fig.add_trace(go.Scatter(x=gio, y=cot("f"), name="Tần số (Hz)", line=dict(color="#ff922b", width=1.2)), 3, 1)
    fig.add_trace(go.Scatter(x=gio, y=cot("quat_dn"), name="Quạt dàn nóng (%)", line=dict(color="#868e96", width=1)), 3, 1)
    fig.add_trace(go.Scatter(x=gio, y=cot("bp"), name="Bypass gas nóng (%)", line=dict(color="#cc5de8", width=1)), 3, 1)
    so_md = np.array([sum(1 for x in n if x == 1) for n in G["nen"]]) * 10
    fig.add_trace(go.Scatter(x=gio, y=so_md, name="Số mô-đun chạy (×10)", line=dict(color="#fcc419", width=1, shape="hv")), 3, 1)
    for k_, ten, m_ in [("Q_lanh", "Q lạnh", "#4dabf7"), ("Q_suoi", "Q sưởi", "#ff6b6b"), ("Q_dn", "Q dàn nóng (+ thải/− nhận)", "#ff922b"),
                        ("W", "Điện máy nén", "#845ef7")]:
        fig.add_trace(go.Scatter(x=gio, y=cot(k_), name=ten, line=dict(color=m_, width=1.2)), 4, 1)
    fig.add_trace(go.Scatter(x=gio, y=cot("T_hut"), name="Hơi hút", line=dict(color="#22b8cf", width=1.2)), 5, 1)
    fig.add_trace(go.Scatter(x=gio, y=cot("T2"), name="Đầu đẩy", line=dict(color="#e03131", width=1.2)), 5, 1)
    # vùng xả đá / hồi dầu
    for k_, mau_v, nhan in [("xd", "rgba(177,151,252,.18)", "xả đá"), ("hd", "rgba(255,212,59,.15)", "hồi dầu")]:
        v = np.array(G[k_]); bd = None
        for i in range(len(v) + 1):
            on = i < len(v) and v[i]
            if on and bd is None:
                bd = i
            if not on and bd is not None:
                fig.add_vrect(x0=gio[bd], x1=gio[i - 1] + kc, fillcolor=mau_v, line_width=0, layer="below")
                bd = None
    fig.update_xaxes(title_text="Thời gian (giờ) · nền tím = xả đá dàn nóng, nền vàng = hồi dầu", row=5, col=1,
                     dtick=2 if ss.thoi_gian <= 24 else 4)
    fig.update_layout(height=1250, margin=dict(l=10, r=10, t=40, b=30), hovermode="x unified",
                      legend=dict(x=1.01, y=1, xanchor="left", font=dict(size=11)))
    st.plotly_chart(fig, width="stretch")
    df = pd.DataFrame({k: G[k] for k in ("t", "Tn", "vai", "f", "quat_dn", "bp", "Te", "Tc", "te_muc", "tc_muc", "T_hut",
                                         "T2", "W", "Q_lanh", "Q_suoi", "Q_dn", "Pe", "Pc", "xd", "hd")})
    df.insert(1, "gio", gio)
    for k, p in enumerate(PHONG):
        df[f"T_phong_{p.so}"] = T_ph[:, k]
        df[f"Q_dan_{p.so}"] = Q_ph[:, k]
    buf = io.StringIO()
    df.to_csv(buf, index=False)
    st.download_button("⬇️ Tải số liệu mô phỏng (CSV)", buf.getvalue().encode("utf-8-sig"),
                       file_name="mo_phong_vrv.csv", mime="text/csv")

with tabs[1]:
    st.markdown("##### Từng dàn lạnh")
    hang = []
    for k, p in enumerate(PHONG):
        c = cai_p[p.so]
        q = Q_ph[:, k]
        hang.append({
            "Dàn": TEN_PHONG[p.so], "Tầng / bộ chia": f"{p.tang} / {p.bo_chia}",
            "Chế độ đặt": "Gió tươi" if p.kieu_dan.gio_tuoi else c["che_do"],
            "Đặt (°C)": "–" if p.kieu_dan.gio_tuoi else fmt(c["t_dat"]),
            "T min / TB / max (°C)": f"{fmt(np.nanmin(T_ph[:, k]))} / {fmt(np.nanmean(T_ph[:, k]))} / {fmt(np.nanmax(T_ph[:, k]))}",
            "Giờ làm lạnh": fmt(np.sum(q < -0.05) * kc, 1), "Giờ sưởi": fmt(np.sum(q > 0.05) * kc, 1),
            "Lạnh cấp (kWh)": fmt(max(0.0, -q[q < 0].sum() * kc), 1), "Sưởi cấp (kWh)": fmt(max(0.0, q[q > 0].sum() * kc), 1),
            "Năng suất lạnh định mức": f"{fmt(p.q_lanh)} kW",
        })
    st.dataframe(pd.DataFrame(hang), hide_index=True, width="stretch")
    st.markdown("##### Dàn nóng")
    md = tk["nen"]
    f_arr = cot("f")
    dong = [
        ("Thời gian máy nén chạy", f"{fmt(tk['gio'], 1)} giờ / {ss.thoi_gian} giờ"),
        ("Mô-đun 1 (14 HP) – số lần khởi động", f"{md[0]['so_kd']}"),
        ("Mô-đun 2 (16 HP) – số lần khởi động", f"{md[1]['so_kd']}"),
        ("Tần số trung bình khi chạy", f"{fmt(np.nanmean(f_arr[f_arr > 0]) if np.any(f_arr > 0) else None, 0)} Hz"),
        ("Thời gian dàn nóng làm dàn ngưng / dàn bay hơi",
         f"{fmt(np.sum((np.array(G['vai']) == 1) & ~np.isnan(cot('Te'))) * kc, 1)} / "
         f"{fmt(np.sum((np.array(G['vai']) == 2) & ~np.isnan(cot('Te'))) * kc, 1)} giờ"),
        ("Số lần xả đá dàn nóng", f"{tk['so_xa_da']}"), ("Số lần hồi dầu", f"{tk['so_hoi_dau']}"),
        ("Điện năng – năng suất lạnh – năng suất sưởi", f"{fmt(tk['E'], 1)} – {fmt(tk['Ql'], 1)} – {fmt(tk['Qs'], 1)} kWh"),
        ("COP hệ thống (lạnh + sưởi) / điện", fmt(tk["COP"], 2)),
        ("Số lần đổi chế độ hệ thống (đảo van 4 ngả)", f"{tk['so_doi']}"),
        ("Tổng thời gian các dàn bị xung đột chế độ", f"{fmt(tk['gio_xung_dot'], 1)} giờ·dàn"),
        ("Đầu đẩy cao nhất · Tc cao nhất", f"{fmt(np.nanmax(cot('T2')))} °C · {fmt(np.nanmax(cot('Tc')))} °C"),
    ]
    st.dataframe(pd.DataFrame(dong, columns=["Chỉ tiêu", "Giá trị"]), hide_index=True, width="stretch")
    st.markdown("##### Thời gian từng báo động")
    tg_bd = []
    bd_arr = np.array(G["bd"])
    for b, (_, ten) in enumerate(BAO_DONG):
        n = int(((bd_arr >> b) & 1).sum())
        if n:
            tg_bd.append({"Báo động / trạng thái": ten, "Thời gian tồn tại (phút)": fmt(n * kq["kc_ghi"] / 60, 0)})
    if tg_bd:
        st.dataframe(pd.DataFrame(tg_bd), hide_index=True, width="stretch")
    else:
        st.success("Không có báo động trong suốt thời gian mô phỏng.")

with tabs[2]:
    st.markdown("##### Sơ đồ đường ống và chiều dài")
    st.caption("Sửa chiều dài các đoạn ống rồi bấm **Áp dụng** – chương trình chọn lại kích thước ống, tính lượng gas nạp "
               "bổ sung, kiểm tra giới hạn và hiệu chỉnh năng suất theo chiều dài tương đương (ảnh hưởng tới mô phỏng).")
    with st.form("f_ong"):
        moi = st.data_editor(ss.bang_ong, key="ed_ong", hide_index=True, width="stretch", disabled=["Mã", "Đoạn ống"],
                             column_config={"Mã": None,
                                            "Chiều dài (m)": st.column_config.NumberColumn(min_value=0.5, max_value=200.0, step=0.5, format="%.1f")})
        st.checkbox("Dàn nóng đặt cao hơn các dàn lạnh (trên mái)", key="dn_tren")
        c1, c2 = st.columns(2)
        ap = c1.form_submit_button("✔ Áp dụng", width="stretch")
    st.button("↺ Chiều dài mặc định", on_click=khoi_phuc_ong)
    if ap:
        ss.bang_ong = moi.copy()
        st.rerun()
    st.markdown("##### Kết quả kiểm tra")
    st.dataframe(pd.DataFrame([{"Hạng mục": a, "Giá trị": b, "Giới hạn": c_, "Đánh giá": "✅ Đạt" if ok else "❌ Không đạt"}
                               for a, b, c_, ok in tkk["kiem"]]), hide_index=True, width="stretch")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Tổng chỉ số dàn lạnh", f"{tkk['tong_chi_so']}", f"tỉ lệ kết nối {fmt(tkk['ty_le'])} %", delta_color="off")
    c2.metric("Gas nạp bổ sung (R410A)", f"{fmt(tkk['gas_bo_sung'], 2)} kg", "theo chiều dài ống lỏng", delta_color="off")
    c3.metric("Tổng lượng gas trong hệ", f"{fmt(tkk['nap_tong'], 2)} kg", f"nạp sẵn {fmt(DAN_NONG.nap_san)} kg", delta_color="off")
    c4.metric("Hệ số năng suất do ống", f"lạnh {fmt(tkk['hs_lanh'], 3)}", f"sưởi {fmt(tkk['hs_suoi'], 3)} · ống xa nhất {fmt(tkk['td'])} m tđ",
              delta_color="off")
    st.markdown("##### Kích thước ống và lượng gas bổ sung từng đoạn")
    st.dataframe(pd.DataFrame([{
        "Đoạn ống": o["doan"], "Dài (m)": fmt(o["dai"]), "Tổng chỉ số phía sau": o["chi_so"],
        "Ống gas (mm)": fmt(o["gas_ong"]),
        "Ống lỏng (mm)": fmt(o["long"]), "Gas bổ sung (kg)": fmt(o["gas"], 3)} for o in tkk["doan"]]),
        hide_index=True, width="stretch", height=520)
    st.markdown("##### Bộ chia gas REFNET chữ Y (REFNET joint)")
    st.dataframe(pd.DataFrame([{"Bộ chia": b["ma"], "Vị trí": b["vi_tri"], "Tổng chỉ số phía sau": b["chi_so"],
                                "Kiểu bộ chia (tham khảo)": b["kieu"]} for b in tkk["bo_chia"]]),
                 hide_index=True, width="stretch")
    st.caption("Chọn bộ chia theo tổng chỉ số công suất các dàn lạnh phía sau: "
               + "; ".join(f"< {gh} → {ma}" if gh < 10 ** 6 else f"≥ {REFNET_Y[-2][0]} → {ma}" for gh, ma in REFNET_Y)
               + f". Bộ chia đầu tiên sau dàn nóng chọn theo công suất dàn nóng: 30 HP → {REFNET_DAU}. "
               "Lắp bộ chia nằm ngang (sai lệch ≤ ±30°) hoặc thẳng đứng; đoạn ống thẳng trước bộ chia ≥ 0,5 m; "
               "không dùng bộ chia sau một header. Mỗi tầng một tuyến ống: dàn cuối tuyến nối vào bộ chia cuối, "
               "nên số bộ chia = số dàn lạnh − 1.")
    st.markdown("**Cách tính lượng gas nạp bổ sung (R410A):** R = Σ (chiều dài ống lỏng × khối lượng gas trên 1 m theo "
                "đường kính) – " + ", ".join(f"Ø{fmt(k)}: {fmt(v, 3)} kg/m" for k, v in GAS_M.items()) + ".")
    st.caption("Các giới hạn, bảng chọn ống và hệ số kg/m là giá trị tham khảo cho giảng dạy theo tài liệu kỹ thuật VRV "
               "R410A phổ biến; khi thiết kế thực tế phải tra Engineering Data và Installation Manual của đúng model.")

with tabs[3]:
    df_sk = pd.DataFrame([{"Thời điểm": gio_phut(e[0]), "Nhóm": e[1], "Nội dung": e[2],
                           "Mức": {"alarm": "Báo động", "an": "Sự cố", "tt": "Trung tâm / remote"}.get(e[3], "Thông tin")}
                          for e in su_kien])
    nhom = st.multiselect("Lọc theo nhóm", sorted(df_sk["Nhóm"].unique()) if len(df_sk) else [],
                          placeholder="Tất cả các nhóm")
    xem = df_sk[df_sk["Nhóm"].isin(nhom)] if nhom else df_sk
    st.caption(f"{len(xem)} / {len(df_sk)} sự kiện")
    st.dataframe(xem, hide_index=True, width="stretch", height=480)
    c1, c2 = st.columns(2)
    c1.download_button("⬇️ Nhật ký (CSV – mở bằng Excel)", df_sk.to_csv(index=False).encode("utf-8-sig"),
                       file_name="nhat_ky_vrv.csv", mime="text/csv", width="stretch")
    dong_txt = ["NHẬT KÝ VẬN HÀNH – MÔ PHỎNG HỆ THỐNG ĐIỀU HÒA KHÔNG KHÍ TRUNG TÂM VRV",
                f"{TRUONG} – {DON_VI} – {TAC_GIA}", ""]
    dong_txt += [f"{r['Thời điểm']}  [{r['Nhóm']}] {r['Nội dung']}" for _, r in df_sk.iterrows()]
    c2.download_button("⬇️ Nhật ký (TXT)", "\n".join(dong_txt).encode("utf-8"), file_name="nhat_ky_vrv.txt",
                       mime="text/plain", width="stretch")

with tabs[4]:
    hien_tai = None if kt else cd.su_co
    for key, s in SU_CO.items():
        if key == "binh_thuong":
            continue
        tieu_de = f"{'▶ ' if key == hien_tai else ''}{s.ten}  ·  _{s.nhom}_" + (f"  ·  mã **{s.ma}**" if s.ma else "")
        with st.expander(tieu_de, expanded=key == hien_tai):
            st.markdown(f"**Cơ chế:** {s.co_che}")
            st.markdown("**Dấu hiệu nhận biết:**\n" + "\n".join(f"- {d}" for d in s.dau_hieu))
            st.markdown(f"**Kiểm tra – xử lý:** {s.kiem_tra}")
    st.markdown("##### Bảng mã lỗi thường gặp trên hệ VRV kiểu Daikin")
    MA = [("A1", "Lỗi bo mạch (PCB) dàn lạnh", ""), ("A3", "Lỗi mức nước xả (phao báo mức, bơm nước ngưng)", "✔"),
          ("A6", "Động cơ quạt dàn lạnh bị kẹt / quá tải", "✔"), ("A9", "Lỗi van tiết lưu điện tử dàn lạnh", ""),
          ("AF", "Bất thường hệ thống thoát nước / độ ẩm", ""), ("C4", "Cảm biến nhiệt độ ống lỏng dàn lạnh (R2T)", "✔"),
          ("C5", "Cảm biến nhiệt độ ống gas dàn lạnh (R3T)", ""), ("C9", "Cảm biến nhiệt độ gió hồi (R1T)", ""),
          ("E3", "Áp suất cao bất thường – rơ-le áp suất cao tác động", "✔"), ("E4", "Áp suất thấp bất thường", "✔"),
          ("E5", "Máy nén inverter bị kẹt / quá tải khi khởi động", "✔"), ("E7", "Động cơ quạt dàn nóng bất thường", "✔"),
          ("E9", "Lỗi van tiết lưu điện tử dàn nóng", ""), ("F3", "Nhiệt độ đường đẩy bất thường", "✔"),
          ("H9", "Cảm biến nhiệt độ ngoài trời", ""), ("J3", "Cảm biến nhiệt độ ống đẩy", ""),
          ("L4", "Nhiệt độ cánh tản nhiệt bo inverter cao", ""), ("L5", "Quá dòng tức thời máy nén inverter", ""),
          ("U0", "Thiếu môi chất lạnh", "✔"), ("U1", "Ngược pha / mất pha nguồn", ""), ("U2", "Điện áp nguồn bất thường", ""),
          ("U4", "Lỗi truyền tín hiệu dàn lạnh – dàn nóng", "✔"), ("U5", "Lỗi truyền tín hiệu remote – dàn lạnh", ""),
          ("UA", "Kết hợp dàn lạnh – dàn nóng không phù hợp / quá số dàn", ""), ("UF", "Đấu chéo dây tín hiệu / đường ống", "")]
    st.dataframe(pd.DataFrame(MA, columns=["Mã", "Ý nghĩa", "Có trong mô phỏng"]), hide_index=True, width="stretch")
    st.caption("Ý nghĩa mã lỗi có thể khác nhau theo đời máy – đối chiếu Service Manual của đúng model khi sửa chữa thực tế. "
               "Mẹo: dùng nút «⏭ sự kiện» trên sơ đồ để nhảy tới các thời điểm bộ điều khiển đổi trạng thái.")

with tabs[5]:
    st.markdown(f"""
**1. Hệ VRV bơm nhiệt 2 ống**
- Hai ống chính từ dàn nóng: **ống gas** và **ống lỏng**, chia cho các dàn lạnh bằng **bộ chia gas REFNET chữ Y**
  (REFNET joint – mỗi bộ chia tách 1 dòng thành 2): bộ chia R3, R2 trên trục ống đứng rẽ vào từng tầng; trên mỗi tầng
  tuyến ống chạy trong trần, mỗi dàn lạnh rẽ ra từ một bộ chia Y (dàn cuối tuyến nối vào bộ chia cuối). Kích thước ống
  sau mỗi bộ chia chọn theo tổng chỉ số các dàn phía sau.
- Mọi dàn lạnh chạy **cùng một chế độ** – chế độ của hệ thống:
  - **Làm lạnh**: van 4 ngả nối đầu đẩy máy nén với dàn nóng – dàn nóng là **dàn ngưng**, các dàn lạnh là dàn bay hơi;
    ống gas chứa hơi hạ áp đi về máy nén, ống lỏng đưa lỏng cao áp tới các dàn.
  - **Sưởi**: van 4 ngả đảo chiều – hơi nóng cao áp theo ống gas tới các dàn lạnh (dàn ngưng), lỏng theo ống lỏng về
    dàn nóng (dàn bay hơi).

**2. Chọn chế độ hệ thống – đang đặt: {CHE_DO_HE[cd.che_do_he]}{f" (dàn {cd.dan_chu})" if cd.che_do_he == "chu" else ""}**
- **Công tắc chọn chế độ** (cool/heat selector): cả hệ cố định LẠNH hoặc SƯỞI.
- **Theo remote dàn chủ**: chỉ remote dàn chủ được chọn chế độ (Auto theo nhiệt độ phòng của dàn chủ); dàn chủ đổi chế độ
  sau 5 phút thì cả hệ đổi theo.
- **Tự động theo nhu cầu** (bộ điều khiển trung tâm): mỗi dàn ở chế độ Auto «bỏ phiếu» theo độ lệch nhiệt độ phòng so với
  nhiệt độ đặt (trọng số theo năng suất); dàn đặt cố định Lạnh/Sưởi cũng được tính. Hệ chỉ đổi khi nhu cầu chế độ kia lớn
  hơn 1,5 lần + 1 kW, kéo dài 10 phút và đã giữ chế độ cũ ít nhất {T_GIU_CHE_DO // 60} phút. Dàn gió tươi không tham gia.
- **Đổi chế độ**: máy nén dừng, đảo van 4 ngả, cân bằng áp suất {T_DAO_VAN // 60} phút (remote «ĐỔI C.ĐỘ»), rồi khởi động lại.
- **Xung đột chế độ**: dàn đặt cố định LẠNH (hoặc SƯỞI) khác chế độ hệ thống chỉ chạy quạt (remote «XUNG ĐỘT»). Phòng cần
  làm lạnh quanh năm (phòng máy chủ) nên dùng hệ riêng hoặc hệ VRV thu hồi nhiệt.

**3. Máy nén inverter và quạt dàn nóng**
- Làm lạnh: máy nén bám **Te mục tiêu** ({fmt(cd.te_dat)} °C{", có VRT nâng tới +5 K khi các phòng gần đạt" if cd.vrt else ""}),
  quạt dàn nóng bám **Tc** 40 °C.
- Sưởi: máy nén bám **Tc mục tiêu** ({fmt(cd.tc_dat)} °C); quạt dàn nóng chạy 100 %, chỉ giảm khi tải sưởi rất nhỏ.
- Tần số {F_MIN:.0f}–{F_MAX:.0f} Hz. Ghép mô-đun khi một mô-đun chạy ≥ 95 Hz quá 3 phút; bớt mô-đun khi ≤ 30 Hz quá 5 phút;
  ưu tiên mô-đun ít giờ chạy. Chống khởi động lại trong {T_NGHI_NEN // 60} phút.
- Tải rất nhỏ (ví dụ chỉ còn 1–2 phòng chạy ban đêm): ở tần số tối thiểu bộ điều khiển mở **van bypass gas nóng**
  (tối đa {BP_MAX * 100:.0f} % lưu lượng, kèm phun lỏng làm mát đường hút); vẫn thừa thì máy nén dừng tạm.

**4. Dàn lạnh**
- Thermostat ±0,5 K quanh nhiệt độ đặt; quạt H/M/L theo độ lệch nhiệt độ; thermo-off làm lạnh: quạt L, EEV đóng.
- Làm lạnh: EEV giữ **độ quá nhiệt SH ≈ 5 K**. Sưởi: EEV giữ **độ quá lạnh SC ≈ 5 K**; thermo-off sưởi: quạt LL, EEV hé mở.
- Sưởi – **khởi động nóng**: quạt chưa chạy cho tới khi dàn đủ nóng (≈ 90 s) để không thổi gió lạnh.
- Chế độ **Auto** trên remote: dàn chạy theo chế độ hệ thống; muốn LẠNH khi phòng cao hơn đặt 1 K, muốn SƯỞI khi thấp hơn 1 K.
- Dàn **xử lý gió tươi** (FXMQ-MF): 100 % gió ngoài, điều chỉnh để gió cấp ≈ 18 °C (lạnh) / 25 °C (sưởi).
- Dàn **âm trần nối ống gió** (FXDQ, FXSQ, FXMQ) giấu trong trần: gió phòng qua **miệng gió hồi** trên trần → **hộp/ống gió
  hồi** → phin lọc → cửa hút phía sau dàn; gió đã xử lý theo **ống gió cấp** tới các miệng gió cấp. Áp suất tĩnh ngoài
  (thấp / trung bình / cao) quyết định chiều dài ống gió và số miệng gió dàn đáp ứng được.

**5. Hồi dầu và xả đá**
- **Hồi dầu**: sau mỗi {CHU_KY_HOI_DAU // 3600} giờ máy nén chạy, tăng tần số, đóng bớt bypass, mở EEV các dàn đang làm lạnh
  trong {T_HOI_DAU // 60} phút để kéo dầu đọng trong ống về máy nén (remote hiện «HỒI DẦU»).
- **Xả đá dàn nóng** (khi sưởi, trời lạnh, Te < −1 °C): băng bám dần theo thời gian; đủ ngưỡng thì van 4 ngả đảo về
  vị trí làm lạnh – dàn nóng làm dàn ngưng, quạt dừng, các dàn sưởi dừng quạt (remote «XẢ ĐÁ»), 5–10 phút; xong thì khởi động nóng lại.

**6. Bảo vệ và mã lỗi**
- Giới hạn tần số khi Tc > 57 °C, đầu đẩy > 108 °C, Te < −1 °C (chống đóng băng dàn lạnh); điều khiển bảo vệ nhanh
  (giảm tần số, mở bypass, tăng/giảm quạt) khi Tc > 59 °C, đầu đẩy > 114 °C, Te < −25 °C.
- **E3** rơ-le áp suất cao (Tc ≥ 62,5 °C ≈ 4,0 MPa dư), **F3** đầu đẩy ≥ 120 °C, **E4** áp suất thấp (Te ≤ −30 °C):
  dừng máy nén, tự chạy lại sau 5 phút; tác động 3 lần trong 60 phút thì **khóa hệ thống**.
- **U0** thiếu gas: EEV phần lớn dàn mở gần hết, hơi lẫn đường lỏng hoặc độ quá nhiệt hơi hút cao kéo dài 10 phút.
- Lỗi một dàn lạnh (A3, A6, C4, U4) chỉ dừng dàn đó, các dàn khác vẫn chạy. **E5/E7** khóa mô-đun lỗi, chạy dự phòng bằng mô-đun còn lại.

**7. Bộ điều khiển trung tâm**
- Lệnh trung tâm (bật/tắt, chế độ, nhiệt độ đặt) ghi đè cài đặt remote; người dùng vẫn bấm remote theo lịch của phòng
  (bật lúc giờ bật, tắt lúc giờ tắt) trừ khi thao tác đó bị **khóa** từ trung tâm.
- **Giới hạn nhiệt độ đặt** theo dải, áp theo chế độ hệ thống (dải làm lạnh khi hệ làm lạnh, dải sưởi khi hệ sưởi).
- **Hạn chế remote**: bật/tắt (cấm hoặc chỉ cho tắt), nhiệt độ đặt, chế độ.
- **Lịch vận hành** và **liên động** (báo cháy, báo trộm, tiếp điểm cửa) sinh lệnh tự động vào đúng thời điểm.
- **Setback**: dàn đang tắt tự chạy khi nhiệt độ phòng vượt ngưỡng, dừng khi về cách ngưỡng 2 K.
- **Dừng khẩn cấp**: tất cả dàn dừng, mọi lệnh bật bị từ chối cho tới khi hủy; sau khi hủy các dàn vẫn tắt, phải bật lại.
- **Hạn chế công suất**: công suất điện dàn nóng không vượt mức đặt (70 % hoặc 40 %) × {fmt(W_DINH_MUC)} kW (định mức) – bộ điều khiển giảm tần số;
  mức ≤ 50 % chỉ cho chạy một mô-đun.
""")

with tabs[6]:
    st.markdown("##### 14 kiểu dàn lạnh trong mô phỏng")
    st.dataframe(pd.DataFrame([{
        "Dàn": p.so, "Mã dòng": p.kieu, "Kiểu": p.kieu_dan.ten, "Lắp đặt / hướng thổi": p.kieu_dan.thoi,
        "Chỉ số": p.chi_so, "Lạnh (kW)": fmt(p.q_lanh), "Sưởi (kW)": fmt(p.q_suoi), "Phòng": p.ten, "Tầng": p.tang,
        "Diện tích (m²)": fmt(p.dien_tich, 0) if p.dien_tich else "–"} for p in PHONG]), hide_index=True, width="stretch")
    st.markdown(f"""
**Mô hình tính**
- Mỗi bước {DT:.0f} s giải tựa ổn định phía môi chất với hai ẩn Te, Tc: lưu lượng máy nén (thể tích quét × tần số × hiệu suất
  thể tích, trừ phần đi tắt qua bypass) bằng tổng lưu lượng qua các dàn ngưng và bằng tổng lưu lượng qua các dàn bay hơi.
- Dàn lạnh làm lạnh: năng suất ∝ hệ số truyền nhiệt × (nhiệt độ gió vào − nhiệt độ bay hơi), có hiệu chỉnh phần diện tích quá nhiệt;
  EEV giới hạn lưu lượng (mở hết 2000 xung). Dàn sưởi tương tự với phần diện tích quá lạnh.
- Dàn nóng: hiệu suất ε–NTU theo lưu lượng gió (quạt + cô lập bớt dàn ở tải nhỏ), giảm khi bám bẩn hoặc bám băng.
- Tính chất R410A lấy từ CoolProp, xấp xỉ đa thức để tính nhanh (sai số < 0,5 %).
- Mỗi phòng 2 nút nhiệt: không khí + đồ đạc (nhanh) và kết cấu bao che (chậm); tải gồm truyền nhiệt qua vỏ, bức xạ mặt trời theo
  hướng, người, đèn, thiết bị theo lịch. Hệ số tải từng phòng được chọn để tải đỉnh mùa hè ≈ 80 % năng suất hiện của dàn.
- Hiệu chỉnh năng suất theo chiều dài ống tương đương lấy từ thẻ «Kiểm tra thiết kế».

**Giới hạn:** không mô phỏng tổn thất áp từng đoạn ống, quán tính lượng môi chất trong ống, quá trình độ ẩm chi tiết (lấy tỉ số
nhiệt hiện SHR = 0,75), bộ quá lạnh và mạch phun hơi của dàn nóng. Kết quả đúng xu hướng, gần đúng về trị số; dùng cho giảng dạy.
Thông số thiết bị, ngưỡng điều khiển và mã lỗi là giá trị điển hình mang tính đào tạo, cần đối chiếu tài liệu kỹ thuật
(Engineering Data, Service Manual) của hãng khi áp dụng thực tế.
""")
