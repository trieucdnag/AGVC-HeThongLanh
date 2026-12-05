"""Giao diện chọn tình trạng máy (6 tình trạng – 4 nhóm của dự án AI chẩn đoán) – đặt trên trang chính (app không dùng thanh bên).
Dùng chung cho chế độ mô phỏng theo thời gian và chế độ trạng thái xác lập."""
from __future__ import annotations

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


def khung_tinh_trang(cot, ss) -> None:
    """Khối «Tình trạng máy» trên trang chính. cot: 3 cột [tình trạng, nguyên nhân, mức độ s]."""
    c_tt, c_nn, c_muc = cot
    c_tt.selectbox("🛠️ Tình trạng máy (đầu ra của MLP)", sa.MA_LOP, key="sc_lop", on_change=_doi_lop,
                   format_func=lambda m: f"{sa.MA_LOP.index(m)}. {sa.lop(m)['ten']}",
                   help="Danh mục 6 tình trạng – 4 nhóm triệu chứng của dự án AI chẩn đoán máy điều hòa "
                        "(ESP32 + PZEM-004T + 3 × DS18B20).")
    L = sa.lop(ss.sc_lop)
    if not L["bien_the"]:
        c_nn.caption("Nguyên nhân: –")
        c_muc.caption(f"Nhóm triệu chứng: **{sa.nhom_cua(ss.sc_lop)}**")
    else:
        if ss.sc_bt not in [b["ma"] for b in L["bien_the"]]:
            ss.sc_bt = L["bien_the"][0]["ma"]
        if len(L["bien_the"]) > 1:
            c_nn.selectbox("Nguyên nhân", [b["ma"] for b in L["bien_the"]], key="sc_bt", on_change=_doi_bt,
                           format_func={b["ma"]: b["ten"] for b in L["bien_the"]}.get,
                           help="Các nguyên nhân cho dấu hiệu giống nhau trên 4 cảm biến được gộp chung một tình trạng.")
        else:
            c_nn.caption(f"Nguyên nhân: **{L['bien_the'][0]['ten']}**")
        ds = sa.muc_s(ss.sc_lop, ss.sc_bt)
        if ss.sc_s not in ds:
            ss.sc_s = _gan(ds, float(ss.sc_s))
        B = sa.bien_the(ss.sc_lop, ss.sc_bt)
        c_muc.select_slider("Mức độ s", ds, key="sc_s", format_func=lambda s: f"{float(s):.2f}".replace(".", ","),
                            on_change=_doi_s,
                            help="0 = máy chuẩn, 1 = mức nặng nhất đã lập bảng. Cùng thang mức độ với dự án chẩn đoán: giá trị "
                                 "thông số nội suy tuyến tính giữa các mức đã lập bảng trạng thái. Cảnh báo của bộ chẩn đoán "
                                 "bắt đầu từ s ≈ 0,2.")
        v = sa.gia_tri(ss.sc_lop, ss.sc_bt, ss.sc_s)
        c_muc.caption(f"{B['ten']}: **{v:.0f} {B['dv']}** · nhóm **{sa.nhom_cua(ss.sc_lop)}**")
    bt = ss.get("ban_them") or {}
    if bt.get("bl", 0) > 0 or bt.get("bn", 0) > 0:
        c_nn.caption(f"Độ bẩn đặt ở Chế độ Manual đang cộng thêm: dàn lạnh {bt['bl']:.0f} %, dàn nóng {bt['bn']:.0f} % "
                     "(chọn lại tình trạng để bỏ).")
