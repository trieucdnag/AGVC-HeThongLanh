"""Chế độ MÔ PHỎNG THEO THỜI GIAN của app máy điều hòa Inverter (giao diện Streamlit).

Python lập bảng trạng thái xác lập (core/thoi_gian.py) rồi giao cho component chạy trong trình duyệt:
remote, bo mạch dàn lạnh – dàn nóng, máy nén biến tần, van EEV, quạt DC, phòng nhiệt – ẩm; tua nhanh, nhật ký, đồ thị.
"""
from __future__ import annotations

import numpy as np
import streamlit as st

from .mo_hinh import ThongSo, SH_DAT_MD, TD_DK_MD
from . import thoi_gian as tg
from . import su_co_ai as sa
from . import giao_dien_su_co as gd


@st.cache_data(max_entries=60, show_spinner=False)
def _luoi_muc(_lay_he_thong, mc: str, btu: int, khoa: str | None, v: float) -> dict:
    """Bảng trạng thái xác lập ở một mức đã lập bảng: máy chuẩn (lập sẵn) → bộ đệm trên đĩa (dùng chung tên tệp với
    dự án chẩn đoán) → tính bằng CoolProp rồi ghi đệm."""
    sc = dict(sa.MAC_DINH)
    if khoa:
        sc[khoa] = float(v)
    if khoa is None or abs(float(v) - sa.MAC_DINH[khoa]) < 1e-9:
        co_san = tg.luoi_chuan(mc, btu)
        if co_san:
            return co_san
    L = sa.doc_bang(mc, btu, sc)
    if L is None:
        L = tg.lap_luoi(_lay_he_thong(mc, btu), btu, sc, song_song=True)
        sa.ghi_bang(mc, btu, sc, L)
    return L


def _luoi(_lay_he_thong, mc: str, btu: int, ma_lop: str, ma_bt: str | None, s: float) -> dict:
    """Bảng cho tình trạng (ma_lop, ma_bt) ở mức độ s: nội suy tuyến tính giữa hai mức lân cận – như su_co.tao_D
    của dự án chẩn đoán, nên tín hiệu cảm biến khớp với dữ liệu huấn luyện MLP."""
    B = sa.bien_the(ma_lop, ma_bt)
    if B is None or s <= 0:
        return _luoi_muc(_lay_he_thong, mc, btu, None, 0.0)
    lv, v = sa.bang_muc(B), sa.gia_tri(ma_lop, ma_bt, s)
    for i in range(len(lv) - 1):
        lo, hi = lv[i], lv[i + 1]
        if min(lo, hi) - 1e-9 <= v <= max(lo, hi) + 1e-9:
            break
    a = (v - lo) / (hi - lo)
    L0 = _luoi_muc(_lay_he_thong, mc, btu, B["khoa"], lo)
    if a < 1e-6:
        return L0
    L1 = _luoi_muc(_lay_he_thong, mc, btu, B["khoa"], hi)
    if a > 1 - 1e-6:
        return L1
    return {k: [round(x0 + a * (x1 - x0), 5) for x0, x1 in zip(L0[k], L1[k])] for k in L0}


@st.cache_data(max_entries=20, show_spinner=False)
def _dinh_muc(_lay_he_thong, mc: str, btu: int):
    k = _lay_he_thong(mc, btu).tinh(ThongSo(moi_chat=mc, cong_suat_btu=btu, che_do_eev="auto", sh_dat=SH_DAT_MD,
                                            td_dk=TD_DK_MD, tan_so=60.0))
    return k


@st.cache_data(max_entries=60, show_spinner=False)
def _luoi_tay(_lay_he_thong, mc: str, btu: int, su_co: tuple, tn: float, tp: float, eev_tay: bool, qn) -> dict:
    return tg.lap_luoi_tay(_lay_he_thong(mc, btu), btu, dict(su_co), tn, tp, eev_tay, qn)


def _nhan_tay():
    """Chế độ Manual: trình duyệt yêu cầu bảng trạng thái cho điều kiện đặt tay (t ngoài trời, t gió vào dàn lạnh,
    độ bẩn hai dàn, quạt dàn nóng, chế độ van EEV)."""
    ss = st.session_state
    v = (ss.get("tg_mp") or {}).get("tay") or {}
    if not v:
        return
    if v.get("tat"):
        ss.tg_tay = None
        return
    qn = float(v.get("qn", -1))
    ss.tg_tay = dict(tn=round(float(v["tn"]) * 2) / 2, tp=round(float(v["tp"]) * 2) / 2,
                     bl=float(int(v.get("bl", 0))), bn=float(int(v.get("bn", 0))),
                     qn=qn if qn >= 0 else -1.0, eev="tay" if v.get("eev") == "tay" else "auto")


def _nhan_chup():
    ss = st.session_state
    v = (ss.get("tg_mp") or {}).get("chup") or {}
    if not v:
        return
    f = int(v.get("f", 0))
    chay = bool(v.get("chay")) and f > 0
    eev_tay = v.get("eev") == "manual"
    if not ss.che_do_kt and v.get("bl") is not None:          # độ bẩn hai dàn đặt ở Chế độ Manual
        ss.ban_them = {"bl": float(v["bl"]), "bn": float(v["bn"])}
    ss.update(che_do_mp="xac_lap", che_do_ht="Manual", che_do_eev="Manual" if eev_tay else "Auto", chay=chay,
              xung_eev=int(np.clip(v.get("xung", ss.xung_eev), 0, 450)) if eev_tay else ss.xung_eev,
              tan_so=int(np.clip(f if chay else 60, 15, 100)),
              quat_lanh=int(np.clip(v.get("ql", 100), 0, 100)) if v.get("ql", 0) > 0 else 100,
              quat_nong=int(np.clip(v.get("qn", 100), 0, 100)) if chay else 100,
              t_phong=float(np.clip(round(v.get("tp", 27) * 2) / 2, 18, 32)),
              t_ngoai=float(np.clip(round(v.get("tn", 35) * 2) / 2, 20, 46)))
    ss.tg_bao = (f"📌 Đã nhận trạng thái lúc **{v.get('gio', '')}** từ mô phỏng theo thời gian: phòng {v.get('tp')} °C, "
                 f"ngoài trời {v.get('tn')} °C, máy nén {f} Hz, quạt dàn lạnh {v.get('ql')} %, quạt dàn nóng {v.get('qn')} % "
                 + ("" if chay else "(lúc đó máy nén không chạy – đặt sẵn 60 Hz, máy nén tắt) ")
                 + f"– chế độ vận hành Manual, van EEV {'Manual ' + str(int(v.get('xung', 0))) + ' xung' if eev_tay else 'Auto'}. Bấm ⏱️ Quay lại mô phỏng theo thời gian để mô phỏng tiếp "
                   "(mô phỏng bắt đầu lại từ đầu).")


def hien_thi(st_, moi_chat, cong_suat, don_vi, nen, lay_he_thong):
    """Chế độ mô phỏng theo thời gian. Khung cài đặt (môi chất, năng suất, tình trạng máy) do app.py vẽ phía trên."""
    ss = st.session_state
    kt = ss.che_do_kt

    # ------------------------------ dữ liệu ------------------------------
    ma_lop, ma_bt, muc = gd.hien_tai(ss)
    su_co = {k: round(float(v), 1) for k, v in sa.su_co(ma_lop, ma_bt, muc).items()}
    with st.spinner("Đang lập bảng trạng thái xác lập của máy cho tình trạng thiết bị này (máy nhiều nhân nhanh hơn; khoảng 10 – 60 giây)…"):
        luoi = _luoi(lay_he_thong, moi_chat, cong_suat, ma_lop, ma_bt, float(muc))
    ht = lay_he_thong(moi_chat, cong_suat)
    kq_dm = _dinh_muc(lay_he_thong, moi_chat, cong_suat)
    phong = tg.thong_so_phong(ss.dien_tich, ss.so_nguoi, ss.cach_nhiet, ss.nang, ss.tn_max, ss.bien_thien,
                              ss.t_dau, ss.rh_dau, ss.gio_dau)
    dv = {"bar": "bar", "psi": "psi", "kgf/cm²": "kgf", "MPa": "MPa"}.get(don_vi.split(" ")[0], "bar")
    luoi_tay = None
    T = ss.get("tg_tay")
    if isinstance(T, dict):
        sc_tay = dict(su_co)                    # độ bẩn hai dàn theo Chế độ Manual (chế độ kiểm tra: không thấp hơn sự cố ẩn)
        sc_tay["ban_dan_lanh"] = max(sc_tay.get("ban_dan_lanh", 0.0), T["bl"]) if kt else T["bl"]
        sc_tay["ban_dan_nong"] = max(sc_tay.get("ban_dan_nong", 0.0), T["bn"]) if kt else T["bn"]
        with st.spinner("Đang lập bảng trạng thái cho điều kiện đặt ở Chế độ Manual (vài giây, lần đầu)…"):
            luoi_tay = _luoi_tay(lay_he_thong, moi_chat, cong_suat, tuple(sorted(sc_tay.items())), T["tn"], T["tp"],
                                 T["eev"] == "tay", T["qn"] if T["qn"] >= 0 else None)
        luoi_tay = dict(luoi_tay, bl=T["bl"], bn=T["bn"], qn=T["qn"], eev=T["eev"])
    D = tg.du_lieu(ht, kq_dm, luoi, phong, su_co, kt, nen, dv, ss.tg_reset, cong_suat, luoi_tay)

    # ------------------------------ giao diện chính ------------------------------
    st.caption("Bấm **ON/OFF** trên remote để bật máy. Bo mạch dàn lạnh so sánh nhiệt độ phòng với nhiệt độ đặt và gửi lệnh "
               "tần số qua dây truyền thông; bo mạch dàn nóng khởi động mềm máy nén biến tần, đổi tần số dần dần, điều khiển "
               "van EEV giữ độ quá nhiệt, quạt DC theo tần số và nhiệt độ ngoài trời, bảo vệ áp thấp – áp cao – nhiệt độ đầu đẩy. "
               "Đổi tình trạng máy ở khung cài đặt phía trên khi máy đang chạy để quan sát phản ứng của hệ thống. "
               "Chọn **Chế độ Manual – Đặt điều kiện vận hành** trên thanh công cụ của mô phỏng để tự đặt nhiệt độ ngoài trời, nhiệt độ gió vào "
               "dàn lạnh và điều khiển van EEV Auto hoặc Manual (đặt số xung).")
    comp = st.components.v2.component("agvc_inverter_tg", html="<div></div>", css=tg.CSS, js=tg.JS)
    comp(key="tg_mp", data=D, on_chup_change=_nhan_chup, on_tay_change=_nhan_tay)

    with st.expander("ℹ️ Board mạch điều khiển", expanded=False):
        st.markdown(f"""
**Board mạch dàn lạnh** (TH phòng ở cửa gió hồi, TH dàn giữa dàn lạnh):
- **Thermostat:** Δt = phòng − đặt hiệu lực. Máy nén chạy khi Δt ≥ +0,5 K; dừng (thermo-OFF) khi Δt ≤ {tg.DT_TAT:+.0f} K;
  khởi động lại phải chờ **trễ bảo vệ 3 phút**.
- **Tần số yêu cầu** gửi qua dây S: tăng tuyến tính theo Δt, từ {tg.F_MIN_AUTO:.0f} Hz (Δt ≤ 0) tới {tg.F_MAX_AUTO:.0f} Hz (Δt ≥ {tg.DT_MAX:.0f} K).
  TURBO: tần số cao nhất, quạt cao, đặt hiệu lực 16 °C trong 20 phút · ECO: ≤ {tg.F_MAX_ECO:.0f} Hz · DRY: ≤ {tg.F_MAX_DRY:.0f} Hz, quạt rất thấp ·
  SLEEP: đặt hiệu lực +{tg.SLEEP_DT:.0f} K sau 1 giờ, quạt thấp.
- **Quạt dàn lạnh DC** (Auto): 60 – 100 % theo Δt; khi thermo-OFF chạy {tg.QL_THERMO_OFF:.0f} %.
- **Chống đóng băng:** TH dàn < 2 °C → bo mạch dàn lạnh giảm dần tần số yêu cầu (0,5 Hz/s, tăng lại 0,1 Hz/s khi dàn ấm lên); TH dàn < −1 °C quá 2 phút → dừng máy nén; TH dàn ≥ 7 °C → cho chạy lại.

**Board mạch dàn nóng (inverter):**
- **Khởi động mềm:** tần số tăng 0,5 Hz/s trong 60 s đầu, sau đó ≤ 1 Hz/s; giảm ≤ 2 Hz/s.
- **Van EEV:** động cơ bước ~16 xung/s, về vị trí chờ {tg.XUNG_CHO} xung khi máy nén dừng; khi chạy giữ độ quá nhiệt {SH_DAT_MD:.0f} K.
- **Quạt dàn nóng DC:** 35 – 100 % theo tần số và nhiệt độ ngoài trời.
- **Hạn chế tần số:** khi TD > {tg.TD_BAO_VE - 10:.0f} °C hoặc áp ngưng > 92 % ngưỡng áp cao, tần số giảm dần.
- **Bảo vệ:** TD ≥ {tg.TD_BAO_VE:.0f} °C, áp cao, áp thấp kéo dài 20 s → dừng máy nén, chờ 3 phút rồi tự chạy lại; màn hình dàn lạnh nhấp nháy mã lỗi.""")
    with st.expander("ℹ️ 🏠 Mô phỏng vận hành – không gian điều hòa", expanded=False):
        st.markdown("""
Nút **🏠 Mô phỏng vận hành** trên sơ đồ: máy vận hành trong phòng – mặt cắt đứng, mô hình dòng khí 2D lấy từ app Mô phỏng tính
nhiệt lượng (qua app MophongACNonInverterforAI): Navier–Stokes không nén, lưới 5 cm, lực nổi Boussinesq, dàn lạnh treo tường.
- **Lấy từ máy:** lưu lượng gió cấp = tốc độ quạt dàn lạnh DC × hệ số gió theo độ bẩn lưới lọc, dàn lạnh, lồng sóc; nhiệt độ gió cấp;
  đảo gió; máy nén chạy – nghỉ, tần số (kể cả giảm tần số chống đóng băng, hạn chế TD / áp cao, bảo vệ); quạt dàn nóng (hỏng: có lệnh
  nhưng không quay).
- **Nguồn nhiệt** theo tải của mô hình phòng: tường bao, mái – trần, người, thiết bị, nắng; nhiệt độ trung bình phòng bám theo mô phỏng chính.
- **Bảng số đo:** trạng thái máy nén, tốc độ quạt, lưu lượng gió cấp (m³/h, % định mức – đỏ khi gió thấp hơn tốc độ quạt do bẩn),
  quạt dàn nóng, nhiệt độ gió hồi – gió cấp, nhiệt độ và vận tốc trung bình vùng làm việc, gió lùa, ΔT đầu – cổ chân (ASHRAE 55),
  tải nhiệt vào phòng, năng suất lạnh hiện đang cấp, công suất điện (PZEM).
- Bấm vào phòng để thả khói thử; rê chuột để đọc nhiệt độ, vận tốc.""")
