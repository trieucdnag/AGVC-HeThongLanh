/* Lõi mô hình ET 431 – được build.py nhúng vào et431.html; chạy được bằng Node (tools/test.js).
   Cần biến W (bảng tính chất R513A từ gen.py) và hàm log(msg, cls) có sẵn trước khi nạp. */
'use strict';
/* ---------- Tính chất R513A (bảng CoolProp, nội suy) ---------- */
const SA = W.sat, SU = W.sup;
const clamp = (x, a, b) => Math.max(a, Math.min(b, x));
function ipS(a, T){ let x = (T - SA.T[0]) / 2; x = clamp(x, 0, SA.T.length - 1.0001); const i = Math.floor(x), f = x - i; return a[i]*(1-f) + a[i+1]*f; }
const LP = SA.p.map(Math.log);
function psat(T){ return Math.exp(ipS(LP, T)); }                 // bar tuyệt đối
function tsat(p){ let a = -50, b = 80; for(let i=0;i<36;i++){ const m=(a+b)/2; if(psat(m) < p) a = m; else b = m; } return (a+b)/2; }
function tLiq(h){ let a = -50, b = 80; for(let i=0;i<34;i++){ const m=(a+b)/2; if(ipS(SA.hl, m) < h) a = m; else b = m; } return (a+b)/2; }   // nhiệt độ lỏng theo entanpi
function sup(k, Ts, d){                                          // hơi quá nhiệt: k = 'h' | 's' | 'r'; Ts nhiệt độ bão hòa, d độ quá nhiệt
  const A = SU[k]; let x = clamp((Ts - SU.T[0]) / 5, 0, SU.T.length - 1.0001), y = clamp(d / 10, 0, SU.D.length - 1.0001);
  const i = Math.floor(x), f = x - i, j = Math.floor(y), g = y - j;
  return (A[i][j]*(1-g) + A[i][j+1]*g)*(1-f) + (A[i+1][j]*(1-g) + A[i+1][j+1]*g)*f;
}
function invSup(k, Ts, v){ if(v <= sup(k, Ts, 0)) return 0; let a = 0, b = 130; for(let i=0;i<30;i++){ const m=(a+b)/2; if(sup(k, Ts, m) < v) a = m; else b = m; } return (a+b)/2; }

/* ---------- Thông số mô hình (giả định cho mô phỏng, trừ các số lấy theo catalogue) ---------- */
const PATM = 1.013, CPW = 4180, RHOW = 0.998;                     // nước: J/(kg·K), kg/L
const VD = W.VD, ETAI = 0.70, PNL = 70, ETAC = W.ETA * 514 / (514 - PNL);   // máy nén: 1308 W / 514 W ở 7,2 / 54,4 °C
const UA1 = 32, CA1 = 75;        // (1) dàn ống cánh: k·F, W/K khi quạt 100 %; nhiệt dung dòng không khí (≈ 220 m³/h)
const UA2 = 80;                  // (2) dàn tấm: k·F, W/K
const UAK = 230;                 // (6) dàn ngưng ống lồng xoắn: k·F, W/K
const NTU8 = 1.3;                // (8) bộ quá nhiệt ống lồng: NTU theo phía hơi
const MEL1 = 0.12, MEL2 = 0.07;  // kg lỏng khi dàn ướt toàn bộ
const CEV = 0.022, CKV = 0.040;  // quán tính phía thấp áp, cao áp, kg/K
const KTX1 = 2.6e-7, KTX2 = 7.5e-7;   // hệ số lưu lượng van TXV1, TXV2 mở hoàn toàn
const VT = 30, UAT = 4, PPUMP = 45;   // bồn nước 30 lít; tổn thất bồn ra không khí W/K; nhiệt bơm truyền vào nước W
const UAC = 160;                 // (4) bộ làm mát nước bằng nước máy: k·F, W/K
const PSH_OUT = 16, PSH_IN = 12, PSL_OUT = 0.3, PSL_IN = 1.5;   // rơ-le áp suất, bar dư
const FSC = 0.03;                // phần diện tích dàn ngưng làm quá lạnh lỏng

const S = { t:0, speed:1, Te:22, Tk:22, Tt:20, M1:0, M2:0, y1:0.5, y2:0.5, mv1:0, mv2:0, q2p:0, ice:0,
            main:true, comp:true, pump:true, fan:100, sv1:false, sv2:true, vq:true, vb:false, sh1:6, sh2:6,
            f2:120, f3:150, ftap:120, Ttap:24, Ta:28, cc:true, pc:true, hp:false, lp:false, quiet:false };
const D = { T1:22, T2:22, T3:22, T4:22, T5:22, T6:22, T7:22, T8:22, T9:22, T10:20, T11:20, T12:25, T13:20, F1:0, F2:0, F3:0, SH1:0, SH2:0 };
let R = {};

function effC(UA, C){ return C > 1e-9 ? C * (1 - Math.exp(-UA / C)) : 0; }   // ε·C, W/K (một phía đổi pha)
function step(dt){
  const p0 = psat(S.Te), pk = psat(S.Tk), g0 = p0 - PATM, gk = pk - PATM;
  if(!S.hp && gk >= PSH_OUT){ S.hp = true; log('Rơ-le áp suất cao PSH tác động ở ' + fm(gk,1) + ' bar: dừng máy nén. Kiểm tra bơm nước, lưu lượng nước giải nhiệt F3, nhiệt độ bồn.', 'c'); }
  if(S.hp && gk <= PSH_IN){ S.hp = false; log('Áp suất đẩy về ' + fm(gk,1) + ' bar: PSH đóng lại.'); }
  if(!S.lp && g0 <= PSL_OUT){ S.lp = true; log('Rơ-le áp suất thấp PSL tác động ở ' + fm(g0,2) + ' bar: dừng máy nén. Kiểm tra van điện từ SV1, SV2, van đường lỏng, lưu lượng nước nóng F2.', 'c'); }
  if(S.lp && g0 >= PSL_IN){ S.lp = false; log('Áp suất hút về ' + fm(g0,2) + ' bar: PSL đóng lại.'); }
  const run = S.main && S.comp && !S.hp && !S.lp, pump = S.main && S.pump;
  // ---- nước: lưu lượng, nhiệt dung dòng
  const blk = 1 - 0.92*S.ice*S.ice;                               // băng làm nghẹt kênh nước dàn tấm
  const f2 = pump ? S.f2*blk : 0, f3 = pump ? S.f3 : 0, ftap = S.main ? S.ftap : 0;
  const C2 = Math.max(f2/3600*RHOW*CPW, 0.4), C3 = Math.max(f3/3600*RHOW*CPW, 0.4), Ctap = ftap/3600*RHOW*CPW;
  const Tw = S.Tt;                                                // nước vào hai thiết bị lấy từ bồn
  // ---- dàn ngưng (6): ngưng tụ + quá lạnh; nối ngược chiều / cùng chiều
  const hlk = ipS(SA.hl, S.Tk), hvk = ipS(SA.hv, S.Tk);
  const ek = effC(UAK*(1 - FSC)*(S.cc ? 1 : 0.9), C3);
  const Qcd = ek*(S.Tk - Tw);                                     // nhiệt ngưng tụ, làm mát hơi (gần đúng)
  const mcp = S.mcp || 0;
  const Two = Tw + Qcd/C3;                                        // nước ra (chưa kể phần quá lạnh)
  const tsrc = S.cc ? Tw : Two;                                   // ngược chiều: lỏng ra gặp nước lạnh nhất
  const ntusc = UAK*FSC / Math.max(mcp*1400, 1);
  const SC = run || mcp > 1e-4 ? Math.max(S.Tk - tsrc, 0)*(1 - Math.exp(-ntusc)) : 0, T3 = S.Tk - SC, h3 = ipS(SA.hl, T3);
  // ---- đường lỏng: bộ quá nhiệt (8) hoặc bypass
  const lineOpen = S.vq || S.vb, fq = S.vq ? (S.vb ? 0.35 : 1) : 0;
  // ---- máy nén
  // trạng thái hơi hút: lấy từ bước trước (R.h1), lần đầu là hơi bão hòa
  const hve = ipS(SA.hv, S.Te), hle = ipS(SA.hl, S.Te), hfge = hve - hle;
  let h1 = R.h1 !== undefined ? R.h1 : hve; const SHs = invSup('h', S.Te, Math.max(h1, hve)), xs = h1 < hve ? clamp((h1 - hle)/hfge, 0, 1) : 1;
  let mc = 0, h2 = hvk, h2s = hvk, T2 = S.Tk, Pel = 0;
  if(run){
    const rho = xs < 1 ? 1/(xs/ipS(SA.rv, S.Te) + (1 - xs)/ipS(SA.rl, S.Te)) : sup('r', S.Te, SHs);
    mc = Math.min(rho, sup('r', S.Te, 0)*1.15) * VD * clamp(0.92 - 0.04*pk/p0, 0.05, 1);
    const hin = Math.max(h1, hve), s1 = sup('s', S.Te, SHs); h2s = Math.max(sup('h', S.Tk, invSup('s', S.Tk, s1)), hin);
    h2 = hin + (h2s - hin)/ETAI - (hve - Math.min(h1, hve))*0.9; h2 = Math.max(h2, hvk + 1e3);
    T2 = S.Tk + invSup('h', S.Tk, h2); Pel = PNL + mc*(h2s - hin)/ETAC;
  }
  // ---- bộ quá nhiệt (8): lỏng T3 ↔ hơi hút sau hòa trộn (T9)
  const h9 = R.h9 !== undefined ? R.h9 : hve, T9 = h9 >= hve ? S.Te + invSup('h', S.Te, h9) : S.Te;
  let Q8 = 0;
  if(run && fq > 0){ const cv = sup('h', S.Te, 10) - hve, Cv = mc*Math.max(cv/10, 600); Q8 = fq*Cv*(1 - Math.exp(-NTU8*fq))*Math.max(T3 - T9, 0);
    Q8 += h9 < hve ? fq*Math.min(mc*(hve - h9), 0.6*Cv*Math.max(T3 - S.Te, 0)) : 0; }
  const h4 = h3 - (mc > 1e-5 ? Q8/mc : 0), T4 = tLiq(h4);
  h1 = mc > 1e-5 ? h9 + Q8/mc : h9;
  // ---- hai dàn bay hơi: van điện từ + van TXV (PI theo độ quá nhiệt bầu cảm nhiệt)
  const dp = Math.max(pk - p0, 0)*1e5, rl4 = ipS(SA.rl, T4), x4 = clamp((h4 - hle)/hfge, 0, 1);
  const txv = (y, k, open, e) => open && lineOpen ? (run ? clamp(y + 0.06*e, 0.02, 1) : 0.04) * k * Math.sqrt(rl4*dp) : 0;
  const e1 = D.SH1 - S.sh1, e2 = D.SH2 - S.sh2;
  if(run){ if(S.sv1 && lineOpen) S.y1 = clamp(S.y1 + 0.0016*e1*dt, 0.03, 1); if(S.sv2 && lineOpen) S.y2 = clamp(S.y2 + 0.0016*e2*dt, 0.03, 1); }
  let me1 = txv(S.y1, KTX1, S.sv1, e1), me2 = txv(S.y2, KTX2, S.sv2, e2);
  if(!run && S.Te >= S.Tk - 0.05){ me1 = 0; me2 = 0; }
  const fan = S.main ? S.fan/100 : 0;
  const ua1 = UA1*(0.08 + 0.92*Math.pow(fan, 0.6)), C1 = CA1*(0.04 + 0.96*fan), ee1 = effC(ua1, C1);
  const ua2 = UA2*(1 - 0.7*S.ice), ee2 = effC(ua2, C2);
  const cpv = ipS(SA.cpv, S.Te);
  // dàn (1): không khí
  const w1 = Math.min(1, S.M1/MEL1), w2 = Math.min(1, S.M2/MEL2);
  const dT1 = S.Ta - S.Te;
  let ev1 = (dT1 >= 0 ? ee1*dT1*Math.pow(w1, 0.8) : ee1*dT1) / hfge; ev1 = Math.min(ev1, S.M1/dt*0.5 + me1*(1 - x4));
  const SH1 = Math.max(dT1, 0)*(1 - Math.exp(-ua1*0.55*(1 - w1)/(Math.max(S.mv1, 1.5e-4)*cpv)));
  // dàn (2): nước nóng; ngược chiều: hơi ra gặp nước vào nóng nhất; cùng chiều: hơi ra gặp nước đã nguội
  const dT2 = Tw - S.Te;
  let ev2 = (dT2 >= 0 ? ee2*dT2*Math.pow(w2, 0.8) : ee2*dT2) / hfge; ev2 = Math.min(ev2, S.M2/dt*0.5 + me2*(1 - x4));
  const src2 = S.pc ? Tw : Tw - S.q2p/C2;
  const SH2 = Math.max(src2 - S.Te, 0)*(1 - Math.exp(-ua2*0.6*(1 - w2)/(Math.max(S.mv2, 1.5e-4)*cpv)));
  S.M1 = Math.max(0, S.M1 + (me1*(1 - x4) - ev1)*dt); S.M2 = Math.max(0, S.M2 + (me2*(1 - x4) - ev2)*dt);
  let ov1 = 0, ov2 = 0;
  if(S.M1 > MEL1){ ov1 = (S.M1 - MEL1)/2; S.M1 -= ov1*dt; }
  if(S.M2 > MEL2){ ov2 = (S.M2 - MEL2)/2; S.M2 -= ov2*dt; }
  const mv1 = Math.max(me1*x4 + ev1, 0), mv2 = Math.max(me2*x4 + ev2, 0);
  S.mv1 += (mv1 - S.mv1)*Math.min(1, dt/3); S.mv2 += (mv2 - S.mv2)*Math.min(1, dt/3);
  const h6 = sup('h', S.Te, SH1), h8 = sup('h', S.Te, SH2);
  // hòa trộn trên ống hút (T9), kể cả lỏng tràn
  const mo = mv1 + mv2 + ov1 + ov2;
  const h9n = mo > 1e-6 ? (mv1*h6 + mv2*h8 + (ov1 + ov2)*hle)/mo : (S.sv1 ? h6 : h8);
  // ---- nhiệt trao đổi phía không khí, phía nước
  const Q1 = ev1*hfge + mv1*cpv*SH1, Q2 = Math.max(ev2*hfge + mv2*cpv*SH2, -50);
  S.q2p += (Q2 - S.q2p)*Math.min(1, dt/2);
  // ---- cân bằng hơi phía thấp áp, cao áp
  const cr = (Qcd - mc*Math.max(h2 - hvk, 0)) / (hvk - hlk);
  const mliq = me1 + me2;
  S.Te = clamp(S.Te + (mv1 + mv2 + ov1 + ov2 - mc)/CEV*dt, -40, 70);
  S.Tk = clamp(S.Tk + (mc - cr - (lineOpen ? 0 : 0))/CKV*dt, -35, 75);
  if(!run && S.Te > S.Tk){ const m = (S.Te*CEV + S.Tk*CKV)/(CEV + CKV); S.Te = m; S.Tk = m; }
  // ---- bồn nước (3) và bộ làm mát (4)
  const Qsc = mc*(hlk - h3), Q6w = Qcd + Qsc;                      // nhiệt nước giải nhiệt nhận
  const Qc = Ctap > 0 ? effC(UAC, Ctap)*(S.Tt - S.Ttap) : 0;
  S.Tt = clamp(S.Tt + ((pump ? Q6w - Q2 + PPUMP : 0) - Qc + UAT*(S.Ta - S.Tt))/(VT*RHOW*CPW)*dt, 1, 60);
  // ---- đóng băng nước trong dàn tấm
  const T10 = Math.max(Tw - Q2/C2, 0), twall = (S.Te + Tw - Q2/C2)/2;   // nước không xuống dưới 0 °C: phần thiếu là ẩn nhiệt đông đặc
  if(twall < -0.5 && (T10 < 1.5 || f2 < 1)) S.ice = Math.min(1, S.ice + 0.004*(-0.5 - twall + 0.3)*dt);
  else if(S.ice > 0) S.ice = Math.max(0, S.ice - 0.002*Math.max(twall + 0.5, 0.2)*dt);
  S.mcp = mc; R.h1 = h1; R.h9 = h9 + (h9n - h9)*Math.min(1, dt/1.5); S.t += dt;
  // ---- cảm biến (có trễ)
  const lag = (k, v, tau) => { D[k] += (v - D[k])*Math.min(1, dt/tau); };
  const T6 = me1 > 1e-6 || S.M1 > 1e-3 ? S.Te + SH1 : S.Te + 0.85*(S.Ta - S.Te);
  const T8 = me2 > 1e-6 || S.M2 > 1e-3 ? S.Te + SH2 : S.Te + 0.85*(Tw - S.Te);
  const T1 = h1 >= hve ? S.Te + invSup('h', S.Te, h1) : S.Te;
  const T11 = Tw + Q6w/C3, T12 = S.Ta - Q1/C1;
  const hot = run || dp > 2e4;
  lag('T1', run ? T1 : S.Te + 0.7*(S.Ta - S.Te), 7); lag('T2', run ? T2 : S.Ta + 0.3*(S.Tk - S.Ta), run ? 15 : 120);
  lag('T3', hot ? T3 : S.Ta, 8); lag('T4', hot ? (run ? T4 : T3) : S.Ta, 8);
  lag('T5', me1 > 1e-6 ? S.Te : T6, 3); lag('T6', T6, 5); lag('T7', me2 > 1e-6 ? S.Te : T8, 3); lag('T8', T8, 5);
  lag('T9', run ? (h9 >= hve ? T9 : S.Te) : S.Te + 0.7*(S.Ta - S.Te), 5);
  lag('T10', pump ? T10 : S.Te + 0.6*(Tw - S.Te), 4); lag('T11', pump ? T11 : S.Tk, 4); lag('T12', T12, 4); lag('T13', S.Tt, 3);
  lag('F1', mliq/rl4*3600e3, 2); lag('F2', f2, 1.5); lag('F3', f3, 1.5); lag('SH1', SH1, 6); lag('SH2', SH2, 6);
  R = Object.assign(R, {p0, pk, run, pump, mc, me1, me2, mliq, h1, h2, h2s, h3, h4, h6, h8, h9, x4, SH1, SH2, SC, T2, T3, T4, T9, Pel, Q1, Q2, Q8,
    Q6w, Qc, Qcd, Q0:mc*(h9 - h4), zd: Qcd > 1 ? clamp(mc*Math.max(h2 - hvk, 0)/Qcd, 0, 0.6) : 0, w1, w2, ov:ov1 + ov2, wetc: run && h1 < hve - 500, C2, C3, Ctap, T10, T11, T12, fan, lineOpen, fq, Two});
}
function settle(sec){ const q = S.quiet; S.quiet = true; for(let i = 0, n = Math.round(sec/0.05); i < n; i++) step(0.05); S.quiet = q; }
function settleTank(){   // đưa nhiệt độ bồn về trạng thái cân bằng (bồn 30 lít có hằng số thời gian vài chục phút)
  for(let k = 0; k < 4; k++){ settle(400); const pump = S.main && S.pump, net = (pump ? R.Q6w - R.Q2 + PPUMP : 0) + UAT*(S.Ta - S.Tt);
    const g = (R.Ctap > 0 ? effC(UAC, R.Ctap) : 0) + UAT; if(g > 1) S.Tt = clamp(S.Ttap + (net - UAT*(S.Ta - S.Tt) + UAT*(S.Ta - S.Ttap))/g, 5, 55); }
  settle(900);
}
