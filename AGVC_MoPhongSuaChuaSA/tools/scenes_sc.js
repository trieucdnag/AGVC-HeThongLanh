/* Hình vẽ SVG cho mô phỏng sửa chữa máy SkyAir: chu trình – đồng hồ ga – thông số, sự cố A3 (bơm nước, phao, PCB), sự cố E4,
   PCB dàn nóng (H1P – H7P, BS1 – BS4, DS1), bảng tra áp suất bão hòa R410A. */
"use strict";
var SAT = window.SAT_SC;
function psat(T, kind) { var P = SAT[kind || "dew"], X = SAT.T; if (T <= X[0]) return P[0]; for (var i = 1; i < X.length; i++) if (T <= X[i]) return P[i - 1] + (P[i] - P[i - 1]) * (T - X[i - 1]) / (X[i] - X[i - 1]); return P[P.length - 1]; }
function tsat(p, kind) { var P = SAT[kind || "dew"], X = SAT.T; if (p <= P[0]) return X[0]; for (var i = 1; i < P.length; i++) if (p <= P[i]) return X[i - 1] + (X[i] - X[i - 1]) * (p - P[i - 1]) / (P[i] - P[i - 1]); return X[X.length - 1]; }
/* Bảng tra rút gọn cho người học (HTML) */
function satTableHTML() {
  var r = "<details class='box2' style='margin:8px 0'><summary>📋 Bảng tra áp suất – nhiệt độ bão hòa R410A (áp suất đồng hồ)</summary><table class='mtab'><tr><td><b>°C</b></td><td><b>Hơi bão hòa (MPa)</b></td><td><b>Lỏng sôi (MPa)</b></td><td><b>°C</b></td><td><b>Hơi bão hòa</b></td><td><b>Lỏng sôi</b></td></tr>";
  var L = []; for (var t = -10; t <= 64; t += 2) L.push(t); var h = Math.ceil(L.length / 2);
  for (var i = 0; i < h; i++) { var a = L[i], b = L[i + h]; r += "<tr><td>" + a + "</td><td>" + fmt(psat(a, "dew"), 3) + "</td><td>" + fmt(psat(a, "bub"), 3) + "</td>" + (b !== undefined ? "<td>" + b + "</td><td>" + fmt(psat(b, "dew"), 3) + "</td><td>" + fmt(psat(b, "bub"), 3) + "</td>" : "<td></td><td></td><td></td>") + "</tr>"; }
  return r + "</table><p class='note'>T<sub>e</sub> tra theo cột hơi bão hòa từ áp suất thấp; T<sub>c</sub> tra theo cột lỏng sôi từ áp suất cao. Nội suy tuyến tính giữa hai dòng.</p></details>";
}
/* Chu trình + đồng hồ ga + đồng hồ nhiệt. st.rd: số liệu; show: "stop" | "run" | "none" */
function sceneCycle(s, st, show) {
  bg(s, "#f4f7f9"); var r = st.rd || {};
  txt(s, 320, 20, "MÁY SKYAIR INVERTER R410A – CASSETTE + DÀN NÓNG", { anchor: "middle", fs: 12, fw: "bold", fill: "#0a4f8c" });
  // dàn lạnh
  V("rect", { x: 225, y: 34, width: 120, height: 62, rx: 8, fill: "#fff", stroke: "#78909c", "stroke-width": 1.6 }, s); txt(s, 285, 56, "Dàn lạnh", { anchor: "middle", fs: 11, fw: "bold" });
  for (var x = 238; x < 334; x += 8) V("line", { x1: x, y1: 64, x2: x, y2: 86, stroke: "#90a4ae" }, s);
  // dàn nóng
  V("rect", { x: 225, y: 118, width: 120, height: 92, rx: 6, fill: "#fff", stroke: "#78909c", "stroke-width": 1.6 }, s); txt(s, 285, 134, "Dàn nóng", { anchor: "middle", fs: 11, fw: "bold" });
  V("circle", { cx: 255, cy: 172, r: 20, fill: "#e3e8ec", stroke: "#90a4ae" }, s); txt(s, 255, 176, "MN", { anchor: "middle", fs: 10 });
  V("circle", { cx: 312, cy: 172, r: 24, fill: "none", stroke: "#90a4ae" }, s); txt(s, 312, 176, "Quạt", { anchor: "middle", fs: 9 });
  V("line", { x1: 238, y1: 96, x2: 238, y2: 118, stroke: C.cu, "stroke-width": 4 }, s); V("line", { x1: 332, y1: 96, x2: 332, y2: 118, stroke: C.cu, "stroke-width": 2.5 }, s);
  txt(s, 232, 112, "hơi", { anchor: "end", fs: 9 }); txt(s, 338, 112, "lỏng", { fs: 9 });
  // đồng hồ ga
  var on = show === "run" || show === "stop";
  V("line", { x1: 238, y1: 210, x2: 238, y2: 238, stroke: "#1e5bd6", "stroke-width": 2, "stroke-dasharray": on ? "" : "4 3" }, s);
  V("rect", { x: 220, y: 238, width: 130, height: 16, rx: 4, fill: "#cfd8dc", stroke: "#78909c" }, s);
  var pe = show === "run" ? r.pe : (show === "stop" ? r.pstop : 0), pc = show === "run" ? r.pc : (show === "stop" ? r.pstop : 0);
  dialMPa(s, 228, 310, 46, on ? pe : 0, "Thấp áp", "#1e5bd6", 2);
  dialMPa(s, 346, 310, 46, on ? pc : 0, "Cao áp", "#c5221f", 5);
  if (!on) txt(s, 287, 378, "(chưa kết nối đồng hồ ga)", { anchor: "middle", fs: 10, fill: "#90a4ae" });
  else { txt(s, 228, 374, fmt(pe, 2) + " MPa", { anchor: "middle", fs: 11, fw: "bold", fill: "#1e5bd6" }); txt(s, 346, 374, fmt(pc, 2) + " MPa", { anchor: "middle", fs: 11, fw: "bold", fill: "#c5221f" }); }
  // đồng hồ nhiệt / điện
  var L = show === "run" ? [["Gió vào dàn lạnh", fmt(r.ti, 1) + " °C"], ["Gió ra dàn lạnh (TB 4 điểm)", fmt(r.tio, 1) + " °C"], ["Điện áp nguồn", fmt(r.v, 0) + " V"], ["Dòng máy nén / định mức", fmt(r.i, 1) + " A / " + fmt(r.inom, 1) + " A"]]
    : [["Gió vào dàn lạnh", "–"], ["Gió ra dàn lạnh", "–"], ["Điện áp nguồn", show === "stop" ? fmt(r.v0, 0) + " V" : "–"], ["Dòng máy nén", "–"]];
  L.forEach(function (p, i) { instBox(s, 12, 34 + i * 46, p[0], p[1]); });
  var R = show === "run" ? [["Không khí ngoài trời", fmt(r.to, 1) + " °C"], ["Gió ra dàn nóng", fmt(r.tdo, 1) + " °C"], ["Ống đẩy T_d", fmt(r.td, 1) + " °C"], ["Ống hút T_s", fmt(r.ts, 1) + " °C"], ["Trước van tiết lưu (lỏng)", fmt(r.tl, 1) + " °C"]]
    : [["Không khí ngoài trời", show === "none" ? "–" : fmt(r.to, 1) + " °C"], ["Gió ra dàn nóng", "–"], ["Ống đẩy T_d", "–"], ["Ống hút T_s", "–"], ["Trước van tiết lưu", "–"]];
  R.forEach(function (p, i) { instBox(s, 438, 34 + i * 46, p[0], p[1]); });
  txt(s, 533, 280, show === "stop" ? "Máy đang DỪNG (áp suất cân bằng)" : show === "run" ? "Máy chạy LÀM LẠNH ổn định" : "", { anchor: "middle", fs: 11, fw: "bold", fill: show === "run" ? C.ok : "#5f6b76" });
}
/* Sự cố A3: dàn lạnh cassette (mặt cắt) + PCB dàn lạnh + đồng hồ đo. st.a3 = {level, pump, float, x15, x25, meter, tarp:[], emg} */
function sceneA3(s, st) {
  bg(s, "#f4f7f9"); var a = st.a3 || {};
  V("rect", { x: 0, y: 0, width: 640, height: 30, fill: "url(#hatch)", stroke: C.line }, s);
  V("line", { x1: 0, y1: 250, x2: 420, y2: 250, stroke: "#8d6e63", "stroke-width": 4 }, s); txt(s, 6, 244, "Trần", { fs: 10 });
  V("rect", { x: 40, y: 60, width: 360, height: 190, fill: "#eceff1", stroke: "#78909c", "stroke-width": 2 }, s);
  V("rect", { x: 60, y: 80, width: 24, height: 110, fill: "#90a4ae", stroke: "#546e7a" }, s); V("rect", { x: 356, y: 80, width: 24, height: 110, fill: "#90a4ae", stroke: "#546e7a" }, s);
  txt(s, 220, 100, "Dàn trao đổi nhiệt", { anchor: "middle", fs: 10 });
  // máng nước
  V("path", { d: "M54,200 L54,236 L386,236 L386,200", fill: "none", stroke: "#455a64", "stroke-width": 3 }, s);
  var lv = Math.max(0, Math.min(1, a.level || 0)), wy = 236 - lv * 34;
  if (lv > 0) V("rect", { x: 56, y: wy, width: 328, height: 236 - wy, fill: lv > .75 ? "#64b5f6" : "#bbdefb", opacity: .9 }, s);
  txt(s, 220, 232, "Máng nước ngưng", { anchor: "middle", fs: 9.5, fill: "#37474f" });
  // phao
  var fy = 236 - Math.max(.15, lv) * 34; V("line", { x1: 150, y1: 140, x2: 150, y2: fy, stroke: "#455a64", "stroke-width": 2 }, s);
  V("rect", { x: 140, y: fy - 8, width: 20, height: 14, rx: 4, fill: a.floatBad ? "#ef9a9a" : "#fff59d", stroke: "#827717" }, s); txt(s, 150, 132, "Phao (X15A)", { anchor: "middle", fs: 9.5 });
  // bơm
  V("rect", { x: 250, y: 150, width: 46, height: 40, rx: 5, fill: a.pumpRun ? "#c8e6c9" : "#fff", stroke: "#2e7d32" }, s); txt(s, 273, 168, "Bơm", { anchor: "middle", fs: 10 }); txt(s, 273, 182, "X25A", { anchor: "middle", fs: 9 });
  V("line", { x1: 273, y1: 190, x2: 273, y2: 230, stroke: "#2e7d32", "stroke-width": 3 }, s);
  // ống thoát
  var bad = a.pipeBad && a.reveal; V("path", { d: "M296,166 L410,166 L410,90 L430,90 " + (bad ? "L520,104 L600,96" : "L520,98 L600,106"), fill: "none", stroke: bad ? C.bad : "#607d8b", "stroke-width": 5 }, s);
  txt(s, 520, 84, bad ? "Ống thoát ngược dốc / tắc!" : "Ống nước ngưng (dốc ≥ 1/100)", { anchor: "middle", fs: 10, fill: bad ? C.bad : "#37474f", fw: bad ? "bold" : "normal" });
  // PCB
  V("rect", { x: 440, y: 130, width: 180, height: 110, rx: 6, fill: "#1b5e20", stroke: "#0b3d0f" }, s); txt(s, 530, 148, "PCB dàn lạnh A1P", { anchor: "middle", fs: 10, fill: "#fff", fw: "bold" });
  [["X15A", a.x15 !== false, 455], ["X25A", a.x25 !== false, 535]].forEach(function (c) { V("rect", { x: c[2], y: 160, width: 60, height: 24, rx: 3, fill: c[1] ? "#fff" : "#ffcdd2", stroke: "#cfd8dc" }, s); txt(s, c[2] + 30, 176, c[0] + (c[1] ? "" : " ✗"), { anchor: "middle", fs: 10 }); });
  txt(s, 530, 206, a.emg ? "SS1 = EMG (chạy khẩn cấp)" : "SS1 = NORM", { anchor: "middle", fs: 9.5, fill: "#fff" });
  txt(s, 530, 224, a.err ? "Remote: " + a.err : "", { anchor: "middle", fs: 10, fill: "#ffeb3b", fw: "bold" });
  // đồng hồ đo
  V("rect", { x: 440, y: 260, width: 180, height: 60, rx: 8, fill: "#ffca28", stroke: "#a1887f" }, s); V("rect", { x: 452, y: 270, width: 156, height: 28, rx: 3, fill: "#c5e1a5" }, s);
  txt(s, 530, 290, a.meter || "– – –", { anchor: "middle", fs: 13, fw: "bold", extra: { "font-family": "monospace" } }); txt(s, 530, 312, "Đồng hồ đo điện", { anchor: "middle", fs: 9 });
  // bạt
  V("rect", { x: 20, y: 330, width: 400, height: 76, rx: 6, fill: "#cfd8dc", stroke: "#90a4ae" }, s); txt(s, 30, 346, "Bạt trải sàn:", { fs: 10, fw: "bold" });
  (a.tarp || []).forEach(function (t, i) { V("rect", { x: 30 + (i % 3) * 130, y: 352 + Math.floor(i / 3) * 26, width: 122, height: 22, rx: 4, fill: "#fff", stroke: "#78909c" }, s); txt(s, 36 + (i % 3) * 130, 367 + Math.floor(i / 3) * 26, t, { fs: 9.5 }); });
  if (a.helmet) txt(s, 470, 380, "⛑️ Mũ bảo hộ ✔", { fs: 13 });
}
/* Sự cố E4: sơ đồ mạch ga rút gọn. st.e4 = {vLiq, vGas, r3t, pe, meter, reveal, cause} */
function sceneE4(s, st) {
  bg(s, "#f4f7f9"); var e = st.e4 || {};
  txt(s, 320, 20, "MẠCH GA – SỰ CỐ E4 (ÁP SUẤT THẤP BẤT THƯỜNG)", { anchor: "middle", fs: 12, fw: "bold", fill: "#0a4f8c" });
  V("rect", { x: 30, y: 50, width: 170, height: 120, rx: 8, fill: "#fff", stroke: "#78909c", "stroke-width": 1.6 }, s); txt(s, 115, 70, "Dàn lạnh", { anchor: "middle", fs: 11, fw: "bold" });
  for (var x = 50; x < 185; x += 9) V("line", { x1: x, y1: 82, x2: x, y2: 130, stroke: e.dirty && e.reveal ? "#8d6e63" : "#90a4ae" }, s);
  V("circle", { cx: 115, cy: 150, r: 12, fill: "#e3f2fd", stroke: "#1e88e5" }, s); txt(s, 115, 154, "R3T", { anchor: "middle", fs: 8.5 });
  V("rect", { x: 400, y: 50, width: 210, height: 200, rx: 8, fill: "#fff", stroke: "#78909c", "stroke-width": 1.6 }, s); txt(s, 505, 70, "Dàn nóng", { anchor: "middle", fs: 11, fw: "bold" });
  V("circle", { cx: 460, cy: 190, r: 26, fill: "#e3e8ec", stroke: "#90a4ae" }, s); txt(s, 460, 194, "Máy nén", { anchor: "middle", fs: 9 });
  V("rect", { x: 520, y: 170, width: 70, height: 40, rx: 4, fill: "#fff8e1", stroke: "#bcaaa4" }, s); txt(s, 555, 186, "PCB", { anchor: "middle", fs: 9 }); txt(s, 555, 200, e.err || "E4", { anchor: "middle", fs: 11, fw: "bold", fill: C.bad });
  V("rect", { x: 470, y: 90, width: 40, height: 16, rx: 3, fill: e.eevBad && e.reveal ? "#ffcdd2" : "#e8eaf6", stroke: "#5c6bc0" }, s); txt(s, 490, 102, "EEV", { anchor: "middle", fs: 9 });
  V("rect", { x: 530, y: 90, width: 40, height: 16, rx: 3, fill: "#eceff1", stroke: "#78909c" }, s); txt(s, 550, 102, "Phin", { anchor: "middle", fs: 9 });
  // ống lỏng & hơi với van chặn
  V("line", { x1: 200, y1: 80, x2: 400, y2: 80, stroke: C.cu, "stroke-width": 3 }, s); V("line", { x1: 200, y1: 140, x2: 400, y2: 140, stroke: C.cu, "stroke-width": 5 }, s);
  if (e.kink && e.reveal) { V("circle", { cx: 300, cy: 80, r: 10, fill: "none", stroke: C.bad, "stroke-width": 3 }, s); txt(s, 300, 66, "Ống gập", { anchor: "middle", fs: 10, fill: C.bad, fw: "bold" }); }
  [["Van chặn lỏng", 80, e.vLiq !== false], ["Van chặn hơi", 140, e.vGas !== false]].forEach(function (v) { V("rect", { x: 372, y: v[1] - 10, width: 20, height: 20, rx: 3, fill: v[2] ? "#c8e6c9" : "#ffcdd2", stroke: "#455a64" }, s); txt(s, 382, v[1] + 24, v[0] + (v[2] ? " (mở)" : " (ĐÓNG)"), { anchor: "middle", fs: 9, fill: v[2] ? "#2e7d32" : C.bad }); });
  dialMPa(s, 150, 300, 52, e.showP ? e.pe : 0, "Thấp áp", "#1e5bd6", 2);
  if (e.showP) txt(s, 150, 368, fmt(e.pe, 2) + " MPa", { anchor: "middle", fs: 11, fw: "bold", fill: "#1e5bd6" });
  V("rect", { x: 260, y: 270, width: 200, height: 60, rx: 8, fill: "#ffca28", stroke: "#a1887f" }, s); V("rect", { x: 272, y: 280, width: 176, height: 28, rx: 3, fill: "#c5e1a5" }, s);
  txt(s, 360, 300, e.meter || "– – –", { anchor: "middle", fs: 13, fw: "bold", extra: { "font-family": "monospace" } }); txt(s, 360, 322, "Đồng hồ đo điện / nhiệt kế", { anchor: "middle", fs: 9 });
  if (e.note) txt(s, 320, 400, e.note, { anchor: "middle", fs: 11, fill: "#5f6b76" });
}
/* PCB dàn nóng: đèn H1P – H7P, nút BS1 – BS4, công tắc DS1; SS1 dàn lạnh */
function scenePCB(s, o) {
  bg(s, "#f4f7f9"); o = o || {};
  V("rect", { x: 70, y: 40, width: 500, height: 230, rx: 10, fill: "#1b5e20", stroke: "#0b3d0f", "stroke-width": 2 }, s); txt(s, 320, 64, "PCB dàn nóng (A1P)", { anchor: "middle", fs: 13, fill: "#fff", fw: "bold" });
  for (var i = 1; i <= 7; i++) { var st = (o.leds || {})[i]; V("circle", { cx: 120 + (i - 1) * 60, cy: 100, r: 11, fill: st === "on" ? "#ffb300" : st === "bl" ? "#ffe082" : "#455a64", stroke: "#fff" }, s); txt(s, 120 + (i - 1) * 60, 128, "H" + i + "P", { anchor: "middle", fs: 10, fill: "#fff" }); if (st === "bl") txt(s, 120 + (i - 1) * 60, 82, "nháy", { anchor: "middle", fs: 8, fill: "#ffe082" }); }
  ["BS1 MODE", "BS2 SET", "BS3 RETURN", "BS4"].forEach(function (b, j) { var x = 110 + j * 110; V("rect", { x: x, y: 150, width: 90, height: 30, rx: 6, fill: o.press === j + 1 ? "#ffd54f" : "#eceff1", stroke: "#fff" }, s); txt(s, x + 45, 170, b, { anchor: "middle", fs: 10, fw: "bold" }); });
  V("rect", { x: 140, y: 200, width: 150, height: 50, rx: 4, fill: "#c62828" }, s); txt(s, 215, 216, "DS1", { anchor: "middle", fs: 10, fill: "#fff", fw: "bold" });
  txt(s, 215, 236, "1: " + (o.ds11 || "OFF") + "   2: " + (o.ds12 || "HEAT"), { anchor: "middle", fs: 11, fill: "#fff" });
  V("rect", { x: 360, y: 200, width: 170, height: 50, rx: 4, fill: "#0d47a1" }, s); txt(s, 445, 216, "SS1 (PCB dàn lạnh)", { anchor: "middle", fs: 10, fill: "#fff" }); txt(s, 445, 236, o.ss1 || "NORM", { anchor: "middle", fs: 12, fill: "#fff", fw: "bold" });
  if (o.power !== undefined) cbSign(s, 20, 300, !o.power);
  if (o.note) txt(s, 360, 310, o.note, { anchor: "middle", fs: 12, fill: "#0a4f8c", fw: "bold" });
  if (o.valves) { txt(s, 360, 340, "Van chặn lỏng: " + o.valves[0] + "  ·  Van chặn hơi: " + o.valves[1], { anchor: "middle", fs: 11 }); }
  if (o.remote) txt(s, 360, 370, "Remote hiển thị: " + o.remote, { anchor: "middle", fs: 12, fw: "bold", fill: "#c62828" });
}
