/* ===== Lõi mô hình WL 210 – được build.py chèn vào trang (thay __PHYS__) và dùng được trong Node để thử ===== */
/* ---------- Tính chất R1233zd(E) bão hòa (bảng CoolProp, nội suy tuyến tính, bước 1 K) ---------- */
const NT = W.T.length;
function ip(a, T){ let x = T - W.T[0]; x = x < 0 ? 0 : (x > NT - 1.0001 ? NT - 1.0001 : x); const i = x | 0, f = x - i; return a[i]*(1-f) + a[i+1]*f; }
const LP = W.p.map(Math.log);
function psat(T){ return Math.exp(ip(LP, T)); }                       // bar tuyệt đối
function tsat(p){ const lp = Math.log(Math.max(p, W.p[0]*1.0001)); let a = 0, b = NT - 1;
  if(lp >= LP[NT-1]) return W.T[NT-1];
  while(b - a > 1){ const m = (a + b) >> 1; if(LP[m] < lp) a = m; else b = m; }
  return W.T[a] + (lp - LP[a])/(LP[b] - LP[a]); }
function hl(T){ return ip(W.hl, T); } function hv(T){ return ip(W.hv, T); }

/* ---------- Thông số mô hình ---------- */
const G0 = 9.81, PATM = 1.013, TAMB = 28, RGAS = 8.314, MR = 0.1305;
const L = 1.05, DI = 0.016, DO = 0.024, N = 70, DZ = L/N;          // ống bay hơi thủy tinh (catalogue WL 210)
const AX = Math.PI*DI*DI/4, PER = Math.PI*DI, AI = PER*L;
const KGL = 1.15, RGL = DI/2*Math.log(DO/DI)/KGL;                     // nhiệt trở vách thủy tinh quy về mặt trong, m²K/W
const CPW = 4180, RHOW = 985;
const PUMP = [0, 90, 150, 220];                                      // l/h – lưu lượng nước nóng theo cấp bơm (giả định)
const PH = 2000, CT = 12*CPW, UAT = 3;                                // điện trở 2 kW; bình nước nóng + đường ống 12 lít
const UAC0 = 120, CSYS = 4200, UAS = 1.5, VG = 0.003;                 // bình ngưng ống xoắn, nhiệt dung mạch môi chất, thể tích khí
const MRMAX = 0.012, KDRV = MRMAX/Math.sqrt(7600);                    // lưu lượng môi chất tuần hoàn tự nhiên qua van V1
const KCHF = 0.053, DTMFB = 20, XFB = 0.1;                            // khủng hoảng sôi: hệ số hiệu chỉnh, độ quá nhiệt tối thiểu sôi màng
const PS_ON = 1.2, PS_OFF = 0.9, PSV = 1.5;                           // rơ-le áp suất, van an toàn (bar dư)
const KJP = 0.004, MR0 = 1.2;                                         // bơm tia nước mol/(s·bar); lượng nạp môi chất kg
const COOP = 55*Math.pow(1/W.pc, 0)/Math.sqrt(W.M);                   // phần hằng của Cooper (bổ sung p_r khi tính)

function fAir(y){ return (1-y)*(1-y)/(1 + 30*y); }

/* ---------- Trạng thái ---------- */
const S = { t:0, speed:1, main:false, set:50, stage:2, valve:35, Vc:250, Tcw:14, jet:false,
  Tt:50, Ts:22, na:0, mR:MR0, mr:0.004, htr:false, ps:false, sv:false, Tin:18 };
const P = {   // biên dạng dọc ống (chỉ số 0 = đáy, đầu vào môi chất)
  x:new Float64Array(N), xa:new Float64Array(N), vf:new Float64Array(N), Tr:new Float64Array(N), Twi:new Float64Array(N),
  Tw:new Float64Array(N+1), q:new Float64Array(N), al:new Float64Array(N), ts:new Float64Array(N), p:new Float64Array(N),
  qc:new Float64Array(N), reg:new Array(N).fill('A'), fb:new Uint8Array(N), rho:new Float64Array(N).fill(1250)};
let R = {};   // kết quả tổng hợp lần giải gần nhất

/* ---------- Truyền nhiệt phía môi chất ---------- */
function nb(dT, A){ return dT > 0 ? Math.pow(A*dT, 1/0.33) : 0; }                // Cooper viết theo độ quá nhiệt vách
function aLiq(c, G, dT){ const Re = G*DI/c.ml, Pr = c.cl*c.ml/c.kl;
  const nf = Math.max(4.36, Re > 2300 ? 0.023*Math.pow(Re,.8)*Math.pow(Pr,.4) : 4.36);
  const Ra = G0*0.0016*Math.abs(dT)*DI*DI*DI/((c.ml/c.rl)*(c.kl/(c.rl*c.cl)));
  const nn = 0.15*Math.cbrt(Ra); return c.kl/DI*Math.cbrt(nf*nf*nf + nn*nn*nn); }
function aVap(c, G){ const Re = G*DI/c.mv, Pr = c.cv*c.mv/c.kv; return c.kv/DI*Math.max(4.36, Re > 2300 ? 0.023*Math.pow(Re,.8)*Math.pow(Pr,.4) : 4.36); }
function aCv(c, G, x){ if(x < 0.005) return aLiq(c, G*(1-x), 0)*0.5;
  const Re = G*(1-x)*DI/c.ml, Pr = c.cl*c.ml/c.kl, alo = c.kl/DI*Math.max(4.36, Re > 2300 ? 0.023*Math.pow(Re,.8)*Math.pow(Pr,.4) : 4.36);
  const iX = Math.pow(x/(1-x), .9)*Math.sqrt(c.rl/c.rv)*Math.pow(c.mv/c.ml, .1);
  return alo*2.35*Math.pow(iX + 0.213, 0.736); }
function aFb(c, dT){ dT = Math.max(dT, 0.5); const hp = c.hfg + 0.4*c.cv*dT;          // Bromley – sôi màng trong ống
  return 0.62*Math.pow(c.kv*c.kv*c.kv*c.rv*(c.rl - c.rv)*G0*hp/(c.mv*DI*dT), .25); }
function qChf(c, x, sub){ const qk = 0.131*c.hfg*Math.sqrt(c.rv)*Math.pow(c.sg*G0*(c.rl - c.rv), .25);
  return KCHF*qk*(x < 0 ? 1 + 0.1*Math.pow(c.rl/c.rv, .75)*c.cl*sub/c.hfg : Math.max(0.1, 1 - x)); }
function props(ts, p){ return { ts, p, rl:ip(W.rl,ts), rv:ip(W.rv,ts), hl:ip(W.hl,ts), hv:ip(W.hv,ts), cl:ip(W.cl,ts), cv:ip(W.cv,ts),
  kl:ip(W.kl,ts), kv:ip(W.kv,ts), ml:ip(W.ml,ts), mv:ip(W.mv,ts), sg:ip(W.sg,ts), hfg:ip(W.hv,ts) - ip(W.hl,ts),
  A: COOP*Math.pow(p/W.pc, .12)*Math.pow(-Math.log10(p/W.pc), -.55) }; }

/* q phía môi chất theo nhiệt độ mặt trong vách Twi, chế độ k */
function qRef(k, c, G, x, Tr, Twi){ const dTs = Twi - c.ts;
  switch(k){
    case 'L': return aLiq(c, G, Twi - Tr)*(Twi - Tr) + nb(dTs, c.A);
    case 'S': return dTs < 0 ? 800*dTs : nb(dTs, c.A) + aCv(c, G, x)*dTs;
    case 'K': return dTs < 0 ? 800*dTs : aFb(c, dTs)*dTs;
    case 'F': return aVap(c, G)*(1 + 2*(1 - x))*dTs;
    default:  return aVap(c, G)*(Twi - Tr);                 // 'V' hơi quá nhiệt
  } }
function wallSolve(k, c, G, x, Tr, Tw, Rout){          // Illinois (dây cung có kẹp khoảng) – hàm f tăng đơn điệu
  const f = T => qRef(k, c, G, x, Tr, T) - (Tw - T)/Rout;
  let a = Math.min(Tr, Tw) - 0.5, b = Math.max(Tr, Tw) + 0.5, fa = f(a), fb = f(b), side = 0, m = (a + b)/2;
  for(let i = 0; i < 30; i++){
    m = (a*fb - b*fa)/(fb - fa); const fm = f(m);
    if(Math.abs(fm)*Rout < 0.003 || b - a < 0.002) break;
    if(fm*fb > 0){ b = m; fb = fm; if(side === -1) fa /= 2; side = -1; }
    else { a = m; fa = fm; if(side === 1) fb /= 2; side = 1; }
  }
  return { Twi: m, q: (Tw - m)/Rout };
}

/* ---------- Giải biên dạng dọc ống (dòng ngược chiều: môi chất đi lên, nước nóng đi xuống) ---------- */
const C = new Array(N);
function march(TwBot, mw, mr, hin, rec){
  const G = mr/AX; let h = hin, Tw = TwBot, post = false;
  if(rec) P.Tw[0] = TwBot;
  for(let i = 0; i < N; i++){
    const c = C[i], x = (h - c.hl)/c.hfg;
    let Tr, k;
    if(x < 0){ Tr = c.ts + (h - c.hl)/c.cl; k = 'L'; }
    else if(x < 1){ Tr = c.ts; k = 'S'; }
    else { Tr = c.ts + (h - c.hv)/c.cv; k = 'V'; }
    const xdo = R.xdo || 0.85;
    if(k === 'S' && x >= xdo) k = 'F';
    if(P.fb[i] && (k === 'L' || k === 'S') && x < XFB){ k = 'K'; post = true; }
    else if(post && k === 'S') k = 'F';                       // sau khủng hoảng sôi: dòng phân tán, vách khô
    const Rout = RGL + (DI/DO)/R.aw;
    const s = wallSolve(k, c, G, x, Tr, Tw, Rout);
    const dQ = s.q*PER*DZ;
    if(rec){ P.x[i] = x; P.Tr[i] = Tr; P.Twi[i] = s.Twi; P.q[i] = s.q; P.al[i] = Math.abs(s.Twi - Tr) > 0.01 ? s.q/(s.Twi - Tr) : 0;
      P.reg[i] = k; P.qc[i] = qChf(c, x, c.ts - Tr); P.nbf = P.nbf || new Float64Array(N);
      P.nbf[i] = k === 'L' ? nb(s.Twi - c.ts, c.A)/Math.max(1, s.q) : 0; }
    h += dQ/mr; Tw += dQ/(mw*CPW);
    if(rec) P.Tw[i+1] = Tw;
  }
  return { Tw, h };
}
function solveProfile(){
  const Vw = S.main && !S.ps ? PUMP[S.stage] : 0, mw = Math.max(Vw, 2)/3.6e6*RHOW;   // bơm tắt: nước trong vỏ gần như đứng yên
  R.aw = Vw > 0 ? 900*Math.pow(Vw/150, .8) : 150;
  const pTop = S.Ts !== undefined ? psat(S.Ts) + R.pa : PATM;
  // áp suất dọc ống theo cột thủy tĩnh (khối lượng riêng hỗn hợp lần giải trước)
  let pp = pTop;
  for(let i = N - 1; i >= 0; i--){ pp += P.rho[i]*G0*DZ/2/1e5; P.p[i] = pp; pp += P.rho[i]*G0*DZ/2/1e5; const ts = tsat(P.p[i]); P.ts[i] = ts; C[i] = props(ts, P.p[i]); }
  const T1 = S.Tt, hin = hl(S.Tin), mr = S.mr;
  // bắn điểm: tìm nhiệt độ nước ra T2 (đáy) sao cho nước vào ở đỉnh đúng bằng T1 – phương pháp dây cung, dự phòng chia đôi
  const lo = Math.min(S.Tin, T1) - 1, gF = v => march(v, mw, mr, hin, false).Tw - T1;
  let x0 = Math.min(T1, Math.max(lo, R.T2 !== undefined ? R.T2 : T1 - 1)), x1 = Math.max(lo, x0 - 0.3), g0 = gF(x0), g1 = gF(x1), Tb = x0;
  for(let it = 0; it < 8; it++){
    if(Math.abs(g1) < 0.004){ Tb = x1; break; }
    const xn = x1 - g1*(x1 - x0)/((g1 - g0) || 1e-9);
    if(!(xn > lo - 0.5 && xn < T1 + 0.5)){ Tb = NaN; break; }
    x0 = x1; g0 = g1; x1 = xn; g1 = gF(x1); Tb = x1;
  }
  if(!isFinite(Tb) || Math.abs(g1) > 0.05){ let a = lo, b = T1; for(let it = 0; it < 24; it++){ const m = (a + b)/2; if(gF(m) > 0) b = m; else a = m; } Tb = (a + b)/2; }
  const out = march(Tb, mw, mr, hin, true);
  const a = Tb, b = Tb;
  // tỉ phần hơi thực (Levy – kể đến sôi quá lạnh), độ rỗng (Zivi), khối lượng riêng hỗn hợp
  let xd = 0; for(let i = 0; i < N; i++) if(P.reg[i] === 'L' && P.nbf[i] > 0.15 || P.reg[i] === 'K'){ xd = P.x[i]; break; }
  xd = Math.min(-0.005, Math.max(-0.08, xd || -0.005));
  let onb = -1;
  for(let i = 0; i < N; i++){ const c = C[i], x = P.x[i];
    if(onb < 0 && ((P.reg[i] === 'L' && P.nbf[i] > 0.15) || P.reg[i] !== 'L')) onb = i;
    let xa = x >= 1 ? 1 : (onb >= 0 && x > xd ? x - xd*Math.exp(x/xd - 1) : 0);
    xa = Math.max(0, Math.min(1, xa)); P.xa[i] = xa;
    const vf = xa <= 0 ? 0 : (xa >= 1 ? 1 : 1/(1 + (1 - xa)/xa*Math.pow(c.rv/c.rl, 2/3)));
    P.vf[i] = vf; P.rho[i] = vf*c.rv + (1 - vf)*c.rl;
    const k = P.reg[i];
    P.reg[i] = k === 'K' ? 'K' : k === 'V' ? 'G' : k === 'F' ? 'F' :
      (vf < 0.02 ? (k === 'L' && P.nbf[i] > 0.15 ? 'B' : (k === 'L' ? 'A' : 'C')) : vf < 0.25 ? 'C' : vf < 0.75 ? 'D' : 'E');
  }
  // khủng hoảng sôi (DNB) có trễ: sôi bọt → sôi màng khi q > q_th; sôi màng → sôi bọt khi độ quá nhiệt vách < ΔT_min
  let ev = 0;
  for(let i = 0; i < N; i++){ const dTs = P.Twi[i] - P.ts[i];
    if(!P.fb[i] && P.x[i] < XFB && P.q[i] > P.qc[i] && P.reg[i] !== 'A'){ P.fb[i] = 1; ev = 1; }
    else if(P.fb[i] && (dTs < DTMFB + 1.5*Math.max(0, P.ts[i] - P.Tr[i]) || P.x[i] >= XFB)){ P.fb[i] = 0; ev = ev || -1; } }
  let qs = 0, ns = 0; for(let i = 0; i < N; i++) if(P.x[i] >= 0 && P.x[i] < 1){ qs += P.q[i]; ns++; }
  const qk0 = qChf(C[0], 0, 0); R.qk0 = qk0;
  R.xdo = Math.min(0.92, Math.max(0.5, 0.92 - 0.35*(ns ? qs/ns : 0)/qk0));
  const top = C[N-1];
  R.Qe = mr*(out.h - hin); R.mw = mw; R.Vw = Vw; R.T2 = (a + b)/2; R.xo = (out.h - top.hl)/top.hfg;
  R.T4 = R.xo < 1 ? top.ts : top.ts + (out.h - top.hv)/top.cv;
  R.vm = 0; for(let i = 0; i < N; i++) R.vm += P.vf[i]/N;
  R.ev = ev; R.dp = (P.p[0] - pTop);
  return R;
}

/* ---------- Bước thời gian: bình nước nóng, bình góp – ngưng tụ, lưu lượng môi chất, khí không ngưng ---------- */
function gasState(){ const pv = psat(S.Ts), pa = S.na*RGAS*(S.Ts + 273.15)/VG/1e5; return { pv, pa, p: pv + pa, y: pa/(pv + pa) }; }
function step(dt, solve){
  let g = gasState(); R.pa = g.pa;
  if(solve || R.Qe === undefined) solveProfile();
  const prel = g.p - PATM;
  if(!S.ps && prel >= PS_ON){ S.ps = true; R.evPs = 1; }
  if(S.ps && prel < PS_OFF){ S.ps = false; R.evPs = -1; }
  // bình nước nóng: điện trở theo bộ điều nhiệt (trễ ±0,5 K)
  if(S.Tt < S.set - 0.5) S.htr = true; if(S.Tt > S.set + 0.5) S.htr = false;
  const Ph = S.main && !S.ps && S.htr ? PH : 0, Pp = S.main && !S.ps && S.stage > 0 ? 29 : 0;
  const Qw = R.Vw > 0 ? R.mw*CPW*(S.Tt - R.T2) : 0;
  S.Tt += (Ph + Pp - Qw - UAT*(S.Tt - TAMB))/CT*dt;
  // ngưng tụ trong ống xoắn đồng (hiệu quả ε–NTU), khí không ngưng làm giảm hệ số truyền nhiệt
  const mc = S.Vc/3.6e6*999, UA = UAC0*fAir(g.y);
  const Qc = mc > 1e-5 ? mc*CPW*(1 - Math.exp(-UA/(mc*CPW)))*(S.Ts - S.Tcw) : 0;
  const Qe = R.Vw > 0 ? R.Qe : R.Qe*0.15;
  S.Ts += (Qe - Qc - UAS*(S.Ts - TAMB))/CSYS*dt;
  S.Ts = Math.max(0.5, Math.min(100, S.Ts));
  // môi chất lỏng hồi về đáy ống: quá lạnh nhờ ống xoắn, trao đổi nhiệt với phòng trên đường hồi
  let Tin = S.Ts - 0.6*Math.max(0, S.Ts - S.Tcw)*Math.min(1, S.Vc/150); Tin += 0.03*(TAMB - Tin); S.Tin = Tin;
  // tuần hoàn tự nhiên: cột lỏng đường hồi – cột hỗn hợp trong ống bay hơi
  let dpd = 0; for(let i = 0; i < N; i++) dpd += (ip(W.rl, Tin) - P.rho[i])*G0*DZ;
  const fill = Math.max(0, Math.min(1, (S.mR - 0.6)/0.3));
  const kv = Math.pow(S.valve/100, 1.5);                       // đặc tính van V1 (gần đồng phần trăm)
  const tgt = kv*(KDRV*Math.sqrt(Math.max(dpd, 0)) + 0.0008)*fill + 0.00005;
  S.mr += (Math.min(tgt, MRMAX*1.1) - S.mr)*(1 - Math.exp(-dt/4));
  // bơm tia nước hút khí; van an toàn xả
  g = gasState(); let nOut = 0;
  if(S.jet){ const pu = 0.035; if(g.p > pu) nOut += KJP*(g.p - pu); }
  const sv = g.p - PATM > PSV; if(sv) nOut += 0.4*(g.p - PATM - PSV) + 0.01; R.svOpen = sv;
  S.na = Math.max(0, S.na - g.y*nOut*dt); S.mR = Math.max(0, S.mR - (1 - g.y)*nOut*MR*dt);
  R.Qc = Qc; R.Ph = Ph; R.Qw = Qw; R.g = g; R.T6 = mc > 1e-5 ? S.Tcw + Qc/(mc*CPW) : S.Tcw;
  S.t += dt;
}
function airFor(Ts, pa){ return pa*1e5*VG/(RGAS*(Ts + 273.15)); }
