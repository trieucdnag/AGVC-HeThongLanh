"""
02_huan_luyen_MLP.py
-----------------------------------------------------------------------------
HUẤN LUYỆN MÔ HÌNH DỰ BÁO (MLP) CHO BỘ ĐIỀU KHIỂN AI MÁY ĐIỀU HOÀ INVERTER
(dữ liệu từ môi trường AGVC_MoPhongAC_Inverter – xem 01_sinh_du_lieu_kich_thich.py)
Bộ môn Điện lạnh – Khoa Điện – Trường Cao đẳng nghề An Giang

Bài toán: Nếu GIỮ tần số máy nén f và cấp quạt fan trong 10 phút tới, thì
          - nhiệt độ phòng thay đổi bao nhiêu?        (dT10, K)
          - độ ẩm phòng thay đổi bao nhiêu?           (dRH10, %)
          - công suất điện trung bình là bao nhiêu?   (P10, W)

Đầu vào (8): T_room, RH_room, T_out, dT5 (biến thiên T_room 5 phút qua),
             run5 (tỉ lệ thời gian máy nén chạy 5 phút qua), f_Hz (lệnh tần số), fan (% quạt dàn lạnh), presence

Kết quả:
  - ket_qua/model_ac_inverter.h  : trọng số dạng mảng C (dùng với ai_infer.h trên ESP32)
  - ket_qua/model_ac_inverter.npz: cùng trọng số, dùng cho so sánh vòng kín (04)
  - ket_qua/danh_gia_MLP.png     : biểu đồ dự báo – thực tế trên tập kiểm tra

Cách dùng:
    python 02_huan_luyen_MLP.py du_lieu/kich_thich.csv --out ket_qua/model_ac_inverter.h
-----------------------------------------------------------------------------
"""
import argparse
import glob
import os
from datetime import datetime

import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error
from sklearn.neural_network import MLPRegressor
from sklearn.preprocessing import StandardScaler

DT = 5          # chu kỳ ghi log (s)
L = 60          # cửa sổ quá khứ: 60 mẫu = 5 phút
H = 120         # tầm dự báo: 120 mẫu = 10 phút
STRIDE = 6      # lấy mẫu thưa 30 s/mẫu để giảm tương quan
FEATURES = ["T_room", "RH_room", "T_out", "dT5", "run5", "f_Hz", "fan", "presence"]
TARGETS = ["dT10", "dRH10", "P10"]
DON_VI = {"dT10": "K", "dRH10": "%", "P10": "W"}


# ----------------------------- 1. ĐỌC & LÀM SẠCH -----------------------------
def doc_du_lieu(files):
    ds = []
    for fi, f in enumerate(files):
        d = pd.read_csv(f, comment="#")
        d["file_id"] = fi
        ds.append(d)
    d = pd.concat(ds, ignore_index=True)
    can = ["t_s", "T_room", "RH_room", "T_out", "P_W", "f_Hz", "fan", "comp", "presence", "fault"]
    thieu = [c for c in can if c not in d.columns]
    if thieu:
        raise SystemExit(f"Thiếu cột: {thieu}")
    return d


def tach_doan(d):
    """Tách thành các đoạn liên tục (ESP32 khởi động lại hoặc mất dữ liệu > 12 s)."""
    dt = d["t_s"].diff()
    moi = (d["file_id"].diff() != 0) | (dt <= 0) | (dt > 12)
    d["seg"] = moi.cumsum()
    return d


# ----------------------------- 2. TẠO ĐẶC TRƯNG & NHÃN -----------------------
def tao_mau(d):
    rows = []
    for _, g in d.groupby("seg"):
        n = len(g)
        if n < L + H + 2:
            continue
        T, RH, To = g["T_room"].values, g["RH_room"].values, g["T_out"].values
        P, f, fan = g["P_W"].values, g["f_Hz"].values, g["fan"].values
        comp, pres, flt, t = g["comp"].values, g["presence"].values, g["fault"].values, g["t_s"].values
        csum_comp = np.concatenate([[0], np.cumsum(comp)])
        csum_P = np.concatenate([[0], np.cumsum(P)])
        csum_flt = np.concatenate([[0], np.cumsum(flt)])
        for i in range(L, n - H - 1, STRIDE):
            # Chỉ giữ mẫu mà lệnh (f, fan) KHÔNG đổi trong suốt 10 phút dự báo
            if np.ptp(f[i:i + H + 1]) > 0 or np.ptp(fan[i:i + H + 1]) > 0:
                continue
            if csum_flt[i + H + 1] - csum_flt[i - L] > 0:          # bỏ đoạn có lỗi
                continue
            vals = (T[i], RH[i], To[i], T[i - L], T[i + H], RH[i + H])
            if np.any(np.isnan(vals)):
                continue
            rows.append({
                "t_s": t[i], "seg": g["seg"].iloc[0],
                "T_room": T[i], "RH_room": RH[i], "T_out": To[i],
                "dT5": T[i] - T[i - L],
                "run5": (csum_comp[i] - csum_comp[i - L]) / L,
                "f_Hz": f[i], "fan": fan[i], "presence": pres[i],
                "dT10": T[i + H] - T[i],
                "dRH10": RH[i + H] - RH[i],
                "P10": (csum_P[i + H + 1] - csum_P[i + 1]) / H,
            })
    return pd.DataFrame(rows)


# ----------------------------- 3. XUẤT MẢNG C --------------------------------
def mang_c(ten, arr, kieu="float"):
    a = np.asarray(arr, dtype=np.float64).ravel()
    so = ",".join(f"{v:.7e}f" for v in a)
    # ngắt dòng cho dễ đọc
    parts = so.split(",")
    lines = [",".join(parts[k:k + 6]) for k in range(0, len(parts), 6)]
    return f"static const {kieu} {ten}[{len(a)}] = {{\n  " + ",\n  ".join(lines) + "\n};\n"


def xuat_header(path, sx, sy, mlp, xmin, xmax, X_test, Y_test_pred, info):
    W, B = mlp.coefs_, mlp.intercepts_
    sizes = [W[0].shape[0]] + [w.shape[1] for w in W]
    s = []
    s.append("// ===========================================================================\n")
    s.append("//  model_ac_inverter.h – SINH TỰ ĐỘNG bởi 02_huan_luyen_MLP.py – KHÔNG SỬA TAY\n")
    s.append(f"//  Ngày tạo: {datetime.now():%Y-%m-%d %H:%M}\n")
    for line in info:
        s.append(f"//  {line}\n")
    s.append("//  Đầu vào : " + ", ".join(FEATURES) + "\n")
    s.append("//  Đầu ra  : dT10 (K), dRH10 (%), P10 (W)  – khi giữ (f, fan) trong 10 phút\n")
    s.append("// ===========================================================================\n")
    s.append("#pragma once\n\n")
    s.append(f"#define AI_N_IN      {sizes[0]}\n")
    s.append(f"#define AI_N_OUT     {sizes[-1]}\n")
    s.append(f"#define AI_N_LAYERS  {len(W)}\n")
    s.append(f"#define AI_MAX_WIDTH {max(sizes)}\n\n")
    s.append(f"static const int AI_SIZES[AI_N_LAYERS + 1] = {{{', '.join(map(str, sizes))}}};\n\n")
    s.append(mang_c("AI_X_MEAN", sx.mean_))
    s.append(mang_c("AI_X_SCALE", sx.scale_))
    s.append(mang_c("AI_Y_MEAN", sy.mean_))
    s.append(mang_c("AI_Y_SCALE", sy.scale_))
    s.append("// Phạm vi dữ liệu huấn luyện – dùng để phát hiện đầu vào ngoài vùng tin cậy\n")
    s.append(mang_c("AI_X_MIN", xmin))
    s.append(mang_c("AI_X_MAX", xmax))
    s.append("\n// Trọng số: W[l] kích thước [n_in][n_out] (hàng = đầu vào)\n")
    for i, (w, b) in enumerate(zip(W, B)):
        s.append(mang_c(f"AI_W{i}", w))
        s.append(mang_c(f"AI_B{i}", b))
    s.append("static const float* const AI_W[AI_N_LAYERS] = {"
             + ", ".join(f"AI_W{i}" for i in range(len(W))) + "};\n")
    s.append("static const float* const AI_B[AI_N_LAYERS] = {"
             + ", ".join(f"AI_B{i}" for i in range(len(W))) + "};\n\n")
    s.append("// Vector tự kiểm tra: ESP32 tính lại và so với kết quả Python khi khởi động\n")
    s.append(f"#define AI_N_TEST {len(X_test)}\n")
    s.append(mang_c("AI_TEST_X", X_test))
    s.append(mang_c("AI_TEST_Y", Y_test_pred))
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("".join(s))


# ----------------------------- 4. BIỂU ĐỒ ĐÁNH GIÁ ---------------------------
def ve_danh_gia(Yt, Yp, mae, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10})
    TXT, TXT2, GRID, BLUE = "#0b0b0b", "#52514e", "#e4e3df", "#2a78d6"
    ten = {"dT10": "Biến thiên nhiệt độ phòng sau 10 phút",
           "dRH10": "Biến thiên độ ẩm phòng sau 10 phút",
           "P10": "Công suất điện trung bình 10 phút"}
    fig, axs = plt.subplots(1, 3, figsize=(14, 4.6), facecolor="#fcfcfb")
    for k, (ax, tg) in enumerate(zip(axs, TARGETS)):
        ax.set_facecolor("#fcfcfb")
        ax.scatter(Yt[:, k], Yp[:, k], s=8, color=BLUE, alpha=0.35, linewidths=0)
        lo, hi = np.percentile(np.r_[Yt[:, k], Yp[:, k]], [0.5, 99.5])
        ax.plot([lo, hi], [lo, hi], color=TXT2, lw=1, ls="--")
        ax.set_xlim(lo, hi); ax.set_ylim(lo, hi)
        ax.set_title(f"{ten[tg]}\nMAE = {mae[k]:.3g} {DON_VI[tg]}", color=TXT, fontsize=10.5)
        ax.set_xlabel(f"Thực tế ({DON_VI[tg]})", color=TXT2)
        ax.set_ylabel(f"Mô hình dự báo ({DON_VI[tg]})", color=TXT2)
        ax.grid(color=GRID, lw=0.8); ax.set_axisbelow(True)
        for sp in ax.spines.values():
            sp.set_color(GRID)
        ax.tick_params(colors=TXT2)
    fig.suptitle("Đánh giá mô hình MLP trên tập kiểm tra (đường nét đứt: dự báo = thực tế)",
                 color=TXT, fontsize=12)
    fig.tight_layout()
    fig.savefig(path, dpi=130)


# ----------------------------- 5. CHƯƠNG TRÌNH CHÍNH -------------------------
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="+", help="các file CSV log (hỗ trợ *.csv)")
    ap.add_argument("--out", default="ket_qua/model_ac_inverter.h")
    ap.add_argument("--hidden", default="32,16", help="số nơ-ron các lớp ẩn")
    ap.add_argument("--test", type=float, default=0.25, help="tỉ lệ dữ liệu cuối dùng kiểm tra")
    a = ap.parse_args()

    files = sorted({p for f in a.files for p in glob.glob(f)})
    print(f"Đọc {len(files)} file: {files}")
    d = tach_doan(doc_du_lieu(files))
    print(f"Tổng số dòng log: {len(d):,}  |  số đoạn liên tục: {d['seg'].nunique()}")

    m = tao_mau(d)
    if len(m) < 2000:
        print("CẢNH BÁO: ít mẫu hợp lệ – cần thu thêm dữ liệu ở chế độ KÍCH THÍCH (M1).")
    print(f"Số mẫu huấn luyện hợp lệ: {len(m):,}")

    # Chia theo THỜI GIAN (không xáo trộn) để tránh rò rỉ thông tin
    m = m.sort_values(["seg", "t_s"]).reset_index(drop=True)
    cut = int(len(m) * (1 - a.test))
    tr, te = m.iloc[:cut], m.iloc[cut:]
    Xtr, Ytr = tr[FEATURES].values, tr[TARGETS].values
    Xte, Yte = te[FEATURES].values, te[TARGETS].values

    sx, sy = StandardScaler().fit(Xtr), StandardScaler().fit(Ytr)
    hidden = tuple(int(v) for v in a.hidden.split(","))
    mlp = MLPRegressor(hidden_layer_sizes=hidden, activation="relu", alpha=1e-4,
                       learning_rate_init=2e-3, max_iter=600, early_stopping=True,
                       n_iter_no_change=25, random_state=0)
    mlp.fit(sx.transform(Xtr), sy.transform(Ytr))
    Yp = sy.inverse_transform(mlp.predict(sx.transform(Xte)))

    # Mô hình tham chiếu: hồi quy tuyến tính
    lin = LinearRegression().fit(Xtr, Ytr)
    Yl = lin.predict(Xte)

    mae = [mean_absolute_error(Yte[:, k], Yp[:, k]) for k in range(3)]
    mae_l = [mean_absolute_error(Yte[:, k], Yl[:, k]) for k in range(3)]
    print("\nSai số tuyệt đối trung bình (MAE) trên tập kiểm tra:")
    print(f"{'Đầu ra':<8}{'MLP':>12}{'Tuyến tính':>14}{'Độ lệch chuẩn nhãn':>22}")
    for k, tg in enumerate(TARGETS):
        print(f"{tg:<8}{mae[k]:>10.3f} {DON_VI[tg]:<2}{mae_l[k]:>11.3f} {DON_VI[tg]:<2}"
              f"{Yte[:, k].std():>18.3f} {DON_VI[tg]}")

    # Xuất kết quả
    out_dir = os.path.dirname(os.path.abspath(a.out))
    os.makedirs(out_dir, exist_ok=True)
    xmin, xmax = m[FEATURES].min().values, m[FEATURES].max().values
    rng = np.random.default_rng(0)
    idx = rng.choice(len(Xte), size=5, replace=False)
    Xs = Xte[idx]
    Ys = sy.inverse_transform(mlp.predict(sx.transform(Xs)))
    info = [f"Dữ liệu: {len(files)} file, {len(m):,} mẫu (train {len(tr):,} / test {len(te):,})",
            f"Kiến trúc: {len(FEATURES)}-{'-'.join(map(str, hidden))}-3, ReLU",
            "MAE test: " + ", ".join(f"{tg}={mae[k]:.3f}{DON_VI[tg]}" for k, tg in enumerate(TARGETS))]
    xuat_header(a.out, sx, sy, mlp, xmin, xmax, Xs, Ys, info)

    npz = os.path.join(os.path.dirname(os.path.abspath(a.out)), "model_ac_inverter.npz")
    kw = {f"W{i}": w for i, w in enumerate(mlp.coefs_)}
    kw.update({f"b{i}": b for i, b in enumerate(mlp.intercepts_)})
    np.savez(npz, x_mean=sx.mean_, x_scale=sx.scale_, y_mean=sy.mean_, y_scale=sy.scale_,
             x_min=xmin, x_max=xmax, n_layers=len(mlp.coefs_), test_x=Xs, test_y=Ys, **kw)
    png = os.path.join(os.path.dirname(os.path.abspath(a.out)), "danh_gia_MLP.png")
    ve_danh_gia(Yte, Yp, mae, png)
    so_tham_so = sum(w.size for w in mlp.coefs_) + sum(b.size for b in mlp.intercepts_)
    print(f"\nĐã xuất: {a.out}  ({so_tham_so} tham số ≈ {so_tham_so * 4 / 1024:.1f} KB flash)")
    print(f"         {npz}\n         {png}")


if __name__ == "__main__":
    main()
