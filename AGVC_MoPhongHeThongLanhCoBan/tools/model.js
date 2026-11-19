/* ===== Mô hình xác lập hệ thống lạnh một cấp 4 thiết bị (dùng chung cho trang và cho kiểm tra bằng Node) =====
   Ẩn số: t0 (cân bằng lưu lượng máy nén = van tiết lưu tay) và tk (cân bằng nhiệt dàn ngưng).
   Dàn bay hơi: vùng sôi (phần diện tích w) + vùng quá nhiệt; dàn ngưng: vùng làm mát hơi – ngưng tụ + vùng quá lạnh (zs).
   Lượng môi chất nạp cố định: lỏng dồn về dàn bay hơi (w tăng) thì lỏng trong dàn ngưng giảm (zs giảm) và ngược lại.
   Ba loại hệ thống (giá trị danh định giả định cho giảng dạy, quạt 100 %, dàn sạch):
     ac – điều hòa không khí: Q0 = 3,5 kW, t0 = 7 °C, tk = 48 °C, gió vào dàn lạnh 27 °C, dàn nóng 35 °C, van mở 40 %
     tm – tủ mát:             Q0 = 0,8 kW, t0 = −8 °C, tk = 45 °C, gió trong tủ 4 °C,  dàn nóng 32 °C, van mở 34 %
     td – tủ đông:            Q0 = 0,6 kW, t0 = −28 °C, tk = 45 °C, gió trong tủ −18 °C, dàn nóng 32 °C, van mở 26 %
   Lưu lượng qua van tăng theo độ quá lạnh trước van (KAPPA), lượng nạp phân bố giữa hai dàn theo BETA. */
'use strict';
const MODEL = (function(){
  const clamp = (x, a, b) => Math.max(a, Math.min(b, x));
  const SYS = {
    ac:{ten:'Điều hòa không khí', Q0:3500, Te:7, Tk:48, SH:5, SC:5, Tae:27, Tak:35, dTe:10, dTk:8.5, op:40, ref:'R410A', TaeR:[18, 32], cho:'phòng', pi:6},
    tm:{ten:'Tủ mát', Q0:800, Te:-8, Tk:45, SH:6, SC:4, Tae:4, Tak:32, dTe:5, dTk:7, op:34, ref:'R134a', TaeR:[-2, 12], cho:'tủ mát', pi:8},
    td:{ten:'Tủ đông', Q0:600, Te:-28, Tk:45, SH:6, SC:4, Tae:-18, Tak:32, dTe:5, dTk:7, op:26, ref:'R404A', TaeR:[-28, -8], cho:'tủ đông', pi:11},
  };
  const NOM = {W0:0.65, ZS0:0.12};
  const FOUL = {UA:[1, 0.8, 0.6], AIR:[1, 0.9, 0.75]};          // sạch – bẩn ít – bẩn nhiều
  let BETA = 0.45, KAPPA = 0.08;                                                // phân bố lượng nạp dàn bay hơi ↔ dàn ngưng
  const CT = {
    pit:{ten:'Pittông', vo:'kín, vỏ hạ áp', shell:'low', em:0.80,
         ev:pi => 0.93*(1 - 0.045*(Math.pow(pi, 1/1.1) - 1)), ei:pi => 0.76 - 0.012*Math.max(0, pi - 3)},
    rot:{ten:'Rô-to lăn', vo:'kín, vỏ cao áp', shell:'high', em:0.82,
         ev:pi => 0.97 - 0.022*pi, ei:pi => 0.78 - 0.010*Math.max(0, pi - 3)},
    scr:{ten:'Xoắn ốc (scroll)', vo:'kín, vỏ hạ áp', shell:'low', em:0.84,
         ev:pi => 0.98 - 0.012*pi, ei:pi => 0.82 - 0.008*Math.pow(pi - 3.0, 2)},
  };
  function props(F){
    const SA = F.sat, SU = F.sup, n = SA.T.length, T0 = SA.T[0];
    const LP = SA.p.map(Math.log), LPL = SA.pl.map(Math.log);
    const ip = (a, T) => { let x = clamp(T - T0, 0, n - 1.0001); const i = Math.floor(x), f = x - i; return a[i]*(1-f) + a[i+1]*f; };
    const psat = T => Math.exp(ip(LP, T)), pbub = T => Math.exp(ip(LPL, T));
    function tsat(p){ let a = T0, b = SA.T[n-1]; for(let i=0;i<40;i++){ const m=(a+b)/2; if(psat(m) < p) a = m; else b = m; } return (a+b)/2; }
    const ns = SU.T.length, nd = SU.D.length;
    function sup(k, Ts, d){
      const A = SU[k]; const x = clamp((Ts - SU.T[0])/5, 0, ns - 1.0001), y = clamp(d/5, 0, nd - 1.0001);
      const i = Math.floor(x), f = x - i, j = Math.floor(y), g = y - j;
      return (A[i][j]*(1-g) + A[i][j+1]*g)*(1-f) + (A[i+1][j]*(1-g) + A[i+1][j+1]*g)*f;
    }
    function invSup(k, Ts, v){ if(v <= sup(k, Ts, 0)) return 0; let a = 0, b = SU.D[nd-1]; for(let i=0;i<32;i++){ const m=(a+b)/2; if(sup(k, Ts, m) < v) a = m; else b = m; } return (a+b)/2; }
    const g = k => T => ip(SA[k], T);
    return {psat, pbub, tsat, sup, invSup, hl:g('hl'), hlT:g('hlT'), tb:g('tb'), hv:g('hv'), sl:g('sl'), sv:g('sv'), rl:g('rl'), rv:g('rv'), cpl:g('cpl'), cpv:g('cpv'), dome:F.dome};
  }
  // trạng thái theo (t bão hòa, h): trả t, x (x = null khi ngoài vòm), s, rho
  function stateTh(P, Ts, h){
    const hl = P.hl(Ts), hv = P.hv(Ts);
    if(h >= hv){ const d = P.invSup('h', Ts, h); return {t:Ts + d, x:null, s:P.sup('s', Ts, d), r:P.sup('r', Ts, d), sh:d}; }
    const tb = P.tb(Ts);
    if(h <= hl){ // lỏng chưa sôi: tìm t theo h ≈ h'(t)
      let a = tb - 60, b = tb; for(let i=0;i<30;i++){ const m=(a+b)/2; if(P.hlT(m) < h) a = m; else b = m; }
      const t = (a+b)/2; return {t, x:null, s:P.sl(Ts) - (hl - h)/(t + 273.15), r:P.rl(t), sc:tb - t}; }
    // hơi ẩm: nhiệt độ tăng dần từ điểm sôi tb đến điểm sương Ts theo độ khô (môi chất có độ trượt)
    const x = (h - hl)/(hv - hl); return {t:tb + x*(Ts - tb), x, s:P.sl(Ts) + x*(P.sv(Ts) - P.sl(Ts)), r:1/(x/P.rv(Ts) + (1-x)/P.rl(tb))};
  }
  function effCF(NTU, Cr){ // hiệu quả trao đổi nhiệt ngược chiều
    if(Math.abs(1 - Cr) < 1e-6) return NTU/(1 + NTU);
    const e = Math.exp(-NTU*(1 - Cr)); return (1 - e)/(1 - Cr*e);
  }
  // Máy nén: trạng thái 1 (cửa hút) → 1a (vào buồng nén) → 2c (cuối nén) → 2 (cửa đẩy)
  function comp(P, ct, VD, Te, Tk, h1){
    const c = CT[ct], p0 = P.psat(Te), pk = P.psat(Tk), pi = pk/p0;
    const ev = clamp(c.ev(pi), 0.05, 1), ei = clamp(c.ei(pi), 0.5, 0.9);
    const hlk = P.hl(Tk), hvk = P.hv(Tk), hle = P.hl(Te), hve = P.hv(Te);
    let h1a = h1, wi = 0, L = 0, m = 0, xa = 1, rho = 0, h2s = 0;
    for(let k = 0; k < (c.shell === 'low' ? 5 : 1); k++){
      let s1a;
      if(h1a >= hve){ const d = P.invSup('h', Te, h1a); rho = P.sup('r', Te, d); s1a = P.sup('s', Te, d); xa = 1; }
      else { xa = clamp((h1a - hle)/(hve - hle), 0.05, 1); rho = P.rv(Te); s1a = P.sl(Te) + xa*(P.sv(Te) - P.sl(Te)); }
      m = ev*VD*rho/xa;
      if(s1a >= P.sv(Tk)) h2s = P.sup('h', Tk, P.invSup('s', Tk, s1a));
      else { const x = (s1a - P.sl(Tk))/(P.sv(Tk) - P.sl(Tk)); h2s = hlk + x*(hvk - hlk); }
      wi = Math.max(h2s - h1a, 1)/ei; L = wi*(1/c.em - 1);
      if(c.shell === 'low') h1a = h1 + L;
    }
    const h2c = h1a + wi, h2 = c.shell === 'high' ? h2c + L : h2c;
    return {m, h1a, h2c, h2, h2s, ev, ei, em:c.em, pi, xa, rho1a:rho, wi, L, Nel:m*(h2 - h1)};
  }
  function evap(P, m, h4, Te, Tae, UA, C, KSH){
    const hle = P.hl(Te), hve = P.hv(Te), cp = P.cpv(Te);
    const x4 = clamp((h4 - hle)/(hve - hle), 0, 1), dT = Tae - (Te - 0.5*(1 - x4)*(Te - P.tb(Te)));   // t trung bình vùng sôi
    if(m <= 0 || dT <= 0.05) return {w:1, h1:h4, x1:clamp((h4 - hle)/(hve - hle), 0, 1), Qs:0};
    const Qfull = C*(1 - Math.exp(-UA/C))*dT, need = m*(hve - h4);
    if(need >= Qfull){ const h1 = h4 + Qfull/m; return {w:1, h1, x1:clamp((h1 - hle)/(hve - hle), 0, 1), Qs:0}; }
    const w = need/Qfull, Cs = C*(1 - w), Cr = m*cp, Cmin = Math.min(Cs, Cr), Cmax = Math.max(Cs, Cr);
    const e = effCF(UA*KSH*(1 - w)/Cmin, Cmin/Cmax), Qs = e*Cmin*dT;
    return {w, h1:hve + Qs/m, x1:1, Qs};
  }
  function subcool(P, m, Tk, Tak, UA, C, zs, KSC){
    if(zs <= 0 || m <= 0) return 0;
    const tb = P.tb(Tk);
    const Cs = C*zs, Cr = m*P.cpl(Tk), Cmin = Math.min(Cs, Cr), Cmax = Math.max(Cs, Cr);
    return effCF(UA*KSC*zs/Cmin, Cmin/Cmax)*Cmin*(tb - Tak)/Cr;
  }
  const fOpen = o => Math.pow(clamp(o, 2, 100)/100, 1.25);

  // Một điểm làm việc khi đã biết t0, tk
  function point(P, K, inp, Te, Tk, guess){
    let w = guess ? guess.w : K.W0, h1 = guess ? guess.h1 : P.sup('h', Te, K.S.SH), r = null;
    for(let it = 0; it < 8; it++){
      const zr = K.ZS0 + BETA*(K.W0 - w), zs = clamp(zr, 0, 0.4), x3 = zr < 0 ? Math.min(0.3, -zr*0.8) : 0;
      const c = comp(P, inp.ct, K.VD, Te, Tk, h1);
      const SC = x3 > 0 ? 0 : subcool(P, c.m, Tk, inp.Tak, inp.UAk, inp.Ck, zs, K.KSC);
      const h3 = x3 > 0 ? P.hl(Tk) + x3*(P.hv(Tk) - P.hl(Tk)) : P.hlT(P.tb(Tk) - SC);
      const e = evap(P, c.m, h3, Te, inp.Tae, inp.UAe, inp.Ce, K.KSH);
      w = it ? 0.5*w + 0.5*e.w : e.w; h1 = it ? 0.5*h1 + 0.5*e.h1 : e.h1;
      r = {c, zs, zr, x3, SC, h3, e};
    }
    const dp = Math.max(P.psat(Tk) - P.psat(Te), 0)*1e5, T3 = P.tb(Tk) - r.SC;
    const rho3 = 1/(r.x3/P.rv(Tk) + (1 - r.x3)/P.rl(T3));
    // lưu lượng qua van tăng theo độ quá lạnh (lỏng quá lạnh khó hóa hơi trong van hơn): hệ số KAPPA 1/K
    r.mv = K.KV*fOpen(inp.op)*Math.sqrt(rho3*dp)*(1 + KAPPA*r.SC)/(1 + KAPPA*K.SC0); r.w = w; r.h1 = h1; r.rho3 = rho3;
    return r;
  }
  function solve(P, K, inp){
    const Tlo = -44, TkHi = 68;
    let last = null;
    const solveTe = Tk => {
      let a = Tlo, b = Math.min(inp.Tae, Tk) - 0.3, r = null;
      for(let i = 0; i < 30; i++){ const m = (a+b)/2; r = point(P, K, inp, m, Tk, last); if(r.c.m - r.mv < 0) a = m; else b = m; }
      r.Te = (a+b)/2; last = r; return r;
    };
    let a = inp.Tak + 0.3, b = TkHi, r = null;
    for(let i = 0; i < 30; i++){
      const Tk = (a+b)/2; r = solveTe(Tk);
      const zsA = r.x3 > 0 ? 0 : r.zs, h3m = r.x3 > 0 ? r.h3 : P.hl(Tk);
      const Qair = inp.Ck*(1 - zsA)*(1 - Math.exp(-inp.UAk/inp.Ck))*(Tk - 0.5*(Tk - P.tb(Tk)) - inp.Tak);
      if(Qair - r.c.m*(r.c.h2 - h3m) < 0) a = Tk; else b = Tk;
    }
    r.Tk = (a+b)/2;
    return finish(P, K, inp, point(P, K, inp, r.Te, r.Tk, last), r.Te, r.Tk);
  }
  function finish(P, K, inp, r, Te, Tk){
    const c = r.c, m = c.m, p0 = P.psat(Te), pk = P.psat(Tk);
    const hlk = P.hl(Tk), hvk = P.hv(Tk), hle = P.hl(Te), hve = P.hv(Te);
    const h4 = r.h3, x4 = clamp((h4 - hle)/(hve - hle), 0, 1);
    const s1 = stateTh(P, Te, r.h1), s1a = stateTh(P, Te, c.h1a), s2c = stateTh(P, Tk, c.h2c), s2 = stateTh(P, Tk, c.h2), s3 = stateTh(P, Tk, r.h3);
    const Q0 = m*(r.h1 - h4), Qk = m*(c.h2 - r.h3), N = c.Nel;
    const zd = (1 - r.zs)*clamp((c.h2 - hvk)/Math.max(c.h2 - (r.x3 > 0 ? r.h3 : hlk), 1), 0, 1);
    return {run:true, Te, Tk, p0, pk, pi:pk/p0, m, mv:r.mv, w:r.w, zs:r.zs, zd, x3:r.x3, x4, x1:r.e.x1,
      SH:s1.sh || 0, SC:r.x3 > 0 ? 0 : P.tb(Tk) - s3.t, tbk:P.tb(Tk), tbe:P.tb(Te), T4:stateTh(P, Te, r.h3).t, h1:r.h1, h1a:c.h1a, h2c:c.h2c, h2:c.h2, h2s:c.h2s, h3:r.h3, h4,
      T1:s1.t, T1a:s1a.t, T2c:s2c.t, T2:s2.t, T3:s3.t, x1a:s1a.x, s1:s1.s, v1:1/s1.r, v1a:1/c.rho1a,
      hle, hve, hlk, hvk, Q0, Qk, N, COP:Q0/N, ev:c.ev, ei:c.ei, em:c.em, L:c.L, wi:c.wi,
      Teo:inp.Tae - Q0/inp.Ce, Tko:inp.Tak + Qk/inp.Ck, Vtt:m/c.rho1a*3600, err:Math.abs(r.c.m - r.mv)/Math.max(m, 1e-9)};
  }
  // Hiệu chỉnh theo chế độ danh định
  function calibrate(P, ct, sys){
    const S = SYS[sys || 'ac'], K = {sys:sys || 'ac', S}, Te = S.Te, Tk = S.Tk;
    K.Ce = S.Q0/S.dTe;
    const h3 = P.hlT(P.tb(Tk) - S.SC), h1 = P.sup('h', Te, S.SH), m = S.Q0/(h1 - h3);
    K.VD = m/comp(P, ct, 1, Te, Tk, h1).m;
    const c = comp(P, ct, K.VD, Te, Tk, h1);
    K.Ck = m*(c.h2 - h3)/S.dTk;     // lưu lượng gió dàn ngưng theo độ tăng nhiệt độ gió danh định
    const x4 = (h3 - P.hl(Te))/(P.hv(Te) - P.hl(Te)), need = m*(P.hv(Te) - h3), dT = S.Tae - (Te - 0.5*(1 - x4)*(Te - P.tb(Te)));
    K.UAe = -K.Ce*Math.log(1 - need/(NOM.W0*K.Ce*dT)); K.W0 = NOM.W0;
    let a = 0.005, b = 3;
    for(let i = 0; i < 50; i++){ const k = (a+b)/2, e = evap(P, m, h3, Te, S.Tae, K.UAe, K.Ce, k); if(P.invSup('h', Te, e.h1) < S.SH) a = k; else b = k; }
    K.KSH = (a+b)/2;
    K.ZS0 = NOM.ZS0;
    K.UAk = -K.Ck*Math.log(1 - m*(c.h2 - P.hl(Tk))/(K.Ck*(1 - K.ZS0)*(Tk - 0.5*(Tk - P.tb(Tk)) - S.Tak)));
    a = 0.005; b = 5;
    for(let i = 0; i < 50; i++){ const k = (a+b)/2; if(subcool(P, m, Tk, S.Tak, K.UAk, K.Ck, K.ZS0, k) < S.SC) a = k; else b = k; }
    K.KSC = (a+b)/2;
    K.SC0 = S.SC; const dp = (P.psat(Tk) - P.psat(Te))*1e5; K.KV = m/(fOpen(S.op)*Math.sqrt(P.rl(P.tb(Tk) - S.SC)*dp));
    return K;
  }
  // Đầu vào hiệu dụng từ thao tác: quạt (%), độ bẩn (0, 1, 2), độ mở van (%), nhiệt độ không khí vào
  function inputs(K, u){
    const ak = u.fk/100*FOUL.AIR[u.dk], ae = u.fe/100*FOUL.AIR[u.de];
    return {ct:u.ct, op:u.op, Tak:u.Tak, Tae:u.Tae,
      Ck:K.Ck*ak, UAk:K.UAk*Math.pow(ak, 0.6)*FOUL.UA[u.dk],
      Ce:K.Ce*ae, UAe:K.UAe*Math.pow(ae, 0.6)*FOUL.UA[u.de]};
  }
  return {NOM, SYS, CT, FOUL, props, calibrate, inputs, solve, stateTh, clamp, setBeta:b => { BETA = b; }, setKappa:k => { KAPPA = k; }, setW0:w => { NOM.W0 = w; }};
})();
if(typeof module !== 'undefined') module.exports = MODEL;
