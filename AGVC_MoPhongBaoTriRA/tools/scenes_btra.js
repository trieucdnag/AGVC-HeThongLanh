/* Hình vẽ SVG – bảo trì máy điều hòa treo tường Room Air (15 bước Daikin). Dùng chung V, txt, bg, C, cbSign, sceneBoard, instBox. */
"use strict";
/* Dàn lạnh treo tường – mặt đứng. st.rm{filter,panel,pan}, st.cov.pcb, st.plug (đã rút rắc quạt), st.wrap, st.cleanDL, st.washed */
function sceneWallBT(s, k, st) {
  bg(s, "#f3efe6"); var rm = st.rm || {}, cov = st.cov || {}, dirt = st.cleanDL ? 0 : 1;
  V("rect", { x: 0, y: 0, width: 640, height: 300, fill: "#efe9dc" }, s); V("rect", { x: 0, y: 300, width: 640, height: 120, fill: "#d7ccc8" }, s);
  V("rect", { x: 110, y: 50, width: 420, height: 150, rx: 16, fill: "#eceff1", stroke: "#90a4ae", "stroke-width": 2 }, s);
  /* dàn trao đổi nhiệt (thấy khi tháo mặt nạ) */
  if (rm.panel) { V("rect", { x: 130, y: 62, width: 320, height: 92, fill: dirt ? "#8d7b62" : "#90a4ae", stroke: "#546e7a" }, s);
    for (var x = 134; x < 450; x += 7) V("line", { x1: x, y1: 62, x2: x, y2: 154, stroke: "#cfd8dc", "stroke-width": .7 }, s);
    txt(s, 290, 112, "Dàn trao đổi nhiệt" + (dirt ? " (bẩn)" : " (sạch)"), { anchor: "middle", fs: 11, fill: "#fff", fw: "bold" });
    V("rect", { x: 455, y: 62, width: 65, height: 110, fill: "#558b2f", stroke: "#33691e" }, s); txt(s, 487, 100, "PCB", { anchor: "middle", fill: "#fff", fs: 11 });
    if (st.plug) txt(s, 487, 120, "rắc quạt ✂", { anchor: "middle", fill: "#fff", fs: 9 });
    if (cov.pcb) { V("rect", { x: 450, y: 56, width: 76, height: 122, fill: "#42a5f5", opacity: .6 }, s); txt(s, 488, 150, "đã che", { anchor: "middle", fs: 10, fill: "#fff", fw: "bold" }); } }
  /* lồng quạt (thấy khi tháo máng) */
  if (rm.pan) { V("rect", { x: 140, y: 158, width: 300, height: 30, rx: 15, fill: dirt ? "#7d7d7d" : "#cfd8dc", stroke: "#607d8b" }, s); for (var f = 150; f < 440; f += 9) V("line", { x1: f, y1: 160, x2: f + 4, y2: 186, stroke: "#90a4ae" }, s); txt(s, 290, 178, "Lồng quạt", { anchor: "middle", fs: 10 }); }
  else if (rm.panel) { V("rect", { x: 130, y: 156, width: 320, height: 40, rx: 8, fill: "#fafafa", stroke: "#90a4ae" }, s); txt(s, 290, 180, "Máng nước + cánh đảo", { anchor: "middle", fs: 10 }); }
  if (!rm.panel) { V("rect", { x: 110, y: 50, width: 420, height: 150, rx: 16, fill: "#fafafa", stroke: "#90a4ae", "stroke-width": 2 }, s);
    if (!rm.filter) for (var y = 64; y < 150; y += 10) V("line", { x1: 130, y1: y, x2: 510, y2: y, stroke: dirt ? "#bdbdbd" : "#eceff1" }, s);
    V("path", { d: "M130,186 L510,186", stroke: "#b0bec5", "stroke-width": 6 }, s); V("circle", { cx: 500, cy: 70, r: 4, fill: "#2e7d32" }, s); txt(s, 320, 120, "DAIKIN", { anchor: "middle", fs: 16, fw: "bold", fill: "#90a4ae" }); }
  if (st.wrap) { V("path", { d: "M100,60 L90,250 Q320,300 550,250 L540,60 Z", fill: "#455a64", opacity: .35, stroke: "#263238" }, s); V("path", { d: "M300,280 L310,330 L330,330 L340,280", fill: "#263238", opacity: .6 }, s); V("rect", { x: 290, y: 330, width: 60, height: 32, fill: "#1e88e5" }, s); txt(s, 320, 376, "Áo trùm + xô hứng nước", { anchor: "middle", fs: 10 }); }
  V("rect", { x: 20, y: 384, width: 600, height: 34, rx: 6, fill: "#cfd8dc", opacity: .55 }, s);
  var L = [["filter", "Lưới lọc"], ["panel", "Mặt nạ (úp xuống)"], ["pan", "Máng nước, cánh đảo"]], x = 150; txt(s, 26, 405, "Đã tháo:", { fs: 10, fw: "bold" });
  L.forEach(function (p) { if (rm[p[0]]) { var w = st.washed && st.washed[p[0]]; V("rect", { x: x, y: 390, width: 140, height: 22, rx: 4, fill: w ? "#e6f4ea" : "#fff", stroke: "#78909c" }, s); txt(s, x + 70, 405, p[1] + (w ? " ✔" : ""), { anchor: "middle", fs: 10 }); x += 150; } });
  cbSign(s, 10, 220, st.cbOff !== false);
}
/* Xịt dàn lạnh treo tường + quạt */
function sceneSprayRA(s, v) {
  bg(s, "#f4f7f9"); var bent = v.d < 15;
  V("path", { d: "M380,60 L470,60 L470,330 L380,330 Z", fill: "#90a4ae", stroke: "#546e7a" }, s);
  for (var y = 66; y < 330; y += 9) V("path", { d: bent && y > 150 && y < 250 ? "M380," + y + " Q425," + (y + 6) + " 470," + y : "M380," + y + " L470," + y, stroke: "#eceff1", "stroke-width": 1.2, fill: "none" }, s);
  txt(s, 425, 350, v.all === "both" ? "Dàn chính + dàn phụ" : "Chỉ dàn chính", { anchor: "middle", fs: 11 });
  var k = 4.5, nx = 380 - v.d * k, ny = 200 + (v.dir === "up" ? 50 : -50), a = v.ang * Math.PI / 180;
  V("rect", { x: nx - 60, y: ny - 6, width: 60, height: 12, rx: 4, fill: "#37474f", transform: "rotate(" + (-v.ang) + "," + nx + "," + ny + ")" }, s);
  for (var i = -2; i <= 2; i++) V("line", { x1: nx, y1: ny, x2: 380, y2: ny - Math.tan(a) * (380 - nx) + i * 6, stroke: "#29b6f6", "stroke-width": 2, "stroke-dasharray": "4 3" }, s);
  V("line", { x1: 500, y1: v.dir === "up" ? 300 : 100, x2: 500, y2: v.dir === "up" ? 120 : 280, stroke: "#0a6ebd", "stroke-width": 3, "marker-end": "url(#ar)" }, s); txt(s, 510, 200, v.dir === "up" ? "Dưới lên" : "Trên xuống", { fs: 11 });
  dim(s, nx, 380, 380, 380, fmt(v.d) + " cm");
  V("circle", { cx: 560, cy: 330, r: 26, fill: "none", stroke: "#607d8b", "stroke-width": 3 }, s); txt(s, 560, 372, v.fan === "hold" ? "Giữ quạt, quay 1/8 vòng" : "Quạt tự quay theo tia nước", { anchor: "middle", fs: 10, fill: v.fan === "hold" ? C.ok : C.bad });
  txt(s, 20, 40, "Góc lệch so với phương vuông góc: " + fmt(v.ang) + "°", { fs: 12, fw: "bold" });
  if (bent) txt(s, 20, 62, "⚠ Vòi quá gần – xô, dẹp lá nhôm", { fs: 12, fill: C.bad, fw: "bold" });
  if (v.pcb === "no") txt(s, 20, 84, "⚠ Bo mạch dàn lạnh chưa che chắn", { fs: 12, fill: C.bad, fw: "bold" });
}
/* Điều khiển ARC480A47 (FTKC25/35) */
function sceneARC(s, lines, note) {
  bg(s, "#f4f7f9"); V("rect", { x: 230, y: 20, width: 180, height: 380, rx: 40, fill: "#fafafa", stroke: "#b0bec5", "stroke-width": 2 }, s);
  V("rect", { x: 250, y: 46, width: 140, height: 90, rx: 8, fill: "#dfe8d8", stroke: "#9e9e9e" }, s); txt(s, 320, 40, "ARC480A47", { anchor: "middle", fs: 9, fill: "#78909c" });
  lines.forEach(function (l, i) { txt(s, 320, 76 + i * 22, l, { anchor: "middle", fs: i === 0 ? 22 : 12, fw: i === 0 ? "bold" : "normal", extra: { "font-family": "monospace" } }); });
  [["COOL", 270, 160, "#4caf50"], ["OFF", 370, 160, "#ffeb3b"], ["DRY", 270, 190], ["FAN ONLY", 370, 190], ["TEMP ▲▼", 270, 230], ["FAN", 370, 222], ["ECONO", 370, 250], ["POWERFUL", 320, 285], ["ON", 265, 350], ["OFF", 320, 350], ["CANCEL", 375, 350, "#ef9a9a"]].forEach(function (b) {
    V("rect", { x: b[1] - 32, y: b[2] - 12, width: 64, height: 22, rx: 8, fill: b[3] || "#fff", stroke: "#90a4ae" }, s); txt(s, b[1], b[2] + 4, b[0], { anchor: "middle", fs: 9 }); });
  if (note) txt(s, 320, 414, note, { anchor: "middle", fs: 11, fill: "#5f6b76" });
}
