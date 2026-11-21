"""Giao diện chế độ THỰC TẾ: số đo từ mô hình qua MQTT (HiveMQ) → sơ đồ hoạt cảnh, đồ thị, chẩn đoán."""
from __future__ import annotations

import io
import json
from datetime import timedelta

import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from .gia_lap import BoGiaLap
from .mo_phong import BAO_DONG
from .su_co import SU_CO
from .so_do import tao_html
from .thuc_te import KHOA, DON_VI_AP, dung_lai, chan_doan_cua_so

VI_DU = {"P1": 13.6, "P2": 0.62, "P3": 0.58, "P4": 3.58, "P5": 0.66, "TT1": -18.2, "TT2": 2.4, "TT3": -24.5,
         "TT4": -2.0, "TT5": 2.1, "TT6": 8.3, "TT7": 18.0, "TT8": 24.5, "TT9": 9.8, "TT10": 94.0, "TT11": 30.1,
         "TT12": 30.0, "FI1": 9.8, "FI2": 7.5, "I": 1.34, "W": 0.74, "MN": 1, "SV1": 1, "SV2": 1, "SV3": 0,
         "QN": 1, "QM": 1, "QD": 1, "EH": 0}


def _fig(gh: pd.DataFrame) -> go.Figure:
    fig = make_subplots(rows=5, cols=1, shared_xaxes=True, vertical_spacing=0.03,
                        subplot_titles=["Nhiệt độ không khí buồng (°C)",
                                        "Nhiệt độ bão hòa: ngưng tụ, ống hút, vào máy nén, từng dàn (°C)",
                                        "Lưu lượng: lỏng qua dàn (đo, L/h) · gas nóng KVC và phun lỏng (ước tính, kg/h)",
                                        "Độ quá nhiệt ra dàn (K) · nhiệt độ hơi hút, đầu đẩy (°C, trục phải)",
                                        "Công suất điện (kW), năng suất lạnh (kW), dòng điện (A)"],
                        row_heights=[0.2, 0.22, 0.2, 0.2, 0.18],
                        specs=[[{}], [{}], [{}], [{"secondary_y": True}], [{}]])
    x = gh["Thời gian"]
    for c, ten, mau in (("T_kk_d", "Buồng đông TT1", "#4c8dff"), ("T_kk_m", "Buồng mát TT2", "#20c997")):
        fig.add_trace(go.Scatter(x=x, y=gh[c], name=ten, line=dict(color=mau, width=1.5)), 1, 1)
    for c, ten, mau in (("Tc", "tk (P1)", "#ff6b6b"), ("Te_hut", "ống hút (P2)", "#adb5bd"),
                        ("Te_mn", "vào máy nén (P3)", "#7048e8"), ("Te_m", "dàn mát (P4)", "#20c997"),
                        ("Te_d", "dàn đông (P5)", "#4c8dff")):
        fig.add_trace(go.Scatter(x=x, y=gh[c], name=ten, line=dict(color=mau, width=1.2)), 2, 1)
    for c, ten, mau, k in (("V_d", "FI1 nhánh đông (L/h)", "#4c8dff", 1), ("V_m", "FI2 nhánh mát (L/h)", "#20c997", 1),
                           ("m_bp", "Gas nóng KVC (kg/h)", "#e64980", 3600), ("m_inj", "Phun lỏng (kg/h)", "#fab005", 3600)):
        fig.add_trace(go.Scatter(x=x, y=gh[c] * k, name=ten, line=dict(color=mau, width=1.2,
                                                                      dash="dot" if k > 1 else None)), 3, 1)
    for c, ten, mau in (("SH_d", "SH dàn đông", "#4c8dff"), ("SH_m", "SH dàn mát", "#20c997")):
        fig.add_trace(go.Scatter(x=x, y=gh[c], name=ten, line=dict(color=mau, width=1.2)), 4, 1, secondary_y=False)
    for c, ten, mau in (("T_hut", "Hơi hút TT9", "#15aabf"), ("T_day", "Đầu đẩy TT10", "#e03131")):
        fig.add_trace(go.Scatter(x=x, y=gh[c], name=ten, line=dict(color=mau, width=1.1, dash="dash")), 4, 1,
                      secondary_y=True)
    fig.add_trace(go.Scatter(x=x, y=gh["W"], name="Điện (kW)", line=dict(color="#ff6b6b", width=1.2)), 5, 1)
    fig.add_trace(go.Scatter(x=x, y=gh["Q_m"] + gh["Q_d"], name="Năng suất lạnh (kW)",
                             line=dict(color="#4dabf7", width=1.2)), 5, 1)
    fig.add_trace(go.Scatter(x=x, y=gh["I"], name="Dòng điện (A)", line=dict(color="#868e96", width=1, dash="dot")), 5, 1)
    fig.update_layout(height=1150, margin=dict(l=10, r=10, t=40, b=30), hovermode="x unified",
                      legend=dict(x=1.02, y=1, xanchor="left", font=dict(size=11)))
    return fig


def thanh_ben_mqtt(st, ss, sb, CFG, luu_cau_hinh, feed, paho) -> dict:
    """Thanh bên: thông số kết nối HiveMQ, lưu cấu hình, cửa sổ hiển thị. Trả về các thông số đã chọn."""
    mc = CFG["mqtt"]
    sb.markdown("### 📡 Kết nối MQTT – HiveMQ")
    if paho is None:
        sb.error("Chưa cài thư viện paho-mqtt (pip install paho-mqtt).")
    with sb.expander("Cấu hình broker", expanded=not mc.get("password")):
        host = st.text_input("Host", mc["host"])
        c1, c2 = st.columns(2)
        port = c1.number_input("Cổng", 1, 65535, int(mc["port"]))
        topic = c2.text_input("Topic", mc["topic"])
        c1, c2 = st.columns(2)
        tls = c1.checkbox("TLS", bool(mc["tls"]))
        ws = c2.checkbox("WebSocket", bool(mc["websocket"]), help="HiveMQ Cloud WebSocket: cổng 8884")
        user = st.text_input("Username", mc["username"])
        pw = st.text_input("Password", mc["password"], type="password")
        ds_dv = list(DON_VI_AP)
        dv_ap = st.selectbox("Đơn vị áp suất trong gói tin", ds_dv,
                             index=ds_dv.index(mc.get("pressure_unit", "bar (dư)")) if mc.get("pressure_unit") in ds_dv else 0)
        refresh = st.slider("Chu kỳ làm mới (s)", 2, 30, int(mc.get("refresh_s", 5)))
        if st.button("💾 Lưu cấu hình", help="Ghi vào config.json cạnh phần mềm – lần sau tự điền"):
            ok, msg = luu_cau_hinh(dict(host=host, port=int(port), topic=topic, tls=tls, websocket=ws, username=user,
                                        password=pw, pressure_unit=dv_ap, refresh_s=int(refresh)))
            (st.success if ok else st.error)(msg)
    if not pw:
        sb.warning("Chưa nhập Password HiveMQ – mở mục *Cấu hình broker* để nhập.")
    bo = feed.gia_lap
    if bo is not None and not bo.dang_chay:              # giả lập lỗi khi tính: báo rồi trả về MQTT
        sb.error(bo.trang_thai)
        feed.tat_gia_lap()
        bo = None
    if bo is not None:
        sb.markdown("### 🧪 Giả lập mô hình")
        sb.info(f"**{bo.trang_thai}** – số đo do phần mềm tự tạo, MQTT tạm ngắt.  \n"
                + (f"Kịch bản: **{bo.ten_su_co}**" if not ss.get("gl_an") else "Kịch bản: **ẩn** (luyện chẩn đoán)")
                + (f" · sự cố xuất hiện lúc {bo.t_su_co_that:%H:%M:%S}" if bo.t_su_co_that and not ss.get("gl_an")
                   else "")
                + f"  \nTốc độ ×{bo.toc_do:g} · mỗi {bo.chu_ky:g} s một gói tin")
        if ss.get("gl_an"):
            with sb.expander("👁️ Xem đáp án"):
                st.markdown(f"**{bo.ten_su_co}**"
                            + (f" – xuất hiện lúc {bo.t_su_co_that:%H:%M:%S}" if bo.t_su_co_that else ""))
        sb.button("⏹️ Dừng giả lập – quay lại MQTT", width="stretch", on_click=feed.tat_gia_lap)
    elif paho is not None and host and "xxxxxxxx" not in host:
        feed.connect(host, port, tls, ws, user, pw, topic)
    sb.slider("Hiển thị khoảng thời gian gần nhất (phút)", 5, 240, step=5, key="tt_cua_so")
    sb.toggle("Tự làm mới", key="tt_auto")
    if sb.button("🗑️ Xóa lịch sử số đo", width="stretch"):
        feed.xoa()
    return dict(topic=topic, dv_ap=dv_ap, refresh=refresh, keys=mc.get("keys", {k: k for k in KHOA}))


def _bat_gia_lap(ss, feed, topic, cd):
    """Callback nút «Chạy giả lập»: chạy trước lần chạy lại kịch bản nên đặt được khóa tt_auto của thanh bên."""
    key = ss.get("gl_su_co", "binh_thuong")
    if ss.get("gl_ngau_nhien"):
        import random
        key = random.choice([k for k in SU_CO if k != "binh_thuong"])
        ss.gl_an = True
    else:
        ss.gl_an = bool(ss.get("gl_an_chon"))
    sc = SU_CO[key]
    muc = ss.get(f"gl_muc_{key}", sc.muc.mac_dinh if sc.muc else None)
    feed.bat_gia_lap(BoGiaLap(feed, topic, cd, key, muc, tre_phut=float(ss.get("gl_tre", 5)),
                              toc_do=float(ss.get("gl_toc_do", 1)), chu_ky=float(ss.get("gl_chu_ky", 3)),
                              nap_san_phut=float(ss.get("gl_nap_san", 15))))
    ss.tt_auto = True                                      # số đo đến liên tục → bật tự làm mới
    ss._tt_trong = True


def _khung_gia_lap(st, ss, cd, feed, topic):
    """Khi chưa có số đo MQTT: chọn kịch bản và chạy giả lập mô hình ngay trong phần mềm."""
    with st.container(border=True):
        st.markdown("#### 🧪 Chạy giả lập mô hình (khi chưa có dữ liệu MQTT)")
        st.caption("Phần mềm tự mô phỏng mô hình với giá trị đặt ở thanh bên rồi nạp số đo theo đúng khuôn dạng gói "
                   "tin – sơ đồ, đồ thị, chẩn đoán làm việc như khi nhận dữ liệu thật. Không cần broker, không cần mạng; "
                   "MQTT tạm ngắt trong lúc giả lập.")
        c1, c2 = st.columns([3, 2])
        ngau_nhien = c2.toggle("🎲 Sự cố ngẫu nhiên (ẩn tên)", key="gl_ngau_nhien",
                               help="Luyện chẩn đoán: sinh viên đọc số đo, tìm sự cố; xem đáp án ở thanh bên.")
        key = c1.selectbox("Kịch bản", list(SU_CO), key="gl_su_co", format_func=lambda k: SU_CO[k].ten,
                           disabled=ngau_nhien)
        if not ngau_nhien:
            c2.checkbox("Ẩn tên sự cố trên thanh bên", key="gl_an_chon")
        sc = SU_CO[key]
        c = st.columns(4)
        if sc.muc and not ngau_nhien:
            m = sc.muc
            c[0].slider(f"{m.nhan} ({m.don_vi})", float(m.min), float(m.max), float(m.mac_dinh), float(m.buoc),
                        key=f"gl_muc_{key}")
        c[1].number_input("Sự cố xuất hiện sau (phút)", 0, 120, 5, key="gl_tre",
                          disabled=key == "binh_thuong" and not ngau_nhien)
        c[2].selectbox("Tốc độ phát lại", [1, 2, 5, 10], key="gl_toc_do", format_func=lambda v: f"×{v}",
                       help="×1: đúng nhịp thời gian thực của mô hình; ×5, ×10: tua nhanh để thấy diễn biến dài.")
        c[3].number_input("Nạp sẵn lịch sử (phút)", 0, 60, 15, step=5, key="gl_nap_san",
                          help="Số liệu của khoảng thời gian này được tạo ngay để đồ thị và chẩn đoán có dữ liệu.")
        st.select_slider("Chu kỳ gửi gói tin (s)", [1, 2, 3, 5], value=3, key="gl_chu_ky")
        st.button("🧪 Chạy giả lập mô hình", type="primary", on_click=_bat_gia_lap, args=(ss, feed, topic, cd))


def che_do_thuc_te(st, ss, cd, kn, feed, ti):
    fmt = ti["fmt"]
    topic, dv_ap, refresh, keys = kn["topic"], kn["dv_ap"], kn["refresh"], kn["keys"]

    _tieu_de = ti.get("tieu_de")
    _mo_ta = ("Chế độ **thông số thực tế**: số đo của mô hình gửi qua MQTT (HiveMQ Cloud) được dựng lại thành chu "
               "trình trên sơ đồ hoạt cảnh, đồ thị lgP-h và đồ thị diễn biến; lưu lượng gas nóng KVC và phun lỏng được "
               "ước tính từ đặc tính máy nén; mô hình chuẩn (không sự cố) được giải với cùng điều kiện để so sánh.")
    if _tieu_de:
        _tieu_de("Mô hình điều khiển và giả lập sự cố hệ thống kho lạnh", _mo_ta)
    else:
        st.title("Mô hình điều khiển và giả lập sự cố hệ thống kho lạnh")
        st.caption(_mo_ta)

    def khung():
        vals, last, hist = feed.snapshot()
        bo = feed.gia_lap
        trang_thai = f"{bo.trang_thai} (nội bộ, MQTT tạm ngắt)" if bo is not None else feed.status
        st.caption(f"Trạng thái kết nối: **{trang_thai}** · topic `{topic}` · "
                   + (f"gói tin cuối lúc {last:%H:%M:%S} · {len(hist)} mẫu trong bộ nhớ" if last else "chưa có dữ liệu"))
        if hist and ss.get("_tt_trong"):                  # vừa có dữ liệu: vẽ lại cả trang (ẩn khối giả lập)
            ss._tt_trong = False
            st.rerun(scope="app")
        if bo is not None and not hist:
            st.info(f"{bo.trang_thai} rồi nạp số đo giả lập (vài giây đến vài chục giây).")
            return
        if bo is not None:
            st.warning("🧪 **Đang hiển thị số đo GIẢ LẬP** do phần mềm tạo – không phải số đo của mô hình thật. "
                       "Dừng giả lập ở thanh bên để nhận lại dữ liệu MQTT.", icon="🧪")
        if not hist:
            st.info("Chưa nhận được số đo. Kiểm tra kết nối, topic và bộ thu thập dữ liệu của mô hình. "
                    "Gói tin JSON mẫu (áp suất bar dư, nhiệt độ °C, lưu lượng L/h, trạng thái 0/1):")
            st.code(json.dumps(VI_DU, ensure_ascii=False), language="json")
            st.caption("Chạy thử qua broker (kiểm tra cả đường truyền): `python gia_lap_mo_hinh.py` – gửi kết quả mô "
                       "phỏng lên cùng topic.")
            return
        moc = last - timedelta(minutes=int(ss.tt_cua_so))
        hs = [r for r in hist if r["_t"] >= moc]
        kq = dung_lai(hs, keys, dv_ap, cd)
        g = kq["ghi"]
        n = len(g["t"])
        i = n - 1
        tu = (pd.Timestamp(last) - pd.Timestamp(last).normalize()).total_seconds() - g["t"][-1]
        tuoi = (pd.Timestamp.now() - pd.Timestamp(last)).total_seconds()
        if tuoi > 60:
            st.warning(f"Không có gói tin mới trong {tuoi:.0f} s – số liệu đang hiển thị là cũ.", icon="⚠️")
        c = st.columns(6)
        c[0].metric("Buồng đông TT1", f"{fmt(g['T_kk_d'][i])} °C", f"đặt {fmt(cd.dong_dat)} °C", delta_color="off")
        c[1].metric("Buồng mát TT2", f"{fmt(g['T_kk_m'][i])} °C", f"đặt {fmt(cd.mat_dat)} °C", delta_color="off")
        c[2].metric("Áp suất đẩy P1", f"{fmt(g['P_day'][i], 2)} bar", f"tk {fmt(g['Tc'][i])} °C", delta_color="off")
        c[3].metric("Áp suất hút P2", f"{fmt(g['P_hut'][i], 2)} bar", f"{fmt(g['Te_hut'][i])} °C", delta_color="off")
        c[4].metric("Máy nén", "CHẠY" if g["mn"][i] == 1 else "DỪNG",
                    f"{fmt(g['W'][i], 2)} kW · {fmt(g['I'][i], 2)} A", delta_color="off")
        c[5].metric("KVC (ước tính)", f"{fmt(g['kvc'][i], 0)} %", f"{fmt(g['m_bp'][i] * 3600, 1)} kg/h gas nóng",
                    delta_color="off")
        ti["nhung_html"](tao_html(kq, nen=ti["nen"], don_vi=ti["don_vi"], bat_dau=g["t"][-1] / 3600,
                                  nguon=f"SỐ ĐO THỰC TẾ – MQTT · gói tin lúc {last:%H:%M:%S}", t0=tu), height=1420)
        tab1, tab2, tab3, tab4, tab5 = st.tabs(["🔍 Chẩn đoán – so sánh mô hình chuẩn", "📈 Diễn biến",
                                                "🔢 Số đo hiện tại", "📜 Nhật ký sự kiện", "🧾 Khuôn dạng gói tin"])
        with tab1:
            bang, ds, ch = chan_doan_cua_so(kq["mau"], cd, n=min(240, len(kq["mau"])))
            st.markdown("##### Dấu hiệu bất thường (tổng hợp trên các mẫu gần nhất khi máy nén chạy)")
            for muc, nd, nn, dem in ds:
                if muc == "ok":
                    st.success(nd)
                else:
                    (st.error if muc == "alarm" else st.warning if muc == "warn" else st.info)(
                        f"**{nd}** · xuất hiện {dem} mẫu  \nNguyên nhân có thể: {nn}")
            st.markdown("##### So sánh số đo với mô hình chuẩn (cùng nhiệt độ phòng, nhiệt độ buồng, trạng thái van)")
            if ch is None:
                st.info("Máy nén đang dừng – chưa có điều kiện so sánh.")
            st.dataframe(pd.DataFrame([{
                "Đại lượng": b["ten"], "Số đo": fmt(b["do"], b["n"]), "Mô hình chuẩn": fmt(b["chuan"], b["n"]),
                "Sai lệch": fmt(b["lech"], b["n"]), "Đơn vị": b["dv"]} for b in bang]), hide_index=True, width="stretch")
            st.caption("Mô hình chuẩn dùng giá trị đặt ở thanh bên (KVP, KVC, KVL, KVR, độ quá nhiệt TXV…). Sai lệch lớn "
                       "và kéo dài là dấu hiệu sự cố; đối chiếu thẻ dấu hiệu sự cố ở chế độ mô phỏng.")
        with tab2:
            gh = pd.DataFrame({k: v for k, v in g.items()})
            gh["Thời gian"] = [r["_t"] for r in hs]
            st.plotly_chart(_fig(gh), width="stretch")
            buf = io.StringIO()
            pd.DataFrame([{**{"Thời gian": r["_t"]}, **{k: r.get(keys.get(k, k)) for k in KHOA}} for r in hs]) \
                .to_csv(buf, index=False)
            st.download_button("⬇️ Tải số đo (CSV)", buf.getvalue().encode("utf-8-sig"),
                               file_name="AGVC_DieuKhienSuCoKhoLanh_so_do.csv", mime="text/csv")
        with tab3:
            st.dataframe(pd.DataFrame([{"Khóa": keys.get(k, k), "Đại lượng": ten, "Giá trị": vals.get(keys.get(k, k)),
                                        "Đơn vị": dv if dv != "bar" else dv_ap}
                                       for k, (ten, dv) in KHOA.items()]), hide_index=True, width="stretch", height=780)
            thieu = [keys.get(k, k) for k in KHOA if keys.get(k, k) not in vals]
            if thieu:
                st.caption("Chưa nhận các khóa: " + ", ".join(thieu) + " – phần mềm dùng giá trị suy ra hoặc mặc định.")
        with tab4:
            ev = kq["su_kien"]
            st.dataframe(pd.DataFrame([{"Thời điểm": (hs[0]["_t"] + timedelta(seconds=e[0])).strftime("%H:%M:%S"),
                                        "Nhóm": e[1], "Nội dung": e[2],
                                        "Mức": "Báo động" if e[3] == "alarm" else "Thông tin"} for e in ev][::-1]),
                         hide_index=True, width="stretch", height=480)
            bd = 0
            for b in g["bd"]:
                bd |= b
            if bd:
                st.caption("Báo động đã xuất hiện: " + "; ".join(t for j, (_, t) in enumerate(BAO_DONG) if bd & (1 << j)))
        with tab5:
            st.markdown("Bộ thu thập dữ liệu của mô hình (PLC, ESP32…) gửi **một gói tin JSON** lên topic "
                        f"`{topic}` mỗi 1–5 giây. Có thể gửi thiếu khóa; tên khóa đổi được trong `config.json` "
                        "(mục `mqtt.keys`).")
            st.dataframe(pd.DataFrame([{"Khóa": k, "Đại lượng": ten, "Đơn vị": dv} for k, (ten, dv) in KHOA.items()]),
                         hide_index=True, width="stretch", height=420)
            st.code(json.dumps(VI_DU, ensure_ascii=False), language="json")

    _, _, hist0 = feed.snapshot()
    if not hist0 and feed.gia_lap is None:
        ss._tt_trong = True
        _khung_gia_lap(st, ss, cd, feed, topic)

    if ss.tt_auto:
        st.fragment(run_every=max(2, int(refresh)))(khung)()
    else:
        khung()
