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

# =====================================================================
# SƠ ĐỒ MÔ PHỎNG HOẠT ĐỘNG (SVG + CSS) – vẽ lại mỗi lần có dữ liệu mới (nhập tay hoặc MQTT)
#   màu ống theo trạng thái môi chất · vạch chạy theo chiều dòng, tốc độ theo lưu lượng thể tích
#   đồng hồ áp suất · thẻ cảm biến (● xanh: giá trị nhận từ MQTT) · đèn cảnh báo
# =====================================================================
import time as _time
from html import escape as _esc

MAU_DONG = {"hoi_cao": "#ff5f5f", "hoi_tg": "#ff7ad9", "hoi_ha": "#3ae0a1", "ngung": "#ff9a3c",
            "long": "#ffcd3c", "am": "#58b8ff"}
TEN_DONG = {"hoi_cao": "Hơi cao áp", "hoi_tg": "Hơi trung áp", "hoi_ha": "Hơi hạ áp (hơi hút)",
            "ngung": "Đang ngưng tụ", "long": "Lỏng", "am": "Hơi ẩm – đang sôi"}
_VACH = {"hoi": "10 14", "long": "18 6", "am": "0.1 11.9"}
_CSS_SD = ("<style>.agvs text{font-family:Arial,Helvetica,sans-serif;fill:#d6e0ea}"
           ".agvs .on{fill:none;stroke-linecap:round;stroke-linejoin:round}"
           ".agvs .od{fill:none;stroke:#fff;stroke-opacity:.85;stroke-linecap:round;stroke-linejoin:round;"
           "animation:agvs_d 1s linear infinite}"
           ".agvs .gio{fill:none;stroke-linecap:round;stroke-width:2.4;stroke-dasharray:5 19;"
           "animation:agvs_d 1.1s linear infinite}"
           "@keyframes agvs_d{from{stroke-dashoffset:24}to{stroke-dashoffset:0}}"
           ".agvs .quay{transform-box:fill-box;transform-origin:50% 50%;animation:agvs_q .8s linear infinite}"
           "@keyframes agvs_q{to{transform:rotate(360deg)}}"
           ".agvs .nhay{animation:agvs_n 1.1s linear infinite}"
           "@keyframes agvs_n{0%,49%{opacity:1}50%,100%{opacity:.18}}"
           ".agvs .bot{animation:agvs_b 1.6s linear infinite}"
           "@keyframes agvs_b{from{transform:translateY(0);opacity:.95}to{transform:translateY(-58px);opacity:0}}"
           ".agvs .nhiet{animation:agvs_h 1.4s linear infinite}"
           "@keyframes agvs_h{from{transform:translateY(0);opacity:1}to{transform:translateY(22px);opacity:.1}}"
           "</style>")


def _so(x, n=1):
    """Số kiểu Việt Nam: dấu phẩy thập phân."""
    return f"{x:.{n}f}".replace("-", "−").replace(".", ",")


def _t(x, y, s, c=None, sz=12, a="start", b=False):
    st_ = f"font-size:{sz}px" + (f";fill:{c}" if c else "") + (";font-weight:bold" if b else "")
    return f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{a}" style="{st_}">{_esc(str(s))}</text>'


def _pha(fluid, pt):
    """Trạng thái pha tại điểm nút: 'hoi' / 'long' / 'am'."""
    try:
        xv = float(pt.get("x"))
        return "long" if xv <= 0.02 else ("hoi" if xv >= 0.98 else "am")
    except (TypeError, ValueError):
        pass
    try:
        ts = PropsSI('T', 'P', pt["P (bar)"] * 1e5, 'Q', 0, fluid) - 273.15
    except Exception:
        return "hoi"
    return "hoi" if pt["T (°C)"] > ts else "long"


def _tdmax(fluid, mac_dinh):
    """Giới hạn nhiệt độ đầu đẩy để cảnh báo (NH3 có nhiệt độ đẩy cao hơn các freon)."""
    return 140 if fluid == "R717" else mac_dinh


def _toc(G, v, ref):
    """Chu kỳ vạch chạy (s): lưu lượng thể tích G·v lớn → chạy nhanh. 0 = đứng yên."""
    if G <= 0 or ref <= 0:
        return 0.0
    return round(2.0 - 1.6 * min(1.0, (G * v / ref) ** 0.35), 2)


def _ong(d, mau, ph, toc, w=7.0, nhay=False):
    """Đường ống: viền tối + màu trạng thái + vạch trắng chạy theo chiều dòng."""
    s = (f'<path d="{d}" class="on" stroke="#03070c" stroke-width="{w + 4:.1f}"/>'
         f'<path d="{d}" class="on{" nhay" if nhay else ""}" stroke="{mau}" stroke-width="{w:.1f}"/>')
    if toc > 0:
        s += (f'<path d="{d}" class="od" stroke-width="{w * (0.62 if ph == "am" else 0.36):.1f}" '
              f'stroke-dasharray="{_VACH[ph]}" style="animation-duration:{toc:.2f}s;'
              f'animation-delay:{-(_time.time() % toc):.2f}s"/>')
    return s


def _ong_pt(d, fluid, pt, muc, toc, w=7.0, ep=None):
    """Ống mang trạng thái của điểm nút pt; muc = 'cao' / 'tg' / 'ha'; ep: ép pha (vd. 'am' khi ngập lỏng)."""
    ph = ep or _pha(fluid, pt)
    mau = MAU_DONG["hoi_" + muc] if ph == "hoi" else MAU_DONG[ph]
    return _ong(d, mau, ph, toc, w, nhay=bool(ep))


def _dan(x, y, w, h, vung, chieu=1, n=4, toc=0.8, doc=False, nhan=True):
    """
    Dàn trao đổi nhiệt kiểu ống cánh, n ống song song nối hai ống góp.
    vung: [(tỉ lệ, màu, nhãn, tên điểm cuối vùng)] theo chiều môi chất – chiều dài vùng tỉ lệ với độ biến đổi entanpi.
    chieu = 1: trái → phải (dọc: trên → dưới); −1: ngược lại.  Trả về (svg, (x_vào, y_vào), (x_ra, y_ra)).
    """
    s = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="#111d2b" stroke="#3a4d63" stroke-width="1.5"/>'
    hb = h - (18 if (nhan and not doc) else 0)            # phần ống (chừa dải nhãn phía dưới)
    L = h if doc else w
    if doc:
        s += '<path d="' + "".join(f"M{x + 3},{yy:.0f}H{x + w - 3}" for yy in range(y + 5, y + h - 2, 5)) + \
             '" stroke="#24364a" stroke-width="1"/>'
        tr = [x + w * (i + 0.5) / n for i in range(n)]
    else:
        s += '<path d="' + "".join(f"M{xx:.0f},{y + 3}V{y + hb - 3}" for xx in range(x + 5, x + w - 2, 5)) + \
             '" stroke="#24364a" stroke-width="1"/>'
        tr = [y + hb * (i + 0.5) / n for i in range(n)]
    tong = sum(max(v[0], 0) for v in vung) or 1.0
    pos = 0.0
    for tl, mau, ten, diem in vung:
        dl = L * max(tl, 0) / tong
        a, b_ = (pos, pos + dl) if chieu == 1 else (L - pos - dl, L - pos)
        if dl > 0.5:
            if doc:
                s += f'<rect x="{x + 1}" y="{y + a:.1f}" width="{w - 2}" height="{dl:.1f}" fill="{mau}" fill-opacity=".13"/>'
                s += "".join(f'<path d="M{t:.1f},{y + a:.1f}V{y + b_:.1f}" stroke="{mau}" stroke-width="4"/>' for t in tr)
            else:
                s += f'<rect x="{x + a:.1f}" y="{y + 1}" width="{dl:.1f}" height="{h - 2}" fill="{mau}" fill-opacity=".13"/>'
                s += "".join(f'<path d="M{x + a:.1f},{t:.1f}H{x + b_:.1f}" stroke="{mau}" stroke-width="4"/>' for t in tr)
                if nhan and ten:
                    nh = ten[0] if dl >= 9 * len(ten[0]) else (ten[1] if dl >= 7.2 * len(ten[1]) else "")
                    if nh:
                        s += _t(x + (a + b_) / 2, y + h - 5, nh, mau, 11, "middle", True)
        pos += dl
        if diem and 2 < pos < L - 2:                      # vạch ranh giới vùng (điểm bão hòa)
            g = pos if chieu == 1 else L - pos
            if doc:
                s += f'<path d="M{x - 4},{y + g:.1f}H{x + w + 4}" stroke="#e8eef5" stroke-width="1.2" stroke-dasharray="3 3"/>'
                s += _t(x - 7, y + g + 4, diem, "#e8eef5", 11, "end", True)
            else:
                s += f'<path d="M{x + g:.1f},{y - 4}V{y + hb + 2}" stroke="#e8eef5" stroke-width="1.2" stroke-dasharray="3 3"/>'
                s += _t(x + g, y - 7, diem, "#e8eef5", 11, "middle", True)
    if toc > 0:                                           # dòng chảy trong ống
        dl_ = -(_time.time() % toc)
        for t in tr:
            d = (f"M{t:.1f},{y}V{y + h}" if chieu == 1 else f"M{t:.1f},{y + h}V{y}") if doc else \
                (f"M{x},{t:.1f}H{x + w}" if chieu == 1 else f"M{x + w},{t:.1f}H{x}")
            s += (f'<path d="{d}" class="od" stroke-width="1.6" stroke-dasharray="10 14" '
                  f'style="animation-duration:{toc:.2f}s;animation-delay:{dl_:.2f}s"/>')
    # ống góp hai đầu
    if doc:
        yv, yr = (y - 8, y + h + 8) if chieu == 1 else (y + h + 8, y - 8)
        for yy in (y - 8, y + h + 2):
            s += f'<rect x="{x + 4}" y="{yy}" width="{w - 8}" height="6" rx="3" fill="#7d8fa3"/>'
        return s, (x + w / 2, yv), (x + w / 2, yr)
    for xx in (x - 8, x + w + 2):
        s += f'<rect x="{xx}" y="{y + 4}" width="6" height="{hb - 8}" rx="3" fill="#7d8fa3"/>'
    ym = y + hb / 2
    return s, ((x - 8, ym) if chieu == 1 else (x + w + 8, ym)), ((x + w + 8, ym) if chieu == 1 else (x - 8, ym))


def _quat(cx, cy, r, chay=True, toc=0.6):
    s = f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#0b141f" stroke="#5f7489" stroke-width="2"/>'
    canh = "".join(f'<ellipse cx="{cx}" cy="{cy - r * 0.47:.1f}" rx="{r * 0.2:.1f}" ry="{r * 0.43:.1f}" '
                   f'fill="#9fb3c8" transform="rotate({a} {cx} {cy})"/>' for a in (0, 90, 180, 270))
    canh += f'<circle cx="{cx}" cy="{cy}" r="{r * 0.92:.1f}" fill="none" stroke="none"/>'
    if chay:
        s += f'<g class="quay" style="animation-duration:{toc}s">{canh}</g>'
    else:
        s += f"<g>{canh}</g>"
    return s + f'<circle cx="{cx}" cy="{cy}" r="{r * 0.16:.1f}" fill="#d6e0ea"/>'


def _gio(pts, mau, toc=1.1):
    """Mũi tên gió: pts = [(x1, y1, x2, y2)] – thân mờ, đầu mũi tên, vạch chạy theo chiều gió."""
    import math
    s = ""
    for x1, y1, x2, y2 in pts:
        g = math.atan2(y2 - y1, x2 - x1)
        a1 = (x2 - 7 * math.cos(g - 0.5), y2 - 7 * math.sin(g - 0.5))
        a2 = (x2 - 7 * math.cos(g + 0.5), y2 - 7 * math.sin(g + 0.5))
        s += (f'<path d="M{x1},{y1}L{x2},{y2}" stroke="{mau}" stroke-opacity=".3" stroke-width="2.4" stroke-linecap="round"/>'
              f'<path d="M{a1[0]:.1f},{a1[1]:.1f}L{x2},{y2}L{a2[0]:.1f},{a2[1]:.1f}" fill="none" stroke="{mau}" '
              f'stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>'
              f'<path d="M{x1},{y1}L{x2},{y2}" class="gio" stroke="{mau}" '
              f'style="animation-duration:{toc}s;animation-delay:{-(_time.time() % toc):.2f}s"/>')
    return s


def _may_nen(cx, cy, r, ten, phu="", chay=True, canh_bao=False, toc=0.45):
    s = ""
    if canh_bao:
        s += f'<circle cx="{cx}" cy="{cy}" r="{r + 7}" fill="none" stroke="#ff4d4d" stroke-width="4" class="nhay"/>'
    s += (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#1a2939" stroke="#9fb3c8" stroke-width="3"/>'
          f'<path d="M{cx - r * 0.72:.1f},{cy + r * 0.69:.1f}L{cx + r * 0.72:.1f},{cy + r * 0.3:.1f}'
          f'M{cx - r * 0.72:.1f},{cy - r * 0.69:.1f}L{cx + r * 0.72:.1f},{cy - r * 0.3:.1f}" stroke="#5f7489" stroke-width="2"/>')
    rot = "".join(f'<path d="M{cx},{cy}L{cx},{cy - r * 0.55:.1f}" stroke="#d6e0ea" stroke-width="5" '
                  f'stroke-linecap="round" transform="rotate({a} {cx} {cy})"/>' for a in (0, 120, 240))
    rot += f'<circle cx="{cx}" cy="{cy}" r="{r * 0.6:.1f}" fill="none" stroke="none"/>'
    s += (f'<g class="quay" style="animation-duration:{toc}s">{rot}</g>' if chay else f"<g>{rot}</g>")
    s += f'<circle cx="{cx}" cy="{cy}" r="{r * 0.17:.1f}" fill="#9fb3c8"/>'
    s += f'<circle cx="{cx + r * 0.78:.1f}" cy="{cy - r * 0.78:.1f}" r="6" fill="{"#2ee66b" if chay else "#5f7489"}" stroke="#03070c"/>'
    s += _t(cx, cy + r + 17, ten, "#ffffff", 13, "middle", True)
    if phu:
        s += _t(cx, cy + r + 32, phu, "#9fb0c2", 11, "middle")
    return s


def _van(cx, cy, ten="", doc=False, a="middle", dx=0, dy=-18, mau="#e8eef5"):
    """Van tiết lưu (ký hiệu nơ) có màng điều khiển."""
    if doc:
        g = (f'<path d="M{cx - 9},{cy - 13}L{cx + 9},{cy + 13}L{cx - 9},{cy + 13}L{cx + 9},{cy - 13}Z" '
             f'fill="#0e1621" stroke="{mau}" stroke-width="2"/>'
             f'<path d="M{cx},{cy}H{cx + 16}" stroke="{mau}" stroke-width="2"/>'
             f'<path d="M{cx + 16},{cy - 9}A9,9 0 0 1 {cx + 16},{cy + 9}Z" fill="#0e1621" stroke="{mau}" stroke-width="2"/>')
    else:
        g = (f'<path d="M{cx - 13},{cy - 9}L{cx + 13},{cy + 9}L{cx + 13},{cy - 9}L{cx - 13},{cy + 9}Z" '
             f'fill="#0e1621" stroke="{mau}" stroke-width="2"/>'
             f'<path d="M{cx},{cy}V{cy - 16}" stroke="{mau}" stroke-width="2"/>'
             f'<path d="M{cx - 9},{cy - 16}A9,9 0 0 1 {cx + 9},{cy - 16}Z" fill="#0e1621" stroke="{mau}" stroke-width="2"/>')
    return g + (_t(cx + dx, cy + dy, ten, "#c3cfdb", 11, a) if ten else "")


def _binh(x, y, w, h, muc=0.55, mau_long=None, ten="", bot=False):
    """Bình chứa đứng, mức lỏng muc (0..1)."""
    rr = min(w / 2, 22)
    ml = mau_long or MAU_DONG["long"]
    yl = y + h * (1 - muc)
    s = (f'<clipPath id="agvs_b{x}_{y}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rr}"/></clipPath>'
         f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rr}" fill="#14202e"/>'
         f'<rect x="{x}" y="{yl:.1f}" width="{w}" height="{y + h - yl:.1f}" fill="{ml}" fill-opacity=".45" '
         f'clip-path="url(#agvs_b{x}_{y})"/>'
         f'<path d="M{x + 3},{yl:.1f}H{x + w - 3}" stroke="{ml}" stroke-width="1.5"/>')
    if bot:
        for i, xx in enumerate((0.3, 0.55, 0.75, 0.42)):
            s += (f'<circle cx="{x + w * xx:.1f}" cy="{y + h - 8:.1f}" r="2.6" fill="#e8f4ff" class="bot" '
                  f'style="animation-delay:{-0.4 * i:.1f}s"/>')
    s += f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rr}" fill="none" stroke="#9fb3c8" stroke-width="2"/>'
    return s


def _dong_ho(cx, cy, r, P, ten, mau, t_bh=None):
    """Đồng hồ áp suất (bar tuyệt đối), thang 270°."""
    import math
    pmax = next((v for v in (1, 2, 3, 4, 6, 10, 16, 25, 40, 60, 100, 160) if v >= P * 1.15), 250)
    f = max(0.0, min(1.0, P / pmax))
    pt = lambda g, rr: (cx + rr * math.sin(math.radians(g)), cy - rr * math.cos(math.radians(g)))
    s = f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#0a121c" stroke="#4a5d72" stroke-width="3"/>'
    a0, a1 = pt(-135, r * 0.84), pt(135, r * 0.84)
    s += (f'<path d="M{a0[0]:.1f},{a0[1]:.1f}A{r * 0.84:.1f},{r * 0.84:.1f} 0 1 1 {a1[0]:.1f},{a1[1]:.1f}" '
          f'fill="none" stroke="{mau}" stroke-opacity=".35" stroke-width="5"/>')
    ag = pt(-135 + 270 * f, r * 0.84)
    s += (f'<path d="M{a0[0]:.1f},{a0[1]:.1f}A{r * 0.84:.1f},{r * 0.84:.1f} 0 {1 if f > 2 / 3 else 0} 1 '
          f'{ag[0]:.1f},{ag[1]:.1f}" fill="none" stroke="{mau}" stroke-width="5"/>')
    for i in range(6):
        g = -135 + 270 * i / 5
        p1_, p2_, p3_ = pt(g, r * 0.7), pt(g, r * 0.78), pt(g, r * 0.56)
        s += f'<path d="M{p1_[0]:.1f},{p1_[1]:.1f}L{p2_[0]:.1f},{p2_[1]:.1f}" stroke="#9fb0c2" stroke-width="1.5"/>'
        s += _t(p3_[0], p3_[1] + 3.5, f"{pmax * i / 5:g}".replace(".", ","), "#8a9bb0", 9, "middle")
    kim = pt(-135 + 270 * f, r * 0.72)
    s += (f'<path d="M{cx},{cy}L{kim[0]:.1f},{kim[1]:.1f}" stroke="#ffffff" stroke-width="2.6" stroke-linecap="round"/>'
          f'<circle cx="{cx}" cy="{cy}" r="4" fill="#ffffff"/>')
    s += _t(cx, cy + r * 0.42, _so(P, 2), "#ffffff", 13, "middle", True)
    s += _t(cx, cy + r * 0.42 + 11, "bar", "#8a9bb0", 9, "middle")
    s += _t(cx, cy - r - 7, ten, mau, 12, "middle", True)
    if t_bh is not None:
        s += _t(cx, cy + r + 15, f"t bão hòa {_so(t_bh)} °C", "#c3cfdb", 11, "middle")
    return s


def _cb(x, y, ten, gia, tu_mqtt=False, a="start", khoa=None):
    """Thẻ cảm biến: ● xanh = giá trị nhận từ MQTT; ○ xám = nhập tay / tính toán. khoa: tên khóa JSON (rê chuột)."""
    nd = f"{ten}  {gia}"
    w = 22 + 6.4 * len(nd)
    x0 = x if a == "start" else (x - w if a == "end" else x - w / 2)
    vien = "#2ee66b" if tu_mqtt else "#4a5d72"
    tip = f"<title>{_esc(f'Khóa MQTT: {khoa}' + (' – đang nhận từ cảm biến' if tu_mqtt else ' – chưa nhận, dùng giá trị nhập tay'))}</title>" if khoa else ""
    return (f'<g>{tip}<rect x="{x0:.1f}" y="{y - 13}" width="{w:.1f}" height="19" rx="4" fill="#07101a" stroke="{vien}"/>'
            f'<circle cx="{x0 + 9:.1f}" cy="{y - 3.5}" r="4" fill="{"#2ee66b" if tu_mqtt else "none"}" '
            f'stroke="{vien}" stroke-width="1.5"/>' + _t(x0 + 18, y + 1, nd, "#e8eef5", 11.5) + "</g>")


def _nut(x, y, so, pt, mau="#e8eef5", nhan=None, dx=14, dy=4, a="start"):
    """Điểm nút chu trình (rê chuột để xem t, P, h)."""
    tip = (f"Điểm {so}: t = {_so(pt['T (°C)'])} °C · P = {_so(pt['P (bar)'], 2)} bar · "
           f"h = {_so(pt['h (kJ/kg)'])} kJ/kg")
    s = (f'<g><title>{_esc(tip)}</title><circle cx="{x}" cy="{y}" r="10.5" fill="#0e1621" stroke="{mau}" '
         f'stroke-width="2"/>{_t(x, y + 4, so, mau, 11, "middle", True)}</g>')
    if nhan:
        s += _t(x + dx, y + dy, nhan, "#c3cfdb", 11, a)
    return s


def _bang(x, y, w, tieu_de, dong, mau="#7fb3e6"):
    """Bảng chỉ số: dong = [(nhãn, giá trị[, màu giá trị])]."""
    h = 28 + 19 * len(dong)
    s = (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="#0a131e" stroke="#2c3d52"/>'
         + _t(x + 10, y + 18, tieu_de, mau, 12, "start", True))
    for i, d in enumerate(dong):
        yy = y + 38 + 19 * i
        s += _t(x + 10, yy, d[0], "#9fb0c2", 11.5) + _t(x + w - 10, yy, d[1], d[2] if len(d) > 2 else "#ffffff",
                                                         12, "end", True)
    return s


def _trang_thai(x, y, w, canh_bao, toi_da=3):
    """Đèn trạng thái + danh sách cảnh báo ngắn."""
    n = min(len(canh_bao), toi_da)
    h = 30 + 17 * n
    if not canh_bao:
        return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="#0b1a14" stroke="#1f6b44"/>'
                f'<circle cx="{x + 16}" cy="{y + 15}" r="7" fill="#2ee66b"/>'
                + _t(x + 30, y + 20, "VẬN HÀNH BÌNH THƯỜNG", "#2ee66b", 12.5, "start", True))
    s = (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="#1f1608" stroke="#a8741a"/>'
         f'<circle cx="{x + 16}" cy="{y + 15}" r="7" fill="#ffb020" class="nhay"/>'
         + _t(x + 30, y + 20, f"CẢNH BÁO ({len(canh_bao)})", "#ffb020", 12.5, "start", True))
    for i, c in enumerate(canh_bao[:n]):
        s += _t(x + 12, y + 38 + 17 * i, "▸ " + c, "#ffd27a", 11)
    return s


def _nguon(live, last_time, status):
    """Nhãn nguồn dữ liệu cho đầu sơ đồ: (chữ, màu, nhấp nháy?)."""
    if not live:
        return "NGUỒN: NHẬP TAY", "#8fb3d9", False
    if last_time is None:
        return "NGUỒN: MQTT – chưa có dữ liệu, đang dùng thông số nhập tay", "#ffb020", True
    age = (datetime.now() - last_time).total_seconds()
    mau = "#2ee66b" if age < 10 else ("#ffb020" if age < 60 else "#ff4d4d")
    return f"NGUỒN: MQTT · dữ liệu lúc {last_time:%H:%M:%S} ({age:.0f} s trước)", mau, age >= 60


def _khung(W, H, tieu_de, nguon, body, chu_giai=("hoi_cao", "ngung", "long", "am", "hoi_ha")):
    chu, mau, nh = nguon
    s = (f'<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="10" fill="#0e1621" stroke="#263445"/>'
         f'<rect x="0" y="0" width="{W}" height="40" rx="10" fill="#0a111a"/>'
         + _t(16, 26, tieu_de, "#ffffff", 15, "start", True)
         + f'<circle cx="{W - 20}" cy="21" r="6" fill="{mau}" class="{"nhay" if nh else ""}"/>'
         + _t(W - 34, 25, chu, mau, 12.5, "end", True))
    # chú giải dưới đáy
    yl = H - 13
    xx = 16
    for k in chu_giai:
        s += (f'<path d="M{xx},{yl - 4}H{xx + 26}" stroke="{MAU_DONG[k]}" stroke-width="6" stroke-linecap="round"/>'
              + _t(xx + 32, yl, TEN_DONG[k], "#aebdcc", 11))
        xx += 44 + 6.2 * len(TEN_DONG[k])
    s += (f'<circle cx="{xx + 6}" cy="{yl - 4}" r="4" fill="#2ee66b"/>' + _t(xx + 14, yl, "cảm biến MQTT", "#aebdcc", 11)
          + f'<circle cx="{xx + 112}" cy="{yl - 4}" r="4" fill="none" stroke="#6b7c8f" stroke-width="1.5"/>'
          + _t(xx + 120, yl, "nhập tay / tính", "#aebdcc", 11))
    return (f'<div class="agvs" style="margin:4px 0 10px">'
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" style="width:100%;height:auto;display:block">'
            f"{_CSS_SD}{s}{body}</svg></div>")


_NEN_TRANG = {"#0e1621": "#ffffff", "#0a111a": "#eef3f8", "#111d2b": "#f3f7fb", "#24364a": "#d5dee8", "#3a4d63": "#8fa1b4", "#0b141f": "#f1f5f9", "#1a2939": "#e9eff5", "#14202e": "#f4f7fa", "#0a121c": "#fbfcfd", "#07101a": "#ffffff", "#0a131e": "#f7f9fc", "#2c3d52": "#c5d0dc", "#0b1a14": "#e9f9ef", "#1f6b44": "#7cc79a", "#1f1608": "#fff6e5", "#a8741a": "#e0a43a", "#0d1826": "#f3f7fb", "#0b1a2e": "#e8f1fb", "#2f5f8f": "#6f9ccc", "#0a2426": "#e6f6f4", "#2f7f7a": "#6cb9b2", "#03070c": "#44515e", "#3b4d63": "#8fa1b4", "#263445": "#c5d0dc", "#ffffff": "#14212e", "#d6e0ea": "#1f2d3a", "#e8eef5": "#2b3a4a", "#c3cfdb": "#44556a", "#9fb3c8": "#6a7f95", "#9fb0c2": "#52657a", "#aebdcc": "#3f5063", "#8a9bb0": "#66788c", "#5f7489": "#6a7f95", "#4a5d72": "#9aaabb", "#6b7c8f": "#7d8fa3", "#8fb3d9": "#3b6fa5", "#c8d3de": "#8496a8", "#8fd3ff": "#2f8fd6", "#8ff0d8": "#1c9c86", "#9fd4ff": "#1971c2", "#7fc8ff": "#1971c2", "#7fb3e6": "#1f5f9e", "#ff9b9b": "#c92a2a", "#ffb020": "#e67700", "#ffd27a": "#b8650a", "#ff4d4d": "#e03131", "#2ee66b": "#2f9e44", "#e8f4ff": "#8fb8de", "#ffd9f3": "#e599c7", "#ffb3ea": "#c2255c", "#ff9fe6": "#c2255c", "#ff5f5f": "#e03131", "#ff7ad9": "#d6336c", "#3ae0a1": "#0ca678", "#ff9a3c": "#f76707", "#ffcd3c": "#f0a400", "#58b8ff": "#1c7ed6"}


def _doi_nen(html, nen):
    """Đổi bảng màu sơ đồ sang nền trắng (mặc định) – giữ nguyên bố cục, chỉ thay mã màu."""
    if nen != "trang":
        return html
    import re as _re
    return _re.sub(r"#[0-9a-fA-F]{6}\b", lambda m: _NEN_TRANG.get(m.group(0).lower(), m.group(0)), html)


def so_do_ghep_tang(fl_L, fl_H, L, Hs, G_L, G_H, used, nguon, kq):
    """Sơ đồ hoạt động hệ thống lạnh ghép tầng: 2 vòng tuần hoàn, TB ngưng tụ – bay hơi, bình giãn nở."""
    H_ = "h (kJ/kg)"
    p1, p2, p3, p4 = L["hut"], L["day"], L["long"], L["tl"]
    p5, p6, p7, p8 = Hs["hut"], Hs["day"], Hs["long"], Hs["tl"]
    p1p, p3p, p5p, p7p = L["hbh"], L["lbh"], Hs["hbh"], Hs["lbh"]
    p2p = get_point(fl_L, p2["P (bar)"], 'Q', 1, "2'")
    p6p = get_point(fl_H, p6["P (bar)"], 'Q', 1, "6'")
    t0L, tkL, t0H, tkH = p1p["T (°C)"], p3p["T (°C)"], p5p["T (°C)"], p7p["T (°C)"]
    SHL, SHH = p1["T (°C)"] - t0L, p5["T (°C)"] - t0H
    dt = tkL - t0H
    cb = lambda k: k in used
    cw = []
    if SHL < 3:
        cw.append(f"SH tầng thấp {_so(SHL)} K – nguy cơ ngập lỏng")
    if SHH < 3:
        cw.append(f"SH tầng cao {_so(SHH)} K – nguy cơ ngập lỏng")
    if dt < 2:
        cw.append(f"Δt TB ghép tầng {_so(dt)} K quá nhỏ")
    elif dt > 10:
        cw.append(f"Δt TB ghép tầng {_so(dt)} K lớn – bám bẩn / thiếu gas?")
    if p6["T (°C)"] > _tdmax(fl_H, 120) or p2["T (°C)"] > _tdmax(fl_L, 120):
        cw.append("T đẩy quá cao")
    vv = lambda q: q["v (m3/kg)"]
    ref = max(G_L * vv(p1), G_L * vv(p2), G_L * vv(p4), G_H * vv(p5), G_H * vv(p6), G_H * vv(p8))
    tc = lambda G, q: _toc(G, vv(q), ref)
    W, H = 1240, 740
    s = ""
    # ---- thiết bị ngưng tụ – bay hơi ----
    s += '<rect x="496" y="196" width="208" height="308" rx="10" fill="#0d1826" stroke="#9fb3c8" stroke-width="2"/>'
    hx_l, vao_l, ra_l = _dan(512, 252, 76, 200, [
        (p2[H_] - p2p[H_], MAU_DONG["hoi_cao"], None, "2'"),
        (p2p[H_] - p3p[H_], MAU_DONG["ngung"], None, "3'"),
        (p3p[H_] - p3[H_], MAU_DONG["long"], None, None)], 1, 3, tc(G_L, p2p), doc=True)
    hx_h, vao_h, ra_h = _dan(612, 252, 76, 200, [
        (p5p[H_] - p8[H_], MAU_DONG["am"], None, "5'"),
        (p5[H_] - p5p[H_], MAU_DONG["hoi_ha"], None, None)], -1, 3, tc(G_H, p8), doc=True)
    s += _t(600, 216, "TB NGƯNG TỤ", "#ffffff", 11, "middle", True) + _t(600, 230, "– BAY HƠI", "#ffffff", 11, "middle", True)
    for i, yy in enumerate((300, 350, 400)):
        s += (f'<path d="M591,{yy}H609" stroke="#ffb020" stroke-width="2.5" class="nhiet" '
              f'style="animation:agvs_d 1s linear infinite;stroke-dasharray:6 6;animation-delay:{-0.3 * i:.1f}s"/>'
              f'<path d="M604,{yy - 4}L610,{yy}L604,{yy + 4}" fill="none" stroke="#ffb020" stroke-width="2"/>')
    s += _t(600, 482, f"Q = {_so(kq['Q_cas'], 2)} kW", "#ffb020", 11, "middle", True)
    s += _t(600, 496, f"Δt = {_so(dt)} K", "#ffd27a", 10.5, "middle")
    # ---- vòng tầng thấp ----
    s += _ong_pt(f"M150,284V176H550V{vao_l[1]}", fl_L, p2, "cao", tc(G_L, p2))
    s += _ong_pt(f"M550,{ra_l[1]}V522", fl_L, p3, "cao", tc(G_L, p3))
    db, vao_b, ra_b = _dan(230, 600, 290, 78, [
        (p1p[H_] - p4[H_], MAU_DONG["am"], ("Sôi 4→1'", "Sôi"), "1'"),
        (p1[H_] - p1p[H_], MAU_DONG["hoi_ha"], ("Quá nhiệt", "QN"), None)], -1, 4, tc(G_L, p4))
    s += _ong_pt(f"M550,548V{vao_b[1]}H{vao_b[0]}", fl_L, p4, "ha", tc(G_L, p4))
    s += _ong_pt(f"M{ra_b[0]},{ra_b[1]}H60V330H104", fl_L, p1, "ha", tc(G_L, p1), ep="am" if SHL < 1 else None)
    s += hx_l + db
    s += _t(230, 704, f"DÀN BAY HƠI TẦNG THẤP · t0 = {_so(t0L)} °C · Q0 = {_so(kq['Q0'], 2)} kW", "#9fd4ff", 12, "start", True)
    s += _gio([(x, 562, x, 590) for x in range(300, 520, 50)], "#c8d3de")
    s += _van(550, 535, "TL thấp", doc=True, a="start", dx=28, dy=4)
    # bình giãn nở
    s += '<path d="M60,470H92" stroke="#9fb3c8" stroke-width="3"/>'
    s += _binh(92, 430, 36, 84, 0.0)
    s += _t(110, 530, "Bình", "#c3cfdb", 11, "middle") + _t(110, 544, "giãn nở", "#c3cfdb", 11, "middle")
    # ---- vòng tầng cao ----
    s += _ong_pt(f"M650,{ra_h[1]}V176H720V330H752", fl_H, p5, "ha", tc(G_H, p5), ep="am" if SHH < 1 else None)
    dn, vao_n, ra_n = _dan(840, 96, 320, 78, [
        (p6[H_] - p6p[H_], MAU_DONG["hoi_cao"], ("Làm mát hơi", "LM"), "6'"),
        (p6p[H_] - p7p[H_], MAU_DONG["ngung"], ("Ngưng tụ 6'→7'", "NT"), "7'"),
        (p7p[H_] - p7[H_], MAU_DONG["long"], ("Quá lạnh", "QL"), None)], 1, 4, tc(G_H, p6p))
    s += _ong_pt(f"M800,284V{vao_n[1]}H{vao_n[0]}", fl_H, p6, "cao", tc(G_H, p6))
    s += _ong_pt(f"M{ra_n[0]},{ra_n[1]}H1200V540H914", fl_H, p7, "cao", tc(G_H, p7))
    s += _ong_pt(f"M886,540H650V{vao_h[1]}", fl_H, p8, "ha", tc(G_H, p8))
    s += hx_h + dn
    s += _quat(950, 68, 19) + _quat(1070, 68, 19)
    s += _t(828, 72, "DÀN NGƯNG TỤ TẦNG CAO", "#ffffff", 13, "end", True)
    s += _t(828, 88, f"tk = {_so(tkH)} °C · Qk = {_so(kq['Qk'], 2)} kW", "#ff9b9b", 11.5, "end")
    s += _gio([(x, 208, x, 182) for x in range(900, 1150, 50)], "#c8d3de")
    s += _van(900, 540, "TL cao", dy=-28)
    # ---- máy nén ----
    s += _may_nen(150, 330, 46, "MN TẦNG THẤP", f"π = {_so(kq['pi_L'], 2)} · N = {_so(kq['N_L'], 2)} kW",
                  canh_bao=(SHL < 1 or p2["T (°C)"] > _tdmax(fl_L, 120)))
    s += _may_nen(800, 330, 46, "MN TẦNG CAO", f"π = {_so(kq['pi_H'], 2)} · N = {_so(kq['N_H'], 2)} kW",
                  canh_bao=(SHH < 1 or p6["T (°C)"] > _tdmax(fl_H, 120)))
    # ---- cảm biến ----
    s += _cb(14, 226, "Pk thấp", f"{_so(p2['P (bar)'], 2)} bar", cb("P_ngung_thap"), khoa="P_ngung_thap")
    s += _cb(14, 250, "T đẩy", f"{_so(p2['T (°C)'])} °C", cb("T_day_thap"), khoa="T_day_thap")
    s += _cb(74, 590, "P0 thấp", f"{_so(p1['P (bar)'], 2)} bar", cb("P_bayhoi_thap"), khoa="P_bayhoi_thap")
    s += _cb(74, 614, "T hút", f"{_so(p1['T (°C)'])} °C", cb("T_hut_thap"), khoa="T_hut_thap")
    s += _cb(538, 512, "T lỏng", f"{_so(p3['T (°C)'])} °C", cb("T_long_thap"), a="end", khoa="T_long_thap")
    s += _cb(712, 456, "P0 cao", f"{_so(p5['P (bar)'], 2)} bar", cb("P_bayhoi_cao"), khoa="P_bayhoi_cao")
    s += _cb(712, 480, "T hút", f"{_so(p5['T (°C)'])} °C", cb("T_hut_cao"), khoa="T_hut_cao")
    s += _cb(788, 132, "Pk cao", f"{_so(p6['P (bar)'], 2)} bar", cb("P_ngung_cao"), a="end", khoa="P_ngung_cao")
    s += _cb(788, 156, "T đẩy", f"{_so(p6['T (°C)'])} °C", cb("T_day_cao"), a="end", khoa="T_day_cao")
    s += _cb(1188, 376, "T lỏng", f"{_so(p7['T (°C)'])} °C", cb("T_long_cao"), a="end", khoa="T_long_cao")
    # ---- điểm nút ----
    s += (_nut(60, 400, "1", p1) + _nut(150, 214, "2", p2) + _nut(550, 486, "3", p3) + _nut(550, 590, "4", p4)
          + _nut(720, 290, "5", p5) + _nut(800, 236, "6", p6) + _nut(1200, 470, "7", p7) + _nut(760, 540, "8", p8))
    # ---- đồng hồ, bảng, trạng thái ----
    s += _dong_ho(300, 268, 44, p1["P (bar)"], "P0 THẤP", MAU_DONG["am"], t0L)
    s += _dong_ho(420, 268, 44, p2["P (bar)"], "Pk THẤP", MAU_DONG["hoi_cao"], tkL)
    s += _dong_ho(950, 282, 44, p5["P (bar)"], "P0 CAO", MAU_DONG["am"], t0H)
    s += _dong_ho(1070, 282, 44, p6["P (bar)"], "Pk CAO", MAU_DONG["hoi_cao"], tkH)
    s += _bang(210, 368, 230, f"TẦNG THẤP · {fl_L}", [
        ("Lưu lượng G", f"{_so(G_L, 4)} kg/s"), ("Công nén N", f"{_so(kq['N_L'], 2)} kW"),
        ("Tỷ số nén π", _so(kq["pi_L"], 2)), ("Quá nhiệt hút", f"{_so(SHL)} K", "#ffb020" if SHL < 3 else "#ffffff"),
        ("ε tầng thấp", _so(kq["eps_L"], 2))], "#7fc8ff")
    s += _bang(880, 390, 290, f"TẦNG CAO · {fl_H}", [
        ("Lưu lượng G", f"{_so(G_H, 4)} kg/s"), ("Công nén N", f"{_so(kq['N_H'], 2)} kW"),
        ("Tỷ số nén π", _so(kq["pi_H"], 2)), ("Quá nhiệt hút", f"{_so(SHH)} K", "#ffb020" if SHH < 3 else "#ffffff")],
        "#ff9b9b")
    s += _bang(720, 572, 230, "TOÀN HỆ THỐNG", [
        ("Q0 / N tổng", f"{_so(kq['Q0'], 2)} / {_so(kq['N_L'] + kq['N_H'], 2)} kW"),
        ("Hệ số lạnh ε", _so(kq["eps"], 2)), ("Nhiệt thải Qk", f"{_so(kq['Qk'], 2)} kW")], "#ffffff")
    s += _trang_thai(966, 572, 262, cw, 3)
    return _khung(W, H, f"MÔ PHỎNG HOẠT ĐỘNG – HỆ THỐNG LẠNH GHÉP TẦNG · {fl_L} / {fl_H}", nguon, s)


LOW_FLUIDS = ['R23', 'R744', 'R170', 'R1150', 'R404A']
HIGH_FLUIDS = ['R404A', 'R507A', 'R134a', 'R290', 'R717', 'R1270']
# Giá trị mặc định theo môi chất tầng thấp: (t0 thấp, tk thấp, môi chất tầng cao, t0 cao, tk cao)
# R404A tầng thấp: mô hình thực hành ghép tầng R404A / R290, máy nén kín 1 HP, t0 ≈ −40 °C
LOW_DEFAULTS = {'R404A': (-40.0, -5.0, 'R290', -10.0, 40.0)}
LOW_DEFAULT = (-80.0, -30.0, 'R404A', -35.0, 40.0)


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
PHIEN_BAN = "1.3"
LOGO = Path(__file__).resolve().parent / "logo_truong.png"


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


def sidebar_brand(ten_ung_dung):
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

agvc_header('Đồ thị lgP-h: Hệ thống lạnh ghép tầng (cascade)',
            'Hệ thống lạnh ghép tầng (cascade): hai vòng tuần hoàn, hai môi chất trên đồ thị lgP-h, thiết bị ngưng tụ – bay hơi; công thức tính toán nhiệt; dữ liệu nhập tay hoặc đo thực tế qua MQTT – HiveMQ.')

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
                        help="R744 (CO2) chỉ dùng được với t0 ≥ −56 °C (điểm ba). "
                             "R404A: t0 ≈ −30 ÷ −50 °C (t0 ≥ −72 °C), thường ghép với R290 tầng cao.")
    d_t0L, d_tkL, d_flH, d_t0H, d_tkH = LOW_DEFAULTS.get(fl_L, LOW_DEFAULT)
    t0L = st.number_input("t0 tầng thấp – nhiệt độ bay hơi (°C)", value=d_t0L, step=1.0, key=f"t0L_{fl_L}")
    tkL = st.number_input("tk tầng thấp – nhiệt độ ngưng tụ (°C)", value=d_tkL, step=1.0, key=f"tkL_{fl_L}")
    shL = st.number_input("Quá nhiệt hơi hút tầng thấp (K)", value=10.0, min_value=0.0, step=1.0)
    scL = st.number_input("Quá lạnh lỏng tầng thấp (K)", value=3.0, min_value=0.0, step=1.0)

    st.header("🔴 Tầng cao")
    fl_H = st.selectbox("Môi chất tầng cao", HIGH_FLUIDS, index=HIGH_FLUIDS.index(d_flH), key=f"flH_{fl_L}")
    t0H = st.number_input("t0 tầng cao – nhiệt độ bay hơi (°C)", value=d_t0H, step=1.0, key=f"t0H_{fl_L}")
    tkH = st.number_input("tk tầng cao – nhiệt độ ngưng tụ (°C)", value=d_tkH, step=1.0, key=f"tkH_{fl_L}")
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
    nen_sd = st.radio("Nền sơ đồ mô phỏng", ["trang", "den"], horizontal=True, key="nen_so_do",
                      format_func=lambda v: "⬜ Trắng" if v == "trang" else "⬛ Đen")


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


def _y_tang_thap(fl):
    """Đoạn nguyên lý về bình giãn nở và phạm vi ứng dụng – theo môi chất tầng thấp."""
    if fl == "R404A":
        p35 = psat(fl, 35, 0)
        return (f"- **Bình giãn nở** tầng thấp R404A: tới hạn 72 °C – khi dừng máy ở 35 °C áp suất cân bằng ≈ "
                f"{p35:.1f} bar (tuyệt đối), chưa vượt tới hạn; bình giãn nở **không bắt buộc**, dùng để hạ áp suất "
                f"dừng máy khi phía hạ áp – máy nén tầng thấp có áp suất cho phép thấp.\n"
                f"- Ứng dụng: ghép tầng **R404A / R290** cho t0 = **−30 ÷ −50 °C** (kho cấp đông sâu, mô hình thực hành "
                f"máy nén kín 1 HP, t0 ≈ −40 °C); so với một cấp R404A: tỷ số nén mỗi tầng nhỏ, nhiệt độ đẩy thấp, "
                f"dùng máy nén thông dụng; R404A không xuống được −70 ÷ −100 °C (áp suất bay hơi < khí quyển).")
    return ("- **Bình giãn nở** nối với tầng thấp: khi dừng máy, môi chất tầng thấp nóng lên tới nhiệt độ môi trường "
            "(trên nhiệt độ tới hạn), bình giãn nở giữ áp suất không vượt giới hạn.\n"
            "- Ưu điểm: mỗi môi chất làm việc trong vùng nhiệt độ phù hợp; tầng thấp có áp suất bay hơi > khí quyển, "
            "thể tích riêng nhỏ, đạt t0 = −70 ÷ −100 °C.")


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
    history, used, last_time = [], [], None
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

    st.subheader("🧭 Sơ đồ mô phỏng hoạt động hệ thống lạnh ghép tầng")
    st.markdown(_doi_nen(so_do_ghep_tang(fl_L, fl_H, L, Hs, G_L, G_H, used, _nguon(live, last_time, ""), dict(Q0=Q0_in, Q_cas=Q_cas, Qk=Qk, N_L=N_L, N_H=N_H, eps=eps, eps_L=eps_L, pi_L=pi_L, pi_H=pi_H)), nen_sd), unsafe_allow_html=True)
    st.caption("Sơ đồ vẽ lại theo dữ liệu nhập tay hoặc dữ liệu MQTT (mỗi lần làm mới). Màu ống: trạng thái môi chất; vạch trắng chạy theo chiều dòng, nhanh khi lưu lượng thể tích lớn; vùng màu trong dàn tỉ lệ với độ biến đổi entanpi (làm mát hơi – ngưng tụ – quá lạnh, sôi – quá nhiệt); thẻ ● xanh: giá trị nhận từ cảm biến MQTT. Rê chuột vào điểm nút hoặc thẻ cảm biến để xem chi tiết.")
    with st.expander("📖 Nguyên lý làm việc", expanded=False):
        st.markdown(f"""
**Nguyên lý làm việc** – hai vòng tuần hoàn **độc lập**, hai môi chất khác nhau ({fl_L} / {fl_H}):
- **Tầng thấp ({fl_L}):** 1 → 2 nén; **2 → 3** ngưng tụ trong **TB ngưng tụ – bay hơi**, thải nhiệt cho tầng cao; 3 → 4 tiết lưu; **4 → 1** bay hơi trong dàn lạnh, thu nhiệt buồng lạnh ở t0 rất thấp.
- **Tầng cao ({fl_H}):** 5 → 6 nén; 6 → 7 ngưng tụ, thải nhiệt ra môi trường; 7 → 8 tiết lưu; **8 → 5** bay hơi trong TB ngưng tụ – bay hơi, nhận nhiệt ngưng tụ của tầng thấp.
- Điều kiện ghép tầng: **tk tầng thấp = t0 tầng cao + Δt** (Δt ≈ 3 ÷ 5 K).
{_y_tang_thap(fl_L)}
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
