/* AGVC – Mô hình tiêu hao điện năng máy điều hòa Inverter và Non-Inverter
   Phòng 2 nút nhiệt (không khí + kết cấu), máy Non-Inverter đóng – ngắt theo thermostat,
   máy Inverter điều khiển PI năng suất lạnh, cùng chịu một phòng, một thời tiết, một lịch sử dụng.
   Tác giả: ThS. Lê Vĩnh Triều – Bộ môn Điện lạnh, Khoa Điện, Trường Cao đẳng nghề An Giang. */
const MODEL = (() => {
  const DT = 5;                 // bước tích phân, s
  const REC = 30;               // ghi số liệu mỗi 30 s
  const NDAY = 86400 / REC;     // 2880 điểm / ngày

  // Tỉ lệ biên độ nhiệt ngày ngoài trời (ASHRAE), % biên độ dưới Tmax, giờ 0…23
  const FR = [82, 87, 92, 96, 99, 100, 98, 93, 84, 71, 56, 39, 23, 11, 3, 0, 3, 10, 21, 34, 47, 58, 68, 76];
  const outT = (h, w) => {
    const H = ((h % 24) + 24) % 24, i = Math.floor(H), f = H - i;
    const a = FR[i], b = FR[(i + 1) % 24];
    return w.tmax - (w.tmax - w.tmin) * (a + (b - a) * f) / 100;
  };
  const sun = h => (h > 6 && h < 18) ? Math.sin(Math.PI * (h - 6) / 12) : 0;
  // Hệ số bức xạ qua kính theo hướng (0…1, đỉnh = 1)
  const glassG = (o, h) => {
    const s = sun(h);
    if (o === 'E') return (h > 6 && h < 12 ? Math.sin(Math.PI * (h - 6) / 6) : 0) + 0.12 * s;
    if (o === 'W') return (h > 12 && h < 18 ? Math.sin(Math.PI * (h - 12) / 6) : 0) + 0.12 * s;
    if (o === 'S') return 0.35 * s;
    return 0.18 * s; // Bắc
  };
  const inWin = (win, h) => {
    for (const [a, b] of win) {
      if (a === b) continue;
      if (a < b ? (h >= a && h < b) : (h >= a || h < b)) return true;
    }
    return false;
  };

  // Hiệu chỉnh năng suất lạnh và điện năng theo nhiệt độ ngoài trời To và trong phòng Ta (gốc 35 °C / 27 °C)
  const capT = (To, Ta) => Math.max(0.5, (1 + 0.012 * (35 - To)) * (1 + 0.025 * (Ta - 27)));
  const powT = (To, Ta) => Math.max(0.5, (1 - 0.011 * (35 - To)) * (1 + 0.004 * (Ta - 27)));

  // Hệ số COP tải từng phần của máy Inverter (so với COP định mức), theo tỉ lệ năng suất u = Q/Qđm
  const PLC = [[0.15, 0.90], [0.2, 1.05], [0.3, 1.30], [0.4, 1.42], [0.5, 1.45], [0.6, 1.40], [0.7, 1.31],
    [0.8, 1.20], [0.9, 1.10], [1.0, 1.00], [1.1, 0.91], [1.2, 0.83], [1.3, 0.76], [1.5, 0.66]];
  const mPL = u => {
    if (u <= PLC[0][0]) return PLC[0][1];
    for (let i = 1; i < PLC.length; i++) if (u <= PLC[i][0]) {
      const [x0, y0] = PLC[i - 1], [x1, y1] = PLC[i];
      return y0 + (y1 - y0) * (u - x0) / (x1 - x0);
    }
    return PLC[PLC.length - 1][1];
  };
  const CD = 0.25; // hệ số suy giảm do đóng – ngắt (AHRI 210/240)

  const V_NET = 230, STBY = 0.002; // điện áp lưới, công suất chờ (kW)
  const NON = { fin: 0.035, fout: 0.055, pf: 0.95, lra: 4.5 };
  const INV = { fin: 0.020, pf: 0.98, kp: 0.5, ti: 600, up: 0.010, dn: 0.020, fHz: 72 };

  function room(p) {
    const A = p.area, V = A * p.height, UA = p.uaPer * A;
    return {
      Ca: 1.2 * 1005 * V * 5, Cm: A * 150e3, hAm: 15 * A,
      UAa: 0.35 * UA + 1.2 * 1005 * 0.7 * V / 3600, UAm: 0.65 * UA, Ta: 0, Tm: 0
    };
  }

  // Một bước máy Non-Inverter
  function stepNon(m, on, To, Ta, p, dt) {
    const Qr = p.Qr, Pr = p.nonP;
    if (!on) { m.comp = false; m.off += dt; m.on = 0; return [0, STBY, 0]; }
    if (m.comp) {
      m.on += dt;
      if (Ta <= p.tset - p.diff && m.on >= 120) { m.comp = false; m.off = 0; }
    } else {
      m.off += dt;
      if (Ta >= p.tset + p.diff && m.off >= 180) { m.comp = true; m.on = 0; m.starts++; }
    }
    if (!m.comp) return [0, NON.fin, 0];
    m.run += dt;
    const ramp = 1 - Math.exp(-m.on / 60);           // áp suất, nhiệt độ dàn ổn định dần sau khởi động
    const Q = Qr * capT(To, Ta) * ramp;
    const P = (Pr - NON.fin - NON.fout) * powT(To, Ta) + NON.fout + NON.fin;
    return [Q, P, 1];
  }

  // Một bước máy Inverter
  function stepInv(m, on, To, Ta, p, dt) {
    const umin = p.invQmin / p.Qr, umax = p.invQmax / p.Qr, ki = INV.kp / INV.ti;
    if (!on) { m.runf = false; m.u = 0; m.off += dt; return [0, STBY, 0]; }
    const e = Ta - p.tset;
    if (!m.runf) {
      m.off += dt;
      if (e >= 0.4 && m.off >= 180) { m.runf = true; m.u = 0; m.starts++; m.pull = e > 1.5; m.soft = true; m.integ = 0.6 / ki; }
      else return [0, INV.fin, 0];
    }
    let target;
    if (m.pull) {
      target = umax;
      if (e <= 0.6) { m.pull = false; m.integ = (m.u - INV.kp * e) / ki; }
    }
    if (!m.pull) {
      m.integ += e * dt;
      target = INV.kp * e + ki * m.integ;
      if (target > umax) { m.integ -= e * dt; target = umax; }
      if (target < umin) { if (e < 0) m.integ -= e * dt; target = umin; }
    }
    if (m.soft) { m.u = Math.min(umin, m.u + 0.05 * dt); if (m.u >= umin) m.soft = false; }
    else m.u += Math.max(-INV.dn * dt, Math.min(INV.up * dt, target - m.u));
    if (!m.soft && e <= -0.6 && m.u <= umin + 1e-4) { m.runf = false; m.off = 0; m.u = 0; return [0, INV.fin, 0]; }
    m.run += dt;
    const Q = m.u * p.Qr * capT(To, Ta);
    const cop = p.Qr / (p.invP - INV.fin) * mPL(m.u) * capT(To, Ta) / powT(To, Ta);
    return [Q, Q / cop + INV.fin, m.u];
  }

  /* p: area, height, uaPer, glass, orient, shade, solAir, people, equip, w{tmax,tmin}, win[[a,b]…],
        tset, diff, Qr, nonP, invP, invQmin, invQmax, shr */
  function simulate(p, opt = {}) {
    const record = opt.record !== false;
    const days = 3; // 2 ngày khởi động để phòng – kết cấu đạt chu kỳ ổn định, ghi ngày cuối
    const k = REC / DT;
    const rooms = { non: room(p), inv: room(p) };
    const T0 = outT(0, p.w) + 1.5;
    for (const r of Object.values(rooms)) { r.Ta = T0; r.Tm = T0 + 0.5; }
    const mach = {
      non: { comp: false, on: 0, off: 1e6, starts: 0, run: 0 },
      inv: { runf: false, u: 0, off: 1e6, starts: 0, run: 0, integ: 0, pull: false, soft: false }
    };
    const out = { To: new Float32Array(NDAY), occ: new Uint8Array(NDAY) };
    for (const id of ['non', 'inv']) out[id] = {
      Ta: new Float32Array(NDAY), Tm: new Float32Array(NDAY), P: new Float32Array(NDAY), Q: new Float32Array(NDAY),
      st: new Float32Array(NDAY), E: new Float32Array(NDAY), I: new Float32Array(NDAY)
    };
    const acc = { non: [0, 0, 0], inv: [0, 0, 0] };
    const tot = { non: { E: 0, Q: 0 }, inv: { E: 0, Q: 0 } };
    for (let d = 0; d < days; d++) {
      const last = d === days - 1;
      if (last) for (const id of ['non', 'inv']) { mach[id].starts = 0; mach[id].run = 0; }
      // 2 ngày khởi động chỉ để phòng – kết cấu ổn định nhiệt: bước 10 s; ngày hiển thị: bước 5 s
      const dt = last ? DT : 2 * DT, nSt = 86400 / dt;
      for (let s = 0; s < nSt; s++) {
        const h = s * dt / 3600, To = outT(h, p.w), sn = sun(h);
        const on = inWin(p.win, h);
        const qsol = p.glass * 450 * p.shade * glassG(p.orient, h);
        const qint = on ? p.people * 70 + p.equip : 0;
        const Tsa = To + p.solAir * sn;
        for (const id of ['non', 'inv']) {
          const r = rooms[id], m = mach[id];
          const [Q, P, st] = id === 'non' ? stepNon(m, on, To, r.Ta, p, dt) : stepInv(m, on, To, r.Ta, p, dt);
          const Qs = p.shr * Q * 1000;
          const dTa = (r.UAa * (To - r.Ta) + r.hAm * (r.Tm - r.Ta) + 0.5 * qint + 0.3 * qsol - Qs) / r.Ca;
          const dTm = (r.UAm * (Tsa - r.Tm) + r.hAm * (r.Ta - r.Tm) + 0.5 * qint + 0.7 * qsol) / r.Cm;
          r.Ta += dTa * dt; r.Tm += dTm * dt;
          if (last) {
            const a = acc[id]; a[0] += P; a[1] += Q; a[2] += st;
            tot[id].E += P * DT / 3600; tot[id].Q += Q * DT / 3600;
          }
        }
        if (last && record && (s + 1) % k === 0) {
          const i = (s + 1) / k - 1;
          out.To[i] = To; out.occ[i] = on ? 1 : 0;
          for (const id of ['non', 'inv']) {
            const o = out[id], a = acc[id], r = rooms[id];
            o.Ta[i] = r.Ta; o.Tm[i] = r.Tm; o.P[i] = a[0] / k; o.Q[i] = a[1] / k; o.st[i] = a[2] / k;
            o.E[i] = tot[id].E;
            o.I[i] = o.P[i] * 1000 / (V_NET * (id === 'non' ? NON.pf : INV.pf));
            acc[id] = [0, 0, 0];
          }
        }
      }
    }
    out.res = {};
    for (const id of ['non', 'inv']) out.res[id] = { E: tot[id].E, Q: tot[id].Q, starts: mach[id].starts, run: mach[id].run / 3600 };
    return out;
  }

  // Thống kê tiện nghi, kéo nhiệt từ số liệu ghi
  function stats(sim, p) {
    const res = {};
    const w0 = p.win[0];
    const i0 = Math.round(w0[0] * 3600 / REC) % NDAY;
    for (const id of ['non', 'inv']) {
      const o = sim[id], r = { ...sim.res[id] };
      r.cop = r.E > 0 ? r.Q / r.E : 0;
      r.Pmax = 0; r.Imax = 0;
      for (let i = 0; i < NDAY; i++) { if (o.P[i] > r.Pmax) r.Pmax = o.P[i]; if (o.I[i] > r.Imax) r.Imax = o.I[i]; }
      // Thời gian kéo nhiệt (khung giờ 1): từ lúc bật đến khi Ta ≤ Tset + 0,5 °C
      r.pull = null;
      for (let j = 0; j < NDAY; j++) {
        const i = (i0 + j) % NDAY;
        if (!sim.occ[i]) break;
        if (o.Ta[i] <= p.tset + 0.5) { r.pull = (j + 1) * REC / 60; break; }
      }
      // Tiện nghi: thời gian có người, bỏ 30 phút đầu mỗi khung giờ
      let n = 0, sum = 0, inb = 0, mx = -99, mn = 99;
      for (let i = 0; i < NDAY; i++) {
        if (!sim.occ[i]) continue;
        const h = i * REC / 3600;
        let since = 99;
        for (const [a, b] of p.win) if (a !== b && inWinOne(a, b, h)) since = Math.min(since, ((h - a) % 24 + 24) % 24);
        if (since < 0.5) continue;
        const t = o.Ta[i];
        n++; sum += t; if (Math.abs(t - p.tset) <= 0.5) inb++; if (t > mx) mx = t; if (t < mn) mn = t;
      }
      r.Tavg = n ? sum / n : NaN; r.inband = n ? inb / n : NaN; r.swing = n ? mx - mn : NaN; r.Tmax = mx; r.Tmin = mn;
      r.occH = n * REC / 3600;
      res[id] = r;
    }
    // Dòng khởi động máy Non-Inverter (rotor khóa) ước tính
    res.non.Ilra = NON.lra * p.nonP * 1000 / (V_NET * NON.pf);
    res.inv.Ilra = 0;
    return res;
  }
  function inWinOne(a, b, h) { return a < b ? (h >= a && h < b) : (h >= a || h < b); }

  // Hóa đơn bậc thang
  function bill(kwh, tiers) {
    let rest = Math.max(0, kwh), lo = 0, total = 0;
    const parts = [];
    for (const t of tiers) {
      const cap = t.to === Infinity ? Infinity : t.to - lo;
      const q = Math.min(rest, cap);
      if (q > 0) { parts.push({ from: lo, to: t.to, kwh: q, price: t.price, money: q * t.price }); total += q * t.price; }
      rest -= q; lo = t.to;
      if (rest <= 0) break;
    }
    return { total, parts };
  }

  return { simulate, stats, bill, outT, sun, glassG, inWin, mPL, capT, powT, CD, NON, INV, NDAY, REC, V_NET };
})();
if (typeof module !== 'undefined') module.exports = MODEL;
