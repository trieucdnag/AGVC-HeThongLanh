# -*- coding: utf-8 -*-
"""
AGVC - Đồ thị lgP-h hệ thống lạnh MỘT CẤP NÉN (có quá nhiệt hơi hút và quá lạnh lỏng)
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
st.set_page_config(page_title="AGVC Một cấp nén lgP-h", layout="wide",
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
        "username": "", "password": "", "topic": "AGVC/HTL1C/data",
        "pressure_unit": "bar (tuyệt đối)", "refresh_s": 3,
        "keys": {"P_low": "P_low", "P_high": "P_high", "T1": "T1", "T2": "T2", "T3": "T3",
                 "m_dot": "m_dot", "T_air_evap": "T_air_evap", "T_air_cond": "T_air_cond"},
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
P_KEYS = ("P_low", "P_high")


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
                            client_id=f"agvc-motcap-{uuid.uuid4().hex[:8]}",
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






def compute_cycle(fluid, p0, pk, t1, t2, t3, eta):
    """
    Chu trình 1 cấp nén có quá nhiệt hơi hút và quá lạnh lỏng:
      4 → 1' bay hơi · 1' → 1 quá nhiệt · 1 → 2 nén · 2 → 2' làm mát hơi quá nhiệt
      2' → 3' ngưng tụ · 3' → 3 quá lạnh · 3 → 4 tiết lưu
    t2 = None → tính điểm 2 từ hiệu suất chỉ thị eta.
    """
    warns = []
    if not (0 < p0 < pk):
        raise ValueError("Áp suất ngưng tụ phải lớn hơn áp suất bay hơi (và cả hai > 0).")
    pc = PropsSI('Pcrit', fluid) / 1e5
    if pk >= pc:
        raise ValueError(f"P ngưng tụ {pk:.2f} bar vượt áp suất tới hạn của {fluid} ({pc:.1f} bar).")

    H = "h (kJ/kg)"
    p1p = get_point(fluid, p0, 'Q', 1, "1'")
    p2p = get_point(fluid, pk, 'Q', 1, "2'")
    p3p = get_point(fluid, pk, 'Q', 0, "3'")
    t0, tk = p1p["T (°C)"], p3p["T (°C)"]

    if t1 <= t0 + 0.05:
        warns.append(f"T1 = {t1:.1f} °C ≤ t0 = {t0:.1f} °C: không có quá nhiệt, lấy điểm 1 = hơi bão hòa khô 1' "
                     "(nguy cơ hút ẩm, ngập lỏng máy nén).")
        p1 = dict(p1p, **{"Điểm": "1"})
    else:
        p1 = get_point(fluid, p0, 'T', t1 + 273.15, "1")

    p2s = get_point(fluid, pk, 'S', p1["s (kJ/kg.K)"] * 1000, "2s")
    if t2 is None:
        p2 = get_point(fluid, pk, 'H', (p1[H] + (p2s[H] - p1[H]) / eta) * 1000, "2")
    elif t2 <= p2s["T (°C)"]:
        warns.append(f"T2 = {t2:.1f} °C thấp hơn nhiệt độ nén đoạn nhiệt ({p2s['T (°C)']:.1f} °C) – kiểm tra cảm biến "
                     "đầu đẩy. Tạm lấy điểm 2 = 2s.")
        p2 = dict(p2s, **{"Điểm": "2"})
    else:
        p2 = get_point(fluid, pk, 'T', t2 + 273.15, "2")

    if t3 >= tk - 0.05:
        warns.append(f"T3 = {t3:.1f} °C ≥ tk = {tk:.1f} °C: không có quá lạnh, lấy điểm 3 = lỏng bão hòa 3' "
                     "(kiểm tra lượng gas, giải nhiệt dàn ngưng).")
        p3 = dict(p3p, **{"Điểm": "3"})
    else:
        p3 = get_point(fluid, pk, 'T', t3 + 273.15, "3")

    p4 = get_point(fluid, p0, 'H', p3[H] * 1000, "4")
    p4p = get_point(fluid, p0, 'H', p3p[H] * 1000, "4'")
    return dict(p1=p1, p2=p2, p2s=p2s, p3=p3, p4=p4, p1p=p1p, p2p=p2p, p3p=p3p, p4p=p4p), warns


VI_TRI = {"1": "Hơi hút vào máy nén (quá nhiệt)", "2": "Hơi đầu đẩy máy nén", "2s": "Cuối nén đoạn nhiệt",
          "3": "Lỏng quá lạnh trước van tiết lưu", "4": "Sau van tiết lưu (vào dàn lạnh)",
          "1'": "Hơi bão hòa khô ở P0 (bắt đầu quá nhiệt)", "2'": "Hơi bão hòa khô ở Pk (bắt đầu ngưng tụ)",
          "3'": "Lỏng bão hòa ở Pk (bắt đầu quá lạnh)", "4'": "Sau tiết lưu nếu không quá lạnh (so sánh)"}

SCHEMATIC_SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 820 430" font-family="Arial, sans-serif" font-size="13">
<defs><marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#333"/></marker></defs>
<rect width="820" height="430" fill="#ffffff"/>
<g fill="none" stroke-width="2.4">
 <path d="M150,180 V60 H298" stroke="#c0392b" marker-end="url(#a)"/>
 <path d="M522,60 H700 V178" stroke="#8e44ad" marker-end="url(#a)"/>
 <path d="M700,242 V340 H612" stroke="#8e44ad" marker-end="url(#a)"/>
 <path d="M568,340 H522" stroke="#2471a3" marker-end="url(#a)"/>
 <path d="M298,340 H150 V282" stroke="#16a085" marker-end="url(#a)"/>
</g>
<!-- dàn ngưng -->
<rect x="298" y="32" width="224" height="56" rx="6" fill="#fdecea" stroke="#c0392b" stroke-width="2"/>
<path d="M312,64 h14 l7,-12 l14,24 l14,-24 l14,24 l14,-24 l14,24 l14,-24 l14,24 l14,-24 l14,24 l14,-24 l7,12 h16" fill="none" stroke="#c0392b"/>
<text x="410" y="24" text-anchor="middle" font-weight="bold">Dàn ngưng tụ (dàn nóng)</text>
<text x="410" y="108" text-anchor="middle" font-size="11" fill="#555">2→2' làm mát hơi · 2'→3' ngưng tụ · 3'→3 quá lạnh</text>
<!-- bình chứa cao áp -->
<rect x="680" y="178" width="40" height="64" rx="16" fill="#f5eef8" stroke="#8e44ad" stroke-width="2"/>
<text x="732" y="206" font-size="12" fill="#555">Bình chứa</text><text x="732" y="221" font-size="12" fill="#555">cao áp</text>
<!-- máy nén -->
<circle cx="150" cy="231" r="48" fill="#f4f6f7" stroke="#333" stroke-width="2.2"/>
<text x="150" y="228" text-anchor="middle" font-weight="bold">Máy nén</text>
<text x="150" y="246" text-anchor="middle" font-size="12">1 → 2</text>
<!-- van tiết lưu -->
<path d="M568,328 L612,352 L612,328 L568,352 z" fill="#fff" stroke="#333" stroke-width="2"/>
<text x="590" y="320" text-anchor="middle" font-size="12">Van tiết lưu</text>
<!-- dàn bay hơi -->
<rect x="298" y="312" width="224" height="56" rx="6" fill="#eaf2f8" stroke="#2471a3" stroke-width="2"/>
<path d="M312,340 h14 l7,-12 l14,24 l14,-24 l14,24 l14,-24 l14,24 l14,-24 l14,24 l14,-24 l14,24 l14,-24 l7,12 h16" fill="none" stroke="#2471a3"/>
<text x="410" y="390" text-anchor="middle" font-weight="bold">Dàn bay hơi (dàn lạnh)</text>
<text x="410" y="406" text-anchor="middle" font-size="11" fill="#555">4→1' bay hơi · 1'→1 quá nhiệt</text>
<!-- cảm biến -->
<g font-size="11" font-weight="bold">
 <circle cx="150" cy="120" r="11" fill="#fff" stroke="#c0392b" stroke-width="1.6"/><text x="150" y="124" text-anchor="middle" fill="#c0392b">P</text>
 <circle cx="178" cy="120" r="11" fill="#fff" stroke="#c0392b" stroke-width="1.6"/><text x="178" y="124" text-anchor="middle" fill="#c0392b">T</text>
 <circle cx="660" cy="340" r="11" fill="#fff" stroke="#8e44ad" stroke-width="1.6"/><text x="660" y="344" text-anchor="middle" fill="#8e44ad">T</text>
 <circle cx="230" cy="340" r="11" fill="#fff" stroke="#16a085" stroke-width="1.6"/><text x="230" y="344" text-anchor="middle" fill="#16a085">P</text>
 <circle cx="258" cy="340" r="11" fill="#fff" stroke="#16a085" stroke-width="1.6"/><text x="258" y="344" text-anchor="middle" fill="#16a085">T</text>
</g>
<g font-size="11" fill="#555">
 <text x="196" y="116">P_high, T2</text><text x="618" y="372">T3</text><text x="190" y="372">P_low, T1</text>
</g>
<g font-weight="bold" font-size="16" fill="#b03a2e">
 <text x="128" y="90">2</text><text x="560" y="52">3'</text><text x="712" y="300">3</text>
 <text x="540" y="332">4</text><text x="282" y="332">1'</text><text x="122" y="315">1</text>
</g>
<text x="20" y="424" font-size="11" fill="#555">Đỏ: hơi cao áp · Tím: lỏng cao áp · Xanh dương: hỗn hợp hạ áp · Xanh lục: hơi hút quá nhiệt · P, T: vị trí đặt cảm biến</text>
</svg>"""


# =====================================================================
# 4. GIAO DIỆN - XÁC THỰC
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
    sidebar_brand("Đồ thị lgP-h hệ thống lạnh một cấp nén")
    if CFG["password"]:
        st.header("🔑 Xác thực người dùng")
        user_pwd = st.text_input("Nhập mật khẩu để sử dụng", type="password")
        if user_pwd != CFG["password"]:
            (st.warning if user_pwd == "" else st.error)(
                "Vui lòng nhập mật khẩu ở thanh bên trái để bắt đầu." if user_pwd == "" else "Sai mật khẩu!")
            st.stop()

st.title("❄️ Đồ thị lgP-h: Hệ thống lạnh một cấp nén – quá nhiệt và quá lạnh")

# =====================================================================
# 5. THANH BÊN - NGUỒN DỮ LIỆU & THÔNG SỐ
# =====================================================================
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

    st.header("⚙️ Thông số chu trình")
    fluid = st.selectbox("Môi chất", ['R134a', 'R410A', 'R32', 'R22', 'R404A', 'R507A', 'R600a', 'R290', 'R717'],
                         index=0)
    cach_nhap = st.radio("Cách nhập", ["Áp suất & nhiệt độ đo", "Nhiệt độ bão hòa & SH/SC"],
                         help="Áp suất & nhiệt độ đo: như đọc đồng hồ, nhiệt kế trên mô hình.\n\n"
                              "Nhiệt độ bão hòa & SH/SC: cho bài tập tính toán – nhập t0, tk, độ quá nhiệt, "
                              "độ quá lạnh, hiệu suất chỉ thị.")
    if cach_nhap == "Áp suất & nhiệt độ đo":
        p_unit_tay = st.selectbox("Đơn vị áp suất nhập", list(PRESSURE_UNITS), index=0)
        conv_tay = PRESSURE_UNITS[p_unit_tay]
        p0_raw = st.number_input("Áp suất bay hơi P_low", value=2.0, step=0.1)
        t1_in = st.number_input("Nhiệt độ hơi hút T1 (°C)", value=-2.0)
        pk_raw = st.number_input("Áp suất ngưng tụ P_high", value=12.0, step=0.1)
        t2_in = st.number_input("Nhiệt độ đầu đẩy T2 (°C)", value=72.0)
        t3_in = st.number_input("Nhiệt độ lỏng sau ngưng tụ T3 (°C)", value=40.0)
        eta = 0.75
        try:
            manual = dict(P_low=conv_tay(p0_raw), P_high=conv_tay(pk_raw), T1=t1_in, T2=t2_in, T3=t3_in)
        except Exception:
            manual = None
    else:
        t0_in = st.number_input("Nhiệt độ bay hơi t0 (°C)", value=-10.0, step=1.0)
        tk_in = st.number_input("Nhiệt độ ngưng tụ tk (°C)", value=45.0, step=1.0)
        sh_in = st.number_input("Độ quá nhiệt hơi hút SH (K)", value=8.0, min_value=0.0, step=1.0)
        sc_in = st.number_input("Độ quá lạnh lỏng SC (K)", value=5.0, min_value=0.0, step=1.0)
        eta = st.slider("Hiệu suất chỉ thị ηi", 0.50, 1.00, 0.75, 0.01)
        try:
            manual = dict(P_low=PropsSI('P', 'T', t0_in + 273.15, 'Q', 1, fluid) / 1e5,
                          P_high=PropsSI('P', 'T', tk_in + 273.15, 'Q', 0, fluid) / 1e5,
                          T1=t0_in + sh_in, T2=None, T3=tk_in - sc_in)
        except Exception:
            manual = None
    st.markdown("---")
    m_dot_in = st.number_input("Lưu lượng môi chất m (kg/s)", value=0.05, format="%.3f", min_value=0.0001)
    st.header("🌬️ Thông số không khí")
    t_air_evap_in = st.number_input("Nhiệt độ khí vào dàn lạnh (°C)", value=25.0)
    t_air_cond_in = st.number_input("Nhiệt độ khí vào dàn nóng (°C)", value=35.0)


# =====================================================================
# 6. KHỐI TÍNH TOÁN & HIỂN THỊ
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


@st.fragment(run_every=refresh if live else None)
def dashboard():
    if manual is None:
        st.error(f"Giá trị nhập ngoài phạm vi của {fluid} (t từ {PropsSI('Tmin', fluid) - 273.15:.0f} đến "
                 f"{PropsSI('Tcrit', fluid) - 273.15:.0f} °C) hoặc áp suất âm.")
        return
    v = dict(manual, m_dot=m_dot_in, T_air_evap=t_air_evap_in, T_air_cond=t_air_cond_in)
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

    try:
        pts, warns = compute_cycle(fluid, v["P_low"], v["P_high"], v["T1"], v["T2"], v["T3"], eta)
    except Exception as e:
        st.error(f"Lỗi tính toán: {e}")
        return

    P = pts
    p1, p2, p2s, p3, p4 = P["p1"], P["p2"], P["p2s"], P["p3"], P["p4"]
    p1p, p2p, p3p, p4p = P["p1p"], P["p2p"], P["p3p"], P["p4p"]
    H = "h (kJ/kg)"
    m = v["m_dot"]
    t0, tk = p1p["T (°C)"], p3p["T (°C)"]
    SH, SC = p1["T (°C)"] - t0, tk - p3["T (°C)"]
    q0, qk, l = p1[H] - p4[H], p2[H] - p3[H], p2[H] - p1[H]
    q_sh, q_sc = p1[H] - p1p[H], p3p[H] - p3[H]
    Q0, Qk, N = m * q0, m * qk, m * l
    eps, phi = q0 / l, qk / l
    eta_i = (p2s[H] - p1[H]) / l * 100
    pi = p2["P (bar)"] / p1["P (bar)"]
    Vtt = m * p1["v (m3/kg)"] * 3600
    dt_evap, dt_cond = v["T_air_evap"] - t0, tk - v["T_air_cond"]

    # Gợi ý chẩn đoán theo SH, SC
    if 0 < SH < 3:
        warns.append(f"Độ quá nhiệt SH = {SH:.1f} K quá nhỏ – nguy cơ lỏng về máy nén (van tiết lưu mở lớn, dàn lạnh bẩn/thiếu gió).")
    elif SH > 15:
        warns.append(f"Độ quá nhiệt SH = {SH:.1f} K lớn – có thể thiếu gas, van tiết lưu nghẹt hoặc tải lạnh lớn.")
    if 0 < SC < 2:
        warns.append(f"Độ quá lạnh SC = {SC:.1f} K nhỏ – có thể thiếu gas hoặc dàn ngưng giải nhiệt kém.")
    elif SC > 12:
        warns.append(f"Độ quá lạnh SC = {SC:.1f} K lớn – có thể thừa gas (lỏng ngập dàn ngưng) hoặc tắc đường lỏng.")
    for w in warns:
        st.warning(w)

    st.subheader("📡 Dữ liệu từ cảm biến" if live else "📡 Thông số đầu vào (quy đổi)")
    items = [("P0 (tuyệt đối)", f"{p1['P (bar)']:.2f} bar"), ("Pk (tuyệt đối)", f"{p2['P (bar)']:.2f} bar"),
             ("T1 hơi hút", f"{p1['T (°C)']:.1f} °C"), ("T2 đầu đẩy", f"{p2['T (°C)']:.1f} °C"),
             ("T3 lỏng", f"{p3['T (°C)']:.1f} °C"), ("Lưu lượng m", f"{m:.3f} kg/s")]
    for col, (lab, val) in zip(st.columns(6), items):
        col.metric(lab, val)

    st.subheader("🚀 Chỉ số hiệu suất, phụ tải và chẩn đoán")
    res = [("t0 bay hơi", f"{t0:.1f} °C"), ("tk ngưng tụ", f"{tk:.1f} °C"),
           ("Quá nhiệt SH = t1 − t0", f"{SH:.1f} K"), ("Quá lạnh SC = tk − t3", f"{SC:.1f} K"),
           ("Hệ số lạnh ε", f"{eps:.2f}"), ("Hệ số bơm nhiệt φ", f"{phi:.2f}"),
           ("Năng suất lạnh Q0", f"{Q0:.2f} kW"), ("Nhiệt thải Qk", f"{Qk:.2f} kW"),
           ("Công nén N", f"{N:.2f} kW"), ("Tỷ số nén π", f"{pi:.2f}"),
           ("Hiệu suất chỉ thị ηi", f"{eta_i:.1f} %"), ("Thể tích hút thực Vtt", f"{Vtt:.2f} m³/h"),
           ("Δt dàn lạnh (t_kk − t0)", f"{dt_evap:.1f} K"), ("Δt dàn nóng (tk − t_kk)", f"{dt_cond:.1f} K"),
           ("Độ khô sau tiết lưu x4", f"{p4['x']}"), ("Lợi ích quá lạnh Δq0", f"{q_sc:.2f} kJ/kg")]
    for i in range(0, len(res), 4):
        for col, (lab, val) in zip(st.columns(4), res[i:i + 4]):
            col.metric(lab, val)

    with st.expander("🧭 Sơ đồ nguyên lý hệ thống lạnh một cấp nén", expanded=True):
        cs, ct = st.columns([1.6, 1])
        cs.image(SCHEMATIC_SVG, width="stretch")
        ct.markdown("""
**Nguyên lý làm việc**
- **1 → 2:** máy nén hút hơi quá nhiệt ở P0, nén lên Pk.
- **2 → 2':** trong dàn ngưng, hơi quá nhiệt được làm mát đến hơi bão hòa khô.
- **2' → 3':** ngưng tụ đẳng nhiệt ở tk.
- **3' → 3:** **quá lạnh lỏng** (cuối dàn ngưng, đường lỏng): tăng năng suất lạnh riêng thêm Δq0 = h3' − h3, giảm hơi tạo thành sau tiết lưu.
- **3 → 4:** tiết lưu đẳng entanpi qua van tiết lưu.
- **4 → 1':** bay hơi đẳng nhiệt ở t0, thu nhiệt của không khí buồng lạnh.
- **1' → 1:** **quá nhiệt hơi hút** (cuối dàn lạnh, đường hút): bảo đảm máy nén không hút lỏng; van tiết lưu nhiệt duy trì SH ≈ 5 ÷ 8 K.

**Cảm biến:** P_low, T1 ở đầu hút; P_high, T2 ở đầu đẩy; T3 ở đường lỏng trước van tiết lưu.
""")

    col_graph, col_formula = st.columns([2.6, 1.4])
    with col_graph:
        fig = go.Figure()
        hl, hv, ps_curve = get_smooth_saturation_curve(fluid)
        h_min, h_max = min(hl) - 30, max(p2[H], p2p[H]) + 70
        fig.add_trace(go.Scatter(x=[h_min] + hl + [h_min], y=[min(ps_curve)] + ps_curve + [max(ps_curve)],
                                 fill='toself', fillcolor='rgba(0, 50, 200, 0.06)', line_color='rgba(0,0,0,0)',
                                 name='Vùng lỏng', hoverinfo='skip'))
        fig.add_trace(go.Scatter(x=hl + hv[::-1], y=ps_curve + ps_curve[::-1], fill='toself',
                                 fillcolor='rgba(0, 200, 255, 0.07)', line_color='rgba(0,0,0,0)',
                                 name='Vùng hơi bão hòa ẩm', hoverinfo='skip'))
        fig.add_trace(go.Scatter(x=hv + [h_max, h_max], y=ps_curve + [max(ps_curve), min(ps_curve)], fill='toself',
                                 fillcolor='rgba(255, 100, 0, 0.04)', line_color='rgba(0,0,0,0)',
                                 name='Vùng hơi quá nhiệt', hoverinfo='skip'))
        fig.add_trace(go.Scatter(x=hl, y=ps_curve, name='x = 0', line=dict(color='blue', width=1.5)))
        fig.add_trace(go.Scatter(x=hv, y=ps_curve, name='x = 1', line=dict(color='red', width=1.5)))

        def seg(pts_, name, color, dash=None, width=3, show=True):
            fig.add_trace(go.Scatter(x=[q[H] for q in pts_], y=[q["P (bar)"] for q in pts_], mode='lines',
                                     name=name, showlegend=show, hoverinfo='skip',
                                     line=dict(color=color, width=width, dash=dash)))

        seg([p1, p2], "Nén 1–2", "black")
        seg([p2, p2p], "Làm mát hơi quá nhiệt 2–2'", "#e74c3c", width=4)
        seg([p2p, p3p], "Ngưng tụ 2'–3'", "#c0392b", width=4)
        seg([p3, p4], "Tiết lưu 3–4", "black")
        seg([p4, p1p], "Bay hơi 4–1'", "#2471a3", width=4)
        seg([p1, p2s], "Nén đoạn nhiệt 1–2s", "gold", dash="dash", width=2)
        seg([p3p, p4p], "Tiết lưu khi không quá lạnh 3'–4'", "#95a5a6", dash="dot", width=2)

        seg([p3p, p3], "Quá lạnh 3'–3", "#8e44ad", width=9)
        seg([p1p, p1], "Quá nhiệt 1'–1", "#16a085", width=9)
        refs = (p1p, p2p, p3p, p4p)
        fig.add_trace(go.Scatter(x=[q[H] for q in refs], y=[q["P (bar)"] for q in refs], mode='markers+text',
                                 text=[q["Điểm"] for q in refs], textposition=["bottom left", "top center",
                                                                               "top right", "bottom right"],
                                 marker=dict(color='orange', size=8), name="Điểm bão hòa (')"))
        pos = {"1": "bottom right", "2": "top right", "2s": "top left", "3": "top left", "4": "bottom left"}
        for pt in (p1, p2, p2s, p3, p4):
            fig.add_trace(go.Scatter(x=[pt[H]], y=[pt["P (bar)"]], mode='markers+text',
                                     text=[f"<b>{pt['Điểm']}</b>"], textposition=pos[pt['Điểm']],
                                     hovertext=f"Điểm {pt['Điểm']} – {VI_TRI[pt['Điểm']]}<br>"
                                               f"{pt['T (°C)']} °C, {pt['P (bar)']} bar, h = {pt[H]} kJ/kg",
                                     hoverinfo="text", marker=dict(color='darkred', size=11,
                                                                   line=dict(width=1, color='white')),
                                     showlegend=False))
        ticks = [t for t in (0.1, 0.2, 0.3, 0.5, 0.7, 1, 1.5, 2, 3, 5, 7, 10, 15, 20, 30, 50, 70, 100)
                 if t <= max(ps_curve) * 1.3]
        fig.update_yaxes(type="log", title="Áp suất P (bar)", gridcolor='lightgray', tickvals=ticks,
                         range=[np.log10(p1["P (bar)"] * 0.4), np.log10(max(ps_curve) * 1.3)])
        fig.update_xaxes(title="Entanpi h (kJ/kg)", gridcolor='lightgray', range=[h_min, h_max])
        fig.update_layout(height=740, template="plotly_white", margin=dict(l=10, r=10, t=110, b=10),
                          legend=dict(orientation="h", y=1.02, x=0, yanchor="bottom", font=dict(size=11)),
                          uirevision=fluid)
        add_callouts(fig, [
            (p1, "1 – Hơi hút vào máy nén", "#16a085", 0.02, -0.17, [f"Quá nhiệt SH = {SH:.1f} K"]),
            (p2, "2 – Hơi đầu đẩy", "black", -0.12, 0.15),
            (p3, "3 – Lỏng trước van TL", "#8e44ad", 0.12, 0.17, [f"Quá lạnh SC = {SC:.1f} K", f"Δq0 = {q_sc:.1f} kJ/kg"]),
            (p4, "4 – Sau van tiết lưu", "#2471a3", 0.06, -0.17, [f"Độ khô x4 = {p4['x']}"]),
        ])
        st.plotly_chart(fig, width="stretch", key="lgph")

    with col_formula:
        st.subheader("📝 Chi tiết tính toán")

        def eq(title, lines):
            st.markdown(title)
            st.latex(r"\begin{aligned} " + r" \\ ".join(lines) + r" \end{aligned}")

        f2 = lambda x: f"{x:.2f}"
        eq("**1. Độ quá nhiệt và quá lạnh (K):**",
           [rf"SH &= t_1 - t_0 = {p1['T (°C)']} - ({t0}) = \mathbf{{{SH:.1f}}}",
            rf"SC &= t_k - t_3 = {tk} - {p3['T (°C)']} = \mathbf{{{SC:.1f}}}"])
        eq("**2. Nhiệt quá nhiệt và lợi ích quá lạnh (kJ/kg):**",
           [rf"q_{{qn}} &= h_1 - h_{{1'}} = {f2(q_sh)}", rf"\Delta q_0 &= h_{{3'}} - h_3 = \mathbf{{{f2(q_sc)}}}"])
        eq("**3. Năng suất lạnh riêng (kJ/kg):**",
           [rf"q_0 &= h_1 - h_4 = {p1[H]} - {p4[H]} = \mathbf{{{f2(q0)}}}"])
        eq("**4. Công nén riêng (kJ/kg):**",
           [rf"l &= h_2 - h_1 = {p2[H]} - {p1[H]} = \mathbf{{{f2(l)}}}"])
        eq("**5. Nhiệt thải riêng dàn ngưng (kJ/kg):**",
           [rf"q_k &= h_2 - h_3 = {p2[H]} - {p3[H]} = \mathbf{{{f2(qk)}}}"])
        eq("**6. Năng suất, công nén, nhiệt thải (kW):**",
           [rf"Q_0 &= m\,q_0 = {m:g}\cdot{f2(q0)} = \mathbf{{{f2(Q0)}}}",
            rf"N &= m\,l = \mathbf{{{f2(N)}}};\quad Q_k = m\,q_k = \mathbf{{{f2(Qk)}}}"])
        eq("**7. Hệ số lạnh và hệ số bơm nhiệt:**",
           [rf"\varepsilon &= \frac{{q_0}}{{l}} = \frac{{{f2(q0)}}}{{{f2(l)}}} = \mathbf{{{f2(eps)}}}",
            rf"\varphi &= \frac{{q_k}}{{l}} = \mathbf{{{f2(phi)}}}"])
        eq("**8. Hiệu suất chỉ thị và tỷ số nén:**",
           [rf"\eta_i &= \frac{{h_{{2s}} - h_1}}{{h_2 - h_1}} = \mathbf{{{eta_i:.1f}\%}}",
            rf"\pi &= \frac{{P_k}}{{P_0}} = \mathbf{{{f2(pi)}}}"])
        eq("**9. Kiểm tra cân bằng năng lượng:**",
           [rf"Q_0 + N &= {f2(Q0 + N)}\ \text{{kW}}",
            rf"Q_k &= {f2(Qk)}\ \text{{kW}}\ " + (r"\checkmark" if abs(Q0 + N - Qk) < 0.02 else r"\times")])

    st.divider()
    st.subheader("📋 Bảng thông số chi tiết các điểm nút")
    order = (p1, p2, p2s, p2p, p3p, p3, p4, p1p, p4p)
    df_pts = pd.DataFrame([{"Điểm": q["Điểm"], "Vị trí": VI_TRI[q["Điểm"]],
                            **{k: val for k, val in q.items() if k != "Điểm"}} for q in order])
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
        for name in ("T1", "T2", "T3", "T_air_evap", "T_air_cond"):
            if keys.get(name) in df:
                tr.add_trace(go.Scatter(x=df["Thời gian"], y=df[keys[name]], name=name), row=2, col=1)
        tr.update_layout(height=500, template="plotly_white", uirevision="trend")
        st.plotly_chart(tr, width="stretch", key="trend")
        st.download_button("💾 Tải dữ liệu đã ghi (CSV)", df.to_csv(index=False).encode("utf-8-sig"),
                           file_name=f"agvc_motcap_{datetime.now():%Y%m%d_%H%M}.csv",
                           mime="text/csv", on_click="ignore")


dashboard()
