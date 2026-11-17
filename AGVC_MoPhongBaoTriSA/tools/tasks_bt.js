/* Công việc chuyên biệt – mô phỏng bảo trì SkyAir: ghi «Bảng đo thông số bảo trì» (mẫu Daikin) trước / sau bảo trì */
"use strict";
var KGF = 10.197; /* 1 MPa = 10,197 kgf/cm² */
var BTUNIT = { vi: "Phòng họp tầng 2", model: "DAIKIN FCFC71DVM / RZF71CV2V", serial: "E0012345 / J0067890" };
/* Trạng thái bẩn: st.dirt = "dl" | "dn" | "both"; sau bảo trì bình thường nếu vệ sinh đạt */
function readBT(st, phase) {
  var d0 = st.dirt, dl = d0 === "dl" || d0 === "both", dn = d0 === "dn" || d0 === "both";
  if (phase !== "truoc") { dl = dl && !!st.leftDL; dn = dn && !!st.leftDN; }
  var d = dl && dn ? "both" : dl ? "dl" : dn ? "dn" : "ok";
  var ti = Math.round(rnd(26.5, 28) * 10) / 10, ta = Math.round(rnd(33, 35) * 10) / 10;
  var dtL = dl ? rnd(14, 16) : dn ? rnd(7.5, 8.5) : rnd(10.5, 12), dtN = dn ? rnd(12.5, 14.5) : rnd(7.5, 9);
  var Ps = dl ? rnd(.6, .68) : dn ? rnd(.93, .98) : rnd(.83, .88), Id = 7.6, I = Id * (dn ? rnd(1.1, 1.16) : dl ? rnd(.78, .84) : rnd(.86, .94));
  var R = { ti: ti, to: Math.round((ti - dtL) * 10) / 10, tai: ta, tao: Math.round((ta + dtN) * 10) / 10, Ps: Math.round(Ps * 100) / 100, I: Math.round(I * 10) / 10, Id: Id, U: Math.round(rnd(222, 232)), code: "Không có", kind: d };
  R.kgf = Math.round(R.Ps * KGF * 10) / 10; return R;
}
var BTF = [["ti", "Nhiệt độ gió vào – dàn lạnh (°C)", .3, 1], ["to", "Nhiệt độ gió ra – dàn lạnh (°C)", .3, 1], ["tai", "Nhiệt độ gió vào – dàn nóng (°C)", .3, 1], ["tao", "Nhiệt độ gió ra – dàn nóng (°C)", .3, 1],
  ["kgf", "Áp suất đường về (kgf/cm²)", .25, 1], ["I", "Dòng điện hoạt động (A)", .2, 1], ["U", "Điện áp (V)", 1.5, 0]];
var KIND = { ok: "Bình thường", dl: "Dàn lạnh / lưới lọc bẩn – lưu lượng gió giảm", dn: "Dàn nóng bẩn – giải nhiệt kém", both: "Dàn lạnh và dàn nóng đều bẩn" };
T.measureBT = function (o) {
  return { title: o.title, hint: o.hint, crit: o.crit, run: function (panel, stage, done) {
    var st = SIM.st, sau = o.phase !== "truoc", R = readBT(st, o.phase); st.read = R; if (sau) st.after = R; else st.before = R;
    bg(stage, "#f4f7f9"); cassette(stage, 30, 22, 80, { label: "DL" }); outdoorUnit(stage, 470, 270, 150, 110, { label: "RZF71" });
    instBox(stage, 130, 14, "Nhiệt kế – gió vào (hồi) dàn lạnh", fmt(R.ti, 1) + " °C"); instBox(stage, 130, 56, "Nhiệt kế – gió ra (thổi) dàn lạnh", fmt(R.to, 1) + " °C");
    instBox(stage, 330, 14, "Nhiệt kế – gió vào dàn nóng", fmt(R.tai, 1) + " °C"); instBox(stage, 330, 56, "Nhiệt kế – gió ra dàn nóng", fmt(R.tao, 1) + " °C");
    instBox(stage, 20, 130, "Đồng hồ gas – áp suất đường về", fmt(R.Ps, 2) + " MPa", "#82b1ff"); instBox(stage, 220, 130, "Ampe kìm (định mức " + fmt(R.Id, 1) + " A)", fmt(R.I, 1) + " A", "#ffd98a");
    instBox(stage, 20, 176, "Đồng hồ điện – điện áp", R.U + " V", "#ffd98a"); instBox(stage, 220, 176, "Mã lỗi trên điều khiển", "Không có", "#ffd98a");
    txt(stage, 20, 244, sau ? "ĐO SAU BẢO TRÌ – sau 15 phút vận hành" : "ĐO TRƯỚC BẢO TRÌ – máy chạy làm lạnh ổn định", { fs: 13, fw: "bold", fill: "#0a4f8c" });
    txt(stage, 20, 266, "Đồng hồ chỉ MPa → ghi bảng theo kgf/cm²: 1 MPa ≈ 10,2 kgf/cm²", { fs: 11, fill: "#5f6b76" });
    txt(stage, 20, 286, "Tham chiếu máy sạch (mô phỏng): Δt DL 10 ~ 12 °C · Δt DN 7 ~ 9 °C", { fs: 10.5, fill: "#5f6b76" });
    txt(stage, 20, 302, "Áp suất về ≈ 8,5 ~ 9 kgf/cm² · dòng < định mức", { fs: 10.5, fill: "#5f6b76" });
    panel.appendChild(E("div", { cls: "q" }, "Bảng đo thông số bảo trì (mẫu Daikin) – ghi cột " + (sau ? "«Sau BT»" : "«Trước BT»") + ":"));
    var hd = E("table", { cls: "mtab" }); hd.innerHTML = "<tr><td><b>Thứ tự</b></td><td>1</td></tr><tr><td><b>Vị trí</b></td><td>" + BTUNIT.vi + "</td></tr><tr><td><b>Nhãn hiệu</b></td><td>" + BTUNIT.model + "<br>Serial: " + BTUNIT.serial + "</td></tr>"; panel.appendChild(hd);
    var tb = E("table", { cls: "mtab" }), inp = {}; tb.innerHTML = "<tr><th style='text-align:left'>Thông số</th><th>Trước BT</th><th>Sau BT</th></tr>";
    BTF.forEach(function (f) { var tr = E("tr"); tr.appendChild(E("td", null, f[1])); var t1 = E("td"), t2 = E("td");
      if (sau) { t1.textContent = st.before ? fmt(st.before[f[0]], f[3]) : "–"; inp[f[0]] = E("input", { type: "number", step: "0.1" }); t2.appendChild(inp[f[0]]); }
      else { inp[f[0]] = E("input", { type: "number", step: "0.1" }); t1.appendChild(inp[f[0]]); t2.textContent = ""; }
      tr.appendChild(t1); tr.appendChild(t2); tb.appendChild(tr); });
    var trc = E("tr"); trc.appendChild(E("td", null, "Mã lỗi")); var cs = E("select"); [["", "—"], ["Không có", "Không có"], ["A3", "A3"], ["U4", "U4"], ["E3", "E3"]].forEach(function (p) { cs.appendChild(E("option", { value: p[0] }, p[1])); });
    var c1 = E("td"), c2 = E("td"); if (sau) { c1.textContent = st.before ? st.before.code : "–"; c2.appendChild(cs); } else c1.appendChild(cs); trc.appendChild(c1); trc.appendChild(c2); tb.appendChild(trc); panel.appendChild(tb);
    var ev = E("select"); ev.style.width = "100%"; ev.style.maxWidth = "100%";
    var OPT = sau ? [["", "— Tổng quan sau bảo trì —"], ["ok", "Thông số trở về bình thường – bảo trì đạt"], ["dl", "Dàn lạnh còn bẩn – vệ sinh lại"], ["dn", "Dàn nóng còn bẩn – vệ sinh lại"], ["both", "Cả hai dàn còn bẩn"]]
      : [["", "— Tổng quan trước bảo trì —"], ["ok", "Thông số bình thường"], ["dl", "Lưu lượng gió dàn lạnh giảm – lưới lọc / dàn lạnh bẩn (áp suất về thấp, gió ra rất lạnh)"], ["dn", "Giải nhiệt dàn nóng kém – dàn nóng bẩn (dòng cao, gió ra dàn nóng rất nóng)"], ["both", "Cả dàn lạnh và dàn nóng đều bẩn"]];
    OPT.forEach(function (p) { ev.appendChild(E("option", { value: p[0] }, p[1])); }); panel.appendChild(E("div", { cls: "q" }, "Tổng quan:")); panel.appendChild(ev);
    var gc = E("input", { type: "text", placeholder: "Ghi chú (không bắt buộc)" }); gc.style.width = "100%"; gc.style.marginTop = "6px"; panel.appendChild(gc);
    var b = E("button", { cls: "btn pri" }, "Ghi bảng & nhận định"); panel.appendChild(b);
    b.onclick = function () { var bad = [];
      BTF.forEach(function (f) { var x = parseFloat(String(inp[f[0]].value).replace(",", ".")); var ok = isFinite(x) && Math.abs(x - R[f[0]]) <= f[2]; inp[f[0]].className = ok ? "c" : "x"; inp[f[0]].disabled = true; if (!ok) bad.push(f[1] + (SIM.mode === "learn" ? " (≈ " + fmt(R[f[0]], f[3]) + ")" : "")); });
      if (cs.value !== R.code) bad.push("Mã lỗi (" + (SIM.mode === "learn" ? R.code : "sai") + ")"); cs.disabled = true;
      if (bad.length) SIM.fault(o.item, "Bảng đo chưa đúng: " + bad.join("; ")); var okv = ev.value === R.kind;
      if (!okv) SIM.fault(o.item, "Tổng quan sai" + (SIM.mode === "learn" ? " – đúng là: " + OPT.filter(function (p) { return p[0] === R.kind; })[0][1] : ""));
      R.note = gc.value; R.view = ev.value ? ev.options[ev.selectedIndex].text : ""; ev.disabled = true; gc.disabled = true; b.remove();
      SIM.msg(!bad.length && okv ? "✔ Ghi bảng và nhận định đúng." : (SIM.mode === "learn" ? "✗ " + bad.concat(okv ? [] : ["Tổng quan sai"]).join("<br>✗ ") : "Đã ghi nhận."), !bad.length && okv ? "ok" : (SIM.mode === "learn" ? "bad" : "")); done(); };
  } };
};
/* Bảng đo thông số bảo trì theo mẫu Daikin – in ở cuối báo cáo */
function bangDoBT(st) {
  var a = st.before, b = st.after; if (!a && !b) return "";
  function v(x, k, d) { return x ? fmt(x[k], d) : ""; }
  var c = "border:1px solid #555;padding:3px 5px;text-align:center;font-size:12px";
  var h = "<h3>Bảng đo thông số bảo trì (mẫu tham khảo Daikin)</h3><div style='overflow-x:auto'><table style='border-collapse:collapse;min-width:900px'>" +
    "<tr><th style='" + c + "' rowspan=3>Thứ tự</th><th style='" + c + "' colspan=2>NỘI DUNG</th><th style='" + c + "' colspan=4>Nhiệt độ gió vào/ra (°C)<br>Dàn lạnh</th><th style='" + c + "' colspan=4>Nhiệt độ gió vào/ra (°C)<br>Dàn nóng</th>" +
    "<th style='" + c + "' colspan=2>Áp suất đường về<br>(kgf/cm²)</th><th style='" + c + "' colspan=2>Dòng điện hoạt động<br>(Ampe)</th><th style='" + c + "' colspan=2>Điện áp (V)</th><th style='" + c + "' rowspan=3>Mã lỗi</th><th style='" + c + "' rowspan=3>Tổng quan</th><th style='" + c + "' rowspan=3>Ghi chú</th></tr>" +
    "<tr><th style='" + c + "' rowspan=2>Vị trí</th><th style='" + c + "' rowspan=2>Nhãn hiệu</th>" + ("<th style='" + c + "'>Gió vào</th><th style='" + c + "'>Gió ra</th>").repeat(4) + ("<th style='" + c + "' rowspan=2>Trước BT</th><th style='" + c + "' rowspan=2>Sau BT</th>").repeat(3) + "</tr>" +
    "<tr>" + ("<th style='" + c + "' colspan=2>Trước BT</th><th style='" + c + "' colspan=2>Sau BT</th>").repeat(2) + "</tr>" +
    "<tr><td style='" + c + "'>1</td><td style='" + c + "'>" + BTUNIT.vi + "</td><td style='" + c + ";text-align:left'><b>DAIKIN</b><br>Model: " + BTUNIT.model.replace("DAIKIN ", "") + "<br>Serial: " + BTUNIT.serial + "</td>" +
    [v(a, "ti", 1), v(a, "to", 1), v(b, "ti", 1), v(b, "to", 1), v(a, "tai", 1), v(a, "tao", 1), v(b, "tai", 1), v(b, "tao", 1), v(a, "kgf", 1), v(b, "kgf", 1), v(a, "I", 1), v(b, "I", 1), v(a, "U", 0), v(b, "U", 0)].map(function (x) { return "<td style='" + c + "'>" + x + "</td>"; }).join("") +
    "<td style='" + c + "'>" + ((b || a).code) + "</td><td style='" + c + ";text-align:left'>" + (a && a.view ? "Trước: " + a.view + "<br>" : "") + (b && b.view ? "Sau: " + b.view : "") + "</td><td style='" + c + ";text-align:left'>" + [a && a.note, b && b.note].filter(Boolean).join("; ") + "</td></tr></table></div>" +
    "<p class='note'>Số liệu do người học ghi theo dụng cụ đo trong mô phỏng (giá trị chuẩn của bài). Áp suất quy đổi 1 MPa ≈ 10,2 kgf/cm².</p>";
  return h;
}
SIM.reportExtra = bangDoBT;
