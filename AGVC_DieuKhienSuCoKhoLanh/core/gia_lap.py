"""Giả lập số đo của mô hình khi chưa có dữ liệu MQTT.

- goi_tin(): một mẫu kết quả mô phỏng → gói tin JSON đúng khuôn dạng của bộ thu thập dữ liệu (dùng chung với
  công cụ dòng lệnh gia_lap_mo_hinh.py).
- BoGiaLap: chạy mô phỏng trong luồng nền rồi phát lại theo thời gian thực, nạp thẳng vào MqttFeed (không cần
  broker, không cần mạng). Có nạp sẵn một đoạn lịch sử để đồ thị và chẩn đoán có số liệu ngay.
"""
from __future__ import annotations

import json
import random
import threading
import time
from datetime import datetime, timedelta
from dataclasses import replace

from . import tinh_chat as tc
from .mo_phong import CaiDat, mo_phong
from .su_co import SU_CO

# Khóa trạng thái 0/1: không nội suy giữa hai mẫu
_KHOA_ROI = {"MN", "SV1", "SV2", "SV3", "QN", "QM", "QD", "EH"}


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
             MN=int(on), SV1=int(v("cd_d") in (0, 4)), SV2=int(v("cd_m") in (0, 4)), SV3=v("hg"),
             QN=v("quat_ngung"), QM=v("quat_m"), QD=v("quat_d"), EH=v("dt_d"))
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


def _noi_suy(a: dict, b: dict, f: float) -> dict:
    """Nội suy tuyến tính giữa hai gói tin; trạng thái 0/1 và khóa chỉ có ở một gói giữ theo gói a."""
    out = dict(a)
    for k, va in a.items():
        vb = b.get(k)
        if k not in _KHOA_ROI and vb is not None and a.get("MN") == b.get("MN"):
            out[k] = round(va + (vb - va) * f, 3)
    return out


class BoGiaLap:
    """Phát lại kết quả mô phỏng vào MqttFeed theo thời gian thực (một bộ dùng chung cho mọi phiên xem)."""

    GIO_MIN, GIO_MAX = 4.0, 24.0   # số giờ vận hành được mô phỏng (phát lại vòng lặp khi hết)

    def __init__(self, feed, topic: str, cd: CaiDat, su_co: str, muc: float | None, tre_phut: float,
                 toc_do: float, chu_ky: float, nap_san_phut: float):
        self.feed, self.topic = feed, topic
        self.su_co = su_co if su_co in SU_CO else "binh_thuong"
        sc = SU_CO[self.su_co]
        self.muc = float(muc if muc is not None else (sc.muc.mac_dinh if sc.muc else 0.0))
        self.toc_do, self.chu_ky = max(1.0, float(toc_do)), max(0.5, float(chu_ky))
        self.nap_san = max(0.0, float(nap_san_phut)) * 60          # giây thực
        self.tre = max(0.0, float(tre_phut)) * 60                   # giây thực sau khi bắt đầu phát trực tiếp
        t_sc_s = (self.nap_san + self.tre) * self.toc_do            # thời điểm sự cố, giây mô phỏng
        # đủ dài để còn ≥ 3 giờ vận hành sau khi sự cố xuất hiện
        self.gio = min(self.GIO_MAX, max(self.GIO_MIN, t_sc_s / 3600 + 3.0))
        self.cd = replace(cd, thoi_gian=self.gio, khoi_dong="dat", su_co=self.su_co, muc=self.muc,
                          t_su_co=min(self.gio - 1.0, t_sc_s / 3600))
        # sự cố có thể bị dời sớm hơn khi chạm giới hạn GIO_MAX → giây thực tính từ lúc bắt đầu phát trực tiếp
        self.tre = self.cd.t_su_co * 3600 / self.toc_do - self.nap_san
        self.t_su_co_that = None                                    # datetime sự cố xuất hiện (giờ thực)
        self.trang_thai = f"⏳ Đang tính mô phỏng {self.gio:.0f} giờ vận hành…"
        self._dung = threading.Event()
        self._luong = threading.Thread(target=self._chay, daemon=True, name="agvc-dksc-gia-lap")

    # ------------------------------------------------------------------
    @property
    def ten_su_co(self) -> str:
        return SU_CO[self.su_co].ten

    @property
    def dang_chay(self) -> bool:
        return self._luong.is_alive() and not self._dung.is_set()

    def bat_dau(self):
        self._luong.start()
        return self

    def dung(self):
        self._dung.set()

    # ------------------------------------------------------------------
    def _goi(self, g, kc, n, t_mp: float) -> dict:
        """Gói tin tại thời điểm mô phỏng t_mp (giây), vòng lặp khi hết GIO giờ."""
        t_mp %= (n - 1) * kc
        i = int(t_mp // kc)
        f = (t_mp - i * kc) / kc
        a = goi_tin(g, i, self.cd.T_mt, nhieu=0.05)
        b = goi_tin(g, min(i + 1, n - 1), self.cd.T_mt, nhieu=0.0)
        return _noi_suy(a, b, f)

    def _chay(self):
        try:
            kq = mo_phong(self.cd)
        except Exception as e:                      # lỗi mô phỏng: báo lên giao diện, không làm treo ứng dụng
            self.trang_thai = f"❌ Lỗi mô phỏng: {e}"
            self._dung.set()
            return
        if self._dung.is_set():
            return
        g, kc = kq["ghi"], float(kq["kc_ghi"])
        n = len(g["t"])
        bat_dau = datetime.now()
        # Nạp sẵn lịch sử: các gói tin trong nap_san giây trước thời điểm bắt đầu
        so_mau = int(self.nap_san // self.chu_ky)
        for j in range(so_mau):
            tau = j * self.chu_ky
            self.feed.nhan(self.topic, json.dumps(self._goi(g, kc, n, tau * self.toc_do)),
                           now=bat_dau - timedelta(seconds=self.nap_san - tau))
        self.t_su_co_that = (bat_dau + timedelta(seconds=self.tre)) if self.su_co != "binh_thuong" else None
        self.trang_thai = "🧪 Đang giả lập"
        goc = time.monotonic()
        while not self._dung.is_set():
            tau = self.nap_san + (time.monotonic() - goc)
            self.feed.nhan(self.topic, json.dumps(self._goi(g, kc, n, tau * self.toc_do)))
            self._dung.wait(self.chu_ky)
