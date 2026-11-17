/* Hình vẽ SVG riêng cho máy SkyAir: mặt bằng trần, treo dàn lạnh cassette, dàn nóng, ống nước ngưng, Tightfit, đấu dây P1-P2 */
"use strict";
function bg(s, col) { stageInit(s); V("rect", { x: 0, y: 0, width: 640, height: 420, fill: col || "#f4f7f9" }, s); }
function cassette(p, x, y, w, opt) {
  opt = opt || {}; var g = V("g", { transform: "translate(" + x + "," + y + ")" }, p);
  V("rect", { x: 0, y: 0, width: w, height: w, rx: 6, fill: "#f7f9fb", stroke: "#8f9ba6", "stroke-width": 1.6 }, g);
  V("rect", { x: w * .3, y: w * .3, width: w * .4, height: w * .4, fill: "#e2e8ee", stroke: "#a9b4be" }, g);
  [[w * .1, w * .5, w * .1, w * .5], [w * .9, w * .5, w * .9, w * .5]].forEach(function () {});
  V("rect", { x: w * .08, y: w * .12, width: w * .06, height: w * .76, fill: "#c9d3dc" }, g); V("rect", { x: w * .86, y: w * .12, width: w * .06, height: w * .76, fill: "#c9d3dc" }, g);
  V("rect", { x: w * .12, y: w * .08, width: w * .76, height: w * .06, fill: "#c9d3dc" }, g); V("rect", { x: w * .12, y: w * .86, width: w * .76, height: w * .06, fill: "#c9d3dc" }, g);
  if (opt.label !== false) txt(g, w / 2, w / 2 + 4, opt.label || "Cassette", { anchor: "middle", fs: Math.max(9, w * .1), fill: "#53616d" });
  return g;
}
/* Mặt bằng trần phòng 12 × 8 m, tỉ lệ 0,045 px/mm */
function sceneCeilingPlan(s, v) {
  bg(s, "#eef3f6"); var k = .045, X0 = 50, Y0 = 40, W = 12000, H = 8000;
  V("rect", { x: X0, y: Y0, width: W * k, height: H * k, fill: "#fbfaf7", stroke: "#5b6670", "stroke-width": 4 }, s);
  txt(s, X0, Y0 - 10, "MẶT BẰNG TRẦN PHÒNG HỌP 12 × 8 m (nhìn từ dưới lên) – độ cao trần 2,9 m", { fs: 12, fw: "bold" });
  for (var i = 1; i < 12; i++) V("line", { x1: X0 + i * 1000 * k, y1: Y0, x2: X0 + i * 1000 * k, y2: Y0 + H * k, stroke: "#eceae4" }, s);
  for (var j = 1; j < 8; j++) V("line", { x1: X0, y1: Y0 + j * 1000 * k, x2: X0 + W * k, y2: Y0 + j * 1000 * k, stroke: "#eceae4" }, s);
  var lamp = { x: 6000, y: 2000 }, fan = { x: 10800, y: 6800 }, other = { x: 9000, y: 3500 };
  V("rect", { x: X0 + (lamp.x - 600) * k, y: Y0 + (lamp.y - 150) * k, width: 1200 * k, height: 300 * k, fill: "#fff6c4", stroke: "#c9b44a" }, s); txt(s, X0 + lamp.x * k, Y0 + lamp.y * k - 10, "Đèn", { anchor: "middle", fs: 10 });
  V("circle", { cx: X0 + fan.x * k, cy: Y0 + fan.y * k, r: 12, fill: "#dfe6ec", stroke: "#607d8b" }, s); txt(s, X0 + fan.x * k, Y0 + fan.y * k + 24, "Quạt hút", { anchor: "middle", fs: 10 });
  cassette(s, X0 + (other.x - 420) * k, Y0 + (other.y - 420) * k, 840 * k, { label: "DL 2" });
  var u = { x: v.x, y: v.y }, w = 840; cassette(s, X0 + (u.x - w / 2) * k, Y0 + (u.y - w / 2) * k, w * k, { label: "DL 1" });
  function line(a, b, d, okk) { V("line", { x1: X0 + a.x * k, y1: Y0 + a.y * k, x2: X0 + b.x * k, y2: Y0 + b.y * k, stroke: okc(okk), "stroke-dasharray": "5 3", "stroke-width": 1.5 }, s); txt(s, X0 + (a.x + b.x) / 2 * k + 4, Y0 + (a.y + b.y) / 2 * k - 4, fmt(d / 1000, 1) + " m", { fs: 10.5, fill: okc(okk), fw: "bold" }); }
  function dist(a, b) { return Math.sqrt(Math.pow(a.x - b.x, 2) + Math.pow(a.y - b.y, 2)); }
  var dW = Math.min(u.x - w / 2, W - u.x - w / 2, u.y - w / 2, H - u.y - w / 2);
  var dL = dist(u, lamp), dF = dist(u, fan), dO = dist(u, other);
  v._dW = dW; v._dL = dL; v._dF = dF; v._dO = dO;
  line(u, lamp, dL, dL >= 1500); line(u, fan, dF, dF >= 2000); line(u, other, dO, dO >= 4000);
  var wall = u.x - w / 2 === dW ? [{ x: 0, y: u.y }, { x: u.x - w / 2, y: u.y }] : W - u.x - w / 2 === dW ? [{ x: u.x + w / 2, y: u.y }, { x: W, y: u.y }] : u.y - w / 2 === dW ? [{ x: u.x, y: 0 }, { x: u.x, y: u.y - w / 2 }] : [{ x: u.x, y: u.y + w / 2 }, { x: u.x, y: H }];
  dim(s, X0 + wall[0].x * k, Y0 + wall[0].y * k, X0 + wall[1].x * k, Y0 + wall[1].y * k, fmt(dW / 1000, 2) + " m", okc(dW >= 1500), 0);
  txt(s, 320, 412, "Khoảng cách: tới tường gần nhất " + fmt(dW / 1000, 2) + " m · đèn " + fmt(dL / 1000, 1) + " m · quạt hút " + fmt(dF / 1000, 1) + " m · dàn lạnh khác " + fmt(dO / 1000, 1) + " m", { anchor: "middle", fs: 11 });
}
/* Mặt cắt treo dàn lạnh cassette: sàn bê tông – ty treo – đai ốc kép – dàn lạnh – trần thạch cao.
   v.dev: độ lệch (mm) của mặt đáy dàn lạnh so với vị trí của dụng cụ dẫn hướng (+ thấp hơn, − cao hơn); v.tilt: độ nghiêng */
function sceneHang(s, v, st) {
  bg(s, "#f4f7f9");
  V("rect", { x: 20, y: 20, width: 600, height: 34, fill: "url(#hatch)", stroke: C.line }, s); txt(s, 30, 16, "Sàn bê tông (trần kết cấu)", { fs: 11 });
  var dev = v.dev || 0, tilt = v.tilt || 0, ceilY = 300, ux = 190, uw = 260, uh = 120, uy = ceilY - uh + dev * 1.2;
  var g = V("g", { transform: "rotate(" + tilt * 3 + ",320," + (uy + uh / 2) + ")" }, s);
  [ux + 20, ux + uw - 20].forEach(function (rx) { V("line", { x1: rx, y1: 54, x2: rx, y2: uy + 30, stroke: "#5f6b76", "stroke-width": 4 }, s);
    V("rect", { x: rx - 12, y: uy + 2, width: 24, height: 8, fill: "#9aa5ae" }, g); V("rect", { x: rx - 9, y: uy - 8, width: 18, height: 8, fill: "#455a64" }, g); V("rect", { x: rx - 9, y: uy + 12, width: 18, height: 8, fill: "#455a64" }, g); V("rect", { x: rx - 9, y: uy + 20, width: 18, height: 6, fill: "#37474f" }, g); });
  V("rect", { x: ux, y: uy + 10, width: uw, height: uh - 10, rx: 4, fill: "#f7f9fb", stroke: "#8f9ba6", "stroke-width": 1.6 }, g); txt(g, ux + uw / 2, uy + 70, "Dàn lạnh cassette", { anchor: "middle", fs: 13, fill: "#53616d" });
  V("rect", { x: 20, y: ceilY, width: ux - 25, height: 12, fill: "#e0e0e0", stroke: "#9e9e9e" }, s); V("rect", { x: ux + uw + 5, y: ceilY, width: 615 - ux - uw, height: 12, fill: "#e0e0e0", stroke: "#9e9e9e" }, s);
  txt(s, 30, ceilY + 28, "Trần thạch cao", { fs: 11 });
  var my = uy + uh + 12; V("rect", { x: ux - 22, y: Math.max(ceilY + 12, my), width: uw + 44, height: 10, fill: "#fff", stroke: "#8f9ba6" }, g);
  if (dev > 2) { V("rect", { x: ux - 22, y: ceilY + 12, width: uw + 44, height: Math.max(1, my - ceilY - 12), fill: "#ffcdd2", opacity: .7 }, s); if (SIM.mode === "learn") txt(s, 320, 350, "Khe hở giữa mặt nạ và trần → gió nóng lọt vào phòng, đọng sương", { anchor: "middle", fs: 12, fill: C.bad }); }
  if (dev < -2 && SIM.mode === "learn") txt(s, 320, 350, "Dàn lạnh quá cao → mặt nạ không ép kín, rò gió", { anchor: "middle", fs: 12, fill: C.bad });
  if (Math.abs(tilt) > .2 && SIM.mode === "learn") txt(s, 320, 372, "Dàn lạnh nghiêng → nước ngưng tràn khay, rò nước", { anchor: "middle", fs: 12, fill: C.bad });
  V("rect", { x: 270, y: uy - 18, width: 100, height: 14, rx: 4, fill: "#ffd84d", stroke: "#a88a00" }, s); V("ellipse", { cx: 320 + Math.max(-12, Math.min(12, tilt * 6)), cy: uy - 11, rx: 5, ry: 4, fill: "#fff", stroke: "#4d6a12" }, s);
  txt(s, 320, 398, "Lệch so với dụng cụ dẫn hướng lắp đặt: " + (dev > 0 ? "+" : "") + fmt(dev) + " mm · nghiêng " + fmt(tilt, 1) + "°", { anchor: "middle", fs: 12, fw: "bold", fill: SIM.mode === "learn" ? (Math.abs(dev) <= 2 && Math.abs(tilt) <= .2 ? C.ok : "#6b4b00") : "#24313d" });
}
/* Dàn nóng SkyAir – mặt bằng */
function sceneOutdoorSA(s, v) {
  bg(s, "#eef3f6"); var k = .3, X0 = 90, Yw = 60;
  txt(s, 320, 22, "MẶT BẰNG ĐẶT DÀN NÓNG RZF71 (nhìn từ trên xuống)", { anchor: "middle", fs: 12, fw: "bold" });
  V("rect", { x: X0 - 10, y: Yw - 14, width: 480, height: 14, fill: "url(#hatch)", stroke: C.line }, s); txt(s, X0 + 230, Yw - 18, "Tường (mặt hút phía sau)", { anchor: "middle", fs: 11 });
  V("rect", { x: X0 - 10, y: Yw, width: 10, height: 340, fill: "url(#hatch)", stroke: C.line }, s);
  var uw = 940, ud = 320, ux = X0 + v.side * k, uy = Yw + v.back * k;
  V("rect", { x: ux, y: uy, width: uw * k, height: ud * k, fill: "#f7f8f9", stroke: C.unitL, "stroke-width": 2 }, s);
  V("circle", { cx: ux + uw * k * .38, cy: uy + ud * k / 2, r: ud * k * .4, fill: "#e3e8ec", stroke: "#a6b2bc" }, s); txt(s, ux + uw * k / 2, uy + ud * k + 14, "Dàn nóng", { anchor: "middle", fs: 11 });
  dim(s, ux + uw * k * .75, Yw, ux + uw * k * .75, uy, fmt(v.back) + " mm", okc(v.back >= 250), 0);
  dim(s, X0, uy + ud * k / 2, ux, uy + ud * k / 2, fmt(v.side) + " mm", okc(v.side >= 200), 0);
  var fy = Math.min(395, uy + ud * k + v.front * k);
  V("rect", { x: X0 - 10, y: fy, width: 480, height: 10, fill: "#c9bfae", stroke: C.line }, s);
  dim(s, ux + uw * k * .25, uy + ud * k, ux + uw * k * .25, fy, fmt(v.front) + " mm", okc(v.front >= 1000), 0);
  txt(s, X0 + 230, Math.min(412, fy + 22), "Vật cản phía trước (mặt thổi)", { anchor: "middle", fs: 11 });
}
/* Ống nước ngưng dàn lạnh cassette có bơm */
function sceneDrain(s, v) {
  bg(s, "#f4f7f9"); V("rect", { x: 20, y: 20, width: 600, height: 26, fill: "url(#hatch)", stroke: C.line }, s);
  V("rect", { x: 40, y: 250, width: 150, height: 70, fill: "#f7f9fb", stroke: "#8f9ba6" }, s); txt(s, 115, 290, "Dàn lạnh", { anchor: "middle", fs: 12 });
  V("rect", { x: 20, y: 320, width: 600, height: 10, fill: "#e0e0e0" }, s);
  var k = .25, lift = v.lift, A = v.A, topY = 300 - lift * k; var x0 = 190, x1 = x0 + A * k;
  V("path", { d: "M" + x0 + ",300 L" + x1 + ",300 L" + x1 + "," + topY, stroke: "#90a4ae", "stroke-width": 9, fill: "none" }, s);
  var L = 4000, drop = L * v.slope / 1000; var xe = 610, ye = topY + Math.max(0, drop * .02 * 10);
  V("line", { x1: x1, y1: topY, x2: xe, y2: ye, stroke: v.size === "27" ? "#90a4ae" : "#b0bec5", "stroke-width": v.size === "27" ? 9 : 5 }, s);
  var n = Math.max(1, Math.round((xe - x1) / (v.hang * 1000 * .1))); for (var i = 1; i <= n; i++) { var hx = x1 + (xe - x1) * i / (n + 1); V("line", { x1: hx, y1: 46, x2: hx, y2: topY + (ye - topY) * i / (n + 1), stroke: "#78909c", "stroke-width": 2 }, s); }
  dim(s, x0 - 6, 300, x0 - 6, topY, fmt(lift) + " mm", okc(lift <= 675), -40); dim(s, x0, 340, x1, 340, "A=" + fmt(A), okc(A <= 300), 0);
  txt(s, 400, ye + 26, "Ống PVC D" + v.size + " · độ dốc " + fmt(v.slope, 0) + "/1000 · ty treo " + fmt(v.hang, 1) + " m", { anchor: "middle", fs: 12, fill: SIM.mode === "learn" ? (v.slope >= 10 && v.size === "27" && v.hang >= 1 && v.hang <= 1.5 ? C.ok : C.bad) : "#24313d" });
}
/* Tightfit */
function sceneTight(s, k) {
  bg(s, "#f4f7f9"); var lg = V("linearGradient", { id: "cuT", x1: 0, y1: 0, x2: 0, y2: 1 }, s.querySelector("defs")); V("stop", { offset: 0, "stop-color": "#e7a06a" }, lg); V("stop", { offset: .5, "stop-color": "#c8743a" }, lg); V("stop", { offset: 1, "stop-color": "#8f4a1e" }, lg);
  var ins = k >= 3; V("rect", { x: 40, y: 185, width: ins ? 250 : 200, height: 40, fill: "url(#cuT)", stroke: C.cuD }, s); V("rect", { x: 350, y: 185, width: 250, height: 40, fill: "url(#cuT)", stroke: C.cuD }, s);
  if (k >= 2) { V("line", { x1: ins ? 260 : 200, y1: 180, x2: ins ? 260 : 200, y2: 230, stroke: "#c62828", "stroke-width": 3 }, s); txt(s, ins ? 260 : 200, 172, ins ? "" : "vạch dấu", { anchor: "middle", fs: 10, fill: "#c62828" }); }
  var fx = ins ? 255 : 300; V("rect", { x: fx, y: 170, width: 110, height: 70, rx: 8, fill: "#d9b44a", stroke: "#8a6d12" }, s); V("rect", { x: fx + 40, y: 165, width: 30, height: 80, fill: "#c9a43a", stroke: "#8a6d12" }, s);
  if (k < 4) V("rect", { x: fx + 33, y: 170, width: 6, height: 70, fill: "#1e88e5" }, s);
  if (k >= 6) V("rect", { x: 230, y: 160, width: 160, height: 90, rx: 20, fill: "#37474f", opacity: .85 }, s);
  txt(s, 320, 60, ["Ống chưa cắt", "Đã cắt, loại bỏ gờ trong – ngoài", "Đã đánh dấu chiều sâu chèn bằng thước chuyên dụng", "Đã chèn Tightfit đến khi vạch dấu biến mất", "Đã siết bằng 2 mỏ lết – không còn thấy vạch xanh", "Đã kiểm tra lại vạch dấu bằng thước", "Đã bọc cách nhiệt mối nối"][Math.min(6, k)], { anchor: "middle", fs: 16, fw: "bold", fill: "#0a4f8c" });
  txt(s, 320, 300, "Khớp nối Tightfit (không cần hàn) – vòng đệm nhựa 1, vòng đệm kim loại 2, vòng đệm nhựa 3", { anchor: "middle", fs: 11 });
}
/* Đấu dây SkyAir: dàn nóng L-N-⏚ (1 pha) hoặc L1-L2-L3-N-⏚ (3 pha), 1-2-3-⏚ sang dàn lạnh, P1-P2 điều khiển */
function sceneWireSA(s, v, st) {
  bg(s, "#f4f7f9"); var three = st.phase3;
  function block(x, y, labels, title) { txt(s, x + labels.length * 23, y - 10, title, { anchor: "middle", fs: 11.5, fw: "bold" }); labels.forEach(function (l, i) { V("rect", { x: x + i * 46, y: y, width: 40, height: 38, rx: 4, fill: "#2e3338" }, s); V("circle", { cx: x + i * 46 + 20, cy: y + 13, r: 7, fill: "#c9cfd4" }, s); txt(s, x + i * 46 + 20, y + 33, l, { anchor: "middle", fill: "#fff", fs: 10.5, fw: "bold" }); }); }
  var OUT = three ? ["L1", "L2", "L3", "N", "1", "2", "3", "⏚"] : ["L", "N", "1", "2", "3", "⏚"], IN = ["1", "2", "3", "⏚", "P1", "P2"];
  block(20, 70, OUT, "Cầu đấu DÀN NÓNG RZF71 (" + (three ? "3 pha 380 V" : "1 pha 220 V") + ")"); block(330, 220, IN, "Cầu đấu DÀN LẠNH (X1M – X2M)");
  V("rect", { x: 480, y: 340, width: 120, height: 60, rx: 8, fill: "#eceff1", stroke: "#78909c" }, s); txt(s, 540, 375, "Điều khiển có dây", { anchor: "middle", fs: 11 });
  var cols = { "L": "#7a4a1f", "L1": "#7a4a1f", "L2": "#222", "L3": "#757575", "N": "#1e5bd6", "1": "#7a4a1f", "2": "#1e5bd6", "3": "#222", "⏚": "#7cb342", "P1": "#e53935", "P2": "#fb8c00" };
  (v.map || []).forEach(function (m) { var a = OUT.indexOf(m[0]), b = IN.indexOf(m[1]); if (a < 0 || b < 0) return; V("path", { d: "M" + (40 + a * 46) + ",108 C" + (40 + a * 46) + ",180 " + (350 + b * 46) + ",160 " + (350 + b * 46) + ",220", stroke: cols[m[0]] || "#555", "stroke-width": 4, fill: "none" }, s); });
  if (v.rc === "P1P2") { V("path", { d: "M510,340 L" + (350 + 4 * 46) + ",258", stroke: "#e53935", "stroke-width": 3, fill: "none" }, s); V("path", { d: "M570,340 L" + (350 + 5 * 46) + ",258", stroke: "#fb8c00", "stroke-width": 3, fill: "none" }, s); }
  else if (v.rc === "123") V("path", { d: "M540,340 L" + (350 + 2 * 46) + ",258", stroke: "#e53935", "stroke-width": 3, fill: "none", "stroke-dasharray": "6 3" }, s);
  txt(s, 20, 30, "Nguồn cấp từ áptômát → dàn nóng; dây liên kết dàn nóng → dàn lạnh; điều khiển có dây → P1 P2 dàn lạnh", { fs: 11 });
}
/* Đồng hồ MPa cho thử kín nitơ – hút chân không */
function dialMPa(p, x, y, r, val, lbl, col, max) {
  V("circle", { cx: x, cy: y, r: r, fill: "#fff", stroke: col, "stroke-width": 6 }, p);
  var a0 = -225, a1 = 45; function ang(v) { var f = v < 0 ? (v + .1) / .1 * .12 : .12 + v / max * .88; return (a0 + (a1 - a0) * Math.max(0, Math.min(1, f))) * Math.PI / 180; }
  for (var t = 0; t <= max; t += max / 10) { var a = ang(t); V("line", { x1: x + Math.cos(a) * (r - 4), y1: y + Math.sin(a) * (r - 4), x2: x + Math.cos(a) * (r - 12), y2: y + Math.sin(a) * (r - 12), stroke: "#333" }, p); if (Math.round(t * 10) % Math.round(max * 2) === 0) txt(p, x + Math.cos(a) * (r - 22), y + Math.sin(a) * (r - 22) + 4, fmt(t, 0), { anchor: "middle", fs: 8 }); }
  V("path", { d: "M" + (x + Math.cos(ang(-.1)) * (r - 8)) + "," + (y + Math.sin(ang(-.1)) * (r - 8)) + " A" + (r - 8) + "," + (r - 8) + " 0 0 1 " + (x + Math.cos(ang(0)) * (r - 8)) + "," + (y + Math.sin(ang(0)) * (r - 8)), stroke: "#1e5bd6", "stroke-width": 5, fill: "none" }, p);
  var a2 = ang(val); V("line", { x1: x, y1: y, x2: x + Math.cos(a2) * (r - 10), y2: y + Math.sin(a2) * (r - 10), stroke: "#c5221f", "stroke-width": 3 }, p); V("circle", { cx: x, cy: y, r: 5, fill: "#333" }, p);
  txt(p, x, y + r * .5, lbl, { anchor: "middle", fs: 10, fw: "bold" }); txt(p, x, y + r * .5 + 12, "MPa", { anchor: "middle", fs: 9 });
}
