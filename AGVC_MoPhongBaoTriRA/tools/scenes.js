/* Hình vẽ SVG và các công việc chuyên biệt */
"use strict";
var C = { wall: "#efe9df", wall2: "#e2d9cb", line: "#5b6670", unit: "#f7f9fb", unitL: "#9aa7b3", cu: "#c8743a", cuD: "#9b5426", ok: "#1e8e3e", bad: "#c5221f", ac: "#0a6ebd", y: "#e8a400", ins: "#2b2f33", tape: "#ddd" };
function txt(p, x, y, s, a) { a = a || {}; return V("text", Object.assign({ x: x, y: y, "font-size": a.fs || 12, fill: a.fill || "#24313d", "text-anchor": a.anchor || "start", "font-weight": a.fw || "normal" }, a.extra || {}), p, s); }
function dim(p, x1, y1, x2, y2, label, col, off) {
  col = col || "#0a6ebd"; var g = V("g", {}, p);
  V("line", { x1: x1, y1: y1, x2: x2, y2: y2, stroke: col, "stroke-width": 1.4, "marker-start": "url(#ar)", "marker-end": "url(#ar)" }, g);
  var mx = (x1 + x2) / 2, my = (y1 + y2) / 2;
  var tw = label.length * 6.4 + 8; V("rect", { x: mx - tw / 2 + (off || 0), y: my - 9, width: tw, height: 16, rx: 4, fill: "#fff", stroke: col, "stroke-width": .8 }, g);
  txt(g, mx + (off || 0), my + 4, label, { anchor: "middle", fs: 11, fill: col, fw: "bold" }); return g;
}
function defs(svg) { var d = V("defs", {}, svg); var m = V("marker", { id: "ar", viewBox: "0 0 10 10", refX: 5, refY: 5, markerWidth: 6, markerHeight: 6, orient: "auto-start-reverse" }, d); V("path", { d: "M0,0 L10,5 L0,10 z", fill: "context-stroke" }, m);
  var hp = V("pattern", { id: "hatch", width: 8, height: 8, patternUnits: "userSpaceOnUse", patternTransform: "rotate(45)" }, d); V("line", { x1: 0, y1: 0, x2: 0, y2: 8, stroke: "#b9ad9a", "stroke-width": 3 }, hp); }
function indoorUnit(p, x, y, w, h, opt) {
  opt = opt || {}; var g = V("g", { transform: "translate(" + x + "," + y + ")" + (opt.rot ? " rotate(" + opt.rot + "," + w / 2 + "," + h / 2 + ")" : "") }, p);
  V("rect", { x: 0, y: 0, width: w, height: h, rx: h * .18, fill: C.unit, stroke: C.unitL, "stroke-width": 1.5 }, g);
  V("rect", { x: w * .06, y: h * .66, width: w * .88, height: h * .2, rx: 3, fill: "#dfe6ec", stroke: "#b8c4ce" }, g);
  V("circle", { cx: w * .9, cy: h * .35, r: Math.max(2, h * .05), fill: "#2ab0e8" }, g);
  if (opt.label !== false) txt(g, w / 2, h * .45, opt.label || "Dàn lạnh", { anchor: "middle", fs: Math.max(9, h * .2), fill: "#53616d" });
  return g;
}
function outdoorUnit(p, x, y, w, h, opt) {
  opt = opt || {}; var g = V("g", { transform: "translate(" + x + "," + y + ")" + (opt.rot ? " rotate(" + opt.rot + "," + w / 2 + "," + h + ")" : "") }, p);
  V("rect", { x: 0, y: 0, width: w, height: h, rx: 6, fill: "#f2f4f5", stroke: C.unitL, "stroke-width": 1.5 }, g);
  V("circle", { cx: w * .4, cy: h * .5, r: h * .36, fill: "#e3e8ec", stroke: "#a6b2bc" }, g);
  for (var i = 0; i < 6; i++) V("line", { x1: w * .4 - h * .34, y1: h * .5 - h * .34 + i * h * .136, x2: w * .4 + h * .34, y2: h * .5 - h * .34 + i * h * .136, stroke: "#c4cdd4" }, g);
  V("rect", { x: w * .8, y: h * .55, width: w * .14, height: h * .3, fill: "#d7dee3", stroke: "#a6b2bc" }, g);
  if (opt.label !== false) txt(g, w * .4, h + 14, opt.label || "Dàn nóng", { anchor: "middle", fs: 11 });
  return g;
}
function stageInit(st) { defs(st); return st; }
function okc(b) { return SIM.mode === "learn" ? (b ? C.ok : C.bad) : C.ac; }

/* ===== Phòng – vị trí dàn lạnh (mm → px: 0,15) ===== */
function sceneRoom(s, v) {
  stageInit(s); var k = .14, X0 = 40, Y0 = 34, Wm = 4000, Hm = 2600;
  V("rect", { x: X0, y: Y0, width: Wm * k, height: Hm * k, fill: C.wall }, s);
  V("rect", { x: X0, y: Y0 - 12, width: Wm * k, height: 12, fill: "url(#hatch)", stroke: C.line }, s); txt(s, X0 + 5, Y0 - 15, "Trần", { fs: 11 });
  V("rect", { x: X0 - 12, y: Y0 - 12, width: 12, height: Hm * k + 24, fill: "url(#hatch)", stroke: C.line }, s);
  V("rect", { x: X0 + Wm * k, y: Y0 - 12, width: 12, height: Hm * k + 24, fill: "url(#hatch)", stroke: C.line }, s);
  V("line", { x1: X0, y1: Y0 + Hm * k, x2: X0 + Wm * k, y2: Y0 + Hm * k, stroke: C.line, "stroke-width": 3 }, s); txt(s, X0 + 5, Y0 + Hm * k + 15, "Sàn", { fs: 11 });
  // đèn huỳnh quang, tivi
  var lamp = { x: 3400, w: 550, y: 700 }; V("rect", { x: X0 + lamp.x * k, y: Y0 + lamp.y * k, width: lamp.w * k, height: 9, rx: 4, fill: "#fffbe0", stroke: "#c9b44a" }, s); txt(s, X0 + (lamp.x + lamp.w / 2) * k, Y0 + lamp.y * k - 4, "Đèn huỳnh quang", { anchor: "middle", fs: 10 });
  var tv = { x: 200, w: 800, top: 1300 };
  V("rect", { x: X0 + (tv.x - 100) * k, y: Y0 + (Hm - 600) * k, width: (tv.w + 200) * k, height: 600 * k, fill: "#a7825c" }, s);
  V("rect", { x: X0 + tv.x * k, y: Y0 + (Hm - tv.top) * k, width: tv.w * k, height: 680 * k, fill: "#30373d", rx: 3 }, s);
  txt(s, X0 + (tv.x + tv.w / 2) * k, Y0 + (Hm - tv.top + 360) * k, "Tivi", { anchor: "middle", fill: "#fff", fs: 11 });
  // cửa sổ (hướng ra ngoài – lỗ xuyên tường phải ở bên trái gần tường ngoài)
  var uw = 770, uh = 285, ux = v.x, uy = v.g;
  var bad = { top: uy < 30, left: ux < 50, right: Wm - ux - uw < 50, tv: Math.abs((ux + uw / 2) - (tv.x + tv.w / 2)) < (uw / 2 + tv.w / 2 + 1000) && false, lamp: false };
  // khoảng cách tới tivi, đèn (theo cạnh gần nhất)
  var dTV = Math.max(0, Math.max(tv.x - (ux + uw), ux - (tv.x + tv.w)));
  var dVert = (Hm - tv.top) - (uy + uh); var dist = Math.sqrt(Math.pow(dTV, 2) + Math.pow(Math.max(0, dVert), 2));
  var dLamp = Math.max(0, Math.max(lamp.x - (ux + uw), ux - (lamp.x + lamp.w)));
  v._dTV = dist; v._dLamp = dLamp; v._h = (Hm - uy - uh);
  indoorUnit(s, X0 + ux * k, Y0 + uy * k, uw * k, uh * k);
  dim(s, X0 + (ux + uw / 2) * k, Y0, X0 + (ux + uw / 2) * k, Y0 + uy * k, fmt(uy) + "", okc(uy >= 30 && uy <= 200), 26);
  dim(s, X0, Y0 + (uy + uh / 2) * k, X0 + ux * k, Y0 + (uy + uh / 2) * k, fmt(ux) + " mm", okc(ux >= 50), 0);
  dim(s, X0 + (ux + uw) * k, Y0 + (uy + uh) * k + 14, X0 + Wm * k, Y0 + (uy + uh) * k + 14, fmt(Wm - ux - uw) + " mm", okc(Wm - ux - uw >= 50), 0);
  if (dist < 1000) V("line", { x1: X0 + (ux + uw / 2) * k, y1: Y0 + (uy + uh) * k, x2: X0 + (tv.x + tv.w / 2) * k, y2: Y0 + (Hm - tv.top) * k, stroke: okc(false), "stroke-dasharray": "4 3" }, s);
  txt(s, X0 + Wm * k, Y0 + Hm * k + 15, "Trần cao 2,6 m · tới tivi ≈ " + fmt(dist / 1000, 2) + " m · tới đèn ≈ " + fmt(dLamp / 1000, 2) + " m · đáy máy cách sàn " + fmt(v._h / 1000, 2) + " m", { anchor: "end", fs: 10.5 });
}
/* ===== Tấm treo + ni-vô ===== */
function scenePlate(s, v, st) {
  stageInit(s); V("rect", { x: 0, y: 0, width: 640, height: 420, fill: C.wall }, s);
  var a = v.tilt || 0; var g = V("g", { transform: "rotate(" + a * 4 + ",320,190)" }, s);
  V("rect", { x: 120, y: 130, width: 400, height: 110, rx: 6, fill: "#cfd6dc", stroke: "#7f8b95", "stroke-width": 2 }, g);
  for (var i = 0; i < 9; i++) V("rect", { x: 140 + i * 42, y: 150, width: 22, height: 50, rx: 4, fill: C.wall, stroke: "#9aa5ae" }, g);
  var holes = [[135, 145], [320, 140], [505, 145], [130, 225], [510, 225], [230, 228], [410, 228]];
  var n = v.screws ? parseInt(v.screws, 10) : (st.screws || 0);
  holes.forEach(function (h, i) { V("circle", { cx: h[0], cy: h[1], r: 6, fill: i < n ? "#6b7780" : "#fff", stroke: "#4d5860", "stroke-width": 1.5 }, g); if (i < n) V("path", { d: "M" + (h[0] - 4) + "," + h[1] + " h8 M" + h[0] + "," + (h[1] - 4) + " v8", stroke: "#fff", "stroke-width": 1.5 }, g); });
  // ni-vô
  V("rect", { x: 250, y: 108, width: 140, height: 22, rx: 5, fill: "#ffd84d", stroke: "#a88a00" }, g);
  V("rect", { x: 300, y: 112, width: 40, height: 14, rx: 7, fill: "#e9ffd0", stroke: "#6c8a2a" }, g);
  V("line", { x1: 313, y1: 112, x2: 313, y2: 126, stroke: "#333" }, g); V("line", { x1: 327, y1: 112, x2: 327, y2: 126, stroke: "#333" }, g);
  var bx = 320 + Math.max(-17, Math.min(17, a * 9)); V("ellipse", { cx: bx, cy: 119, rx: 6, ry: 5, fill: "#fff", stroke: "#4d6a12" }, g);
  // lỗ ống
  V("circle", { cx: 95, cy: 250, r: 22, fill: "#5a5148", stroke: "#3c342c", "stroke-width": 2 }, s); txt(s, 95, 290, "Lỗ ϕ65", { anchor: "middle", fs: 11 });
  txt(s, 320, 300, "Góc nghiêng tấm treo: " + fmt(a, 1) + "°", { anchor: "middle", fs: 14, fill: Math.abs(a) <= .2 ? C.ok : "#6b4b00", fw: "bold" });
  txt(s, 320, 320, "Số vít đã bắt: " + n + "/7", { anchor: "middle", fs: 13 });
}
/* ===== Khoan lỗ – mặt cắt tường ===== */
function sceneDrill(s, v) {
  stageInit(s); V("rect", { x: 0, y: 0, width: 640, height: 420, fill: "#f6f3ee" }, s);
  V("rect", { x: 260, y: 30, width: 120, height: 360, fill: "url(#hatch)", stroke: C.line }, s);
  txt(s, 130, 30, "TRONG PHÒNG", { anchor: "middle", fs: 13, fw: "bold" }); txt(s, 520, 30, "NGOÀI TRỜI", { anchor: "middle", fs: 13, fw: "bold" });
  var ang = v.dir === "out" ? 6 : v.dir === "in" ? -6 : 0; var d = parseInt(v.d || 65, 10); var r = d * .45;
  var y1 = 200, y2 = 200 + Math.tan(ang * Math.PI / 180) * 120;
  V("path", { d: "M260," + (y1 - r) + " L380," + (y2 - r) + " L380," + (y2 + r) + " L260," + (y1 + r) + " z", fill: "#fff", stroke: "#555" }, s);
  if (v.sleeve === "yes") V("path", { d: "M255," + (y1 - r + 2) + " L385," + (y2 - r + 2) + " M255," + (y1 + r - 2) + " L385," + (y2 + r - 2), stroke: "#2b7bc0", "stroke-width": 4 }, s);
  // giọt nước minh họa
  var dx = ang > 0 ? 1 : ang < 0 ? -1 : 0; if (dx) { V("path", { d: "M" + (320 + dx * 40) + "," + (200 + r - 6 + ang * 3) + " l" + (dx * 30) + "," + (Math.abs(ang) * .8) , stroke: "#3a8ee6", "stroke-width": 3, "marker-end": "url(#ar)" }, s); txt(s, 320, 200 + r + 26, dx > 0 ? "Nước (nếu có) chảy ra ngoài" : "Nước chảy ngược vào phòng!", { anchor: "middle", fs: 12, fill: dx > 0 ? C.ok : C.bad, fw: "bold" }); }
  // máy khoan
  V("rect", { x: 70, y: y1 - 18, width: 120, height: 36, rx: 8, fill: "#1f7a5a" }, s); V("rect", { x: 190, y: y1 - 4, width: 70, height: 8, fill: "#888" }, s);
  txt(s, 130, y1 + 4, "Máy khoan", { anchor: "middle", fill: "#fff", fs: 12 });
  txt(s, 320, 370, "Mũi khoét ϕ" + d + " mm · độ dốc " + (ang > 0 ? "xuống ra ngoài" : ang < 0 ? "xuống vào trong" : "nằm ngang"), { anchor: "middle", fs: 13, fw: "bold" });
}
/* ===== Dàn nóng – mặt bằng ===== */
function sceneOutdoor(s, v) {
  stageInit(s); V("rect", { x: 0, y: 0, width: 640, height: 420, fill: "#eef3f6" }, s);
  txt(s, 320, 20, "MẶT BẰNG BAN CÔNG (nhìn từ trên xuống)", { anchor: "middle", fs: 12, fw: "bold" });
  var k = .38; var X0 = 70, Yw = 60; V("rect", { x: X0 - 10, y: Yw - 14, width: 520, height: 14, fill: "url(#hatch)", stroke: C.line }, s); txt(s, X0 + 250, Yw - 18, "Tường nhà (mặt hút phía sau)", { anchor: "middle", fs: 11 });
  var back = v.back, side = v.side; var uw = 660, ud = 250;
  var ux = X0 + side * k, uy = Yw + back * k;
  V("rect", { x: X0 - 10, y: Yw, width: 10, height: 320, fill: "url(#hatch)", stroke: C.line }, s); txt(s, X0 - 14, Yw + 330, "Tường bên", { fs: 11, anchor: "start" });
  V("rect", { x: ux, y: uy, width: uw * k, height: ud * k, fill: "#f7f8f9", stroke: C.unitL, "stroke-width": 2, transform: v.level === "no" ? "rotate(3," + ux + "," + uy + ")" : "" }, s);
  V("circle", { cx: ux + uw * k * .4, cy: uy + ud * k / 2, r: ud * k * .38, fill: "#e3e8ec", stroke: "#a6b2bc" }, s); txt(s, ux + uw * k / 2, uy + ud * k + 14, "Dàn nóng RKC25", { anchor: "middle", fs: 11 });
  // chân
  [[0, 0], [1, 0], [0, 1], [1, 1]].forEach(function (c) { var fx = ux + 10 + c[0] * (uw * k - 20), fy = uy + 8 + c[1] * (ud * k - 16); if (v.fix === "bolt") V("circle", { cx: fx, cy: fy, r: 4, fill: "#333" }, s); else if (v.fix === "brick") V("rect", { x: fx - 7, y: fy - 5, width: 14, height: 10, fill: "#b5532f" }, s); });
  dim(s, ux + uw * k * .7, Yw, ux + uw * k * .7, uy, fmt(back) + " mm", okc(back >= 250), 0);
  dim(s, X0, uy + ud * k / 2, ux, uy + ud * k / 2, fmt(side) + " mm", okc(side >= 250), 0);
  // tường chắn phía trước
  var fy = Math.min(392, uy + ud * k + 70); var fh = parseInt(v.front || 0, 10);
  V("rect", { x: X0 - 10, y: fy, width: 520, height: 10, fill: fh > 1200 ? "#9b8f7d" : "#c9bfae", stroke: C.line }, s); txt(s, X0 + 250, fy + 24, "Lan can / tường chắn phía trước (mặt thổi) cao " + fh + " mm", { anchor: "middle", fs: 11, fill: SIM.mode === "learn" ? (fh <= 1200 ? C.ok : C.bad) : "#24313d" });
  for (var i = 0; i < 3; i++) V("path", { d: "M" + (ux + 40 + i * 35) + "," + (uy + ud * k + 22) + " l0,40", stroke: "#e3542f", "stroke-width": 2, "marker-end": "url(#ar)" }, s);
  txt(s, ux + uw * k + 12, uy + ud * k + 50, "Gió nóng thổi ra", { fs: 10, fill: "#e3542f" });
}
/* ===== Cắt ống ===== */
function sceneCut(s, st) {
  stageInit(s); V("rect", { x: 0, y: 0, width: 640, height: 420, fill: "#f5f7f9" }, s);
  var c = st.cut; V("rect", { x: 40, y: 170, width: 560, height: 44, fill: "url(#cug)", stroke: C.cuD }, s);
  var lg = V("linearGradient", { id: "cug", x1: 0, y1: 0, x2: 0, y2: 1 }, s.querySelector("defs")); V("stop", { offset: "0", "stop-color": "#e7a06a" }, lg); V("stop", { offset: ".5", "stop-color": "#c8743a" }, lg); V("stop", { offset: "1", "stop-color": "#8f4a1e" }, lg);
  var dep = Math.min(1, c.depth); V("rect", { x: 316, y: 170, width: 8, height: 44 * dep / 2, fill: "#5a3018" }, s); V("rect", { x: 316, y: 214 - 44 * dep / 2, width: 8, height: 44 * dep / 2, fill: "#5a3018" }, s);
  var g = V("g", { transform: "rotate(" + (c.rot * 30 % 360) + ",320,192)" }, s);
  V("rect", { x: 285, y: 110, width: 70, height: 50, rx: 10, fill: "#2d6fb0", opacity: .9 }, g); V("circle", { cx: 320, cy: 160, r: 9, fill: "#ccc", stroke: "#555" }, g);
  V("rect", { x: 312, y: 30, width: 16, height: 82, rx: 6, fill: "#1d4f80" }, g);
  txt(s, 320, 260, "Số vòng đã xoay: " + c.rot + " · độ sâu vết cắt: " + fmt(Math.min(100, c.depth * 100)) + " %", { anchor: "middle", fs: 14, fw: "bold" });
  txt(s, 320, 282, "Lưỡi dao đang siết: " + fmt(c.set * 100) + " %" + (c.dent ? " · ⚠ ống bị móp, gờ lớn" : ""), { anchor: "middle", fs: 12, fill: c.dent ? C.bad : "#24313d" });
  if (c.depth >= 1) txt(s, 320, 320, "✂ Ống đã đứt", { anchor: "middle", fs: 18, fill: C.ok, fw: "bold" });
  V("path", { d: "M380,90 a70,70 0 0 1 20,60", stroke: C.ac, fill: "none", "stroke-width": 3, "marker-end": "url(#ar)" }, s); txt(s, 420, 100, "Chiều mũi tên trên dao", { fs: 11, fill: C.ac });
}
/* ===== Loe ống ===== */
function sceneFlare(s, v) {
  stageInit(s); V("rect", { x: 0, y: 0, width: 640, height: 420, fill: "#f5f7f9" }, s);
  txt(s, 170, 24, "Đặt ống vào bàn loe", { anchor: "middle", fs: 13, fw: "bold" });
  V("rect", { x: 60, y: 150, width: 220, height: 60, fill: "#9aa5ae", stroke: "#5d6870" }, s);
  var A = v.A, px = A * 25; V("rect", { x: 150, y: 150 - px, width: 40, height: 200, fill: "#c8743a", stroke: C.cuD }, s);
  V("rect", { x: 140, y: 230, width: 60, height: 22, fill: "#d9b44a", stroke: "#8a6d12" }, s); txt(s, 170, 268, "Đai ốc loe", { anchor: "middle", fs: 10 });
  if (A > 0) dim(s, 205, 150 - px, 205, 150, "A=" + fmt(A, 1), okc(A <= .5), 30);
  V("path", { d: "M150,90 L190,90 L180,130 L160,130 z", fill: "#666" }, s); txt(s, 170, 82, "Côn loe", { anchor: "middle", fs: 10 });
  // kết quả chén loe (mặt cắt)
  txt(s, 470, 24, "Chén loe dự kiến (ϕ9,5)", { anchor: "middle", fs: 13, fw: "bold" });
  var D = flareDia(v); var sc = 9; var cx = 470, cy = 170;
  V("ellipse", { cx: cx, cy: cy, rx: D * sc / 2, ry: D * sc / 2, fill: "#e8a46e", stroke: C.cuD, "stroke-width": 3 }, s);
  V("ellipse", { cx: cx, cy: cy, rx: 4.4 * sc, ry: 4.4 * sc, fill: "#5a3018" }, s);
  dim(s, cx - D * sc / 2, cy + D * sc / 2 + 18, cx + D * sc / 2, cy + D * sc / 2 + 18, "Ø " + fmt(D, 1) + " mm", okc(D >= 12.8 && D <= 13.2), 0);
  txt(s, cx, cy + D * sc / 2 + 48, "Chuẩn ϕ9,5 (3/8″): 12,8 ~ 13,2 mm", { anchor: "middle", fs: 11 });
}
function flareDia(v) { var D = 13.0 + (v.A - .25) * 1.6 - (2 - v.turns) * .45; if (v.turns > 2) D += (v.turns - 2) * .15; return D; }
/* 6 chén loe để kiểm tra */
function drawFlareCard(p, x, y, type, sel) {
  var g = V("g", { transform: "translate(" + x + "," + y + ")" }, p);
  V("rect", { x: 0, y: 0, width: 190, height: 170, rx: 10, fill: sel ? "#fff3e0" : "#fff", stroke: sel ? "#e8a400" : "#c5ced6", "stroke-width": sel ? 3 : 1 }, g);
  var R = { ok: 34, small: 26, big: 42, crack: 34, scratch: 34, oval: 34, burr: 34 }[type];
  var e = V("ellipse", { cx: 95, cy: 80, rx: type === "oval" ? R * 1.25 : R, ry: type === "oval" ? R * .78 : R, fill: "#e8a46e", stroke: C.cuD, "stroke-width": 3 }, g);
  V("ellipse", { cx: 95, cy: 80, rx: 18, ry: type === "oval" ? 14 : 18, fill: "#5a3018" }, g);
  if (type === "crack") V("path", { d: "M95," + (80 - R) + " l4,9 l-5,6 l5,7", stroke: "#3b1a08", "stroke-width": 2, fill: "none" }, g);
  if (type === "scratch") for (var i = 0; i < 4; i++) V("line", { x1: 72 + i * 6, y1: 58 + i * 4, x2: 82 + i * 6, y2: 66 + i * 4, stroke: "#7a3a14", "stroke-width": 1.6 }, g);
  if (type === "burr") for (var j = 0; j < 10; j++) { var a = j * 36 * Math.PI / 180; V("line", { x1: 95 + 18 * Math.cos(a), y1: 80 + 18 * Math.sin(a), x2: 95 + 24 * Math.cos(a + .2), y2: 80 + 24 * Math.sin(a + .2), stroke: "#3b1a08", "stroke-width": 2 }, g); }
  return g;
}
/* ===== Dây điện ===== */
var WIRES = { p: [["nâu", "#7a4a1f", "L"], ["xanh dương", "#1e5bd6", "N"], ["vàng-xanh", "#7cb342", "⏚"]], c: [["nâu", "#7a4a1f", "1"], ["xanh dương", "#1e5bd6", "2"], ["đen", "#222", "3"], ["vàng-xanh", "#7cb342", "⏚"]] };
function sceneWire(s, v) {
  stageInit(s); V("rect", { x: 0, y: 0, width: 640, height: 420, fill: "#f5f7f9" }, s);
  function block(x, y, labels, title) { txt(s, x + labels.length * 26, y - 10, title, { anchor: "middle", fs: 12, fw: "bold" }); labels.forEach(function (l, i) { V("rect", { x: x + i * 52, y: y, width: 46, height: 40, rx: 4, fill: "#2e3338" }, s); V("circle", { cx: x + i * 52 + 23, cy: y + 14, r: 8, fill: "#c9cfd4" }, s); txt(s, x + i * 52 + 23, y + 35, l, { anchor: "middle", fill: "#fff", fs: 11, fw: "bold" }); }); }
  var outL = ["L", "N", "1", "2", "3", "⏚"], inL = ["1", "2", "3", "⏚"];
  block(30, 60, outL, "Cầu đấu DÀN NÓNG RKC25UAVMV"); block(380, 60, inL, "Cầu đấu DÀN LẠNH FTKC25UAVMV");
  txt(s, 60, 400, "Nguồn 220 V từ CB", { fs: 11 }); txt(s, 330, 400, "Cáp điều khiển 4 lõi (dàn nóng ↔ dàn lạnh)", { fs: 11 });
  WIRES.p.forEach(function (w, i) { var t = v["p" + i]; var ix = outL.indexOf(t); var sx = 40 + i * 30, sy = 380; if (ix >= 0) V("path", { d: "M" + sx + "," + sy + " C" + sx + ",250 " + (30 + ix * 52 + 23) + ",200 " + (30 + ix * 52 + 23) + ",74", stroke: w[1], "stroke-width": 5, fill: "none", "stroke-linecap": "round" }, s); V("circle", { cx: sx, cy: sy, r: 6, fill: w[1] }, s); });
  WIRES.c.forEach(function (w, i) { var to = v["o" + i], ti = v["i" + i]; var sx = 330 + i * 30, sy = 380;
    var ox = outL.indexOf(to), ix = inL.indexOf(ti);
    if (ox >= 0) V("path", { d: "M" + sx + "," + sy + " C" + sx + ",280 " + (30 + ox * 52 + 23) + ",240 " + (30 + ox * 52 + 23) + ",74", stroke: w[1], "stroke-width": 4, fill: "none", opacity: .9 }, s);
    if (ix >= 0) V("path", { d: "M" + sx + "," + sy + " C" + sx + ",250 " + (380 + ix * 52 + 23) + ",220 " + (380 + ix * 52 + 23) + ",74", stroke: w[1], "stroke-width": 4, fill: "none", opacity: .9, "stroke-dasharray": "8 3" }, s);
    V("circle", { cx: sx, cy: sy, r: 6, fill: w[1] }, s); });
  txt(s, 600, 400, "— đầu dàn nóng · - - đầu dàn lạnh", { anchor: "end", fs: 10 });
}
/* ===== Bó ống – ống xả ===== */
function sceneBundle(s, v) {
  stageInit(s); V("rect", { x: 0, y: 0, width: 640, height: 420, fill: "#f5f7f9" }, s);
  txt(s, 160, 24, "Mặt cắt bó ống", { anchor: "middle", fs: 13, fw: "bold" });
  var pos = { bottom: [[120, 110, "Ống hơi", 26, "#2b2f33"], [200, 110, "Ống lỏng", 20, "#2b2f33"], [120, 175, "Dây điện", 10, "#888"], [175, 205, "Ống xả", 16, "#cfd8dc"]],
    middle: [[120, 90, "Ống hơi", 26, "#2b2f33"], [175, 150, "Ống xả", 16, "#cfd8dc"], [215, 100, "Ống lỏng", 20, "#2b2f33"], [120, 190, "Dây điện", 10, "#888"]],
    top: [[160, 80, "Ống xả", 16, "#cfd8dc"], [120, 150, "Ống hơi", 26, "#2b2f33"], [200, 160, "Ống lỏng", 20, "#2b2f33"], [160, 210, "Dây điện", 10, "#888"]] }[v.drain] || [];
  V("ellipse", { cx: 165, cy: 150, rx: 115, ry: 105, fill: "#fff", stroke: "#aaa", "stroke-dasharray": "5 4" }, s);
  pos.forEach(function (p) { V("circle", { cx: p[0], cy: p[1], r: p[3], fill: p[4], stroke: "#555" }, s); if (p[2] !== "Dây điện" && p[2] !== "Ống xả") V("circle", { cx: p[0], cy: p[1], r: p[3] * .45, fill: C.cu }, s); txt(s, p[0], p[1] + p[3] + 13, p[2], { anchor: "middle", fs: 10 }); });
  // quấn si
  txt(s, 470, 24, "Quấn si và độ dốc ống xả", { anchor: "middle", fs: 13, fw: "bold" });
  V("rect", { x: 440, y: 50, width: 60, height: 200, fill: "#eceff1", stroke: "#999" }, s);
  for (var i = 0; i < 8; i++) { var y = v.wrap === "up" ? 230 - i * 24 : 60 + i * 24; V("path", { d: "M440," + y + " l60," + (v.wrap === "up" ? -16 : 16), stroke: "#90a4ae", "stroke-width": 9, opacity: .8 }, s); }
  V("path", { d: v.wrap === "up" ? "M520,240 L520,70" : "M520,70 L520,240", stroke: C.ac, "stroke-width": 3, "marker-end": "url(#ar)" }, s); txt(s, 530, 160, v.wrap === "up" ? "Quấn từ dưới lên" : "Quấn từ trên xuống", { fs: 11, fill: C.ac });
  // ống xả dốc
  var L = 2500, h = v.slope; var y1 = 330, y2 = 330 + Math.min(60, h * 1.2);
  V("line", { x1: 330, y1: y1, x2: 610, y2: y2, stroke: "#90a4ae", "stroke-width": 10, "stroke-linecap": "round" }, s); txt(s, 330, 312, "Ống xả dài 2,5 m", { fs: 11 });
  dim(s, 620, y1, 620, y2 > y1 + 4 ? y2 : y1 + 4, fmt(h) + " mm", okc(h >= 25), -40);
}
/* ===== Bộ đồng hồ – hút chân không ===== */
function gaugeDial(p, x, y, r, val, lbl, isLow) {
  V("circle", { cx: x, cy: y, r: r, fill: "#fff", stroke: isLow ? "#1e5bd6" : "#c5221f", "stroke-width": 6 }, p);
  // thang: -76 cmHg → 0 → 500 psig (thấp áp), góc -225..45
  var a0 = -225, a1 = 45; function ang(psi) { var f; if (psi < 0) f = (psi + 14.7) / 14.7 * .18; else f = .18 + psi / 550 * .82; return (a0 + (a1 - a0) * Math.max(0, Math.min(1, f))) * Math.PI / 180; }
  for (var t = 0; t <= 550; t += 50) { var a = ang(t); V("line", { x1: x + Math.cos(a) * (r - 4), y1: y + Math.sin(a) * (r - 4), x2: x + Math.cos(a) * (r - 12), y2: y + Math.sin(a) * (r - 12), stroke: "#333" }, p); if (t % 100 === 0) txt(p, x + Math.cos(a) * (r - 22), y + Math.sin(a) * (r - 22) + 4, String(t), { anchor: "middle", fs: 8 }); }
  var av = ang(-14.7); V("path", { d: "M" + (x + Math.cos(ang(-14.7)) * (r - 8)) + "," + (y + Math.sin(ang(-14.7)) * (r - 8)) + " A" + (r - 8) + "," + (r - 8) + " 0 0 1 " + (x + Math.cos(ang(0)) * (r - 8)) + "," + (y + Math.sin(ang(0)) * (r - 8)), stroke: "#1e5bd6", "stroke-width": 5, fill: "none" }, p);
  var a = ang(val); V("line", { x1: x, y1: y, x2: x + Math.cos(a) * (r - 10), y2: y + Math.sin(a) * (r - 10), stroke: "#c5221f", "stroke-width": 3 }, p); V("circle", { cx: x, cy: y, r: 5, fill: "#333" }, p);
  txt(p, x, y + r * .5, lbl, { anchor: "middle", fs: 10, fw: "bold" });
}
