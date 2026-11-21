/* ===================== Mục "Mạch khởi động máy nén" ===================== */
let RKD = null, RP = null;
const DS_KD = [];
function dungKD() {
  const s = $("kdSvg"); s.innerHTML = ""; DS_KD.length = 0;
  RKD = veSoDoKD(s, KD.kieu, { tf: "translate(4,22) scale(1.04)" }); DS_KD.push(...RKD.ds);
  txt(s, 14, 18, `${KIEU[KD.kieu][0]} – ${KIEU[KD.kieu][1]}`, "t-v");
  // Bảng đồng hồ bên phải
  RP = {};
  el("rect", { x: 660, y: 14, width: 530, height: 494, rx: 12, fill: "color-mix(in srgb,var(--accent-soft) 35%,var(--surface))", stroke: "var(--line)" }, s);
  txt(s, 676, 40, "ĐỒNG HỒ ĐO", "t-l");
  const cx = 790, cy = 200, r = 100;
  el("path", { d: `M${cx - r},${cy} A${r},${r} 0 0 1 ${cx + r},${cy}`, fill: "none", stroke: "var(--line)", "stroke-width": 14 }, s);
  RP.arc = el("path", { d: "", fill: "none", stroke: "var(--ok)", "stroke-width": 14 }, s);
  [0, 1000, 2000, 3000].forEach(n => { const a = Math.PI * (1 - n / 3000); txt(s, cx + (r + 22) * Math.cos(a), cy - (r + 22) * Math.sin(a) + 4, String(n), "t-xs t-mu", { "text-anchor": "middle" }); });
  RP.kim = el("line", { x1: cx, y1: cy, x2: cx - r + 14, y2: cy, stroke: "var(--fg)", "stroke-width": 3.5, "stroke-linecap": "round" }, s);
  el("circle", { cx, cy, r: 7, fill: "var(--fg)" }, s);
  RP.n = txt(s, cx, cy + 34, "", "t-m", { "text-anchor": "middle", style: "font-size:20px" }); txt(s, cx, cy + 52, "vg/ph (2 cực, 50 Hz: đồng bộ 3000)", "t-xs t-mu", { "text-anchor": "middle" });
  const bar = (y, ten, mau) => { txt(s, 920, y - 6, ten, "t-xs"); el("rect", { x: 920, y, width: 250, height: 12, rx: 6, fill: "var(--line)" }, s); const b = el("rect", { x: 920, y, width: 0, height: 12, rx: 6, fill: mau }, s); const t = txt(s, 1170, y - 6, "", "t-m", { "text-anchor": "end" }); return { b, t }; };
  RP.iC = bar(80, "Ampe kìm chân C (0 – 10 A)", "var(--L)"); RP.iR = bar(130, "Ampe kìm chân R – cuộn chạy", "var(--accent)"); RP.iS = bar(180, "Ampe kìm chân S – cuộn đề", "var(--c2)");
  const nhiet = (y, ten, lo, hi, vach) => {
    txt(s, 680, y - 8, ten, "t-xs"); el("rect", { x: 680, y, width: 490, height: 12, rx: 6, fill: "var(--line)" }, s);
    const b = el("rect", { x: 680, y, width: 0, height: 12, rx: 6, fill: "var(--hot)" }, s);
    vach.forEach(([v, c, t]) => { const x = 680 + (v - lo) / (hi - lo) * 490; el("line", { x1: x, y1: y - 3, x2: x, y2: y + 15, stroke: c, "stroke-width": 2 }, s); txt(s, x, y + 28, t, "t-xs", { "text-anchor": "middle", style: `fill:${c}` }); });
    const t = txt(s, 1170, y - 8, "", "t-m", { "text-anchor": "end" }); return { b, t, lo, hi };
  };
  RP.tp = nhiet(300, "Nhiệt độ viên gốm PTC", 20, 180, [[PTC_TC, "var(--hot)", "Curie 110 °C"]]);
  RP.to = nhiet(360, "Nhiệt độ lưỡng kim OLP", 40, 140, [[OLP_DONG, "var(--ok)", "đóng 80"], [OLP_CAT, "var(--bad)", "cắt 120"]]);
  RP.dp = nhiet(420, "Chênh áp đẩy – hút (bar)", 0, 8, [[2.5, "var(--muted)", "PTC / rơ le dòng đề được"], [7, "var(--warn)", "máy vừa dừng"]]);
  RP.cuon = txt(s, 680, 492, "", "t-v");
  // Lỗi theo kiểu
  const sl = $("segLoi"); for (let i = SEGS_KD.length - 1; i >= 0; i--) if (SEGS_KD[i].e === sl) SEGS_KD.splice(i, 1);
  segUI(sl, loiSeg([KD.kieu]), () => KD.loi, v => { KD.loi = v; if (v === "rlNguoc") D.rl = true; }, SEGS_KD);
  $("iCr").closest("label").style.display = KD.kieu === "ptcr" ? "" : "none";
  $("iCd").closest("label").style.display = KD.kieu === "rlcd" ? "" : "none";
  $("iR25").closest("label").style.display = KD.kieu.startsWith("ptc") ? "" : "none";
  dongBoUI();
}
function capNhatPhaiKD() {
  const n = D.w / WS * NS_RPM, cx = 790, cy = 200, r = 100, a = Math.PI * (1 - clamp(n / 3000, 0, 1));
  set(RP.kim, { x2: cx + (r - 14) * Math.cos(a), y2: cy - (r - 14) * Math.sin(a) });
  set(RP.arc, { d: n > 5 ? `M${cx - r},${cy} A${r},${r} 0 0 1 ${cx + r * Math.cos(a)},${cy - r * Math.sin(a)}` : "" });
  RP.n.textContent = fmt(n, 0);
  const b = (o, v) => { set(o.b, { width: clamp(v / 10, 0, 1) * 250 }); o.t.textContent = fmt(v, 2) + " A"; };
  b(RP.iC, cAbs(D.It)); b(RP.iR, cAbs(D.Im)); b(RP.iS, cAbs(D.Ia));
  const t = (o, v, u, d) => { set(o.b, { width: clamp((v - o.lo) / (o.hi - o.lo), 0, 1) * 490 }); o.t.textContent = fmt(v, d) + " " + u; };
  t(RP.tp, D.Tp, "°C", 0); t(RP.to, D.Tolp, "°C", 0); t(RP.dp, D.dP, "bar", 1);
  set(RP.dp.b, { fill: "var(--accent)" }); set(RP.to.b, { fill: D.olp ? "var(--c2)" : "var(--bad)" });
  const aux = D.on && D.olp && cAbs(D.Ia) > 0.3;
  RP.cuon.textContent = !D.on ? "Chưa cấp điện" : !D.olp ? "OLP hở – máy nén mất điện" : aux ? `Cuộn đề ĐANG CÓ ĐIỆN (${fmt(cAbs(D.Ia), 2)} A)` : KD.kieu === "ptcr" ? `Cuộn đề làm việc qua capa chạy (${fmt(cAbs(D.Ia), 2)} A)` : "Cuộn đề đã ngắt – chạy bằng cuộn chạy";
  RP.cuon.style.fill = aux ? "var(--warn)" : "var(--fg)";
}
function vePhasor(svg) {
  const W = 600, H = 300, cx = 190, cy = 150;
  const on = D.on && D.olp && cAbs(D.It) > 0.01;
  const Imax = Math.max(cAbs(D.It), cAbs(D.Im), cAbs(D.Ia), 0.3), k = 118 / Imax;
  let s = `<defs><marker id="phA" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="context-stroke"/></marker></defs>`;
  s += `<line class="ax" x1="40" x2="340" y1="${cy}" y2="${cy}"/><line class="ax" x1="${cx}" x2="${cx}" y1="20" y2="280"/>`;
  s += `<circle cx="${cx}" cy="${cy}" r="118" fill="none" stroke="var(--line)" stroke-dasharray="2 4"/>`;
  const vec = (z, c, ten, w = 3) => { const x = cx + k * z.r, y = cy - k * z.i; return `<line x1="${cx}" y1="${cy}" x2="${x.toFixed(1)}" y2="${y.toFixed(1)}" stroke="${c}" stroke-width="${w}" marker-end="url(#phA)"/><text x="${(x + (z.r >= 0 ? 6 : -6)).toFixed(1)}" y="${(y + (z.i >= 0 ? -6 : 14)).toFixed(1)}" text-anchor="${z.r >= 0 ? "start" : "end"}" style="fill:${c};font-weight:600;font-size:12px">${ten}</text>`; };
  s += `<line x1="${cx}" y1="${cy}" x2="${cx + 150}" y2="${cy}" stroke="var(--muted)" stroke-width="2.4" marker-end="url(#phA)"/><text x="${cx + 152}" y="${cy - 6}" style="font-weight:600">U</text>`;
  if (on) {
    s += vec(D.Im, "var(--accent)", "I chạy"); if (cAbs(D.Ia) > 0.005) s += vec(D.Ia, "var(--c2)", "I đề"); s += vec(D.It, "var(--L)", "I", 3.6);
  } else s += `<text x="${cx}" y="${cy + 40}" text-anchor="middle">chưa có dòng điện</text>`;
  const dg = z => fmt(cArg(z) * 180 / Math.PI, 0) + "°";
  const lines = on ? [["U", fmt(KD.U, 0) + " V ∠ 0°", "var(--muted)"], ["I chạy", fmt(cAbs(D.Im), 2) + " A ∠ " + dg(D.Im), "var(--accent)"], ["I đề", fmt(cAbs(D.Ia), 2) + " A ∠ " + (cAbs(D.Ia) > 0.005 ? dg(D.Ia) : "–"), "var(--c2)"],
    ["I chân C", fmt(cAbs(D.It), 2) + " A ∠ " + dg(D.It), "var(--L)"], ["cos φ", fmt(Math.cos(cArg(D.It)), 2), "var(--fg)"],
    ["Lệch pha I đề – I chạy", cAbs(D.Ia) > 0.005 ? fmt((cArg(D.Ia) - cArg(D.Im)) * 180 / Math.PI, 0) + "°" : "–", "var(--fg)"], ["Mômen điện từ", fmt(D.Te, 2) + " N·m", "var(--fg)"]] : [];
  lines.forEach(([a, b, c], i) => { s += `<text x="372" y="${44 + i * 32}" style="font-size:12px">${a}</text><text x="372" y="${60 + i * 32}" style="fill:${c};font-weight:600;font-size:13px;font-family:var(--f-mono)">${b}</text>`; });
  s += `<text x="${cx}" y="292" text-anchor="middle">trục thực: cùng pha U · ngược chiều kim đồng hồ: sớm pha</text>`;
  svg.innerHTML = s;
}
function veChartsKD() {
  const tr = D.tr, mx = Math.max(6, ...tr.map(r => r[3])) * 1.1;
  veChart($("chKd1"), { x: [0, 3], y: [0, Math.ceil(mx)], xl: "thời gian sau khi cấp điện (s)", yl: "A", ser: [{ pts: tr.map(r => [r[0], r[3]]), c: "var(--L)", name: "I chân C", w: 2.6 }, { pts: tr.map(r => [r[0], r[1]]), c: "var(--accent)", name: "I cuộn chạy" }, { pts: tr.map(r => [r[0], r[2]]), c: "var(--c2)", name: "I cuộn đề", d: "5 3" }],
    hl: KD.kieu.startsWith("rl") ? [{ y: I_HUT, c: "var(--muted)", t: "I hút rơ le", d: "2 3" }] : [] });
  const bands = []; let b0 = null;
  tr.forEach((r, i) => { if (r[2] > 0.3 && b0 === null) b0 = r[0]; if ((r[2] <= 0.3 || i === tr.length - 1) && b0 !== null) { bands.push({ x0: b0, x1: r[0], c: "var(--c2)", o: .14 }); b0 = null; } });
  veChart($("chKd2"), { x: [0, 3], y: [0, 3200], xl: "thời gian sau khi cấp điện (s) · vùng tím: cuộn đề có dòng > 0,3 A", yl: "vg/ph", bands, ser: [{ pts: tr.map(r => [r[0], r[4]]), c: "var(--ok)", name: "tốc độ rô to", w: 2.6 }],
    hl: [{ y: 0.9 * NS_RPM, c: "var(--muted)", t: "90 % tốc độ đồng bộ", d: "2 3" }] });
  vePhasor($("chPh"));
  veLt($("chKd3"), false);
}
function bangSoSanh() {
  const Tdm = momenCan(0.97 * WS, 7);
  const ds = [["ptc", "Thermic PTC", Cx(22), Cx(Rptc(150, 22)), "PTC tự nóng, điện trở tăng vọt (≈ 0,5 – 1 s)", "Không tiếp điểm, bền, rẻ, gọn; cần 3 – 5 phút nguội giữa hai lần đề; tiêu hao 1,5 – 3 W khi chạy", "Tủ lạnh, tủ mát dùng ống mao (áp suất cân bằng)"],
    ["ptcr", "PTC + capa chạy", cPar(Cx(22), Zc(4)), cPar(Cx(Rptc(150, 22)), Zc(4)), "PTC ngắt phần khởi động, capa chạy giữ cuộn đề làm việc", "Dòng chạy nhỏ, cos φ cao, tiết kiệm điện; thêm một linh kiện có thể hỏng (khô, chập)", "Tủ lạnh tiết kiệm điện, máy nén hiệu suất cao"],
    ["rl", "Rơ le dòng", Cx(0.05), null, "Dòng cuộn chạy giảm khi rô to tăng tốc → lõi sắt rơi", "Ngắt cuộn đề hoàn toàn, khởi động lại ngay được; tiếp điểm mòn, phải lắp đúng chiều, nhạy với điện áp thấp", "Máy nén nhỏ đời cũ, tủ ống mao"],
    ["rlcd", "Rơ le dòng + capa đề", Zc(80), null, "Rơ le dòng ngắt cả capa đề và cuộn đề", "Mômen khởi động lớn, đề được khi chưa cân bằng áp suất, điện áp yếu; capa đề dễ nổ nếu rơ le dính", "Tủ đông, máy nén lớn, máy nén dùng van tiết lưu"]];
  const rows = ds.map(([k, ten, zs, zr, ngat, uu, dung]) => {
    const st = giaiDC(1, zs, 220), ch = xacLap(zr, 220);
    return `<tr><td><b>${ten}</b><br><span class="note">${KIEU[k][1]}</span></td><td class="num">${fmt(st.T, 2)} N·m<br><span class="note">${fmt(st.T / Tdm * 100, 0)} % định mức</span></td><td class="num">${fmt(cAbs(st.It), 1)} A</td><td class="num">${fmt(cAbs(ch.It), 2)} A · cos φ ${fmt(ch.pf, 2)}<br><span class="note">${fmt(ch.P, 0)} W</span></td><td>${ngat}</td><td>${uu}</td><td>${dung}</td></tr>`;
  });
  $("tbSoSanh").innerHTML = `<tr><th>Kiểu khởi động</th><th>Mômen khởi động (220 V)</th><th>Dòng khởi động</th><th>Khi chạy xác lập (7 bar)</th><th>Ngắt cuộn đề nhờ</th><th>Ưu – nhược điểm</th><th>Thường dùng cho</th></tr>` + rows.join("") +
    `<tr><td colspan="7" class="note">Số liệu tính từ cùng mô hình động cơ (cuộn chạy C–R 18 Ω, cuộn đề C–S 28 Ω, PTC nguội 22 Ω, capa chạy 4 µF, capa đề 80 µF). Mômen cản lúc rô to đứng yên: ≈ 0,05 N·m khi áp suất cân bằng, ≈ 0,66 N·m khi chênh áp 7 bar (máy vừa dừng).</td></tr>`;
}

/* ===================== Sơ đồ mạch điện tổng thể ===================== */
function dungTQ() {
  const s = $("tqSvg"); s.innerHTML = "";
  const ln = d => el("path", { d, fill: "none", stroke: "var(--fg)", "stroke-width": 2.2, "stroke-linejoin": "round" }, s);
  const dot = (x, y) => el("circle", { cx: x, cy: y, r: 4, fill: "var(--fg)" }, s);
  const grp = (id, x, y, w, h) => {
    const g = el("g", { class: "dv" }, s);
    el("rect", { x, y, width: w, height: h, rx: 10, class: "hb" }, g);
    const hl = el("rect", { x: x - 5, y: y - 5, width: w + 10, height: h + 10, rx: 12, class: "hl" }, g);
    hl.style.display = id === CUR ? "" : "none";
    g.addEventListener("click", () => chonTB(id));
    el("title", {}, g, TB[id].ten + " – bấm để xem chi tiết");
    return g;
  };
  const ctac = (g, x, y, dir) => { el("circle", { cx: x, cy: y, r: 3.6, fill: "var(--fg)" }, g); if (dir === "h") { el("circle", { cx: x + 46, cy: y, r: 3.6, fill: "var(--fg)" }, g); el("line", { x1: x, y1: y, x2: x + 44, y2: y - 14, stroke: "var(--fg)", "stroke-width": 2.6 }, g); } else { el("circle", { cx: x, cy: y + 46, r: 3.6, fill: "var(--fg)" }, g); el("line", { x1: x, y1: y, x2: x + 14, y2: y + 44, stroke: "var(--fg)", "stroke-width": 2.6 }, g); } };
  txt(s, 24, 56, "L", "t-m"); txt(s, 24, 524, "N", "t-m");
  // Nhánh đèn
  ln("M40,60 L170,60"); ln("M40,520 L1150,520"); dot(100, 60); dot(100, 520);
  ln("M100,60 L100,120"); ctac(s, 100, 120, "v"); ln("M100,166 L100,240"); el("circle", { cx: 100, cy: 262, r: 20, class: "eq" }, s);
  el("path", { d: "M86,248 L114,276 M114,248 L86,276", stroke: "var(--fg)", "stroke-width": 1.5 }, s); ln("M100,282 L100,520");
  txt(s, 120, 140, "Công tắc cửa (đèn)", "t-xs"); txt(s, 126, 266, "Đèn", "t-xs");
  // Thermostat
  const gth = grp("th", 162, 24, 84, 62); ctac(gth, 176, 60, "h"); txt(gth, 204, 40, "Thermostat", "t-xs", { "text-anchor": "middle" });
  ln("M222,60 L300,60");
  // Timer
  const gtm = grp("tm", 300, 24, 180, 156);
  el("rect", { x: 300, y: 24, width: 180, height: 156, rx: 8, fill: "color-mix(in srgb,var(--accent-soft) 45%,var(--surface))", stroke: "var(--fg)", "stroke-width": 1.6 }, gtm);
  txt(gtm, 390, 168, "TIMER XẢ ĐÁ", "t-xs", { "text-anchor": "middle", style: "font-weight:600;letter-spacing:.06em" });
  [[300, 60, "3", -14, -8], [480, 60, "4", 8, -8], [330, 180, "1", -14, 16], [450, 180, "2", 8, 16]].forEach(([x, y, n, dx, dy]) => { el("circle", { cx: x, cy: y, r: 5.5, fill: "var(--surface)", stroke: "var(--accent)", "stroke-width": 2 }, gtm); txt(gtm, x + dx, y + dy, n, "t-m", { style: "fill:var(--accent)" }); });
  el("path", { d: "M306,60 L380,60 M330,60 L330,96 M330,132 L330,174", fill: "none", stroke: "var(--fg)", "stroke-width": 1.8 }, gtm);
  el("circle", { cx: 330, cy: 114, r: 17, class: "eq" }, gtm); txt(gtm, 330, 118, "M", "t-m", { "text-anchor": "middle" });
  el("line", { x1: 380, y1: 60, x2: 440, y2: 60, stroke: "var(--fg)", "stroke-width": 3 }, gtm);
  el("path", { d: "M444,60 L474,60 M450,110 L450,174", fill: "none", stroke: "var(--fg)", "stroke-width": 1.8 }, gtm);
  el("circle", { cx: 444, cy: 60, r: 3, fill: "var(--fg)" }, gtm); el("circle", { cx: 450, cy: 106, r: 3, fill: "var(--fg)" }, gtm);
  // Nhánh quạt
  ln("M486,60 L700,60"); dot(600, 60); ln("M600,60 L600,120"); ctac(s, 600, 120, "v"); ln("M600,166 L600,240"); el("circle", { cx: 600, cy: 262, r: 20, class: "eq" }, s); txt(s, 600, 267, "Q", "t-m", { "text-anchor": "middle" }); ln("M600,282 L600,520"); dot(600, 520);
  txt(s, 620, 140, "Công tắc cửa (quạt)", "t-xs"); txt(s, 626, 266, "Quạt dàn lạnh", "t-xs");
  // OLP và máy nén
  el("line", { x1: 700, y1: 60, x2: 756, y2: 60, stroke: "var(--fg)", "stroke-width": 2.6 }, s); dot(700, 60); dot(760, 60); txt(s, 730, 44, "OLP", "t-xs", { "text-anchor": "middle" });
  el("path", { d: "M706,74 q7,-7 14,0 q7,7 14,0 q7,-7 14,0", fill: "none", stroke: "var(--hot)", "stroke-width": 1.4 }, s);
  ln("M760,60 L900,60 L900,150");
  el("circle", { cx: 900, cy: 250, r: 96, class: "eq" }, s); txt(s, 900, 350, "MÁY NÉN", "t-xs", { "text-anchor": "middle", style: "font-weight:600" });
  [[900, 154, "C", 10, -2], [838, 316, "R", -22, 4], [962, 316, "S", 12, 4]].forEach(([x, y, n, dx, dy]) => { el("circle", { cx: x, cy: y, r: 5.5, fill: "var(--surface)", stroke: "var(--fg)", "stroke-width": 1.6 }, s); txt(s, x + dx, y + dy, n, "t-m"); });
  ln("M900,160 L900,190"); dot(900, 190); ln(cuon(900, 190, 842, 310, 7)); ln(cuon(900, 190, 958, 310, 7));
  const k = KD.kieu;
  // Thiết bị khởi động
  if (k === "ptc" || k === "ptcr") {
    ln("M838,322 L838,520"); dot(838, 520);
    const y1 = k === "ptc" ? 440 : 420;
    const gp = grp("ptc", 868, y1 - 24, 64, 48); ln(`M962,322 L962,${y1} L922,${y1}`); ptcSym(gp, 900, y1); ln(`M878,${y1} L838,${y1}`); dot(838, y1);
    txt(gp, 900, y1 - 16, "PTC", "t-xs", { "text-anchor": "middle" });
    if (k === "ptcr") { const gc = grp("cr", 870, 452, 60, 48); ln("M962,420 L962,476 L906,476"); capaSym(gc, 900, 476); ln("M894,476 L838,476"); dot(962, 420); dot(838, 476); txt(gc, 900, 506, "Capa chạy", "t-xs", { "text-anchor": "middle" }); }
  } else {
    const gr = grp("rl", 806, 356, 160, 108);
    ln("M838,322 L838,370"); el("path", { d: cuon(838, 370, 838, 410, 4), fill: "none", stroke: "var(--fg)", "stroke-width": 2.2 }, gr); ln("M838,410 L838,520"); dot(838, 520); dot(838, 440);
    txt(gr, 816, 394, "Rơ le dòng", "t-xs", { "text-anchor": "end" });
    ln("M962,322 L962,440 L950,440"); el("line", { x1: 946, y1: 440, x2: 912, y2: 428, stroke: "var(--fg)", "stroke-width": 2.6 }, gr); el("circle", { cx: 948, cy: 440, r: 3.4, fill: "var(--fg)" }, gr); el("circle", { cx: 908, cy: 440, r: 3.4, fill: "var(--fg)" }, gr);
    if (k === "rlcd") { const gc = grp("cd", 856, 416, 44, 48); ln("M908,440 L884,440"); capaSym(gc, 878, 440); ln("M872,440 L838,440"); txt(gc, 878, 478, "Capa đề", "t-xs", { "text-anchor": "middle" }); }
    else ln("M908,440 L838,440");
  }
  // Mạch xả đá
  ln("M450,180 L450,226"); const gso = grp("so", 432, 222, 130, 56); ctac(gso, 450, 226, "v"); txt(gso, 474, 246, "Cảm biến lạnh", "t-xs"); txt(gso, 474, 260, "(sò lạnh)", "t-xs t-mu");
  ln("M450,272 L450,320"); dot(450, 320); ln("M330,180 L330,320 L450,320");
  const gcc = grp("cc", 432, 334, 130, 50); el("rect", { x: 441, y: 340, width: 18, height: 40, rx: 8, class: "eq" }, gcc); txt(gcc, 470, 356, "Cảm biến nóng", "t-xs"); txt(gcc, 470, 370, "(cầu chì nhiệt)", "t-xs t-mu");
  ln("M450,320 L450,340 M450,380 L450,404");
  el("path", { d: "M450,404 l-10,6 l20,12 l-20,12 l20,12 l-20,12 l10,6", fill: "none", stroke: "var(--fg)", "stroke-width": 2 }, s); txt(s, 470, 440, "Điện trở xả đá", "t-xs");
  ln("M450,464 L450,520"); dot(450, 520);
  txt(s, 1150, 548, `Mạch khởi động đang chọn: ${KIEU[k][0]}`, "t-xs t-mu", { "text-anchor": "end" });
}

/* ===================== Khung thiết bị ===================== */
const THU_TU = ["th", "tm", "cc", "so", "ptc", "rl", "cr", "cd"];
let CUR = "th", RDV = null;
const DS_DV = [];
function chonTB(id, doiKieu = true) {
  CUR = id; const T = TB[id];
  if (doiKieu && T.kieu && !T.kieu.includes(KD.kieu)) {
    KD.kieu = T.kieu[0]; if (KD.loi && LOI_KD[KD.loi][1] && !LOI_KD[KD.loi][1].includes(KD.kieu)) KD.loi = ""; D.rl = false;
    dungKD();
  }
  $("dvTen").innerHTML = T.tieu;
  const s = $("dvSvg"); s.innerHTML = ""; DS_DV.length = 0; RDV = T.ve(s); DS_DV.push(...RDV.ds);
  $("dvCtl").innerHTML = T.ctl; SEGS_DV = []; RNGS_DV = []; T.gan();
  $("dvCharts").innerHTML = T.charts.map(c => `<div class="panel chartbox"><h3>${c.t}</h3><div class="sub">${c.sub}</div><svg id="${c.id}" class="chart" viewBox="0 0 600 300"></svg></div>`).join("");
  $("dvTxt").innerHTML = T.txt.map(([h, b]) => `<div class="panel"><h3>${h}</h3>${b}</div>`).join("");
  $("dmmSel").innerHTML = T.dmm.map((d, i) => `<option value="${i}">${d[0]}</option>`).join("");
  document.querySelectorAll("#tabs button").forEach(b => b.setAttribute("aria-selected", String(b.dataset.id === id)));
  dungTQ(); dongBoUI();
  capNhatDV(0, true);
}
function veState(e, [a, b, c]) { e.className = "panel state " + (c || ""); e.innerHTML = `<b>${a}</b><span>${b}</span>`; }
function veCards(e, cs) { e.innerHTML = cs.map(([k, v, u, c]) => `<div class="card ${c}"><span class="k">${k}</span><span class="v">${v}<i>${u}</i></span></div>`).join(""); }
let tDV = 0, tCH = 0, tKD = 0;
function capNhatDV(dt, ep) {
  const T = TB[CUR], r = T.cap(RDV, dt);
  tDV += dt;
  if (ep || tDV > 0.2) {
    tDV = 0; veState($("dvState"), r.st); veCards($("dvCards"), r.cards);
    const d = T.dmm[+$("dmmSel").value || 0] || T.dmm[0], [v, u, h] = d[1]();
    $("dmmV").textContent = v; $("dmmU").textContent = u; $("dmmH").textContent = h;
    const vis = (id, on) => { const e = $(id); if (e) e.style.display = on ? "" : "none"; };
    vis("l_tb", TSC.mode === "tay"); vis("l_te", XD.teTay !== null); vis("l_t", XD.tccTay !== null);
  }
}

/* ===================== Khởi tạo ===================== */
function khoiTao() {
  datLaiTS(); datLaiXD(); datLaiDC();
  $("tabs").innerHTML = THU_TU.map((id, i) => `<button type="button" role="tab" data-id="${id}"><i>${i + 1} · ${TB[id].ki}</i><b>${TB[id].ten}</b><span>${TB[id].phu}</span></button>`).join("");
  document.querySelectorAll("#tabs button").forEach(b => b.addEventListener("click", () => chonTB(b.dataset.id)));
  segUI($("segKieu"), Object.entries(KIEU).map(([k, v]) => [k, `${v[0]}<small>${v[1]}</small>`]), () => KD.kieu, v => datKieu(v), SEGS_KD);
  $("bCap").onclick = capDien; $("bNgat").onclick = ngatDien; $("bNguoi").onclick = () => { datLaiDC(); evKD("Đặt lại: PTC, OLP nguội, áp suất cân bằng"); };
  $("selToc").onchange = e => { KD.toc = +e.target.value; };
  rngUI($("iU"), $("vU"), () => KD.U, v => { KD.U = v; crCache = null; cdCache = null; }, v => v + " V", RNGS_KD);
  rngUI($("iDP"), $("vDP"), () => +D.dP.toFixed(1), v => { D.dP = v; }, v => fmt(v, 1) + " bar", RNGS_KD);
  rngUI($("iR25"), $("vR25"), () => KD.R25, v => { KD.R25 = v; }, v => v + " Ω", RNGS_KD);
  rngUI($("iCr"), $("vCr"), () => KD.Cr, v => { KD.Cr = v; crCache = null; }, v => fmt(v, 1) + " µF", RNGS_KD);
  rngUI($("iCd"), $("vCd"), () => KD.Cd, v => { KD.Cd = v; cdCache = null; }, v => fmt(v, 0) + " µF", RNGS_KD);
  $("dmmSel").onchange = () => capNhatDV(0, true);
  dungKD(); bangSoSanh(); chonTB("th");
  evKD("Sẵn sàng: bấm ⚡ Cấp điện để khởi động máy nén");
  // khởi động thử một lần để đồ thị có dữ liệu ngay
  capDien();
}
let tTruoc = performance.now(), tUI = 0;
function vong(now) {
  const dt = Math.min(0.1, Math.max(0, (now - tTruoc) / 1000)); tTruoc = now;
  try {
    chayTS(dt); chayXD(dt); chayDC(dt);
    capNhatDV(dt, false);
    capNhatSoDoKD(RKD); capNhatPhaiKD();
    tCH += dt; if (tCH > 0.25) { tCH = 0; TB[CUR].veCharts(); veChartsKD(); }
    tKD += dt;
    if (tKD > 0.2) {
      tKD = 0; veState($("kdState"), giaiDoanKD());
      veCards($("kdCards"), [...theKD(), the_("Từ lúc cấp điện", D.on ? fmt(D.tOn, D.tOn < 10 ? 2 : 0) : "–", "s"), the_("Tốc độ mô phỏng", "×" + fmt(tocHieuDung(), tocHieuDung() < 1 ? 2 : 0), "")]);
      $("kdLog").innerHTML = D.ev.map(([t, s]) => `<div><span>${t}</span>${s}</div>`).join("");
      dongBoUI();
    }
    chayDay(DS_DV, dt); chayDay(DS_KD, dt);
  } catch (e) { console.error(e); }
  requestAnimationFrame(vong);
}
khoiTao();
requestAnimationFrame(vong);
