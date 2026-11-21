/* ===================== Dây dẫn động, nhãn ===================== */
function taoDay(par, d, ds) {          // dây: nét nền + chấm chạy theo chiều dòng điện (vẽ path theo chiều dòng)
  const g = el("g", {}, par);
  const b = el("path", { d, class: "w", stroke: "var(--idle)" }, g);
  const f = el("path", { d, class: "wf" }, g); f.style.display = "none";
  const w = { b, f, v: 0, off: 0 }; ds.push(w); return w;
}
function datDay(w, pha, I) {          // pha: "L" | "N" | null; I: dòng điện (A)
  if (!w) return;
  w.b.setAttribute("stroke", pha === "L" ? "var(--L)" : pha === "N" ? "var(--N)" : "var(--idle)");
  w.v = pha && I > 0.0004 ? 10 + 24 * Math.log10(1 + I * 800) : 0;
  w.f.style.display = w.v > 0 ? "" : "none";
}
function chayDay(ds, dt) { for (const w of ds) if (w.v > 0) { w.off -= w.v * dt; w.f.style.strokeDashoffset = w.off.toFixed(1); } }
function pill(par, x, y, w, cls) {
  const g = el("g", { class: "pill " + cls }, par);
  el("rect", { x: x - w / 2, y: y - 11, width: w, height: 21, rx: 10 }, g);
  const t = el("text", { x, y: y + 4, "text-anchor": "middle" }, g, "");
  return { g, t, set(s, on = true) { t.textContent = s; g.classList.toggle("off", !on); } };
}
function txt(par, x, y, s, cls, at) { return el("text", Object.assign({ x, y, class: cls || "t-s" }, at || {}), par, s); }
function call(par, x1, y1, x2, y2) { el("path", { d: `M${x1},${y1} L${x2},${y2}`, class: "call" }, par); el("circle", { cx: x1, cy: y1, r: 2.4, fill: "var(--muted)" }, par); }
function cuon(x1, y1, x2, y2, n) {   // cuộn dây dạng vòng nối tiếp
  const L_ = Math.hypot(x2 - x1, y2 - y1), ux = (x2 - x1) / L_, uy = (y2 - y1) / L_;
  const a = 4, s = (L_ - 2 * a) / n; let d = `M${x1},${y1} L${x1 + ux * a},${y1 + uy * a}`;
  for (let i = 0; i < n; i++) { const ex = x1 + ux * (a + (i + 1) * s), ey = y1 + uy * (a + (i + 1) * s); d += ` A${s / 2},${s / 2} 0 0 1 ${ex.toFixed(1)},${ey.toFixed(1)}`; }
  return d + ` L${x2},${y2}`;
}
function banhRang(r, z) {           // biên dạng bánh răng
  let d = ""; const r1 = r, r2 = r + 4;
  for (let i = 0; i < z; i++) {
    const a0 = i / z * 2 * Math.PI, a1 = (i + 0.25) / z * 2 * Math.PI, a2 = (i + 0.5) / z * 2 * Math.PI, a3 = (i + 0.75) / z * 2 * Math.PI;
    const p = (a, rr) => `${(rr * Math.cos(a)).toFixed(1)},${(rr * Math.sin(a)).toFixed(1)}`;
    d += (i ? "L" : "M") + p(a0, r1) + "L" + p(a1, r2) + "L" + p(a2, r2) + "L" + p(a3, r1);
  }
  return d + "Z";
}
function capaSym(par, x, y, dung) {   // ký hiệu tụ điện trên đoạn ngang (tâm x,y)
  el("line", { x1: x - 5, y1: y - 13, x2: x - 5, y2: y + 13, stroke: "var(--fg)", "stroke-width": 3 }, par);
  el("line", { x1: x + 5, y1: y - 13, x2: x + 5, y2: y + 13, stroke: "var(--fg)", "stroke-width": 3 }, par);
}
function ptcSym(par, x, y) {
  const r = el("rect", { x: x - 22, y: y - 10, width: 44, height: 20, rx: 3, class: "eq" }, par);
  el("path", { d: `M${x - 18},${y + 16} L${x + 14},${y - 16} L${x + 22},${y - 16}`, fill: "none", stroke: "var(--fg)", "stroke-width": 1.3 }, par);
  return r;
}

/* ===================== Sơ đồ mạch khởi động máy nén (dùng chung) – hệ tọa độ 600 × 470 ===================== */
function veSoDoKD(par, kieu, opt = {}) {
  const R = { ds: [], kieu };
  const g = el("g", { transform: opt.tf || "" }, par);
  const d = (s) => taoDay(g, s, R.ds);
  txt(g, 18, 56, "L", "t-m"); txt(g, 18, 446, "N", "t-m");
  el("circle", { cx: 34, cy: 60, r: 4, fill: "var(--fg)" }, g); el("circle", { cx: 34, cy: 440, r: 4, fill: "var(--fg)" }, g);
  // OLP
  R.wL = d("M34,60 L120,60");
  R.olpL = el("line", { x1: 120, y1: 60, x2: 186, y2: 60, stroke: "var(--fg)", "stroke-width": 3, "stroke-linecap": "round" }, g);
  el("circle", { cx: 120, cy: 60, r: 3.8, fill: "var(--fg)" }, g); el("circle", { cx: 190, cy: 60, r: 3.8, fill: "var(--fg)" }, g);
  el("path", { d: "M126,76 q8,-8 16,0 q8,8 16,0 q8,-8 16,0", fill: "none", stroke: "var(--hot)", "stroke-width": 1.6 }, g);
  txt(g, 155, 44, "OLP (rơ le bảo vệ)", "t-xs", { "text-anchor": "middle" }); R.olpT = txt(g, 155, 96, "", "t-xs t-mu", { "text-anchor": "middle" });
  R.wOC = d("M190,60 L330,60 L330,106");
  // Máy nén
  R.vo = el("circle", { cx: 330, cy: 225, r: 122, class: "eq" }, g);
  txt(g, 330, 186, "MÁY NÉN", "t-v", { "text-anchor": "middle", style: "letter-spacing:.08em" });
  [[330, 108, "C", 10, -2], [252, 318, "R", -22, 4], [408, 318, "S", 12, 4]].forEach(([x, y, s, dx, dy]) => { el("circle", { cx: x, cy: y, r: 6, fill: "var(--surface)", stroke: "var(--fg)", "stroke-width": 1.8 }, g); txt(g, x + dx, y + dy, s, "t-m", { style: "font-size:14px" }); });
  R.wC = d("M330,114 L330,150");
  el("circle", { cx: 330, cy: 150, r: 3.6, fill: "var(--fg)" }, g);
  R.wM = d(cuon(330, 150, 256, 312, 9)); R.wA = d(cuon(330, 150, 404, 312, 9));
  txt(g, 268, 196, "cuộn chạy", "t-xs t-mu", { "text-anchor": "end" }); txt(g, 268, 209, "C–R 18 Ω", "t-xs t-mu ct", { "text-anchor": "end" });
  txt(g, 392, 196, "cuộn đề", "t-xs t-mu"); txt(g, 392, 209, "C–S 28 Ω", "t-xs t-mu ct");
  R.rotor = el("g", { transform: "translate(330,262)" }, g);
  el("circle", { r: 30, fill: "var(--metal)", stroke: "var(--fg)", "stroke-width": 1.2 }, R.rotor);
  for (let i = 0; i < 8; i++) el("line", { x1: 0, y1: -27, x2: 0, y2: -12, stroke: "var(--fg)", "stroke-width": 2, transform: `rotate(${i * 45})` }, R.rotor);
  el("circle", { r: 5, fill: "var(--fg)" }, R.rotor);
  R.nT = txt(g, 330, 307, "", "t-xs", { "text-anchor": "middle" });
  // Nhánh R → N (có cuộn hút rơ le dòng)
  const coRl = kieu === "rl" || kieu === "rlcd";
  if (coRl) {
    R.wR1 = d("M252,324 L252,338");
    R.coil = d(cuon(252, 338, 252, 380, 5));
    R.wR2 = d("M252,380 L252,392 L252,440 L34,440");
    el("rect", { x: 236, y: 330, width: 32, height: 58, rx: 4, fill: "none", stroke: "var(--muted)", "stroke-dasharray": "3 3" }, g);
    txt(g, 228, 352, "Rơ le dòng", "t-xs", { "text-anchor": "end" }); txt(g, 228, 366, "cuộn hút (M)", "t-xs t-mu ct", { "text-anchor": "end" });
    el("circle", { cx: 252, cy: 392, r: 3.6, fill: "var(--fg)" }, g); txt(g, 228, 398, "L", "t-xs t-mu", { "text-anchor": "end" });
  } else R.wR2 = d("M252,324 L252,440 L34,440");
  // Nhánh cuộn đề: S → thiết bị khởi động → nút N
  if (kieu === "ptc") {
    R.wS1 = d("M408,324 L408,392 L356,392"); R.ptc = ptcSym(g, 330, 392); R.wS2 = d("M308,392 L252,392");
    el("circle", { cx: 252, cy: 392, r: 3.6, fill: "var(--fg)" }, g);
    txt(g, 330, 376, "PTC", "t-xs", { "text-anchor": "middle" }); R.ptcT = txt(g, 330, 420, "", "t-xs t-mu", { "text-anchor": "middle" });
  } else if (kieu === "ptcr") {
    R.wS1 = d("M408,324 L408,382 L356,382"); R.ptc = ptcSym(g, 330, 382); R.wS2 = d("M308,382 L252,382");
    R.wC1 = d("M408,382 L408,426 L336,426"); capaSym(g, 330, 426); R.wC2 = d("M324,426 L268,426 L268,382");
    el("circle", { cx: 252, cy: 382, r: 3.6, fill: "var(--fg)" }, g); el("circle", { cx: 408, cy: 382, r: 3.6, fill: "var(--fg)" }, g);
    txt(g, 330, 367, "PTC", "t-xs", { "text-anchor": "middle" }); R.ptcT = txt(g, 430, 404, "", "t-xs t-mu");
    txt(g, 352, 452, "Capa chạy", "t-xs"); R.crT = txt(g, 430, 430, "", "t-xs t-mu");
  } else {
    R.wS1 = d("M408,324 L408,392 L392,392");
    R.ct = el("line", { x1: 388, y1: 392, x2: 352, y2: 378, stroke: "var(--fg)", "stroke-width": 3, "stroke-linecap": "round" }, g);
    el("circle", { cx: 390, cy: 392, r: 3.6, fill: "var(--fg)" }, g); el("circle", { cx: 350, cy: 392, r: 3.6, fill: "var(--fg)" }, g);
    txt(g, 370, 418, "tiếp điểm rơ le", "t-xs", { "text-anchor": "middle" });
    if (kieu === "rlcd") {
      R.wS2 = d("M350,392 L312,392"); capaSym(g, 306, 392); R.wS3 = d("M300,392 L252,392");
      txt(g, 306, 372, "Capa đề", "t-xs", { "text-anchor": "middle" }); R.cdT = txt(g, 306, 436, "", "t-xs t-mu", { "text-anchor": "middle" });
    } else R.wS2 = d("M350,392 L252,392");
  }
  // Nhãn dòng điện
  R.iC = pill(g, 400, 82, 98, "pi"); R.iR = pill(g, 168, 300, 98, "pi"); R.iS = pill(g, 496, 300, 98, "pi");
  txt(g, 452, 86, "chân C", "t-xs t-mu"); txt(g, 118, 304, "chân R", "t-xs t-mu", { "text-anchor": "end" }); txt(g, 548, 304, "chân S", "t-xs t-mu");
  return R;
}
function capNhatSoDoKD(R) {
  const on = D.on, olp = D.olp, cd = on && olp;
  const Im = cAbs(D.Im), Ia = cAbs(D.Ia), It = cAbs(D.It);
  datDay(R.wL, on ? "L" : null, It);
  set(R.olpL, { y2: olp ? 60 : 44, x2: olp ? 186 : 184, stroke: olp ? "var(--ok)" : "var(--bad)" });
  R.olpT.textContent = `${fmt(D.Tolp, 0)} °C${olp ? "" : " – HỞ"}`;
  datDay(R.wOC, cd ? "L" : null, It); datDay(R.wC, cd ? "L" : null, It);
  datDay(R.wM, cd ? "L" : null, Im);
  const auxDien = cd && !!D.Zx;
  datDay(R.wA, cd ? "L" : null, Ia);
  datDay(R.wR1, cd ? "N" : null, Im); datDay(R.coil, cd ? "N" : null, Im);
  datDay(R.wR2, on ? "N" : null, It);
  const k = R.kieu;
  if (k === "ptc") { datDay(R.wS1, cd ? "L" : null, Ia); datDay(R.wS2, on ? "N" : null, Ia); }
  else if (k === "ptcr") {
    const Ic = D.Icr || 0;
    datDay(R.wS1, cd ? "L" : null, D.Ip); datDay(R.wS2, on ? "N" : null, D.Ip);
    datDay(R.wC1, cd ? "L" : null, Ic); datDay(R.wC2, on ? "N" : null, Ic);
    R.crT.textContent = `${fmt(KD.loi === "crKho" ? KD.Cr * 0.25 : KD.Cr, 1)} µF · ${fmt(D.Uc, 0)} V`;
  } else {
    datDay(R.wS1, cd ? "L" : null, D.rl ? Ia : 0);
    set(R.ct, { x2: D.rl ? 352 : 356, y2: D.rl ? 392 : 374, stroke: D.rl ? "var(--ok)" : "var(--fg)" });
    if (k === "rlcd") { datDay(R.wS2, cd && D.rl ? "L" : null, Ia); datDay(R.wS3, on ? "N" : null, Ia); R.cdT.textContent = `${fmt(KD.Cd, 0)} µF${D.Uc > 1 ? " · " + fmt(D.Uc, 0) + " V" : ""}`; }
    else datDay(R.wS2, on ? "N" : null, Ia);
  }
  if (R.ptc) {
    const ho = KD.loi === "ptcHo";
    set(R.ptc, { fill: ho ? "var(--surface)" : mauNhiet(D.Tp, -25, 160), stroke: ho ? "var(--bad)" : "var(--fg)", "stroke-dasharray": ho ? "5 3" : "" });
    R.ptcT.textContent = ho ? "hở mạch" : `${fmt(D.Tp, 0)} °C · ${fOhm(D.Rp).join(" ")}`;
  }
  R.rotor.setAttribute("transform", `translate(330,262) rotate(${(D.goc % 360).toFixed(1)})`);
  R.nT.textContent = `${fmt(D.w / WS * NS_RPM, 0)} vg/ph`;
  set(R.vo, { fill: cd && D.w < 5 && Im > 0.5 ? "color-mix(in srgb,var(--bad) 12%,var(--surface))" : cd && D.w > 0.9 * WS ? "color-mix(in srgb,var(--ok) 9%,var(--surface))" : "var(--surface)" });
  R.iC.set(`${fmt(It, 2)} A`, cd); R.iR.set(`${fmt(Im, 2)} A`, cd); R.iS.set(`${fmt(Ia, Ia < 0.1 ? 3 : 2)} A`, cd && Ia > 0.0005);
}
function giaiDoanKD() {
  const Im = cAbs(D.Im), n = D.w / WS * NS_RPM;
  if (!D.on) return D.w > 5 ? ["ĐANG DỪNG", `Đã ngắt điện, rô to quay chậm dần (${fmt(n, 0)} vg/ph).`, ""] :
    ["CHƯA CẤP ĐIỆN", `Chênh áp hai phía ${fmt(D.dP, 1)} bar, PTC ${fmt(D.Tp, 0)} °C (${fOhm(Rptc(D.Tp, KD.R25)).join(" ")}), OLP ${fmt(D.Tolp, 0)} °C.`, ""];
  if (!D.olp) return ["OLP ĐANG HỞ", `Lưỡng kim OLP ${fmt(D.Tolp, 0)} °C, chờ nguội xuống ${OLP_DONG} °C thì tự đóng lại. Chênh áp đang giảm: ${fmt(D.dP, 1)} bar.`, "b"];
  if (D.w < 5 && Im > 0.5) return ["RÔ TO KHÔNG QUAY – KÊU Ù", `Mômen động cơ ${fmt(D.Te, 2)} N·m, mômen cản ${fmt(D.TL, 2)} N·m; dòng ${fmt(cAbs(D.It), 2)} A làm OLP nóng dần (${fmt(D.Tolp, 0)} °C).`, "b"];
  if (D.w < 0.9 * WS) return ["ĐANG KHỞI ĐỘNG", `${fmt(n, 0)} vg/ph · mômen ${fmt(D.Te, 2)} N·m > cản ${fmt(D.TL, 2)} N·m · cuộn đề ${D.Zx ? "đang có điện" : "đã ngắt"}.`, "w"];
  const ia = cAbs(D.Ia);
  if (KD.kieu === "ptcr" && KD.loi === "" && D.Tp < PTC_TC + 25) return ["ĐANG CHẠY – PTC ĐANG NÓNG LÊN", `PTC ${fmt(D.Tp, 0)} °C còn dẫn điện; sau khi PTC nóng, cuộn đề chỉ còn làm việc qua capa chạy.`, "w"];
  if (KD.kieu === "ptcr") return ["ĐANG CHẠY – CAPA CHẠY LÀM VIỆC", `Cuộn đề nối qua capa chạy (${fmt(ia, 2)} A, U capa ${fmt(D.Uc, 0)} V); PTC nóng ${fmt(D.Tp, 0)} °C gần như hở mạch.`, ia > 1.2 ? "b" : "g"];
  if (ia > 0.5 && KD.kieu === "ptc" && KD.loi === "" && D.Tp < PTC_TC + 25) return ["ĐANG CHẠY – PTC ĐANG NÓNG LÊN", `Cuộn đề còn dòng ${fmt(ia, 2)} A qua PTC ${fmt(D.Tp, 0)} °C (${fOhm(D.Rp).join(" ")}); vượt nhiệt độ Curie thì điện trở tăng vọt, cắt cuộn đề.`, "w"];
  if (ia > 0.5) return ["ĐANG CHẠY – CUỘN ĐỀ KHÔNG NGẮT", `Cuộn đề vẫn có dòng ${fmt(ia, 2)} A: dòng tổng ${fmt(cAbs(D.It), 2)} A, cuộn đề và OLP nóng nhanh.`, "b"];
  return ["ĐANG CHẠY", `${fmt(n, 0)} vg/ph · dòng ${fmt(cAbs(D.It), 2)} A · cuộn đề đã ngắt${KD.kieu === "ptc" ? ` (PTC ${fmt(D.Tp, 0)} °C, dòng duy trì ${fmt(D.Ip * 1000, 0)} mA)` : ""}.`, "g"];
}
