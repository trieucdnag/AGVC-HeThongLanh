"""Giao diện chọn tình trạng máy (6 tình trạng – 4 nhóm của dự án AI chẩn đoán), chế độ kiểm tra và khung chấm chẩn đoán.
Dùng chung cho chế độ mô phỏng theo thời gian và chế độ trạng thái xác lập."""
from __future__ import annotations

import random

import streamlit as st

from . import su_co_ai as sa

MAC_DINH = dict(sc_lop="binh_thuong", sc_bt=None, sc_s=0.6, ban_them={"bl": 0.0, "bn": 0.0},
                che_do_kt=False, dap_an=None, su_co_an={}, ket_qua_kt=None)


def khoi_tao(ss) -> None:
    for k, v in MAC_DINH.items():
        ss.setdefault(k, v)


def _gan(ds: list[float], s: float) -> float:
    return min(ds, key=lambda x: abs(x - s))


def _doi_lop() -> None:
    ss = st.session_state
    B = sa.bien_the(ss.sc_lop)
    ss.sc_bt = B["ma"] if B else None
    ss.sc_s = _gan(sa.muc_s(ss.sc_lop, ss.sc_bt), 0.6)
    ss.ban_them = {"bl": 0.0, "bn": 0.0}


def _doi_bt() -> None:
    ss = st.session_state
    ss.sc_s = _gan(sa.muc_s(ss.sc_lop, ss.sc_bt), ss.sc_s)
    ss.ban_them = {"bl": 0.0, "bn": 0.0}


def _doi_s() -> None:
    st.session_state.ban_them = {"bl": 0.0, "bn": 0.0}


def hien_tai(ss) -> tuple[str, str | None, float]:
    """(mã tình trạng, mã nguyên nhân, mức độ s) đang mô phỏng – chế độ kiểm tra: tình trạng ẩn."""
    if ss.che_do_kt and ss.dap_an:
        d = ss.dap_an
        return d["lop"], d["bt"], d["s"]
    return ss.sc_lop, ss.sc_bt, float(ss.sc_s)


def thong_so(ss) -> dict:
    """Thông số sự cố đầy đủ cho mô hình (độ bẩn đặt thêm ở Chế độ Manual của mô phỏng theo thời gian: lấy mức lớn hơn)."""
    sc = sa.su_co(*hien_tai(ss))
    if not ss.che_do_kt:
        bt = ss.get("ban_them") or {}
        sc["ban_dan_lanh"] = max(sc["ban_dan_lanh"], float(bt.get("bl", 0.0)))
        sc["ban_dan_nong"] = max(sc["ban_dan_nong"], float(bt.get("bn", 0.0)))
    return sc


def mo_ta(ss) -> str:
    return sa.mo_ta(*hien_tai(ss))


def thanh_ben(sb, ss, tao_ngau_nhien, thoat) -> None:
    """Khối «Tình trạng máy» và «Chế độ kiểm tra» trên thanh bên."""
    if ss.che_do_kt:
        sb.markdown("### 🎓 Chế độ kiểm tra đang bật")
        sb.info("Tình trạng máy đã được ẩn (một trong 6 tình trạng của bộ chẩn đoán AI, mức độ ngẫu nhiên). Bật máy, "
                "quan sát T gió hồi, T gió cấp, T dàn lạnh, công suất điện (4 cảm biến của bộ chẩn đoán), đồng hồ áp suất, "
                "dòng điện… rồi chẩn đoán ở khung bên dưới.")
        sb.button("Thoát chế độ kiểm tra", on_click=thoat, width="stretch")
        return
    sb.markdown("### 🛠️ Tình trạng máy")
    sb.caption("Danh mục 6 tình trạng – 4 nhóm triệu chứng của dự án AI chẩn đoán máy điều hòa (ESP32 + PZEM-004T + 3 × DS18B20).")
    sb.selectbox("Tình trạng (đầu ra của MLP)", sa.MA_LOP, key="sc_lop", on_change=_doi_lop,
                 format_func=lambda m: f"{sa.MA_LOP.index(m)}. {sa.lop(m)['ten']}")
    L = sa.lop(ss.sc_lop)
    if L["bien_the"]:
        if ss.sc_bt not in [b["ma"] for b in L["bien_the"]]:
            ss.sc_bt = L["bien_the"][0]["ma"]
        if len(L["bien_the"]) > 1:
            sb.selectbox("Nguyên nhân (cùng dấu hiệu, gộp một tình trạng)", [b["ma"] for b in L["bien_the"]], key="sc_bt",
                     on_change=_doi_bt, format_func={b["ma"]: b["ten"] for b in L["bien_the"]}.get)
        ds = sa.muc_s(ss.sc_lop, ss.sc_bt)
        if ss.sc_s not in ds:
            ss.sc_s = _gan(ds, float(ss.sc_s))
        B = sa.bien_the(ss.sc_lop, ss.sc_bt)
        sb.select_slider("Mức độ s (0 = máy chuẩn, 1 = nặng nhất đã lập bảng)", ds, key="sc_s",
                         format_func=lambda s: f"{float(s):.2f}".replace(".", ","), on_change=_doi_s,
                         help="Cùng thang mức độ với dự án chẩn đoán: giá trị thông số nội suy tuyến tính giữa các mức đã lập bảng "
                              "trạng thái. Cảnh báo của bộ chẩn đoán bắt đầu từ s ≈ 0,2.")
        v = sa.gia_tri(ss.sc_lop, ss.sc_bt, ss.sc_s)
        sb.caption(f"**{B['ten']}**: {v:.0f} {B['dv']}  \nNhóm triệu chứng: **{sa.nhom_cua(ss.sc_lop)}**")
        with sb.expander("Khuyến nghị xử lý"):
            st.write(L["khuyen"])
    bt = ss.get("ban_them") or {}
    if bt.get("bl", 0) > 0 or bt.get("bn", 0) > 0:
        sb.caption(f"Độ bẩn đặt ở Chế độ Manual đang cộng thêm: dàn lạnh {bt['bl']:.0f} %, dàn nóng {bt['bn']:.0f} % "
                   "(chọn lại tình trạng để bỏ).")
    sb.markdown("### 🎓 Chế độ kiểm tra")
    sb.button("Tạo sự cố ngẫu nhiên (ẩn tình trạng)", on_click=tao_ngau_nhien, width="stretch",
              help="Chọn ngẫu nhiên 1 trong 6 tình trạng (kể cả bình thường), nguyên nhân và mức độ s 0,40 – 1,00.")


def ngau_nhien(ss) -> None:
    """Đặt tình trạng ẩn cho chế độ kiểm tra."""
    L = random.choice(sa.LOP)
    B = random.choice(L["bien_the"]) if L["bien_the"] else None
    s = round(random.uniform(0.40, 1.0) / 0.05) * 0.05 if B else 0.0
    d = dict(lop=L["ma"], bt=B["ma"] if B else None, s=round(s, 2))
    ss.update(che_do_kt=True, dap_an=d, su_co_an=sa.su_co(d["lop"], d["bt"], d["s"]), ket_qua_kt=None)


def thoat_kt(ss) -> None:
    ss.update(che_do_kt=False, dap_an=None, su_co_an={}, ket_qua_kt=None)


def khung_chan_doan(ss) -> None:
    """Khung chẩn đoán của sinh viên ở chế độ kiểm tra: chọn 1 trong 6 tình trạng, chấm theo tình trạng và theo nhóm."""
    with st.container(border=True):
        st.markdown("#### 🎓 Chẩn đoán của sinh viên")
        c1, c2 = st.columns([3, 1])
        chon = c1.selectbox("Theo em, máy đang ở tình trạng nào?", sa.MA_LOP, index=None, placeholder="Chọn chẩn đoán…",
                            format_func=lambda m: f"{sa.MA_LOP.index(m)}. {sa.lop(m)['ten']}")
        if c2.button("Kiểm tra đáp án", width="stretch", disabled=chon is None):
            ss.ket_qua_kt = chon
        if not ss.ket_qua_kt:
            return
        d = ss.dap_an
        L = sa.lop(d["lop"])
        dap = f"**{L['ten']}**"
        if d["bt"]:
            B = sa.bien_the(d["lop"], d["bt"])
            dap += (f" – nguyên nhân: {B['ten']}, mức độ s = {d['s']:.2f}".replace(".", ",")
                    + f" ({sa.gia_tri(d['lop'], d['bt'], d['s']):.0f} {B['dv']})")
        if ss.ket_qua_kt == d["lop"]:
            st.success(f"Chính xác. Đáp án: {dap}.")
        elif sa.lop(ss.ket_qua_kt)["nhom"] == L["nhom"]:
            st.warning(f"Đúng nhóm triệu chứng «{sa.NHOM[L['nhom']]}» nhưng chưa đúng tình trạng. "
                       f"Em chọn: {sa.lop(ss.ket_qua_kt)['ten']}. Đáp án: {dap}.")
        else:
            st.error(f"Chưa đúng. Em chọn: {sa.lop(ss.ket_qua_kt)['ten']}. Đáp án: {dap}. "
                     f"Nhóm triệu chứng: {sa.NHOM[L['nhom']]}.")
        st.caption(f"Khuyến nghị: {L['khuyen']} · Đối chiếu thẻ «Dấu hiệu nhận biết sự cố» ở chế độ 📊 Trạng thái xác lập.")
