# -*- coding: utf-8 -*-
"""
AGVC - Đồ thị lgP-h hệ thống lạnh HAI CẤP NÉN, bình trung gian có ống xoắn (làm mát trung gian hoàn toàn)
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
st.set_page_config(page_title="AGVC Hai cấp nén lgP-h", layout="wide",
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
        "username": "", "password": "", "topic": "AGVC/HTL2C/data",
        "pressure_unit": "bar (tuyệt đối)", "refresh_s": 3,
        "keys": {"P_bayhoi": "P_bayhoi", "P_trunggian": "P_trunggian", "P_ngungtu": "P_ngungtu",
                 "T_hut_ha": "T_hut_ha", "T_day_ha": "T_day_ha", "T_day_cao": "T_day_cao",
                 "T_long_ngung": "T_long_ngung", "T_long_xoan": "T_long_xoan"},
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
P_KEYS = ("P_bayhoi", "P_trunggian", "P_ngungtu")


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
                            client_id=f"agvc-haicap-{uuid.uuid4().hex[:8]}",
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




def compute_cycle(fluid, p0, ptg, pk, t1, t2, t4, t5, t7, Q0):
    """
    Chu trình 2 cấp nén, bình trung gian có ống xoắn, làm mát trung gian hoàn toàn:
      1 → MN hạ áp → 2 → sục vào lỏng bình TG, làm mát đến hơi bão hòa 3
      3 → MN cao áp → 4 → dàn ngưng → 5
      5 → TL phụ → 6 → vào bình TG (bay hơi, làm mát hơi 2 và lỏng trong ống xoắn)
      5 → ống xoắn trong bình TG → 7 (quá lạnh) → TL chính → 8 → dàn bay hơi → 1
    """
    warns = []
    if not (0 < p0 < ptg < pk):
        raise ValueError("Áp suất phải thỏa: P bay hơi < P trung gian < P ngưng tụ, và > 0.")
    if pk * 1e5 >= PropsSI('Pcrit', fluid):
        raise ValueError(f"P ngưng tụ vượt áp suất tới hạn của {fluid} ({PropsSI('Pcrit', fluid)/1e5:.1f} bar).")
    if Q0 <= 0:
        raise ValueError("Năng suất lạnh Q0 phải > 0.")

    p1p = get_point(fluid, p0, 'Q', 1, "1'")
    p3 = get_point(fluid, ptg, 'Q', 1, "3")          # hơi bão hòa khô ra bình TG
    p6p = get_point(fluid, ptg, 'Q', 0, "6'")
    p4p = get_point(fluid, pk, 'Q', 1, "4'")
    p5p = get_point(fluid, pk, 'Q', 0, "5'")
    t0, ttg, tk = p1p["T (°C)"], p3["T (°C)"], p5p["T (°C)"]

    # 1: hút máy nén hạ áp
    if t1 <= t0 + 0.05:
        warns.append(f"T hút hạ áp = {t1:.1f} °C ≤ t0 = {t0:.1f} °C: không có quá nhiệt, "
                     "lấy điểm 1 là hơi bão hòa khô (nguy cơ ngập lỏng máy nén hạ áp).")
        p1 = get_point(fluid, p0, 'Q', 1, "1")
    else:
        p1 = get_point(fluid, p0, 'T', t1 + 273.15, "1")

    # 2s, 2: nén cấp hạ áp
    p2s = get_point(fluid, ptg, 'S', p1["s (kJ/kg.K)"] * 1000, "2s")
    if t2 <= p2s["T (°C)"]:
        warns.append(f"T đẩy hạ áp = {t2:.1f} °C thấp hơn nhiệt độ nén đoạn nhiệt ({p2s['T (°C)']:.1f} °C) – "
                     "kiểm tra cảm biến. Tạm lấy điểm 2 = 2s.")
        p2 = dict(p2s, **{"Điểm": "2"})
    else:
        p2 = get_point(fluid, ptg, 'T', t2 + 273.15, "2")

    # 4s, 4: nén cấp cao áp từ hơi bão hòa 3
    p4s = get_point(fluid, pk, 'S', p3["s (kJ/kg.K)"] * 1000, "4s")
    if t4 <= p4s["T (°C)"]:
        warns.append(f"T đẩy cao áp = {t4:.1f} °C thấp hơn nhiệt độ nén đoạn nhiệt ({p4s['T (°C)']:.1f} °C) – "
                     "kiểm tra cảm biến. Tạm lấy điểm 4 = 4s.")
        p4 = dict(p4s, **{"Điểm": "4"})
    else:
        p4 = get_point(fluid, pk, 'T', t4 + 273.15, "4")

    # 5: lỏng ra dàn ngưng
    if t5 >= tk - 0.05:
        warns.append(f"T lỏng ngưng = {t5:.1f} °C ≥ tk = {tk:.1f} °C: không có quá lạnh, lấy điểm 5 = lỏng bão hòa.")
        p5 = dict(p5p, **{"Điểm": "5"})
        t5 = tk
    else:
        p5 = get_point(fluid, pk, 'T', t5 + 273.15, "5")

    # 7: lỏng ra ống xoắn (quá lạnh), ttg < t7 < t5
    if t7 <= ttg:
        warns.append(f"T lỏng ra ống xoắn = {t7:.1f} °C ≤ ttg = {ttg:.1f} °C: không thể xảy ra (lỏng trong ống xoắn "
                     "chỉ được làm lạnh tới gần ttg). Tạm lấy t7 = ttg + 1 K – kiểm tra cảm biến.")
        t7 = ttg + 1.0
    if t7 >= t5:
        warns.append(f"T lỏng ra ống xoắn = {t7:.1f} °C ≥ t5 = {t5:.1f} °C: ống xoắn không làm quá lạnh – "
                     "kiểm tra mức lỏng trong bình trung gian / van tiết lưu phụ. Tạm lấy điểm 7 = điểm 5.")
        p7 = dict(p5, **{"Điểm": "7"})
    else:
        p7 = get_point(fluid, pk, 'T', t7 + 273.15, "7")

    # 6, 8: sau tiết lưu phụ và tiết lưu chính
    p6 = get_point(fluid, ptg, 'H', p5["h (kJ/kg)"] * 1000, "6")
    p8 = get_point(fluid, p0, 'H', p7["h (kJ/kg)"] * 1000, "8")

    H = "h (kJ/kg)"
    q0 = p1[H] - p8[H]
    G1 = Q0 / q0
    G3 = G1 * (p2[H] - p7[H]) / (p3[H] - p6[H])
    pts = dict(p1=p1, p2=p2, p2s=p2s, p3=p3, p4=p4, p4s=p4s, p5=p5, p6=p6, p7=p7, p8=p8,
               p1p=p1p, p4p=p4p, p5p=p5p, p6p=p6p)
    return pts, dict(q0=q0, G1=G1, G3=G3), warns


VI_TRI = {"1": "Hút máy nén hạ áp", "2": "Đẩy máy nén hạ áp", "2s": "Nén đoạn nhiệt cấp hạ áp",
          "3": "Hơi bão hòa ra bình trung gian – hút máy nén cao áp", "4": "Đẩy máy nén cao áp",
          "4s": "Nén đoạn nhiệt cấp cao áp", "5": "Lỏng ra dàn ngưng", "6": "Sau van tiết lưu phụ (vào bình TG)",
          "7": "Lỏng ra ống xoắn (quá lạnh)", "8": "Sau van tiết lưu chính (vào dàn bay hơi)",
          "1'": "Hơi bão hòa P0", "4'": "Hơi bão hòa Pk", "5'": "Lỏng bão hòa Pk", "6'": "Lỏng bão hòa Ptg"}

SCHEMATIC_SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 820 450" font-family="Arial, sans-serif" font-size="13">
<defs><marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#333"/></marker>
<pattern id="liq" width="8" height="8" patternUnits="userSpaceOnUse"><rect width="8" height="8" fill="#d6eaf8"/><path d="M0,8 L8,0" stroke="#aed6f1" stroke-width="1"/></pattern></defs>
<rect width="820" height="450" fill="#ffffff"/>
<g fill="none" stroke-width="2.2">
 <path d="M120,112 V55 H328" stroke="#c0392b" marker-end="url(#a)"/>
 <path d="M532,55 H770 V200" stroke="#c0392b"/>
 <path d="M770,200 H692" stroke="#c0392b" marker-end="url(#a)"/>
 <path d="M648,200 H412" stroke="#e67e22" marker-end="url(#a)"/>
 <path d="M770,200 V290 H412" stroke="#c0392b" marker-end="url(#a)"/>
 <path d="M370,362 V400 H458" stroke="#c0392b" marker-end="url(#a)"/>
 <path d="M502,400 H538" stroke="#2471a3" marker-end="url(#a)"/>
 <path d="M722,400 H790 V432 H120 V370" stroke="#2471a3" marker-end="url(#a)"/>
 <path d="M156,330 H290 V215 H330" stroke="#e67e22"/>
 <path d="M370,150 V122 H200 V150 H160" stroke="#e67e22" marker-end="url(#a)"/>
</g>
<rect x="328" y="30" width="204" height="50" rx="6" fill="#fdecea" stroke="#c0392b" stroke-width="2"/>
<path d="M342,55 h18 l8,-12 l16,24 l16,-24 l16,24 l16,-24 l16,24 l16,-24 l16,24 l16,-24 l8,12 h20" fill="none" stroke="#c0392b"/>
<text x="430" y="22" text-anchor="middle" font-weight="bold">Dàn ngưng tụ</text>
<!-- bình trung gian -->
<rect x="330" y="150" width="80" height="212" rx="30" fill="#fdfefe" stroke="#333" stroke-width="2.2"/>
<path d="M332,235 H408 V332 Q408,360 370,360 Q332,360 332,332 Z" fill="url(#liq)"/>
<rect x="330" y="150" width="80" height="212" rx="30" fill="none" stroke="#333" stroke-width="2.2"/>
<path d="M330,215 H342 V284" fill="none" stroke="#e67e22" stroke-width="2.4" marker-end="url(#a)"/>
<path d="M410,290 H392 L348,300 L392,310 L348,320 L392,330 L348,340 L370,345 V362" fill="none" stroke="#c0392b" stroke-width="2"/>
<text x="418" y="170" text-anchor="start" font-weight="bold">Bình trung gian</text>
<text x="418" y="322" text-anchor="start" font-size="12" fill="#555">ống xoắn ngập</text>
<text x="418" y="336" text-anchor="start" font-size="12" fill="#555">trong lỏng P_tg</text>
<text x="282" y="200" text-anchor="end" font-size="12" fill="#555">ống hơi 2 sục</text>
<text x="282" y="214" text-anchor="end" font-size="12" fill="#555">vào lỏng</text>
<!-- máy nén -->
<circle cx="120" cy="150" r="36" fill="#f4f6f7" stroke="#333" stroke-width="2"/>
<text x="120" y="146" text-anchor="middle" font-weight="bold" font-size="12">MN</text><text x="120" y="161" text-anchor="middle" font-weight="bold" font-size="12">cao áp</text>
<circle cx="120" cy="330" r="36" fill="#f4f6f7" stroke="#333" stroke-width="2"/>
<text x="120" y="326" text-anchor="middle" font-weight="bold" font-size="12">MN</text><text x="120" y="341" text-anchor="middle" font-weight="bold" font-size="12">hạ áp</text>
<!-- van tiết lưu -->
<g fill="#fff" stroke="#333" stroke-width="2"><path d="M648,190 L692,210 L692,190 L648,210 z"/><path d="M458,390 L502,410 L502,390 L458,410 z"/></g>
<text x="670" y="182" text-anchor="middle" font-size="12">TL phụ</text>
<text x="480" y="382" text-anchor="middle" font-size="12">TL chính</text>
<!-- dàn bay hơi -->
<rect x="538" y="378" width="184" height="44" rx="6" fill="#eaf2f8" stroke="#2471a3" stroke-width="2"/>
<text x="630" y="397" text-anchor="middle" font-weight="bold">Dàn bay hơi</text><text x="630" y="413" text-anchor="middle" font-size="12">P0, t0</text>
<circle cx="770" cy="200" r="4" fill="#c0392b"/>
<g font-weight="bold" fill="#b03a2e" font-size="15">
 <text x="130" y="90">4</text><text x="650" y="47">5</text><text x="600" y="192">6</text>
 <text x="378" y="388">7</text><text x="514" y="392">8</text><text x="100" y="420">1</text>
 <text x="220" y="322">2</text><text x="275" y="116">3</text>
</g>
<text x="20" y="446" font-size="11" fill="#555">Đỏ: cao áp P_k · Cam: trung áp P_tg · Xanh: hạ áp P_0</text>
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
    sidebar_brand("Đồ thị lgP-h hệ thống lạnh hai cấp nén")
    if CFG["password"]:
        user_pwd = st.text_input("🔑 Mật khẩu", type="password")
        if user_pwd != CFG["password"]:
            (st.warning if user_pwd == "" else st.error)(
                "Vui lòng nhập mật khẩu ở thanh bên trái." if user_pwd == "" else "Sai mật khẩu!")
            st.stop()

st.title("❄️ Đồ thị lgP-h: Hệ thống lạnh hai cấp nén – bình trung gian có ống xoắn")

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
    fluid = st.selectbox("Môi chất", ['R717', 'R22', 'R404A', 'R507A', 'R134a', 'R290'], index=0)
    p0_in = st.number_input("P bay hơi P0 (bar tuyệt đối)", value=0.72, step=0.05, format="%.3f")
    pk_in = st.number_input("P ngưng tụ Pk (bar tuyệt đối)", value=15.55, step=0.1)
    ptg_auto = st.checkbox("Ptg tối ưu = √(P0·Pk)", value=True)
    ptg_in = st.number_input("P trung gian Ptg (bar tuyệt đối)", value=3.34, step=0.05, disabled=ptg_auto)
    t1_in = st.number_input("T hút máy nén hạ áp (°C)", value=-35.0)
    t2_in = st.number_input("T đẩy máy nén hạ áp (°C)", value=80.0)
    t4_in = st.number_input("T đẩy máy nén cao áp (°C)", value=120.0)
    t5_in = st.number_input("T lỏng ra dàn ngưng (°C)", value=36.0)
    dt7 = st.slider("Δt ống xoắn: t7 − ttg (K)", 1.0, 10.0, 4.0, 0.5,
                    help="Lỏng trong ống xoắn được làm lạnh tới nhiệt độ cao hơn ttg 3 – 5 K. "
                         "Khi có cảm biến T_long_xoan thì dùng giá trị đo.")
    Q0_in = st.number_input("Năng suất lạnh Q0 (kW)", value=10.0, min_value=0.01, step=0.5)

manual = dict(P_bayhoi=p0_in, P_trunggian=(p0_in * pk_in) ** 0.5 if ptg_auto else ptg_in, P_ngungtu=pk_in,
              T_hut_ha=t1_in, T_day_ha=t2_in, T_day_cao=t4_in, T_long_ngung=t5_in, T_long_xoan=None)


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
        if "P_trunggian" not in used and ptg_auto:
            v["P_trunggian"] = (v["P_bayhoi"] * v["P_ngungtu"]) ** 0.5
        if last_time is None:
            st.info(f"⏳ Chưa nhận dữ liệu trên topic `{topic}` – đang dùng thông số nhập tay. ({get_feed().status})")
        else:
            age = (datetime.now() - last_time).total_seconds()
            badge = "🟢" if age < 10 else ("🟠" if age < 60 else "🔴")
            st.caption(f"{badge} MQTT {get_feed().status} · dữ liệu lúc {last_time:%H:%M:%S} "
                       f"({age:.0f} s trước) · từ cảm biến: {', '.join(used) or 'không khớp khóa nào'}")

    p0, ptg, pk = v["P_bayhoi"], v["P_trunggian"], v["P_ngungtu"]
    try:
        ttg_sat = PropsSI('T', 'P', ptg * 1e5, 'Q', 1, fluid) - 273.15
    except Exception:
        ttg_sat = 0.0
    t7 = v["T_long_xoan"] if v["T_long_xoan"] is not None else ttg_sat + dt7

    st.subheader("📡 Dữ liệu từ cảm biến" if live else "📡 Thông số đầu vào")
    items = [("P0", p0, "bar"), ("Ptg", ptg, "bar"), ("Pk", pk, "bar"),
                                      ("T1 hút HA", v["T_hut_ha"], "°C"), ("T2 đẩy HA", v["T_day_ha"], "°C"),
                                      ("T4 đẩy CA", v["T_day_cao"], "°C"), ("T5 lỏng NT", v["T_long_ngung"], "°C"),
                                      ("T7 ống xoắn", t7, "°C")]
    for row in (items[:4], items[4:]):
        for col, (lab, val, u) in zip(st.columns(4), row):
            col.metric(lab, f"{val:.3f} {u}" if lab == "P0" else (f"{val:.2f} {u}" if u == "bar" else f"{val:.1f} {u}"))

    try:
        pts, fl, warns = compute_cycle(fluid, p0, ptg, pk, v["T_hut_ha"], v["T_day_ha"], v["T_day_cao"],
                                       v["T_long_ngung"], t7, Q0_in)
    except Exception as e:
        st.error(f"Lỗi tính toán: {e}")
        return
    for w in warns:
        st.warning(w)

    P = pts
    p1, p2, p2s, p3, p4, p4s, p5 = P["p1"], P["p2"], P["p2s"], P["p3"], P["p4"], P["p4s"], P["p5"]
    p6, p7, p8, p1p, p4p, p5p, p6p = P["p6"], P["p7"], P["p8"], P["p1p"], P["p4p"], P["p5p"], P["p6p"]
    H = "h (kJ/kg)"
    q0, G1, G3 = fl["q0"], fl["G1"], fl["G3"]
    l1, l2 = p2[H] - p1[H], p4[H] - p3[H]
    N1, N2 = G1 * l1, G3 * l2
    N = N1 + N2
    qk = p4[H] - p5[H]
    Qk = G3 * qk
    eps = Q0_in / N
    eta1 = (p2s[H] - p1[H]) / l1 * 100
    eta2 = (p4s[H] - p3[H]) / l2 * 100
    pi1, pi2 = ptg / p0, pk / ptg
    V1, V3 = G1 * p1["v (m3/kg)"] * 3600, G3 * p3["v (m3/kg)"] * 3600
    ptg_opt = (p0 * pk) ** 0.5

    st.subheader("🚀 Kết quả tính toán")
    res = [("t0 bay hơi", f"{p1p['T (°C)']:.1f} °C"), ("ttg trung gian", f"{p3['T (°C)']:.1f} °C"),
           ("tk ngưng tụ", f"{p5p['T (°C)']:.1f} °C"), ("Ptg tối ưu √(P0·Pk)", f"{ptg_opt:.2f} bar"),
           ("π1 hạ áp / π2 cao áp", f"{pi1:.2f} / {pi2:.2f}"), ("G1 hạ áp", f"{G1:.4f} kg/s"),
           ("G3 cao áp", f"{G3:.4f} kg/s"), ("Hệ số lạnh ε", f"{eps:.2f}"),
           ("N1 + N2", f"{N1:.2f} + {N2:.2f} kW"), ("Nhiệt thải Qk", f"{Qk:.2f} kW"),
           ("Vtt hạ áp", f"{V1:.1f} m³/h"), ("Vtt cao áp", f"{V3:.1f} m³/h")]
    for i in range(0, len(res), 4):
        for col, (lab, val) in zip(st.columns(4), res[i:i + 4]):
            col.metric(lab, val)

    with st.expander("🧭 Sơ đồ nguyên lý hệ thống lạnh hai cấp nén, bình trung gian có ống xoắn", expanded=True):
        cs, ct = st.columns([1.6, 1])
        cs.image(SCHEMATIC_SVG, width="stretch")
        ct.markdown("""
**Nguyên lý làm việc**
- **1 → 2:** máy nén hạ áp hút hơi từ dàn bay hơi, nén lên P trung gian.
- **2 → 3:** hơi quá nhiệt **sục vào lỏng** trong bình trung gian, được làm mát đến **hơi bão hòa khô** 3 (làm mát trung gian hoàn toàn).
- **3 → 4:** máy nén cao áp hút hơi 3, nén lên Pk; **4 → 5:** ngưng tụ trong dàn ngưng.
- **5 → 6:** một phần lỏng qua **van tiết lưu phụ** vào bình trung gian; lỏng này bay hơi để làm mát hơi 2 và lỏng trong ống xoắn.
- **5 → 7:** phần lỏng chính đi trong **ống xoắn** ngập trong lỏng bình trung gian, được quá lạnh đến t7 ≈ ttg + (3 ÷ 5) K; lỏng **không tiếp xúc** môi chất trong bình nên vẫn giữ áp suất Pk.
- **7 → 8:** van tiết lưu chính; **8 → 1:** bay hơi trong dàn bay hơi.

Ống xoắn giúp lỏng đến van tiết lưu chính ở áp suất cao, cấp lỏng đi xa được, đồng thời dầu từ máy nén hạ áp không lẫn vào lỏng cấp cho dàn bay hơi.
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

        seg([p1, p2], "Nén hạ áp 1–2", "black")
        seg([p2, p3], "Làm mát trung gian 2–3", "#e67e22", width=4)
        seg([p3, p4], "Nén cao áp 3–4", "#34495e")
        seg([p4, p5], "Ngưng tụ 4–5", "#c0392b")
        seg([p5, p7], "Quá lạnh trong ống xoắn 5–7", "#8e44ad", width=5)
        seg([p7, p8], "Tiết lưu chính 7–8", "black")
        seg([p5, p6], "Tiết lưu phụ 5–6", "#7f8c8d", dash="dash")
        seg([p6, p3], "Bay hơi trong bình TG 6–3", "#f5b041", dash="dot")
        seg([p8, p1], "Bay hơi dàn lạnh 8–1", "#2471a3", width=4)
        seg([p1, p2s], "Nén đoạn nhiệt 1–2s, 3–4s", "gold", dash="dash", width=2)
        seg([p3, p4s], "", "gold", dash="dash", width=2, show=False)

        refs = (p1p, p4p, p5p, p6p)
        fig.add_trace(go.Scatter(x=[q[H] for q in refs], y=[q["P (bar)"] for q in refs], mode='markers+text',
                                 text=[q["Điểm"] for q in refs], textposition="bottom center",
                                 marker=dict(color='orange', size=7), name="Điểm bão hòa (')"))
        pos = {"1": "bottom right", "2": "top right", "2s": "top left", "3": "top left", "4": "top center",
               "4s": "top left", "5": "top center", "6": "bottom left", "7": "top center", "8": "bottom left"}
        for pt in (p1, p2, p2s, p3, p4, p4s, p5, p6, p7, p8):
            fig.add_trace(go.Scatter(x=[pt[H]], y=[pt["P (bar)"]], mode='markers+text',
                                     text=[f"<b>{pt['Điểm']}</b>"], textposition=pos[pt['Điểm']],
                                     hovertext=f"Điểm {pt['Điểm']} – {VI_TRI[pt['Điểm']]}<br>"
                                               f"{pt['T (°C)']} °C, {pt['P (bar)']} bar, h = {pt[H]} kJ/kg",
                                     hoverinfo="text", marker=dict(color='black', size=9), showlegend=False))
        ticks = [t for t in (0.2, 0.3, 0.5, 0.7, 1, 1.5, 2, 3, 5, 7, 10, 15, 20, 30, 50, 70, 100)
                 if t <= max(ps_curve) * 1.2]
        fig.update_yaxes(type="log", title="P (bar)", gridcolor='lightgray', tickvals=ticks,
                         range=[np.log10(p0 * 0.3), np.log10(max(max(ps_curve), pk) * 1.15)])
        x_lo = min(hl) + 0.6 * (min(p7[H], p5[H]) - min(hl))
        fig.update_xaxes(title="h (kJ/kg)", gridcolor='lightgray', range=[x_lo, max(p2[H], p4[H]) + 60])
        fig.update_layout(height=720, template="plotly_white", margin=dict(l=10, r=10, t=90, b=10),
                          legend=dict(orientation="h", y=1.02, x=0, yanchor="bottom", font=dict(size=11)),
                          uirevision=fluid)
        add_callouts(fig, [
            (p7, "7 – Lỏng ra ống xoắn", "#8e44ad", 0.04, 0.13),
            (p5, "5 – Lỏng ra dàn ngưng", "#c0392b", 0.20, 0.13),
            (p4, "4 – Đẩy MN cao áp", "#34495e", -0.08, 0.13),
            (p3, "3 – Hút MN cao áp", "#e67e22", -0.17, 0.10),
            (p2, "2 – Đẩy MN hạ áp", "black", 0.02, -0.13),
            (p6, "6 – Sau TL phụ", "#7f8c8d", 0.10, -0.12),
            (p8, "8 – Sau TL chính", "#2471a3", 0.10, -0.14),
            (p1, "1 – Hút MN hạ áp", "#2471a3", -0.08, -0.14),
        ])
        st.plotly_chart(fig, width="stretch", key="lgph")

    with col_formula:
        st.subheader("📝 Chi tiết tính toán")

        def eq(title, lines):
            st.markdown(title)
            st.latex(r"\begin{aligned} " + r" \\ ".join(lines) + r" \end{aligned}")

        f2 = lambda x: f"{x:.2f}"
        eq("**1. Năng suất lạnh riêng (kJ/kg):**",
           [rf"q_0 &= h_1 - h_8 = {p1[H]} - {p8[H]}", rf"&= \mathbf{{{f2(q0)}}}"])
        eq("**2. Lưu lượng qua máy nén hạ áp (kg/s):**",
           [rf"G_1 &= \frac{{Q_0}}{{q_0}} = \frac{{{Q0_in:g}}}{{{f2(q0)}}} = \mathbf{{{G1:.4f}}}"])
        eq("**3. Lưu lượng qua máy nén cao áp – cân bằng nhiệt bình trung gian (kg/s):**",
           [rf"G_3 &= G_1 \frac{{h_2 - h_7}}{{h_3 - h_6}}",
            rf"&= {G1:.4f}\cdot\frac{{{p2[H]} - {p7[H]}}}{{{p3[H]} - {p6[H]}}}", rf"&= \mathbf{{{G3:.4f}}}"])
        eq("**4. Lưu lượng qua van tiết lưu phụ (kg/s):**",
           [rf"G_2 &= G_3 - G_1 = \mathbf{{{G3 - G1:.4f}}}"])
        eq("**5. Công nén cấp hạ áp và cao áp (kW):**",
           [rf"N_1 &= G_1 (h_2 - h_1) = {G1:.4f}\cdot{f2(l1)} = {f2(N1)}",
            rf"N_2 &= G_3 (h_4 - h_3) = {G3:.4f}\cdot{f2(l2)} = {f2(N2)}",
            rf"N &= N_1 + N_2 = \mathbf{{{f2(N)}}}"])
        eq("**6. Nhiệt thải dàn ngưng (kW):**",
           [rf"Q_k &= G_3 (h_4 - h_5) = {G3:.4f}\cdot{f2(qk)}", rf"&= \mathbf{{{f2(Qk)}}}"])
        eq("**7. Hệ số lạnh:**",
           [rf"\varepsilon &= \frac{{Q_0}}{{N_1 + N_2}} = \frac{{{Q0_in:g}}}{{{f2(N)}}} = \mathbf{{{f2(eps)}}}"])
        eq("**8. Hiệu suất chỉ thị từng cấp:**",
           [rf"\eta_{{i1}} &= \frac{{h_{{2s}} - h_1}}{{h_2 - h_1}} = \mathbf{{{eta1:.1f}\%}}",
            rf"\eta_{{i2}} &= \frac{{h_{{4s}} - h_3}}{{h_4 - h_3}} = \mathbf{{{eta2:.1f}\%}}"])
        eq("**9. Tỷ số nén từng cấp:**",
           [rf"\pi_1 &= \frac{{P_{{tg}}}}{{P_0}} = \frac{{{ptg:.2f}}}{{{p0:.3f}}} = \mathbf{{{f2(pi1)}}}",
            rf"\pi_2 &= \frac{{P_k}}{{P_{{tg}}}} = \frac{{{pk:.2f}}}{{{ptg:.2f}}} = \mathbf{{{f2(pi2)}}}"])
        bal = Q0_in + N
        eq("**10. Kiểm tra cân bằng năng lượng:**",
           [rf"Q_0 + N_1 + N_2 &= {f2(bal)}\ \text{{kW}}",
            rf"Q_k &= {f2(Qk)}\ \text{{kW}}\ " + (r"\checkmark" if abs(bal - Qk) < 0.02 else r"\times")])

    st.divider()
    st.subheader("📋 Bảng dữ liệu điểm nút")
    order = (p1, p2, p2s, p3, p4, p4s, p5, p6, p7, p8, p1p, p4p, p5p, p6p)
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
        for name in ("T_hut_ha", "T_day_ha", "T_day_cao", "T_long_ngung", "T_long_xoan"):
            if keys.get(name) in df:
                tr.add_trace(go.Scatter(x=df["Thời gian"], y=df[keys[name]], name=name), row=2, col=1)
        tr.update_layout(height=500, template="plotly_white", uirevision="trend")
        tr.update_yaxes(type="log", row=1, col=1)
        st.plotly_chart(tr, width="stretch", key="trend")
        st.download_button("💾 Tải dữ liệu đã ghi (CSV)", df.to_csv(index=False).encode("utf-8-sig"),
                           file_name=f"agvc_haicap_{datetime.now():%Y%m%d_%H%M}.csv",
                           mime="text/csv", on_click="ignore")


dashboard()
