# -*- coding: utf-8 -*-
"""
Giả lập ESP32 gửi thông số hệ thống lạnh lên MQTT (dùng để chạy thử khi chưa có phần cứng).
Cách chạy:  python gia_lap_esp32.py                      (broker mặc định trong config.json)
            python gia_lap_esp32.py --host 192.168.1.10   (Mosquitto nội bộ)
Áp suất gửi dạng bar tuyệt đối, môi chất R717, hệ thống hai cấp nén bình trung gian có ống xoắn.
LƯU Ý: gửi lên đúng topic thật trong config.json – chỉ chạy khi ESP32 đang tắt, hoặc dùng --topic khác.
"""
import argparse
import json
import math
import random
import time
from pathlib import Path

import paho.mqtt.client as mqtt

_f = Path(__file__).parent / "config.json"
if not _f.exists():
    _f = Path(__file__).parent / "config.example.json"
cfg = json.loads(_f.read_text(encoding="utf-8"))["mqtt"]
ap = argparse.ArgumentParser()
ap.add_argument("--host", default=cfg["host"])
ap.add_argument("--port", type=int, default=cfg["port"])
ap.add_argument("--topic", default=cfg["topic"])
ap.add_argument("--user", default=cfg["username"])
ap.add_argument("--password", default=cfg["password"])
ap.add_argument("--tls", action="store_true", default=cfg["tls"])
ap.add_argument("--chu-ky", type=float, default=3.0)
ap.add_argument("--no-tls", action="store_true", help="Tắt TLS (broker Mosquitto nội bộ, cổng 1883)")
a = ap.parse_args()
if a.no_tls:
    a.tls = False

c = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id=f"esp32-sim-{random.randint(0, 9999)}")
if a.user:
    c.username_pw_set(a.user, a.password)
if a.tls:
    try:
        import certifi
        c.tls_set(ca_certs=certifi.where())
    except ImportError:
        c.tls_set()
c.connect(a.host, a.port, 30)
c.loop_start()
print(f"Đang gửi lên {a.host}:{a.port}  topic: {a.topic}  (Ctrl+C để dừng)")

t0 = time.time()
try:
    while True:
        w = math.sin(2 * math.pi * (time.time() - t0) / 360)   # dao động chậm chu kỳ 6 phút
        data = {   # R717, t0 ≈ -40 °C, ttg ≈ -7 °C, tk ≈ 40 °C (bar tuyệt đối)
            "P_bayhoi": round(0.72 + 0.04 * w + random.gauss(0, 0.005), 3),
            "P_trunggian": round(3.34 + 0.12 * w + random.gauss(0, 0.02), 2),
            "P_ngungtu": round(15.5 + 0.6 * w + random.gauss(0, 0.05), 2),
            "T_hut_ha": round(-35.0 + 1.5 * w + random.gauss(0, 0.2), 1),
            "T_day_ha": round(80.0 + 3.0 * w + random.gauss(0, 0.3), 1),
            "T_day_cao": round(120.0 + 4.0 * w + random.gauss(0, 0.4), 1),
            "T_long_ngung": round(36.0 + 1.0 * w + random.gauss(0, 0.2), 1),
            "T_long_xoan": round(-2.5 + 0.8 * w + random.gauss(0, 0.2), 1),
        }
        c.publish(a.topic, json.dumps(data))
        print(data)
        time.sleep(a.chu_ky)
except KeyboardInterrupt:
    c.loop_stop()
    c.disconnect()
