"""Chế độ MÔ PHỎNG THEO THỜI GIAN của app máy điều hòa Inverter (giao diện Streamlit).

Python lập bảng trạng thái xác lập (core/thoi_gian.py) rồi giao cho component chạy trong trình duyệt:
remote, bo mạch dàn lạnh – dàn nóng, máy nén biến tần, van EEV, quạt DC, phòng nhiệt – ẩm; tua nhanh, nhật ký, đồ thị.
"""
from __future__ import annotations

import numpy as np
import streamlit as st

from .mo_hinh import ThongSo, MAC_DINH_SU_CO, SH_DAT_MD, TD_DK_MD
from . import thoi_gian as tg

SU_CO_TG = ("luong_gas", "ban_dan_nong", "ban_dan_lanh", "nghet_tiet_luu", "may_nen_yeu", "eev_ket", "quat_nong", "quat_lanh")


@st.cache_data(max_entries=40, show_spinner=False)
def _luoi(_lay_he_thong, mc: str, btu: int, su_co: tuple) -> dict:
    sc = dict(su_co)
    if all(abs(sc[k] - MAC_DINH_SU_CO[k]) < 1e-9 for k in SU_CO_TG):
        co_san = tg.luoi_chuan(mc, btu)
        if co_san:
            return co_san
    return tg.lap_luoi(_lay_he_thong(mc, btu), btu, sc, song_song=True)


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
        ss.ban_dan_lanh, ss.ban_dan_nong = int(v["bl"]), int(v["bn"])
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


def hien_thi(st_, sb, moi_chat, cong_suat, don_vi, nen, lay_he_thong, KICH_BAN, GIOI_HAN,
             tao_su_co_ngau_nhien, thoat_kiem_tra, ap_dung_kich_ban):
    ss = st.session_state
    kt = ss.che_do_kt
    # ------------------------------ thanh bên ------------------------------
    if not kt:
        sb.markdown("### 🛠️ Kịch bản sự cố")
        sb.selectbox("Chọn kịch bản", list(KICH_BAN), key="kich_ban", on_change=ap_dung_kich_ban)
        with sb.expander("Tình trạng thiết bị (điều chỉnh mức độ)"):
            st.slider("Lượng gas nạp (% định mức)", 40, 140, key="luong_gas")
            st.slider("Mức bẩn dàn nóng (%)", 0, 100, key="ban_dan_nong")
            st.slider("Mức bẩn dàn lạnh / lọc gió (%)", 0, 100, key="ban_dan_lanh")
            st.slider("Mức nghẹt van tiết lưu / phin lọc (%)", 0, 90, key="nghet_tiet_luu")
            st.slider("Mức suy giảm máy nén (%)", 0, 80, key="may_nen_yeu")
            st.slider("Van EEV hỏng – kim van kẹt tại (xung)", 0, 450, step=5, key="eev_ket",
                      help="Cuộn dây / động cơ bước của van EEV hỏng: kim van đứng yên tại vị trí này, bo mạch vẫn phát xung "
                           "nhưng van không đổi độ mở. 0 = van bình thường.")
            st.slider("Quạt dàn nóng – tốc độ tối đa còn đạt (%)", 0, 100, key="tg_qn")
            st.slider("Quạt dàn lạnh – tốc độ tối đa còn đạt (%)", 0, 100, key="tg_ql")
            st.caption("Mỗi tình trạng thiết bị mới cần lập lại bảng trạng thái xác lập (khoảng 10 – 60 giây tùy máy, chỉ lần đầu).")
        sb.markdown("### 🎓 Chế độ kiểm tra")
        sb.button("Tạo sự cố ngẫu nhiên (ẩn nguyên nhân)", on_click=tao_su_co_ngau_nhien, width="stretch")
    else:
        sb.markdown("### 🎓 Chế độ kiểm tra đang bật")
        sb.info("Nguyên nhân sự cố đã được ẩn, mô phỏng khởi động lại. Bật máy bằng remote, quan sát đồng hồ áp suất, dòng điện, "
                "tần số máy nén, số xung EEV, nhiệt độ gió cấp… rồi chẩn đoán ở khung bên dưới.")
        sb.button("Thoát chế độ kiểm tra", on_click=thoat_kiem_tra, width="stretch")

    # ------------------------------ dữ liệu ------------------------------
    if kt:
        su_co = {**MAC_DINH_SU_CO, **ss.su_co_an}
    else:
        su_co = {k: float(ss[k]) for k in SU_CO_TG if k not in ("quat_nong", "quat_lanh")}
        su_co.update(quat_nong=float(ss.tg_qn), quat_lanh=float(ss.tg_ql))
    su_co = {k: round(float(v), 1) for k, v in su_co.items()}
    with st.spinner("Đang lập bảng trạng thái xác lập của máy cho tình trạng thiết bị này (máy nhiều nhân nhanh hơn; khoảng 10 – 60 giây)…"):
        luoi = _luoi(lay_he_thong, moi_chat, cong_suat, tuple(sorted(su_co.items())))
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
    st.markdown("## ❄️ Mô phỏng hoạt động máy điều hòa không khí Inverter")
    st.caption("Bấm **ON/OFF** trên remote để bật máy. Bo mạch dàn lạnh so sánh nhiệt độ phòng với nhiệt độ đặt và gửi lệnh "
               "tần số qua dây truyền thông; bo mạch dàn nóng khởi động mềm máy nén biến tần, đổi tần số dần dần, điều khiển "
               "van EEV giữ độ quá nhiệt, quạt DC theo tần số và nhiệt độ ngoài trời, bảo vệ áp thấp – áp cao – nhiệt độ đầu đẩy. "
               "Đổi tình trạng thiết bị ở thanh bên khi máy đang chạy để quan sát phản ứng của hệ thống. "
               "Chọn **Chế độ Manual – Đặt điều kiện vận hành** trên thanh công cụ của mô phỏng để tự đặt nhiệt độ ngoài trời, nhiệt độ gió vào "
               "dàn lạnh và điều khiển van EEV Auto hoặc Manual (đặt số xung).")
    comp = st.components.v2.component("agvc_inverter_tg", html="<div></div>", css=tg.CSS, js=tg.JS)
    comp(key="tg_mp", data=D, on_chup_change=_nhan_chup, on_tay_change=_nhan_tay)

    if kt:
        with st.container(border=True):
            st.markdown("#### 🎓 Chẩn đoán của sinh viên")
            c1, c2 = st.columns([3, 1])
            chon = c1.selectbox("Theo em, máy đang gặp tình trạng nào?", list(KICH_BAN), index=None,
                                placeholder="Chọn chẩn đoán…")
            if c2.button("Kiểm tra đáp án", width="stretch", disabled=chon is None):
                ss.ket_qua_kt = chon
            if ss.ket_qua_kt:
                if ss.ket_qua_kt == ss.dap_an:
                    st.success(f"Chính xác: **{ss.dap_an}**.")
                else:
                    st.error(f"Chưa đúng. Em chọn: {ss.ket_qua_kt}. Đáp án: **{ss.dap_an}**.")
                st.caption("Đối chiếu thẻ «Dấu hiệu nhận biết sự cố» ở chế độ 📊 Trạng thái xác lập để rút kinh nghiệm.")

    with st.expander("ℹ️ Bo mạch điều khiển và mô hình theo thời gian", expanded=False):
        st.markdown(f"""
**Bo mạch dàn lạnh** (TH phòng ở cửa gió hồi, TH dàn giữa dàn lạnh):
- **Thermostat:** Δt = phòng − đặt hiệu lực. Máy nén chạy khi Δt ≥ +0,5 K; dừng (thermo-OFF) khi Δt ≤ {tg.DT_TAT:+.0f} K;
  khởi động lại phải chờ **trễ bảo vệ 3 phút**.
- **Tần số yêu cầu** gửi qua dây S: tăng tuyến tính theo Δt, từ {tg.F_MIN_AUTO:.0f} Hz (Δt ≤ 0) tới {tg.F_MAX_AUTO:.0f} Hz (Δt ≥ {tg.DT_MAX:.0f} K).
  TURBO: tần số cao nhất, quạt cao, đặt hiệu lực 16 °C trong 20 phút · ECO: ≤ {tg.F_MAX_ECO:.0f} Hz · DRY: ≤ {tg.F_MAX_DRY:.0f} Hz, quạt rất thấp ·
  SLEEP: đặt hiệu lực +{tg.SLEEP_DT:.0f} K sau 1 giờ, quạt thấp.
- **Quạt dàn lạnh DC** (Auto): 60 – 100 % theo Δt; khi thermo-OFF chạy {tg.QL_THERMO_OFF:.0f} %.
- **Chống đóng băng:** TH dàn < −1 °C quá 2 phút → dừng máy nén; TH dàn ≥ 7 °C → cho chạy lại.

**Bo mạch dàn nóng (inverter):**
- **Khởi động mềm:** tần số tăng 0,5 Hz/s trong 60 s đầu, sau đó ≤ 1 Hz/s; giảm ≤ 2 Hz/s.
- **Van EEV:** động cơ bước ~16 xung/s, về vị trí chờ {tg.XUNG_CHO} xung khi máy nén dừng; khi chạy giữ độ quá nhiệt {SH_DAT_MD:.0f} K.
- **Quạt dàn nóng DC:** 35 – 100 % theo tần số và nhiệt độ ngoài trời.
- **Hạn chế tần số:** khi TD > {tg.TD_BAO_VE - 10:.0f} °C hoặc áp ngưng > 92 % ngưỡng áp cao, tần số giảm dần.
- **Bảo vệ:** TD ≥ {tg.TD_BAO_VE:.0f} °C, áp cao, áp thấp kéo dài 20 s → dừng máy nén, chờ 3 phút rồi tự chạy lại; màn hình dàn lạnh nhấp nháy mã lỗi.

**Chế độ Manual** (thanh công cụ của mô phỏng): nhiệt độ ngoài trời và nhiệt độ gió vào dàn lạnh (gió hồi) giữ cố định
theo thanh trượt – phòng không còn tự diễn biến; remote, thermostat, tần số, quạt vẫn do bo mạch điều khiển như thường.
Van EEV **Auto**: bo mạch giữ độ quá nhiệt {SH_DAT_MD:.0f} K. Van EEV **Manual**: người vận hành đặt số xung 0 – {tg.XUNG_MAX};
Python lập thêm bảng trạng thái xác lập theo số xung ({len(tg.LUOI_X)} mức) cho nhiệt độ đã đặt, trình duyệt nội suy theo vị trí
kim van thực tế (động cơ bước chạy ~16 xung/s). Đóng van quá nhỏ: SH tăng, áp thấp giảm, rơ-le LP có thể ngắt; mở quá lớn: SH ≈ 0,
hơi ẩm về máy nén, TD giảm.

**Mô hình:** Python lập bảng {len(tg.LUOI_QL)} × {len(tg.LUOI_F)} × {len(tg.LUOI_TN)} × {len(tg.LUOI_TP)} trạng thái xác lập
(quạt dàn lạnh × tần số × ngoài trời × gió hồi, van EEV tự động) cho tình trạng thiết bị đang chọn; trình duyệt nội suy theo
thời gian, thêm quán tính áp suất, nhiệt độ đầu đẩy, phòng 2 nút nhiệt + ẩm. Nút **📌 Phân tích trạng thái này** chuyển trạng thái
đang chạy sang chế độ 📊 Trạng thái xác lập để xem đồ thị lgP-h, điểm trạng thái, so sánh với máy chuẩn.""")
