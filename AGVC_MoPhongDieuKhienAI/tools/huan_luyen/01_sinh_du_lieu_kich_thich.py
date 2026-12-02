"""
01_sinh_du_lieu_kich_thich.py
-----------------------------------------------------------------------------
Sinh dữ liệu huấn luyện từ môi trường AGVC_MoPhongAC_Inverter ở chế độ KÍCH THÍCH:
bộ điều khiển giữ ngẫu nhiên (lệnh tần số, quạt dàn lạnh) 10–20 phút, có ràng buộc tiện nghi.
Thời tiết, số người, nhiệt độ đặt thay đổi theo ngày. File CSV cùng định dạng log firmware ESP32.

    python 01_sinh_du_lieu_kich_thich.py --ngay 40 --out du_lieu/kich_thich.csv
-----------------------------------------------------------------------------
"""
import argparse, csv, os, random
from bo_dieu_khien import tao_moi_truong, F_SET, QL_SET


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ngay", type=int, default=40)
    ap.add_argument("--seed", type=int, default=11)
    ap.add_argument("--out", default="du_lieu/kich_thich.csv")
    a = ap.parse_args()
    os.makedirs(os.path.dirname(a.out) or ".", exist_ok=True)
    rng = random.Random(a.seed)
    env = tao_moi_truong(seed=a.seed, so_ngay=a.ngay, dieu_khien="ngoai")
    tset_ngay = [rng.choice([24, 25, 26, 27]) for _ in range(a.ngay + 1)]
    env.remote(on=True, tset=tset_ngay[0])
    f, ql, t_next = 0, 55, 0.0
    n = int(a.ngay * 86400 / env.dt)
    with open(a.out, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["t_s", "T_set", "T_room", "RH_room", "T_out", "P_W", "f_Hz", "fan", "comp", "presence",
                    "fault", "mode", "f_thuc", "xung", "Te", "Tc", "SH", "T2", "so_nguoi"])
        for k in range(n):
            t = env.t
            tset = tset_ngay[int(t // 86400)]
            if abs(env.U["tset"] - tset) > 1e-9:
                env.remote(on=True, tset=tset)
            if t >= t_next:                                   # giữ ngẫu nhiên 10–20 phút
                f, ql = rng.choice(F_SET), rng.choice(QL_SET)
                t_next = t + rng.uniform(600, 1200)
            if env.Ta > tset + 3.0 and f < 60:                # ràng buộc tiện nghi
                f = rng.choice([60, 70, 80, 100])
            if env.Ta < tset - 2.0 and f > 0:
                f = 0
            env.lenh_f, env.lenh_ql = f, ql
            env.buoc(env.dt)
            o = env.quan_sat()
            w.writerow([int(round(o["t"])), tset, f"{o['T_room']:.3f}", f"{o['RH_room']:.2f}", f"{o['T_out']:.2f}",
                        f"{o['P_kW'] * 1000:.1f}", f, ql, o["cmd"], o["presence"], int(bool(o["loi"])), 1,
                        f"{o['f_Hz']:.1f}", f"{o['xung']:.0f}", f"{o['Te']:.2f}", f"{o['Tc']:.2f}",
                        f"{o['SH']:.2f}", f"{o['T2']:.1f}", o["so_nguoi"]])
    print(f"Đã ghi {n:,} dòng ({a.ngay} ngày) vào {a.out}; số lần khởi động {env.so_lan_khoi_dong}")


if __name__ == "__main__":
    main()
