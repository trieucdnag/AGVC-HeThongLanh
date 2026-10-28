# -*- coding: utf-8 -*-
"""
AGVC - Đồ thị lgP-h hệ thống lạnh kho đông + kho mát (một máy nén, hai nhiệt độ bay hơi)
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
st.set_page_config(page_title="AGVC Kho lạnh lgP-h", layout="wide",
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
        "username": "", "password": "", "topic": "AGVC/HTL/data",
        "pressure_unit": "bar (tuyệt đối)", "refresh_s": 3,
        "keys": {"P_bayhoi": "P_bayhoi", "P_duong": "P_duong", "P_ngungtu": "P_ngungtu",
                 "T_hut": "T_hut", "T_nen": "T_nen", "T_ngungtu": "T_ngungtu"},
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
P_KEYS = ("P_bayhoi", "P_duong", "P_ngungtu")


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
                            client_id=f"agvc-kholanh-{uuid.uuid4().hex[:8]}",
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


def compute_cycle(fluid, p_dong, p_mat, p_nen, t_hut, t_nen, t_ngungtu, sh_dong, sh_mat, Q0d, Q0m):
    """
    Hệ thống lạnh 1 máy nén - 2 nhiệt độ bay hơi (kho đông + kho mát):
      3 → TL kho mát → 4 → dàn kho mát → 4'' → van điều chỉnh áp suất bay hơi (EPR) → 6
      3 → TL kho đông → 5 → dàn kho đông → 7 → van một chiều
      6 + 7 → hòa trộn → 8 → đường hút (nhận nhiệt) → 1 → máy nén → 2 → dàn ngưng → 3
    """
    warns = []
    if not (0 < p_dong < p_mat < p_nen):
        raise ValueError("Áp suất phải thỏa: P bay hơi kho đông < P bay hơi kho mát < P ngưng tụ, và > 0.")
    if p_nen * 1e5 >= PropsSI('Pcrit', fluid):
        raise ValueError(f"P ngưng tụ vượt áp suất tới hạn của {fluid} ({PropsSI('Pcrit', fluid)/1e5:.1f} bar).")
    if Q0d <= 0 or Q0m < 0:
        raise ValueError("Phụ tải lạnh kho đông phải > 0, kho mát ≥ 0.")

    p1p = get_point(fluid, p_dong, 'Q', 1, "1'")
    p2p = get_point(fluid, p_nen, 'Q', 1, "2'")
    p3p = get_point(fluid, p_nen, 'Q', 0, "3'")
    p4p = get_point(fluid, p_mat, 'Q', 1, "4'")

    # 3: lỏng sau dàn ngưng
    if t_ngungtu >= p3p["T (°C)"] - 0.05:
        warns.append(f"T lỏng = {t_ngungtu:.1f} °C ≥ tk = {p3p['T (°C)']:.1f} °C: không có quá lạnh. "
                     "Tạm lấy điểm 3 = lỏng bão hòa 3' (kiểm tra lượng gas / giải nhiệt dàn ngưng).")
        p3 = dict(p3p, **{"Điểm": "3"})
    else:
        p3 = get_point(fluid, p_nen, 'T', t_ngungtu + 273.15, "3")
    h3 = p3["h (kJ/kg)"] * 1000

    # 4, 5: sau hai van tiết lưu (h = const)
    p4 = get_point(fluid, p_mat, 'H', h3, "4")
    p5 = get_point(fluid, p_dong, 'H', h3, "5")

    # 4'': ra dàn kho mát; 6: sau van EPR (tiết lưu h = const xuống P đông)
    p4pp = get_point(fluid, p_mat, 'T', p4p["T (°C)"] + sh_mat + 273.15, "4''") if sh_mat > 0 \
        else dict(p4p, **{"Điểm": "4''"})
    p6 = get_point(fluid, p_dong, 'H', p4pp["h (kJ/kg)"] * 1000, "6")

    # 7: ra dàn kho đông
    p7 = get_point(fluid, p_dong, 'T', p1p["T (°C)"] + sh_dong + 273.15, "7") if sh_dong > 0 \
        else dict(p1p, **{"Điểm": "7"})

    # Lưu lượng môi chất qua từng dàn và điểm hòa trộn 8
    H = "h (kJ/kg)"
    q0d = p7[H] - p5[H]
    q0m = p4pp[H] - p4[H]
    md = Q0d / q0d
    mm = Q0m / q0m if Q0m > 0 else 0.0
    m = md + mm
    h8 = (md * p7[H] + mm * p6[H]) / m
    p8 = get_point(fluid, p_dong, 'H', h8 * 1000, "8")

    # 1: hơi hút vào máy nén (cảm biến)
    if t_hut <= p1p["T (°C)"] + 0.05:
        warns.append(f"T hút = {t_hut:.1f} °C ≤ t0 đông = {p1p['T (°C)']:.1f} °C: không có quá nhiệt, "
                     "lấy điểm 1 là hơi bão hòa khô (nguy cơ ngập lỏng máy nén).")
        p1 = get_point(fluid, p_dong, 'Q', 1, "1")
    else:
        p1 = get_point(fluid, p_dong, 'T', t_hut + 273.15, "1")
    if p1[H] < p8[H] - 0.5:
        warns.append(f"T hút đo được ({p1['T (°C)']:.1f} °C) thấp hơn nhiệt độ sau hòa trộn tính toán "
                     f"t8 = {p8['T (°C)']:.1f} °C: độ quá nhiệt dàn lạnh thực tế nhỏ hơn giá trị cài đặt "
                     "hoặc tỉ lệ phụ tải khác thiết kế – kiểm tra van tiết lưu / cảm biến.")

    # 2s, 2: nén đoạn nhiệt và nén thực
    p2s = get_point(fluid, p_nen, 'S', p1["s (kJ/kg.K)"] * 1000, "2s")
    if t_nen <= p2s["T (°C)"]:
        warns.append(f"T đẩy = {t_nen:.1f} °C thấp hơn nhiệt độ nén đoạn nhiệt ({p2s['T (°C)']:.1f} °C) – "
                     "kiểm tra cảm biến đầu đẩy. Tạm lấy điểm 2 = 2s.")
        p2 = dict(p2s, **{"Điểm": "2"})
    else:
        p2 = get_point(fluid, p_nen, 'T', t_nen + 273.15, "2")

    pts = dict(p1=p1, p2=p2, p2s=p2s, p3=p3, p4=p4, p4p=p4p, p4pp=p4pp, p5=p5, p6=p6, p7=p7, p8=p8,
               p1p=p1p, p2p=p2p, p3p=p3p)
    flows = dict(q0d=q0d, q0m=q0m, md=md, mm=mm, m=m)
    return pts, flows, warns


VI_TRI = {"1": "Hút vào máy nén", "2": "Đầu đẩy máy nén", "2s": "Nén đoạn nhiệt (lý thuyết)",
          "3": "Lỏng ra dàn ngưng", "4": "Sau van tiết lưu kho mát", "4'": "Hơi bão hòa P mát",
          "4''": "Ra dàn kho mát", "6": "Sau van điều chỉnh áp suất bay hơi (EPR)",
          "5": "Sau van tiết lưu kho đông", "1'": "Hơi bão hòa P đông", "7": "Ra dàn kho đông",
          "8": "Sau hòa trộn 6 + 7", "2'": "Hơi bão hòa P ngưng", "3'": "Lỏng bão hòa P ngưng"}


SCHEMATIC_SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 760 370" font-family="Arial, sans-serif" font-size="13">
<defs><marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#333"/></marker></defs>
<rect width="760" height="370" fill="#ffffff"/>
<!-- cao áp: đỏ ; thấp áp: xanh -->
<g fill="none" stroke-width="2.2">
 <path d="M120,195 V55 H290" stroke="#c0392b" marker-end="url(#a)"/>
 <path d="M510,55 H700 V315 H672" stroke="#c0392b" marker-end="url(#a)"/>
 <path d="M700,150 H672" stroke="#c0392b" marker-end="url(#a)"/>
 <path d="M628,150 H582" stroke="#2471a3" marker-end="url(#a)"/>
 <path d="M628,315 H582" stroke="#2471a3" marker-end="url(#a)"/>
 <path d="M418,150 H378" stroke="#2471a3"/>
 <path d="M342,150 H260 V228" stroke="#2471a3" marker-end="url(#a)"/>
 <path d="M418,315 H378" stroke="#2471a3"/>
 <path d="M342,315 H260 V232" stroke="#2471a3" marker-end="url(#a)"/>
 <path d="M258,230 H157" stroke="#2471a3" marker-end="url(#a)"/>
</g>
<!-- dàn ngưng -->
<rect x="290" y="30" width="220" height="50" rx="6" fill="#fdecea" stroke="#c0392b" stroke-width="2"/>
<path d="M305,55 h20 l8,-12 l16,24 l16,-24 l16,24 l16,-24 l16,24 l16,-24 l16,24 l16,-24 l8,12 h22" fill="none" stroke="#c0392b"/>
<text x="400" y="22" text-anchor="middle" font-weight="bold">Dàn ngưng tụ</text>
<!-- máy nén -->
<circle cx="120" cy="230" r="36" fill="#f4f6f7" stroke="#333" stroke-width="2"/>
<text x="120" y="226" text-anchor="middle" font-weight="bold">Máy</text><text x="120" y="242" text-anchor="middle" font-weight="bold">nén</text>
<!-- van tiết lưu -->
<g fill="#fff" stroke="#333" stroke-width="2">
 <path d="M628,140 L672,160 L672,140 L628,160 z"/><path d="M628,305 L672,325 L672,305 L628,325 z"/>
</g>
<text x="650" y="132" text-anchor="middle" font-size="12">TL kho mát</text>
<text x="650" y="345" text-anchor="middle" font-size="12">TL kho đông</text>
<!-- dàn lạnh -->
<rect x="418" y="125" width="164" height="50" rx="6" fill="#e8f6f3" stroke="#148f77" stroke-width="2"/>
<text x="500" y="146" text-anchor="middle" font-weight="bold">Dàn lạnh KHO MÁT</text><text x="500" y="164" text-anchor="middle" font-size="12">P mát (P_duong)</text>
<rect x="418" y="290" width="164" height="50" rx="6" fill="#eaf2f8" stroke="#2471a3" stroke-width="2"/>
<text x="500" y="311" text-anchor="middle" font-weight="bold">Dàn lạnh KHO ĐÔNG</text><text x="500" y="329" text-anchor="middle" font-size="12">P đông (P_bayhoi)</text>
<!-- EPR và van 1 chiều -->
<g stroke="#7d3c98" stroke-width="2" fill="#fff"><path d="M342,140 L378,160 L378,140 L342,160 z"/><rect x="354" y="122" width="12" height="16"/></g>
<text x="360" y="112" text-anchor="middle" font-size="12" fill="#7d3c98">Van EPR (KVP)</text>
<g stroke="#333" stroke-width="2" fill="#fff"><path d="M342,305 L342,325 L378,315 z"/><path d="M378,303 V327"/></g>
<text x="360" y="345" text-anchor="middle" font-size="12">Van 1 chiều</text>
<circle cx="260" cy="230" r="4" fill="#2471a3"/>
<!-- số điểm -->
<g font-weight="bold" fill="#b03a2e" font-size="15">
 <text x="128" y="120">2</text><text x="600" y="47">3</text>
 <text x="600" y="143">4</text><text x="600" y="308">5</text>
 <text x="392" y="143">4''</text><text x="300" y="143">6</text>
 <text x="392" y="308">7</text><text x="268" y="222">8</text><text x="168" y="222">1</text>
</g>
<text x="20" y="360" font-size="11" fill="#555">— cao áp   — thấp áp   ·   6 + 7 hòa trộn → 8 → đường hút → 1</text>
<rect x="18" y="352" width="0" height="0"/>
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
    sidebar_brand("Đồ thị lgP-h hệ thống lạnh kho đông – kho mát")
    if CFG["password"]:
        user_pwd = st.text_input("🔑 Mật khẩu", type="password")
        if user_pwd != CFG["password"]:
            (st.warning if user_pwd == "" else st.error)(
                "Vui lòng nhập mật khẩu ở thanh bên trái." if user_pwd == "" else "Sai mật khẩu!")
            st.stop()

st.title("❄️ Đồ thị lgP-h: Kho đông – Kho mát | Phân tích nhiệt động và công thức tính toán")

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

    st.header("⚙️ Thông số hệ thống")
    fluid = st.selectbox("Môi chất", ['R404A', 'R507A', 'R134a', 'R22', 'R290', 'R717'],
                         index=0)
    p_dong_in = st.number_input("P bay hơi kho đông (bar tuyệt đối)", value=2.0, step=0.1)
    p_mat_in = st.number_input("P bay hơi kho mát / P đường (bar tuyệt đối)", value=5.0, step=0.1)
    p_nen_in = st.number_input("P ngưng tụ (bar tuyệt đối)", value=17.5, step=0.1)
    t_hut_in = st.number_input("T hút máy nén (°C)", value=-5.0)
    t_nen_in = st.number_input("T đẩy máy nén (°C)", value=75.0)
    t_ngungtu_in = st.number_input("T lỏng sau ngưng tụ (°C)", value=30.0)
    st.header("🎛️ Thông số dàn lạnh & phụ tải")
    sh_dong = st.slider("Quá nhiệt ra dàn kho đông, điểm 7 (K)", 0.0, 15.0, 5.0, 0.5)
    sh_mat = st.slider("Quá nhiệt ra dàn kho mát, điểm 4'' (K)", 0.0, 15.0, 5.0, 0.5)
    Q0d_in = st.number_input("Năng suất lạnh kho đông Q0đ (kW)", value=2.0, min_value=0.01, step=0.1)
    Q0m_in = st.number_input("Năng suất lạnh kho mát Q0m (kW)", value=1.5, min_value=0.0, step=0.1)
    st.caption("Phụ tải dùng để tính lưu lượng môi chất qua từng dàn và điểm hòa trộn 8.")

manual = dict(P_bayhoi=p_dong_in, P_duong=p_mat_in, P_ngungtu=p_nen_in,
              T_hut=t_hut_in, T_nen=t_nen_in, T_ngungtu=t_ngungtu_in)


# =====================================================================
# 6. KHỐI TÍNH TOÁN & HIỂN THỊ (tự làm mới khi chạy MQTT)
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
    v = dict(manual)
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
            st.info(f"⏳ Chưa nhận dữ liệu trên topic `{topic}` – đang dùng thông số nhập tay. "
                    f"({get_feed().status})")
        else:
            age = (datetime.now() - last_time).total_seconds()
            badge = "🟢" if age < 10 else ("🟠" if age < 60 else "🔴")
            st.caption(f"{badge} MQTT {get_feed().status} · dữ liệu lúc {last_time:%H:%M:%S} "
                       f"({age:.0f} s trước) · từ cảm biến: {', '.join(used) or 'không khớp khóa nào'}")

    p_dong, p_mat, p_nen = v["P_bayhoi"], v["P_duong"], v["P_ngungtu"]

    st.subheader("📡 Dữ liệu từ cảm biến" if live else "📡 Thông số đầu vào")
    c = st.columns(6)
    c[0].metric("P Nén", f"{p_nen:.2f} bar")
    c[1].metric("P Mát", f"{p_mat:.2f} bar")
    c[2].metric("P Đông", f"{p_dong:.2f} bar")
    c[3].metric("T Hút Nén", f"{v['T_hut']:.1f} °C")
    c[4].metric("T Đẩy Nén", f"{v['T_nen']:.1f} °C")
    c[5].metric("T Ngưng Tụ", f"{v['T_ngungtu']:.1f} °C")

    try:
        pts, fl, warns = compute_cycle(fluid, p_dong, p_mat, p_nen, v["T_hut"], v["T_nen"], v["T_ngungtu"],
                                       sh_dong, sh_mat, Q0d_in, Q0m_in)
    except Exception as e:
        st.error(f"Lỗi tính toán: {e}")
        return
    for w in warns:
        st.warning(w)

    P = pts
    p1, p2, p2s, p3, p4, p4p, p4pp = P["p1"], P["p2"], P["p2s"], P["p3"], P["p4"], P["p4p"], P["p4pp"]
    p5, p6, p7, p8, p1p, p2p, p3p = P["p5"], P["p6"], P["p7"], P["p8"], P["p1p"], P["p2p"], P["p3p"]
    H = "h (kJ/kg)"

    q0d, q0m, md, mm, m = fl["q0d"], fl["q0m"], fl["md"], fl["mm"], fl["m"]
    q_hut = p1[H] - p8[H]
    q_k = p2[H] - p3[H]
    l_thuc = p2[H] - p1[H]
    l_lythuyet = p2s[H] - p1[H]
    N = m * l_thuc
    Qk = m * q_k
    Q0 = Q0d_in + Q0m_in
    cop = Q0 / N if N else 0
    eta_i = l_lythuyet / l_thuc * 100 if l_thuc else 0
    pi = p_nen / p_dong
    Vh = m * p1["v (m3/kg)"] * 3600

    st.subheader("🚀 Kết quả tính toán")
    c = st.columns(5)
    c[0].metric("t0 kho đông", f"{p1p['T (°C)']:.1f} °C")
    c[1].metric("t0 kho mát", f"{p4p['T (°C)']:.1f} °C")
    c[2].metric("tk ngưng tụ", f"{p2p['T (°C)']:.1f} °C")
    c[3].metric("Quá lạnh lỏng (SC)", f"{p3p['T (°C)'] - p3['T (°C)']:.1f} K")
    c[4].metric("Tỷ số nén π", f"{pi:.2f}")
    c = st.columns(5)
    c[0].metric("Tổng Q0 (đông + mát)", f"{Q0:.2f} kW")
    c[1].metric("Công nén N", f"{N:.2f} kW")
    c[2].metric("Nhiệt thải Qk", f"{Qk:.2f} kW")
    c[3].metric("Hệ số lạnh ε (COP)", f"{cop:.2f}")
    c[4].metric("Thể tích hút thực Vtt", f"{Vh:.2f} m³/h")

    with st.expander("🧭 Sơ đồ nguyên lý hệ thống 1 máy nén – 2 nhiệt độ bay hơi", expanded=True):
        cs, ct = st.columns([1.6, 1])
        cs.image(SCHEMATIC_SVG, width="stretch")
        ct.markdown("""
**Nguyên lý làm việc**
- **1 → 2:** máy nén hút hơi ở P đông, nén lên P ngưng tụ.
- **2 → 3:** dàn ngưng: làm mát hơi quá nhiệt, ngưng tụ, quá lạnh lỏng.
- **3 → 4:** van tiết lưu kho mát, xuống P mát; **4 → 4'':** bay hơi trong dàn kho mát.
- **4'' → 6:** **van điều chỉnh áp suất bay hơi (EPR/KVP)** giữ P mát cao hơn P đông, tiết lưu đẳng entanpi xuống P đông.
- **3 → 5:** van tiết lưu kho đông; **5 → 7:** bay hơi trong dàn kho đông, qua **van một chiều** (chặn hơi từ kho mát chảy ngược vào dàn đông khi dừng).
- **6 + 7 → 8:** hòa trộn trên đường hút; **8 → 1:** hơi nhận nhiệt trên đường hút trước khi vào máy nén.
""")

    col_graph, col_formula = st.columns([2.6, 1.4])
    with col_graph:
        fig = go.Figure()
        hl, hv, ps_curve = get_smooth_saturation_curve(fluid)
        fig.add_trace(go.Scatter(x=hl, y=ps_curve, name='x = 0', line=dict(color='blue', width=1)))
        fig.add_trace(go.Scatter(x=hv, y=ps_curve, name='x = 1', line=dict(color='red', width=1)))

        def seg(pts_, name, color, dash=None, width=3, show=True):
            fig.add_trace(go.Scatter(x=[q[H] for q in pts_], y=[q["P (bar)"] for q in pts_], mode='lines',
                                     name=name, showlegend=show, hoverinfo='skip',
                                     line=dict(color=color, width=width, dash=dash)))

        seg([p1, p2], "Nén 1–2", "black")
        seg([p2, p3], "Ngưng tụ 2–3", "#c0392b")
        seg([p3, p5], "Tiết lưu 3–4, 3–5", "black")
        seg([p4, p4pp], "Bay hơi kho mát 4–4''", "#148f77", width=4)
        seg([p4pp, p6], "Van EPR 4''–6 (h = const)", "#7d3c98", dash="dash")
        seg([p5, p7], "Bay hơi kho đông 5–7", "#2471a3", width=4)
        seg([p7, p8], "Hòa trộn 7, 6 → 8", "#e67e22", width=4)
        seg([p6, p8], "", "#e67e22", width=4, show=False)
        seg([p8, p1], "Quá nhiệt đường hút 8–1", "#7f8c8d", dash="dot")
        seg([p1, p2s], "Nén đoạn nhiệt 1–2s", "gold", dash="dash", width=2)

        fig.add_trace(go.Scatter(x=[q[H] for q in (p1p, p2p, p3p, p4p)],
                                 y=[q["P (bar)"] for q in (p1p, p2p, p3p, p4p)], mode='markers+text',
                                 text=["1'", "2'", "3'", "4'"], textposition="bottom center",
                                 marker=dict(color='orange', size=7), name="Điểm bão hòa (')"))
        pos = {"1": "top right", "2": "top center", "2s": "top left", "3": "top center", "4": "middle left",
               "4''": "top center", "5": "middle left", "6": "bottom center", "7": "bottom center",
               "8": "top center"}
        for pt in (p1, p2, p2s, p3, p4, p4pp, p5, p6, p7, p8):
            fig.add_trace(go.Scatter(x=[pt[H]], y=[pt["P (bar)"]], mode='markers+text',
                                     text=[f"<b>{pt['Điểm']}</b>"], textposition=pos[pt['Điểm']],
                                     hovertext=f"Điểm {pt['Điểm']} – {VI_TRI[pt['Điểm']]}<br>"
                                               f"{pt['T (°C)']} °C, {pt['P (bar)']} bar, h = {pt[H]} kJ/kg",
                                     hoverinfo="text", marker=dict(color='black', size=9), showlegend=False))
        ticks = [t for t in (0.5, 0.7, 1, 1.5, 2, 3, 4, 5, 7, 10, 15, 20, 30, 40, 50) if t <= max(ps_curve) * 1.2]
        fig.update_yaxes(type="log", title="P (bar)", gridcolor='lightgray', tickvals=ticks,
                         range=[np.log10(p_dong * 0.28), np.log10(max(ps_curve) * 1.1)])
        fig.update_xaxes(title="h (kJ/kg)", gridcolor='lightgray',
                         range=[min(hl) + 0.6 * (p3[H] - min(hl)), p2[H] + 40])
        fig.update_layout(height=720, template="plotly_white", margin=dict(l=10, r=10, t=70, b=10),
                          legend=dict(orientation="h", y=1.02, x=0, yanchor="bottom", font=dict(size=11)),
                          uirevision=fluid)
        add_callouts(fig, [
            (p2, "2 – Đẩy máy nén", "black", -0.10, 0.10),
            (p3, "3 – Lỏng ra dàn ngưng", "#c0392b", 0.12, 0.10),
            (p4, "4 – Sau TL kho mát", "#148f77", 0.13, 0.09),
            (p4pp, "4'' – Ra dàn kho mát", "#148f77", -0.15, 0.10),
            (p5, "5 – Sau TL kho đông", "#2471a3", 0.10, 0.11, None, "abs"),
            (p7, "7 – Ra dàn kho đông", "#2471a3", 0.29, 0.11, None, "abs"),
            (p8, "8 – Hòa trộn 6 + 7", "#e67e22", 0.48, 0.11, None, "abs"),
            (p6, "6 – Sau van EPR", "#7d3c98", 0.67, 0.11, None, "abs"),
            (p1, "1 – Hút máy nén", "#7f8c8d", 0.88, 0.11, None, "abs"),
        ])
        st.plotly_chart(fig, width="stretch", key="lgph")

    with col_formula:
        st.subheader("📝 Chi tiết tính toán")

        def eq(title, lines):
            st.markdown(title)
            st.latex(r"\begin{aligned} " + r" \\ ".join(lines) + r" \end{aligned}")

        f2 = lambda x: f"{x:.2f}"
        eq(r"**1. Năng suất lạnh riêng kho đông (kJ/kg):**",
           [rf"q_{{0\text{{đ}}}} &= h_7 - h_5 = {p7[H]} - {p5[H]}", rf"&= \mathbf{{{f2(q0d)}}}"])
        eq(r"**2. Năng suất lạnh riêng kho mát (kJ/kg):**",
           [rf"q_{{0\text{{m}}}} &= h_{{4''}} - h_4 = {p4pp[H]} - {p4[H]}", rf"&= \mathbf{{{f2(q0m)}}}"])
        eq(r"**3. Lưu lượng môi chất (kg/s):**",
           [rf"G_{{\text{{đ}}}} &= Q_{{0\text{{đ}}}}/q_{{0\text{{đ}}}} = {Q0d_in:g}/{f2(q0d)} = {md:.4f}",
            rf"G_{{\text{{m}}}} &= Q_{{0\text{{m}}}}/q_{{0\text{{m}}}} = {Q0m_in:g}/{f2(q0m)} = {mm:.4f}",
            rf"G &= G_{{\text{{đ}}}} + G_{{\text{{m}}}} = \mathbf{{{m:.4f}}}"])
        eq(r"**4. Điểm hòa trộn 8 ($h_6 = h_{4''}$):**",
           [rf"h_8 &= \frac{{G_{{\text{{đ}}}} h_7 + G_{{\text{{m}}}} h_6}}{{G}}",
            rf"&= \mathbf{{{p8[H]}}}\ \text{{kJ/kg}}\ (t_8 = {p8['T (°C)']}\,^\circ C)"])
        eq(r"**5. Nhiệt nhận trên đường hút:**",
           [rf"q_h &= h_1 - h_8 = {p1[H]} - {p8[H]} = \mathbf{{{f2(q_hut)}}}"])
        eq(r"**6. Công nén riêng và công nén:**",
           [rf"l &= h_2 - h_1 = {p2[H]} - {p1[H]} = {f2(l_thuc)}", rf"N &= G\,l = \mathbf{{{f2(N)}}}\ \text{{kW}}"])
        eq(r"**7. Nhiệt thải dàn ngưng:**",
           [rf"q_k &= h_2 - h_3 = {p2[H]} - {p3[H]} = {f2(q_k)}", rf"Q_k &= G\,q_k = \mathbf{{{f2(Qk)}}}\ \text{{kW}}"])
        eq(r"**8. Hệ số lạnh của hệ thống:**",
           [rf"\varepsilon &= \frac{{Q_{{0\text{{đ}}}} + Q_{{0\text{{m}}}}}}{{N}} = \frac{{{f2(Q0)}}}{{{f2(N)}}} = \mathbf{{{f2(cop)}}}"])
        eq(r"**9. Hiệu suất chỉ thị ($\eta_i$):**",
           [rf"\eta_i &= \frac{{h_{{2s}} - h_1}}{{h_2 - h_1}} = \frac{{{f2(l_lythuyet)}}}{{{f2(l_thuc)}}} = \mathbf{{{eta_i:.1f}\%}}"])
        eq(r"**10. Tỷ số nén:**",
           [rf"\pi &= \frac{{P_k}}{{P_{{0\text{{đ}}}}}} = \frac{{{p_nen:.2f}}}{{{p_dong:.2f}}} = \mathbf{{{f2(pi)}}}"])
        bal = Q0 + N + m * q_hut
        eq(r"**11. Kiểm tra cân bằng năng lượng:**",
           [rf"Q_{{0\text{{đ}}}} + Q_{{0\text{{m}}}} + N + G\,q_h &= {f2(bal)}\ \text{{kW}}",
            rf"Q_k &= {f2(Qk)}\ \text{{kW}}\ " + (r"\checkmark" if abs(bal - Qk) < 0.02 else r"\times")])

    st.divider()
    st.subheader("📋 Bảng dữ liệu điểm nút")
    order = (p1, p2, p2s, p3, p4, p4p, p4pp, p6, p5, p1p, p7, p8, p2p, p3p)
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
        for name in ("T_hut", "T_nen", "T_ngungtu"):
            if keys.get(name) in df:
                tr.add_trace(go.Scatter(x=df["Thời gian"], y=df[keys[name]], name=name), row=2, col=1)
        tr.update_layout(height=500, template="plotly_white", uirevision="trend")
        st.plotly_chart(tr, width="stretch", key="trend")
        st.download_button("💾 Tải dữ liệu đã ghi (CSV)", df.to_csv(index=False).encode("utf-8-sig"),
                           file_name=f"agvc_kholanh_{datetime.now():%Y%m%d_%H%M}.csv",
                           mime="text/csv", on_click="ignore")


dashboard()
