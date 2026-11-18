// ===================================================================================================
// model.js – Mô hình cơ học lưu chất dòng hai pha trong ống nằm ngang của dàn bay hơi và dàn ngưng tụ
// AGVC · Tác giả: ThS. Lê Vĩnh Triều – Bộ môn Điện lạnh, Khoa Điện, Trường Cao đẳng nghề An Giang
//
// Giải dọc một nhánh ống (chia N đoạn), mỗi đoạn:
//   – trạng thái môi chất (p, h) → pha, độ khô x, nhiệt độ (bảng CoolProp tính trước, tools/gen.py)
//   – hệ số rỗng ε: Rouhani–Axelsson (dạng Steiner) khi sôi; trung bình logarit Homogeneous – RA (El Hajal) khi ngưng
//   – chế độ dòng chảy: bản đồ Wojtan – Ursenbacher – Thome (2005) khi sôi; El Hajal – Thome – Cavallini (2003) khi ngưng
//   – hệ số tỏa nhiệt: Wojtan – Ursenbacher – Thome (sôi), Thome – El Hajal – Cavallini (ngưng), Gnielinski (một pha)
//   – tổn thất áp suất ma sát: Müller-Steinhagen – Heck / Friedel / Lockhart – Martinelli (Chisholm); một pha: Churchill
//   – tổn thất gia tốc (động lượng) theo mô hình dòng tách pha; tổn thất co chữ U (Chisholm, hệ số B)
//   – dòng nhiệt q từ / ra không khí: q = (t_kk − t)/(1/α_tr + 1/(α_kk·β·η_c))   (quy về mặt trong ống)
// ===================================================================================================
'use strict';
const g0 = 9.81;
const PI = Math.PI;

// ---------------- tra bảng tính chất -----------------------------------------------------------------
function bsearch(a, v) {                 // chỉ số i sao cho a[i] ≤ v < a[i+1] (a tăng dần), kẹp biên
  let lo = 0, hi = a.length - 1;
  if (v <= a[0]) return 0;
  if (v >= a[hi]) return hi - 1;
  while (hi - lo > 1) { const m = (lo + hi) >> 1; if (a[m] <= v) lo = m; else hi = m; }
  return lo;
}
const SATK = ['T', 'p', 'tb', 'hl', 'hv', 'rl', 'rv', 'ml', 'mv', 'kl', 'kv', 'cl', 'cv', 'sg'];

function makeFluid(name, D) {
  const S = D.sat, U = D.sup;
  const lnp = S.p.map(Math.log);
  const F = { name, dome: D.dome, M: D.M, pc: D.dome.pc * 1e5, tmin: S.T[0], tmax: S.T[S.T.length - 1] };
  function rowAt(i, f) { const o = {}; for (const k of SATK) o[k] = S[k][i] + (S[k][i + 1] - S[k][i]) * f; return o; }
  // bão hòa theo áp suất p (Pa)
  F.sat = function (p) {
    const v = Math.log(p / 1e5), i = bsearch(lnp, v);
    const f = (v - lnp[i]) / (lnp[i + 1] - lnp[i]);
    const o = rowAt(i, f); o.p = p; o.td = o.T; o.hlv = o.hv - o.hl; o.out = v < lnp[0] || v > lnp[lnp.length - 1];
    return o;
  };
  // áp suất bão hòa theo nhiệt độ điểm sương (°C)
  F.pT = function (t) { const i = bsearch(S.T, t), f = (t - S.T[i]) / (S.T[i + 1] - S.T[i]); return Math.exp(lnp[i] + (lnp[i + 1] - lnp[i]) * f) * 1e5; };
  // lỏng (bão hòa ở nhiệt độ điểm sôi T) – dùng cho lỏng quá lạnh
  F.liqT = function (t) { const i = bsearch(S.tb, t), f = (t - S.tb[i]) / (S.tb[i + 1] - S.tb[i]); return rowAt(i, f); };
  F.liqH = function (h) { const i = bsearch(S.hl, h), f = (h - S.hl[i]) / (S.hl[i + 1] - S.hl[i]); const o = rowAt(i, f); o.t = o.tb; return o; };
  // hơi quá nhiệt: nội suy song tuyến theo (t bão hòa, độ quá nhiệt)
  F.sup = function (td, dT) {
    const i = bsearch(U.T, td), fi = Math.min(Math.max((td - U.T[i]) / (U.T[i + 1] - U.T[i]), 0), 1);
    const dd = Math.max(dT, 0), j = bsearch(U.D, dd), fj = (dd - U.D[j]) / (U.D[j + 1] - U.D[j]);
    const o = {};
    for (const k of 'hrmkc') {
      const a = U[k][i][j] + (U[k][i][j + 1] - U[k][i][j]) * fj, b = U[k][i + 1][j] + (U[k][i + 1][j + 1] - U[k][i + 1][j]) * fj;
      o[k] = a + (b - a) * fi;
    }
    return o;
  };
  F.supH = function (td, h) {          // độ quá nhiệt theo entanpi (chia đôi)
    let a = 0, b = 100;
    if (F.sup(td, b).h < h) { const s = F.sup(td, 100); return 100 + (h - s.h) / s.c; }
    for (let k = 0; k < 40; k++) { const m = (a + b) / 2; if (F.sup(td, m).h < h) a = m; else b = m; }
    return (a + b) / 2;
  };
  // trạng thái tại (p, h)
  F.state = function (p, h) {
    const s = F.sat(p);
    const x = (h - s.hl) / s.hlv;
    if (x <= 0) {
      const L = F.liqH(h);
      return { ph: 'L', x, t: L.tb, s, rho: L.rl, mu: L.ml, k: L.kl, cp: L.cl };
    }
    if (x >= 1) {
      const dT = F.supH(s.td, h), V = F.sup(s.td, dT);
      return { ph: 'V', x, t: s.td + dT, s, rho: V.r, mu: V.m, k: V.k, cp: V.c, dT };
    }
    return { ph: 'TP', x, t: s.tb + (s.td - s.tb) * x, s };
  };
  return F;
}

// ---------------- một pha -----------------------------------------------------------------------------
function fChurchill(Re, eD) {             // hệ số ma sát Darcy, mọi chế độ (Churchill 1977)
  Re = Math.max(Re, 1);
  const A = Math.pow(2.457 * Math.log(1 / (Math.pow(7 / Re, 0.9) + 0.27 * eD)), 16);
  const B = Math.pow(37530 / Re, 16);
  return 8 * Math.pow(Math.pow(8 / Re, 12) + Math.pow(A + B, -1.5), 1 / 12);
}
function fBlasius(Re) { return Re < 1187 ? 64 / Math.max(Re, 1) : 0.3164 / Math.pow(Re, 0.25); }   // Darcy
function nuSingle(Re, Pr) {               // Gnielinski; tầng Nu = 4,36 (q = const); chuyển tiếp nội suy 2300–3000
  const gn = r => { const f = Math.pow(0.79 * Math.log(r) - 1.64, -2); return (f / 8) * (r - 1000) * Pr / (1 + 12.7 * Math.sqrt(f / 8) * (Math.pow(Pr, 2 / 3) - 1)); };
  if (Re <= 2300) return 4.36;
  if (Re >= 3000) return gn(Re);
  const w = (Re - 2300) / 700; return 4.36 * (1 - w) + gn(3000) * w;
}

// ---------------- hệ số rỗng -------------------------------------------------------------------------
function epsHom(x, s) { return 1 / (1 + (1 - x) / x * s.rv / s.rl); }
function epsRA(x, G, s) {                 // Rouhani – Axelsson, dạng Steiner (1993) cho ống nằm ngang
  const a = (1 + 0.12 * (1 - x)) * (x / s.rv + (1 - x) / s.rl);
  const b = 1.18 * (1 - x) * Math.pow(g0 * s.sg * (s.rl - s.rv), 0.25) / (G * Math.sqrt(s.rl));
  return x / s.rv / (a + b);
}
function epsLM(x, G, s) {                 // El Hajal – Thome – Cavallini: trung bình logarit
  const h = epsHom(x, s), r = epsRA(x, G, s);
  return Math.abs(h - r) < 1e-9 ? h : (h - r) / Math.log(h / r);
}
function thetaStrat(e) {                  // góc phân tầng (rad) – xấp xỉ Biberg
  const l = 1 - e;
  const v = PI * l + Math.pow(1.5 * PI, 1 / 3) * (1 - 2 * l + Math.pow(l, 1 / 3) - Math.pow(e, 1 / 3))
    - 0.005 * l * e * (1 - 2 * l) * (1 + 4 * (l * l + e * e));
  return Math.min(Math.max(2 * PI - 2 * v, 0), 2 * PI);
}
function geo(e) {                         // đại lượng không thứ nguyên của mặt cắt phân tầng
  const th = thetaStrat(e);
  return { th, ALD: PI / 4 * (1 - e), AVD: PI / 4 * e, hLD: 0.5 * (1 - Math.cos((2 * PI - th) / 2)) };
}
const clampX = x => Math.min(Math.max(x, 1e-4), 0.9999);

// ---------------- bản đồ chế độ dòng chảy ------------------------------------------------------------
const REG = {
  L:   { c: 'L',   ten: 'Lỏng một pha' },
  S:   { c: 'S',   ten: 'Phân tầng' },
  SW:  { c: 'SW',  ten: 'Phân tầng gợn sóng' },
  SSW: { c: 'Sl+SW', ten: 'Nút + phân tầng gợn sóng' },
  Sl:  { c: 'Sl',  ten: 'Dòng nút (slug)' },
  I:   { c: 'I',   ten: 'Gián đoạn' },
  A:   { c: 'A',   ten: 'Hình khuyên' },
  D:   { c: 'D',   ten: 'Khô vách (dryout)' },
  M:   { c: 'M',   ten: 'Sương mù (mist)' },
  V:   { c: 'V',   ten: 'Hơi một pha' },
};
function qKut(s) { return 0.131 * Math.sqrt(s.rv) * Math.pow(g0 * (s.rl - s.rv) * s.sg, 0.25) * s.hlv; }   // q tới hạn Kutateladze
function xIA(s) { return 1 / (0.2914 * Math.pow(s.rv / s.rl, -1 / 1.75) * Math.pow(s.ml / s.mv, -1 / 7) + 1); }

// Wojtan – Ursenbacher – Thome 2005 (bay hơi): các đường chuyển chế độ tại độ khô x
function curvesEvap(x, G, q, s, D) {
  x = clampX(x);
  const e = epsRA(x, G, s), m = geo(e);
  const qr = Math.max(q, 0) / qKut(s);
  const F1 = 646 * qr * qr + 64.8 * qr, F2 = 18.8 * qr + 1.023;
  const WeFr = g0 * D * D * s.rl / s.sg;
  const Gw = Math.sqrt(16 * Math.pow(m.AVD, 3) * g0 * D * s.rl * s.rv / (x * x * PI * PI * Math.sqrt(Math.max(1 - Math.pow(2 * m.hLD - 1, 2), 1e-6)))
    * (PI * PI / (25 * m.hLD * m.hLD) * Math.pow(1 - x, -F1) * Math.pow(WeFr, -F2) + 1))
    + 50 - 75 * Math.exp(-Math.pow(x * x - 0.97, 2) / (x * (1 - x)));
  const Gs = Math.cbrt(226.3 * 226.3 * m.ALD * m.AVD * m.AVD * s.rv * (s.rl - s.rv) * s.ml * g0 / (x * x * (1 - x) * PI * PI * PI));
  const qc = Math.max(qr, 1e-3);
  const a = D / (s.rv * s.sg), b = 1 / (g0 * D * s.rv * (s.rl - s.rv));
  const Gdry = Math.pow(1 / 0.235 * (Math.log(0.58 / x) + 0.52) * Math.pow(a, -0.17) * Math.pow(b, -0.37) * Math.pow(s.rv / s.rl, -0.25) * Math.pow(qc, -0.70), 0.926);
  const Gmist = Math.pow(1 / 0.0058 * (Math.log(0.61 / x) + 0.57) * Math.pow(a, -0.38) * Math.pow(b, -0.15) * Math.pow(s.rv / s.rl, 0.09) * Math.pow(qc, -0.27), 0.943);
  return { e, m, Gw, Gs, Gdry: isFinite(Gdry) ? Gdry : NaN, Gmist: isFinite(Gmist) ? Gmist : NaN };
}
function dryoutX(G, q, s, D) {            // độ khô bắt đầu / kết thúc khô vách
  const qc = Math.max(q / qKut(s), 1e-3);
  const We = G * G * D / (s.rv * s.sg), Fr = G * G / (s.rv * (s.rl - s.rv) * g0 * D);
  const xdi = 0.58 * Math.exp(0.52 - 0.235 * Math.pow(We, 0.17) * Math.pow(Fr, 0.37) * Math.pow(s.rv / s.rl, 0.25) * Math.pow(qc, 0.70));
  const xde = 0.61 * Math.exp(0.57 - 0.0058 * Math.pow(We, 0.38) * Math.pow(Fr, 0.15) * Math.pow(s.rv / s.rl, -0.09) * Math.pow(qc, 0.27));
  return { xdi: Math.min(xdi, 0.999), xde: Math.min(Math.max(xde, Math.min(xdi, 0.999) + 1e-3), 1) };
}
function regimeEvap(x, G, q, s, D) {
  const xia = xIA(s);
  const c = curvesEvap(x, G, q, s, D);
  const cia = curvesEvap(xia, G, q, s, D);
  const Gs = x < xia ? cia.Gs : c.Gs;
  const dr = dryoutX(G, q, s, D);
  let reg;
  if (G < Gs) reg = 'S';
  else if (G < c.Gw) reg = x < xia ? (G > cia.Gw ? 'Sl' : 'SSW') : 'SW';
  else reg = x < xia ? 'I' : 'A';
  if ((reg === 'A' || reg === 'I') && x >= dr.xdi) reg = x >= dr.xde ? 'M' : 'D';
  return { reg, e: c.e, m: c.m, Gw: c.Gw, Gs, GwIA: cia.Gw, xia, ...dr, Gdry: c.Gdry, Gmist: c.Gmist };
}

// El Hajal – Thome – Cavallini 2003 (ngưng tụ)
function curvesCond(x, G, s, D) {
  x = clampX(x);
  const e = epsLM(x, G, s), m = geo(e);
  const FrWe = s.sg / (g0 * D * D * s.rl);
  const Gw = Math.sqrt(16 * Math.pow(m.AVD, 3) * g0 * D * s.rl * s.rv / (x * x * PI * PI * Math.sqrt(Math.max(1 - Math.pow(2 * m.hLD - 1, 2), 1e-6)))
    * (PI * PI / (25 * m.hLD * m.hLD) * FrWe + 1)) + 50;
  const Gs = Math.cbrt(226.3 * 226.3 * m.ALD * m.AVD * m.AVD * s.rv * (s.rl - s.rv) * s.ml * g0 / (x * x * (1 - x) * PI * PI * PI)) + 20 * x;
  const xi = Math.pow(1.138 + 2 * Math.log10(PI / (1.5 * m.ALD)), -2);
  const Gmist = Math.sqrt(7680 * m.AVD * m.AVD * g0 * D * s.rl * s.rv / (x * x * PI * PI * xi) * FrWe);
  return { e, m, Gw, Gs, Gmist };
}
function regimeCond(x, G, s, D) {
  const xia = xIA(s);
  const c = curvesCond(x, G, s, D);
  const Gs = x < xia ? curvesCond(xia, G, s, D).Gs : c.Gs;
  let reg;
  if (G < Gs) reg = 'S';
  else if (G < c.Gw) reg = 'SW';
  else reg = x < xia ? 'I' : (G > c.Gmist ? 'M' : 'A');
  return { reg, e: c.e, m: c.m, Gw: c.Gw, Gs, Gmist: c.Gmist, xia };
}

// ---------------- hệ số tỏa nhiệt hai pha ------------------------------------------------------------
function filmDelta(D, AL, wet) {          // chiều dày màng lỏng trên phần chu vi ướt (rad)
  const r2 = D * D / 4 - 2 * AL / Math.max(wet, 1e-3);
  return r2 <= 0 ? D / 2 : Math.min(D / 2 - Math.sqrt(r2), D / 2);
}
function alphaVap(G, x, s, D) {           // hơi đi riêng (Dittus – Boelter) – phần vách khô
  const e = Math.max(x, 0.01);
  const Re = G * x * D / (e * s.mv), Pr = s.cv * s.mv / s.kv;
  return 0.023 * Math.pow(Math.max(Re, 100), 0.8) * Math.pow(Pr, 0.4) * s.kv / D;
}
function alphaMist(G, x, s, D) {          // Wojtan: vùng sương mù
  const ReH = G * D / s.mv * (x + s.rv / s.rl * (1 - x));
  const Y = 1 - 0.1 * Math.pow(Math.max((s.rl / s.rv - 1) * (1 - x), 0), 0.4);
  const Pr = s.cv * s.mv / s.kv;
  return 2e-8 * Math.pow(ReH, 1.97) * Math.pow(Pr, 1.06) * Math.pow(Y, -1.83) * s.kv / D;
}
function alphaEvapBase(x, G, q, s, D, F, R) {      // không xét khô vách
  const e = R.e, A = PI * D * D / 4, AL = A * (1 - e);
  let thDry = 0;
  const Gw = R.Gw, Gs = R.Gs, ts = R.m.th;
  if (R.reg === 'S') thDry = ts;
  else if (R.reg === 'SW') thDry = Math.pow(Math.max((Gw - G) / Math.max(Gw - Gs, 1e-6), 0), 0.61) * ts;
  else if (R.reg === 'SSW') thDry = (x / R.xia) * Math.pow(Math.max((Gw - G) / Math.max(Gw - Gs, 1e-6), 0), 0.61) * ts;
  thDry = Math.min(Math.max(thDry, 0), 2 * PI * 0.98);
  const wet = 2 * PI - thDry;
  const delta = filmDelta(D, AL, wet);
  const pr = s.p / F.pc;
  const anb = 0.8 * 55 * Math.pow(pr, 0.12) * Math.pow(-Math.log10(pr), -0.55) * Math.pow(F.M, -0.5) * Math.pow(Math.max(q, 1), 0.67);
  const Red = 4 * G * (1 - x) * delta / ((1 - e) * s.ml);
  const PrL = s.cl * s.ml / s.kl;
  const acb = 0.0133 * Math.pow(Math.max(Red, 1), 0.69) * Math.pow(PrL, 0.4) * s.kl / delta;
  const awet = Math.cbrt(anb * anb * anb + acb * acb * acb);
  const av = alphaVap(G, x, s, D);
  const a = (thDry * av + wet * awet) / (2 * PI);
  return { a, thDry, delta, anb, acb, awet, av, Red, PrL };
}
function alphaEvap(x, G, q, s, D, F) {
  const R = regimeEvap(x, G, q, s, D);
  const B = alphaEvapBase(x, G, q, s, D, F, R);
  let a = B.a;
  if (x > R.xdi) {                        // khô vách: nội suy giữa α(x_di) và α_mist(x_de)
    const Rdi = regimeEvap(R.xdi, G, q, s, D);
    const adi = alphaEvapBase(R.xdi, G, q, s, D, F, Rdi).a;
    const am = alphaMist(G, R.xde, s, D);
    a = x >= R.xde ? alphaMist(G, x, s, D) : adi - (x - R.xdi) / (R.xde - R.xdi) * (adi - am);
    B.dry = true;
  }
  return { ...R, ...B, a };
}
function alphaCond(x, G, dTw, s, D) {     // Thome – El Hajal – Cavallini 2003
  const R = regimeCond(x, G, s, D);
  const e = R.e, A = PI * D * D / 4, AL = A * (1 - e);
  let th = 0;
  if (R.reg === 'S') th = R.m.th;
  else if (R.reg === 'SW') th = R.m.th * Math.sqrt(Math.max((R.Gw - G) / Math.max(R.Gw - R.Gs, 1e-6), 0));
  th = Math.min(th, 2 * PI * 0.98);
  const delta = filmDelta(D, AL, 2 * PI - th);
  const uV = G * x / (s.rv * e), uL = G * (1 - x) / (s.rl * (1 - e));
  let fi = 1 + Math.sqrt(uV / Math.max(uL, 1e-6)) * Math.pow((s.rl - s.rv) * g0 * delta * delta / s.sg, 0.25);
  if (R.reg === 'S') fi = 1 + (fi - 1) * G / R.Gs;
  const ReL = 4 * G * (1 - x) * delta / ((1 - e) * s.ml), PrL = s.cl * s.ml / s.kl;
  const ac = 0.003 * Math.pow(Math.max(ReL, 1), 0.74) * Math.sqrt(PrL) * s.kl / delta * fi;
  const af = 0.728 * Math.pow(s.rl * (s.rl - s.rv) * g0 * s.hlv * Math.pow(s.kl, 3) / (s.ml * D * Math.max(dTw, 0.05)), 0.25);
  const a = (th * af + (2 * PI - th) * ac) / (2 * PI);
  return { ...R, a, thDry: th, delta, ac, af, fi, ReL, PrL };
}

// ---------------- tổn thất áp suất hai pha -----------------------------------------------------------
function dpdzTP(meth, x, G, s, D) {
  const Rel = G * D / s.ml, Rev = G * D / s.mv;
  const flo = fBlasius(Rel), fgo = fBlasius(Rev);
  const Alo = flo * G * G / (2 * s.rl * D), Bgo = fgo * G * G / (2 * s.rv * D);
  if (meth === 'MSH') {
    const Gm = Alo + 2 * (Bgo - Alo) * x;
    return { v: Gm * Math.pow(1 - x, 1 / 3) + Bgo * x * x * x, phi2: NaN, X: NaN, lo: Alo };
  }
  if (meth === 'Friedel') {
    const rh = 1 / (x / s.rv + (1 - x) / s.rl);
    const E = (1 - x) * (1 - x) + x * x * s.rl * fgo / (s.rv * flo);
    const Fv = Math.pow(x, 0.78) * Math.pow(1 - x, 0.224);
    const H = Math.pow(s.rl / s.rv, 0.91) * Math.pow(s.mv / s.ml, 0.19) * Math.pow(1 - s.mv / s.ml, 0.7);
    const Fr = G * G / (g0 * D * rh * rh), We = G * G * D / (s.sg * rh);
    const phi2 = E + 3.24 * Fv * H / (Math.pow(Fr, 0.045) * Math.pow(We, 0.035));
    return { v: phi2 * Alo, phi2, X: NaN, lo: Alo };
  }
  // Lockhart – Martinelli, hằng số Chisholm C
  const ReL = G * (1 - x) * D / s.ml, ReV = G * x * D / s.mv;
  const dl = fBlasius(ReL) * Math.pow(G * (1 - x), 2) / (2 * s.rl * D);
  const dv = fBlasius(ReV) * Math.pow(G * x, 2) / (2 * s.rv * D);
  const tl = ReL > 1187, tv = ReV > 1187;
  const C = tl && tv ? 20 : (!tl && tv ? 12 : (tl && !tv ? 10 : 5));
  const X = Math.sqrt(dl / Math.max(dv, 1e-12));
  const phi2 = 1 + C / X + 1 / (X * X);
  return { v: phi2 * dl, phi2, X, C, lo: Alo };
}
function momFlux(st, G, e) {              // thông lượng động lượng G²·v' (Pa)
  if (st.ph !== 'TP') return G * G / st.rho;
  const s = st.s, x = st.x;
  return G * G * (x * x / (s.rv * e) + (1 - x) * (1 - x) / (s.rl * (1 - e)));
}
function dpBend(st, G, zlo = 0.35, RD = 1.4) {   // co U 180°: Chisholm (1980) – hệ số B
  if (st.ph !== 'TP') return zlo * G * G / (2 * st.rho);
  const s = st.s, x = st.x, B = 1 + 2.2 / (zlo * (2 + RD));
  return zlo * G * G / (2 * s.rl) * (1 + (s.rl / s.rv - 1) * (B * x * (1 - x) + x * x));
}

// ---------------- mô phỏng một nhánh ống -------------------------------------------------------------
// cfg: F (môi chất), mode 'evap'|'cond', D m, L m (1 nhánh), nc nhánh, Lp m chiều dài 1 lượt, e độ nhám m,
//      mdot kg/s (cả dàn), tin °C nhiệt độ bão hòa (điểm sương) đầu vào, hin J/kg, tAir °C, aAir W/(m²K),
//      beta = F_ngoài/F_trong, eta hiệu suất cánh, dp 'MSH'|'Friedel'|'LM', N số đoạn
function simulate(cfg) {
  const F = cfg.F, D = cfg.D, A = PI * D * D / 4, N = cfg.N || 160, dz = cfg.L / N;
  const mc = cfg.mdot / cfg.nc, G = mc / A;
  const Ro = 1 / (cfg.aAir * cfg.beta * cfg.eta);
  const ev = cfg.mode === 'evap';
  let p = F.pT(cfg.tin), h = cfg.hin;
  const seg = [];
  let st = F.state(p, h), Q = 0, dpF = 0, dpM = 0, dpB = 0, q = 5000, warn = '';
  let epsPrev = st.ph === 'TP' ? (ev ? epsRA(st.x, G, st.s) : epsLM(st.x, G, st.s)) : (st.ph === 'V' ? 1 : 0);
  const nPass = Math.max(1, Math.round(cfg.L / cfg.Lp)), Lpe = cfg.L / nPass;   // chiều dài thực mỗi lượt
  let nextBend = 1;
  for (let i = 0; i < N; i++) {
    const z0 = i * dz, s = st.s;
    let a, info = {}, reg, e;
    // ---- hệ số tỏa nhiệt & dòng nhiệt (lặp theo q)
    if (st.ph === 'TP') {
      for (let it = 0; it < 6; it++) {
        if (ev) info = alphaEvap(st.x, G, q, s, D, F);
        else info = alphaCond(st.x, G, Math.max(q, 50) / Math.max(info.a || 2000, 50), s, D);
        a = info.a;
        const qn = (ev ? cfg.tAir - st.t : st.t - cfg.tAir) / (1 / a + Ro);
        q = it === 0 ? qn : 0.5 * q + 0.5 * qn;
        if (q <= 0) { q = Math.max(q, 0); }
      }
      reg = info.reg; e = info.e;
    } else {
      const Re = G * D / st.mu, Pr = st.cp * st.mu / st.k;
      a = nuSingle(Re, Pr) * st.k / D;
      q = Math.max((ev ? cfg.tAir - st.t : st.t - cfg.tAir) / (1 / a + Ro), 0);
      reg = st.ph; e = st.ph === 'V' ? 1 : 0;
      info = { Re, Pr };
    }
    const tw = ev ? st.t + q / a : st.t - q / a;
    const dQ = q * PI * D * dz;            // W, một nhánh
    // ---- ma sát
    let fr, dpdz;
    if (st.ph === 'TP') { fr = dpdzTP(cfg.dp, st.x, G, s, D); dpdz = fr.v; }
    else { const Re = G * D / st.mu; const f = fChurchill(Re, cfg.e / D); dpdz = f * G * G / (2 * st.rho * D); fr = { f, Re }; }
    const hn = h + (ev ? dQ : -dQ) / mc;
    let pn = p - dpdz * dz;
    if (pn < F.pT(F.tmin + 0.5)) { warn = 'Áp suất giảm xuống dưới giới hạn bảng tính chất (−45 °C) – nhánh ống quá dài / lưu lượng quá lớn.'; break; }
    let stn = F.state(pn, hn);
    const en = stn.ph === 'TP' ? (ev ? epsRA(stn.x, G, stn.s) : epsLM(stn.x, G, stn.s)) : (stn.ph === 'V' ? 1 : 0);
    const dm = momFlux(stn, G, en) - momFlux(st, G, epsPrev);
    pn -= dm;
    // ---- co chữ U
    let db = 0;
    if (nextBend < nPass && z0 + dz >= nextBend * Lpe - 1e-9) { db = dpBend(stn, G); pn -= db; nextBend++; }
    if (pn < F.pT(F.tmin + 0.5)) { warn = 'Áp suất giảm xuống dưới giới hạn bảng tính chất (−45 °C) – nhánh ống quá dài / lưu lượng quá lớn.'; break; }
    // ---- vận tốc, Re
    let uL = 0, uV = 0, ReL = 0, ReV = 0;
    if (st.ph === 'TP') {
      uL = G * (1 - st.x) / (s.rl * (1 - e)); uV = G * st.x / (s.rv * e);
      ReL = G * (1 - st.x) * D / s.ml; ReV = G * st.x * D / s.mv;
    } else if (st.ph === 'L') { uL = G / st.rho; ReL = G * D / st.mu; }
    else { uV = G / st.rho; ReV = G * D / st.mu; }
    const rhoH = st.ph === 'TP' ? 1 / (st.x / s.rv + (1 - st.x) / s.rl) : st.rho;
    seg.push({
      z: z0 + dz / 2, z0, z1: z0 + dz, p, h, x: st.x, ph: st.ph, t: st.t, td: s.td, tb: s.tb, tw, q, a, e, reg,
      uL, uV, uH: G / rhoH, S: uL > 0 && uV > 0 ? uV / uL : NaN, ReL, ReV, dpdz, dmdz: dm / dz, db, info, fr, rhoH,
    });
    Q += dQ; dpF += dpdz * dz; dpM += dm; dpB += db;
    p = pn; h = hn; st = stn; epsPrev = en;
  }
  const out = F.state(p, h), inn = F.state(F.pT(cfg.tin), cfg.hin);
  // chiều dài các vùng & chế độ
  const zone = {}, regL = {};
  for (const s of seg) { zone[s.ph] = (zone[s.ph] || 0) + dz; regL[s.reg] = (regL[s.reg] || 0) + dz; }
  const aw = k => { let n = 0, d = 0; for (const s of seg) if (s.ph === k) { n += s.a * dz; d += dz; } return d ? n / d : NaN; };
  return {
    cfg, seg, G, mc, A, Ro, warn, dz,
    Q: Q * cfg.nc, dp: dpF + dpM + dpB, dpF, dpM, dpB,
    pin: F.pT(cfg.tin), pout: p, hout: h, out, inn,
    tdIn: cfg.tin, tdOut: out.s.td, tbOut: out.s.tb,
    SH: out.ph === 'V' ? out.t - out.s.td : NaN, SC: out.ph === 'L' ? out.s.tb - out.t : NaN,
    zone, regL, aTP: aw('TP'), aL: aw('L'), aV: aw('V'), nPass, Lpe,
  };
}

// van tiết lưu nhiệt giữ độ quá nhiệt: tìm ṁ (chia đôi theo log ṁ)
function simulateTXV(cfg, SHset) {
  let lo = Math.log(cfg.mdot / 30), hi = Math.log(cfg.mdot * 6), r = null;
  const sh = R => (R.warn ? -99 : (R.out.ph === 'V' ? R.SH : (R.out.x - 1) * 20));
  for (let k = 0; k < 26; k++) {
    const m = (lo + hi) / 2;
    r = simulate({ ...cfg, mdot: Math.exp(m) });
    if (sh(r) > SHset) lo = m; else hi = m;
  }
  r = simulate({ ...cfg, mdot: Math.exp((lo + hi) / 2) });
  return r;
}

if (typeof module !== 'undefined') module.exports = { makeFluid, simulate, simulateTXV, regimeEvap, regimeCond, curvesEvap, curvesCond, dryoutX, xIA, epsRA, epsLM, epsHom, thetaStrat, geo, dpdzTP, REG, qKut, fChurchill, nuSingle, alphaEvap, alphaCond };
