# -*- coding: utf-8 -*-
"""
Giả lập bộ thu thập dữ liệu của mô hình: chạy phần mềm mô phỏng rồi gửi số đo lên MQTT theo đúng khuôn dạng
gói tin của chế độ THỰC TẾ (dùng để chạy thử khi chưa có phần cứng).

    python gia_lap_mo_hinh.py                                  (broker, topic trong config.json)
    python gia_lap_mo_hinh.py --su-co kvc_ket --chu-ky 2       (sự cố KVC kẹt, 2 giây gửi một mẫu)
    python gia_lap_mo_hinh.py --host 192.168.1.10 --no-tls     (Mosquitto nội bộ, cổng 1883)

Chạy thử trên một máy, không cần broker: dùng nút «🧪 Chạy giả lập mô hình» ở chế độ Thông số thực tế.

LƯU Ý: chỉ chạy khi bộ thu thập dữ liệu thật đang tắt, hoặc dùng --topic khác.
"""
import argparse
import json
import random
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from core.gia_lap import goi_tin           # noqa: E402,F401  (dùng chung với nút giả lập trong phần mềm)
from core.mo_phong import CaiDat, mo_phong  # noqa: E402
from core.su_co import SU_CO               # noqa: E402


if __name__ == "__main__":
    import paho.mqtt.client as mqtt

    f = HERE / "config.json"
    if not f.exists():
        f = HERE / "config.example.json"
    cfg = json.loads(f.read_text(encoding="utf-8"))["mqtt"]
    ap = argparse.ArgumentParser()
    ap.add_argument("--host", default=cfg["host"])
    ap.add_argument("--port", type=int, default=cfg["port"])
    ap.add_argument("--topic", default=cfg["topic"])
    ap.add_argument("--user", default=cfg["username"])
    ap.add_argument("--password", default=cfg["password"])
    ap.add_argument("--no-tls", action="store_true", help="Tắt TLS (Mosquitto nội bộ, cổng 1883)")
    ap.add_argument("--chu-ky", type=float, default=3.0, help="giây giữa hai gói tin")
    ap.add_argument("--su-co", default="binh_thuong", choices=list(SU_CO))
    ap.add_argument("--gio", type=float, default=4.0, help="số giờ vận hành được mô phỏng rồi phát lại")
    a = ap.parse_args()

    sc = SU_CO[a.su_co]
    cd = CaiDat(thoi_gian=a.gio, khoi_dong="dat", su_co=a.su_co, muc=float(sc.muc.mac_dinh) if sc.muc else 0.0,
                t_su_co=min(1.0, a.gio / 3))
    print(f"Đang mô phỏng {a.gio} giờ ({sc.ten})…")
    g = mo_phong(cd)["ghi"]
    c = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id=f"agvc-dksc-sim-{random.randint(0, 9999)}")
    if a.user:
        c.username_pw_set(a.user, a.password)
    if cfg.get("tls", True) and not a.no_tls:
        try:
            import certifi
            c.tls_set(ca_certs=certifi.where())
        except ImportError:
            c.tls_set()
    c.connect(a.host, a.port, keepalive=30)
    c.loop_start()
    print(f"Gửi {len(g['t'])} mẫu lên {a.host}:{a.port} topic {a.topic}, mỗi {a.chu_ky} s – Ctrl+C để dừng")
    try:
        i = 0
        while True:
            c.publish(a.topic, json.dumps(goi_tin(g, i, cd.T_mt, nhieu=0.05)), qos=0)
            i = (i + 1) % len(g["t"])
            time.sleep(a.chu_ky)
    except KeyboardInterrupt:
        pass
    c.loop_stop()
    c.disconnect()
