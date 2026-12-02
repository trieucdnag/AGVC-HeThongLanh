"""
03_so_sanh_bo_dieu_khien.py
-----------------------------------------------------------------------------
SO SÁNH 2 BỘ ĐIỀU KHIỂN trên môi trường AGVC_MoPhongAC_Inverter, cùng thời tiết – cùng lịch người:
  1. Bo mạch gốc của máy (thermostat + tần số theo Δt + quạt Auto)
  2. AI – MLP dự báo 10 phút + tối ưu (tần số, quạt)
    python 03_so_sanh_bo_dieu_khien.py --ngay 7 --seed 999
Lưu ý: số liệu trên mô phỏng dùng để kiểm tra thuật toán và minh hoạ, không thay cho đo trên máy thật.
-----------------------------------------------------------------------------
"""
import argparse, os
import numpy as np
from bo_dieu_khien import tao_moi_truong, LichSu5Phut, BoAI_MLP, MoHinhMLP, DT_DK, T_SET, RH_MAX


def chay(loai, ngay, seed, tset, mlp=None):
    env = tao_moi_truong(seed=seed, so_ngay=ngay, dieu_khien="bo_mach" if loai == "bo_mach" else "ngoai")
    env.remote(on=True, tset=tset)
    ls = LichSu5Phut()
    for _ in range(61):
        ls.them(env.Ta, False)
    bo = BoAI_MLP(mlp) if loai == "mlp" else None
    L = {k: [] for k in ["t", "T", "RH", "f", "ql", "P", "n"]}
    nong = lanh = am = 0.0
    so_buoc = int(DT_DK / env.dt)
    for k in range(int(ngay * 86400 / DT_DK)):
        o = env.quan_sat()
        if loai == "mlp":
            env.lenh_f, env.lenh_ql = bo.quyet_dinh(o, ls, tset)
        for _ in range(so_buoc):
            env.buoc(env.dt)
            ls.them(env.Ta, env.cmd)
            r = min(100.0, env.quan_sat()["RH_room"])
            nong += max(0.0, env.Ta - tset - 0.5) * env.dt / 3600
            lanh += max(0.0, tset - 1.5 - env.Ta) * env.dt / 3600
            am += (r > RH_MAX) * env.dt / 3600
        o = env.quan_sat()
        for key, v in zip(L, [o["t"], o["T_room"], min(100.0, o["RH_room"]), o["f_Hz"], o["ql"], o["P_kW"], o["so_nguoi"]]):
            L[key].append(v)
    kq = dict(E=env.E, Ttb=float(np.mean(L["T"])), nong=nong, lanh=lanh, am=am, start=env.so_lan_khoi_dong)
    return kq, {k: np.array(v) for k, v in L.items()}


def ve(logs, ngay_ve, tset, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10})
    TXT, TXT2, GRID, SURF = "#0b0b0b", "#52514e", "#e4e3df", "#fcfcfb"
    MAU = {"bo_mach": "#eb6834", "mlp": "#2a78d6"}
    TEN = {"bo_mach": "Bo mạch gốc", "mlp": "AI – MLP + tối ưu"}
    fig, axs = plt.subplots(4, 1, figsize=(12, 10), sharex=True, facecolor=SURF,
                            gridspec_kw={"height_ratios": [3, 2, 2, 1.4]})
    for ax in axs:
        ax.set_facecolor(SURF); ax.grid(color=GRID, lw=0.8); ax.set_axisbelow(True)
        for sp in ax.spines.values():
            sp.set_color(GRID)
        ax.tick_params(colors=TXT2)
    any_log = next(iter(logs.values()))
    sel = (any_log["t"] > ngay_ve * 86400) & (any_log["t"] <= (ngay_ve + 1) * 86400)
    h = (any_log["t"][sel] - ngay_ve * 86400) / 3600
    axs[0].axhline(tset, color=TXT2, lw=1, ls="--", label=f"Nhiệt độ đặt {tset:.0f} °C")
    for k, L in logs.items():
        axs[0].plot(h, L["T"][sel], color=MAU[k], lw=2, label=TEN[k])
        axs[1].step(h, L["f"][sel], color=MAU[k], lw=1.4, where="post")
        axs[2].plot(h, L["RH"][sel], color=MAU[k], lw=1.6)
    axs[2].axhline(RH_MAX, color=TXT2, lw=1, ls="--")
    axs[3].step(h, any_log["n"][sel], color=TXT2, lw=1.4, where="post")
    lo, hi = axs[0].get_ylim(); axs[0].set_ylim(lo, hi + 0.3 * (hi - lo))
    axs[0].legend(loc="upper right", frameon=False, ncol=4)
    axs[0].set_ylabel("Nhiệt độ phòng (°C)", color=TXT2)
    axs[1].set_ylabel("Tần số máy nén (Hz)", color=TXT2)
    axs[2].set_ylabel("Độ ẩm phòng (%)", color=TXT2)
    axs[3].set_ylabel("Số người", color=TXT2); axs[3].set_xlabel("Giờ trong ngày", color=TXT2)
    axs[0].set_title("Mô phỏng 24 giờ trên môi trường AGVC_MoPhongAC_Inverter (12.000 BTU/h, R32, phòng 16 m²)",
                     color=TXT, fontsize=11.5, loc="left")
    fig.tight_layout(); fig.savefig(path, dpi=130)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ngay", type=int, default=7)
    ap.add_argument("--seed", type=int, default=999)
    ap.add_argument("--tset", type=float, default=T_SET)
    ap.add_argument("--kq", default="ket_qua")
    ap.add_argument("--w_h", type=float, default=None, help="trọng số độ ẩm trong J của bộ MLP (mặc định theo W)")
    a = ap.parse_args()
    if a.w_h is not None:
        import bo_dieu_khien
        bo_dieu_khien.W["H"] = a.w_h
    mlp = MoHinhMLP(os.path.join(a.kq, "model_ac_inverter.npz"))
    R, logs = {}, {}
    for loai in ["bo_mach", "mlp"]:
        R[loai], logs[loai] = chay(loai, a.ngay, a.seed, a.tset, mlp)
    TEN = {"bo_mach": "Bo mạch gốc", "mlp": "AI – MLP"}
    print(f"\nKẾT QUẢ {a.ngay} NGÀY, T_đặt = {a.tset:.0f} °C (seed {a.seed})")
    print(f"{'Chỉ tiêu':<34}" + "".join(f"{TEN[k]:>17}" for k in R))
    for ten, key, fm in [("Điện năng (kWh)", "E", ".2f"), ("Nhiệt độ phòng TB (°C)", "Ttb", ".2f"),
                         ("Độ-giờ quá nóng > T_đặt+0,5 (K.h)", "nong", ".2f"),
                         ("Độ-giờ quá lạnh < T_đặt−1,5 (K.h)", "lanh", ".2f"),
                         ("Số giờ RH > 65 %", "am", ".1f"), ("Số lần khởi động máy nén", "start", "d")]:
        print(f"{ten:<34}" + "".join(f"{format(R[k][key], fm):>17}" for k in R))
    e0 = R["bo_mach"]["E"]
    print("Điện năng so với bo mạch gốc:     " + "".join(f"{(R[k]['E'] - e0) / e0 * 100:>+16.1f}%" for k in R))
    ve(logs, 2, a.tset, os.path.join(a.kq, "so_sanh_bo_dieu_khien.png"))
    print(f"Biểu đồ: {a.kq}/so_sanh_bo_dieu_khien.png")


if __name__ == "__main__":
    main()
