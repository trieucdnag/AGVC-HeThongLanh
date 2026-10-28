# -*- coding: utf-8 -*-
"""
AGVC - Đồ thị lgP-h hệ thống lạnh GHÉP TẦNG (cascade): 2 vòng tuần hoàn, 2 môi chất, thiết bị ngưng tụ - bay hơi
Phiên bản chạy độc lập trên Windows / macOS (offline hoặc webapp LAN), không cần Hugging Face.
Nguồn dữ liệu: MQTT thời gian thực (HiveMQ Cloud / Mosquitto nội bộ) hoặc nhập tay.
Tác giả: ThS. Lê Vĩnh Triều - Bộ môn Điện lạnh, Khoa Điện, Trường Cao đẳng nghề An Giang
"""
import json
import threading
import uuid
from collections import deque
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from CoolProp.CoolProp import PropsSI
from plotly.subplots import make_subplots

try:
    import paho.mqtt.client as mqtt
except ImportError:
    mqtt = None

_LOGO_PATH = Path(__file__).resolve().parent / "logo_truong.png"
st.set_page_config(page_title="AGVC Ghép tầng lgP-h", layout="wide",
                   page_icon=str(_LOGO_PATH) if _LOGO_PATH.exists() else "❄️")

# =====================================================================
# 1. CẤU HÌNH (config.json đặt cạnh app.py)
# =====================================================================
APP_DIR = Path(__file__).resolve().parent
DEFAULT_CFG = {
    "password": "",
    "che_do_mac_dinh": "Nhập tay",
    "mqtt": {
        "host": "xxxxxxxx.s1.eu.hivemq.cloud", "port": 8883, "tls": True, "websocket": False,
        "username": "", "password": "", "topic": "AGVC/HTLGT/data",
        "pressure_unit": "bar (tuyệt đối)", "refresh_s": 3,
        "keys": {"P_bayhoi_thap": "P_bayhoi_thap", "P_ngung_thap": "P_ngung_thap",
                 "T_hut_thap": "T_hut_thap", "T_day_thap": "T_day_thap", "T_long_thap": "T_long_thap",
                 "P_bayhoi_cao": "P_bayhoi_cao", "P_ngung_cao": "P_ngung_cao",
                 "T_hut_cao": "T_hut_cao", "T_day_cao": "T_day_cao", "T_long_cao": "T_long_cao"},
    },
}


def load_config():
    cfg = json.loads(json.dumps(DEFAULT_CFG))
    f = APP_DIR / "config.json"
    if not f.exists():                      # bản tải từ GitHub: dùng file mẫu
        f = APP_DIR / "config.example.json"
    if f.exists():
        try:
            user = json.loads(f.read_text(encoding="utf-8"))
            cfg["password"] = user.get("password", cfg["password"])
            cfg["che_do_mac_dinh"] = user.get("che_do_mac_dinh", "Nhập tay")   # "Nhập tay" hoặc "MQTT"
            cfg["mqtt"].update({k: v for k, v in user.get("mqtt", {}).items() if k != "keys"})
            cfg["mqtt"]["keys"].update(user.get("mqtt", {}).get("keys", {}))
        except Exception as e:
            st.warning(f"Không đọc được config.json ({e}). Dùng cấu hình mặc định.")
    # Ghi đè bằng st.secrets (Streamlit Cloud hoặc .streamlit/secrets.toml) – không lưu mật khẩu trong mã nguồn
    try:
        sec = st.secrets
        if "password" in sec:
            cfg["password"] = str(sec["password"])
        if "che_do_mac_dinh" in sec:
            cfg["che_do_mac_dinh"] = str(sec["che_do_mac_dinh"])
        if "mqtt" in sec:
            m = {k: v for k, v in dict(sec["mqtt"]).items()}
            keys = dict(m.pop("keys", {}) or {})
            cfg["mqtt"].update(m)
            cfg["mqtt"]["keys"].update(keys)
    except Exception:
        pass
    return cfg


def luu_cau_hinh(mqtt_cfg):
    """Ghi cấu hình MQTT người dùng nhập vào config.json (cạnh app.py)."""
    f = APP_DIR / "config.json"
    try:
        data = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
    except Exception:
        data = {}
    data.setdefault("password", CFG.get("password", ""))
    data.setdefault("che_do_mac_dinh", CFG.get("che_do_mac_dinh", "Nhập tay"))
    data["mqtt"] = {**CFG["mqtt"], **mqtt_cfg}
    try:
        f.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        CFG["mqtt"].update(mqtt_cfg)
        return True, f"Đã lưu vào {f.name} – lần sau mở phần mềm sẽ tự điền."
    except OSError as e:
        return False, f"Không lưu được ({e}). Trên Streamlit Cloud hãy khai báo trong Secrets."


CFG = load_config()

PRESSURE_UNITS = {
    "bar (tuyệt đối)": lambda v: v,
    "bar (dư - đồng hồ)": lambda v: v + 1.01325,
    "MPa (dư - đồng hồ)": lambda v: v * 10 + 1.01325,
    "kPa (dư - đồng hồ)": lambda v: v / 100 + 1.01325,
    "psi (dư - đồng hồ)": lambda v: v * 0.0689476 + 1.01325,
}
P_KEYS = ("P_bayhoi_thap", "P_ngung_thap", "P_bayhoi_cao", "P_ngung_cao")


# =====================================================================
# 2. BỘ NHẬN DỮ LIỆU MQTT (chạy nền, dùng chung cho mọi người xem)
# =====================================================================
def _is_number(v):
    try:
        float(v)
        return not isinstance(v, bool)
    except (TypeError, ValueError):
        return False


class MqttFeed:
    def __init__(self):
        self.lock = threading.Lock()
        self.client = None
        self.sig = None
        self.status = "Chưa kết nối"
        self.values = {}
        self.last_time = None
        self.history = deque(maxlen=3600)

    def _on_connect(self, client, userdata, flags, reason_code, properties):
        if reason_code.is_failure:
            self.status = f"❌ Broker từ chối: {reason_code}"
        else:
            self.status = "✅ Đã kết nối"
            client.subscribe(self.sig[-1])

    def _on_disconnect(self, client, userdata, flags, reason_code, properties):
        self.status = f"⚠️ Mất kết nối ({reason_code}) – đang thử lại…"

    def _on_message(self, client, userdata, msg):
        text = msg.payload.decode("utf-8", errors="ignore").strip()
        new = {}
        try:
            data = json.loads(text)
            if isinstance(data, dict):
                new = {k: float(v) for k, v in data.items() if _is_number(v)}
            elif _is_number(data):
                new = {msg.topic.split("/")[-1]: float(data)}
        except ValueError:
            if _is_number(text):
                new = {msg.topic.split("/")[-1]: float(text)}
        if not new:
            return
        now = datetime.now()
        with self.lock:
            self.values.update(new)
            self.last_time = now
            self.history.append({"Thời gian": now, **self.values})

    def connect(self, host, port, tls, websocket, username, password, topic):
        sig = (host, int(port), tls, websocket, username, password, topic)
        if sig == self.sig and self.client is not None:
            return
        self.stop()
        self.sig = sig
        self.values, self.last_time = {}, None
        self.history.clear()
        try:
            c = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2,
                            client_id=f"agvc-gheptang-{uuid.uuid4().hex[:8]}",
                            transport="websockets" if websocket else "tcp")
            if username:
                c.username_pw_set(username, password)
            if tls:  # HiveMQ Cloud bắt buộc TLS; certifi tránh lỗi chứng chỉ trên macOS
                try:
                    import certifi
                    c.tls_set(ca_certs=certifi.where())
                except ImportError:
                    c.tls_set()
            if websocket:  # HiveMQ Cloud WebSocket: cổng 8884, đường dẫn /mqtt
                c.ws_set_options(path="/mqtt")
            c.on_connect, c.on_disconnect, c.on_message = (
                self._on_connect, self._on_disconnect, self._on_message)
            c.reconnect_delay_set(1, 30)
            c.connect_async(host, int(port), keepalive=30)
            c.loop_start()
            self.client = c
            self.status = "⏳ Đang kết nối…"
        except Exception as e:
            self.status = f"❌ Lỗi kết nối: {e}"

    def stop(self):
        if self.client is not None:
            try:
                self.client.loop_stop()
                self.client.disconnect()
            except Exception:
                pass
        self.client, self.sig = None, None
        self.status = "Chưa kết nối"

    def snapshot(self):
        with self.lock:
            return dict(self.values), self.last_time, list(self.history)


@st.cache_resource
def get_feed():
    return MqttFeed()


# =====================================================================
# 3. TÍNH TOÁN NHIỆT ĐỘNG (CoolProp)
# =====================================================================
def get_point(fluid, P_bar, prop_type, prop_val, name):
    P = P_bar * 1e5
    h = PropsSI('H', prop_type, prop_val, 'P', P, fluid) / 1000
    t = PropsSI('T', 'H', h * 1000, 'P', P, fluid) - 273.15
    s = PropsSI('S', 'H', h * 1000, 'P', P, fluid) / 1000
    v = 1 / PropsSI('D', 'H', h * 1000, 'P', P, fluid)
    try:
        x = PropsSI('Q', 'H', h * 1000, 'P', P, fluid)
    except Exception:
        x = -1
    return {"Điểm": name, "T (°C)": round(t, 2), "P (bar)": round(P_bar, 2),
            "h (kJ/kg)": round(h, 2), "s (kJ/kg.K)": round(s, 3),
            "v (m3/kg)": round(v, 4), "x": f"{x:.2f}" if 0 <= x <= 1 else "N/A"}


@st.cache_data
def get_smooth_saturation_curve(fluid):
    T_crit = PropsSI('Tcrit', fluid)
    T_min = PropsSI('Tmin', fluid) + 0.1
    T_range = np.sort(T_crit - np.logspace(np.log10(0.1), np.log10(T_crit - T_min), 150))
    h_l, h_v, ps = [], [], []
    for t in T_range:  # bỏ qua điểm CoolProp không hội tụ (sát điểm tới hạn của hỗn hợp giả đơn chất)
        try:
            hl_, hv_, p_ = (PropsSI('H', 'T', t, 'Q', 0, fluid) / 1000, PropsSI('H', 'T', t, 'Q', 1, fluid) / 1000,
                            PropsSI('P', 'T', t, 'Q', 0, fluid) / 1e5)
        except Exception:
            continue
        h_l.append(hl_); h_v.append(hv_); ps.append(p_)
    return h_l, h_v, ps






def compute_stage(fluid, p0, pk, t_hut, t_day, t_long, eta, names, label):
    """
    Một vòng tuần hoàn 1 cấp nén.  names = (hút, đẩy, đẩy LT, lỏng, sau TL, hơi bh, lỏng bh)
    t_day = None  → tính điểm đẩy từ hiệu suất chỉ thị eta.
    """
    n1, n2, n2s, n3, n4, n1p, n3p = names
    warns = []
    if not (0 < p0 < pk):
        raise ValueError(f"{label}: áp suất bay hơi phải nhỏ hơn áp suất ngưng tụ.")
    pc = PropsSI('Pcrit', fluid) / 1e5
    if pk >= pc:
        raise ValueError(f"{label}: P ngưng tụ {pk:.2f} bar vượt áp suất tới hạn của {fluid} ({pc:.1f} bar, "
                         f"tc = {PropsSI('Tcrit', fluid) - 273.15:.1f} °C) – giảm nhiệt độ ngưng tụ tầng này.")
    pmin = PropsSI('P', 'T', PropsSI('Tmin', fluid) + 0.5, 'Q', 1, fluid) / 1e5
    if p0 <= pmin:
        raise ValueError(f"{label}: P bay hơi {p0:.3f} bar thấp hơn giới hạn của {fluid} "
                         f"(t ≥ {PropsSI('Tmin', fluid) - 273.15:.1f} °C).")

    p1p = get_point(fluid, p0, 'Q', 1, n1p)
    p3p = get_point(fluid, pk, 'Q', 0, n3p)
    t0, tk = p1p["T (°C)"], p3p["T (°C)"]

    if t_hut <= t0 + 0.05:
        warns.append(f"{label}: T hút = {t_hut:.1f} °C ≤ t0 = {t0:.1f} °C, không có quá nhiệt – lấy điểm {n1} "
                     "là hơi bão hòa khô (nguy cơ ngập lỏng).")
        p1 = get_point(fluid, p0, 'Q', 1, n1)
    else:
        p1 = get_point(fluid, p0, 'T', t_hut + 273.15, n1)

    p2s = get_point(fluid, pk, 'S', p1["s (kJ/kg.K)"] * 1000, n2s)
    H = "h (kJ/kg)"
    if t_day is None:
        h2 = p1[H] + (p2s[H] - p1[H]) / eta
        p2 = get_point(fluid, pk, 'H', h2 * 1000, n2)
    elif t_day <= p2s["T (°C)"]:
        warns.append(f"{label}: T đẩy = {t_day:.1f} °C thấp hơn nhiệt độ nén đoạn nhiệt ({p2s['T (°C)']:.1f} °C) – "
                     f"kiểm tra cảm biến. Tạm lấy điểm {n2} = {n2s}.")
        p2 = dict(p2s, **{"Điểm": n2})
    else:
        p2 = get_point(fluid, pk, 'T', t_day + 273.15, n2)

    if t_long >= tk - 0.05:
        warns.append(f"{label}: T lỏng = {t_long:.1f} °C ≥ tk = {tk:.1f} °C, không có quá lạnh – lấy điểm {n3} "
                     "là lỏng bão hòa.")
        p3 = dict(p3p, **{"Điểm": n3})
    else:
        p3 = get_point(fluid, pk, 'T', t_long + 273.15, n3)
    p4 = get_point(fluid, p0, 'H', p3[H] * 1000, n4)
    return dict(hut=p1, day=p2, dayS=p2s, long=p3, tl=p4, hbh=p1p, lbh=p3p), warns


VI_TRI = {"1": "Hút MN tầng thấp", "2": "Đẩy MN tầng thấp", "2s": "Nén đoạn nhiệt tầng thấp",
          "3": "Lỏng tầng thấp ra TB ngưng tụ – bay hơi", "4": "Sau TL tầng thấp (vào dàn bay hơi)",
          "1'": "Hơi bão hòa P0 tầng thấp", "3'": "Lỏng bão hòa Pk tầng thấp",
          "5": "Hút MN tầng cao (ra TB ngưng tụ – bay hơi)", "6": "Đẩy MN tầng cao",
          "6s": "Nén đoạn nhiệt tầng cao", "7": "Lỏng tầng cao ra dàn ngưng",
          "8": "Sau TL tầng cao (vào TB ngưng tụ – bay hơi)",
          "5'": "Hơi bão hòa P0 tầng cao", "7'": "Lỏng bão hòa Pk tầng cao"}

SCHEMATIC_SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 450" font-family="Arial, sans-serif" font-size="13">
<defs><marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#333"/></marker></defs>
<rect width="900" height="450" fill="#ffffff"/>
<text x="200" y="22" text-anchor="middle" font-weight="bold" fill="#2471a3">TẦNG THẤP (môi chất nhiệt độ thấp)</text>
<text x="700" y="22" text-anchor="middle" font-weight="bold" fill="#c0392b">TẦNG CAO (môi chất nhiệt độ cao)</text>
<!-- tầng thấp -->
<g fill="none" stroke-width="2.2">
 <path d="M146,130 H330 V160 H398" stroke="#8e44ad" marker-end="url(#a)"/>
 <path d="M400,300 H302" stroke="#8e44ad" marker-end="url(#a)"/>
 <path d="M258,300 H140 V356" stroke="#2471a3" marker-end="url(#a)"/>
 <path d="M40,384 H20 V130 H72" stroke="#2471a3" marker-end="url(#a)"/>
 <path d="M250,130 V82" stroke="#8e44ad" stroke-dasharray="3 3"/>
</g>
<rect x="228" y="38" width="44" height="44" rx="10" fill="#f5eef8" stroke="#8e44ad" stroke-width="2"/>
<text x="282" y="56" font-size="12" fill="#555">Bình giãn nở</text><text x="282" y="70" font-size="12" fill="#555">(giới hạn áp suất khi dừng)</text>
<circle cx="110" cy="130" r="36" fill="#f4f6f7" stroke="#333" stroke-width="2"/>
<text x="110" y="126" text-anchor="middle" font-weight="bold" font-size="12">MN</text><text x="110" y="141" text-anchor="middle" font-weight="bold" font-size="12">tầng thấp</text>
<path d="M258,290 L302,310 L302,290 L258,310 z" fill="#fff" stroke="#333" stroke-width="2"/>
<text x="280" y="282" text-anchor="middle" font-size="12">TL tầng thấp</text>
<rect x="40" y="358" width="200" height="52" rx="6" fill="#eaf2f8" stroke="#2471a3" stroke-width="2"/>
<text x="140" y="380" text-anchor="middle" font-weight="bold">Dàn bay hơi (buồng lạnh)</text><text x="140" y="398" text-anchor="middle" font-size="12">t0 tầng thấp</text>
<!-- thiết bị ngưng tụ - bay hơi -->
<rect x="400" y="120" width="100" height="210" rx="8" fill="#fbfcfc" stroke="#333" stroke-width="2.2"/>
<path d="M400,160 H425 L410,180 L440,200 L410,220 L440,240 L410,260 L440,280 L425,300 H400" fill="none" stroke="#8e44ad" stroke-width="2"/>
<path d="M500,300 H478 L462,280 L490,260 L462,240 L490,220 L462,200 L490,180 L478,160 H500" fill="none" stroke="#e67e22" stroke-width="2"/>
<text x="450" y="352" text-anchor="middle" font-weight="bold" font-size="12">TB ngưng tụ – bay hơi</text>
<text x="450" y="367" text-anchor="middle" font-size="12">(cascade)</text>
<text x="450" y="112" text-anchor="middle" font-size="11" fill="#555">tk thấp = t0 cao + Δt</text>
<!-- tầng cao -->
<g fill="none" stroke-width="2.2">
 <path d="M500,160 H600 V130 H752" stroke="#e67e22" marker-end="url(#a)"/>
 <path d="M790,166 V356" stroke="#c0392b" marker-end="url(#a)"/>
 <path d="M640,384 H600 V300 H566" stroke="#c0392b" marker-end="url(#a)"/>
 <path d="M522,300 H502" stroke="#e67e22" marker-end="url(#a)"/>
</g>
<circle cx="790" cy="130" r="36" fill="#f4f6f7" stroke="#333" stroke-width="2"/>
<text x="790" y="126" text-anchor="middle" font-weight="bold" font-size="12">MN</text><text x="790" y="141" text-anchor="middle" font-weight="bold" font-size="12">tầng cao</text>
<path d="M522,290 L566,310 L566,290 L522,310 z" fill="#fff" stroke="#333" stroke-width="2"/>
<text x="544" y="282" text-anchor="middle" font-size="12">TL tầng cao</text>
<rect x="640" y="358" width="220" height="62" rx="6" fill="#fdecea" stroke="#c0392b" stroke-width="2"/>
<path d="M682,408 h10 l5,-6 l10,12 l10,-12 l10,12 l10,-12 l10,12 l10,-12 l10,12 l10,-12 l10,12 l10,-12 l5,6 h10" fill="none" stroke="#c0392b"/>
<text x="750" y="376" text-anchor="middle" font-weight="bold">Dàn ngưng tụ tầng cao</text><text x="750" y="392" text-anchor="middle" font-size="12">(thải nhiệt ra môi trường)</text>
<g font-weight="bold" font-size="15">
 <text x="40" y="122" fill="#2471a3">1</text><text x="200" y="122" fill="#8e44ad">2</text>
 <text x="350" y="292" fill="#8e44ad">3</text><text x="200" y="292" fill="#2471a3">4</text>
 <text x="660" y="122" fill="#e67e22">5</text><text x="800" y="260" fill="#c0392b">6</text>
 <text x="610" y="345" fill="#c0392b">7</text><text x="506" y="322" fill="#e67e22">8</text>
</g>
<text x="20" y="440" font-size="11" fill="#555">Tím: cao áp tầng thấp · Xanh: hạ áp tầng thấp · Đỏ: cao áp tầng cao · Cam: hạ áp tầng cao</text>
</svg>"""

LOW_FLUIDS = ['R23', 'R744', 'R170', 'R1150']
HIGH_FLUIDS = ['R404A', 'R507A', 'R134a', 'R290', 'R717', 'R1270']


def psat(fluid, t_c, q=1):
    return PropsSI('P', 'T', t_c + 273.15, 'Q', q, fluid) / 1e5


# =====================================================================
# 4. GIAO DIỆN
# =====================================================================
# ---- Thông tin đơn vị, tác giả (thống nhất cho cả 4 ứng dụng AGVC) ----
TRUONG = "Trường Cao đẳng nghề An Giang"
DON_VI = "Khoa Điện – Bộ môn Điện lạnh"
TAC_GIA = "ThS. Lê Vĩnh Triều"
CHUC_VU = "Trưởng bộ môn Điện lạnh"
PHIEN_BAN = "1.1"
LOGO = Path(__file__).resolve().parent / "logo_truong.png"


@st.cache_data(show_spinner=False)
def logo_base64() -> str:
    import base64
    return base64.b64encode(LOGO.read_bytes()).decode() if LOGO.exists() else ""


def sidebar_brand(ten_ung_dung):
    _logo = logo_base64()
    _img = (f"<img src='data:image/png;base64,{_logo}' style='width:46px;height:46px;flex:0 0 46px'>"
            if _logo else "")
    st.markdown(
        f"<div style='display:flex;align-items:center;gap:10px;line-height:1.3'>{_img}"
        f"<div style='font-size:.86em'><b>{TRUONG}</b><br>{DON_VI}</div></div>"
        f"<div style='text-align:center;line-height:1.45;margin-top:10px'>"
        f"<span style='font-size:1.05em'><b>{ten_ung_dung}</b></span><br>"
        f"Tác giả: <b>{TAC_GIA}</b><br><span style='font-size:.9em'>{CHUC_VU}</span></div>",
        unsafe_allow_html=True)
    st.markdown(f"<div style='text-align:center;font-size:0.78em;opacity:0.7'>Phiên bản {PHIEN_BAN} · "
                f"© 2026 {TAC_GIA} – {TRUONG}.<br>Bảo lưu mọi quyền.</div>", unsafe_allow_html=True)
    st.divider()


with st.sidebar:
    sidebar_brand("Đồ thị lgP-h hệ thống lạnh ghép tầng")
    if CFG["password"]:
        user_pwd = st.text_input("🔑 Mật khẩu", type="password")
        if user_pwd != CFG["password"]:
            (st.warning if user_pwd == "" else st.error)(
                "Vui lòng nhập mật khẩu ở thanh bên trái." if user_pwd == "" else "Sai mật khẩu!")
            st.stop()

st.title("❄️ Đồ thị lgP-h: Hệ thống lạnh ghép tầng (cascade)")

mc = CFG["mqtt"]
with st.sidebar:
    st.header("📡 Nguồn dữ liệu")
    opts = ["Nhập tay"] + (["MQTT – HiveMQ"] if mqtt else [])
    source = st.radio("Chọn nguồn", opts, horizontal=True, label_visibility="collapsed",
                      index=1 if (CFG.get("che_do_mac_dinh") == "MQTT" and mqtt) else 0)
    live = source != "Nhập tay"

    if live:
        chua_co_tk = mc["password"] in ("", "MAT_KHAU_HIVEMQ")
        with st.expander("Cấu hình broker MQTT", expanded=chua_co_tk):
            if chua_co_tk:
                st.info("Nhập **Username** và **Password** HiveMQ (giảng viên cung cấp), "
                        "rồi bấm **💾 Lưu cấu hình** để lần sau tự điền.")
            host = st.text_input("Broker", mc["host"])
            c1, c2 = st.columns(2)
            port = c1.number_input("Cổng", value=int(mc["port"]), step=1)
            refresh = c2.number_input("Làm mới (s)", value=float(mc["refresh_s"]), min_value=0.5, step=0.5)
            c3, c4 = st.columns(2)
            tls = c3.checkbox("TLS/SSL", mc["tls"], help="HiveMQ Cloud: bật, cổng 8883 (TCP) hoặc 8884 (WebSocket)")
            ws = c4.checkbox("WebSocket", mc["websocket"])
            m_user = st.text_input("Username", mc["username"])
            m_pass = st.text_input("Password", "" if chua_co_tk else mc["password"], type="password")
            topic = st.text_input("Topic", mc["topic"])
            p_unit = st.selectbox("Đơn vị áp suất cảm biến", list(PRESSURE_UNITS),
                                  index=list(PRESSURE_UNITS).index(mc["pressure_unit"]))
        with st.expander("Tên khóa dữ liệu (JSON key)"):
            keys = {k: st.text_input(k, v) for k, v in mc["keys"].items()}
        feed = get_feed()
        if m_user and not m_pass:
            feed.stop()
            st.warning("Chưa nhập Password HiveMQ – mở mục *Cấu hình broker MQTT* để nhập.")
        else:
            feed.connect(host, port, tls, ws, m_user, m_pass, topic)
        cb1, cb2 = st.columns(2)
        if cb1.button("💾 Lưu cấu hình", help="Ghi thông tin kết nối vào config.json – lần sau mở phần mềm tự điền"):
            ok, msg = luu_cau_hinh(dict(host=host, port=int(port), tls=tls, websocket=ws, username=m_user,
                                        password=m_pass, topic=topic, pressure_unit=p_unit,
                                        refresh_s=float(refresh), keys=keys))
            (st.success if ok else st.error)(msg)
        if cb2.button("🔄 Kết nối lại"):
            feed.stop()
            st.rerun()
        st.caption("Thông số bên dưới chỉ dùng khi cảm biến chưa gửi giá trị tương ứng.")

    st.header("🔵 Tầng thấp")
    fl_L = st.selectbox("Môi chất tầng thấp", LOW_FLUIDS, index=0,
                        help="R744 (CO2) chỉ dùng được với t0 ≥ −56 °C (điểm ba).")
    t0L = st.number_input("t0 tầng thấp – nhiệt độ bay hơi (°C)", value=-80.0, step=1.0)
    tkL = st.number_input("tk tầng thấp – nhiệt độ ngưng tụ (°C)", value=-30.0, step=1.0)
    shL = st.number_input("Quá nhiệt hơi hút tầng thấp (K)", value=10.0, min_value=0.0, step=1.0)
    scL = st.number_input("Quá lạnh lỏng tầng thấp (K)", value=3.0, min_value=0.0, step=1.0)

    st.header("🔴 Tầng cao")
    fl_H = st.selectbox("Môi chất tầng cao", HIGH_FLUIDS, index=0)
    t0H = st.number_input("t0 tầng cao – nhiệt độ bay hơi (°C)", value=-35.0, step=1.0)
    tkH = st.number_input("tk tầng cao – nhiệt độ ngưng tụ (°C)", value=40.0, step=1.0)
    shH = st.number_input("Quá nhiệt hơi hút tầng cao (K)", value=8.0, min_value=0.0, step=1.0)
    scH = st.number_input("Quá lạnh lỏng tầng cao (K)", value=4.0, min_value=0.0, step=1.0)

    st.header("⚙️ Chung")
    eta = st.slider("Hiệu suất chỉ thị máy nén ηi (khi nhập tay)", 0.50, 1.00, 0.75, 0.01,
                    help="Dùng để tính nhiệt độ đầu đẩy khi không có cảm biến T đẩy.")
    Q0_in = st.number_input("Năng suất lạnh Q0 (kW)", value=3.0, min_value=0.01, step=0.5)


# =====================================================================
# 5. KHỐI TÍNH TOÁN & HIỂN THỊ
# =====================================================================
with st.sidebar:
    show_callout = st.checkbox("🏷️ Hiện chú thích điểm nút trên đồ thị", value=True)


def add_callouts(fig, items):
    """
    Khung chú thích có mũi tên cho các điểm nút chính.
    items: (điểm, tiêu đề, màu, fx, fy[, dòng thêm[, "abs"]])
      - mặc định fx, fy là độ lệch của khung so với điểm, tính theo tỷ lệ phạm vi trục h và lgP;
      - "abs": fx, fy là vị trí khung theo tỷ lệ vùng vẽ (0..1).
    Khung luôn được giữ bên trong vùng vẽ.
    """
    if not show_callout:
        return
    H = "h (kJ/kg)"
    x0, x1 = fig.layout.xaxis.range
    y0, y1 = fig.layout.yaxis.range
    sx, sy = x1 - x0, y1 - y0
    for it in items:
        pt, title, color, fx, fy = it[:5]
        extra = it[5] if len(it) > 5 and it[5] else []
        mode = it[6] if len(it) > 6 else "rel"
        px, py = pt[H], float(np.log10(pt["P (bar)"]))
        if mode == "abs":
            bx, by = x0 + fx * sx, y0 + fy * sy
        else:
            bx, by = px + fx * sx, py + fy * sy
        bx = min(max(bx, x0 + 0.09 * sx), x1 - 0.09 * sx)
        by = min(max(by, y0 + (0.09 + 0.02 * len(extra)) * sy), y1 - (0.08 + 0.02 * len(extra)) * sy)
        txt = (f"<b>{title}</b><br>t = {pt['T (°C)']:.1f} °C<br>P = {pt['P (bar)']:.2f} bar"
               f"<br>h = {pt[H]:.1f} kJ/kg" + "".join(f"<br>{x}" for x in extra))
        fig.add_annotation(x=px, y=py, ax=bx, ay=by, axref="x", ayref="y", align="center", text=txt,
                           showarrow=True, arrowhead=2, arrowwidth=1.3, arrowcolor=color,
                           font=dict(color=color, size=11), bgcolor="rgba(255,255,255,0.92)",
                           bordercolor=color, borderwidth=1, borderpad=3)


def stage_figure(fluid, st_pts, names, title, col_hi, col_lo, col_cmp):
    H = "h (kJ/kg)"
    fig = go.Figure()
    hl, hv, ps_curve = get_smooth_saturation_curve(fluid)
    fig.add_trace(go.Scatter(x=hl, y=ps_curve, name='x = 0', line=dict(color='blue', width=1)))
    fig.add_trace(go.Scatter(x=hv, y=ps_curve, name='x = 1', line=dict(color='red', width=1)))
    p1, p2, p2s, p3, p4 = st_pts["hut"], st_pts["day"], st_pts["dayS"], st_pts["long"], st_pts["tl"]

    def seg(pts_, name, color, dash=None, width=3):
        fig.add_trace(go.Scatter(x=[q[H] for q in pts_], y=[q["P (bar)"] for q in pts_], mode='lines', name=name,
                                 hoverinfo='skip', line=dict(color=color, width=width, dash=dash)))
    n = names
    seg([p1, p2], f"Nén {n[0]}–{n[1]}", col_cmp)
    seg([p2, p3], f"Ngưng tụ {n[1]}–{n[3]}", col_hi)
    seg([p3, p4], f"Tiết lưu {n[3]}–{n[4]}", "black")
    seg([p4, p1], f"Bay hơi {n[4]}–{n[0]}", col_lo, width=4)
    seg([p1, p2s], f"Nén đoạn nhiệt {n[0]}–{n[2]}", "gold", dash="dash", width=2)
    refs = (st_pts["hbh"], st_pts["lbh"])
    fig.add_trace(go.Scatter(x=[q[H] for q in refs], y=[q["P (bar)"] for q in refs], mode='markers+text',
                             text=[q["Điểm"] for q in refs], textposition="bottom center",
                             marker=dict(color='orange', size=7), name="Điểm bão hòa (')"))
    pos = ["bottom right", "top right", "top left", "top left", "bottom left"]
    for pt, ps_ in zip((p1, p2, p2s, p3, p4), pos):
        fig.add_trace(go.Scatter(x=[pt[H]], y=[pt["P (bar)"]], mode='markers+text', text=[f"<b>{pt['Điểm']}</b>"],
                                 textposition=ps_, showlegend=False, hoverinfo="text",
                                 hovertext=f"Điểm {pt['Điểm']} – {VI_TRI[pt['Điểm']]}<br>{pt['T (°C)']} °C, "
                                           f"{pt['P (bar)']} bar, h = {pt[H]} kJ/kg",
                                 marker=dict(color='black', size=9)))
    p_lo, p_hi = p1["P (bar)"], p2["P (bar)"]
    ticks = [t for t in (0.1, 0.2, 0.3, 0.5, 0.7, 1, 1.5, 2, 3, 5, 7, 10, 15, 20, 30, 50, 70, 100)
             if p_lo * 0.3 <= t <= max(ps_curve) * 1.3]
    fig.update_yaxes(type="log", title="P (bar)", gridcolor='lightgray', tickvals=ticks,
                     range=[np.log10(p_lo * 0.3), np.log10(max(max(ps_curve), p_hi) * 1.15)])
    x_lo = min(hl) + 0.5 * (p3[H] - min(hl))
    fig.update_xaxes(title="h (kJ/kg)", gridcolor='lightgray', range=[x_lo, p2[H] + 40])
    fig.update_layout(height=600, template="plotly_white", margin=dict(l=10, r=10, t=90, b=10),
                      legend=dict(orientation="h", y=1.0, x=0, yanchor="bottom", font=dict(size=11)),
                      uirevision=fluid)
    add_callouts(fig, [
        (p1, f"{n[0]} – Hút máy nén", col_lo, 0.0, -0.17),
        (p2, f"{n[1]} – Đẩy máy nén", col_cmp, -0.12, 0.15),
        (p3, f"{n[3]} – Lỏng sau ngưng tụ", col_hi, 0.12, 0.15),
        (p4, f"{n[4]} – Sau van tiết lưu", col_lo, 0.06, -0.17),
    ])
    return fig


@st.fragment(run_every=refresh if live else None)
def dashboard():
    # --- giá trị nhập tay (theo nhiệt độ bão hòa) ---
    try:
        v = dict(P_bayhoi_thap=psat(fl_L, t0L, 1), P_ngung_thap=psat(fl_L, tkL, 0),
                 P_bayhoi_cao=psat(fl_H, t0H, 1), P_ngung_cao=psat(fl_H, tkH, 0),
                 T_hut_thap=t0L + shL, T_long_thap=tkL - scL, T_day_thap=None,
                 T_hut_cao=t0H + shH, T_long_cao=tkH - scH, T_day_cao=None)
    except Exception:
        st.error(f"Nhiệt độ nhập ngoài phạm vi của môi chất. {fl_L}: {PropsSI('Tmin', fl_L) - 273.15:.1f} ÷ "
                 f"{PropsSI('Tcrit', fl_L) - 273.15:.1f} °C; {fl_H}: {PropsSI('Tmin', fl_H) - 273.15:.1f} ÷ "
                 f"{PropsSI('Tcrit', fl_H) - 273.15:.1f} °C.")
        return
    history = []
    if live:
        raw, last_time, history = get_feed().snapshot()
        conv = PRESSURE_UNITS[p_unit]
        used = []
        for name, key in keys.items():
            if key and key in raw:
                v[name] = conv(raw[key]) if name in P_KEYS else raw[key]
                used.append(name)
        if last_time is None:
            st.info(f"⏳ Chưa nhận dữ liệu trên topic `{topic}` – đang dùng thông số nhập tay. ({get_feed().status})")
        else:
            age = (datetime.now() - last_time).total_seconds()
            badge = "🟢" if age < 10 else ("🟠" if age < 60 else "🔴")
            st.caption(f"{badge} MQTT {get_feed().status} · dữ liệu lúc {last_time:%H:%M:%S} "
                       f"({age:.0f} s trước) · từ cảm biến: {', '.join(used) or 'không khớp khóa nào'}")

    warns = []
    try:
        L, wL = compute_stage(fl_L, v["P_bayhoi_thap"], v["P_ngung_thap"], v["T_hut_thap"], v["T_day_thap"],
                              v["T_long_thap"], eta, ("1", "2", "2s", "3", "4", "1'", "3'"), "Tầng thấp")
        Hs, wH = compute_stage(fl_H, v["P_bayhoi_cao"], v["P_ngung_cao"], v["T_hut_cao"], v["T_day_cao"],
                               v["T_long_cao"], eta, ("5", "6", "6s", "7", "8", "5'", "7'"), "Tầng cao")
    except Exception as e:
        st.error(f"Lỗi tính toán: {e}")
        return
    warns += wL + wH

    H = "h (kJ/kg)"
    p1, p2, p2s, p3, p4 = L["hut"], L["day"], L["dayS"], L["long"], L["tl"]
    p5, p6, p6s, p7, p8 = Hs["hut"], Hs["day"], Hs["dayS"], Hs["long"], Hs["tl"]
    t0_L, tk_L = L["hbh"]["T (°C)"], L["lbh"]["T (°C)"]
    t0_H, tk_H = Hs["hbh"]["T (°C)"], Hs["lbh"]["T (°C)"]
    dt_cas = tk_L - t0_H
    if dt_cas <= 0:
        st.error(f"tk tầng thấp ({tk_L:.1f} °C) phải cao hơn t0 tầng cao ({t0_H:.1f} °C) thì tầng cao mới nhận "
                 "được nhiệt ngưng tụ của tầng thấp. Tăng tk tầng thấp hoặc giảm t0 tầng cao.")
        return
    if dt_cas < 2:
        warns.append(f"Độ chênh nhiệt độ ở TB ngưng tụ – bay hơi Δt = {dt_cas:.1f} K quá nhỏ – thiết bị phải rất lớn.")
    elif dt_cas > 10:
        warns.append(f"Độ chênh nhiệt độ ở TB ngưng tụ – bay hơi Δt = {dt_cas:.1f} K lớn – tổn thất năng lượng cao, "
                     "kiểm tra bám bẩn / thiếu gas tầng cao.")
    for w in warns:
        st.warning(w)

    q0 = p1[H] - p4[H]
    G_L = Q0_in / q0
    l_L, l_H = p2[H] - p1[H], p6[H] - p5[H]
    N_L = G_L * l_L
    Q_cas = G_L * (p2[H] - p3[H])
    q0H = p5[H] - p8[H]
    G_H = Q_cas / q0H
    N_H = G_H * l_H
    Qk = G_H * (p6[H] - p7[H])
    N = N_L + N_H
    eps, eps_L, eps_H = Q0_in / N, Q0_in / N_L, Q_cas / N_H
    eta_L, eta_H = (p2s[H] - p1[H]) / l_L * 100, (p6s[H] - p5[H]) / l_H * 100
    pi_L, pi_H = p2["P (bar)"] / p1["P (bar)"], p6["P (bar)"] / p5["P (bar)"]
    V_L, V_H = G_L * p1["v (m3/kg)"] * 3600, G_H * p5["v (m3/kg)"] * 3600

    st.subheader("📡 Dữ liệu từ cảm biến" if live else "📡 Thông số đầu vào (quy đổi)")
    items = [("P0 thấp", p1["P (bar)"], "bar"), ("Pk thấp", p2["P (bar)"], "bar"),
             ("T hút thấp", p1["T (°C)"], "°C"), ("T đẩy thấp", p2["T (°C)"], "°C"), ("T lỏng thấp", p3["T (°C)"], "°C"),
             ("P0 cao", p5["P (bar)"], "bar"), ("Pk cao", p6["P (bar)"], "bar"),
             ("T hút cao", p5["T (°C)"], "°C"), ("T đẩy cao", p6["T (°C)"], "°C"), ("T lỏng cao", p7["T (°C)"], "°C")]
    for row in (items[:5], items[5:]):
        for col, (lab, val, u) in zip(st.columns(5), row):
            col.metric(lab, f"{val:.2f} {u}" if u == "bar" else f"{val:.1f} {u}")

    st.subheader("🚀 Kết quả tính toán")
    res = [("t0 / tk tầng thấp", f"{t0_L:.1f} / {tk_L:.1f} °C"), ("t0 / tk tầng cao", f"{t0_H:.1f} / {tk_H:.1f} °C"),
           ("Δt TB ngưng tụ – bay hơi", f"{dt_cas:.1f} K"), ("π thấp / π cao", f"{pi_L:.2f} / {pi_H:.2f}"),
           ("G tầng thấp", f"{G_L:.4f} kg/s"), ("G tầng cao", f"{G_H:.4f} kg/s"),
           ("Q cascade", f"{Q_cas:.2f} kW"), ("Nhiệt thải Qk", f"{Qk:.2f} kW"),
           ("N thấp + N cao", f"{N_L:.2f} + {N_H:.2f} kW"), ("Hệ số lạnh ε", f"{eps:.2f}"),
           ("Vtt tầng thấp", f"{V_L:.1f} m³/h"), ("Vtt tầng cao", f"{V_H:.1f} m³/h")]
    for i in range(0, len(res), 4):
        for col, (lab, val) in zip(st.columns(4), res[i:i + 4]):
            col.metric(lab, val)

    with st.expander("🧭 Sơ đồ nguyên lý hệ thống lạnh ghép tầng", expanded=True):
        cs, ct = st.columns([1.7, 1])
        cs.image(SCHEMATIC_SVG, width="stretch")
        ct.markdown(f"""
**Nguyên lý làm việc** – hai vòng tuần hoàn **độc lập**, hai môi chất khác nhau ({fl_L} / {fl_H}):
- **Tầng thấp ({fl_L}):** 1 → 2 nén; **2 → 3** ngưng tụ trong **TB ngưng tụ – bay hơi**, thải nhiệt cho tầng cao; 3 → 4 tiết lưu; **4 → 1** bay hơi trong dàn lạnh, thu nhiệt buồng lạnh ở t0 rất thấp.
- **Tầng cao ({fl_H}):** 5 → 6 nén; 6 → 7 ngưng tụ, thải nhiệt ra môi trường; 7 → 8 tiết lưu; **8 → 5** bay hơi trong TB ngưng tụ – bay hơi, nhận nhiệt ngưng tụ của tầng thấp.
- Điều kiện ghép tầng: **tk tầng thấp = t0 tầng cao + Δt** (Δt ≈ 3 ÷ 5 K).
- **Bình giãn nở** nối với tầng thấp: khi dừng máy, môi chất tầng thấp nóng lên tới nhiệt độ môi trường (trên nhiệt độ tới hạn), bình giãn nở giữ áp suất không vượt giới hạn.
- Ưu điểm: mỗi môi chất làm việc trong vùng nhiệt độ phù hợp; tầng thấp có áp suất bay hơi > khí quyển, thể tích riêng nhỏ, đạt t0 = −70 ÷ −100 °C.
""")

    g1, g2 = st.columns(2)
    with g1:
        st.markdown(f"#### 🔵 Đồ thị lgP-h tầng thấp – {fl_L}")
        st.plotly_chart(stage_figure(fl_L, L, ("1", "2", "2s", "3", "4"), f"Tầng thấp – {fl_L}",
                                     "#8e44ad", "#2471a3", "black"), width="stretch", key="lgph_L")
    with g2:
        st.markdown(f"#### 🔴 Đồ thị lgP-h tầng cao – {fl_H}")
        st.plotly_chart(stage_figure(fl_H, Hs, ("5", "6", "6s", "7", "8"), f"Tầng cao – {fl_H}",
                                     "#c0392b", "#e67e22", "#34495e"), width="stretch", key="lgph_H")

    st.subheader("📝 Chi tiết tính toán")

    def eq(col, title, lines):
        col.markdown(title)
        col.latex(r"\begin{aligned} " + r" \\ ".join(lines) + r" \end{aligned}")

    f2 = lambda x: f"{x:.2f}"
    c1, c2 = st.columns(2)
    c3 = c2
    eq(c1, "**1. Năng suất lạnh riêng tầng thấp (kJ/kg):**",
       [rf"q_0 &= h_1 - h_4 = {p1[H]} - {p4[H]} = \mathbf{{{f2(q0)}}}"])
    eq(c1, "**2. Lưu lượng tầng thấp (kg/s):**",
       [rf"G_T &= \frac{{Q_0}}{{q_0}} = \frac{{{Q0_in:g}}}{{{f2(q0)}}} = \mathbf{{{G_L:.4f}}}"])
    eq(c1, "**3. Công nén tầng thấp (kW):**",
       [rf"N_T &= G_T (h_2 - h_1) = {G_L:.4f}\cdot{f2(l_L)} = \mathbf{{{f2(N_L)}}}"])
    eq(c1, "**4. Nhiệt tải TB ngưng tụ – bay hơi (kW):**",
       [rf"Q_{{cas}} &= G_T (h_2 - h_3) = {G_L:.4f}\cdot{f2(p2[H] - p3[H])}", rf"&= \mathbf{{{f2(Q_cas)}}}"])
    eq(c1, "**5. Lưu lượng tầng cao (kg/s):**",
       [rf"G_C &= \frac{{Q_{{cas}}}}{{h_5 - h_8}} = \frac{{{f2(Q_cas)}}}{{{p5[H]} - {p8[H]}}}", rf"&= \mathbf{{{G_H:.4f}}}"])
    eq(c1, "**6. Công nén tầng cao (kW):**",
       [rf"N_C &= G_C (h_6 - h_5) = {G_H:.4f}\cdot{f2(l_H)} = \mathbf{{{f2(N_H)}}}"])
    eq(c2, "**7. Nhiệt thải dàn ngưng (kW):**",
       [rf"Q_k &= G_C (h_6 - h_7) = \mathbf{{{f2(Qk)}}}"])
    eq(c2, "**8. Hệ số lạnh:**",
       [rf"\varepsilon &= \frac{{Q_0}}{{N_T + N_C}} = \frac{{{Q0_in:g}}}{{{f2(N)}}} = \mathbf{{{f2(eps)}}}",
        rf"\varepsilon_T &= {f2(eps_L)};\quad \varepsilon_C = {f2(eps_H)}"])
    eq(c3, "**9. Độ chênh nhiệt độ ghép tầng:**",
       [rf"\Delta t &= t_{{k,T}} - t_{{0,C}} = {tk_L:.1f} - ({t0_H:.1f}) = \mathbf{{{dt_cas:.1f}\ K}}"])
    eq(c3, "**10. Hiệu suất chỉ thị và tỷ số nén:**",
       [rf"\eta_{{i,T}} &= {eta_L:.1f}\%;\quad \eta_{{i,C}} = {eta_H:.1f}\%",
        rf"\pi_T &= {f2(pi_L)};\quad \pi_C = {f2(pi_H)}"])
    bal = Q0_in + N
    eq(c3, "**11. Kiểm tra cân bằng năng lượng:**",
       [rf"Q_0 + N_T + N_C &= {f2(bal)}\ \text{{kW}}",
        rf"Q_k &= {f2(Qk)}\ \text{{kW}}\ " + (r"\checkmark" if abs(bal - Qk) < 0.02 else r"\times")])

    st.divider()
    st.subheader("📋 Bảng dữ liệu điểm nút")
    order = (p1, p2, p2s, p3, p4, L["hbh"], L["lbh"], p5, p6, p6s, p7, p8, Hs["hbh"], Hs["lbh"])
    df_pts = pd.DataFrame([{"Tầng": (fl_L if i < 7 else fl_H), "Điểm": q["Điểm"], "Vị trí": VI_TRI[q["Điểm"]],
                            **{k: val for k, val in q.items() if k != "Điểm"}} for i, q in enumerate(order)])
    st.dataframe(df_pts, width="stretch", hide_index=True)

    if live and history:
        st.subheader("📈 Diễn biến thông số theo thời gian")
        df = pd.DataFrame(history)
        conv = PRESSURE_UNITS[p_unit]
        tr = make_subplots(rows=2, cols=1, shared_xaxes=True, vertical_spacing=0.08,
                           subplot_titles=("Áp suất tuyệt đối (bar)", "Nhiệt độ (°C)"))
        for name in P_KEYS:
            if keys.get(name) in df:
                tr.add_trace(go.Scatter(x=df["Thời gian"], y=conv(df[keys[name]]), name=name), row=1, col=1)
        for name in ("T_hut_thap", "T_day_thap", "T_long_thap", "T_hut_cao", "T_day_cao", "T_long_cao"):
            if keys.get(name) in df:
                tr.add_trace(go.Scatter(x=df["Thời gian"], y=df[keys[name]], name=name), row=2, col=1)
        tr.update_layout(height=500, template="plotly_white", uirevision="trend")
        tr.update_yaxes(type="log", row=1, col=1)
        st.plotly_chart(tr, width="stretch", key="trend")
        st.download_button("💾 Tải dữ liệu đã ghi (CSV)", df.to_csv(index=False).encode("utf-8-sig"),
                           file_name=f"agvc_gheptang_{datetime.now():%Y%m%d_%H%M}.csv",
                           mime="text/csv", on_click="ignore")


dashboard()
