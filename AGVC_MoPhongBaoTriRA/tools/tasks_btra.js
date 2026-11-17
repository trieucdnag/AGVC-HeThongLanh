/* Công việc chuyên biệt – bảo trì Room Air: ghi «Bảng đo thông số bảo trì Room Air» (mẫu Daikin) trước / sau bảo trì */
"use strict";
var PSI = 14.223; /* 1 kgf/cm² = 14,223 psi */
var RAUNIT = { vi: "Phòng ngủ tầng 1", dn: ["RKC25TVMV", "D012345"], dl: ["FTKC25TVMV", "E067890"] };
function readRA(st, phase) {
  var d0 = st.dirt, dl = d0 === "dl" || d0 === "both", dn = d0 === "dn" || d0 === "both";
  if (phase !== "truoc") { dl = dl && !!st.leftDL; dn = dn && !!st.leftDN; }
  var d = dl && dn ? "both" : dl ? "dl" : dn ? "dn" : "ok";
  var ti = Math.round(rnd(26.5, 28) * 10) / 10, ta = Math.round(rnd(33, 35) * 10) / 10;
  var dtL = dl ? rnd(14, 16) : dn ? rnd(7.5, 8.5) : rnd(10.5, 12), dtN = dn ? rnd(12.5, 14.5) : rnd(7.5, 9);
  var psi = dl ? rnd(92, 100) : dn ? rnd(138, 145) : rnd(122, 130), Id = 4.0, I = Id * (dn ? rnd(1.1, 1.16) : dl ? rnd(.78, .84) : rnd(.86, .94));
  var R = { ti: ti, to: Math.round((ti - dtL) * 10) / 10, tai: ta, tao: Math.round((ta + dtN) * 10) / 10, psi: Math.round(psi), I: Math.round(I * 10) / 10, Id: Id, U: Math.round(rnd(222, 232)), code: "Không có", kind: d };
  R.kgf = Math.round(R.psi / PSI * 10) / 10; return R;
}
var RAF = [["ti", "Nhiệt độ gió vào – dàn lạnh (°C)", .3, 1], ["to", "Nhiệt độ gió ra – dàn lạnh (°C)", .3, 1], ["tai", "Nhiệt độ gió vào – dàn nóng (°C)", .3, 1], ["tao", "Nhiệt độ gió ra – dàn nóng (°C)", .3, 1],
  ["kgf", "Áp suất đường về (kgf/cm²)", .25, 1], ["I", "Dòng điện hoạt động (A)", .2, 1], ["U", "Điện áp (V)", 1.5, 0]];
T.measureRA = function (o) {
  return { title: o.title, hint: o.hint, crit: o.crit, run: function (panel, stage, done) {
    var st = SIM.st, sau = o.phase !== "truoc", R = readRA(st, o.phase); st.read = R; if (sau) st.after = R; else st.before = R;
    bg(stage, "#f4f7f9"); V("rect", { x: 30, y: 30, width: 90, height: 34, rx: 8, fill: "#fafafa", stroke: "#90a4ae" }, stage); txt(stage, 75, 52, "FTKC25", { anchor: "middle", fs: 10 });
    outdoorUnit(stage, 470, 270, 150, 110, { label: "RKC25" });
    instBox(stage, 130, 14, "Nhiệt và tốc kế – gió vào dàn lạnh", fmt(R.ti, 1) + " °C"); instBox(stage, 130, 56, "Nhiệt và tốc kế – gió ra dàn lạnh", fmt(R.to, 1) + " °C");
    instBox(stage, 330, 14, "Nhiệt kế – gió vào dàn nóng", fmt(R.tai, 1) + " °C"); instBox(stage, 330, 56, "Nhiệt kế – gió ra dàn nóng", fmt(R.tao, 1) + " °C");
    instBox(stage, 20, 130, "Đồng hồ gas Tasco – đường về", R.psi + " psi", "#82b1ff"); instBox(stage, 220, 130, "Hioki 3280 – dòng điện", fmt(R.I, 1) + " A", "#ffd98a");
    instBox(stage, 20, 176, "Hioki 3280 – điện áp", R.U + " V", "#ffd98a"); instBox(stage, 220, 176, "Mã lỗi (remote, CANCEL 5 s)", "Không có", "#ffd98a");
    txt(stage, 20, 244, sau ? "ĐO SAU BẢO TRÌ – vận hành 15 phút" : "CHẠY THỬ – ĐO TRƯỚC BẢO TRÌ", { fs: 13, fw: "bold", fill: "#0a4f8c" });
    txt(stage, 20, 266, "Đồng hồ chỉ psi → ghi bảng kgf/cm²: 1 kgf/cm² ≈ 14,2 psi", { fs: 11, fill: "#5f6b76" });
    txt(stage, 20, 286, "Tham chiếu máy sạch (mô phỏng): Δt DL 10 ~ 12 °C · Δt DN 7 ~ 9 °C", { fs: 10.5, fill: "#5f6b76" });
    txt(stage, 20, 302, "Áp suất về ≈ 8,6 ~ 9,1 kgf/cm² · dòng < định mức " + fmt(R.Id, 1) + " A", { fs: 10.5, fill: "#5f6b76" });
    panel.appendChild(E("div", { cls: "q" }, "Bảng đo thông số bảo trì Room Air (mẫu Daikin) – ghi cột " + (sau ? "«Sau BT»" : "«Trước BT»") + ":"));
    var hd = E("table", { cls: "mtab" }); hd.innerHTML = "<tr><td><b>Thứ tự</b></td><td colspan=2>1 · " + RAUNIT.vi + "</td></tr><tr><td><b>Dàn nóng</b></td><td>DAIKIN · Model: " + RAUNIT.dn[0] + "</td><td>Serial: " + RAUNIT.dn[1] + "</td></tr><tr><td><b>Dàn lạnh</b></td><td>DAIKIN · Model: " + RAUNIT.dl[0] + "</td><td>Serial: " + RAUNIT.dl[1] + "</td></tr>"; panel.appendChild(hd);
    var tb = E("table", { cls: "mtab" }), inp = {}; tb.innerHTML = "<tr><th style='text-align:left'>Thông số</th><th>Trước BT</th><th>Sau BT</th></tr>";
    RAF.forEach(function (f) { var tr = E("tr"); tr.appendChild(E("td", null, f[1])); var t1 = E("td"), t2 = E("td");
      inp[f[0]] = E("input", { type: "number", step: "0.1" }); if (sau) { t1.textContent = st.before ? fmt(st.before[f[0]], f[3]) : "–"; t2.appendChild(inp[f[0]]); } else t1.appendChild(inp[f[0]]);
      tr.appendChild(t1); tr.appendChild(t2); tb.appendChild(tr); });
    var trc = E("tr"); trc.appendChild(E("td", null, "Mã lỗi")); var cs = E("select"); [["", "—"], ["Không có", "Không có"], ["U0", "U0"], ["U4", "U4"], ["A5", "A5"], ["E7", "E7"]].forEach(function (p) { cs.appendChild(E("option", { value: p[0] }, p[1])); });
    var c1 = E("td"), c2 = E("td"); if (sau) { c1.textContent = st.before ? st.before.code : "–"; c2.appendChild(cs); } else c1.appendChild(cs); trc.appendChild(c1); trc.appendChild(c2); tb.appendChild(trc); panel.appendChild(tb);
    var ev = E("select"); ev.style.width = "100%"; ev.style.maxWidth = "100%";
    var OPT = sau ? [["", "— Tổng quan sau bảo trì —"], ["ok", "Thông số trở về bình thường – bảo trì đạt"], ["dl", "Dàn lạnh còn bẩn – vệ sinh lại"], ["dn", "Dàn nóng còn bẩn – vệ sinh lại"], ["both", "Cả hai dàn còn bẩn"]]
      : [["", "— Tổng quan trước bảo trì —"], ["ok", "Thông số bình thường"], ["dl", "Lưu lượng gió dàn lạnh giảm – lưới lọc / dàn lạnh bẩn (áp suất về thấp, gió ra rất lạnh)"], ["dn", "Giải nhiệt dàn nóng kém – dàn nóng bẩn (dòng cao, gió ra dàn nóng rất nóng)"], ["both", "Cả dàn lạnh và dàn nóng đều bẩn"]];
    OPT.forEach(function (p) { ev.appendChild(E("option", { value: p[0] }, p[1])); }); panel.appendChild(E("div", { cls: "q" }, "Tổng quan:")); panel.appendChild(ev);
    var gc = E("input", { type: "text", placeholder: "Ghi chú (không bắt buộc)" }); gc.style.width = "100%"; gc.style.marginTop = "6px"; panel.appendChild(gc);
    var b = E("button", { cls: "btn pri" }, "Ghi bảng & nhận định"); panel.appendChild(b);
    b.onclick = function () { var bad = [];
      RAF.forEach(function (f) { var x = parseFloat(String(inp[f[0]].value).replace(",", ".")); var ok = isFinite(x) && Math.abs(x - R[f[0]]) <= f[2]; inp[f[0]].className = ok ? "c" : "x"; inp[f[0]].disabled = true; if (!ok) bad.push(f[1] + (SIM.mode === "learn" ? " (≈ " + fmt(R[f[0]], f[3]) + ")" : "")); });
      if (cs.value !== R.code) bad.push("Mã lỗi (" + (SIM.mode === "learn" ? R.code : "sai") + ")"); cs.disabled = true;
      if (bad.length) SIM.fault(o.item, "Bảng đo chưa đúng: " + bad.join("; ")); var okv = ev.value === R.kind;
      if (!okv) SIM.fault(o.item, "Tổng quan sai" + (SIM.mode === "learn" ? " – đúng là: " + OPT.filter(function (p) { return p[0] === R.kind; })[0][1] : ""));
      R.note = gc.value; R.view = ev.value ? ev.options[ev.selectedIndex].text : ""; ev.disabled = true; gc.disabled = true; b.remove();
      SIM.msg(!bad.length && okv ? "✔ Ghi bảng và nhận định đúng." : (SIM.mode === "learn" ? "✗ " + bad.concat(okv ? [] : ["Tổng quan sai"]).join("<br>✗ ") : "Đã ghi nhận."), !bad.length && okv ? "ok" : (SIM.mode === "learn" ? "bad" : "")); done(); };
  } };
};
/* Bảng đo thông số bảo trì Room Air – mẫu Daikin (2 dòng Dàn nóng / Dàn lạnh cho mỗi bộ máy) */
function bangDoRA(st) {
  var a = st.before, b = st.after; if (!a && !b) return "";
  function v(x, k, d) { return x ? fmt(x[k], d) : ""; }
  var c = "border:1px solid #555;padding:3px 5px;text-align:center;font-size:12px", th = function (t, at) { return "<th style='" + c + "' " + (at || "") + ">" + t + "</th>"; }, td = function (t, at) { return "<td " + (at && at.indexOf("style") >= 0 ? at : "style='" + c + "' " + (at || "")) + ">" + t + "</td>"; };
  var h = "<h3>Bảng đo thông số bảo trì Room Air (mẫu Daikin)</h3><div style='overflow-x:auto'><table style='border-collapse:collapse;min-width:960px'>" +
    "<tr>" + th("Thứ tự", "rowspan=3") + th("NỘI DUNG", "colspan=3") + th("Nhiệt độ gió vào/ra (°C)<br>Dàn lạnh", "colspan=4") + th("Nhiệt độ gió vào/ra (°C)<br>Dàn nóng", "colspan=4") + th("Áp suất đường về<br>(kgf/cm²)", "colspan=2") + th("Dòng điện hoạt động<br>(Ampe)", "colspan=2") + th("Điện áp (V)", "colspan=2") + th("Mã lỗi", "rowspan=3") + th("Tổng quan", "rowspan=3") + th("Ghi chú", "rowspan=3") + "</tr>" +
    "<tr>" + th("Vị trí", "rowspan=2") + th("", "rowspan=2") + th("Nhãn hiệu", "rowspan=2") + (th("Gió vào") + th("Gió ra")).repeat(4) + (th("Trước BT", "rowspan=2") + th("Sau BT", "rowspan=2")).repeat(3) + "</tr>" +
    "<tr>" + (th("Trước BT", "colspan=2") + th("Sau BT", "colspan=2")).repeat(2) + "</tr>";
  var vals = [v(a, "ti", 1), v(a, "to", 1), v(b, "ti", 1), v(b, "to", 1), v(a, "tai", 1), v(a, "tao", 1), v(b, "tai", 1), v(b, "tao", 1), v(a, "kgf", 1), v(b, "kgf", 1), v(a, "I", 1), v(b, "I", 1), v(a, "U", 0), v(b, "U", 0)];
  h += "<tr>" + td("1", "rowspan=2") + td(RAUNIT.vi, "rowspan=2") + td("Dàn Nóng") + td("<b>DAIKIN</b><br>Model: " + RAUNIT.dn[0] + "<br>Serial: " + RAUNIT.dn[1], "style='" + c + ";text-align:left'") +
    vals.map(function (x) { return td(x, "rowspan=2"); }).join("") + td((b || a).code, "rowspan=2") + td((a && a.view ? "Trước: " + a.view + "<br>" : "") + (b && b.view ? "Sau: " + b.view : ""), "rowspan=2 style='" + c + ";text-align:left'") + td([a && a.note, b && b.note].filter(Boolean).join("; "), "rowspan=2") + "</tr>" +
    "<tr>" + td("Dàn Lạnh") + td("<b>DAIKIN</b><br>Model: " + RAUNIT.dl[0] + "<br>Serial: " + RAUNIT.dl[1], "style='" + c + ";text-align:left'") + "</tr></table></div>" +
    "<p class='note'>Số liệu theo dụng cụ đo trong mô phỏng (giá trị chuẩn của bài). Đổi áp suất: 1 kgf/cm² ≈ 14,2 psi.</p>";
  return h;
}
SIM.reportExtra = bangDoRA;
