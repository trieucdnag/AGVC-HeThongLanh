"""
moi_truong_ac_inverter.py
-----------------------------------------------------------------------------
MÔI TRƯỜNG HUẤN LUYỆN AI dựa trên app AGVC_MoPhongAC_Inverter
(hoặc bản AGVC_MoPhongACInverterForAI – đặt AGVC_APP_DIR – có thêm sự cố quẩn gió nóng)
Bộ môn Điện lạnh – Khoa Điện – Trường Cao đẳng nghề An Giang

Chuyển hàm buoc() (mô phỏng theo thời gian, viết bằng JavaScript trong
core/thoi_gian_template.html) sang Python, GIỮ NGUYÊN:
  - bảng trạng thái xác lập của chu trình lạnh (core/mo_hinh.py, CoolProp, ε-NTU),
    lập bởi core/thoi_gian.lap_luoi() hoặc bảng máy chuẩn lập sẵn (core/luoi_chuan.py);
  - bo mạch dàn nóng: khởi động mềm, giới hạn tốc độ đổi tần số, hạn chế tần số khi
    TD/áp ngưng cao, van EEV ~16 xung/s, quạt DC, bảo vệ LP · HP · TD, trễ 3 phút;
  - quán tính áp suất, nhiệt độ đầu đẩy; dàn lạnh tách ẩm theo ADP; phòng 2 nút nhiệt + 1 nút ẩm.

Hai cách điều khiển:
  dieu_khien="bo_mach" : bo mạch dàn lạnh gốc của app (thermostat, tần số theo Δt, quạt Auto) – bộ điều khiển SO SÁNH
  dieu_khien="ngoai"   : bộ điều khiển AI thay bo mạch dàn lạnh, gửi lệnh tần số (0 hoặc 20–100 Hz) và % quạt dàn lạnh
                         (giống gửi lệnh qua dây S). Bo mạch dàn nóng và mọi bảo vệ vẫn hoạt động như máy thật.

Mở rộng so với app (để dữ liệu huấn luyện đa dạng): số người thay đổi theo lịch, nhiệt độ ngoài trời
cao nhất thay đổi theo ngày. Khi không dùng các mở rộng này, kết quả trùng với app (xem kiem_chung_js.py).

Cách dùng nhanh:
    from moi_truong_ac_inverter import MoiTruongACInverter
    env = MoiTruongACInverter(dieu_khien="ngoai")
    env.reset(t_dau=31, rh_dau=70)
    env.remote(on=True, tset=25)
    for _ in range(60):  env.chay_giay(60, f_yc=50, ql=75)     # 60 phút, 50 Hz, quạt 75 %
    print(env.quan_sat())
-----------------------------------------------------------------------------
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import sys
from pathlib import Path

import numpy as np

# ---------------------------------------------------------------- vị trí app gốc
_GOC = Path(__file__).resolve().parent
_UNG_VIEN = [Path(os.environ["AGVC_APP_DIR"])] if os.environ.get("AGVC_APP_DIR") else []
# tìm thư mục AGVC_MoPhongAC_Inverter ở các thư mục cha (repo AGVC-HeThongLanh)
_UNG_VIEN += [p / "AGVC_MoPhongAC_Inverter" for p in _GOC.parents]
APP_DIR = next((p for p in _UNG_VIEN if (p / "core" / "thoi_gian.py").exists()), _UNG_VIEN[0] if _UNG_VIEN else _GOC)
if not (APP_DIR / "core" / "thoi_gian.py").exists():
    raise SystemExit(f"Không tìm thấy app AGVC_MoPhongAC_Inverter tại {APP_DIR}.\n"
                     "Đặt biến môi trường AGVC_APP_DIR trỏ tới thư mục AGVC_MoPhongAC_Inverter.")
sys.path.insert(0, str(APP_DIR))

from core.mo_hinh import HeThongLanh, ThongSo, MAC_DINH_SU_CO, SH_DAT_MD, TD_DK_MD   # noqa: E402
from core import thoi_gian as tg                                                    # noqa: E402

TRE_3P = 180.0
TRUONG = ["Te", "Tc", "SH", "SC", "x3", "x1", "m", "Qo", "W", "I", "T2", "phi", "xung", "lp", "vuot"]
IX = {k: i for i, k in enumerate(TRUONG)}
THU_MUC_BANG = Path(__file__).resolve().parent / "bang_trang_thai"


def _horner(c, x):
    y = 0.0
    for v in c:
        y = y * x + v
    return y


def w_sat(T):
    p = 610.94 * math.exp(17.625 * T / (T + 243.04))
    return 0.622 * p / (101325 - p)


def rh(T, w):
    pw = w * 101325 / (0.622 + w)
    return 100 * pw / (610.94 * math.exp(17.625 * T / (T + 243.04)))


def kep(v, a, b):
    return max(a, min(b, v))


# ---------------------------------------------------------------- dữ liệu D (như app gửi cho trình duyệt)
def tao_du_lieu(moi_chat="R32", btu=12000, su_co=None, phong=None):
    """Tạo dict D giống app: cấu hình máy, bảng trạng thái xác lập, đa thức môi chất, thông số phòng.
    su_co: dict mức sự cố (luong_gas, ban_dan_nong, ban_dan_lanh, nghet_tiet_luu, may_nen_yeu, eev_ket,
           quat_nong, quat_lanh; quan_gio khi dùng app AGVC_MoPhongACInverterForAI) – None = máy chuẩn. Bảng có sự cố được tính bằng CoolProp (10–60 s, lần đầu)
           và lưu đệm trong thư mục bang_trang_thai/.
    phong: dict tham số cho thoi_gian.thong_so_phong (dien_tich, so_nguoi, cach_nhiet, nang, tn_max, bien_thien,
           t_dau, rh_dau, gio_dau)."""
    sc = {k: float(v) for k, v in MAC_DINH_SU_CO.items()}
    sc.update({k: float(v) for k, v in (su_co or {}).items()})
    sc = {k: round(v, 1) for k, v in sc.items()}
    ht = HeThongLanh(moi_chat, int(btu))
    kq_dm = ht.tinh(ThongSo(moi_chat=moi_chat, cong_suat_btu=int(btu), che_do_eev="auto", sh_dat=SH_DAT_MD,
                            td_dk=TD_DK_MD, tan_so=60.0))
    chuan = all(abs(sc[k] - MAC_DINH_SU_CO[k]) < 1e-9 for k in sc)
    luoi = tg.luoi_chuan(moi_chat, int(btu)) if chuan else None
    if luoi is None:
        # quẩn gió (chỉ có ở app ForAI) đưa vào khóa khi khác 0 → bảng cũ giữ nguyên tên tệp, trùng core/su_co_ai.khoa_bang
        sc_k = {k: v for k, v in sc.items() if not (k == "quan_gio" and v == 0)}
        khoa = hashlib.md5(json.dumps([moi_chat, int(btu), sorted(sc_k.items())]).encode()).hexdigest()[:12]
        f = THU_MUC_BANG / f"{moi_chat}_{int(btu)}_{khoa}.json"
        if f.exists():
            luoi = json.loads(f.read_text())
        else:
            print(f"Đang lập bảng trạng thái xác lập cho {moi_chat} {btu} BTU/h, sự cố {sc} (10–60 s)…")
            luoi = tg.lap_luoi(ht, int(btu), sc, song_song=True)
            THU_MUC_BANG.mkdir(exist_ok=True)
            f.write_text(json.dumps(luoi))
    p = dict(dien_tich=16, so_nguoi=2, cach_nhiet="Trung bình", nang=False, tn_max=35.0, bien_thien=False,
             t_dau=31.0, rh_dau=70, gio_dau=13)                    # mặc định giống app
    p.update(phong or {})
    ph = tg.thong_so_phong(**p)
    D = tg.du_lieu(ht, kq_dm, luoi, ph, sc, False, "den", "bar", 0, int(btu), None)
    D["_phong_kw"] = p
    return D


# ---------------------------------------------------------------- môi trường
class MoiTruongACInverter:
    def __init__(self, moi_chat="R32", btu=12000, su_co=None, phong=None, dieu_khien="ngoai", dt=5.0, D=None):
        self.D = D if D is not None else tao_du_lieu(moi_chat, btu, su_co, phong)
        self.dieu_khien = dieu_khien
        self.dt = float(dt)
        C = self.C = self.D["cfg"]
        G = self.D["G"]
        self.Gq, self.Gf, self.Gtn, self.Gtp = (np.array(G[k], float) for k in ("q", "f", "tn", "tp"))
        self.V = np.stack([np.array(G["v"][k], float) for k in TRUONG], axis=-1).reshape(
            len(self.Gq), len(self.Gf), len(self.Gtn), len(self.Gtp), len(TRUONG))
        tc = self.D["tc"]
        self._lnp, self._tlnp = tc["lnp"], tc["t_lnp"]
        self.P = dict(self.D["phong"])
        self.so_nguoi_co_dinh = int(self.D["_phong_kw"]["so_nguoi"]) if "_phong_kw" in self.D else 2
        self.lich_nguoi = None          # hàm t(s) -> số người; None = cố định như app
        self.tn_max_ngay = None         # danh sách tn_max theo ngày; None = cố định như app
        self.hp, self.lp = C["hp"], C["lp"]
        self.reset()

    # ---- tính chất môi chất (đa thức từ Python của app) ----
    def psat(self, t):
        return math.exp(_horner(self._lnp, t / 60))

    def tsat(self, p):
        return _horner(self._tlnp, math.log(max(p, 2e4)))

    # ---- nội suy 4 chiều trong bảng xác lập ----
    @staticmethod
    def _vi_tri(a, v):
        n = len(a)
        if v <= a[0]:
            return 0, 0.0
        if v >= a[-1]:
            return n - 2, 1.0
        i = int(np.searchsorted(a, v) - 1)
        return i, (v - a[i]) / (a[i + 1] - a[i])

    def noi_suy(self, ql, f, tn, tp):
        a0, a = self._vi_tri(self.Gq, ql)
        b0, b = self._vi_tri(self.Gf, f)
        c0, c = self._vi_tri(self.Gtn, tn)
        d0, e = self._vi_tri(self.Gtp, tp)
        blk = self.V[a0:a0 + 2, b0:b0 + 2, c0:c0 + 2, d0:d0 + 2, :]
        return np.einsum("i,j,k,l,ijklm->m", [1 - a, a], [1 - b, b], [1 - c, c], [1 - e, e], blk)

    # ---- nhiệt độ ngoài trời, bức xạ, người ----
    def t_ngoai(self, t):
        p = self.P
        tn_max = p["tn_max"]
        if self.tn_max_ngay is not None:
            tn_max = self.tn_max_ngay[int((p["gio_dau"] * 3600 + t) // 86400) % len(self.tn_max_ngay)]
        if not p["bien_thien"]:
            return tn_max
        h = ((p["gio_dau"] * 3600 + t) / 3600) % 24
        return tn_max - p["bien_do"] * (1 - math.cos(2 * math.pi * (h - 15) / 24)) / 2

    def q_nang(self, t):
        p = self.P
        if not p["q_nang"]:
            return 0.0
        h = ((p["gio_dau"] * 3600 + t) / 3600) % 24
        return p["q_nang"] * math.cos(math.pi * (h - 15) / 9) if 10.5 < h < 19.5 else 0.0

    def so_nguoi(self, t):
        return self.lich_nguoi(t) if self.lich_nguoi else self.so_nguoi_co_dinh

    def gio(self, t=None):
        t = self.t if t is None else t
        return ((self.P["gio_dau"] * 3600 + t) / 3600) % 24

    # ---- trạng thái đầu (trangThaiDau) ----
    def reset(self, t_dau=None, rh_dau=None, gio_dau=None):
        P = self.P
        if t_dau is not None:
            P["t_dau"] = float(t_dau)
        if rh_dau is not None:
            P["rh_dau"] = float(rh_dau)
        if gio_dau is not None:
            P["gio_dau"] = float(gio_dau)
        C = self.C
        self.t = 0.0
        tn = self.t_ngoai(0.0)
        self.Ta, self.Tm = P["t_dau"], P["t_dau"] - 0.5
        self.w = w_sat(P["t_dau"]) * P["rh_dau"] / 100 * 0.995
        self.Mw = 0.0
        self.U = dict(on=False, mode="cool", tset=25.0, fan="auto", sleep=False, turbo=False, eco=False,
                      t_on=-1e9, t_sleep=0.0, t_turbo=0.0)
        self.cmd, self.t_stop, self.t_start = False, -1e9, 0.0
        self.chay = self.thermo = self.AF = False
        self.af_t, self.Tcoil, self.cho = 0.0, P["t_dau"], 0.0
        self.f = self.fDat = 0.0
        self.fGh = C["f_max"]
        self.xung = self.xungDat = float(C["xung_cho"])
        self.ql = self.qn = 0.0
        self.loi, self.loi_t, self.lp_t, self.pwr = "", -1e9, 0.0, False
        self.d = dict(Te=min(P["t_dau"], tn), Tc=min(P["t_dau"], tn) + 2, SH=0.0, SC=0.0, x3=0.0, x1=1.0, T2=tn,
                      Qo=0.0, Qs=0.0, I=0.0, W=0.0, m=0.0, phi=0.0)
        self.E = self.t_nen = 0.0
        self.Ts, self.ngung, self.td = P["t_dau"], 0.0, 25.0
        self.Pdien, self.tn = 0.0, tn
        self.so_lan_khoi_dong = 0
        self.lenh_f, self.lenh_ql = 0.0, 0.0
        return self.quan_sat()

    # ---- remote (phatLenh) ----
    def remote(self, on=True, mode="cool", tset=25.0, fan="auto", eco=False, sleep=False, turbo=False):
        U, t = self.U, self.t
        if on and not U["on"]:
            U["on"], U["t_on"] = True, t
        if not on and U["on"]:
            U["on"] = False
        if sleep and not U["sleep"]:
            U["t_sleep"] = t
        if turbo and not U["turbo"]:
            U["t_turbo"] = t
        U.update(mode=mode, tset=float(tset), fan=fan, sleep=on and sleep, turbo=on and turbo, eco=on and eco)

    def t_dat_hl(self):
        U = self.U
        if U["turbo"]:
            return 16.0
        t = U["tset"]
        if U["sleep"] and U["mode"] != "fan" and self.t - U["t_sleep"] >= 3600:
            t += self.C["sleep_dt"]
        return t

    # ---- một bước dt (buoc) ----
    def buoc(self, dt):
        P, C, U, d = self.P, self.C, self.U, self.d
        NGOAI = self.dieu_khien == "ngoai"
        self.t += dt
        t = self.t
        tn = self.t_ngoai(t)
        n = self.so_nguoi(t)
        if self.lich_nguoi is not None:                          # mở rộng: nguồn nhiệt – ẩm theo số người
            P["q_trong"] = 0.075 * n + 0.10
            P["g_am"] = n * 0.055 / 2450 + 5e-6
        if U["turbo"] and t - U["t_turbo"] > 1200:
            U["turbo"] = False
        # ---- bo mạch dàn lạnh: chế độ, thermostat ----
        td = self.t_dat_hl()
        mode = U["mode"]
        if U["on"] and mode == "auto":
            mode = "fan" if self.Ta < 20 else "cool"
        dtp = self.Ta - td
        if NGOAI:
            self.thermo = U["on"] and self.lenh_f > 0
        elif U["on"] and mode in ("cool", "dry"):
            if U["turbo"]:
                self.thermo = True
            elif self.thermo and dtp <= C["dt_tat"]:
                self.thermo = False
            elif not self.thermo and dtp >= 0.5:
                self.thermo = True
        else:
            self.thermo = False
        # chống đóng băng dàn lạnh
        self.af_t = self.af_t + dt if (self.Tcoil < -1 and self.chay) else 0.0
        if not self.AF and self.af_t >= 120:
            self.AF = True
        if self.AF and self.Tcoil >= 7:
            self.AF = False
        if self.loi and t - self.loi_t >= TRE_3P:
            self.loi = ""
        muon = U["on"] and self.thermo and not self.AF and not self.loi and (t - U["t_on"] >= 5)
        self.cho = 0.0
        if muon and not self.cmd:
            con = TRE_3P - (t - self.t_stop)
            if con <= 0:
                self.cmd, self.t_start, self.f = True, t, 10.0
                self.so_lan_khoi_dong += 1
            else:
                self.cho = con
        elif not muon and self.cmd:
            self.cmd, self.t_stop, self.f = False, t, 0.0
        self.pwr = U["on"] and mode != "fan"
        # ---- tần số máy nén ----
        fd = 0.0
        if self.cmd:
            if NGOAI:
                fd = kep(self.lenh_f, C["f_min"], C["f_max"])
            else:
                fd = C["f_max"] if U["turbo"] else kep(C["f_min"] + (C["f_max"] - C["f_min"]) * dtp / C["dt_max"],
                                                       C["f_min"], C["f_max"])
                if not U["turbo"] and mode == "dry" and fd > C["f_dry"]:
                    fd = C["f_dry"]
                if not U["turbo"] and U["eco"] and fd > C["f_eco"]:
                    fd = C["f_eco"]
            Pc = self.psat(d["Tc"])
            if self.chay and (d["T2"] > C["td_bv"] - 10 or Pc > 0.92 * self.hp):
                self.fGh = max(C["f_min"], min(self.fGh, self.f) - 0.5 * dt)
            else:
                self.fGh = min(C["f_max"], self.fGh + 0.1 * dt)
            if fd > self.fGh:
                fd = self.fGh
            len_ = 0.5 if t - self.t_start < 60 else 1.0
            self.f = min(fd, self.f + len_ * dt) if fd > self.f else max(fd, self.f - 2 * dt)
        else:
            self.f = 0.0
            self.fGh = min(C["f_max"], self.fGh + 0.5 * dt)
        self.chay = self.f > 0.5
        self.fDat = fd
        # ---- quạt dàn lạnh (%) ----
        ql = 0.0
        if U["on"]:
            if NGOAI:
                ql = float(self.lenh_ql)
            elif U["turbo"]:
                ql = 100.0
            elif mode == "dry":
                ql = C["ql_dry"] if self.cmd else 0.0
            elif U["sleep"] and mode != "fan":
                ql = C["ql_rm"]["thap"]
            elif U["fan"] != "auto":
                ql = C["ql_rm"][U["fan"]]
            elif mode == "fan":
                ql = C["ql_rm"]["vua"]
            elif not self.cmd:
                ql = C["ql_off"]
            else:
                ql = kep(60 + 40 * dtp / 3, 60, 100)
        ql = min(ql, self.D["sc"]["quat_lanh"])
        self.ql, self.td = ql, td
        # ---- quạt dàn nóng (%) ----
        # quẩn gió nóng (app AGVC_MoPhongACInverterForAI): gió vào dàn nóng nóng hơn ngoài trời, tỉ lệ với tần số máy nén
        tvao = tn + float(self.D["sc"].get("quan_gio", 0.0)) * min(1.0, max(self.f, 0.0) / C["f_max"])
        self.qn = min(self.D["sc"]["quat_nong"], kep(35 + 65 * self.f / 90 + 2 * (tvao - 35), 35, 100)) if self.chay else 0.0
        # ---- trạng thái môi chất (bảng xác lập) ----
        ss = self.noi_suy(max(ql, 40.0), max(self.f, C["f_min"]), tn, self.Ta).copy()
        if ss[IX["lp"]] > 0.5:
            ss[IX["Te"]] = self.tsat(C["lp"]) - 2
            ss[IX["Qo"]] *= 0.3
            ss[IX["SH"]] = max(ss[IX["SH"]], 20)
            ss[IX["m"]] *= 0.3
        self.ss = ss
        # ---- van EEV ----
        self.xungDat = ss[IX["xung"]] if self.chay else C["xung_cho"]
        self.xung += kep(self.xungDat - self.xung, -16 * dt, 16 * dt)

        def a(tau):
            return min(1.0, dt / tau)
        Teq = min(self.Ta, tn) + 0.3 * abs(tn - self.Ta)
        if self.chay:
            d["Te"] += (ss[IX["Te"]] - d["Te"]) * a(25)
            d["Tc"] += (ss[IX["Tc"]] - d["Tc"]) * a(50)
            d["SH"] += (ss[IX["SH"]] - d["SH"]) * a(80)
            d["SC"] += (ss[IX["SC"]] - d["SC"]) * a(70)
            d["x3"] += (ss[IX["x3"]] - d["x3"]) * a(60)
            d["x1"] += (ss[IX["x1"]] - d["x1"]) * a(60)
            d["phi"] += (ss[IX["phi"]] - d["phi"]) * a(80)
            d["T2"] += (ss[IX["T2"]] - d["T2"]) * a(100)
            d["Qo"] += (ss[IX["Qo"]] - d["Qo"]) * a(40)
            d["m"] += (ss[IX["m"]] - d["m"]) * a(15)
            pc = kep((d["Tc"] - Teq) / max(1.0, ss[IX["Tc"]] - Teq), 0, 1.2)
            d["W"] = ss[IX["W"]] * (0.7 + 0.3 * pc)
            d["I"] = ss[IX["I"]] * (0.7 + 0.3 * pc)
        else:
            d["Te"] += (Teq - d["Te"]) * a(40)
            d["Tc"] += (Teq - d["Tc"]) * a(40)
            d["SH"] += (0 - d["SH"]) * a(60)
            d["SC"] += (0 - d["SC"]) * a(60)
            d["x3"] *= 1 - a(30)
            d["x1"] += (1 - d["x1"]) * a(30)
            d["phi"] *= 1 - a(60)
            d["T2"] += (tn + 3 - d["T2"]) * a(400)
            d["Qo"] *= 1 - a(40 if ql > 0 else 200)
            d["m"] *= 1 - a(5)
            d["W"] = d["I"] = 0.0
        # ---- bảo vệ do MCU dàn nóng ----
        if self.chay:
            self.lp_t = self.lp_t + dt if ss[IX["lp"]] > 0.5 else 0.0
            loi = ""
            if self.lp_t > 20:
                loi = "LP"
            elif self.psat(d["Tc"]) >= self.hp:
                loi = "HP"
            elif d["T2"] >= C["td_bv"]:
                loi = "TD"
            if loi:
                self.loi, self.loi_t = loi, t
                self.cmd, self.t_stop, self.f, self.chay, self.lp_t = False, t, 0.0, False, 0.0
        # ---- dàn lạnh, không khí, phòng ----
        qr = ql / 100
        mg = C["m_gio"] * qr
        Qs = Ql = 0.0
        if d["Qo"] > 0.01:
            Tadp = d["Te"] + 3
            sP = 1.005 * max(0.1, self.Ta - Tadp)
            lP = 2501 * max(0.0, self.w - w_sat(Tadp))
            shr = kep(sP / (sP + lP), 0.55, 1) if qr > 0 else 1.0
            Qs = d["Qo"] * shr
            Ql = d["Qo"] - Qs
        d["Qs"] = Qs
        self.Ts = self.Ta - Qs / (mg * 1.005) if qr > 0 else self.Ta
        ngung = Ql / 2450
        bay_lai = 0.0
        self.Mw += ngung * dt
        if self.Mw > 0.12:
            self.ngung = (self.Mw - 0.12) / dt
            self.Mw = 0.12
        else:
            self.ngung *= 1 - a(30)
        if not self.chay and qr > 0 and d["Qo"] < 0.3:
            bay_lai = min(self.Mw / dt, self.Mw * qr / 240)
            self.Mw -= bay_lai * dt
        coil_muc = d["Te"] + 1.5 if self.chay else self.Ta
        self.Tcoil += (coil_muc - self.Tcoil) * a(30 if self.chay else (60 if qr > 0 else 240))
        q_quat = C["p_ql"] * qr ** 3 if qr > 0 else 0.0
        q_tai = P["UA"] * (tn - self.Ta) + P["q_trong"] + self.q_nang(t) + P["UA_m"] * (self.Tm - self.Ta) + q_quat
        self.Ta += (q_tai - Qs) * dt / P["C_a"]
        self.Tm += P["UA_m"] * (self.Ta - self.Tm) * dt / P["C_m"]
        self.w += (P["g_am"] + P["m_inf"] * (P["w_ngoai"] - self.w) - ngung + bay_lai) * dt / P["M_am"]
        self.w = max(0.004, self.w)
        # ---- điện năng ----
        qN = C["p_qn"] * (self.qn / 100) ** 3
        self.Pdien = d["W"] + qN + q_quat + 0.006 + (0.009 if self.pwr else 0.0)
        self.E += self.Pdien * dt / 3600
        if self.chay:
            self.t_nen += dt
        self.tn = tn

    # ---- chạy nhiều bước ----
    def chay_giay(self, giay, f_yc=None, ql=None):
        """Chạy 'giay' giây. Chế độ 'ngoai': giữ lệnh f_yc (Hz, 0 = dừng) và ql (% quạt dàn lạnh)."""
        if f_yc is not None:
            self.lenh_f = float(f_yc)
        if ql is not None:
            self.lenh_ql = float(ql)
        n = max(1, int(round(giay / self.dt)))
        for _ in range(n):
            self.buoc(self.dt)
        return self.quan_sat()

    def quan_sat(self):
        d = self.d
        return dict(t=self.t, gio=self.gio(), T_room=self.Ta, RH_room=rh(self.Ta, self.w), T_out=self.tn,
                    T_sup=self.Ts, Tm=self.Tm, f_Hz=self.f, f_dat=self.fDat, ql=self.ql, qn=self.qn,
                    comp=int(self.chay), cmd=int(self.cmd), P_kW=self.Pdien, W_kW=d["W"], Qo=d["Qo"], Qs=d["Qs"],
                    E_kWh=self.E, Te=d["Te"], Tc=d["Tc"], SH=d["SH"], SC=d["SC"], T2=d["T2"], I=d["I"],
                    xung=self.xung, loi=self.loi, AF=int(self.AF), cho=self.cho, Tcoil=self.Tcoil,
                    so_nguoi=self.so_nguoi(self.t), presence=int(self.so_nguoi(self.t) > 0), tset=self.td,
                    on=int(self.U["on"]))
