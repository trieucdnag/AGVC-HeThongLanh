/* ---------- Tính chất R449A (bảng CoolProp, nội suy theo nhiệt độ điểm sương) ---------- */
const SA = W.sat, SU = W.sup, TMAX = SA.T[SA.T.length - 1];
const clamp = (x, a, b) => Math.max(a, Math.min(b, x));
function ipS(a, T){ let x = (T - SA.T[0]) / 2; x = clamp(x, 0, SA.T.length - 1.0001); const i = Math.floor(x), f = x - i; return a[i]*(1-f) + a[i+1]*f; }
const LP = SA.p.map(Math.log);
function psat(T){ return Math.exp(ipS(LP, T)); }                 // áp suất (bar tuyệt đối) theo nhiệt độ điểm sương
function tsat(p){ let a = -50, b = TMAX; for(let i=0;i<34;i++){ const m=(a+b)/2; if(psat(m) < p) a = m; else b = m; } return (a+b)/2; }   // nhiệt độ điểm sương
function tbub(Td){ return ipS(SA.Tb, Td); }                      // nhiệt độ điểm sôi ở cùng áp suất
function dewOfBub(T){ let a = -50, b = TMAX; for(let i=0;i<30;i++){ const m=(a+b)/2; if(tbub(m) < T) a = m; else b = m; } return (a+b)/2; }
function hliq(T){ return ipS(SA.hl, dewOfBub(T)); }              // entanpi lỏng ở nhiệt độ T (lấy theo lỏng sôi)
function sup(k, Ts, d){                                          // hơi quá nhiệt: k = 'h' | 's' | 'r'; Ts nhiệt độ điểm sương, d độ quá nhiệt
  const A = SU[k]; let x = clamp((Ts - SU.T[0]) / 5, 0, SU.T.length - 1.0001), y = clamp(d / 10, 0, SU.D.length - 1.0001);
  const i = Math.floor(x), f = x - i, j = Math.floor(y), g = y - j;
  return (A[i][j]*(1-g) + A[i][j+1]*g)*(1-f) + (A[i+1][j]*(1-g) + A[i+1][j+1]*g)*f;
}
function invSup(k, Ts, v){ if(v <= sup(k, Ts, 0)) return 0; let a = 0, b = 130; for(let i=0;i<28;i++){ const m=(a+b)/2; if(sup(k, Ts, m) < v) a = m; else b = m; } return (a+b)/2; }

/* ---------- Thông số mô hình (giả định cho mô phỏng, trừ các số lấy theo catalogue) ---------- */
const PATM = 1.013;
const VD = W.VD, ETAI = 0.70, PNL = 120, ETAC = W.ETA * 980 / (980 - PNL);   // máy nén: hiệu chỉnh 1640 W / 980 W ở −10 / 50 °C
const UAC = 5;                    // tổn thất nhiệt của vỏ máy nén, đường đẩy, W/K
const CK = 183, UAK = 150;        // dàn ngưng: nhiệt dung dòng không khí (570 m³/h), k·F, W/K khi quạt 100 %
const CE = [130, 190], UAE = [45, 70];   // dàn bay hơi buồng lạnh (1,12 m²), buồng đông (1,88 m²)
const MELF = [0.18, 0.30];        // kg lỏng khi dàn bay hơi ướt toàn bộ
const KMAX = [1.7e-7, 2.0e-7];    // hệ số lưu lượng van tiết lưu nhiệt mở hoàn toàn
const SHSET = 7;                  // quá nhiệt đặt của van tiết lưu nhiệt, K
const EHX = 0.5;                  // hiệu suất thiết bị hồi nhiệt (phía hơi)
const CV = [0.020, 0.030], CSL = 0.012, CKV = 0.06, MSL = 0.02;   // quán tính các nút áp suất, kg/K; kg
const CB = [25e3, 18e3], UAW = [4, 3], FANW = 15;                 // buồng: nhiệt dung J/K, tổn thất qua vách W/K, nhiệt quạt W
const DTS = 2;                    // vi sai thermostat, K
const GKVP = 0.0015, GNRV = 0.004, KKVC = 5e-7;
const KLINE = 4.6e-5, KBLK6 = 4e-6, KBLK5 = 3e-6, KL4 = 3.2e-7, KL8 = 1.2e-7;
const RBLK = 2.5e5, RDR = 3.2e5;  // tắc đường đẩy, tắc phin lọc: bar / (kg/s)²
const HEAT = 125, UAD = 45, CC = 4000, MFMAX = 0.40, FROSTK = 1.2e-7;   // xả đá: điện trở W, gas nóng W/K, nhiệt dung dàn J/K, tuyết kg
const PSH_OUT = 22, PSH_IN = 17, PSL_OUT = 0.2, PSL_IN = 1.2;         // rơ-le áp suất kép, bar dư
const TDELAY = 30;                // trễ đóng lại của rơ-le áp suất, s
const POVL = 1250;                // công suất điện coi là quá tải động cơ, W
const MREC0 = 1.6, MRECMAX = 2.2; // lỏng trong bình chứa cao áp, kg

const S = { t:0, speed:1, quiet:false };
const D = {};
let R = {};
function reset(){
  Object.assign(S, { t:0, Te:[28, 28], Tsl:28, Tk:28, Mel:[0.05, 0.08], Tb:[28, 28], Tc2:28, Mf:0, phiK:0, hsl:sup('h', 28, 0), yi:[0.45, 0.45],
    main:true, comp:true, en:[true, true], ts:[4, -18], call:[true, true], fan:[true, true], ql:[100, 60], hx:[true, true],
    fk:100, Ta:28, kvp:3.0, kvc:0.6, kvcOn:false, kvl:2.5, kvr:11, dmode:'elec', def:false, deft:0,
    flt:new Array(13).fill(false), hide:false, hp:false, lp:false, tTrip:-99, pcs:psat(28), mvp:[0, 0], mep:[0, 0], mlp:0, mdp:0, h2p:sup('h', 28, 0), T2p:28 });
  Object.assign(D, { T1:28, T2:28, T3:28, T4:28, T5:28, T6:28, T7:28, T8:28, T9:28, T10:28, T11:28, F1:0, F2:0, SHb:[0, 0] });
}
function effC(UA, C){ return C * (1 - Math.exp(-UA / C)); }      // ε·C, W/K (môi chất đổi pha)
const NB = ['buồng lạnh', 'buồng đông'];

function step(dt){
  const F = S.flt, P = [psat(S.Te[0]), psat(S.Te[1])], psl = psat(S.Tsl), pk = psat(S.Tk);
  const pd = Math.min(pk + (F[3] ? RBLK*S.mdp*S.mdp : 0), 27.9), gd = pd - PATM, gs = S.pcs - PATM;
  // rơ-le áp suất kép
  if(!S.hp && gd >= PSH_OUT){ S.hp = true; S.tTrip = S.t; log('Rơ-le áp suất cao PSH tác động ở ' + fm(gd,1) + ' bar: dừng máy nén.', 'c'); }
  if(S.hp && gd <= PSH_IN && S.t - S.tTrip >= TDELAY){ S.hp = false; log('Áp suất đẩy về ' + fm(gd,1) + ' bar: PSH đóng lại.'); }
  if(!S.lp && gs <= PSL_OUT){ S.lp = true; S.tTrip = S.t; if(S.main && S.comp) log('Rơ-le áp suất thấp PSL tác động ở ' + fm(gs,2) + ' bar: dừng máy nén.', 'w'); }
  if(S.lp && gs >= PSL_IN && S.t - S.tTrip >= TDELAY){ S.lp = false; if(S.main && S.comp) log('Áp suất hút về ' + fm(gs,2) + ' bar: PSL đóng lại, máy nén chạy.'); }
  const run = S.main && S.comp && !S.hp && !S.lp;
  // thermostat buồng → van điện từ cấp lỏng
  for(let i = 0; i < 2; i++){
    if(!S.call[i] && S.Tb[i] >= S.ts[i] + DTS){ S.call[i] = true; if(S.main && S.en[i]) log('Thermostat ' + NB[i] + ' đóng (' + fm(S.Tb[i],1) + ' °C): mở van điện từ cấp lỏng.'); }
    if(S.call[i] && S.Tb[i] <= S.ts[i]){ S.call[i] = false; if(S.main && S.en[i]) log('Thermostat ' + NB[i] + ' ngắt ở ' + fm(S.Tb[i],1) + ' °C: đóng van điện từ cấp lỏng.'); }
  }
  const hgd = S.def && S.dmode === 'hg';
  const sv = [S.main && S.en[0] && S.call[0], S.main && S.en[1] && S.call[1] && !S.def];
  // phía cao áp: dàn ngưng, van KVR, bình chứa, phin lọc
  const fk = S.main ? S.fk/100 : 0, Tkb = tbub(S.Tk), hvk = ipS(SA.hv, S.Tk), hlk = ipS(SA.hl, S.Tk);
  const ek = effC(UAK*(0.06 + 0.94*Math.pow(fk, 0.6))*(1 - 0.9*S.phiK), CK*(0.03 + 0.97*fk));
  const SC = 2 + S.phiK*0.8*Math.max(Tkb - S.Ta, 0), T3 = Tkb - SC, h3 = hliq(T3);
  const prec = pk - 0.1 - 1.3*Math.min(1, S.phiK/0.15);
  let pl = prec, xin = 0, T3d = T3;
  if(F[9]){ pl = Math.max(prec - RDR*S.mlp*S.mlp, 1.3); const Tdl = tsat(pl), Tbl = tbub(Tdl);
    if(Tbl < T3){ const a = ipS(SA.hl, Tdl), b = ipS(SA.hv, Tdl); xin = clamp((h3 - a)/(b - a), 0, 0.9); T3d = Tbl + xin*(Tdl - Tbl); } }
  const rin = 1 / (xin/ipS(SA.rv, S.Tk) + (1 - xin)/ipS(SA.rl, S.Tk));
  // lối ra của hai dàn bay hơi: van KVP (buồng lạnh), van một chiều NRV (buồng đông)
  const okvp = F[10] ? 1 : clamp((P[0] - PATM - S.kvp)/0.4, 0, 1);
  const open = [okvp > 0.02, !(hgd || F[1])];
  const c = [];
  for(let i = 0; i < 2; i++){
    const Te = S.Te[i], pe = P[i], Tbe = tbub(Te), hle = ipS(SA.hl, Te), hve = ipS(SA.hv, Te), hfg = hve - hle;
    const def = i === 1 && S.def, fan = S.main && S.fan[i] && !def ? 1 : 0;
    const fr = i === 1 ? 1/(1 + 3*Math.pow(S.Mf/MFMAX, 1.5)) : 1;
    const uae = def ? 30 : UAE[i]*(0.08 + 0.92*fan)*fr, ee = def ? 30 : effC(uae, CE[i]*(0.05 + 0.95*fan));
    const src = def ? S.Tc2 : S.Tb[i], w = Math.min(1, S.Mel[i]/MELF[i]), Tm = Te - 0.35*(Te - Tbe), dTe = src - Tm;
    const mv = Math.max(S.mvp[i], 3e-4);
    const SH = Math.max(src - Te, 0)*(1 - Math.exp(-uae*0.5*(1 - w)/(mv*ipS(SA.cpv, Te))));
    const h5 = sup('h', Te, SH);
    let h6 = h5, h3i = h3, T4 = T3d, dTv = 0;                       // thiết bị hồi nhiệt
    if(S.hx[i] && S.mep[i] > 1e-5 && T3d > Te + SH){
      dTv = EHX*(T3d - Te - SH); h6 = sup('h', Te, SH + dTv);
      const dh = (h6 - h5)*clamp(S.mvp[i]/S.mep[i], 0, 1.5); h3i = h3 - dh; if(xin === 0) T4 = T3 - dh/ipS(SA.cpl, S.Tk);
    }
    const x4 = clamp((h3i - hle)/hfg, 0, 1), dp = Math.max(pl - pe, 0)*1e5;
    let y = 0;                                                       // van tiết lưu nhiệt
    if(sv[i]){ const e = D.SHb[i] - SHSET; S.yi[i] = clamp(S.yi[i] + 0.0015*e*dt, 0.1, 1); y = clamp(S.yi[i] + 0.05*e, 0.03, 1);
      if(i === 0 && F[11]) y = 0.05; if(i === 1 && F[12]) y = 1; }
    let me = y*KMAX[i]*Math.sqrt(rin*dp);
    if(!open[i] && S.Mel[i] >= MELF[i]) me = 0;
    let ev = (dTe >= 0 ? ee*dTe*Math.pow(w, 0.8) : 0.3*ee*dTe)/hfg;
    ev = Math.min(ev, S.Mel[i]/dt*0.5 + me*(1 - x4));
    S.Mel[i] = Math.max(0, S.Mel[i] + (me*(1 - x4) - ev)*dt);
    let ov = 0; if(open[i] && S.Mel[i] > MELF[i]){ ov = (S.Mel[i] - MELF[i])/2; S.Mel[i] -= ov*dt; }
    c.push({Te, pe, hle, hve, hfg, SH, h5, h6, h3i, T4, dTv, x4, y, me, ev, ov, w, Tm, dTe, ee, fan, Qe: def ? 0 : ev*hfg});
  }
  const mk = Math.min(GKVP*okvp*Math.max(S.Te[0] - S.Tsl, 0), 0.02);
  const mn = open[1] ? Math.min(GNRV*Math.max(S.Te[1] - S.Tsl, 0), 0.012) : 0;
  S.Te[0] = clamp(S.Te[0] + (c[0].me*c[0].x4 + c[0].ev - mk)/CV[0]*dt, -48, 60);
  if(!hgd) S.Te[1] = clamp(S.Te[1] + (c[1].me*c[1].x4 + c[1].ev - mn)/CV[1]*dt, -48, 60);
  // van điều chỉnh năng suất KVC (đi tắt gas nóng về đường hút)
  const Tdd = Math.min(tsat(pd), TMAX - 2), rhod = ipS(SA.rv, Tdd)*0.75;
  const okvc = run ? (F[7] ? 1 : (S.kvcOn ? clamp((S.kvc + PATM - psl)/0.3, 0, 1) : 0)) : 0;
  const mkvc = KKVC*okvc*Math.sqrt(rhod*Math.max(pd - psl, 0)*1e5);
  // đường hút chung: hòa trộn
  const min = mk + c[0].ov + mn + c[1].ov + mkvc;
  if(min > 1e-6){ const hin = (mk*c[0].h6 + c[0].ov*c[0].hle + mn*c[1].h6 + c[1].ov*c[1].hle + mkvc*S.h2p)/min; S.hsl += (hin - S.hsl)*Math.min(1, min*dt/MSL); }
  const hvs = ipS(SA.hv, S.Tsl), hls = ipS(SA.hl, S.Tsl), xs = S.hsl >= hvs ? 1 : clamp((S.hsl - hls)/(hvs - hls), 0.3, 1);
  const dsl = invSup('h', S.Tsl, S.hsl), rsl = xs < 1 ? ipS(SA.rv, S.Tsl)/Math.max(xs, 0.75) : sup('r', S.Tsl, dsl);
  // van điều chỉnh khởi động KVL, máy nén
  let pcs = psl, mc = 0, mleak = 0, mcs = 0, h1 = S.hsl, h2 = hvk, h2s = hvk, T2 = S.Tk, T1 = S.Tsl + dsl, Pel = 0, kvlAct = false;
  if(run){
    const Kl = F[6] ? KBLK6 : (F[5] ? KBLK5 : KLINE), KL = (F[4] ? KL4 : 0) + (F[8] ? KL8 : 0);
    const fc = p => rsl*p/psl*VD*clamp(0.92 - 0.04*pd/p, 0.02, 1), fl = p => KL*Math.sqrt(rhod*Math.max(pd - p, 0)*1e5);
    const g = p => fc(p) - fl(p) - Kl*Math.sqrt(rsl*Math.max(psl - p, 0)*1e5);
    if(g(psl) > 0){ let a = 0.2, b = psl; for(let i=0;i<24;i++){ const m=(a+b)/2; if(g(m) < 0) a = m; else b = m; } pcs = (a+b)/2; }
    const pset = S.kvl + PATM; if(pcs > pset){ pcs = pset; kvlAct = true; }
    mc = fc(pcs); mleak = Math.min(fl(pcs), mc); mcs = mc - mleak;
    const Tcs = tsat(pcs), hvc = ipS(SA.hv, Tcs); h1 = mc > 1e-6 ? (mcs*S.hsl + mleak*S.h2p)/mc : S.hsl;
    const SH1 = invSup('h', Tcs, h1), s1 = h1 >= hvc ? sup('s', Tcs, SH1) : ipS(SA.sv, Tcs) - (hvc - h1)/(Tcs + 273.15);
    T1 = Tcs + SH1; h2s = Math.max(sup('h', Tdd, invSup('s', Tdd, s1)), h1);
    const wk = (h2s - h1)/ETAI, loss = Math.min(UAC*Math.max(S.T2p - S.Ta, 0)*(1 + Math.max(S.T2p - 90, 0)/20)/Math.max(mc, 1e-3), wk);
    h2 = h1 + wk - loss; T2 = Tdd + invSup('h', Tdd, h2); Pel = PNL + mc*(h2s - h1)/ETAC;
    S.h2p += (h2 - S.h2p)*Math.min(1, dt/2); S.T2p += (T2 - S.T2p)*Math.min(1, dt/2);
  } else { S.T2p += (S.Ta - S.T2p)*Math.min(1, dt/120); S.h2p = Math.max(S.h2p - 200*dt, hvk); }
  S.Tsl = clamp(S.Tsl + (min - mcs)/CSL*dt, -48, 60);
  S.pcs = pcs;
  // xả đá dàn buồng đông
  let mhg = 0, Qh = 0;
  if(S.def){
    S.deft += dt;
    if(hgd){ const tgt = run ? S.Tk - 3 : S.Tc2; S.Te[1] += (tgt - S.Te[1])*Math.min(1, dt/6); S.Mel[1] = 0;
      const Tm2 = S.Te[1] - 0.35*(S.Te[1] - tbub(S.Te[1]));
      Qh = run ? UAD*Math.max(Tm2 - S.Tc2, 0)*(F[2] ? 0.03 : 1) : 0; mhg = Qh/Math.max(S.h2p - ipS(SA.hl, S.Te[1]), 5e4);
    } else Qh = S.main ? HEAT : 0;
    const net = Qh + (hgd ? 0 : -c[1].ev*c[1].hfg) - 3*(S.Tc2 - S.Tb[1]);
    if(S.Tc2 >= 0 && S.Mf > 0 && net > 0){ S.Mf = Math.max(0, S.Mf - net*dt/334e3); S.Tc2 = 0; } else S.Tc2 += net*dt/CC;
    if(S.Tc2 >= 10 && S.Mf <= 0){ S.def = false; log('Kết thúc xả đá sau ' + clock(S.deft).slice(3) + ' (dàn đạt +10 °C, hết tuyết): cấp lỏng lại cho buồng đông.'); }
    else if(S.deft > 1800){ S.def = false; log('Kết thúc xả đá theo thời gian (30 phút), dàn còn ' + fm(S.Mf/MFMAX*100,0) + ' % tuyết.', 'w'); }
  } else {
    const tg = S.Tb[1] - Math.max(c[1].dTe, 0)*Math.pow(c[1].w, 0.8); S.Tc2 += (tg - S.Tc2)*Math.min(1, dt/20);
    if(c[1].Qe > 0 && tg < -2) S.Mf = Math.min(MFMAX, S.Mf + FROSTK*c[1].Qe*dt);
  }
  // dàn ngưng tụ, van KVR
  const mg = Math.max(mc - mleak - mkvc - mhg, 0), Tkm = (S.Tk + Tkb)/2, Qk = ek*(Tkm - S.Ta), cr = (Qk - mg*(S.h2p - hvk))/(hvk - hlk);
  S.Tk = clamp(S.Tk + (mg - cr)/CKV*dt, -40, TMAX - 1);
  const gk = pk - PATM;
  if(run && gk < S.kvr) S.phiK = Math.min(0.92, S.phiK + 0.012*(S.kvr - gk)*dt); else S.phiK = Math.max(0, S.phiK - 0.004*Math.max(gk - S.kvr, 0.3)*dt);
  // nhiệt độ không khí trong buồng
  for(let i = 0; i < 2; i++) S.Tb[i] += (UAW[i]*(S.Ta - S.Tb[i]) + (S.main ? S.ql[i] : 0) + (c[i].fan ? FANW : 0) - c[i].Qe + (i === 1 && S.def ? 3*(S.Tc2 - S.Tb[1]) : 0))*dt/CB[i];
  // đại lượng trễ, cảm biến
  const l1 = (o, k, v, tau) => { o[k] += (v - o[k])*Math.min(1, dt/tau); };
  l1(S.mvp, 0, mk, 1); l1(S.mvp, 1, mn, 1); l1(S.mep, 0, c[0].me, 1); l1(S.mep, 1, c[1].me, 1); l1(S, 'mlp', c[0].me + c[1].me, 1.5); l1(S, 'mdp', mc, 1.5);
  const idle = i => S.mvp[i] < 1e-4 && c[i].me < 1e-5;
  l1(D, 'T1', run ? T1 : S.Tsl + 0.6*(S.Ta - S.Tsl), 7); l1(D, 'T2', run ? T2 : S.T2p, 12); l1(D, 'T3', T3, 8);
  l1(D, 'T4', c[0].me > 1e-5 ? c[0].T4 : D.T4 + 0.02*(S.Ta - D.T4), 6); l1(D, 'T5', c[1].me > 1e-5 ? c[1].T4 : D.T5 + 0.02*(S.Ta - D.T5), 6);
  const to = i => hgd && i === 1 ? S.T2p - 15 : (idle(i) ? (i === 1 && S.def ? S.Tc2 : S.Tb[i]) : c[i].Te + c[i].SH);
  l1(D, 'T6', to(0), 5); l1(D, 'T7', to(1), 5); l1(D, 'T8', S.Tb[0], 10); l1(D, 'T9', S.Tb[1], 10);
  l1(D, 'T10', idle(0) ? D.T10 + 0.02*(S.Ta - D.T10) : c[0].Te + c[0].SH + c[0].dTv, 6); l1(D, 'T11', idle(1) ? D.T11 + 0.02*(S.Ta - D.T11) : c[1].Te + c[1].SH + c[1].dTv, 6);
  const rl = ipS(SA.rl, S.Tk); l1(D, 'F1', c[0].me/rl*3.6e6, 2); l1(D, 'F2', c[1].me/rl*3.6e6, 2);
  l1(D.SHb, 0, c[0].SH, 6); l1(D.SHb, 1, c[1].SH, 6);
  S.t += dt;
  const Q0 = [c[0].Qe, c[1].Qe];
  R = {P, psl, pk, pd, prec, pl, pcs, run, sv, c, mk, mn, mkvc, okvc, okvp, mc, mcs, mleak, mhg, mg, h1, h2, h2s, h3, T1, T2, T3, T3d, SC, xin, xs, Pel, Qk, Q0, Qe:[c[0].Qe, c[1].Qe], Qh, kvlAct, hgd, fk,
       slug: run && xs < 0.97, ovl: Pel > POVL, mrec: clamp(MREC0 - S.Mel[0] - S.Mel[1] + 1.2*S.phiK, 0.1, MRECMAX)};
}
function settle(sec){ const q = S.quiet; S.quiet = true; for(let i = 0, n = Math.round(sec/0.05); i < n; i++) step(0.05); S.quiet = q; }
