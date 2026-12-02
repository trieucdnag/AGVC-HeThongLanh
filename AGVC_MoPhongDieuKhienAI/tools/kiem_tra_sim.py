"""kiem_tra_sim.py – Đối chiếu lõi JavaScript (sim.js) với môi trường Python của bộ huấn luyện
(tools/huan_luyen/moi_truong_ac_inverter.py + bộ AI-MLP trong bo_dieu_khien.py), cùng bước 1 giây.
Cần Node.js.   Chạy trong thư mục tools:  python kiem_tra_sim.py
"""
import json, subprocess, sys, tempfile
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "huan_luyen")); sys.path.insert(0, str(HERE))
import build                                                        # noqa: E402
from moi_truong_ac_inverter import MoiTruongACInverter, tao_du_lieu  # noqa: E402
import bo_dieu_khien as B                                           # noqa: E402

GIAY = 2 * 86400
du = json.loads((HERE / "du_lieu.json").read_text(encoding="utf-8")); du["mlp"] = build.doc_mlp()
D_js = dict(cfg=du["cfg"], G=du["G"], luoi=du["luoi"], tc=du["tc"], phong=du["phong"], phong_kw=du["phong_kw"], mlp=du["mlp"])
K = dict(tn_max=35.0, bien_thien=True, bien_do=8.0, nang=True, gio_dau=8, t_dau=30.0, rh_dau=70, tset=25.0,
         su_co="chuan", nguoi="lich")
# lịch người: tạo bằng hàm của sim.js để hai bên dùng chung
lich = json.loads(subprocess.run(["node", "-e", "const S=require('./sim.js');console.log(JSON.stringify(S.taoLich('giadinh',3,3)))"],
                                 cwd=HERE, capture_output=True, text=True, check=True).stdout)
with tempfile.TemporaryDirectory() as td:
    vao, ra = Path(td) / "vao.json", Path(td) / "ra.json"
    vao.write_text(json.dumps(dict(D=D_js, K=K, lich=lich, kieu=["bo_mach", "ai"], giay=GIAY, nap_ls=True)))
    subprocess.run(["node", str(HERE / "kiem_tra_sim.mjs"), str(vao), str(ra)], check=True)
    J = json.loads(ra.read_text())


def tao_env(kieu):
    env = MoiTruongACInverter(dieu_khien="bo_mach" if kieu == "bo_mach" else "ngoai", dt=1.0,
                              D=tao_du_lieu("R32", 12000, None, build.PHONG))
    env.lich_nguoi = lambda t: lich[int((8 * 3600 + t) // 86400) % len(lich)][int((8 * 3600 + t) // 3600) % 24]
    env.reset(t_dau=30.0, rh_dau=70, gio_dau=8)
    env.remote(on=True, tset=25.0)
    return env


mlp = B.MoHinhMLP(str(build.MLP_NPZ))
for kieu in ["bo_mach", "ai"]:
    env, ls, bo, r, qd = tao_env(kieu), B.LichSu5Phut(), B.BoAI_MLP(mlp), [], []
    for _ in range(61):
        ls.them(env.Ta, False)
    env.lenh_ql = 55.0
    for s in range(GIAY):
        t = int(round(env.t))
        if t % 5 == 0:
            ls.them(env.Ta, env.cmd)
        if kieu == "ai" and t % 60 == 0:
            o = env.quan_sat()
            f, q = bo.quyet_dinh(o, ls, 25.0)
            env.lenh_f, env.lenh_ql = f, q
            qd.append([t, f, q])
        env.buoc(1.0)
        if int(round(env.t)) % 60 == 0:
            r.append([env.t, env.Ta, env.f, env.E, env.xung, env.d["T2"]])
    P, Jr = np.array(r), np.array(J[kieu]["r"])
    print(f"\n== {kieu}: {GIAY // 3600} giờ, bước 1 s ==")
    for i, ten in enumerate(["T phòng", "f", "E (kWh)", "xung EEV", "T đẩy"], start=1):
        print(f"  {ten:<9} max |JS − Python| = {np.abs(P[:, i] - Jr[:, i]).max():.2e}")
    print(f"  Điện năng: JS {Jr[-1, 3]:.4f} | Python {P[-1, 3]:.4f} kWh; khởi động: JS {J[kieu]['so_kd']} | Python {env.so_lan_khoi_dong}")
    if kieu == "ai":
        jq = [(a, b, c) for a, b, c, _ in J[kieu]["qd"]]
        khac = sum(1 for x, y in zip(jq, qd) if (x[1], x[2]) != (y[1], y[2]))
        print(f"  Quyết định AI: {len(qd)} lần, khác nhau {khac} lần; tự kiểm tra MLP (JS) sai lệch {J[kieu]['tu_kiem_tra']:.1e}")
