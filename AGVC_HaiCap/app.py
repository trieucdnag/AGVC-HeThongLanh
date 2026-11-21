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


def so_do_hai_cap(fluid, P, G1, G3, used, nguon, kq):
    """Sơ đồ hoạt động hệ thống lạnh hai cấp nén, bình trung gian có ống xoắn."""
    H_ = "h (kJ/kg)"
    p1, p2, p3, p4, p5, p6, p7, p8 = (P[k] for k in ("p1", "p2", "p3", "p4", "p5", "p6", "p7", "p8"))
    p1p, p4p, p5p = P["p1p"], P["p4p"], P["p5p"]
    t0, ttg, tk = p1p["T (°C)"], p3["T (°C)"], p5p["T (°C)"]
    SH = p1["T (°C)"] - t0
    cb = lambda k: k in used
    cw = []
    if SH < 3:
        cw.append(f"SH hút HA {_so(SH)} K – nguy cơ ngập lỏng")
    if p7["T (°C)"] >= p5["T (°C)"] - 0.5:
        cw.append("Ống xoắn không quá lạnh lỏng (mức lỏng TG?)")
    elif p7["T (°C)"] - ttg > 10:
        cw.append(f"T7 cao hơn ttg {_so(p7['T (°C)'] - ttg)} K – ống xoắn kém")
    if abs(kq["ptg"] / kq["ptg_opt"] - 1) > 0.25:
        cw.append(f"Ptg lệch {_so((kq['ptg'] / kq['ptg_opt'] - 1) * 100, 0)} % so với tối ưu")
    if p4["T (°C)"] > _tdmax(fluid, 120) or p2["T (°C)"] > _tdmax(fluid, 120):
        cw.append(f"T đẩy quá cao (> {_tdmax(fluid, 120)} °C)")
    vv = lambda q: q["v (m3/kg)"]
    G6 = max(G3 - G1, 0.0)
    ref = max(G1 * vv(p1), G1 * vv(p2), G3 * vv(p3), G3 * vv(p4), G6 * vv(p6), G1 * vv(p8))
    tc = lambda G, q: _toc(G, vv(q), ref)
    W, H = 1240, 720
    s = ""
    # ---- dàn ngưng ----
    dn, vao_n, ra_n = _dan(380, 96, 420, 78, [
        (p4[H_] - p4p[H_], MAU_DONG["hoi_cao"], ("Làm mát hơi", "LM"), "4'"),
        (p4p[H_] - p5p[H_], MAU_DONG["ngung"], ("Ngưng tụ 4'→5'", "NT"), "5'"),
        (p5p[H_] - p5[H_], MAU_DONG["long"], ("Quá lạnh", "QL"), None)], 1, 4, tc(G3, p4p))
    s += _quat(520, 68, 19) + _quat(660, 68, 19)
    s += _t(830, 76, "DÀN NGƯNG TỤ", "#ffffff", 13, "start", True)
    s += _t(830, 92, f"tk = {_so(tk)} °C · Qk = {_so(kq['Qk'], 2)} kW", "#ff9b9b", 11.5)
    s += _gio([(x, 208, x, 182) for x in range(560, 790, 44)], "#c8d3de")
    # ---- đường ống vòng cao áp ----
    s += _ong_pt(f"M150,216V126H{vao_n[0]}", fluid, p4, "cao", tc(G3, p4))
    s += _ong_pt(f"M{ra_n[0]},{ra_n[1]}H1040V300", fluid, p5, "cao", tc(G3, p5))
    s += _ong_pt("M1040,300H914", fluid, p5, "cao", tc(G6, p5))
    s += _ong_pt("M886,300H700", fluid, p6, "tg", tc(G6, p6))
    s += _ong_pt("M1040,300V412H700", fluid, p5, "cao", tc(G1, p5))
    s += '<circle cx="1040" cy="300" r="5" fill="#ffffff"/>'
    s += _ong_pt("M650,250V232H260V260H196", fluid, p3, "tg", tc(G3, p3))
    # ---- vòng hạ áp ----
    s += _ong_pt("M700,460H1000V630H893", fluid, p7, "cao", tc(G1, p7))
    db, vao_b, ra_b = _dan(380, 600, 420, 78, [
        (p1p[H_] - p8[H_], MAU_DONG["am"], ("Sôi 8→1'", "Sôi"), "1'"),
        (p1[H_] - p1p[H_], MAU_DONG["hoi_ha"], ("Quá nhiệt", "QN"), None)], -1, 4, tc(G1, p8))
    s += _ong_pt(f"M867,630H{vao_b[0]}", fluid, p8, "ha", tc(G1, p8))
    s += _ong_pt(f"M{ra_b[0]},{ra_b[1]}H60V520H104", fluid, p1, "ha", tc(G1, p1), ep="am" if SH < 1 else None)
    s += _ong_pt("M150,476V400H600", fluid, p2, "tg", tc(G1, p2))
    s += dn + db
    s += _t(430, 578, f"DÀN BAY HƠI · t0 = {_so(t0)} °C · Q0 = {_so(kq['Q0'], 2)} kW", "#9fd4ff", 12, "start", True)
    s += _gio([(x, 566, x, 592) for x in range(660, 790, 40)], "#c8d3de")
    # ---- bình trung gian ----
    s += _binh(600, 250, 100, 230, 0.48, mau_long=MAU_DONG["long"])
    s += _ong_pt("M600,400H628V462", fluid, p2, "tg", tc(G1, p2), w=4.5)
    s += "".join(f'<circle cx="{628 + dx}" cy="466" r="{r_}" fill="#ffd9f3" class="bot" '
                 f'style="animation-delay:{-0.33 * i:.2f}s"/>' for i, (dx, r_) in
                 enumerate(((-6, 3), (5, 2.5), (-1, 3.2), (8, 2.2), (-9, 2.6))))
    s += _ong_pt("M700,412H622V424H688V436H622V448H688V460H700", fluid, p5, "cao", tc(G1, p5), w=3.5)
    s += _t(594, 424, "BÌNH TRUNG GIAN", "#ffffff", 12, "end", True)
    s += _t(594, 440, f"Ptg = {_so(kq['ptg'], 2)} bar · ttg = {_so(ttg)} °C", "#ffb3ea", 11, "end")
    s += _t(594, 455, "ống xoắn ngập lỏng: 5 → 7", "#c3cfdb", 11, "end")
    s += _van(900, 300, "TL phụ", dy=-30) + _van(880, 630, "TL chính", dy=-28)
    # ---- máy nén ----
    s += _may_nen(150, 260, 44, "MN CAO ÁP", f"π2 = {_so(kq['pi2'], 2)} · N2 = {_so(kq['N2'], 2)} kW",
                  canh_bao=p4["T (°C)"] > _tdmax(fluid, 120))
    s += _may_nen(150, 520, 44, "MN HẠ ÁP", f"π1 = {_so(kq['pi1'], 2)} · N1 = {_so(kq['N1'], 2)} kW",
                  canh_bao=(SH < 1 or p2["T (°C)"] > _tdmax(fluid, 120)))
    # ---- cảm biến ----
    s += _cb(168, 160, "Pk", f"{_so(p4['P (bar)'], 2)} bar", cb("P_ngungtu"), khoa="P_ngungtu")
    s += _cb(168, 184, "T đẩy CA", f"{_so(p4['T (°C)'])} °C", cb("T_day_cao"), khoa="T_day_cao")
    s += _cb(712, 266, "Ptg", f"{_so(p3['P (bar)'], 2)} bar", cb("P_trunggian"), khoa="P_trunggian")
    s += _cb(170, 428, "T đẩy HA", f"{_so(p2['T (°C)'])} °C", cb("T_day_ha"), khoa="T_day_ha")
    s += _cb(80, 660, "P0", f"{_so(p1['P (bar)'], 3)} bar", cb("P_bayhoi"), khoa="P_bayhoi")
    s += _cb(80, 684, "T hút HA", f"{_so(p1['T (°C)'])} °C", cb("T_hut_ha"), khoa="T_hut_ha")
    s += _cb(1052, 204, "T lỏng NT", f"{_so(p5['T (°C)'])} °C", cb("T_long_ngung"), khoa="T_long_ngung")
    s += _cb(712, 448, "T7 ống xoắn", f"{_so(p7['T (°C)'])} °C", cb("T_long_xoan"), khoa="T_long_xoan")
    # ---- điểm nút ----
    s += (_nut(60, 580, "1", p1) + _nut(150, 440, "2", p2) + _nut(420, 232, "3", p3) + _nut(150, 170, "4", p4)
          + _nut(1040, 250, "5", p5) + _nut(800, 300, "6", p6) + _nut(900, 460, "7", p7) + _nut(830, 630, "8", p8))
    # ---- đồng hồ, bảng, trạng thái ----
    s += _dong_ho(320, 318, 46, p1["P (bar)"], "P0 – HÚT HA", MAU_DONG["am"], t0)
    s += _dong_ho(430, 318, 46, p3["P (bar)"], "Ptg", MAU_DONG["hoi_tg"], ttg)
    s += _dong_ho(540, 318, 46, p4["P (bar)"], "Pk – ĐẨY CA", MAU_DONG["hoi_cao"], tk)
    s += _bang(1056, 236, 172, "CHỈ SỐ VẬN HÀNH", [
        ("Q0", f"{_so(kq['Q0'], 2)} kW"), ("N1 + N2", f"{_so(kq['N1'] + kq['N2'], 2)} kW"),
        ("Qk", f"{_so(kq['Qk'], 2)} kW"), ("ε", _so(kq["eps"], 2)),
        ("G1 hạ áp", f"{_so(G1, 4)} kg/s"), ("G3 cao áp", f"{_so(G3, 4)} kg/s"),
        ("Ptg tối ưu", f"{_so(kq['ptg_opt'], 2)} bar"),
        ("SH hút HA", f"{_so(SH)} K", "#ffb020" if SH < 3 else "#ffffff")])
    s += _trang_thai(712, 478, 272, cw, 2)
    return _khung(W, H, f"MÔ PHỎNG HOẠT ĐỘNG – HỆ THỐNG LẠNH HAI CẤP NÉN, BÌNH TRUNG GIAN CÓ ỐNG XOẮN · {fluid}",
                  nguon, s, ("hoi_cao", "ngung", "long", "hoi_tg", "am", "hoi_ha"))


# =====================================================================
# 4. GIAO DIỆN - XÁC THỰC
# =====================================================================
# ---- Thông tin đơn vị, tác giả (thống nhất cho cả 4 ứng dụng AGVC) ----
TRUONG = "Trường Cao đẳng nghề An Giang"
DON_VI = "Khoa Điện – Bộ môn Điện lạnh"
TAC_GIA = "ThS. Lê Vĩnh Triều"
CHUC_VU = "Trưởng bộ môn Điện lạnh"
PHIEN_BAN = "1.2"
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
    sidebar_brand("Đồ thị lgP-h hệ thống lạnh hai cấp nén")
    if CFG["password"]:
        user_pwd = st.text_input("🔑 Mật khẩu", type="password")
        if user_pwd != CFG["password"]:
            (st.warning if user_pwd == "" else st.error)(
                "Vui lòng nhập mật khẩu ở thanh bên trái." if user_pwd == "" else "Sai mật khẩu!")
            st.stop()

agvc_header('Đồ thị lgP-h: Hệ thống lạnh hai cấp nén – bình trung gian có ống xoắn',
            'Hệ thống lạnh hai cấp nén, bình trung gian có ống xoắn, áp suất trung gian tối ưu trên đồ thị lgP-h; công thức tính toán nhiệt; dữ liệu nhập tay hoặc đo thực tế qua MQTT – HiveMQ.')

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


@st.fragment(run_every=refresh if live else None)
def dashboard():
    v = dict(manual)
    history, used, last_time = [], [], None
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

    st.subheader("🧭 Sơ đồ mô phỏng hoạt động hệ thống lạnh hai cấp nén, bình trung gian có ống xoắn")
    st.markdown(_doi_nen(so_do_hai_cap(fluid, P, G1, G3, used, _nguon(live, last_time, ""), dict(Q0=Q0_in, N1=N1, N2=N2, Qk=Qk, eps=eps, ptg=ptg, ptg_opt=ptg_opt, pi1=pi1, pi2=pi2)), nen_sd), unsafe_allow_html=True)
    st.caption("Sơ đồ vẽ lại theo dữ liệu nhập tay hoặc dữ liệu MQTT (mỗi lần làm mới). Màu ống: trạng thái môi chất; vạch trắng chạy theo chiều dòng, nhanh khi lưu lượng thể tích lớn; vùng màu trong dàn tỉ lệ với độ biến đổi entanpi (làm mát hơi – ngưng tụ – quá lạnh, sôi – quá nhiệt); thẻ ● xanh: giá trị nhận từ cảm biến MQTT. Rê chuột vào điểm nút hoặc thẻ cảm biến để xem chi tiết.")
    with st.expander("📖 Nguyên lý làm việc", expanded=False):
        st.markdown("""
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
