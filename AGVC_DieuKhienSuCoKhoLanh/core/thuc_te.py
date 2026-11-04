"""Chế độ THỰC TẾ: nhận số đo của mô hình qua MQTT (HiveMQ Cloud), dựng lại chu trình và trạng thái để hiển thị trên
sơ đồ mô phỏng, so sánh với mô hình chuẩn và gợi ý chẩn đoán sự cố.

Gói tin JSON mô hình gửi lên (một topic, các khóa có thể đổi tên trong config.json → mqtt.keys):
  P1…P5   áp suất (đơn vị chọn trong cấu hình, mặc định bar dư): P1 đẩy, P2 ống hút chung, P3 vào máy nén (sau KVL),
          P4 bay hơi buồng mát (trước KVP), P5 bay hơi buồng đông
  TT1…TT12 nhiệt độ (°C): 1/2 không khí buồng đông/mát, 3/4 ra dàn đông/mát, 5/6 sau HX1/HX2,
          7/8 lỏng trước TXV1/TXV2, 9 hơi hút vào máy nén, 10 đầu đẩy, 11 lỏng ra dàn ngưng, 12 không khí vào dàn ngưng
  FI1, FI2 lưu lượng lỏng nhánh đông / mát (L/h)
  I (A), W (kW) dòng điện, công suất máy nén
  MN, SV1, SV2, SV3, QN, QM, QD, EH trạng thái 0/1: máy nén, van điện từ đông/mát/gas nóng, quạt dàn ngưng,
          quạt dàn mát, quạt dàn đông, điện trở xả đá
"""
from __future__ import annotations

import json
import threading
import uuid
from collections import deque
from datetime import datetime

from . import tinh_chat as tc
from .mo_hinh import (BUONG, HP_NGAT, TD_NGAT, M_KVC_MAX, M_NAP, VaoDan, bar_du, eC_ngung, giai_he, may_nen,
                      ngap_can_cho_kvr)
from .mo_phong import BAO_DONG, BIT, CHE_DO_MA

try:
    import paho.mqtt.client as mqtt
except ImportError:          # chạy được chế độ mô phỏng khi chưa cài paho-mqtt
    mqtt = None

KHOA = {
    "P1": ("Áp suất đẩy", "bar"), "P2": ("Áp suất ống hút chung", "bar"), "P3": ("Áp suất vào máy nén (sau KVL)", "bar"),
    "P4": ("Áp suất bay hơi buồng mát", "bar"), "P5": ("Áp suất bay hơi buồng đông", "bar"),
    "TT1": ("Không khí buồng đông", "°C"), "TT2": ("Không khí buồng mát", "°C"),
    "TT3": ("Hơi ra dàn đông", "°C"), "TT4": ("Hơi ra dàn mát", "°C"),
    "TT5": ("Hơi sau HX1 (đông)", "°C"), "TT6": ("Hơi sau HX2 (mát)", "°C"),
    "TT7": ("Lỏng trước TXV1", "°C"), "TT8": ("Lỏng trước TXV2", "°C"),
    "TT9": ("Hơi hút vào máy nén", "°C"), "TT10": ("Đầu đẩy", "°C"),
    "TT11": ("Lỏng ra dàn ngưng", "°C"), "TT12": ("Không khí vào dàn ngưng", "°C"),
    "FI1": ("Lưu lượng lỏng nhánh đông", "L/h"), "FI2": ("Lưu lượng lỏng nhánh mát", "L/h"),
    "I": ("Dòng điện máy nén", "A"), "W": ("Công suất điện máy nén", "kW"),
    "MN": ("Máy nén chạy", "0/1"), "SV1": ("Van điện từ buồng đông", "0/1"), "SV2": ("Van điện từ buồng mát", "0/1"),
    "SV3": ("Van điện từ gas nóng", "0/1"), "QN": ("Quạt dàn ngưng", "0/1"), "QM": ("Quạt dàn mát", "0/1"),
    "QD": ("Quạt dàn đông", "0/1"), "EH": ("Điện trở xả đá", "0/1"),
}
DON_VI_AP = {
    "bar (dư)": lambda v: v,
    "bar (tuyệt đối)": lambda v: v - 1.01325,
    "MPa (dư)": lambda v: v * 10,
    "kPa (dư)": lambda v: v / 100,
    "psi (dư)": lambda v: v * 0.0689476,
}
MAC_DINH_MQTT = {
    "host": "xxxxxxxx.s1.eu.hivemq.cloud", "port": 8883, "tls": True, "websocket": False,
    "username": "", "password": "", "topic": "AGVC/DKSC/data", "pressure_unit": "bar (dư)", "refresh_s": 5,
    "keys": {k: k for k in KHOA},
}


def _so(v):
    try:
        return float(v) if not isinstance(v, bool) else float(v)
    except (TypeError, ValueError):
        return None


class MqttFeed:
    """Bộ nhận dữ liệu MQTT chạy nền (một kết nối dùng chung cho mọi phiên xem)."""

    def __init__(self, toi_da: int = 7200):
        self.lock = threading.Lock()
        self.client = None
        self.sig = None
        self.status = "Chưa kết nối"
        self.values = {}
        self.last_time = None
        self.history = deque(maxlen=toi_da)
        self.gia_lap = None                  # BoGiaLap khi đang giả lập nội bộ (chưa có dữ liệu MQTT)

    def _on_connect(self, client, userdata, flags, reason_code, properties):
        if reason_code.is_failure:
            self.status = f"❌ Broker từ chối: {reason_code}"
        else:
            self.status = "✅ Đã kết nối"
            client.subscribe(self.sig[-1])

    def _on_disconnect(self, client, userdata, flags, reason_code, properties):
        self.status = f"⚠️ Mất kết nối ({reason_code}) – đang thử lại…"

    def nhan(self, topic: str, text: str, now: datetime | None = None):
        """Xử lý một gói tin (dùng chung cho on_message và chạy thử)."""
        new = {}
        try:
            data = json.loads(text)
            if isinstance(data, dict):
                new = {k: f for k, v in data.items() if (f := _so(v)) is not None}
            elif _so(data) is not None:
                new = {topic.split("/")[-1]: float(data)}
        except ValueError:
            if _so(text) is not None:
                new = {topic.split("/")[-1]: float(text)}
        if not new:
            return
        now = now or datetime.now()
        with self.lock:
            self.values.update(new)
            self.last_time = now
            self.history.append({"_t": now, **self.values})

    def _on_message(self, client, userdata, msg):
        if self.gia_lap is not None:          # đang giả lập: bỏ qua gói tin thật để không lẫn số liệu
            return
        self.nhan(msg.topic, msg.payload.decode("utf-8", errors="ignore").strip())

    def connect(self, host, port, tls, websocket, username, password, topic):
        sig = (host, int(port), bool(tls), bool(websocket), username, password, topic)
        if sig == self.sig and self.client is not None:
            return
        self.stop()
        self.sig = sig
        with self.lock:
            self.values, self.last_time = {}, None
            self.history.clear()
        if mqtt is None:
            self.status = "❌ Chưa cài thư viện paho-mqtt"
            return
        try:
            c = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id=f"agvc-dksc-{uuid.uuid4().hex[:8]}",
                            transport="websockets" if websocket else "tcp")
            if username:
                c.username_pw_set(username, password)
            if tls:
                try:
                    import certifi
                    c.tls_set(ca_certs=certifi.where())
                except ImportError:
                    c.tls_set()
            if websocket:
                c.ws_set_options(path="/mqtt")
            c.on_connect, c.on_disconnect, c.on_message = self._on_connect, self._on_disconnect, self._on_message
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

    @property
    def dang_gia_lap(self) -> bool:
        return self.gia_lap is not None and self.gia_lap.dang_chay

    def bat_gia_lap(self, bo):
        """Ngắt MQTT, xóa lịch sử rồi chạy bộ giả lập nội bộ (số đo nạp thẳng vào bộ nhận)."""
        self.tat_gia_lap()
        self.stop()
        with self.lock:
            self.values, self.last_time = {}, None
            self.history.clear()
        self.gia_lap = bo.bat_dau()

    def tat_gia_lap(self):
        """Dừng giả lập, xóa số đo giả lập; lần làm mới sau thanh bên tự kết nối lại MQTT."""
        if self.gia_lap is None:
            return
        self.gia_lap.dung()
        self.gia_lap = None
        with self.lock:
            self.values, self.last_time = {}, None
            self.history.clear()

    def xoa(self):
        with self.lock:
            self.history.clear()

    def snapshot(self):
        with self.lock:
            return dict(self.values), self.last_time, list(self.history)


# ---------------------------------------------------------------------------
# Từ số đo → trạng thái chu trình (cùng khóa với kết quả mô phỏng để dùng chung sơ đồ hoạt cảnh)
# ---------------------------------------------------------------------------
def _te(barg):
    return tc.t_sat(max(2.1e4, barg * 1e5 + tc.P_ATM)) if barg is not None else None


def _h_hoi(te, t):
    return tc.h_v(te) + tc.cp_hut(te) * max(0.0, t - te)


def mau_do(raw: dict, keys: dict, don_vi_ap: str, cd) -> dict:
    """Một mẫu đo (khóa JSON đã ánh xạ) → các đại lượng chuẩn hóa; thiếu số đo thì để None."""
    g = {k: _so(raw.get(keys.get(k, k))) for k in KHOA}
    doi = DON_VI_AP.get(don_vi_ap, DON_VI_AP["bar (dư)"])
    for k in ("P1", "P2", "P3", "P4", "P5"):
        if g[k] is not None:
            g[k] = doi(g[k])
    if g["P3"] is None:
        g["P3"] = g["P2"]
    if g["P2"] is None:
        g["P2"] = g["P3"]
    if g["MN"] is None:                   # không có tín hiệu trạng thái: suy từ dòng điện / chênh áp
        if g["I"] is not None:
            g["MN"] = 1.0 if g["I"] > 0.4 else 0.0
        elif g["P1"] is not None and g["P2"] is not None:
            g["MN"] = 1.0 if g["P1"] - g["P2"] > 4 else 0.0
    for k in ("SV1", "SV2"):
        if g[k] is None:
            g[k] = 1.0 if (g["FI1" if k == "SV1" else "FI2"] or 0) > 0.5 else 0.0
    for k in ("SV3", "QN", "QM", "QD", "EH"):
        if g[k] is None:
            g[k] = {"QN": g["MN"], "QM": 1.0, "QD": 1.0}.get(k, 0.0)
    return g


def dung_lai(history: list, keys: dict, don_vi_ap: str, cd) -> dict:
    """Lịch sử gói tin MQTT → kết quả dạng mo_phong() (ghi, su_kien, thong_ke) để vẽ sơ đồ, đồ thị."""
    ghi, su_kien = {}, []
    if not history:
        return dict(ghi=ghi, su_kien=su_kien, thong_ke={}, kc_ghi=5, cai_dat=cd, DT=5, mau=[])
    t0 = history[0]["_t"]
    truoc = {}
    kd = 0
    E = Q = 0.0
    t_truoc = None
    mau = []
    last = dict(TT1=cd.dong_dat, TT2=cd.mat_dat, TT12=cd.T_mt)

    def add(k, v):
        ghi.setdefault(k, []).append(v)

    for row in history:
        t = (row["_t"] - t0).total_seconds()
        g = mau_do(row, keys, don_vi_ap, cd)
        for k in ("TT1", "TT2", "TT12"):          # giữ giá trị cuối để đồ thị không đứt
            if g[k] is None:
                g[k] = last[k]
            last[k] = g[k]
        mau.append(g)
        on = (g["MN"] or 0) >= 0.5 and g["P1"] is not None and g["P3"] is not None
        Tc = _te(g["P1"]) if g["P1"] is not None else cd.T_mt
        Te_hut = _te(g["P2"]) if g["P2"] is not None else (g["TT1"] or cd.dong_dat) - 8
        Te_mn = _te(g["P3"]) if g["P3"] is not None else Te_hut
        Te_m = _te(g["P4"]) if g["P4"] is not None else max(Te_hut, cd.te_kvp)
        Te_d = _te(g["P5"]) if g["P5"] is not None else Te_hut + 1
        t_long = g["TT11"] if g["TT11"] is not None else Tc - 2
        rho_l = tc.rho_l(min(t_long, Tc))
        h3 = tc.h_l(min(t_long, Tc))
        T_hut = g["TT9"] if g["TT9"] is not None else Te_mn + 10
        T2 = g["TT10"]
        res = {}
        for s, i, van, fi, t5k, t6k, t3k, te in (("m", "mat", "SV2", "FI2", "TT4", "TT6", "TT8", Te_m),
                                                   ("d", "dong", "SV1", "FI1", "TT3", "TT5", "TT7", Te_d)):
            V = g[fi] or 0.0
            m = V * rho_l / 3.6e6 if on else 0.0
            t5 = g[t5k] if g[t5k] is not None else te + cd.sh_txv + 1
            t6 = g[t6k] if g[t6k] is not None else t5
            t3b = g[t3k] if g[t3k] is not None else t_long
            h5, h6, h3b = _h_hoi(te, t5), _h_hoi(te, t6), tc.h_l(min(t3b, Tc))
            res[s] = dict(m=m, V=V if on else 0.0, Q=m * max(0.0, h5 - h3b), SH=t5 - te, h5=h5, h6=h6, h3b=h3b,
                          qhx=max(0.0, h6 - h5), van=int((g[van] or 0) >= 0.5), Te=te)
        m_dan = res["m"]["m"] + res["d"]["m"]
        h_dan = (res["m"]["m"] * res["m"]["h6"] + res["d"]["m"] * res["d"]["h6"]) / m_dan if m_dan > 1e-7 else None
        m_bp = m_inj = 0.0
        W = g["W"]
        h1 = h2 = None
        m_mn = 0.0
        if on:
            mn = may_nen(Te_mn, Tc, T_hut)
            m_mn = mn["m"]
            h1 = _h_hoi(Te_mn, T_hut)
            if T2 is None:
                T2 = tc.t_tu_h_day(Tc, h1 + mn["dh"])
            h2 = tc.h_v(Tc) + tc.cp_day(Tc) * max(0.0, T2 - Tc)
            du = max(0.0, m_mn - m_dan)
            if du > 1e-6:                   # cân bằng khối lượng + năng lượng tại điểm hòa trộn
                hd = h_dan if h_dan is not None else h1
                vp = m_mn * h1 - m_dan * hd - du * h3
                m_bp = min(du, max(0.0, vp / max(h2 - h3, 1.0)))
                m_inj = du - m_bp
            if W is None:
                W = mn["W"]
        W = W if (on and W is not None) else 0.0
        I = g["I"] if g["I"] is not None else (W / (1.732 * 0.40 * 0.80) if W > 0 else 0.0)
        # chế độ từng buồng
        cd_m = CHE_DO_MA["lam_lanh"] if res["m"]["van"] else CHE_DO_MA["dat"]
        if (g["EH"] or 0) >= 0.5 or (g["SV3"] or 0) >= 0.5:
            cd_d = CHE_DO_MA["xa_da"]
        else:
            cd_d = CHE_DO_MA["lam_lanh"] if res["d"]["van"] else CHE_DO_MA["dat"]
        if cd.che_do_buong == "dong":
            cd_m = CHE_DO_MA["tat"]
        if cd.che_do_buong == "mat":
            cd_d = CHE_DO_MA["tat"]
        # báo động theo ngưỡng
        bd = 0
        if g["P1"] is not None and g["P1"] > HP_NGAT:
            bd |= 1 << BIT["HP"]
        if not on and g["P2"] is not None and Te_hut < cd.te_ngat:
            bd |= 1 << BIT["LP"]
        if T2 is not None and T2 > TD_NGAT:
            bd |= 1 << BIT["TD"]
        if on and T2 is not None and T2 > 120:
            bd |= 1 << BIT["T2_CAO"]
        if on and any(res[s]["van"] and res[s]["V"] > 0.5 and res[s]["SH"] < 1.0 for s in "md"):
            bd |= 1 << BIT["NGAP"]
        if g["TT2"] is not None and cd.che_do_buong != "dong" and g["TT2"] > cd.mat_dat + cd.mat_vs + 4:
            bd |= 1 << BIT["MAT_CAO"]
        if g["TT2"] is not None and cd.che_do_buong != "dong" and g["TT2"] < -1:
            bd |= 1 << BIT["MAT_THAP"]
        if g["TT1"] is not None and cd.che_do_buong != "mat" and g["TT1"] > cd.dong_dat + cd.dong_vs + 4 \
                and cd_d != CHE_DO_MA["xa_da"]:
            bd |= 1 << BIT["DONG_CAO"]
        SC = Tc - t_long if on else None
        # ghi
        add("t", t)
        for s in "md":
            r = res[s]
            chay = on and r["V"] > 0.5
            add(f"T_kk_{s}", round(g["TT2" if s == "m" else "TT1"], 2))
            add(f"T_hang_{s}", None)
            add(f"T_dan_{s}", round(r["Te"] + 1.5 if chay else g["TT2" if s == "m" else "TT1"], 1))
            add(f"Te_{s}", round(r["Te"], 1))
            add(f"SH_{s}", round(r["SH"], 1) if chay else None)
            add(f"x_{s}", 1.0 if r["SH"] >= 0.5 else 0.99)
            add(f"Q_{s}", round(r["Q"], 3))
            add(f"m_{s}", round(r["m"], 5))
            add(f"V_{s}", round(r["V"], 1))
            add(f"mo_{s}", None)
            add(f"da_{s}", 0)
            add(f"cd_{s}", cd_m if s == "m" else cd_d)
            add(f"van_{s}", r["van"])
            add(f"quat_{s}", int((g["QM" if s == "m" else "QD"] or 0) >= 0.5))
            add(f"dt_{s}", int(s == "d" and (g["EH"] or 0) >= 0.5))
            add(f"h_{s}", round(r["h6"], 1) if chay else None)
            add(f"h5_{s}", round(r["h5"], 1) if chay else None)
            add(f"h3b_{s}", round(r["h3b"], 1) if chay else None)
            add(f"qhx_{s}", round(r["qhx"], 1) if chay else 0.0)
            add(f"Qhg_{s}", 0.0)
        add("hg", int((g["SV3"] or 0) >= 0.5))
        add("Te_hut", round(Te_hut, 2)); add("Te_mn", round(Te_mn, 2)); add("Tc", round(Tc, 2))
        add("P_hut", round(g["P2"], 3) if g["P2"] is not None else round(bar_du(tc.p_sat(Te_hut)), 3))
        add("P_mn", round(g["P3"], 3) if g["P3"] is not None else round(bar_du(tc.p_sat(Te_mn)), 3))
        add("P_day", round(g["P1"], 3) if g["P1"] is not None else round(bar_du(tc.p_sat(Tc)), 3))
        add("P_mat", round(bar_du(tc.p_sat(Te_m)), 3)); add("P_dong", round(bar_du(tc.p_sat(Te_d)), 3))
        add("T_hut", round(T_hut, 1) if on else None)
        add("T_day", round(T2, 1) if T2 is not None else round(Tc, 1))
        add("T_long", round(t_long, 1) if on else None)
        add("SC", round(SC, 1) if SC is not None else None)
        add("x_vao", 0.0); add("x_hut", 1.0); add("muc_bc", 50); add("ngap", 0.0)
        add("ngap_kvr", 0.3 if (on and g["TT12"] is not None and Tc <= cd.tc_kvr + 1 and g["TT12"] < cd.tc_kvr - 8) else 0.0)
        add("h1", round(h1, 1) if h1 is not None else None)
        add("h2", round(h2, 1) if h2 is not None else None)
        add("h3", round(h3, 1) if on else None)
        add("hdan", round(h_dan, 1) if (on and h_dan is not None) else None)
        add("m", round(m_mn, 5)); add("m_bp", round(m_bp, 5)); add("m_inj", round(m_inj, 5))
        add("kvc", round(100 * m_bp / M_KVC_MAX, 0))
        add("W", round(W, 3)); add("I", round(I, 2))
        add("Q_ngung", round((m_mn - m_bp) * (h2 - h3), 3) if (on and h2 is not None) else 0)
        Ql = res["m"]["Q"] + res["d"]["Q"]
        add("COP", round(Ql / W, 2) if W > 0.05 else None)
        add("quat_ngung", int((g["QN"] or 0) >= 0.5))
        mn_ma = 1 if on else (2 if bd & ((1 << BIT["HP"]) | (1 << BIT["TD"])) else 0)
        add("mn", mn_ma)
        # sự kiện từ thay đổi trạng thái
        if truoc:
            if mn_ma == 1 and truoc["mn"] != 1:
                kd += 1
                su_kien.append((round(t), "Máy nén", "Khởi động (số đo)", "info"))
            elif mn_ma != 1 and truoc["mn"] == 1:
                su_kien.append((round(t), "Máy nén", "Dừng (số đo)", "info"))
            for s, ten in (("m", "Buồng mát"), ("d", "Buồng đông")):
                if res[s]["van"] != truoc["van_" + s]:
                    su_kien.append((round(t), ten, "Van điện từ " + ("MỞ" if res[s]["van"] else "ĐÓNG"), "info"))
            if (cd_d == CHE_DO_MA["xa_da"]) != (truoc["cd_d"] == CHE_DO_MA["xa_da"]):
                su_kien.append((round(t), "Buồng đông", "Bắt đầu xả đá" if cd_d == CHE_DO_MA["xa_da"] else "Kết thúc xả đá",
                                "info"))
            for b, (_, ten_bd) in enumerate(BAO_DONG):
                if bd & (1 << b) and not truoc["bd"] & (1 << b):
                    su_kien.append((round(t), "Báo động", "⚠ " + ten_bd, "alarm"))
        elif mn_ma == 1:
            kd = 1
        truoc = dict(mn=mn_ma, van_m=res["m"]["van"], van_d=res["d"]["van"], cd_d=cd_d, bd=bd)
        add("kd", kd)
        add("bd", bd)
        add("hp", int(bool(bd & (1 << BIT["HP"]))))
        if t_truoc is not None:
            dt = t - t_truoc
            E += W * dt / 3600
            Q += Ql * dt / 3600
        t_truoc = t
    n = len(ghi["t"])
    kc = max(1.0, (ghi["t"][-1] - ghi["t"][0]) / max(1, n - 1)) if n > 1 else 5.0
    tk = dict(E_kwh=E, Q_kwh=Q, COP=Q / E if E > 0 else None, so_kd=kd, E_bp=0.0, buong={})
    return dict(ghi=ghi, su_kien=su_kien, thong_ke=tk, kc_ghi=kc, cai_dat=cd, DT=kc, mau=mau)


# ---------------------------------------------------------------------------
# So sánh với mô hình chuẩn + gợi ý chẩn đoán
# ---------------------------------------------------------------------------
def mo_hinh_chuan(g: dict, cd) -> dict | None:
    """Giải mô hình chuẩn (không sự cố) với điều kiện đo được: nhiệt độ phòng, buồng, trạng thái van."""
    if (g.get("MN") or 0) < 0.5:
        return None
    T_mt = g["TT12"] if g.get("TT12") is not None else cd.T_mt
    vao = {}
    for i, sv, tt, q, hx in (("mat", "SV2", "TT2", "QM", cd.hx_mat), ("dong", "SV1", "TT1", "QD", cd.hx_dong)):
        vao[i] = VaoDan(T_kk=g[tt] if g.get(tt) is not None else (cd.mat_dat if i == "mat" else cd.dong_dat),
                        quat=True, da=0.0, mo_van_dt=(g.get(sv) or 0) >= 0.5, ro_van_dt=0.0, M_du=0.0,
                        sh_tinh=cd.sh_txv, lech_bau=0.0, hx=hx)
    hg = (g.get("SV3") or 0) >= 0.5
    Tc = T_mt + 8
    kq = None
    for _ in range(4):
        kq = giai_he(Tc, T_mt, True, 0.0, vao, M_NAP, 0.0, cd.te_kvp, False, cd.te_kvc, not cd.kvc_bat, cd.te_kvl,
                     0.0, 0.0, cd.phun_long, hg)
        eC = eC_ngung(True, 0.0)
        Tc_moi = T_mt + max(0.0, kq["Q_ngung"]) / max(eC, 1e-3)
        if ngap_can_cho_kvr(kq["Q_ngung"], T_mt, cd.tc_kvr, True, 0.0) > 0:
            Tc_moi = max(Tc_moi, cd.tc_kvr)
        if abs(Tc_moi - Tc) < 0.1:
            break
        Tc = Tc_moi
    return kq


def chan_doan(g: dict, cd, ch="tinh") -> tuple[list, list]:
    """Bảng so sánh đo – chuẩn và danh sách dấu hiệu bất thường (mỗi mục: (mức, nội dung, nguyên nhân có thể)).
    ch: kết quả mô hình chuẩn đã tính sẵn (None: không so sánh), "tinh": tự giải."""
    bang, dau_hieu = [], []
    on = (g.get("MN") or 0) >= 0.5
    Tc = _te(g["P1"]) if g.get("P1") is not None else None
    Te_hut = _te(g["P2"]) if g.get("P2") is not None else None
    Te_mn = _te(g["P3"]) if g.get("P3") is not None else None
    Te_m = _te(g["P4"]) if g.get("P4") is not None else None
    Te_d = _te(g["P5"]) if g.get("P5") is not None else None
    SH_m = g["TT4"] - Te_m if (g.get("TT4") is not None and Te_m is not None) else None
    SH_d = g["TT3"] - Te_d if (g.get("TT3") is not None and Te_d is not None) else None
    SC = Tc - g["TT11"] if (Tc is not None and g.get("TT11") is not None) else None
    if ch == "tinh":
        ch = mo_hinh_chuan(g, cd) if on else None

    def dong(ten, do, chuan, dv, n=1):
        bang.append(dict(ten=ten, do=do, chuan=chuan, dv=dv, n=n,
                         lech=(do - chuan) if (do is not None and chuan is not None) else None))

    T_mt = g.get("TT12") if g.get("TT12") is not None else cd.T_mt
    dong("Nhiệt độ ngưng tụ tk", Tc, ch["Tc"] if ch else None, "°C")
    dong("Bão hòa ống hút chung", Te_hut, ch["Te_hut"] if ch else None, "°C")
    dong("Bão hòa vào máy nén (sau KVL)", Te_mn, ch["Te_mn"] if ch else None, "°C")
    dong("Bay hơi buồng mát (KVP)", Te_m, ch["Te_mat"] if ch else None, "°C")
    dong("Bay hơi buồng đông", Te_d, ch["Te_dong"] if ch else None, "°C")
    dong("Độ quá nhiệt dàn mát", SH_m, ch["dm"]["SH"] if (ch and ch["dm"]["m"] > 0) else None, "K")
    dong("Độ quá nhiệt dàn đông", SH_d, ch["dd"]["SH"] if (ch and ch["dd"]["m"] > 0) else None, "K")
    dong("Độ quá lạnh sau dàn ngưng", SC, ch["SC"] if ch else None, "K")
    dong("Nhiệt độ hơi hút vào máy nén", g.get("TT9"), ch["T_hut"] if ch else None, "°C")
    dong("Nhiệt độ đầu đẩy", g.get("TT10"), ch["T2"] if ch else None, "°C", 0)
    dong("Lưu lượng lỏng nhánh mát FI2", g.get("FI2"),
         ch["dm"]["m"] / tc.rho_l(ch["T_long"]) * 3.6e6 if ch else None, "L/h")
    dong("Lưu lượng lỏng nhánh đông FI1", g.get("FI1"),
         ch["dd"]["m"] / tc.rho_l(ch["T_long"]) * 3.6e6 if ch else None, "L/h")
    dong("Công suất điện máy nén", g.get("W"), ch["W"] if ch else None, "kW", 2)

    def them(muc, nd, nguyen_nhan):
        dau_hieu.append((muc, nd, nguyen_nhan))

    if not on:
        if g.get("P2") is not None and Te_hut is not None and Te_hut < cd.te_ngat:
            them("info", "Máy nén dừng, áp suất hút dưới ngưỡng ngắt LP", "Đang pump-down hoặc rơ-le LP đã ngắt")
        return bang, dau_hieu
    if g.get("P1") is not None and g["P1"] > HP_NGAT - 1.5:
        them("alarm", f"Áp suất đẩy {g['P1']:.1f} bar – sát ngưỡng HP {HP_NGAT:.1f} bar",
             "Dàn ngưng bẩn, quạt dàn ngưng hỏng, dư gas, khí không ngưng")
    if g.get("TT10") is not None and g["TT10"] > 120:
        them("alarm", f"Nhiệt độ đầu đẩy {g['TT10']:.0f} °C > 120 °C",
             "Tỉ số nén lớn (KVC không mở, thiếu gas), van phun lỏng không làm việc, hơi hút quá nóng")
    if ch and Tc is not None and Tc - ch["Tc"] > 4:
        if SC is not None and SC > 8:
            them("warn", f"tk cao hơn chuẩn {Tc - ch['Tc']:.1f} K, độ quá lạnh {SC:.1f} K lớn", "Dư gas (lỏng ngập dàn ngưng)")
        elif g.get("QN") is not None and g["QN"] < 0.5:
            them("alarm", "tk cao, quạt dàn ngưng không chạy", "Hỏng quạt / tụ / nguồn quạt dàn ngưng")
        else:
            them("warn", f"tk cao hơn chuẩn {Tc - ch['Tc']:.1f} K, độ quá lạnh bình thường",
                 "Dàn ngưng bẩn, thiếu gió, gió nóng quẩn lại, khí không ngưng")
    if SC is not None and SC < 0.5 and ((SH_m or 0) > cd.sh_txv + 5 or (SH_d or 0) > cd.sh_txv + 5):
        them("warn", "Độ quá lạnh ≈ 0 và độ quá nhiệt cao", "Thiếu gas (kiểm tra mắt ga, bình chứa) hoặc nghẹt phin lọc")
    if g.get("TT7") is not None and g.get("TT11") is not None and g["TT11"] - g["TT7"] > 6 and \
            not (cd.hx_dong or cd.hx_mat):
        them("warn", "Lỏng lạnh đi nhiều trên đường lỏng khi không dùng hồi nhiệt", "Nghẹt phin lọc / van trên đường lỏng")
    pk = bar_du(tc.p_sat(cd.te_kvl))
    if g.get("P2") is not None and g.get("P3") is not None and g["P2"] < pk - 0.2 and g["P2"] - g["P3"] > 0.8:
        them("warn", f"Chênh áp qua KVL {g['P2'] - g['P3']:.2f} bar khi áp suất hút dưới giá trị đặt KVL", "KVL nghẹt / chỉnh sai")
    if Te_mn is not None and cd.kvc_bat and Te_mn < cd.te_kvc - 2:
        them("warn", f"Áp suất vào máy nén {Te_mn:.1f} °C thấp hơn điểm đặt KVC {cd.te_kvc:.0f} °C",
             "KVC không mở (kẹt, van chặn đóng, chỉnh sai)")
    if (g.get("SV2") or 0) >= 0.5 and Te_m is not None and Te_hut is not None and Te_m < cd.te_kvp - 4 and Te_m - Te_hut < 2:
        them("warn", f"Bay hơi buồng mát {Te_m:.1f} °C ≈ áp suất hút, thấp hơn đặt KVP", "KVP hỏng (mở hết) hoặc chỉnh sai")
    for s, sh, sv, fi, ten in (("d", SH_d, "SV1", "FI1", "đông"), ("m", SH_m, "SV2", "FI2", "mát")):
        mo = (g.get(sv) or 0) >= 0.5
        V = g.get(fi)
        if mo and V is not None and V < 0.5:
            them("alarm", f"Van điện từ buồng {ten} có lệnh mở nhưng không có lưu lượng",
                 f"Cuộn dây {sv} hỏng / van kẹt, nghẹt TXV")
        if not mo and V is not None and V > 0.5:
            them("warn", f"Van điện từ buồng {ten} đóng nhưng lưu lượng kế vẫn có dòng ({V:.1f} L/h)",
                 f"{sv} đóng không kín")
        if mo and sh is not None and sh < 1.0 and (V or 1) > 0.5:
            them("warn", f"Độ quá nhiệt dàn {ten} {sh:.1f} K ≈ 0 – hơi ra dàn ẩm",
                 "TXV mở quá lớn, bầu cảm biến tiếp xúc kém, chỉnh SH quá nhỏ")
        if mo and sh is not None and sh > cd.sh_txv + 8:
            them("warn", f"Độ quá nhiệt dàn {ten} {sh:.1f} K cao", "Thiếu lỏng cấp: thiếu gas, nghẹt phin, TXV nghẹt / mất nạp bầu")
    if (g.get("SV1") or 0) >= 0.5 and g.get("QD") is not None and g["QD"] < 0.5:
        them("warn", "Buồng đông đang làm lạnh nhưng quạt dàn lạnh đông dừng", "Hỏng quạt dàn đông hoặc đang trễ quạt sau xả đá")
    for sv, tt, te, dat, nguong, ten in (("SV1", "TT1", Te_d, cd.dong_dat, 22, "đông"), ("SV2", "TT2", Te_m, cd.mat_dat, 18, "mát")):
        if (g.get(sv) or 0) >= 0.5 and g.get(tt) is not None and te is not None and g[tt] - te > nguong \
                and g[tt] > dat + 2:
            them("warn", f"Chênh nhiệt độ không khí – bay hơi buồng {ten} {g[tt] - te:.0f} K lớn, buồng chưa đạt nhiệt độ",
                 f"Dàn lạnh {ten} trao đổi nhiệt kém: quạt dàn không quay, tuyết bám dày, gió bị chắn")
    if not dau_hieu:
        them("ok", "Không phát hiện dấu hiệu bất thường theo các quy tắc kiểm tra", "—")
    return bang, dau_hieu


def chan_doan_cua_so(mau: list, cd, n: int = 180) -> tuple[list, list, dict | None]:
    """Chẩn đoán trên n mẫu gần nhất khi máy nén chạy: bảng so sánh lấy mẫu cuối, dấu hiệu được giữ lại khi xuất hiện
    thường xuyên (≥ 10 % số mẫu, tối thiểu 2 mẫu) – tránh báo nhầm do quá độ khi van đóng/mở."""
    chay = [g for g in mau[-n:] if (g.get("MN") or 0) >= 0.5]
    if not chay:
        g = mau[-1] if mau else {}
        bang, dh = chan_doan(g, cd, None) if g else ([], [])
        return bang, dh, None
    ch = mo_hinh_chuan(chay[-1], cd)
    bang, _ = chan_doan(chay[-1], cd, ch)
    dem, moi = {}, {}
    for g in chay:
        _, dh = chan_doan(g, cd, ch)
        for muc, nd, nn in dh:
            if muc == "ok":
                continue
            dem[nn] = dem.get(nn, 0) + 1
            moi[nn] = (muc, nd, nn)
    def nguong(k):                       # chênh áp qua KVL dễ lệch khi máy vừa khởi động: đòi hỏi xuất hiện lâu hơn
        return max(2, int((0.3 if "KVL" in k else 0.1) * len(chay)))
    ds = sorted((moi[k] + (dem[k],) for k in dem if dem[k] >= nguong(k)), key=lambda x: (x[0] != "alarm", -x[3]))
    if not ds:
        ds = [("ok", "Không phát hiện dấu hiệu bất thường theo các quy tắc kiểm tra", "—", len(chay))]
    return bang, ds, ch
