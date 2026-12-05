"""
Nhật ký điều khiển: diễn giải quyết định của bộ điều khiển ở mỗi trạng thái vận hành và tạo bản ghi
để lưu thành file CSV / TXT.
"""
from __future__ import annotations

from datetime import datetime

from .mo_hinh import (
    KetQua, ThongSo, P_ATM, F_DM, T_NGOAI_DM, T_PHONG_DM, SH_DM, XUNG_DM, XUNG_MAX, XUNG_CHET,
    XUNG_MIN_AUTO, XUNG_CHO, FF_K, FF_N, FF_TN, FF_TP, FF_SH, F_MIN_AUTO, F_MAX_AUTO, DT_MAX, DT_TAT,
    QL_THERMO_OFF, SH_MIN_TD, TD_BAO_VE, MOI_CHAT, do_mo_eev, t_gio_vao_dn,
    QUAT_RM, F_MAX_ECO, F_MAX_DRY, QL_DRY, SLEEP_DT,
)

try:
    from zoneinfo import ZoneInfo
    _TZ = ZoneInfo("Asia/Ho_Chi_Minh")
except Exception:                                   # pragma: no cover
    _TZ = None


def _s(v: float, n: int = 1) -> str:
    """Số kiểu Việt Nam: dấu phẩy thập phân."""
    if v is None:
        return "—"
    v = 0.0 if abs(v) < 0.5 * 10 ** (-n) else v              # tránh "-0,0"
    return f"{v:,.{n}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def _hs(v: float) -> str:
    """Hệ số có dấu, kiểu Việt Nam: +0,0227 / − 0,0112."""
    return ("+ " if v >= 0 else "− ") + _s(abs(v), 4)


def _dau(v: float, n: int = 1) -> str:
    return ("+" if v >= 0 else "") + _s(v, n)


TRANG_THAI_HT = {
    "max": "Phòng còn nóng – chạy tần số cao nhất",
    "giam": "Đang hạ nhiệt độ phòng",
    "min": "Đạt nhiệt độ cài đặt – giữ nhiệt ở tần số thấp nhất",
    "thermo_off": "Thermo-OFF – máy nén tạm dừng",
    "off": "Remote OFF",
    "turbo": "TURBO – chạy tần số cao nhất",
    "eco": "ECO – tần số máy nén bị giới hạn",
    "dry": "DRY – hút ẩm, tần số thấp, quạt rất thấp",
    "fan": "Chế độ QUẠT – máy nén dừng",
}
MODE_RM = {"cool": "COOL (làm lạnh)", "dry": "DRY (hút ẩm)", "fan": "FAN (quạt)"}
QUAT_TEN = {"auto": "Auto", "thap": "Thấp", "vua": "Vừa", "cao": "Cao"}


def tom_tat_remote(ts: ThongSo) -> str:
    """Trạng thái remote (chế độ hệ thống Auto)."""
    if ts.tan_so <= 0.5:
        return "OFF"
    s = MODE_RM.get(ts.rm_mode, ts.rm_mode)
    if ts.rm_mode != "fan":
        s += f" {_s(ts.t_dat)} °C"
    s += f" · quạt {QUAT_TEN.get(ts.rm_quat, ts.rm_quat)}"
    s += "".join(f" · {t}" for t, b in (("TURBO", ts.rm_turbo), ("ECO", ts.rm_eco), ("SLEEP", ts.rm_sleep)) if b)
    return s


def trang_thai(kq: KetQua) -> str:
    if kq.ngat == "HP":
        return "Bảo vệ áp cao (HP) tác động"
    if kq.ngat == "LP":
        return "Bảo vệ áp thấp (LP) tác động"
    if kq.ngat == "TD":
        return "Bảo vệ nhiệt độ đầu đẩy (TD) tác động"
    if kq.che_do_ht == "auto":
        return TRANG_THAI_HT.get(kq.trang_thai_ht, "")
    return "Đang vận hành" if kq.dang_chay else "Máy nén dừng"


def giai_thich(kq: KetQua, ts: ThongSo) -> list[str]:
    """Chuỗi quyết định của bộ điều khiển, theo đúng thứ tự xử lý, kèm công thức và số liệu."""
    d: list[str] = []
    he_auto = kq.che_do_ht == "auto"

    # 1. Máy nén và quạt
    if he_auto:
        dt = kq.t_phong_tt - kq.t_dat
        d.append(f"[REMOTE] {tom_tat_remote(ts)}.")
        if ts.rm_sleep and ts.rm_mode != "fan" and kq.trang_thai_ht != "off":
            d.append(f"SLEEP → nhiệt độ cài đặt hiệu lực = {_s(kq.t_dat_rm)} + {_s(SLEEP_DT, 0)} = {_s(kq.t_dat)} °C "
                     f"(giai đoạn sau 1 giờ), quạt dàn lạnh thấp.")
        d.append(f"[Hệ thống AUTO] Cảm biến phòng (gió hồi) {_s(kq.t_phong_tt)} °C, cài đặt {_s(kq.t_dat)} °C "
                 f"→ Δt = {_dau(dt)} K.")
        if kq.trang_thai_ht == "off":
            d.append("Remote OFF → máy nén, quạt dàn nóng, quạt dàn lạnh dừng.")
        elif kq.trang_thai_ht == "fan":
            d.append(f"Chế độ QUẠT → máy nén, quạt dàn nóng dừng; quạt dàn lạnh {_s(kq.quat_lanh_tt, 0)} %.")
        elif kq.trang_thai_ht == "thermo_off":
            d.append(f"Δt ≤ {_s(DT_TAT)} K → thermo-OFF: máy nén dừng, quạt dàn nóng dừng, "
                     + (f"quạt dàn lạnh dừng (DRY)." if ts.rm_mode == "dry" else
                        f"quạt dàn lạnh {_s(kq.quat_lanh_tt, 0)} % (mức {_s(QL_THERMO_OFF, 0)} %)."))
        else:
            if kq.trang_thai_ht == "turbo":
                d.append(f"TURBO → bỏ qua Δt, chạy f = f_max = {_s(F_MAX_AUTO, 0)} Hz, quạt dàn lạnh cao nhất.")
            elif dt <= 0:
                d.append(f"Δt ≤ 0 → giữ nhiệt: f = f_min = {_s(F_MIN_AUTO, 0)} Hz.")
            elif dt >= DT_MAX:
                d.append(f"Δt ≥ {_s(DT_MAX, 0)} K → f = f_max = {_s(F_MAX_AUTO, 0)} Hz.")
            else:
                d.append(f"0 < Δt < {_s(DT_MAX, 0)} K → f = {_s(F_MIN_AUTO, 0)} + {_s(F_MAX_AUTO - F_MIN_AUTO, 0)}"
                         f" × {_s(dt)}/{_s(DT_MAX, 0)} = {_s(kq.f_tt)} Hz.")
            if ts.rm_mode == "dry" and kq.trang_thai_ht != "turbo":
                d.append(f"DRY → tần số tối đa {_s(F_MAX_DRY, 0)} Hz, quạt dàn lạnh {_s(QL_DRY, 0)} %: dàn lạnh lạnh sâu, "
                         "tách ẩm nhiều, ít làm giảm nhiệt độ phòng.")
            if kq.trang_thai_ht == "eco":
                d.append(f"ECO → giới hạn tần số máy nén ≤ {_s(F_MAX_ECO, 0)} Hz (giảm công suất điện, phòng lạnh chậm hơn).")
            if ts.rm_turbo:
                ql_lenh, cach = 100.0, "TURBO: cao nhất"
            elif ts.rm_mode == "dry":
                ql_lenh, cach = QL_DRY, "DRY"
            elif ts.rm_sleep:
                ql_lenh, cach = QUAT_RM["thap"], "SLEEP: thấp"
            elif ts.rm_quat in QUAT_RM:
                ql_lenh, cach = QUAT_RM[ts.rm_quat], f"remote chọn {QUAT_TEN[ts.rm_quat]}"
            else:
                ql_lenh = min(100.0, max(60.0, 60 + 40 * dt / 3)); cach = "Auto = 60 + 40 × Δt/3 (60–100 %)"
            gh = " (giới hạn do quạt yếu)" if kq.quat_lanh_tt < ql_lenh - 0.5 else ""
            d.append(f"Quạt dàn lạnh – {cach} = {_s(ql_lenh, 0)} % → chạy {_s(kq.quat_lanh_tt, 0)} %{gh}.")
            qn_lenh = min(100.0, max(35.0, 35 + 65 * kq.f_tt / 90 + 2 * (t_gio_vao_dn(ts, kq.f_tt) - T_NGOAI_DM)))
            gh = " (giới hạn do quạt hỏng/yếu)" if kq.quat_nong_tt < qn_lenh - 0.5 else ""
            d.append(f"Quạt dàn nóng = 35 + 65 × f/90 + 2 × (t ngoài − 35) (35–100 %) = {_s(qn_lenh, 0)} % "
                     f"→ chạy {_s(kq.quat_nong_tt, 0)} %{gh}.")
    else:
        if kq.f_tt > 0:
            d.append(f"[Hệ thống MANUAL] Người vận hành đặt: máy nén {_s(kq.f_tt)} Hz, quạt dàn lạnh "
                     f"{_s(kq.quat_lanh_tt, 0)} %, quạt dàn nóng {_s(kq.quat_nong_tt, 0)} %, phòng {_s(kq.t_phong_tt)} °C.")
        else:
            d.append("[Hệ thống MANUAL] Máy nén dừng (người vận hành tắt).")

    # 2. Van tiết lưu điện tử
    if kq.che_do_eev == "auto":
        if not kq.dang_chay and kq.ngat != "LP":
            d.append(f"[EEV AUTO] Máy nén dừng → van về vị trí chờ {XUNG_CHO} xung.")
        else:
            f = max(kq.f_tt, 15.0)
            d.append(f"[EEV AUTO] Xung tiền định = {XUNG_DM} × {_s(FF_K, 2)} × ({_s(f)}/{_s(F_DM, 0)})^{_s(FF_N, 2)}"
                     f" × [1 {_hs(FF_TN)}×({_s(ts.t_ngoai)} − {_s(T_NGOAI_DM, 0)})]"
                     f" × [1 {_hs(FF_TP)}×({_s(kq.t_phong_tt)} − {_s(T_PHONG_DM, 0)})]"
                     f" × [1 {_hs(FF_SH)}×({_s(kq.sh_dat)} − {_s(SH_DM, 0)})] = {_s(kq.xung_ff, 0)} xung.")
            d.append(f"Đo SH = TH hút − TH dàn = {_s(kq.diem['1'].T)} − {_s(kq.Te)} = {_s(kq.SH)} K "
                     f"(mục tiêu {_s(kq.sh_dat)} K) → hiệu chỉnh {_dau(kq.xung - kq.xung_ff, 0)} xung "
                     f"→ {_s(kq.xung, 0)} xung ({_s(kq.xung / 100, 2)} vòng, độ mở {_s(do_mo_eev(kq.xung) * 100, 0)} %).")
            if kq.td_bao_ve:
                d.append(f"TD = {_s(kq.T_day)} °C vượt ngưỡng {_s(ts.td_dk, 0)} °C → mở thêm van để hạ TD "
                         f"(giữ SH ≥ {_s(SH_MIN_TD, 0)} K).")
            if kq.van_bao_hoa == "max":
                d.append(f"Van chạm giới hạn trên {XUNG_MAX} xung, SH vẫn lớn hơn mục tiêu → nghi thiếu gas / nghẹt đường lỏng.")
            elif kq.van_bao_hoa == "min":
                d.append(f"Van chạm giới hạn dưới {XUNG_MIN_AUTO} xung, SH vẫn nhỏ hơn mục tiêu.")
    else:
        dong = " – kim van chưa rời đế, van đóng kín" if kq.xung <= XUNG_CHET else ""
        d.append(f"[EEV MANUAL] Người vận hành đặt {_s(kq.xung, 0)} xung ({_s(kq.xung / 100, 2)} vòng, "
                 f"độ mở {_s(do_mo_eev(kq.xung) * 100, 0)} %){dong}.")

    # 3. Cảm biến và bảo vệ
    if kq.dang_chay:
        d.append(f"Cảm biến: TH lỏng {_s(kq.diem['3'].T)} °C → SC = tk − TH lỏng = {_s(kq.Tc)} − {_s(kq.diem['3'].T)} "
                 f"= {_s(kq.Tc - kq.diem['3'].T)} K; TD {_s(kq.T_day)} °C (ngắt ở {_s(TD_BAO_VE, 0)} °C).")
    tt = MOI_CHAT[kq.moi_chat]
    if kq.ngat == "HP":
        d.append(f"Bảo vệ: Pk = {_s((kq.Pc - P_ATM) / 1e5, 2)} bar ≥ ngưỡng HP {_s((tt['hp_trip'] - P_ATM) / 1e5, 1)} bar → ngắt máy nén.")
    elif kq.ngat == "LP":
        d.append(f"Bảo vệ: Po ≤ ngưỡng LP {_s((tt['lp_trip'] - P_ATM) / 1e5, 2)} bar → ngắt máy nén.")
    elif kq.ngat == "TD":
        d.append(f"Bảo vệ: TD = {_s(kq.T_day)} °C ≥ {_s(TD_BAO_VE, 0)} °C → ngắt máy nén.")
    return d


def ban_ghi(kq: KetQua, ts: ThongSo, kich_ban: str, an: bool) -> dict:
    """Một dòng nhật ký."""
    bar = lambda P: round((P - P_ATM) / 1e5, 2)                 # noqa: E731
    gio = datetime.now(_TZ) if _TZ else datetime.now()
    chay = kq.dang_chay
    return {
        "Thời gian": gio.strftime("%d/%m/%Y %H:%M:%S"),
        "Chế độ HT": "AUTO" if kq.che_do_ht == "auto" else "MANUAL",
        "EEV": "AUTO" if kq.che_do_eev == "auto" else "MANUAL",
        "Môi chất": kq.moi_chat,
        "Tình trạng thiết bị": "(ẩn – chế độ kiểm tra)" if an else kich_ban,
        "Remote": tom_tat_remote(ts) if kq.che_do_ht == "auto" else "—",
        "t cài đặt (°C)": round(kq.t_dat, 1) if kq.che_do_ht == "auto" else None,
        "t phòng (°C)": round(kq.t_phong_tt, 1),
        "t ngoài (°C)": round(ts.t_ngoai, 1),
        "Tần số (Hz)": round(kq.f_tt, 1),
        "Quạt DL (%)": round(kq.quat_lanh_tt),
        "Quạt DN (%)": round(kq.quat_nong_tt),
        "Xung EEV": round(kq.xung),
        "Xung tiền định": round(kq.xung_ff) if kq.che_do_eev == "auto" and chay else None,
        "to (°C)": round(kq.Te, 1) if chay else None,
        "tk (°C)": round(kq.Tc, 1) if chay else None,
        "Po (bar)": bar(kq.Pe),
        "Pk (bar)": bar(kq.Pc),
        "SH (K)": round(kq.SH, 1) if chay else None,
        "SC (K)": round(kq.Tc - kq.diem["3"].T, 1) if chay else None,
        "TD (°C)": round(kq.T_day, 1),
        "I (A)": round(kq.I, 2),
        "Qo (kW)": round(kq.Qo, 2),
        "COP": round(kq.COP, 2),
        "Trạng thái": trang_thai(kq),
        "Diễn giải điều khiển": " | ".join(giai_thich(kq, ts)),
        "Cảnh báo": " | ".join(kq.canh_bao),
    }


def khoa_ban_ghi(r: dict) -> tuple:
    """Hai bản ghi trùng khóa thì không ghi lặp."""
    return tuple(v for k, v in r.items() if k not in ("Thời gian",))


def xuat_txt(nhat_ky: list[dict], tieu_de: str) -> str:
    dong = [tieu_de, "=" * max(len(x) for x in tieu_de.split("\n")), ""]
    for i, r in enumerate(nhat_ky, 1):
        dong.append(f"[{i:03d}] {r['Thời gian']} · HT {r['Chế độ HT']} · EEV {r['EEV']} · {r['Môi chất']} · "
                    f"{r['Tình trạng thiết bị']}")
        dong.append(f"      Trạng thái: {r['Trạng thái']}")
        if r.get("Remote") not in (None, "—"):
            dong.append(f"      Remote: {r['Remote']}")
        dong.append(f"      f = {_s(r['Tần số (Hz)'])} Hz · quạt DL {r['Quạt DL (%)']} % · quạt DN {r['Quạt DN (%)']} % · "
                    f"EEV {r['Xung EEV']} xung · Po {_s(r['Po (bar)'], 2)} bar · Pk {_s(r['Pk (bar)'], 2)} bar · "
                    f"SH {_s(r['SH (K)'])} K · SC {_s(r['SC (K)'])} K · TD {_s(r['TD (°C)'])} °C · "
                    f"I {_s(r['I (A)'], 2)} A · Qo {_s(r['Qo (kW)'], 2)} kW")
        for g in r["Diễn giải điều khiển"].split(" | "):
            dong.append(f"      › {g}")
        if r["Cảnh báo"]:
            for c in r["Cảnh báo"].split(" | "):
                dong.append(f"      ⚠ {c}")
        dong.append("")
    return "\n".join(dong)
