# -*- coding: utf-8 -*-
"""
Giả lập bộ thu thập dữ liệu của mô hình: chạy phần mềm mô phỏng rồi gửi số đo lên MQTT theo đúng khuôn dạng
gói tin của chế độ THỰC TẾ (dùng để chạy thử khi chưa có phần cứng).

    python gia_lap_mo_hinh.py                                  (broker, topic trong config.json)
    python gia_lap_mo_hinh.py --su-co kvc_ket --chu-ky 2       (sự cố KVC kẹt, 2 giây gửi một mẫu)
    python gia_lap_mo_hinh.py --host 192.168.1.10 --no-tls     (Mosquitto nội bộ, cổng 1883)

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
from core import tinh_chat as tc          # noqa: E402
from core.mo_phong import CaiDat, mo_phong  # noqa: E402
from core.su_co import SU_CO               # noqa: E402


def _t_long_tu_h(h, t_max):
    lo, hi = -60.0, t_max
    for _ in range(40):
        m = (lo + hi) / 2
        if tc.h_l(m) > h:
            hi = m
        else:
            lo = m
    return (lo + hi) / 2


def goi_tin(g: dict, i: int, T_mt: float, nhieu: float = 0.0) -> dict:
    """Một mẫu kết quả mô phỏng → gói tin JSON theo khóa của mô hình thực (áp suất bar dư)."""
    r = lambda v, n=2: None if v is None else round(v + (random.gauss(0, nhieu) if nhieu else 0), n)  # noqa: E731
    v = lambda k: g[k][i]  # noqa: E731
    on = v("mn") == 1
    d = dict(P1=r(v("P_day")), P2=r(v("P_hut")), P3=r(v("P_mn")), P4=r(v("P_mat")), P5=r(v("P_dong")),
             TT1=r(v("T_kk_d"), 1), TT2=r(v("T_kk_m"), 1), TT12=r(T_mt, 1), TT10=r(v("T_day"), 1),
             FI1=round(v("V_d"), 1), FI2=round(v("V_m"), 1), I=round(v("I"), 2), W=round(v("W"), 3),
             MN=int(on), SV1=int(v("cd_d") in (0, 4)), SV2=int(v("cd_m") in (0, 4)), SV3=v("hg"), QN=v("quat_ngung"), QM=v("quat_m"),
             QD=v("quat_d"), EH=v("dt_d"))
    for s, k3, k5, k7 in (("d", "TT3", "TT5", "TT7"), ("m", "TT4", "TT6", "TT8")):
        Te, SH = v("Te_" + s), v("SH_" + s)
        if on and SH is not None:
            d[k3] = r(Te + SH, 1)
            h6 = v("h_" + s)
            d[k5] = r(tc.t_tu_h_hut(Te, h6), 1) if h6 is not None else d[k3]
            h3b = v("h3b_" + s)
            d[k7] = r(_t_long_tu_h(h3b, v("Tc")), 1) if h3b is not None else None
        else:
            d[k3] = d[k5] = r(v("T_dan_" + s), 1)
    if on:
        d["TT9"] = r(v("T_hut"), 1)
        d["TT11"] = r(v("T_long"), 1)
    return {k: x for k, x in d.items() if x is not None}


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
