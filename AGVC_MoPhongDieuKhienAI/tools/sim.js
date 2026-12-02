/* ======================================================================================================= *
 *  sim.js – LÕI MÔ PHỎNG: hệ thống lạnh máy điều hòa Inverter + hệ thống điều khiển (ESP32 – AI-MLP)
 *  Bộ môn Điện lạnh – Khoa Điện – Trường Cao đẳng nghề An Giang · Tác giả: ThS. Lê Vĩnh Triều
 *
 *  Phần hệ thống lạnh – bo mạch dàn nóng – phòng chép từ hàm buoc() của AGVC_MoPhongAC_Inverter
 *  (core/thoi_gian_template.html), bảng trạng thái xác lập tính bằng mô hình CoolProp của app đó.
 *  Thêm: chế độ điều khiển NGOÀI – bộ điều khiển ESP32 thay bo mạch dàn lạnh, gửi lệnh tần số máy nén và % quạt
 *  dàn lạnh; số người trong phòng thay đổi theo lịch.
 *  Bộ điều khiển: "bo_mach" (bo mạch dàn lạnh gốc), "mo" (ESP32 – logic mờ), "ai" (ESP32 – AI-MLP + tối ưu J).
 *  Dùng chung cho trình duyệt và bài kiểm tra Node (tools/kiem_tra_sim.mjs).
 * ======================================================================================================= */
"use strict";
const TRE_3P = 180;
const LOI_TEN = {LP: "áp suất thấp", HP: "áp suất cao", TD: "nhiệt độ đầu đẩy"};
const kep = (v, a, b) => Math.max(a, Math.min(b, v));
function horner(c, x){ let y = 0; for (const v of c) y = y * x + v; return y; }
function tinhChat(tc){
  return {
    psat: t => Math.exp(horner(tc.lnp, t / 60)),
    tsat: p => horner(tc.t_lnp, Math.log(Math.max(p, 2e4))),
    hl: t => horner(tc.hl, t / 60), hv: t => horner(tc.hv, t / 60),
    cph: t => horner(tc.cph, t / 60), cpd: t => horner(tc.cpd, t / 60),
  };
}
function wSat(T){ const p = 610.94 * Math.exp(17.625 * T / (T + 243.04)); return 0.622 * p / (101325 - p); }
function rh(T, w){ const pw = w * 101325 / (0.622 + w); return 100 * pw / (610.94 * Math.exp(17.625 * T / (T + 243.04))); }

/* ---------------- Bảng trạng thái xác lập: nội suy 4 chiều (quạt DL, tần số, t ngoài trời, t gió hồi) ---------------- */
const TRUONG = ["Te", "Tc", "SH", "SC", "x3", "x1", "m", "Qo", "W", "I", "T2", "phi", "xung", "lp", "vuot"];
function viTri(a, v){
  const n = a.length; if (v <= a[0]) return [0, 0]; if (v >= a[n - 1]) return [n - 2, 1];
  let i = 0; while (a[i + 1] < v) i++; return [i, (v - a[i]) / (a[i + 1] - a[i])];
}
function noiSuy(G, V, ql, f, tn, tp){
  const NF = G.f.length, NN = G.tn.length, NP = G.tp.length;
  const [a0, a] = viTri(G.q, ql), [b0, b] = viTri(G.f, f), [c0, c] = viTri(G.tn, tn), [d0, e] = viTri(G.tp, tp);
  const o = {}; for (const k of TRUONG) o[k] = 0;
  for (let ia = 0; ia < 2; ia++) for (let ib = 0; ib < 2; ib++) for (let ic = 0; ic < 2; ic++) for (let id = 0; id < 2; id++){
    const w = (ia ? a : 1 - a) * (ib ? b : 1 - b) * (ic ? c : 1 - c) * (id ? e : 1 - e);
    if (w <= 1e-9) continue;
    const k = (((a0 + ia) * NF + (b0 + ib)) * NN + (c0 + ic)) * NP + (d0 + id);
    for (const key of TRUONG) o[key] += V[key][k] * w;
  }
  return o;
}

/* ---------------- Kịch bản: thời tiết, người trong phòng ---------------- */
function mulberry32(a){ return () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a);
  t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
/** Lịch số người theo giờ cho so_ngay ngày (ngày 0 = thứ Hai). kieu: "giadinh" | "vanphong". */
function taoLich(kieu, seed, soNgay){
  const r = mulberry32(seed), chon = a => a[Math.floor(r() * a.length)], L = [];
  for (let d = 0; d < soNgay; d++){
    const g = [], cuoiTuan = d % 7 >= 5;
    for (let h = 0; h < 24; h++){
      let n;
      if (kieu === "vanphong"){
        n = !cuoiTuan && ((h >= 8 && h < 12) || (h >= 13 && h < 17)) ? chon([2, 3, 3, 4]) : 0;
      } else {
        if (h < 6 || h >= 22) n = 2;
        else if (cuoiTuan) n = chon([0, 1, 2, 3, 3]);
        else if (h >= 8 && h < 17) n = chon([0, 0, 1, 1, 2]);
        else n = chon([1, 2, 3, 3]);
      }
      g.push(n);
    }
    L.push(g);
  }
  return L;
}
const giayTuyetDoi = (K, t) => K.gio_dau * 3600 + t;
function soNguoi(K, t){
  if (K.nguoi === "tay") return K.nguoi_tay;
  const s = giayTuyetDoi(K, t), d = Math.floor(s / 86400), h = Math.floor(s / 3600) % 24;
  const L = K.lich; return L[d % L.length][h];
}
function tNgoai(K, t){
  if (!K.bien_thien) return K.tn_max;
  const h = (giayTuyetDoi(K, t) / 3600) % 24;
  return K.tn_max - K.bien_do * (1 - Math.cos(2 * Math.PI * (h - 15) / 24)) / 2;
}
function qNang(K, P, t){
  if (!K.nang) return 0;
  const h = (giayTuyetDoi(K, t) / 3600) % 24;
  return h > 10.5 && h < 19.5 ? P.q_nang * Math.cos(Math.PI * (h - 15) / 9) : 0;
}
/** Thông số phòng theo nhiệt độ ngoài trời cao nhất (như thong_so_phong của app gốc). */
function phongTheoKichBan(D, K){
  const P = Object.assign({}, D.phong);
  const p = 610.94 * Math.exp(17.625 * (K.tn_max - 3) / (K.tn_max - 3 + 243.04));
  P.w_ngoai = 0.622 * p / (101325 - p) * 0.62;
  P.q_nang = 0.020 * D.phong_kw.dien_tich;
  return P;
}

/* ---------------- Máy điều hòa: trạng thái đầu ---------------- */
function taoMay(D, K, dk){
  const P = phongTheoKichBan(D, K), tn = tNgoai(K, 0), C = D.cfg, L = D.luoi[K.su_co];
  return {
    dk: dk === "bo_mach" ? "bo_mach" : "ngoai", P, V: L.v, sc: L.sc, suCo: K.su_co,
    t: 0, Ta: K.t_dau, Tm: K.t_dau - 0.5, w: wSat(K.t_dau) * K.rh_dau / 100 * 0.995, Mw: 0,
    U: {on: false, tset: K.tset, t_on: -1e9},
    cmd: false, t_stop: -1e9, t_start: 0, chay: false, thermo: false, AF: false, af_t: 0, Tcoil: K.t_dau, cho: 0,
    f: 0, fDat: 0, fGh: C.f_max, xung: C.xung_cho, xungDat: C.xung_cho, ql: 0, qn: 0, loi: "", loi_t: -1e9, lp_t: 0,
    pwr: false, lenh_f: 0, lenh_ql: 55, n: soNguoi(K, 0), so_kd: 0,
    d: {Te: Math.min(K.t_dau, tn), Tc: Math.min(K.t_dau, tn) + 2, SH: 0, SC: 0, x3: 0, x1: 1, T2: tn, Qo: 0, Qs: 0, I: 0, W: 0, m: 0, phi: 0},
    E: 0, t_nen: 0, ev: [], ss: null, Ts: K.t_dau, ngung: 0, td: K.tset, Pdien: 0, tn,
  };
}
function datSuCo(S, D, key){ const L = D.luoi[key]; S.V = L.v; S.sc = L.sc; S.suCo = key; }
function remote(S, on, tset){
  const U = S.U;
  if (on && !U.on){ U.on = true; U.t_on = S.t; ghi(S, "Bật máy", "rm"); }
  if (!on && U.on){ U.on = false; ghi(S, "Tắt máy", "rm"); }
  if (tset !== undefined) U.tset = tset;
}
function ghi(S, nd, loai){ S.ev.push({t: S.t, nd, loai: loai || ""}); if (S.ev.length > 400) S.ev.splice(0, S.ev.length - 400); }

/* ---------------- Một bước dt (s): bo mạch dàn lạnh (hoặc lệnh ESP32), bo mạch dàn nóng, hệ thống lạnh, phòng ---------------- */
function buoc(S, D, K, dt){
  const P = S.P, C = D.cfg, U = S.U, NGOAI = S.dk === "ngoai";
  S.t += dt;
  const t = S.t, tn = tNgoai(K, t);
  const n = soNguoi(K, t);
  S.n = n; P.q_trong = 0.075 * n + 0.10; P.g_am = n * 0.055 / 2450 + 5e-6;
  // ---- bo mạch dàn lạnh (gốc): thermostat | ESP32: có lệnh tần số > 0 ----
  const td = U.tset, dtp = S.Ta - td;
  if (NGOAI) S.thermo = U.on && S.lenh_f > 0;
  else if (U.on){
    if (S.thermo && dtp <= C.dt_tat) S.thermo = false;
    else if (!S.thermo && dtp >= 0.5) S.thermo = true;
  } else S.thermo = false;
  // chống đóng băng dàn lạnh
  if (S.Tcoil < -1 && S.chay) S.af_t += dt; else S.af_t = 0;
  if (!S.AF && S.af_t >= 120){ S.AF = true; ghi(S, `Chống đóng băng: nhiệt độ dàn ${S.Tcoil.toFixed(1).replace(".", ",")} °C < −1 °C quá 2 phút → dừng máy nén`, "canh"); }
  if (S.AF && S.Tcoil >= 7){ S.AF = false; ghi(S, "Hết chống đóng băng dàn lạnh", ""); }
  if (S.loi && t - S.loi_t >= TRE_3P){ ghi(S, `Hết 3 phút chờ sau bảo vệ ${LOI_TEN[S.loi]} – cho phép chạy lại`, ""); S.loi = ""; }
  const muon = U.on && S.thermo && !S.AF && !S.loi && (t - U.t_on >= 5);
  S.cho = 0;
  if (muon && !S.cmd){
    const con = TRE_3P - (t - S.t_stop);
    if (con <= 0){ S.cmd = true; S.t_start = t; S.f = 10; S.so_kd++; ghi(S, "Lệnh chạy → bo mạch dàn nóng khởi động mềm máy nén", ""); }
    else S.cho = con;
  } else if (!muon && S.cmd){
    S.cmd = false; S.t_stop = t; S.f = 0;
    ghi(S, !U.on ? "Tắt máy: dừng máy nén" : S.AF ? "Dừng máy nén (chống đóng băng)" :
      NGOAI ? "ESP32 gửi lệnh 0 Hz → dừng máy nén" : `Thermo-OFF: phòng ${S.Ta.toFixed(1).replace(".", ",")} °C → dừng máy nén`, "");
  }
  S.pwr = U.on;
  // ---- bo mạch dàn nóng: tần số máy nén (khởi động mềm, giới hạn tốc độ đổi, hạn chế khi TD / áp ngưng cao) ----
  let fd = 0;
  if (S.cmd){
    fd = NGOAI ? kep(S.lenh_f, C.f_min, C.f_max) : kep(C.f_min + (C.f_max - C.f_min) * dtp / C.dt_max, C.f_min, C.f_max);
    const Pc = D.tc_fn.psat(S.d.Tc);
    if (S.chay && (S.d.T2 > C.td_bv - 10 || Pc > 0.92 * C.hp)) S.fGh = Math.max(C.f_min, Math.min(S.fGh, S.f) - 0.5 * dt);
    else S.fGh = Math.min(C.f_max, S.fGh + 0.1 * dt);
    if (fd > S.fGh) fd = S.fGh;
    const len = t - S.t_start < 60 ? 0.5 : 1.0;
    if (fd > S.f) S.f = Math.min(fd, S.f + len * dt); else S.f = Math.max(fd, S.f - 2 * dt);
  } else { S.f = 0; S.fGh = Math.min(C.f_max, S.fGh + 0.5 * dt); }
  S.chay = S.f > 0.5; S.fDat = fd;
  // ---- quạt dàn lạnh (%) ----
  let ql = 0;
  if (U.on){
    if (NGOAI) ql = S.lenh_ql;
    else if (!S.cmd) ql = C.ql_off;
    else ql = kep(60 + 40 * dtp / 3, 60, 100);
  }
  ql = Math.min(ql, S.sc.quat_lanh);
  S.ql = ql; S.td = td;
  // ---- quạt dàn nóng (%) ----
  S.qn = S.chay ? Math.min(S.sc.quat_nong, kep(35 + 65 * S.f / 90 + 2 * (tn - 35), 35, 100)) : 0;
  // ---- trạng thái môi chất (bảng xác lập) ----
  const ss = noiSuy(D.G, S.V, Math.max(ql, 40), Math.max(S.f, C.f_min), tn, S.Ta);
  if (ss.lp > 0.5){ ss.Te = D.tc_fn.tsat(C.lp) - 2; ss.Qo *= 0.3; ss.SH = Math.max(ss.SH, 20); ss.m *= 0.3; }
  S.ss = ss;
  // ---- van EEV: động cơ bước ~16 xung/s ----
  S.xungDat = S.chay ? ss.xung : C.xung_cho;
  S.xung += kep(S.xungDat - S.xung, -16 * dt, 16 * dt);
  const d = S.d, a = tau => Math.min(1, dt / tau);
  const Teq = Math.min(S.Ta, tn) + 0.3 * Math.abs(tn - S.Ta);
  if (S.chay){
    d.Te += (ss.Te - d.Te) * a(25); d.Tc += (ss.Tc - d.Tc) * a(50);
    d.SH += (ss.SH - d.SH) * a(80); d.SC += (ss.SC - d.SC) * a(70);
    d.x3 += (ss.x3 - d.x3) * a(60); d.x1 += (ss.x1 - d.x1) * a(60); d.phi += (ss.phi - d.phi) * a(80);
    d.T2 += (ss.T2 - d.T2) * a(100); d.Qo += (ss.Qo - d.Qo) * a(40); d.m += (ss.m - d.m) * a(15);
    const pc = kep((d.Tc - Teq) / Math.max(1, ss.Tc - Teq), 0, 1.2);
    d.W = ss.W * (0.7 + 0.3 * pc); d.I = ss.I * (0.7 + 0.3 * pc);
  } else {
    d.Te += (Teq - d.Te) * a(40); d.Tc += (Teq - d.Tc) * a(40);
    d.SH += (0 - d.SH) * a(60); d.SC += (0 - d.SC) * a(60); d.x3 *= 1 - a(30); d.x1 += (1 - d.x1) * a(30); d.phi *= 1 - a(60);
    d.T2 += (tn + 3 - d.T2) * a(400); d.Qo *= 1 - a(ql > 0 ? 40 : 200); d.m *= 1 - a(5);
    d.W = 0; d.I = 0;
  }
  // ---- bảo vệ do bo mạch dàn nóng ----
  if (S.chay){
    S.lp_t = ss.lp > 0.5 ? S.lp_t + dt : 0;
    let loi = "";
    if (S.lp_t > 20) loi = "LP";
    else if (D.tc_fn.psat(d.Tc) >= C.hp) loi = "HP";
    else if (d.T2 >= C.td_bv) loi = "TD";
    if (loi){
      S.loi = loi; S.loi_t = t; S.cmd = false; S.t_stop = t; S.f = 0; S.chay = false; S.lp_t = 0;
      ghi(S, `BẢO VỆ ${LOI_TEN[loi].toUpperCase()}: bo mạch dàn nóng dừng máy nén, chờ 3 phút`, "loi");
    }
  }
  // ---- dàn lạnh, không khí, phòng ----
  const qr = ql / 100, mg = C.m_gio * qr;
  let Qs = 0, Ql = 0;
  if (d.Qo > 0.01){
    const Tadp = d.Te + 3;
    const sP = 1.005 * Math.max(0.1, S.Ta - Tadp), lP = 2501 * Math.max(0, S.w - wSat(Tadp));
    const shr = qr > 0 ? kep(sP / (sP + lP), 0.55, 1) : 1;
    Qs = d.Qo * shr; Ql = d.Qo - Qs;
  }
  d.Qs = Qs;
  S.Ts = qr > 0 ? S.Ta - Qs / (mg * 1.005) : S.Ta;
  const ngung = Ql / 2450;
  let bayLai = 0;
  S.Mw += ngung * dt;
  if (S.Mw > 0.12){ S.ngung = (S.Mw - 0.12) / dt; S.Mw = 0.12; } else S.ngung *= 1 - a(30);
  if (!S.chay && qr > 0 && d.Qo < 0.3){ bayLai = Math.min(S.Mw / dt, S.Mw * qr / 240); S.Mw -= bayLai * dt; }
  const coilMuc = S.chay ? d.Te + 1.5 : S.Ta;
  S.Tcoil += (coilMuc - S.Tcoil) * a(S.chay ? 30 : (qr > 0 ? 60 : 240));
  const qQuat = qr > 0 ? C.p_ql * Math.pow(qr, 3) : 0;
  const qTai = P.UA * (tn - S.Ta) + P.q_trong + qNang(K, P, t) + P.UA_m * (S.Tm - S.Ta) + qQuat;
  S.Ta += (qTai - Qs) * dt / P.C_a;
  S.Tm += P.UA_m * (S.Ta - S.Tm) * dt / P.C_m;
  S.w += (P.g_am + P.m_inf * (P.w_ngoai - S.w) - ngung + bayLai) * dt / P.M_am;
  S.w = Math.max(0.004, S.w);
  // ---- điện năng ----
  const qN = C.p_qn * Math.pow(S.qn / 100, 3);
  const Pdien = d.W + qN + qQuat + 0.006 + (S.pwr ? 0.009 : 0);
  S.E += Pdien * dt / 3600;
  if (S.chay) S.t_nen += dt;
  S.Pdien = Pdien; S.tn = tn; S.qTai = qTai;
}

/* ======================================================================================================= *
 *  HỆ THỐNG ĐIỀU KHIỂN ESP32
 * ======================================================================================================= */
const DK = {
  F_SET: [0, 20, 30, 40, 50, 60, 70, 80, 100],       // Hz – lệnh tần số AI được chọn (0 = dừng máy nén)
  QL_SET: [55, 75, 100],                              // % quạt dàn lạnh: Thấp – Vừa – Cao
  DUNG_NONG: 0.3, DUNG_LANH: 1.0, RH_MAX: 65,         // vùng tiện nghi [T đặt − 1; T đặt + 0,3]
  W: {E: 1.0, T: 3.0, TC: 1.0, H: 1.0, S: 0.05, F: 0.1, ST: 0.3},
  CHU_KY_AI: 60, CHU_KY_MO: 10, CHU_KY_LS: 5, LS_N: 61,
};
const TEN_DAU_VAO = ["T phòng", "RH phòng", "T ngoài trời", "dT5", "run5", "f", "quạt", "có người"];
const DV_DAU_VAO = ["°C", "%", "°C", "K", "", "Hz", "%", ""];

/* ---- mạng MLP: suy luận giống ai_infer.h trên ESP32 ---- */
function mlpDuBao(M, x){
  let a = x.map((v, i) => (v - M.x_mean[i]) / M.x_scale[i]);
  const nL = M.lop.length;
  for (let l = 0; l < nL; l++){
    const L = M.lop[l], b = new Array(L.n_out);
    for (let j = 0; j < L.n_out; j++){
      let s = L.b[j];
      for (let i = 0; i < L.n_in; i++) s += a[i] * L.W[i * L.n_out + j];
      b[j] = (l < nL - 1 && s < 0) ? 0 : s;
    }
    a = b;
  }
  return a.map((v, k) => v * M.y_scale[k] + M.y_mean[k]);
}
/** Các đầu vào (5 đầu vào trạng thái) nằm ngoài vùng dữ liệu đã học (nới 10 %) → danh sách chỉ số. */
function mlpNgoaiVung(M, x, n = 5, le = 0.10){
  const ra = [];
  for (let i = 0; i < n; i++){
    const span = M.x_max[i] - M.x_min[i];
    if (!Number.isFinite(x[i]) || x[i] < M.x_min[i] - le * span || x[i] > M.x_max[i] + le * span) ra.push(i);
  }
  return ra;
}
function mlpTuKiemTra(M){
  let maxErr = 0; const n = M.test_x.length / 8;
  for (let t = 0; t < n; t++){
    const y = mlpDuBao(M, M.test_x.slice(t * 8, t * 8 + 8));
    for (let k = 0; k < 3; k++){ const ref = M.test_y[t * 3 + k];
      maxErr = Math.max(maxErr, Math.abs(y[k] - ref) / (Math.abs(ref) + M.y_scale[k] * 0.01)); }
  }
  return maxErr;
}
function chiPhiTienNghi(T, RH, tset, W){
  const nong = Math.max(0, T - tset - DK.DUNG_NONG), lanh = Math.max(0, tset - DK.DUNG_LANH - T);
  const am = Math.max(0, Math.min(RH, 100) - DK.RH_MAX) / 10;
  return {nong: W.T * nong * nong + W.TC * lanh * lanh, am: W.H * am * am};
}

/* ---- logic mờ (Mamdani, giải mờ trọng tâm) – bộ dự phòng của AI ---- */
function hinhThang(x, a, b, c, d){
  if (x < a || x > d) return 0; if (x >= b && x <= c) return 1;
  return x < b ? (b > a ? (x - a) / (b - a) : 1) : (d > c ? (d - x) / (d - c) : 1);
}
const MO = {
  E: [["Âm", [-5, -5, -1, 0]], ["Không", [-1, 0, 0, 1]], ["Dương", [0, 1, 5, 5]]],
  DE: [["Giảm", [-1, -1, -0.2, 0]], ["Ổn định", [-0.2, 0, 0, 0.2]], ["Tăng", [0, 0.2, 1, 1]]],
  RA: [["Rất thấp", [0, 0, 10, 25]], ["Thấp", [10, 25, 35, 50]], ["Vừa", [35, 50, 60, 75]], ["Cao", [60, 75, 85, 95]], ["Rất cao", [85, 95, 100, 100]]],
  LUAT: [[0, 0, 1], [0, 1, 2], [2, 3, 4]],          // LUAT[e][de] → tập đầu ra (máy Inverter: giữ nhiệt ở tần số thấp)
};
function moSuyDien(e, de){
  e = kep(e, -5, 5); de = kep(de, -1, 1);
  const muE = MO.E.map(s => hinhThang(e, ...s[1])), muD = MO.DE.map(s => hinhThang(de, ...s[1]));
  const kh = new Array(MO.RA.length).fill(0);
  for (let i = 0; i < 3; i++) for (let j = 0; j < 3; j++){ const k = MO.LUAT[i][j]; kh[k] = Math.max(kh[k], Math.min(muE[i], muD[j])); }
  let num = 0, den = 0;
  for (let x = 0; x <= 100; x += 0.5){
    let m = 0; for (let k = 0; k < MO.RA.length; k++) m = Math.max(m, Math.min(kh[k], hinhThang(x, ...MO.RA[k][1])));
    num += m * x; den += m;
  }
  return {e, de, muE, muD, kh, cap: den > 0 ? num / den : 0};
}

/* ---- bộ điều khiển ---- */
function taoBoDieuKhien(kieu){
  return {kieu, T: [], C: [], lenh_f: 0, lenh_ql: 55, nguon: kieu === "bo_mach" ? "bo_mach" : "mo", lyDo: "",
    ai: null, mo: null, soQD: 0, soQD_AI: 0, tAI: -1, tMo: -1};
}
function lsThem(ctl, T, c){ ctl.T.push(T); ctl.C.push(c ? 1 : 0); if (ctl.T.length > DK.LS_N){ ctl.T.shift(); ctl.C.shift(); } }
const lsDT5 = ctl => ctl.T.length >= 2 ? ctl.T[ctl.T.length - 1] - ctl.T[0] : 0;
const lsRun5 = ctl => { const c = ctl.C.slice(-60); return c.length ? c.reduce((s, v) => s + v, 0) / c.length : 0; };
const lsDe1p = ctl => ctl.T.length >= 13 ? ctl.T[ctl.T.length - 1] - ctl.T[ctl.T.length - 13] : 0;   // K/phút
/** Giá trị cảm biến ESP32 đọc được (lấy từ mô hình). */
function camBien(S, D){
  const d = S.d, tc = D.tc_fn;
  return {T: S.Ta, RH: Math.min(100, rh(S.Ta, S.w)), Tout: S.tn, Tsup: S.Ts, coMat: S.n > 0 ? 1 : 0, n: S.n,
    Thut: d.Te + d.SH, Tday: d.T2, Tlong: d.Tc - d.SC, Tdan: S.Tcoil, Pthap: tc.psat(d.Te) / 1e5 - 1.013, Pcao: tc.psat(d.Tc) / 1e5 - 1.013,
    P: S.Pdien * 1000, I: S.pwr ? d.I + (D.cfg.p_qn * Math.pow(S.qn / 100, 3) * 1000 + 9) / (220 * 0.9) : 0};
}
function quyetDinhMo(S, D, ctl, tset){
  const cb = camBien(S, D), e = cb.T - tset, r = moSuyDien(e, lsDe1p(ctl));
  const muonChay = S.cmd ? e > -1.0 : e > 0.5;
  const f = muonChay ? D.cfg.f_min + r.cap / 100 * (D.cfg.f_max - D.cfg.f_min) : 0;
  let lv = e > 2 ? 2 : e > 0.5 ? 1 : 0;
  if (cb.RH > 70 && lv > 0) lv--;
  return Object.assign(r, {f, q: DK.QL_SET[lv], muonChay});
}
function quyetDinhAI(S, D, ctl, M, W, tset){
  const cb = camBien(S, D), RH = rh(S.Ta, S.w);          // RH chưa cắt 100 % – đúng như dữ liệu huấn luyện
  if (ctl.T.length < DK.LS_N) return {ok: false, lyDo: `Chưa đủ 5 phút dữ liệu để tính dT5, run5 (${ctl.T.length}/${DK.LS_N} mẫu)`};
  const x = [cb.T, RH, cb.Tout, lsDT5(ctl), lsRun5(ctl), 0, 0, cb.coMat];
  const ngoai = mlpNgoaiVung(M, x);
  if (ngoai.length){
    const i = ngoai[0];
    const vn = v => v.toFixed(1).replace(".", ",");
    return {ok: false, x, ngoai, lyDo: `Đầu vào ngoài vùng đã học: ${TEN_DAU_VAO[i]} = ${vn(x[i])} ${DV_DAU_VAO[i]} (đã học ${vn(M.x_min[i])} – ${vn(M.x_max[i])})`};
  }
  const bang = [];
  for (const f of DK.F_SET) for (const q of DK.QL_SET){
    x[5] = f; x[6] = q;
    const y = mlpDuBao(M, x), tp = cb.T + y[0], rp = RH + y[1], pp = Math.max(0, y[2]);
    const c = chiPhiTienNghi(tp, rp, tset, W);
    const jE = W.E * pp / 1000, jS = W.S * Math.abs(f - ctl.lenh_f) / 30 + W.F * Math.abs(q - ctl.lenh_ql) / 25 + W.ST * (((f > 0) !== S.cmd) ? 1 : 0);
    bang.push({f, q, dT: y[0], dRH: y[1], tp, rp, pp, jE, jT: c.nong, jH: c.am, jS, J: jE + c.nong + c.am + jS,
      cho: f > 0 && !S.cmd && (S.t - S.t_stop) < TRE_3P});
  }
  bang.sort((u, v) => u.J - v.J);
  x[5] = bang[0].f; x[6] = bang[0].q;
  return {ok: true, x, bang, best: bang[0]};
}
/** Gọi mỗi giây mô phỏng, TRƯỚC buoc(): lịch sử 5 s, logic mờ 10 s, AI 60 s; đặt lệnh cho máy. */
function dieuKhien(S, D, K, ctl, M, W){
  const t = Math.round(S.t);
  if (t % DK.CHU_KY_LS === 0) lsThem(ctl, S.Ta, S.cmd);
  if (ctl.kieu === "bo_mach") return;
  let doi = false;
  if (ctl.kieu === "ai" && t % DK.CHU_KY_AI === 0){
    const r = quyetDinhAI(S, D, ctl, M, W, K.tset), cu = ctl.nguon;
    ctl.ai = r; ctl.tAI = t; ctl.soQD++;
    if (r.ok){ ctl.nguon = "ai"; ctl.lyDo = ""; ctl.soQD_AI++; ctl.lenh_f = r.best.f; ctl.lenh_ql = r.best.q; doi = true; }
    else { ctl.nguon = "mo"; ctl.lyDo = r.lyDo; }
    if (cu !== ctl.nguon || (ctl.soQD === 1 && !r.ok))
      ghi(S, r.ok ? "ESP32: AI-MLP nhận quyền điều khiển" : `ESP32: logic mờ dự phòng – ${r.lyDo}`, r.ok ? "ai" : "canh");
  }
  if ((ctl.kieu === "mo" || ctl.nguon === "mo") && t % DK.CHU_KY_MO === 0){
    const r = quyetDinhMo(S, D, ctl, K.tset);
    ctl.mo = r; ctl.tMo = t; ctl.lenh_f = r.f; ctl.lenh_ql = r.q; doi = true;
  }
  if (doi){ S.lenh_f = ctl.lenh_f; S.lenh_ql = ctl.lenh_ql; }
}

/* ---- một "bộ mô phỏng" = máy + bộ điều khiển + chỉ tiêu ---- */
function taoBoMoPhong(D, K, kieu){
  const S = taoMay(D, K, kieu), ctl = taoBoDieuKhien(kieu);
  remote(S, true, K.tset);
  return {kieu, S, ctl, m: {nong: 0, lanh: 0, am: 0, tAI: 0, tDK: 0}, rec: []};
}
function chayMotGiay(B, D, K, M, W){
  const S = B.S;
  if (S.U.tset !== K.tset) S.U.tset = K.tset;
  if (S.suCo !== K.su_co) datSuCo(S, D, K.su_co);
  dieuKhien(S, D, K, B.ctl, M, W);
  buoc(S, D, K, 1);
  const RH = rh(S.Ta, S.w), m = B.m;
  m.nong += Math.max(0, S.Ta - K.tset - 0.5) / 3600;
  m.lanh += Math.max(0, K.tset - 1.5 - S.Ta) / 3600;
  m.am += (RH > DK.RH_MAX ? 1 : 0) / 3600;
  m.tDK += 1; if (B.ctl.nguon === "ai") m.tAI += 1;
  if (Math.round(S.t) % 30 === 0) B.rec.push({t: S.t, Ta: S.Ta, RH: Math.min(100, RH), f: S.f, P: S.Pdien * 1000, tn: S.tn, n: S.n, E: S.E, ai: B.ctl.nguon === "ai" ? 1 : 0});
}

if (typeof module !== "undefined") module.exports = {tinhChat, rh, wSat, noiSuy, taoLich, soNguoi, tNgoai, taoMay, remote, buoc,
  DK, mlpDuBao, mlpNgoaiVung, mlpTuKiemTra, moSuyDien, taoBoDieuKhien, lsThem, quyetDinhAI, quyetDinhMo, dieuKhien,
  taoBoMoPhong, chayMotGiay, camBien, datSuCo};
