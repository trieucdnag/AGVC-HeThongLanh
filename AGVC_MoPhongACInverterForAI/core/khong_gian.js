/* ================================================================== *
 *  🏠 KHÔNG GIAN ĐIỀU HÒA – luồng gió, nhiệt độ trong phòng (mặt cắt đứng)
 *  Lấy từ app AGVC_MoPhongTinhNhietLuong (tinh_nhiet_luong.html): Navier–Stokes không nén 2D, lưới so le,
 *  stable fluids, áp suất giải bằng gradient liên hợp, lực nổi Boussinesq; dàn lạnh treo tường.
 *  Bản cho app MophongACInverterforAI (lấy từ app MophongACNonInverterforAI). Máy và phòng do mô phỏng chính điều khiển:
 *   - lưu lượng, nhiệt độ gió cấp, đảo gió lấy từ máy: tốc độ quạt dàn lạnh DC (Auto theo chênh lệch nhiệt độ, L–M–H,
 *     Turbo, thermo-OFF), sự cố quạt yếu, lưới lọc – dàn lạnh – lồng sóc bẩn (S.qr = tốc độ × hệ số gió C.kg);
 *     máy nén biến tần chạy theo tần số bo mạch chọn, nghỉ khi thermo-OFF, bảo vệ;
 *   - nguồn nhiệt đặt đúng chỗ theo tải của mô hình phòng: tường bao, mái – trần, người, thiết bị, nắng;
 *   - nhiệt độ trung bình phòng bám theo nhiệt độ phòng của mô phỏng chính (mô hình 2D chỉ cho phân bố trong phòng).
 * ================================================================== */
function taoKhongGian(root){
  const el = root.querySelector(".kg");
  el.innerHTML = `
  <div class="kg-tb">
    <span class="nhom">Nền <button data-kg="bg:temp" class="on">Nhiệt độ</button><button data-kg="bg:speed">Vận tốc</button><button data-kg="bg:none">Không màu</button></span>
    <label><input type="checkbox" class="kg-p" checked> Hạt gió</label>
    <label><input type="checkbox" class="kg-h" checked> Luồng nhiệt</label>
    <label><input type="checkbox" class="kg-l" checked> Nhãn</label>
    <label><input type="checkbox" class="kg-z" checked> Vùng làm việc</label>
    <span class="kg-goi">Bấm vào phòng để thả khói thử · rê chuột đọc nhiệt độ, vận tốc</span>
  </div>
  <div class="kg-fig"><canvas></canvas><div class="kg-tip"></div></div>
  <div class="kg-chu"><span class="kg-bar"></span><span class="kg-mm"></span></div>
  <div class="kg-so"></div>`;
  const cv = el.querySelector("canvas"), ctx = cv.getContext("2d"), fig = el.querySelector(".kg-fig"), tip = el.querySelector(".kg-tip");
  const h = 0.05, DT = 1 / 60, D2R = Math.PI / 180, SMOKE = 300, PL = 9, MAXIT = 40, DTR = 11, V_MIENG = 4.0;
  const O = {bg:"temp", parts:true, heat:true, lab:true, oz:true};
  const TMIN = 12, TMAX = 36, VMAX = 3;
  const hx = s => [1, 3, 5].map(i => parseInt(s.slice(i, i + 2), 16));
  function lut(stops){ const o = new Uint8ClampedArray(256 * 3); for (let k = 0; k < 256; k++){ const t = k / 255 * (stops.length - 1), i = Math.min(stops.length - 2, t | 0), f = t - i; const a = stops[i], b = stops[i + 1]; for (let m = 0; m < 3; m++) o[k * 3 + m] = a[m] + (b[m] - a[m]) * f; } return o; }
  const TSTOP = ["#1b2a78", "#2153b8", "#2a86c6", "#2fa39a", "#7fa83f", "#d59a2a", "#d3602d", "#a91f40"].map(hx);
  const VSTOP = ["#0d1b3e", "#24398a", "#4b4fc9", "#9a4cc4", "#d81b67", "#f06a7f"].map(hx);
  const LT = lut(TSTOP), LV = lut(VSTOP);
  const tIdx = t => Math.max(0, Math.min(255, Math.round((t - TMIN) / (TMAX - TMIN) * 255)));
  const vIdx = v => Math.max(0, Math.min(255, Math.round(v / VMAX * 255)));
  const rgb = (L, k) => `rgb(${L[k * 3]},${L[k * 3 + 1]},${L[k * 3 + 2]})`;
  const fm = (x, d = 1) => (isFinite(x) ? x.toFixed(d) : "–").replace(".", ",").replace("-", "−");
  el.querySelector(".kg-bar").style.background = `linear-gradient(90deg,${TSTOP.map(c => `rgb(${c})`).join(",")})`;

  /* ---------- hình học: phòng của mô hình phòng (diện tích sàn, cao 3 m), dàn lạnh treo tường ở tường trái ---------- */
  const D0 = root._D, A = D0.phong.dien_tich || 16;
  const Lx = Math.round(Math.max(3, Math.min(8, Math.sqrt(A * 1.25))) * 10) / 10, Ly = 3.0;
  const NX = Math.round(Lx / h) + 2, NY = Math.round(Ly / h) + 2, n = NX * NY, NU = NX + 1;
  const F32 = k => new Float32Array(k);
  const G = {u:F32(NU * NY), v:F32(NX * (NY + 1)), u0:F32(NU * NY), v0:F32(NX * (NY + 1)), T:F32(n), T0:F32(n), ty:new Uint8Array(n),
             nf:new Int32Array(n), hC:F32(n), hA:F32(n), hT:F32(n)};
  function cells(x1, y1, x2, y2, f){
    const i1 = 1 + Math.floor(x1 / h + 1e-6), i2 = Math.ceil(x2 / h - 1e-6), k1 = Math.floor(y1 / h + 1e-6), k2 = Math.ceil(y2 / h - 1e-6) - 1;
    for (let i = Math.max(1, i1); i <= Math.min(NX - 2, i2); i++) for (let k = Math.max(0, k1); k <= Math.min(NY - 3, k2); k++){ const j = NY - 2 - k; f(i + j * NX, i, j); }
  }
  for (let j = 0; j < NY; j++) for (let i = 0; i < NX; i++) if (!i || !j || i === NX - 1 || j === NY - 1) G.ty[i + j * NX] = 1;
  const tp = Ly - 0.25;
  const U = {sol:[[0, tp - 0.30, 0.24, tp], [0, tp - 0.40, 0.06, tp - 0.30]], body:[[0, tp - 0.33, 0.24, tp]],
             sup:[0.06, tp - 0.40, 0.24, tp - 0.30], ret:[0.03, tp, 0.21, tp + 0.10], lab:[0.34, tp - 0.14], conn:[0.1, tp]};
  U.sol.forEach(q => cells(...q, c => G.ty[c] = 1));
  // người ngồi làm việc và bàn máy tính (vật cản + nguồn nhiệt)
  const xp = Lx * 0.66, xd = Lx * 0.3, dw = Math.min(0.6, 0.12 * Lx), PR = [xp - 0.14, 0, xp + 0.14, 1.72], DR = [xd - dw, 0.70, xd + dw, 0.75];
  cells(...PR, c => G.ty[c] = 1); cells(...DR, c => G.ty[c] = 1);
  // miệng thổi, miệng hồi
  G.sc = []; G.rc = [];
  cells(...U.sup, c => { G.ty[c] = 2; G.sc.push({i:c}); });
  cells(...U.ret, c => { G.ty[c] = 3; G.rc.push({i:c}); });
  const fl = [];
  for (let j = 1; j < NY - 1; j++) for (let i = 1; i < NX - 1; i++){ const c = i + j * NX; if (!G.ty[c]) fl.push(c); }
  G.fl = Int32Array.from(fl); const m = fl.length;
  G.fi = new Int16Array(m); G.fj = new Int16Array(m); fl.forEach((c, k) => { G.fi[k] = c % NX; G.fj[k] = (c / NX) | 0; });
  G.ci = new Int32Array(n).fill(-1); fl.forEach((c, k) => G.ci[c] = k);
  G.nb = new Int32Array(4 * m); G.cnt = new Uint8Array(m);
  fl.forEach((c, k) => { let ct = 0; [c + 1, c - 1, c + NX, c - NX].forEach((b, t) => { const kb = G.ty[b] ? -1 : G.ci[b]; G.nb[4 * k + t] = kb; if (kb >= 0) ct++; }); G.cnt[k] = ct; });
  const F64 = () => new Float64Array(m);
  G.x = F64(); G.b = F64(); G.r = F64(); G.z = F64(); G.d = F64(); G.Ad = F64();
  const fU = [], fV = [];
  for (let j = 1; j < NY - 1; j++) for (let i = 1; i < NX; i++){ const a = i - 1 + j * NX, b = a + 1; if (!G.ty[a] && !G.ty[b]) fU.push(i + j * NU, i, j, G.ci[a], G.ci[b]); }
  for (let j = 1; j < NY; j++) for (let i = 1; i < NX - 1; i++){ const a = i + (j - 1) * NX, b = i + j * NX; if (!G.ty[a] && !G.ty[b]) fV.push(i + j * NX, i, j, G.ci[a], G.ci[b]); }
  G.fU = Int32Array.from(fU); G.fV = Int32Array.from(fV);
  for (const e of [...G.sc, ...G.rc]){
    const c = e.i, i = c % NX, j = (c / NX) | 0; e.faces = [];
    for (const [nbc, f, cp, sg] of [[c + 1, i + 1 + j * NU, 0, 1], [c - 1, i + j * NU, 0, -1], [c + NX, i + (j + 1) * NX, 1, 1], [c - NX, i + j * NX, 1, -1]])
      e.faces.push([f, cp, sg, G.ty[nbc] === 0 ? 1 : 0]);
  }
  const flux = (e, uu, vv) => { let s = 0; for (const [f, cp, sg, fn] of e.faces) if (fn) s += sg * (cp ? vv : uu); return s; };
  { const nf = G.nf; nf.fill(-1); const q = new Int32Array(n); let qh = 0, qt = 0; for (const c of fl){ nf[c] = c; q[qt++] = c; }
    while (qh < qt){ const c = q[qh++]; for (const b of [c + 1, c - 1, c + NX, c - NX]) if (b >= 0 && b < n && nf[b] < 0){ nf[b] = nf[c]; q[qt++] = b; } } }
  G.fillL = []; for (let c = 0; c < n; c++) if ((G.ty[c] === 1 || G.ty[c] === 3) && G.nf[c] >= 0) G.fillL.push(c);
  G.retS = 0; for (const c of G.rc) G.retS += flux(c, 0, 1 / h);            // miệng hồi hút lên (d = [0, -1])
  // lưu lượng gió qua miệng thổi ở vận tốc 1 m/s, góc mặc định (để quy đổi công suất nhiệt ra nguồn nhiệt trên lưới)
  const bSup = A_ => -A_ * D2R;
  G.s1 = 0; for (const e of G.sc) G.s1 += flux(e, Math.cos(bSup(25)) / h, -Math.sin(bSup(25)) / h);
  // vùng làm việc 0,1 – 1,8 m, cách tường 0,5 m
  G.oz = {all:[], r11:[], r01:[], x1:0.5, x2:Lx - 0.5};
  for (const c of fl){ const i = c % NX, j = (c / NX) | 0, x = (i - 0.5) * h, y = (NY - 1.5 - j) * h; if (x < G.oz.x1 || x > G.oz.x2) continue;
    if (y >= 0.1 && y <= 1.8) G.oz.all.push(c); if (Math.abs(y - 1.1) < h / 2 + 1e-6) G.oz.r11.push(c); if (Math.abs(y - 0.1) < h / 2 + 1e-6) G.oz.r01.push(c); }
  G.img = new ImageData(NX - 2, NY - 2); G.off = document.createElement("canvas"); G.off.width = NX - 2; G.off.height = NY - 2;
  // vùng đặt nguồn nhiệt
  const fluid = (x1, y1, x2, y2) => { const o = []; cells(x1, y1, x2, y2, c => { if (!G.ty[c]) o.push(c); }); return o; };
  const VUNG = {tuong:fluid(Lx - 0.15, 0, Lx, Ly), tran:fluid(0.3, Ly - 0.15, Lx - 0.15, Ly), nguoi:fluid(PR[0] - 0.15, 0.9, PR[2] + 0.15, PR[3] + 0.45),   // nhiệt người bốc lên theo luồng đối lưu quanh thân, đầu
               
                ban:fluid(xd - 0.3, 0.76, xd + 0.3, 1.1), nang:fluid(Lx - 2.0, 0, Lx - 0.3, 0.1), tat:Array.from(fl)};

  /* ---------- trạng thái máy, tải nhiệt lấy từ mô phỏng chính ---------- */
  let simT = 0, P = null, Tref = 25, hm = null, tSo = 1, khoi = false;
  function mayHienTai(){
    const S = root._S, D = root._D, C = D.cfg, P_ = D.phong;
    const qr = S.qr ?? 0;                          // lưu lượng gió thực (tốc độ quạt × hệ số gió theo độ bẩn) – tính trong buoc()
    const tn = S.tn ?? tNgoai(D, S.t), qN = qNang(D, S.t);
    const qQuat = S.qQuat ?? 0;
    const tuong = P_.UA * (tn - S.Ta), m_ = P_.UA_m * (S.Tm - S.Ta);
    return {S, D, qr, Ts:S.Ts, Ta:S.Ta, tn, on:S.U.on, swing:S.U.swing, chay:S.chay, qin:S.qin, f:S.f || 0, ql:S.ql || 0, qn:S.qn || 0,
            gio:(C.m_gio || 0) / 1.2 * (S.ql || 0) / 100 * 3600, P:S.Pdien || 0,
            q:{tuong:0.65 * tuong, tran:0.35 * tuong, nguoi:0.075 * (P_.so_nguoi ?? 2), tb:Math.max(0, P_.q_trong - 0.075 * (P_.so_nguoi ?? 2)),
               nang:qN, khoi:m_, quat:qQuat},
            Qs:S.d.Qs || 0, capW:C.kw * 1000};
  }
  function datNguon(M){
    // quy đổi W → K/s trên lưới: lưu lượng miệng thổi (quạt Cao) × ΔT 11 K ứng với năng suất lạnh hiện 0,75·Q định mức
    const SN = G.s1 * V_MIENG * DTR / (0.75 * M.capW);
    G.hC.fill(0); G.hA.fill(0);
    const add = (L, Q) => { if (!L.length || !Q) return; const per = Q * 1000 * SN / L.length; for (const c of L) G.hC[c] += per; };
    // tường bao, mái – trần: không khí sát mặt kết cấu hồi phục về nhiệt độ bề mặt trong (không tạo điểm nóng vô hạn);
    // hệ số chọn sao cho khi không khí ở nhiệt độ phòng, nhiệt truyền vào đúng bằng tải của mô hình phòng
    const be = (L, Q, te) => { if (!L.length || Math.abs(Q) < 1e-4 || Math.abs(te - M.Ta) < 0.05) return;
      const a = Math.min(0.4 / DT, Q * 1000 * SN / L.length / (te - M.Ta)); if (!(a > 0)) return;
      for (const c of L){ G.hA[c] = a; G.hT[c] = te; } };
    const dT = M.tn - M.Ta;
    be(VUNG.tuong, M.q.tuong, M.Ta + (Math.abs(dT) > 0.5 ? 0.3 * dT : Math.sign(M.q.tuong) * 0.5));
    be(VUNG.tran, M.q.tran, M.Ta + (Math.abs(dT) > 0.5 ? 0.45 * dT : Math.sign(M.q.tran) * 0.5)); add(VUNG.nguoi, M.q.nguoi); add(VUNG.ban, M.q.tb);
    add(VUNG.nang, M.q.nang); add(VUNG.tat, M.q.khoi + M.q.quat);
  }
  function gocCanh(M){ return M.swing ? 5 + 55 * (0.5 - 0.5 * Math.cos(2 * Math.PI * simT / 8)) : 25; }
  function force(M){
    const {u, v} = G, V = V_MIENG * M.qr, b = bSup(gocCanh(M)), uu = Math.cos(b) * V / h, vv = -Math.sin(b) * V / h;
    G.A = gocCanh(M); let sS = 0;
    for (const c of G.sc) for (const [f, cp, sg, fn] of c.faces){ if (cp) v[f] = vv; else u[f] = uu; if (fn) sS += sg * (cp ? vv : uu); }
    const sc = G.retS < -1e-9 && sS > 0 ? Math.min(40, -0.35 * sS / G.retS) : 0;   // 35 % gió hồi qua miệng hồi
    for (const c of G.rc) for (const [f, cp] of c.faces){ if (cp) v[f] = sc / h; else u[f] = 0; }
    G.q = 0.65 * sS / m;                          // 65 % gió hồi phân bố đều (xấp xỉ 3D)
  }
  const sC = (f, x, y) => { x -= 0.5; y -= 0.5; if (x < 0) x = 0; else if (x > NX - 1.001) x = NX - 1.001; if (y < 0) y = 0; else if (y > NY - 1.001) y = NY - 1.001;
    const i = x | 0, j = y | 0, fx = x - i, fy = y - j, c = i + j * NX; return (f[c] * (1 - fx) + f[c + 1] * fx) * (1 - fy) + (f[c + NX] * (1 - fx) + f[c + NX + 1] * fx) * fy; };
  const sU = (f, x, y) => { y -= 0.5; if (x < 0) x = 0; else if (x > NU - 1.001) x = NU - 1.001; if (y < 0) y = 0; else if (y > NY - 1.001) y = NY - 1.001;
    const i = x | 0, j = y | 0, fx = x - i, fy = y - j, c = i + j * NU; return (f[c] * (1 - fx) + f[c + 1] * fx) * (1 - fy) + (f[c + NU] * (1 - fx) + f[c + NU + 1] * fx) * fy; };
  const sV = (f, x, y) => { x -= 0.5; if (x < 0) x = 0; else if (x > NX - 1.001) x = NX - 1.001; if (y < 0) y = 0; else if (y > NY - 0.001) y = NY - 0.001;
    const i = x | 0, j = y | 0, fx = x - i, fy = y - j, c = i + j * NX; return (f[c] * (1 - fx) + f[c + 1] * fx) * (1 - fy) + (f[c + NX] * (1 - fx) + f[c + NX + 1] * fx) * fy; };
  const cvel = c => { const i = c % NX, j = (c / NX) | 0, a = c + j; return [0.5 * (G.u[a] + G.u[a + 1]), 0.5 * (G.v[c] + G.v[c + NX])]; };
  const spd = c => { const [a, b] = cvel(c); return Math.hypot(a, b) * h; };
  function project(){
    const {u, v, fl, fi, fj, nb, cnt, x, b, r, z, d, Ad} = G, q = G.q || 0;
    let sm = 0; for (let k = 0; k < m; k++){ const j = fj[k], c = fl[k], a = c + j, dv = u[a + 1] - u[a] + v[c + NX] - v[c]; b[k] = -(dv - q); sm += b[k]; }
    sm /= m; for (let k = 0; k < m; k++) b[k] -= sm;
    const Ax = (s, o) => { for (let k = 0; k < m; k++){ const e = 4 * k; let t = cnt[k] * s[k], w; if ((w = nb[e]) >= 0) t -= s[w]; if ((w = nb[e + 1]) >= 0) t -= s[w]; if ((w = nb[e + 2]) >= 0) t -= s[w]; if ((w = nb[e + 3]) >= 0) t -= s[w]; o[k] = t; } };
    Ax(x, Ad); let rz = 0, bb = 0; for (let k = 0; k < m; k++){ r[k] = b[k] - Ad[k]; z[k] = cnt[k] ? r[k] / cnt[k] : 0; d[k] = z[k]; rz += r[k] * z[k]; bb += b[k] * b[k]; }
    const tol = 1e-6 * bb + 1e-9;
    for (let it = 0; it < MAXIT; it++){ let rr = 0; for (let k = 0; k < m; k++) rr += r[k] * r[k]; if (rr < tol) break; Ax(d, Ad); let dAd = 0; for (let k = 0; k < m; k++) dAd += d[k] * Ad[k]; if (dAd <= 1e-30) break;
      const al = rz / dAd; let rz2 = 0; for (let k = 0; k < m; k++){ x[k] += al * d[k]; r[k] -= al * Ad[k]; z[k] = cnt[k] ? r[k] / cnt[k] : 0; rz2 += r[k] * z[k]; } const be = rz2 / rz; rz = rz2; for (let k = 0; k < m; k++) d[k] = z[k] + be * d[k]; }
    for (let k = 0; k < G.fU.length; k += 5) u[G.fU[k]] -= x[G.fU[k + 4]] - x[G.fU[k + 3]];
    for (let k = 0; k < G.fV.length; k += 5) v[G.fV[k]] -= x[G.fV[k + 4]] - x[G.fV[k + 3]];
    let pm = 0; for (let k = 0; k < m; k++) pm += x[k]; pm /= m; for (let k = 0; k < m; k++) x[k] -= pm;
  }
  function step(M){
    const {u, v, u0, v0, T, T0, fi, fj, nf} = G, dm = 1 - DT * 0.3;
    force(M);
    const gb = 9.81 / 300 / h; for (let k = 0; k < G.fV.length; k += 5){ const f = G.fV[k]; v[f] += DT * gb * (Tref - 0.5 * (T[f - NX] + T[f])); }
    u0.set(u); v0.set(v);
    for (let k = 0; k < G.fU.length; k += 5){ const f = G.fU[k], x = G.fU[k + 1], y = G.fU[k + 2] + 0.5; u[f] = sU(u0, x - DT * u0[f], y - DT * sV(v0, x, y)) * dm; }
    for (let k = 0; k < G.fV.length; k += 5){ const f = G.fV[k], x = G.fV[k + 1] + 0.5, y = G.fV[k + 2]; v[f] = sV(v0, x - DT * sU(u0, x, y), y - DT * v0[f]) * dm; }
    project();
    T0.set(T);
    for (let k = 0; k < m; k++){ const c = fl[k], j = fj[k], a = c + j; T[c] = sC(T0, fi[k] + 0.5 - DT * 0.5 * (u[a] + u[a + 1]), j + 0.5 - DT * 0.5 * (v[c] + v[c + NX])); }
    T0.set(T); const kd = DT * 0.0075 / (h * h), nb = G.nb;
    for (let k = 0; k < m; k++){ const e = 4 * k; let sd = 0, w; if ((w = nb[e]) >= 0) sd += T0[fl[w]]; if ((w = nb[e + 1]) >= 0) sd += T0[fl[w]]; if ((w = nb[e + 2]) >= 0) sd += T0[fl[w]]; if ((w = nb[e + 3]) >= 0) sd += T0[fl[w]]; T[fl[k]] += kd * (sd - G.cnt[k] * T0[fl[k]]); }
    const hC = G.hC, hA = G.hA, hT = G.hT; let tb = 0;
    for (let k = 0; k < m; k++){ const c = fl[k]; let t = T[c] + DT * (hC[c] + hA[c] * (hT[c] - T[c])); t = t < -5 ? -5 : t > 80 ? 80 : t; T[c] = t; tb += t; }
    // nhiệt độ trung bình phòng bám theo nhiệt độ phòng của mô phỏng chính
    tb /= m; const dl = 0.15 * (M.Ta - tb); for (let k = 0; k < m; k++) T[fl[k]] += dl;
    const ts = M.qr > 0 ? M.Ts : M.Ta; for (const c of G.sc) T[c.i] = ts;
    for (const c of G.fillL) T[c] = T[nf[c]];
    Tref = M.Ta; simT += DT;
  }

  /* ---------- hạt gió, khói thử ---------- */
  const NP = Math.round(Math.max(900, Math.min(1800, 1400 * m / 8000)));
  function spawn(k, any){ let c; if (!any && G.sc.length && Math.random() < 0.45) c = G.sc[(Math.random() * G.sc.length) | 0].i; else c = G.fl[(Math.random() * m) | 0];
    const i = c % NX, j = (c / NX) | 0, b = k * PL; for (let q = 0; q < PL; q++){ P.x[b + q] = i + Math.random(); P.y[b + q] = j + Math.random(); } P.age[k] = 0; P.life[k] = 3 + Math.random() * 5; }
  function initP(){ const N = NP + SMOKE; P = {n:N, x:new Float32Array(N * PL), y:new Float32Array(N * PL), age:new Float32Array(N), life:new Float32Array(N), sm:new Uint8Array(N)};
    for (let k = 0; k < N; k++){ if (k < NP) spawn(k, Math.random() < 0.7); else { P.sm[k] = 1; P.life[k] = 0; } } }
  function stepP(dt){
    const {u, v, ty} = G;
    for (let k = 0; k < P.n; k++){
      if (P.sm[k] && P.age[k] >= P.life[k]) continue; const b = k * PL;
      for (let q = PL - 1; q > 0; q--){ P.x[b + q] = P.x[b + q - 1]; P.y[b + q] = P.y[b + q - 1]; }
      let gx = P.x[b], gy = P.y[b], sp = 0;
      for (let s = 0; s < 2; s++){ const uu = sU(u, gx, gy), vv = sV(v, gx, gy); gx += uu * dt / 2; gy += vv * dt / 2; sp = Math.hypot(uu, vv); }
      P.age[k] += dt; if (sp * h < 0.04 && !P.sm[k]) P.age[k] += dt * 2;
      const ci = gx | 0, cj = gy | 0, t = (ci >= 1 && cj >= 1 && ci <= NX - 2 && cj <= NY - 2) ? ty[ci + cj * NX] : 1;
      if (t === 1 || t === 3 || P.age[k] > P.life[k]){ if (P.sm[k]) P.age[k] = P.life[k]; else spawn(k, false); continue; }
      P.x[b] = gx; P.y[b] = gy;
    }
  }
  function smoke(gx, gy){ let made = 0; for (let k = NP; k < P.n && made < 60; k++){ if (P.age[k] < P.life[k]) continue;
    const a = Math.random() * 6.283, r = Math.random() * 3, b = k * PL; for (let q = 0; q < PL; q++){ P.x[b + q] = gx + Math.cos(a) * r; P.y[b + q] = gy + Math.sin(a) * r; }
    P.age[k] = 0; P.life[k] = 10 + Math.random() * 5; made++; } }

  /* ---------- vẽ ---------- */
  let VW = {s:40, ox:0, oy:0, dpr:1}, PAL = {}, wCu = 0;
  const E = {x0:-0.3, x1:Lx + 1.6, y0:-0.25, y1:Ly + 0.72};
  function layout(){
    const cw = fig.clientWidth; if (!cw) return false;
    const pad = 8, ww = E.x1 - E.x0, hh = E.y1 - E.y0, s = (cw - 2 * pad) / ww, H = Math.round(hh * s + 2 * pad);
    fig.style.height = H + "px"; const dpr = Math.min(2, devicePixelRatio || 1);
    cv.width = cw * dpr; cv.height = H * dpr; VW = {s:s * dpr, ox:(pad + (-E.x0) * s) * dpr, oy:(pad + E.y1 * s) * dpr, dpr}; wCu = cw;
    const sang = root.classList.contains("sang");
    PAL = sang ? {out:"#ffffff", hatch:"#e9ecef", wall:"#adb5bd", ink:"#212529", acc:"#e8590c", panel:"#f1f3f5"}
               : {out:"#0e1620", hatch:"#1b2733", wall:"#3a4c5e", ink:"#dbe5ee", acc:"#ffa94d", panel:"#15212d"};
    PAL.sang = sang; return true;
  }
  const X = x => VW.ox + x * VW.s, Y = y => VW.oy - y * VW.s, GX = g => X((g - 1) * h), GY = g => Y((NY - 1 - g) * h);
  function rr(x1, y1, x2, y2, r){ const a = X(x1), b = Y(y2), w = X(x2) - a, hh = Y(y1) - b; ctx.beginPath(); ctx.roundRect ? ctx.roundRect(a, b, w, hh, r * VW.s) : ctx.rect(a, b, w, hh); }
  function arrow(x, y, dx, dy, len, col, lw){ const x2 = x + dx * len, y2 = y + dy * len; ctx.strokeStyle = col; ctx.fillStyle = col; ctx.lineWidth = lw * VW.dpr;
    ctx.beginPath(); ctx.moveTo(X(x), Y(y)); ctx.lineTo(X(x2), Y(y2)); ctx.stroke(); const a = Math.atan2(-dy, dx), L = Math.max(6 * VW.dpr, len * VW.s * 0.32);
    ctx.beginPath(); ctx.moveTo(X(x2), Y(y2)); ctx.lineTo(X(x2) - L * Math.cos(a - 0.45), Y(y2) - L * Math.sin(a - 0.45)); ctx.lineTo(X(x2) - L * Math.cos(a + 0.45), Y(y2) - L * Math.sin(a + 0.45)); ctx.fill(); }
  function label(x, y, txt, al = "left", bg = "rgba(11,31,75,.88)"){
    const d = VW.dpr * Math.max(0.72, Math.min(1, cv.width / VW.dpr / 820)); ctx.font = `600 ${12 * d}px "Segoe UI",Roboto,Arial,sans-serif`;
    const w = ctx.measureText(txt).width + 12 * d, hh = 20 * d; let px = X(x), py = Y(y) - hh / 2;
    if (al === "center") px -= w / 2; else if (al === "right") px -= w; px = Math.max(2 * d, Math.min(cv.width - w - 2 * d, px));
    ctx.fillStyle = bg; ctx.beginPath(); ctx.roundRect ? ctx.roundRect(px, py, w, hh, 6 * d) : ctx.rect(px, py, w, hh); ctx.fill();
    ctx.fillStyle = "#fff"; ctx.textBaseline = "middle"; ctx.fillText(txt, px + 6 * d, py + hh / 2 + 0.5 * d);
  }
  function hatch(x1, y1, x2, y2, fill){ ctx.save(); ctx.fillStyle = fill; ctx.fillRect(X(x1), Y(y2), X(x2) - X(x1), Y(y1) - Y(y2)); ctx.beginPath(); ctx.rect(X(x1), Y(y2), X(x2) - X(x1), Y(y1) - Y(y2)); ctx.clip();
    ctx.strokeStyle = PAL.wall; ctx.lineWidth = VW.dpr; const st = 9 * VW.dpr; ctx.beginPath(); for (let a = X(x1) - (Y(y1) - Y(y2)); a < X(x2); a += st){ ctx.moveTo(a, Y(y1)); ctx.lineTo(a + (Y(y1) - Y(y2)), Y(y2)); } ctx.stroke(); ctx.restore(); }
  const kw = Q => fm(Q, 2) + " kW";

  function render(M){
    const d = VW.dpr, s = VW.s, {ty, T, u, v, nf} = G;
    ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.fillStyle = PAL.out; ctx.fillRect(0, 0, cv.width, cv.height);
    hatch(-0.2, -0.2, Lx + 0.2, 0, PAL.hatch); hatch(-0.2, 0, 0, Ly + 0.62, PAL.hatch); hatch(Lx, 0, Lx + 0.2, Ly + 0.62, PAL.hatch);
    hatch(-0.2, Ly + 0.55, Lx + 0.2, Ly + 0.62, PAL.hatch); ctx.fillStyle = PAL.out; ctx.fillRect(X(0), Y(Ly + 0.55), Lx * s, 0.55 * s);
    ctx.strokeStyle = PAL.ink; ctx.lineWidth = 1.5 * d; ctx.beginPath(); ctx.moveTo(X(Lx + 0.2), Y(0)); ctx.lineTo(X(Lx + 1.6), Y(0)); ctx.stroke();
    const room = [X(0), Y(Ly), Lx * s, Ly * s];
    if (O.bg === "none"){ ctx.fillStyle = PAL.panel; ctx.fillRect(...room); }
    else { const Dd = G.img.data, L = O.bg === "temp" ? LT : LV; let p = 0;
      for (let j = 1; j < NY - 1; j++) for (let i = 1; i < NX - 1; i++){ const c = i + j * NX, src = ty[c] === 1 ? nf[c] : c, k = O.bg === "temp" ? tIdx(T[src]) : vIdx(spd(src));
        Dd[p] = L[k * 3]; Dd[p + 1] = L[k * 3 + 1]; Dd[p + 2] = L[k * 3 + 2]; Dd[p + 3] = 255; p += 4; }
      G.off.getContext("2d").putImageData(G.img, 0, 0); ctx.imageSmoothingEnabled = true; ctx.drawImage(G.off, ...room); }
    if (O.oz){ ctx.setLineDash([6 * d, 5 * d]); ctx.strokeStyle = "rgba(255,255,255,.85)"; ctx.lineWidth = 1.3 * d; ctx.strokeRect(X(G.oz.x1), Y(1.8), (G.oz.x2 - G.oz.x1) * s, 1.7 * s); ctx.setLineDash([]);
      if (O.lab && cv.width / d > 560){ ctx.fillStyle = "rgba(255,255,255,.9)"; ctx.font = `500 ${11 * d}px "Segoe UI",Roboto,Arial,sans-serif`; ctx.textBaseline = "bottom"; ctx.textAlign = "right";
        ctx.fillText("Vùng làm việc 0,1 – 1,8 m", X(G.oz.x2) - 4 * d, Y(0.1) - 3 * d); ctx.textAlign = "left"; } }
    // hạt gió, khói
    const coKhoi = P.sm.some((q, k) => q && P.age[k] < P.life[k]);
    if (O.parts || coKhoi){ ctx.lineCap = "round";
      for (let k = 0; k < P.n; k++){ const sm = P.sm[k]; if (sm ? P.age[k] >= P.life[k] : !O.parts) continue; const b = k * PL, gx = P.x[b], gy = P.y[b];
        const sp = Math.hypot(sU(u, gx, gy), sV(v, gx, gy)) * h, fade = Math.min(1, P.age[k] / 0.5, (P.life[k] - P.age[k]) / 0.7);
        const a = Math.max(0.12, Math.min(0.95, 0.18 + sp / 2.2)) * fade;
        if (sm){ ctx.strokeStyle = PAL.acc; ctx.globalAlpha = Math.min(1, fade * 0.95); ctx.lineWidth = 2 * d; }
        else if (O.bg === "none"){ ctx.strokeStyle = rgb(LT, tIdx(sC(T, gx, gy))); ctx.globalAlpha = Math.min(1, a + 0.25); ctx.lineWidth = 1.5 * d; }
        else { ctx.strokeStyle = "#fff"; ctx.globalAlpha = a; ctx.lineWidth = 1.3 * d; }
        ctx.beginPath(); ctx.moveTo(GX(gx), GY(gy)); for (let q = 1; q < PL; q++) ctx.lineTo(GX(P.x[b + q]), GY(P.y[b + q])); ctx.stroke(); }
      ctx.globalAlpha = 1; }
    veThietBi(M);
    if (O.heat) veNhiet(M);
  }
  function veThietBi(M){
    const d = VW.dpr, s = VW.s, ink = "#0b1f4b";
    // người, bàn máy tính
    ctx.fillStyle = "rgba(11,31,75,.9)"; ctx.strokeStyle = "rgba(255,255,255,.7)"; ctx.lineWidth = d;
    ctx.fillRect(X(xd - dw), Y(0.76), 2 * dw * s, 0.06 * s); ctx.fillRect(X(xd - dw + 0.05), Y(0.72), 0.04 * s, 0.72 * s); ctx.fillRect(X(xd + dw - 0.09), Y(0.72), 0.04 * s, 0.72 * s);
    ctx.beginPath(); ctx.arc(X(xp), Y(1.6), 0.11 * s, 0, 7); ctx.fill(); ctx.stroke(); rr(xp - 0.15, 0.85, xp + 0.15, 1.47, 0.06); ctx.fill(); ctx.stroke();
    ctx.fillRect(X(xp - 0.12), Y(0.88), 0.1 * s, 0.88 * s); ctx.fillRect(X(xp + 0.02), Y(0.88), 0.1 * s, 0.88 * s);
    ctx.fillStyle = "#1d2a44"; ctx.fillRect(X(xd - 0.16), Y(1.08), 0.32 * s, 0.26 * s); ctx.fillStyle = "#7fd3ff"; ctx.fillRect(X(xd - 0.13), Y(1.05), 0.26 * s, 0.19 * s);
    ctx.fillStyle = "#1d2a44"; ctx.fillRect(X(xd - 0.03), Y(0.82), 0.06 * s, 0.06 * s);
    // dàn nóng ngoài trời + ống đồng đi trên trần giả
    const ox = Lx + 0.35, top = 0.85, [cx, cy] = U.conn, yy = Ly + 0.3;
    ctx.lineCap = "round";
    for (const [lw, col, dx] of [[4.5, "#b4703a", 0], [2.5, "#e0a26a", 0.045]]){ ctx.strokeStyle = col; ctx.lineWidth = lw * d; ctx.beginPath();
      [[cx, cy], [cx, yy], [ox + 0.35, yy], [ox + 0.35, top]].forEach(([x, y], q) => { const xx = X(x + dx), yv = Y(y + (q > 0 && q < 3 ? dx : 0)); q ? ctx.lineTo(xx, yv) : ctx.moveTo(xx, yv); }); ctx.stroke(); }
    rr(ox, 0.05, ox + 0.95, top, 0.05); ctx.fillStyle = "#f4f6fa"; ctx.fill(); ctx.strokeStyle = ink; ctx.lineWidth = 1.5 * d; ctx.stroke();
    const fy = (0.05 + top) / 2; ctx.beginPath(); ctx.arc(X(ox + 0.42), Y(fy), 0.27 * s, 0, 7); ctx.strokeStyle = "#53627f"; ctx.stroke();
    root._kgQn = (root._kgQn || 0) + 0.15 * M.qn / 100;
    for (let a = 0; a < 3; a++){ const an = a * 2.09 + root._kgQn; ctx.beginPath(); ctx.moveTo(X(ox + 0.42), Y(fy)); ctx.lineTo(X(ox + 0.42) + 0.24 * s * Math.cos(an), Y(fy) + 0.24 * s * Math.sin(an)); ctx.stroke(); }
    if (M.qn > 0){ for (const yv of [0.3, 0.55]) arrow(ox + 0.98, yv, 1, 0, 0.32, "#e4572e", 2); }
    // dàn lạnh treo tường, miệng thổi, miệng hồi
    for (const q of U.body){ rr(...q, 0.04); ctx.fillStyle = "#f4f6fa"; ctx.fill(); ctx.strokeStyle = ink; ctx.lineWidth = 1.5 * d; ctx.stroke(); }
    { const [x1, y1, x2, y2] = U.sup, cxs = (x1 + x2) / 2, cys = (y1 + y2) / 2; ctx.strokeStyle = "#43d3ff"; ctx.lineWidth = 1.5 * d; ctx.strokeRect(X(x1), Y(y2), (x2 - x1) * s, (y2 - y1) * s);
      if (M.qr > 0){ const b = -G.A * D2R; arrow(cxs, cys, Math.cos(b), Math.sin(b), 0.38, M.chay ? "#43d3ff" : "#c6d2de", 2.4); } }
    { const [x1, y1, x2, y2] = U.ret, cxr = (x1 + x2) / 2, cyr = (y1 + y2) / 2; ctx.strokeStyle = "#ffad3b"; ctx.lineWidth = 1.5 * d; ctx.strokeRect(X(x1), Y(y2), (x2 - x1) * s, (y2 - y1) * s);
      if (M.qr > 0) arrow(cxr, cyr + 0.42, 0, -1, 0.3, "#ffad3b", 2.4); }
    if (O.lab){
      label(U.lab[0], U.lab[1], "Dàn lạnh treo tường" + (M.on ? "" : " – TẮT"));
      label(U.ret[2] + 0.12, U.ret[3] + 0.03, `Gió hồi ${fm(M.Ta)} °C`, "left", "rgba(170,90,0,.92)");
      if (M.qr > 0) label(U.sup[2] + 0.12, U.sup[1] - 0.22, `Gió cấp ${fm(M.Ts)} °C` + (M.chay ? "" : " (máy nén nghỉ)"), "left", M.chay ? "rgba(16,90,160,.92)" : "rgba(80,90,100,.92)");
      label(ox - 0.1, 1.05, M.chay ? `Dàn nóng – máy nén ${fm(M.f, 0)} Hz` + (M.qn > 0 ? "" : " – quạt KHÔNG QUAY") : "Dàn nóng – nghỉ",
            "left", M.chay && M.qn <= 0 ? "rgba(170,30,30,.92)" : undefined);
    }
  }
  function veNhiet(M){
    const d = VW.dpr, t = simT, RED = "#e4572e", SUN = "#ffd23f";
    const lab = (x, y, txt, al, bg) => label(x, y, txt, al, bg || "rgba(160,40,20,.92)");
    const flow = (x1, y1, x2, y2, col, lw) => { ctx.save(); ctx.strokeStyle = col; ctx.lineWidth = lw * d; ctx.setLineDash([7 * d, 6 * d]); ctx.lineDashOffset = -t * 40 * d;
      ctx.beginPath(); ctx.moveTo(X(x1), Y(y1)); ctx.lineTo(X(x2), Y(y2)); ctx.stroke(); ctx.restore();
      const a = Math.atan2(-(y2 - y1), x2 - x1), L = 7 * d; ctx.fillStyle = col; ctx.beginPath(); ctx.moveTo(X(x2), Y(y2)); ctx.lineTo(X(x2) - L * Math.cos(a - 0.5), Y(y2) - L * Math.sin(a - 0.5)); ctx.lineTo(X(x2) - L * Math.cos(a + 0.5), Y(y2) - L * Math.sin(a + 0.5)); ctx.fill(); };
    const plume = (x, y, hgt, col) => { ctx.save(); ctx.strokeStyle = col; ctx.lineWidth = 1.6 * d; ctx.globalAlpha = .9; for (const dx of [-0.07, 0.07]){ ctx.beginPath(); for (let q = 0; q <= 12; q++){ const yv = y + hgt * q / 12, xv = x + dx + 0.035 * Math.sin(q * 1.1 - t * 4); q ? ctx.lineTo(X(xv), Y(yv)) : ctx.moveTo(X(xv), Y(yv)); } ctx.stroke(); } ctx.restore(); };
    const lw = Q => Math.max(1.2, Math.min(5, Math.sqrt(Math.abs(Q) * 1000) / 9));
    const q = M.q, xs = Lx, io = -1;
    if (Math.abs(q.tuong) > 0.01){ const vao = q.tuong > 0; for (const yv of [0.45, 1.5, Math.min(Ly - 0.35, 2.5)]) vao ? flow(xs + 0.35, yv, xs - 0.3, yv, RED, lw(q.tuong / 3)) : flow(xs - 0.3, yv, xs + 0.35, yv, "#4dabf7", lw(q.tuong / 3)); }
    if (Math.abs(q.tran) > 0.01){ const vao = q.tran > 0; for (const f of [0.35, 0.6, 0.85]){ const xv = Lx * f; vao ? flow(xv, Ly + 0.5, xv, Ly - 0.25, RED, lw(q.tran / 3)) : flow(xv, Ly - 0.25, xv, Ly + 0.5, "#4dabf7", lw(q.tran / 3)); } }
    if (q.nang > 0.01){ ctx.save(); ctx.strokeStyle = SUN; ctx.globalAlpha = .85; ctx.lineWidth = lw(q.nang) * 0.7 * d; ctx.setLineDash([10 * d, 6 * d]); ctx.lineDashOffset = -t * 50 * d;
      for (const [yw, xf] of [[2.0, 0.6], [1.6, 1.1], [1.2, 1.7]]){ ctx.beginPath(); ctx.moveTo(X(xs + 0.9), Y(Math.min(Ly + 0.5, yw + 1.2))); ctx.lineTo(X(xs), Y(yw)); ctx.lineTo(X(xs - xf), Y(0.02)); ctx.stroke(); }
      ctx.restore(); ctx.fillStyle = "rgba(255,210,63,.35)"; ctx.fillRect(X(xs - 2.0), Y(0.06), 1.7 * VW.s, 0.06 * VW.s); }
    if (q.nguoi > 0) plume(xp, 1.78, 0.45, RED);
    if (q.tb > 0) plume(xd, 1.12, 0.4, RED);
    if (O.lab){
      if (Math.abs(q.tuong) > 0.01) lab(xs - 0.12, 0.72, `Tường bao ${kw(q.tuong)}`, "right", q.tuong > 0 ? undefined : "rgba(20,90,160,.92)");
      if (Math.abs(q.tran) > 0.01) lab(Lx * 0.62, Ly + 0.25, `Mái – trần ${kw(q.tran)}`, "center", q.tran > 0 ? undefined : "rgba(20,90,160,.92)");
      if (q.nguoi > 0) lab(xp, 2.42, `Người ${kw(q.nguoi)}`, "center");
      if (q.tb > 0) lab(xd, 1.72, `Thiết bị ${kw(q.tb)}`, "center");
      if (q.nang > 0.01) lab(xs - 0.12, 2.3, `Nắng ${kw(q.nang)}`, "right", "rgba(150,110,0,.92)");
    }
  }

  /* ---------- số đo ---------- */
  function trangThaiMay(M){
    const S = M.S;
    if (!M.on) return "TẮT";
    if (S.loi) return `Bảo vệ ${LOI_TEN[S.loi]} – máy nén dừng`;
    if (S.AF) return "Chống đóng băng – máy nén dừng";
    if (!M.chay) return S.cho > 0 ? "Chờ trễ 3 phút" : "Máy nén nghỉ (thermo-OFF)";
    const ly = {gh_af:"giảm tần số chống đóng băng", gh:"hạn chế tần số (TD / áp cao)", khoi:"khởi động mềm", turbo:"TURBO", eco:"ECO"}[S.tt];
    return `Máy nén ${fm(M.f, 0)} Hz` + (ly ? ` · ${ly}` : "");
  }
  function soDo(M){
    const {T} = G, mean = a => { let s = 0; for (const c of a) s += T[c]; return a.length ? s / a.length : NaN; };
    const o = G.oz; let vs = 0, dr = 0; for (const c of o.all){ const w = spd(c); vs += w; if (w > 0.25) dr++; }
    const toz = mean(o.all), voz = vs / Math.max(1, o.all.length), pdr = dr / Math.max(1, o.all.length) * 100, hz = mean(o.r11) - mean(o.r01);
    let thoi = 0; for (const c of G.rc) thoi += T[c.i]; thoi /= Math.max(1, G.rc.length);
    const tai = M.q.tuong + M.q.tran + M.q.nguoi + M.q.tb + M.q.nang + M.q.khoi + M.q.quat;
    const TEN_Q = {auto:"Tự động", cao:"Cao (H)", vua:"Vừa (M)", thap:"Thấp (L)", turbo:"Turbo", tay:"Manual", off:"tắt"};
    const o_ = (ten, gt, canh) => `<div class="kg-o${canh ? " canh" : ""}"><span>${ten}</span><b>${gt}</b></div>`;
    el.querySelector(".kg-so").innerHTML =
      o_("Máy", trangThaiMay(M), M.on && (M.S.loi || M.S.AF || M.S.tt === "gh_af" || M.S.tt === "gh")) +
      o_("Quạt dàn lạnh", (TEN_Q[M.qin] || M.qin) + (M.ql > 0 ? ` · ${fm(M.ql, 0)} % tốc độ` : "") + (M.swing && M.on ? " · đảo gió" : "")) +
      o_("Lưu lượng gió cấp", M.qr > 0 ? `${fm(M.gio, 0)} m³/h · ${fm(M.qr * 100, 0)} % định mức` : "–", M.qr > 0 && M.qr < 0.85 * M.ql / 100) +
      o_("Quạt dàn nóng", M.chay ? (M.qn > 0 ? `${fm(M.qn, 0)} % tốc độ` : "có lệnh – KHÔNG QUAY") : "dừng", M.chay && M.qn <= 0) +
      o_("Nhiệt độ gió hồi", fm(M.Ta) + " °C") +
      o_("Nhiệt độ gió cấp", M.qr > 0 ? fm(M.Ts) + " °C" : "–") +
      o_("Nhiệt độ TB vùng làm việc", fm(toz) + " °C") +
      o_("Vận tốc TB vùng làm việc", fm(voz, 2) + " m/s", voz > 0.25) +
      o_("Gió lùa (v > 0,25 m/s)", fm(pdr, 0) + " % diện tích", pdr > 20) +
      o_("ΔT đầu – cổ chân (1,1 – 0,1 m)", fm(hz) + " K", Math.abs(hz) > 3) +
      o_("Tải nhiệt vào phòng", kw(tai)) +
      o_("Năng suất lạnh hiện đang cấp", kw(M.chay ? M.Qs : 0), M.chay && M.Qs < tai) +
      o_("Công suất điện (PZEM)", fm(M.P * 1000, 0) + " W");
    el.querySelector(".kg-mm").textContent = O.bg === "speed" ? `Vận tốc 0 – ${VMAX} m/s` : `Nhiệt độ ${TMIN} – ${TMAX} °C`;
    el.querySelector(".kg-bar").style.background = `linear-gradient(90deg,${(O.bg === "speed" ? VSTOP : TSTOP).map(c => `rgb(${c})`).join(",")})`;
    el.querySelector(".kg-chu").style.display = O.bg === "none" ? "none" : "";
  }

  /* ---------- điều khiển hiển thị ---------- */
  el.addEventListener("click", e => {
    const b = e.target.closest("[data-kg]"); if (!b) return;
    const [k, v] = b.dataset.kg.split(":"); O[k] = v;
    el.querySelectorAll(`[data-kg^="${k}:"]`).forEach(x => x.classList.toggle("on", x === b));
  });
  [["kg-p", "parts"], ["kg-h", "heat"], ["kg-l", "lab"], ["kg-z", "oz"]].forEach(([c, k]) => el.querySelector("." + c).addEventListener("change", e => { O[k] = e.target.checked; }));
  const toGrid = e => { const r = cv.getBoundingClientRect(), px = (e.clientX - r.left) * VW.dpr, py = (e.clientY - r.top) * VW.dpr, x = (px - VW.ox) / VW.s, y = (VW.oy - py) / VW.s;
    return {x, y, gx:x / h + 1, gy:NY - 1 - y / h, px:e.clientX - r.left, py:e.clientY - r.top}; };
  cv.addEventListener("click", e => { const g = toGrid(e); if (g.x > 0 && g.x < Lx && g.y > 0 && g.y < Ly) smoke(g.gx, g.gy); });
  cv.addEventListener("mousemove", e => { const g = toGrid(e);
    if (g.x <= 0 || g.x >= Lx || g.y <= 0 || g.y >= Ly){ tip.style.display = "none"; return; }
    const t_ = sC(G.T, g.gx, g.gy), vv = Math.hypot(sU(G.u, g.gx, g.gy), sV(G.v, g.gx, g.gy)) * h;
    tip.textContent = `x = ${fm(g.x, 2)} m · cao ${fm(g.y, 2)} m · ${fm(t_)} °C · ${fm(vv, 2)} m/s`;
    tip.style.display = "block"; tip.style.left = Math.min(g.px + 12, fig.clientWidth - 230) + "px"; tip.style.top = (g.py + 12) + "px"; });
  cv.addEventListener("mouseleave", () => { tip.style.display = "none"; });

  function batDau(){
    const M = mayHienTai(); G.T.fill(M.Ta); G.u.fill(0); G.v.fill(0); G.x.fill(0); Tref = M.Ta; simT = 0; initP();
    datNguon(M); for (let k = 0; k < 120; k++) step(M); khoi = true;
  }
  return {
    hien(){ layout(); if (!khoi) batDau(); },
    buoc(dt, chay){
      if (!el.offsetParent) return;
      if (fig.clientWidth !== wCu && !layout()) return;
      if (!khoi) batDau();
      const M = mayHienTai(); datNguon(M);
      if (chay){ const t0 = performance.now(); let k = 0; for (; k < 2; k++){ step(M); if (performance.now() - t0 > 24) break; } stepP(DT * (k + 1)); }
      render(M);
      tSo += dt; if (tSo > 0.4){ tSo = 0; soDo(M); }
    },
    doiNen(){ layout(); },
  };
}
