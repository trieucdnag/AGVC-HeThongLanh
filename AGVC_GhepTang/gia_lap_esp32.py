# -*- coding: utf-8 -*-
"""
Giả lập ESP32 gửi thông số hệ thống lạnh lên MQTT (dùng để chạy thử khi chưa có phần cứng).
Cách chạy:  python gia_lap_esp32.py                      (broker mặc định trong config.json)
            python gia_lap_esp32.py --host 192.168.1.10   (Mosquitto nội bộ)
Áp suất gửi dạng bar tuyệt đối, hệ thống ghép tầng R23 / R404A.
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
        data = {   # R23 / R404A: t0 thấp ≈ -80 °C, tk thấp ≈ -30 °C, t0 cao ≈ -35 °C, tk cao ≈ 40 °C (bar tuyệt đối)
            "P_bayhoi_thap": round(1.14 + 0.05 * w + random.gauss(0, 0.01), 3),
            "P_ngung_thap": round(10.1 + 0.3 * w + random.gauss(0, 0.03), 2),
            "T_hut_thap": round(-70.0 + 2.0 * w + random.gauss(0, 0.2), 1),
            "T_day_thap": round(55.0 + 3.0 * w + random.gauss(0, 0.3), 1),
            "T_long_thap": round(-33.0 + 0.8 * w + random.gauss(0, 0.2), 1),
            "P_bayhoi_cao": round(1.64 + 0.06 * w + random.gauss(0, 0.01), 3),
            "P_ngung_cao": round(18.3 + 0.6 * w + random.gauss(0, 0.05), 2),
            "T_hut_cao": round(-27.0 + 1.5 * w + random.gauss(0, 0.2), 1),
            "T_day_cao": round(75.0 + 3.0 * w + random.gauss(0, 0.3), 1),
            "T_long_cao": round(36.0 + 1.0 * w + random.gauss(0, 0.2), 1),
        }
        c.publish(a.topic, json.dumps(data))
        print(data)
        time.sleep(a.chu_ky)
except KeyboardInterrupt:
    c.loop_stop()
    c.disconnect()
