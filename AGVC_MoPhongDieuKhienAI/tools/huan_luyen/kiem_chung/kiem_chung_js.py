"""
kiem_chung_js.py – Đối chiếu môi trường Python với hàm buoc() GỐC (JavaScript) của app.
Cần Node.js. Chạy:  python kiem_chung_js.py
"""
import json, subprocess, sys, time
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent)); sys.path.insert(0, str(HERE))
from moi_truong_ac_inverter import MoiTruongACInverter, tao_du_lieu, APP_DIR, rh
from kich_ban import PHONG, LENH, TONG_S

# 1. Trích phần lõi JS từ template của app và chạy bằng Node
src = (APP_DIR / "core" / "thoi_gian_template.html").read_text(encoding="utf-8").splitlines()
a = next(i for i, l in enumerate(src) if l.strip() == "<script>") + 1
b = next(i for i, l in enumerate(src) if l.startswith("function phatLenh"))
(HERE / "js_loi.js").write_text("\n".join(src[a:b]), encoding="utf-8")
D = tao_du_lieu("R32", 12000, None, PHONG)
json.dump(dict(D={k: v for k, v in D.items() if k != "_phong_kw"}, LENH=LENH, TONG_S=TONG_S),
          open(HERE / "D_kich_ban.json", "w"))
subprocess.run(["node", str(HERE / "chay_js.mjs")], check=True)
J = np.array(json.load(open(HERE / "ket_qua_js.json")))

# 2. Chạy Python với dt = 1 s (đúng như JS) và dt = 5 s (dùng khi huấn luyện)
def chay_py(dt):
    env = MoiTruongACInverter(dieu_khien="bo_mach", dt=dt, D=tao_du_lieu("R32", 12000, None, PHONG))
    k, out, t0 = 0, [], time.time()
    while env.t < TONG_S - 1e-6:
        while k < len(LENH) and LENH[k][0] <= env.t + 1e-9:
            env.remote(**LENH[k][1]); k += 1
        env.buoc(dt)
        if abs(env.t / 60 - round(env.t / 60)) < 1e-6:
            d = env.d
            out.append([env.t, env.Ta, rh(env.Ta, env.w), env.f, d["W"], env.Pdien, env.E, env.xung,
                        d["Te"], d["Tc"], d["T2"], env.ql, env.qn, int(env.chay)])
    return np.array(out), time.time() - t0

P1, s1 = chay_py(1.0)
P5, s5 = chay_py(5.0)
ten = ["t", "T_phòng", "RH", "f (Hz)", "W máy nén", "P điện", "E (kWh)", "xung EEV", "Te", "Tc", "T đẩy", "quạt DL", "quạt DN", "chạy"]
print(f"\nPython dt=1 s: {s1:.1f} s tính cho {TONG_S/3600:.0f} h  |  dt=5 s: {s5:.1f} s")
print(f"{'Đại lượng':<12}{'max|JS−Py(dt=1)|':>18}{'max|JS−Py(dt=5)|':>18}{'TB |JS−Py(dt=5)|':>18}")
for i in range(1, len(ten)):
    print(f"{ten[i]:<12}{np.abs(J[:, i] - P1[:, i]).max():>18.4f}{np.abs(J[:, i] - P5[:, i]).max():>18.4f}"
          f"{np.abs(J[:, i] - P5[:, i]).mean():>18.4f}")
print(f"\nĐiện năng 9 h: JS {J[-1,6]:.3f} kWh | Python dt=1 {P1[-1,6]:.3f} | dt=5 {P5[-1,6]:.3f}")
np.save(HERE / "ket_qua_py5.npy", P5)
