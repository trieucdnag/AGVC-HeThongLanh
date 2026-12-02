"""Dựng mophong_dieu_khien_ai.html từ tools/template.html.

Nhúng vào trang:
  - logo trường (base64);
  - lõi mô phỏng tools/sim.js (hệ thống lạnh + bộ điều khiển, dùng chung với bài kiểm tra Node);
  - dữ liệu tools/du_lieu.json: cấu hình máy R32 12.000 BTU/h, đa thức môi chất, vòm bão hòa, phòng 16 m²,
    BẢNG TRẠNG THÁI XÁC LẬP của hệ thống lạnh cho từng kịch bản sự cố (tính bằng mô hình CoolProp của
    AGVC_MoPhongAC_Inverter/core – cùng mô hình với app Mô phỏng AC Inverter) và trọng số mạng MLP đã huấn luyện
    (tools/huan_luyen/ket_qua/model_ac_inverter.npz).

Chạy trong thư mục tools:
    python build.py              # dùng du_lieu.json đã có (nhanh)
    python build.py --lap-lai    # tính lại toàn bộ bảng trạng thái (cần CoolProp, khoảng 1 – 5 phút)
"""
import argparse
import base64
import io
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
APP = HERE.parent
CORE_APP = APP.parent / "AGVC_MoPhongAC_Inverter"          # app gốc: mô hình hệ thống lạnh Inverter
DU_LIEU = HERE / "du_lieu.json"
MLP_NPZ = HERE / "huan_luyen" / "ket_qua" / "model_ac_inverter.npz"

MOI_CHAT, BTU = "R32", 12000
PHONG = dict(dien_tich=16, so_nguoi=2, cach_nhiet="Trung bình", nang=True, tn_max=35.0, bien_thien=True,
             t_dau=30.0, rh_dau=70, gio_dau=8)
# Kịch bản sự cố: tên hiển thị + mức sự cố (khóa giống app Mô phỏng AC Inverter)
SU_CO = {
    "chuan": ("Máy chuẩn – không sự cố", {}),
    "gas70": ("Thiếu gas – còn 70 % định mức", {"luong_gas": 70}),
    "gas50": ("Thiếu gas nặng – còn 50 % định mức", {"luong_gas": 50}),
    "bannong": ("Dàn nóng bẩn 70 %", {"ban_dan_nong": 70}),
    "banlanh": ("Dàn lạnh – lưới lọc bẩn 70 %", {"ban_dan_lanh": 70}),
    "quatnong": ("Quạt dàn nóng yếu – tối đa 40 %", {"quat_nong": 40}),
}


def lap_du_lieu():
    sys.path.insert(0, str(CORE_APP))
    from core.mo_hinh import HeThongLanh, ThongSo, MAC_DINH_SU_CO, SH_DAT_MD, TD_DK_MD
    from core import thoi_gian as tg

    ht = HeThongLanh(MOI_CHAT, BTU)
    kq_dm = ht.tinh(ThongSo(moi_chat=MOI_CHAT, cong_suat_btu=BTU, che_do_eev="auto", sh_dat=SH_DAT_MD,
                            td_dk=TD_DK_MD, tan_so=60.0))
    phong = tg.thong_so_phong(**PHONG)
    luoi = {}
    for k, (ten, sc) in SU_CO.items():
        muc = {kk: float(v) for kk, v in MAC_DINH_SU_CO.items()}
        muc.update({kk: float(v) for kk, v in sc.items()})
        g = tg.luoi_chuan(MOI_CHAT, BTU) if not sc else None
        if g is None:
            print(f"  lập bảng trạng thái: {ten} …", flush=True)
            g = tg.lap_luoi(ht, BTU, muc, song_song=True)
        luoi[k] = dict(ten=ten, v=g, sc=dict(quat_nong=muc["quat_nong"], quat_lanh=muc["quat_lanh"]))
    D = tg.du_lieu(ht, kq_dm, luoi["chuan"]["v"], phong, MAC_DINH_SU_CO, False, "den", "bar", 0, BTU, None)
    return dict(cfg=D["cfg"], G=dict(q=D["G"]["q"], f=D["G"]["f"], tn=D["G"]["tn"], tp=D["G"]["tp"]),
                luoi=luoi, tc=D["tc"], vom=D["vom"], phong=phong, phong_kw=PHONG)


def doc_mlp():
    import numpy as np
    z = np.load(MLP_NPZ)
    r = lambda a: [float(f"{v:.7g}") for v in np.asarray(a, float).ravel()]   # noqa: E731
    nl = int(z["n_layers"])
    lop = []
    for i in range(nl):
        W = np.asarray(z[f"W{i}"], float)
        lop.append(dict(n_in=int(W.shape[0]), n_out=int(W.shape[1]), W=r(W), b=r(z[f"b{i}"])))
    return dict(x_mean=r(z["x_mean"]), x_scale=r(z["x_scale"]), y_mean=r(z["y_mean"]), y_scale=r(z["y_scale"]),
                x_min=r(z["x_min"]), x_max=r(z["x_max"]), lop=lop, test_x=r(z["test_x"]), test_y=r(z["test_y"]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lap-lai", action="store_true", help="tính lại bảng trạng thái xác lập")
    a = ap.parse_args()
    if a.lap_lai or not DU_LIEU.exists():
        print("Lập dữ liệu hệ thống lạnh từ", CORE_APP)
        du = lap_du_lieu()
        DU_LIEU.write_text(json.dumps(du, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    du = json.loads(DU_LIEU.read_text(encoding="utf-8"))
    du["mlp"] = doc_mlp()

    from PIL import Image
    im = Image.open(APP / "logo_truong.png").convert("RGBA")
    im.thumbnail((160, 160))
    buf = io.BytesIO()
    im.save(buf, "PNG", optimize=True)
    t = (HERE / "template.html").read_text(encoding="utf-8")
    t = t.replace("__LOGO__", "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode())
    t = t.replace("__SIM__", (HERE / "sim.js").read_text(encoding="utf-8"))
    t = t.replace("__DATA__", json.dumps(du, ensure_ascii=False, separators=(",", ":")))
    (APP / "mophong_dieu_khien_ai.html").write_text(t, encoding="utf-8")
    print("Đã ghi mophong_dieu_khien_ai.html –", len(t), "ký tự")


if __name__ == "__main__":
    main()
