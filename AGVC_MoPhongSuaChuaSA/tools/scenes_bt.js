/* Hình vẽ SVG cho mô phỏng bảo trì máy SkyAir (14 bước Daikin). Dùng chung V, txt, bg, C, cassette, outdoorUnit. */
"use strict";
/* Bảng ghi việc đã làm (clipboard) */
function sceneBoard(s, title, lines, k, opt) {
  opt = opt || {}; bg(s, opt.bg || "#f4f1ea");
  V("rect", { x: 150, y: 18, width: 340, height: 384, rx: 10, fill: "#fff", stroke: "#b0bec5", "stroke-width": 2 }, s);
  V("rect", { x: 270, y: 8, width: 100, height: 22, rx: 6, fill: "#78909c" }, s);
  txt(s, 320, 52, title, { anchor: "middle", fs: 14, fw: "bold", fill: "#0a4f8c" });
  lines.forEach(function (l, i) { var done = i < k, y = 82 + i * Math.min(42, 310 / lines.length);
    V("rect", { x: 170, y: y - 13, width: 16, height: 16, rx: 3, fill: done ? "#e6f4ea" : "#fff", stroke: done ? C.ok : "#b0bec5" }, s);
    if (done) txt(s, 172, y + 1, "✔", { fs: 13, fill: C.ok, fw: "bold" });
    txt(s, 194, y, done ? l : (i === k ? "…" : ""), { fs: 11.5, fill: done ? "#24313d" : "#90a4ae" }); });
  if (opt.icon) txt(s, 70, 220, opt.icon, { anchor: "middle", fs: 64 });
  if (opt.icon2) txt(s, 570, 220, opt.icon2, { anchor: "middle", fs: 64 });
}
/* Biển cảnh báo + CB */
function cbSign(s, x, y, off) {
  V("rect", { x: x, y: y, width: 54, height: 70, rx: 6, fill: "#37474f" }, s); V("rect", { x: x + 17, y: y + 14, width: 20, height: 30, rx: 3, fill: off ? "#c62828" : "#2e7d32" }, s);
  txt(s, x + 27, y + 62, off ? "OFF" : "ON", { anchor: "middle", fill: "#fff", fs: 11, fw: "bold" });
  if (off) { V("polygon", { points: (x + 70) + "," + (y + 60) + " " + (x + 100) + "," + y + " " + (x + 130) + "," + (y + 60), fill: "#ffeb3b", stroke: "#c62828", "stroke-width": 3 }, s); txt(s, x + 100, y + 50, "⚡", { anchor: "middle", fs: 24 }); txt(s, x + 100, y + 78, "CẤM ĐÓNG ĐIỆN", { anchor: "middle", fs: 9, fw: "bold", fill: "#c62828" }); }
}
/* Dàn lạnh cassette – mặt cắt, các bộ phận tháo ra đặt trên bạt. st.rm{grille,panel,pcb,pan,fan}, st.wrap, st.motor, st.dirtyDL, st.cleanDL */
function sceneCassetteBT(s, k, st) {
  bg(s, "#f4f7f9"); var rm = st.rm || {};
  V("rect", { x: 0, y: 0, width: 640, height: 40, fill: "url(#hatch)", stroke: C.line }, s);
  V("line", { x1: 0, y1: 230, x2: 640, y2: 230, stroke: "#8d6e63", "stroke-width": 4 }, s); txt(s, 8, 224, "Trần", { fs: 10 });
  [200, 440].forEach(function (x) { V("line", { x1: x, y1: 40, x2: x, y2: 70, stroke: "#5f6b76", "stroke-width": 4 }, s); });
  V("rect", { x: 170, y: 70, width: 300, height: 160, fill: "#eceff1", stroke: "#78909c", "stroke-width": 2 }, s);
  var dirt = st.cleanDL ? 0 : (st.dirtyDL === undefined ? 1 : st.dirtyDL); var coil = dirt > .5 ? "#7a6a55" : "#90a4ae";
  [[182, 90], [438, 90]].forEach(function (p) { V("rect", { x: p[0], y: p[1], width: 20, height: 120, fill: coil, stroke: "#546e7a" }, s); for (var y = p[1] + 6; y < p[1] + 120; y += 8) V("line", { x1: p[0], y1: y, x2: p[0] + 20, y2: y, stroke: "#cfd8dc", "stroke-width": .8 }, s); });
  V("rect", { x: 300, y: 80, width: 40, height: 34, rx: 4, fill: st.motor ? "#64b5f6" : "#455a64", opacity: st.motor ? .85 : 1 }, s); txt(s, 320, 101, st.motor ? "bọc" : "M", { anchor: "middle", fill: "#fff", fs: 10 });
  if (!rm.fan) { V("ellipse", { cx: 320, cy: 150, rx: 80, ry: 26, fill: dirt > .5 ? "#8d8d8d" : "#cfd8dc", stroke: "#607d8b" }, s); txt(s, 320, 154, "Quạt turbo", { anchor: "middle", fs: 10 }); }
  if (!rm.pan) { V("path", { d: "M176,200 L176,226 L464,226 L464,200 L450,200 L450,214 L190,214 L190,200 Z", fill: "#cfd8dc", stroke: "#78909c" }, s); txt(s, 320, 223, "Máng nước ngưng", { anchor: "middle", fs: 9 }); }
  if (!rm.pcb) { V("rect", { x: 470, y: 150, width: 40, height: 60, fill: "#558b2f", stroke: "#33691e" }, s); txt(s, 490, 185, "PCB", { anchor: "middle", fill: "#fff", fs: 10 }); }
  V("rect", { x: 140, y: 120, width: 30, height: 34, fill: "#b0bec5", stroke: "#78909c" }, s); txt(s, 155, 170, "Bơm", { anchor: "middle", fs: 9 });
  if (!rm.panel) V("rect", { x: 150, y: 230, width: 340, height: 14, fill: "#fafafa", stroke: "#90a4ae" }, s);
  if (!rm.grille && !rm.panel) V("rect", { x: 250, y: 244, width: 140, height: 8, fill: dirt > .5 ? "#9e9e9e" : "#e0e0e0", stroke: "#90a4ae" }, s);
  if (st.wrap) { V("path", { d: "M150,232 L140,330 Q320,370 500,330 L490,232 Z", fill: "#64b5f6", opacity: .35, stroke: "#1e88e5" }, s); V("rect", { x: 290, y: 340, width: 60, height: 40, fill: "#1e88e5" }, s); txt(s, 320, 395, "Áo trùm + xô hứng nước", { anchor: "middle", fs: 10 }); }
  V("rect", { x: 20, y: 360, width: 600, height: 50, rx: 6, fill: "#cfd8dc", opacity: .5 }, s); txt(s, 26, 374, "Bạt lót – các bộ phận đã tháo:", { fs: 10, fw: "bold" });
  var L = [["grille", "Lưới lọc"], ["panel", "Mặt nạ"], ["pcb", "Hộp PCB"], ["pan", "Máng nước"], ["fan", "Quạt"]], x = 30;
  L.forEach(function (p) { if (rm[p[0]]) { V("rect", { x: x, y: 380, width: 100, height: 22, rx: 4, fill: st.washed && st.washed[p[0]] ? "#e6f4ea" : "#fff", stroke: "#78909c" }, s); txt(s, x + 50, 395, p[1] + (st.washed && st.washed[p[0]] ? " ✔" : ""), { anchor: "middle", fs: 10 }); x += 110; } });
  cbSign(s, 10, 252, st.cbOff !== false);
}
/* Xịt dàn trao đổi nhiệt dàn lạnh bằng bơm cao áp */
function sceneSprayDL(s, v) {
  bg(s, "#f4f7f9"); var bent = v.d < 10 || v.p > 25, k = 6;
  V("rect", { x: 380, y: 60, width: 60, height: 280, fill: "#90a4ae", stroke: "#546e7a" }, s);
  for (var y = 66; y < 340; y += 9) V("path", { d: bent && y > 150 && y < 260 ? "M380," + y + " Q410," + (y + 6) + " 440," + y : "M380," + y + " L440," + y, stroke: "#eceff1", "stroke-width": 1.2, fill: "none" }, s);
  txt(s, 410, 360, "Dàn trao đổi nhiệt", { anchor: "middle", fs: 11 });
  var nx = 380 - v.d * k, ny = 200 + (v.dir === "up" ? 50 : -50), a = v.ang * Math.PI / 180;
  V("rect", { x: nx - 70, y: ny - 6, width: 70, height: 12, rx: 4, fill: "#37474f", transform: "rotate(" + (-v.ang) + "," + nx + "," + ny + ")" }, s);
  for (var i = -2; i <= 2; i++) V("line", { x1: nx, y1: ny, x2: 380, y2: ny - Math.tan(a) * (380 - nx) + i * 6, stroke: "#29b6f6", "stroke-width": 2, "stroke-dasharray": "4 3" }, s);
  V("line", { x1: 470, y1: v.dir === "up" ? 300 : 100, x2: 470, y2: v.dir === "up" ? 120 : 280, stroke: "#0a6ebd", "stroke-width": 3, "marker-end": "url(#ar)" }, s); txt(s, 480, 200, v.dir === "up" ? "Dưới lên" : "Trên xuống", { fs: 11 });
  dim(s, nx, 380, 380, 380, fmt(v.d) + " cm");
  txt(s, 20, 40, "Áp lực bơm: " + fmt(v.p) + " kgf/cm² · Góc lệch so với phương vuông góc: " + fmt(v.ang) + "°", { fs: 12, fw: "bold" });
  if (bent) txt(s, 20, 62, "⚠ Lá nhôm bị xô, dẹp", { fs: 12, fill: C.bad, fw: "bold" });
  if (v.cover === "no") txt(s, 20, 84, "⚠ Không che chắn – nước bắn ướt trần, PCB", { fs: 12, fill: C.bad, fw: "bold" });
}
/* Dàn nóng – mở vỏ, các khu vực che chắn. st.dn{top,guard,front,fan}, st.cov{pcb,comp,motor} */
function sceneOutdoorBT(s, k, st, title) {
  bg(s, "#eef3f6"); var o = st.dn || {}, c = st.cov || {}, dirt = st.cleanDN ? 0 : 1;
  V("rect", { x: 0, y: 380, width: 640, height: 40, fill: "#d7ccc8" }, s);
  V("rect", { x: 120, y: 120, width: 400, height: 260, fill: "none", stroke: "#90a4ae", "stroke-dasharray": "5 4" }, s);
  V("path", { d: "M130,130 L130,370 L370,370", stroke: dirt ? "#8d7b62" : "#90a4ae", "stroke-width": 16, fill: "none" }, s); txt(s, 150, 362, "Dàn ngưng" + (dirt ? " (bẩn)" : " (sạch)"), { fs: 10, fill: "#fff" });
  V("rect", { x: 380, y: 130, width: 130, height: 240, fill: "#fff3e0", stroke: "#ff9800" }, s); txt(s, 445, 200, "Máy nén", { anchor: "middle", fs: 11 }); txt(s, 445, 150, "Bo mạch", { anchor: "middle", fs: 11 });
  V("circle", { cx: 445, cy: 240, r: 30, fill: "#90a4ae" }, s); V("rect", { x: 405, y: 140, width: 80, height: 22, fill: "#558b2f" }, s);
  if (c.pcb) V("rect", { x: 398, y: 132, width: 94, height: 38, fill: "#42a5f5", opacity: .55 }, s);
  if (c.comp) V("rect", { x: 405, y: 205, width: 80, height: 72, fill: "#42a5f5", opacity: .55 }, s);
  V("rect", { x: 240, y: 230, width: 40, height: 40, fill: c.motor ? "#42a5f5" : "#455a64" }, s); txt(s, 260, 254, c.motor ? "bọc" : "M", { anchor: "middle", fill: "#fff", fs: 10 });
  if (!o.fan) { V("circle", { cx: 260, cy: 250, r: 90, fill: "none", stroke: "#78909c", "stroke-width": 3 }, s); for (var i = 0; i < 3; i++) V("ellipse", { cx: 260 + 50 * Math.cos(i * 2.1), cy: 250 + 50 * Math.sin(i * 2.1), rx: 38, ry: 14, fill: "#b0bec5", transform: "rotate(" + (i * 120) + "," + (260 + 50 * Math.cos(i * 2.1)) + "," + (250 + 50 * Math.sin(i * 2.1)) + ")" }, s); }
  if (!o.front) { V("rect", { x: 120, y: 120, width: 400, height: 260, fill: "#f7f9fb", stroke: "#78909c", "stroke-width": 2, opacity: .92 }, s); if (!o.guard) { V("circle", { cx: 260, cy: 250, r: 95, fill: "none", stroke: "#546e7a", "stroke-width": 3 }, s); for (var r = 20; r < 95; r += 15) V("circle", { cx: 260, cy: 250, r: r, fill: "none", stroke: "#90a4ae" }, s); } }
  if (!o.top) V("rect", { x: 112, y: 108, width: 416, height: 14, fill: "#cfd8dc", stroke: "#78909c" }, s);
  txt(s, 340, 40, title || ["Dàn nóng RZF71 – trước khi tháo", "Đã kiểm tra không còn điện", "Đã che chắn khu vực", "Đã tháo nắp trên", "Đã tháo nắp che cánh quạt", "Đã tháo vỏ trước", "Đã đánh dấu, tháo quạt dàn nóng", "Đã che chắn bo mạch", "Đã che chắn máy nén", "Đã che chắn motor quạt"][Math.min(9, k)], { anchor: "middle", fs: 15, fw: "bold", fill: "#0a4f8c" });
  cbSign(s, 20, 20, true);
}
/* Xịt dàn nóng */
function sceneSprayDN(s, v) {
  bg(s, "#eef3f6"); var bent = v.p > 600 || v.d < 1.5;
  V("rect", { x: 420, y: 70, width: 40, height: 270, fill: "#90a4ae", stroke: "#546e7a" }, s);
  for (var y = 76; y < 340; y += 9) V("path", { d: bent && y > 160 && y < 250 ? "M420," + y + " Q440," + (y + 6) + " 460," + y : "M420," + y + " L460," + y, stroke: "#eceff1", "stroke-width": 1.2, fill: "none" }, s);
  txt(s, 440, 360, "Dàn micro channel", { anchor: "middle", fs: 11 });
  var nx = 420 - Math.min(v.d, 3) * 110, ny = 200, a = v.ang * Math.PI / 180;
  V("rect", { x: nx - 60, y: ny - 6, width: 60, height: 12, rx: 4, fill: "#37474f", transform: "rotate(" + (-v.ang) + "," + nx + "," + ny + ")" }, s);
  for (var i = -2; i <= 2; i++) V("line", { x1: nx, y1: ny, x2: 420, y2: ny - Math.tan(a) * (420 - nx) + i * 7, stroke: "#29b6f6", "stroke-width": 2, "stroke-dasharray": "4 3" }, s);
  dim(s, nx, 385, 420, 385, fmt(v.d, 1) + " m");
  txt(s, 20, 40, "Áp lực: " + fmt(v.p) + " PSI · Góc lệch: " + fmt(v.ang) + "°", { fs: 12, fw: "bold" });
  txt(s, 500, 120, v.dir === "io" ? "① trong → ngoài" : v.dir === "o" ? "Chỉ ngoài → trong" : v.dir === "i" ? "Chỉ trong → ngoài" : "", { fs: 11 });
  if (v.dir === "io") txt(s, 500, 140, "② ngoài → trong", { fs: 11 });
  if (bent) txt(s, 20, 62, "⚠ Nguy cơ xô lá tản nhiệt, hỏng dàn micro channel", { fs: 12, fill: C.bad, fw: "bold" });
}
/* Điều khiển có dây – màn hình LCD */
function sceneRemote(s, kind, lines, note) {
  bg(s, "#f4f7f9");
  V("rect", { x: 200, y: 40, width: 240, height: 330, rx: 18, fill: "#eceff1", stroke: "#90a4ae", "stroke-width": 2 }, s);
  txt(s, 320, 64, kind, { anchor: "middle", fs: 12, fw: "bold", fill: "#0a4f8c" });
  V("rect", { x: 220, y: 76, width: 200, height: 130, rx: 6, fill: "#c5e1a5", stroke: "#689f38" }, s);
  lines.forEach(function (l, i) { txt(s, 230, 98 + i * 18, l, { fs: 12, extra: { "font-family": "monospace" } }); });
  [["▲", 320, 240], ["▼", 320, 330], ["◀", 270, 285], ["▶", 370, 285], ["↵", 320, 285]].forEach(function (b) { V("circle", { cx: b[1], cy: b[2], r: 18, fill: "#fff", stroke: "#90a4ae" }, s); txt(s, b[1], b[2] + 5, b[0], { anchor: "middle", fs: 14 }); });
  V("rect", { x: 220, y: 340, width: 60, height: 20, rx: 6, fill: "#fff", stroke: "#90a4ae" }, s); txt(s, 250, 354, "Menu", { anchor: "middle", fs: 10 });
  V("rect", { x: 360, y: 340, width: 60, height: 20, rx: 6, fill: "#fff", stroke: "#90a4ae" }, s); txt(s, 390, 354, "Cancel", { anchor: "middle", fs: 10 });
  if (note) txt(s, 320, 400, note, { anchor: "middle", fs: 11, fill: "#5f6b76" });
}
/* Dụng cụ đo – bảng thông số */
function instBox(s, x, y, t, v, col) { V("rect", { x: x, y: y, width: 190, height: 38, rx: 6, fill: "#1f2a33" }, s); txt(s, x + 7, y + 14, t, { fill: "#cfd8dc", fs: 9.5 }); txt(s, x + 7, y + 31, v, { fill: col || "#9ef0b6", fs: 13, fw: "bold" }); }
