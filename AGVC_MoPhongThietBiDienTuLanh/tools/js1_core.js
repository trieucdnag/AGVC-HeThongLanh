"use strict";
/* ===================== Tiện ích ===================== */
const $ = id => document.getElementById(id);
const NS = "http://www.w3.org/2000/svg";
const clamp = (x, a, b) => Math.max(a, Math.min(b, x));
function fmt(v, n = 1) {
  if (v === null || v === undefined || Number.isNaN(v)) return "–";
  if (!isFinite(v)) return "∞";
  let s = Math.abs(v).toFixed(n).replace(".", ",");
  const p = s.split(",");
  p[0] = p[0].replace(/\B(?=(\d{3})+(?!\d))/g, ".");
  s = p.join(",");
  return (v < 0 && Math.abs(v) >= 0.5 * Math.pow(10, -n) ? "−" : "") + s;
}
function fOhm(R) {                 // hiển thị điện trở
  if (!isFinite(R)) return ["OL", "Ω"];
  if (R >= 1e6) return [fmt(R / 1e6, 2), "MΩ"];
  if (R >= 1000) return [fmt(R / 1000, R >= 1e4 ? 1 : 2), "kΩ"];
  return [fmt(R, R < 10 ? 2 : 1), "Ω"];
}
function el(tag, at, par, txt) {
  const e = document.createElementNS(NS, tag);
  for (const k in at) e.setAttribute(k, at[k]);
  if (txt !== undefined) e.textContent = txt;
  if (par) par.appendChild(e);
  return e;
}
const set = (e, at) => { for (const k in at) e.setAttribute(k, at[k]); return e; };
const css = n => getComputedStyle(document.documentElement).getPropertyValue(n).trim();
const mix = (a, b, u) => `color-mix(in srgb, ${b} ${Math.round(clamp(u, 0, 1) * 100)}%, ${a})`;
function mauNhiet(T, lo = -25, hi = 120) {     // màu theo nhiệt độ: lạnh xanh – nóng đỏ cam
  if (T <= 0) return mix("var(--surface)", "var(--cold)", clamp(-T / -lo, 0.08, 0.85));
  return mix("var(--surface)", "var(--hot)", clamp(T / hi, 0.05, 0.95));
}

/* ===================== Số phức ===================== */
const Cx = (r, i = 0) => ({ r, i });
const cAdd = (a, b) => Cx(a.r + b.r, a.i + b.i), cSub = (a, b) => Cx(a.r - b.r, a.i - b.i);
const cMul = (a, b) => Cx(a.r * b.r - a.i * b.i, a.r * b.i + a.i * b.r);
const cDiv = (a, b) => { const d = b.r * b.r + b.i * b.i; return Cx((a.r * b.r + a.i * b.i) / d, (a.i * b.r - a.r * b.i) / d); };
const cAbs = a => Math.hypot(a.r, a.i), cSc = (a, k) => Cx(a.r * k, a.i * k), cArg = a => Math.atan2(a.i, a.r);
const cPar = (a, b) => cDiv(cMul(a, b), cAdd(a, b));
const J1 = Cx(0, 1), C0 = Cx(0, 0);

/* ===================== Mô hình động cơ máy nén một pha =====================
   Lý thuyết hai từ trường quay (thuận – ngược), hai cuộn dây vuông góc:
   cuộn chạy (main, C–R) và cuộn đề (aux, C–S, tỉ số vòng a). Quy đổi cuộn đề về số vòng cuộn chạy:
   Em = ½(Zf+Zb)·Im − j·½(Zf−Zb)·Ia' ;  Ea' = j·½(Zf−Zb)·Im + ½(Zf+Zb)·Ia'
   Mômen T = 2(|If|²·Rf − |Ib|²·Rb)/ωs, If = ½(Im − jIa'), Ib = ½(Im + jIa').                        */
const MOT = { R1m: 18, X1m: 22, R1a: 28, X1a: 10, Xm: 550, R2: 20, X2: 20, a: 0.6, J: 0.0012 };
const F = 50, WS = 2 * Math.PI * F, NS_RPM = 3000;
const Zc = uF => Cx(0, -1 / (2 * Math.PI * F * uF * 1e-6));
function Zfb(s) { const z2 = Cx(MOT.R2 / Math.max(s, 1e-4), MOT.X2); return cDiv(cMul(z2, Cx(0, MOT.Xm)), cAdd(z2, Cx(0, MOT.Xm))); }
function giaiDC(s, Zx, U) {        // Zx: tổng trở mạch ngoài nối tiếp cuộn đề (null = hở mạch cuộn đề)
  const Zf = Zfb(s), Zb = Zfb(2 - s), Zp = cSc(cAdd(Zf, Zb), 0.5), Zm = cSc(cSub(Zf, Zb), 0.5);
  const V = Cx(U), Z11 = cAdd(Cx(MOT.R1m, MOT.X1m), Zp);
  if (!Zx) {
    const Im = cDiv(V, Z11);
    return { Im, Ia: C0, It: Im, T: 0.5 * cAbs(Im) ** 2 * (Zf.r - Zb.r) / WS };
  }
  const a = MOT.a, Z1a = cDiv(cAdd(Cx(MOT.R1a, MOT.X1a), Zx), Cx(a * a)), Va = Cx(U / a);
  const A12 = cMul(Cx(0, -1), Zm), A21 = cMul(J1, Zm), A22 = cAdd(Z1a, Zp);
  const det = cSub(cMul(Z11, A22), cMul(A12, A21));
  const Im = cDiv(cSub(cMul(V, A22), cMul(A12, Va)), det), Iap = cDiv(cSub(cMul(Z11, Va), cMul(A21, V)), det);
  const If = cSc(cSub(Im, cMul(J1, Iap)), 0.5), Ib = cSc(cAdd(Im, cMul(J1, Iap)), 0.5);
  const T = 2 * (cAbs(If) ** 2 * Zf.r - cAbs(Ib) ** 2 * Zb.r) / WS;
  const Ia = cSc(Iap, 1 / a);
  return { Im, Ia, It: cAdd(Im, Ia), T };
}
// Mômen cản của máy nén piston: ma sát + chênh áp (lúc rô to đứng yên piston phải đẩy ngược chênh áp → mômen tĩnh lớn)
const momenCan = (w, dP) => 0.03 + dP * (0.035 + 0.055 * Math.max(0, 1 - w / (0.3 * WS))) + 0.03 * (w / WS) ** 2;
// Thermic PTC: gốm BaTiO3, điện trở gần như không đổi dưới nhiệt độ Curie, tăng vọt (×10 mỗi 12 K) phía trên
const PTC_TC = 110, TA = 30, TSH = 45;
function Rptc(T, R25) {
  const b = R25 * (1 - 0.004 * (Math.min(T, PTC_TC) - 25));
  return T < PTC_TC ? b : Math.min(6e4, b * Math.pow(10, (T - PTC_TC) / 12));
}
const I_HUT = 3.5, I_NHA = 3.15;      // A: dòng hút / nhả của rơ le dòng (cuộn hút nối tiếp cuộn chạy)
const OLP_CAT = 120, OLP_DONG = 80;    // °C

/* ===================== Mô phỏng mạch khởi động (dùng chung cho PTC, rơ le dòng, capa chạy, capa đề) ===================== */
const KIEU = {
  ptc: ["Thermic PTC", "PTC nối giữa R và S (RSIR)"],
  ptcr: ["PTC + capa chạy", "PTC song song capa chạy (khi chạy: PSC)"],
  rl: ["Rơ le dòng", "rơ le kiểu dòng điện (RSIR)"],
  rlcd: ["Rơ le dòng + capa đề", "tiếp điểm rơ le nối tiếp capa đề (CSIR)"]
};
const LOI_KD = {
  "": ["Bình thường", null],
  ptcHo: ["PTC hở mạch (vỡ viên gốm)", ["ptc", "ptcr"]],
  crKho: ["Capa chạy khô (còn 25 % điện dung)", ["ptcr"]],
  crChap: ["Capa chạy bị chập", ["ptcr"]],
  rlNguoc: ["Rơ le dòng lắp ngược", ["rl", "rlcd"]],
  rlKet: ["Rơ le kẹt – tiếp điểm không đóng", ["rl", "rlcd"]],
  cdHo: ["Capa đề hở / mất điện dung", ["rlcd"]]
};
const KD = { kieu: "ptc", U: 220, R25: 22, Cr: 4, Cd: 80, loi: "", toc: 0 };
let D = {};
function datLaiDC() {
  D = { on: false, t: 0, tOn: 0, w: 0, goc: 0, Tp: TA, Tolp: TSH, olp: true, rl: false, rlTre: 0, plg: 0, dP: D.dP ?? 0,
    Im: C0, Ia: C0, It: C0, Te: 0, TL: 0, Ip: 0, Rp: Rptc(TA, KD.R25), Uc: 0, Zx: null, tr: [], lt: [], ev: [],
    daChay: false, kepEv: false, lanOLP: 0, tLt: 0, tTr: 0 };
}
function evKD(s) { D.ev.unshift([D.on ? "t=" + fmt(D.tOn, D.tOn < 10 ? 2 : 0) + " s" : "ngắt", s]); if (D.ev.length > 40) D.ev.pop(); }
function zMachNgoai() {           // tổng trở mạch ngoài nối với cuộn đề theo kiểu khởi động và hư hỏng
  const k = KD.kieu, L = KD.loi;
  const Rp = (L === "ptcHo" && (k === "ptc" || k === "ptcr")) ? Infinity : Rptc(D.Tp, KD.R25);
  let Zx = null, zc = null;
  if (k === "ptc") Zx = isFinite(Rp) ? Cx(Rp) : null;
  else if (k === "ptcr") {
    zc = L === "crChap" ? Cx(0.05) : Zc(L === "crKho" ? KD.Cr * 0.25 : KD.Cr);
    Zx = isFinite(Rp) ? cPar(Cx(Rp), zc) : zc;
  } else if (k === "rl") Zx = D.rl ? Cx(0.05) : null;
  else if (k === "rlcd") { zc = Zc(KD.Cd); Zx = D.rl && L !== "cdHo" ? zc : null; }
  return { Zx, Rp, zc };
}
function buocDC(h) {
  D.t += h; if (D.on) D.tOn += h;
  const coDien = D.on && D.olp;
  const s = 1 - D.w / WS;
  const m = zMachNgoai();
  const r = coDien ? giaiDC(Math.max(s, 1e-4), m.Zx, KD.U) : { Im: C0, Ia: C0, It: C0, T: 0 };
  D.Im = r.Im; D.Ia = r.Ia; D.It = r.It; D.Zx = coDien ? m.Zx : null; D.Rp = m.Rp;
  // PTC: dòng qua viên gốm, phát nóng I²R, tản nhiệt ra vỏ
  let Ip = 0;
  if (coDien && isFinite(m.Rp)) {
    if (KD.kieu === "ptc") Ip = cAbs(r.Ia);
    else if (KD.kieu === "ptcr") Ip = cAbs(cMul(r.Ia, cDiv(m.zc, cAdd(Cx(m.Rp), m.zc))));
  }
  D.Ip = Ip;
  D.Icr = (coDien && KD.kieu === "ptcr" && m.Zx) ? (isFinite(m.Rp) ? cAbs(cMul(r.Ia, cDiv(Cx(m.Rp), cAdd(Cx(m.Rp), m.zc)))) : cAbs(r.Ia)) : 0;
  const Pp = isFinite(m.Rp) ? Ip * Ip * m.Rp : 0;
  const TpTruoc = D.Tp;
  D.Tp += (Pp - 0.02 * (D.Tp - TA)) / 3 * h;
  if (TpTruoc < PTC_TC + 25 && D.Tp >= PTC_TC + 25 && coDien && (KD.kieu === "ptc" || KD.kieu === "ptcr"))
    evKD(`PTC nóng ${fmt(D.Tp, 0)} °C, điện trở tăng vọt lên ${fOhm(Rptc(D.Tp, KD.R25)).join(" ")}: cuộn đề ${KD.kieu === "ptcr" ? "chỉ còn nối qua capa chạy" : "gần như bị ngắt"}`);
  D.Uc = (coDien && m.Zx && m.zc) ? cAbs(cMul(r.Ia, m.Zx)) : 0;
  // Rơ le dòng: cuộn hút nối tiếp cuộn chạy, lực từ ∝ I², tiếp điểm đóng khi I > I hút, nhả khi I < I nhả
  if (KD.kieu === "rl" || KD.kieu === "rlcd") {
    const Ic = cAbs(r.Im);
    if (KD.loi === "rlNguoc") { if (!D.rl) { D.rl = true; } }
    else if (KD.loi === "rlKet") D.rl = false;
    else if (!D.rl) {
      if (Ic > I_HUT) { D.rlTre += h; if (D.rlTre > 0.012) { D.rl = true; D.rlTre = 0; evKD(`Rơ le hút (I cuộn chạy ${fmt(Ic, 2)} A > ${fmt(I_HUT, 2)} A): tiếp điểm đóng, cuộn đề có điện${KD.kieu === "rlcd" ? " qua capa đề" : ""}`); } }
      else D.rlTre = 0;
    } else if (Ic < I_NHA && coDien) { D.rl = false; evKD(`Rơ le nhả ở ${fmt(D.w / WS * NS_RPM, 0)} vg/ph (I cuộn chạy ${fmt(Math.floor(Ic * 100) / 100, 2)} A < ${fmt(I_NHA, 2)} A): ngắt cuộn đề`); }
    else if (!coDien && KD.loi !== "rlNguoc") D.rl = false;
  } else D.rl = false;
  D.plg += ((D.rl ? 1 : 0) - D.plg) * Math.min(1, h / 0.01);
  // OLP: lưỡng kim nung bởi dòng tổng qua chân C
  const It = cAbs(r.It);
  D.Tolp += (It * It * 40 - (D.Tolp - TSH)) / 90 * h;
  if (D.olp && D.Tolp >= OLP_CAT) { D.olp = false; D.lanOLP++; evKD(`OLP nhảy (lưỡng kim ${fmt(D.Tolp, 0)} °C): cắt điện máy nén`); }
  if (!D.olp && D.Tolp <= OLP_DONG) { D.olp = true; evKD(D.on ? "OLP nguội, tự đóng lại: máy nén được cấp điện lại" : "OLP nguội, tự đóng lại"); D.tOnLai = D.tOn; D.kepEv = false; }
  // Động lực học rô to
  const TL = (coDien || D.w > 0) ? momenCan(D.w, D.dP) : 0;
  D.Te = r.T; D.TL = TL;
  D.w += (r.T - TL) / MOT.J * h; if (D.w < 0) D.w = 0;
  D.goc += (D.w / WS) * 2.2 * 360 * h / Math.max(tocHieuDung(), 0.05);   // quay "hình ảnh" ≈ 2,2 vòng/s ở tốc độ định mức
  // Chênh áp: chạy thì tăng dần tới 7 bar; dừng thì cân bằng qua ống mao
  if (D.w > 0.85 * WS) D.dP += (7 - D.dP) * h / 25; else D.dP += (0 - D.dP) * h / 70;
  if (coDien && !D.daChay && D.w > 0.9 * WS) { D.daChay = true; evKD(`Máy nén đạt tốc độ ${fmt(D.w / WS * NS_RPM, 0)} vg/ph sau ${fmt(D.tOn, 2)} s`); }
  if (coDien && !D.kepEv && D.w < 5 && D.tOn - (D.tOnLai || 0) > 0.25) { D.kepEv = true; evKD(r.T < 1e-3 ? "Cuộn đề không có điện: mômen khởi động = 0, rô to đứng yên, máy nén kêu ù" : `Mômen khởi động ${fmt(r.T, 2)} N·m < mômen cản ${fmt(TL, 2)} N·m: rô to bị ghì, máy nén kêu ù`); }
  // Ghi dữ liệu
  if (D.on && D.tOn <= 3.0005 && D.tOn - D.tTr >= 0.004) {
    D.tTr = D.tOn;
    D.tr.push([D.tOn, cAbs(r.Im), cAbs(r.Ia), It, D.w / WS * NS_RPM, coDien && m.Zx ? 1 : 0, isFinite(m.Rp) ? m.Rp : 6e4]);
  }
  if (D.t - D.tLt >= 0.5) { D.tLt = D.t; D.lt.push([D.t, D.Tp, D.Tolp, It]); if (D.lt.length > 700) D.lt.shift(); }
}
function capDien() {
  if (D.on) return;
  D.on = true; D.tOn = 0; D.tTr = -1; D.tr = []; D.daChay = false; D.kepEv = false; D.tOnLai = 0;
  evKD(`Cấp điện ${KD.U} V – ${KIEU[KD.kieu][0]}; chênh áp ${fmt(D.dP, 1)} bar, PTC ${fmt(D.Tp, 0)} °C`);
}
function ngatDien() { if (!D.on) return; evKD("Ngắt điện máy nén"); D.on = false; }
function tocHieuDung() {           // hệ số thời gian mô phỏng / thời gian thực
  if (KD.toc > 0) return KD.toc;
  return D.on && D.olp && D.tOn < 1.6 ? 0.1 : 1;
}
function chayDC(dtThuc) {
  let con = dtThuc * tocHieuDung(), n = 0;
  while (con > 1e-9 && n < 30000) {
    const nhanh = (D.on && (D.tOn < 3.2 || D.w < 0.97 * WS)) || (D.w > 1 && D.w < 0.97 * WS);
    const h = Math.min(con, nhanh ? 0.0005 : 0.005);
    buocDC(h); con -= h; n++;
  }
}
// Trạng thái xác lập (máy chạy, chênh áp 7 bar) theo cấu hình mạch ngoài cố định – dùng cho đồ thị so sánh
function xacLap(Zx, U = 220, dP = 7) {
  let lo = 0.002, hi = 0.5;
  for (let i = 0; i < 50; i++) { const s = (lo + hi) / 2, T = giaiDC(s, Zx, U).T, TL = momenCan((1 - s) * WS, dP); if (T > TL) hi = s; else lo = s; }
  const s = (lo + hi) / 2, r = giaiDC(s, Zx, U);
  const pf = Math.cos(cArg(r.It)), P = U * cAbs(r.It) * pf, Pc = momenCan((1 - s) * WS, dP) * (1 - s) * WS;
  return Object.assign(r, { s, n: (1 - s) * NS_RPM, pf, P, eta: Pc / P });
}

/* ===================== Mô phỏng mạch xả đá (timer, sò lạnh, cầu chì nhiệt, điện trở xả đá) – dùng chung ===================== */
const XD = { toc: 600, tL: 8, tX: 0.2, thMode: "tu", loi: "", teTay: null, tccTay: null };
const XP = { Qht: 160, Rht: 302, Rtm: 16000, soDong: -5, soHo: 10, cc: 72, Cdan: 1400 };
let X = {};
function datLaiXD() {
  X = { t: 0, cam: 7.55, Te: -22, ice: 260, so: true, cc: true, th: true, thPha: 0, Tcc: -22, tr: [], ev: [], tTr: -1, M: null };
  X.M = machXD();
}
function evXD(s) { const m = Math.floor(X.t / 60), p = n => String(n).padStart(2, "0"); X.ev.unshift([`${p(Math.floor(m / 60))}:${p(m % 60)}`, s]); if (X.ev.length > 40) X.ev.pop(); }
function machXD() {                 // logic tiếp điểm như app Tủ lạnh mono (timer 4 chân: 3–1 motor, 3–4 lạnh, 3–2 xả đá)
  const V3 = X.th;
  const p34 = X.cam < XD.tL;
  const V4 = V3 && p34, V2 = V3 && !p34;
  const soC = XD.loi === "soHo" ? false : XD.loi === "soDinh" ? true : X.so;
  const ccC = X.cc && XD.loi !== "ccDut";
  const J_L = V2 && soC;                 // điểm giữa sò – cầu chì mang pha L
  const ht = J_L && ccC;                 // điện trở xả đá có điện
  const tm = V3 && ccC && !J_L;          // motor timer có điện (về N qua cầu chì và điện trở xả đá)
  const tmQ = tm && XD.loi !== "tmDut";
  const U1 = J_L ? 220 : tm ? 220 * XP.Rht / (XP.Rht + XP.Rtm) : V3 ? 220 : 0;
  return { V3, p34, V4, V2, soC, ccC, J_L, ht, tm, tmQ, mn: V4, U1, tmTat: V3 && J_L };
}
function buocXD(h) {
  X.t += h;
  // Thermostat: tự động chạy 25 phút – nghỉ 15 phút
  if (XD.thMode === "tu") { X.thPha = (X.thPha + h) % 2400; const on = X.thPha < 1500; if (on !== X.th) { X.th = on; evXD(on ? "Thermostat đóng" : "Thermostat hở"); } }
  else X.th = XD.thMode === "dong";
  let M = machXD();
  // Motor timer
  if (M.tmQ) {
    const truoc = X.cam < XD.tL;
    X.cam += h / 3600;
    if (X.cam >= XD.tL + XD.tX) { X.cam -= XD.tL + XD.tX; evXD("Timer chuyển 3–2 → 3–4: hết xả đá, chạy lạnh lại"); }
    else if (truoc && X.cam >= XD.tL) evXD("Timer chuyển 3–4 → 3–2: bắt đầu xả đá");
    M = machXD();
  }
  // Nhiệt độ dàn lạnh và lớp tuyết
  if (XD.teTay !== null) X.Te = XD.teTay;
  else if (M.mn) { X.Te += (-25 - X.Te) * h / 600; if (X.Te < 0) X.ice = Math.min(900, X.ice + 0.009 * h); }
  else if (M.ht) {
    const q = XP.Qht - 1.5 * (X.Te + 15);
    if (X.Te < 0) X.Te += q * h / XP.Cdan;
    else if (X.ice > 0) { X.ice = Math.max(0, X.ice - XP.Qht * h / 334); X.Te = 0; if (X.ice === 0) evXD("Tuyết tan hết, dàn lạnh bắt đầu nóng lên"); }
    else X.Te += q * h / XP.Cdan;
  } else X.Te += (-12 - X.Te) * h / 1500;
  // Sò lạnh (cảm biến lạnh)
  if (!X.so && X.Te <= XP.soDong) { X.so = true; if (XD.loi !== "soHo") evXD(`Sò lạnh đóng (dàn ${fmt(X.Te, 1)} °C ≤ ${fmt(XP.soDong, 0)} °C)`); }
  else if (X.so && X.Te >= XP.soHo) { X.so = false; if (XD.loi !== "soDinh") evXD(`Sò lạnh hở mạch (dàn ${fmt(X.Te, 1)} °C ≥ +${XP.soHo} °C): ngắt điện trở xả đá`); }
  // Cầu chì nhiệt (cảm biến nóng) đặt sát dàn, gần điện trở
  const tccMuc = X.Te + (M.ht ? 6 : 0);
  if (XD.tccTay !== null) X.Tcc = XD.tccTay; else X.Tcc += (tccMuc - X.Tcc) * Math.min(1, h / 60);
  if (X.cc && X.Tcc >= XP.cc) { X.cc = false; evXD(`Cầu chì nhiệt đứt ở ${fmt(X.Tcc, 1)} °C ≥ ${XP.cc} °C: hở mạch điện trở xả đá vĩnh viễn`); }
  X.M = machXD();
  if (X.t - X.tTr >= 20) { X.tTr = X.t; X.tr.push([X.t / 3600, X.Te, X.Tcc, X.M.soC ? 1 : 0, X.M.ht ? 1 : 0, X.M.mn ? 1 : 0, X.M.tmQ ? 1 : 0, X.th ? 1 : 0, X.cam]); if (X.tr.length > 2400) X.tr.shift(); }
}
function chayXD(dt) { let con = dt * XD.toc; while (con > 1e-9) { const h = Math.min(con, 2); buocXD(h); con -= h; } }
function xoayTimer(sangXa) {
  if (sangXa) { if (X.cam < XD.tL) { X.cam = XD.tL + 0.0005; evXD("Xoay núm timer: 3–4 → 3–2 (ép xả đá)"); } }
  else if (X.cam >= XD.tL) { X.cam = 0; evXD("Xoay núm timer: 3–2 → 3–4 (về làm lạnh)"); }
  X.M = machXD();
}

/* ===================== Mô phỏng thermostat (bầu cảm biến – hộp xếp) ===================== */
const TSC = { k: 4, mode: "tu", tbTay: 3, loi: "", toc: 60 };
const PS134 = T => Math.exp(10.984 - 2709 / (T + 273.15));        // bar tuyệt đối – gas nạp trong bầu (R134a)
const THk = k => { if (!k) return null; const off = 4.5 - (k - 1) * 0.8; return { off, on: off + 2 }; };
const A_HX = 1.2e-4;                                            // m² diện tích hiệu dụng hộp xếp
let T_ = {};
function datLaiTS() { T_ = { t: 0, Tb: 5.5, on: false, tr: [], tTr: -1, ev: [], P: PS134(5.5) }; }
function evTS(s) { const m = Math.floor(T_.t / 60), p = n => String(n).padStart(2, "0"); T_.ev.unshift([`${p(Math.floor(m / 60))}:${p(m % 60)}`, s]); if (T_.ev.length > 30) T_.ev.pop(); }
function buocTS(h) {
  T_.t += h;
  if (TSC.mode === "tay") T_.Tb += (TSC.tbTay - T_.Tb) * Math.min(1, h / 20);
  else T_.Tb += T_.on ? (-6 - T_.Tb) * h / 3600 : (14 - T_.Tb) * h / 8000;
  T_.P = TSC.loi === "matgas" ? 0.08 : PS134(T_.Tb);
  const th = THk(TSC.k);
  if (TSC.loi === "dinh") { if (!T_.on) { T_.on = true; evTS("Tiếp điểm dính: luôn đóng"); } }
  else if (!th) { if (T_.on) { T_.on = false; evTS("Núm ở OFF: lò xo nén tối đa, tiếp điểm hở"); } }
  else if (!T_.on && T_.P >= PS134(th.on)) { T_.on = true; evTS(`Đóng: bầu ${fmt(T_.Tb, 1)} °C, áp suất ${fmt(T_.P, 2)} bar ≥ ${fmt(PS134(th.on), 2)} bar`); }
  else if (T_.on && T_.P <= PS134(th.off)) { T_.on = false; evTS(`Hở: bầu ${fmt(T_.Tb, 1)} °C, áp suất ${fmt(T_.P, 2)} bar ≤ ${fmt(PS134(th.off), 2)} bar`); }
  if (T_.t - T_.tTr >= 10) { T_.tTr = T_.t; T_.tr.push([T_.t / 60, T_.Tb, T_.on ? 1 : 0, T_.P]); if (T_.tr.length > 1500) T_.tr.shift(); }
}
function chayTS(dt) { let con = dt * TSC.toc; while (con > 1e-9) { const h = Math.min(con, 1); buocTS(h); con -= h; } }

/* ===================== Đồ thị SVG đơn giản ===================== */
function nice(a, b, n = 5) {
  const span = b - a || 1, st0 = span / n, p = Math.pow(10, Math.floor(Math.log10(st0))), e = st0 / p;
  const st = (e < 1.5 ? 1 : e < 3 ? 2 : e < 7 ? 5 : 10) * p, out = [];
  for (let v = Math.ceil(a / st) * st; v <= b + st * 1e-6; v += st) out.push(+v.toFixed(10));
  return out;
}
function veChart(svg, o) {
  const W = 600, H = o.H || 300, ml = o.ml || 54, mr = o.mr || 16, mt = o.mt || 26, mb = 38;
  svg.setAttribute("viewBox", `0 0 ${W} ${H}`);
  const [x0, x1] = o.x, [y0, y1] = o.y, lg = !!o.ylog;
  const fy = v => lg ? Math.log10(Math.max(v, 1e-9)) : v;
  const X_ = v => ml + (v - x0) / (x1 - x0) * (W - ml - mr), Y_ = v => H - mb - (fy(v) - fy(y0)) / (fy(y1) - fy(y0)) * (H - mt - mb);
  const cy = v => clamp(Y_(v), mt - 2, H - mb + 2);
  let s = "";
  (o.bands || []).forEach(b => { const a = X_(clamp(b.x0, x0, x1)), c = X_(clamp(b.x1, x0, x1)); if (c > a) s += `<rect x="${a}" y="${mt}" width="${c - a}" height="${H - mt - mb}" fill="${b.c}" opacity="${b.o ?? .12}"/>`; });
  const yt = o.yt ? o.yt : lg ? (() => { const t = []; for (let e = Math.ceil(Math.log10(y0)); e <= Math.floor(Math.log10(y1)); e++) t.push(Math.pow(10, e)); return t; })() : nice(y0, y1, o.ny || 5);
  yt.forEach(v => { const y = Y_(v); s += `<line class="gr" x1="${ml}" x2="${W - mr}" y1="${y}" y2="${y}"/><text x="${ml - 6}" y="${y + 4}" text-anchor="end">${o.yf ? o.yf(v) : lg ? fOhm(v).join(" ").replace(" Ω", "") : fmt(v, Math.abs(v) < 10 && v % 1 ? 1 : 0)}</text>`; });
  (o.xt || nice(x0, x1, o.nx || 6)).forEach(v => { const x = X_(v); s += `<line class="gr" y1="${mt}" y2="${H - mb}" x1="${x}" x2="${x}"/><text x="${x}" y="${H - mb + 15}" text-anchor="middle">${o.xf ? o.xf(v) : fmt(v, Math.abs(v) < 10 && v % 1 ? 1 : 0)}</text>`; });
  s += `<line class="ax" x1="${ml}" x2="${W - mr}" y1="${H - mb}" y2="${H - mb}"/><line class="ax" x1="${ml}" x2="${ml}" y1="${mt}" y2="${H - mb}"/>`;
  if (o.xl) s += `<text x="${(ml + W - mr) / 2}" y="${H - 4}" text-anchor="middle">${o.xl}</text>`;
  if (o.yl) s += `<text x="12" y="${(mt + H - mb) / 2}" text-anchor="middle" transform="rotate(-90 12 ${(mt + H - mb) / 2})">${o.yl}</text>`;
  (o.hl || []).forEach(l => { const y = Y_(l.y); if (y < mt - 1 || y > H - mb + 1) return; s += `<line x1="${ml}" x2="${W - mr}" y1="${y}" y2="${y}" stroke="${l.c}" stroke-width="1.3" stroke-dasharray="${l.d || "6 4"}"/>`; if (l.t) s += `<text x="${W - mr - 4}" y="${y - 4}" text-anchor="end" style="fill:${l.c}">${l.t}</text>`; });
  (o.vl || []).forEach(l => { const x = X_(l.x); if (x < ml || x > W - mr) return; s += `<line y1="${mt}" y2="${H - mb}" x1="${x}" x2="${x}" stroke="${l.c}" stroke-width="1.3" stroke-dasharray="${l.d || "6 4"}"/>`; if (l.t) s += `<text x="${x + 4}" y="${mt + 12}" style="fill:${l.c}">${l.t}</text>`; });
  s += `<defs><clipPath id="cp_${svg.id}"><rect x="${ml}" y="${mt - 3}" width="${W - ml - mr}" height="${H - mt - mb + 6}"/></clipPath></defs><g clip-path="url(#cp_${svg.id})">`;
  (o.ser || []).forEach(se => {
    if (!se.pts.length) return;
    let d = "", prev = null;
    se.pts.forEach(([x, y], i) => {
      if (y === null || !isFinite(fy(y))) { prev = null; return; }
      const X2 = X_(x).toFixed(1), Y2 = cy(y).toFixed(1);
      if (prev === null) d += `M${X2},${Y2}`; else d += se.step ? `H${X2}V${Y2}` : `L${X2},${Y2}`;
      prev = 1;
    });
    s += `<path d="${d}" fill="none" stroke="${se.c}" stroke-width="${se.w || 2}" stroke-dasharray="${se.d || ""}" stroke-linejoin="round" opacity="${se.o ?? 1}"/>`;
  });
  (o.pts || []).forEach(p => { if (p.x < x0 || p.x > x1) return; s += `<circle cx="${X_(p.x)}" cy="${cy(p.y)}" r="${p.r || 6}" fill="${p.c}" stroke="var(--surface)" stroke-width="2"/>`; if (p.t) s += `<text x="${X_(p.x) + 9}" y="${cy(p.y) - 8}" style="fill:${p.c};font-weight:600">${p.t}</text>`; });
  (o.arr || []).forEach(a => { s += `<path d="M${X_(a.x0)},${cy(a.y0)} L${X_(a.x1)},${cy(a.y1)}" stroke="${a.c}" stroke-width="1.6" fill="none" marker-end="url(#ar_${svg.id})"/>`; });
  s += `</g><defs><marker id="ar_${svg.id}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="var(--muted)"/></marker></defs>`;
  let lx = ml + 6;
  const lgItems = (o.ser || []).filter(x => x.name).concat(o.lgx || []);
  s += `<g class="lg">`;
  lgItems.forEach(se => { s += `<line x1="${lx}" x2="${lx + 18}" y1="${12}" y2="${12}" stroke="${se.c}" stroke-width="3" stroke-dasharray="${se.d || ""}"/><text x="${lx + 22}" y="16">${se.name}</text>`; lx += 30 + se.name.length * 6.1; });
  s += `</g>`;
  if (o.extra) s += o.extra(X_, Y_);
  svg.innerHTML = s;
}
