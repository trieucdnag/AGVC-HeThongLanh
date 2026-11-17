/* Công việc chuyên biệt – mô phỏng bảo trì SkyAir: đo thông số trước / sau bảo trì */
"use strict";
/* Trạng thái bẩn: st.dirt = "dl" | "dn" | "both"; trước bảo trì đọc theo trạng thái bẩn, sau bảo trì: bình thường (nếu vệ sinh đạt) */
function readBT(st, phase) {
  var d0 = st.dirt, dl = d0 === "dl" || d0 === "both", dn = d0 === "dn" || d0 === "both";
  if (phase !== "truoc") { dl = dl && !!st.leftDL; dn = dn && !!st.leftDN; }
  var d = dl && dn ? "both" : dl ? "dl" : dn ? "dn" : "ok";
  var ti = Math.round(rnd(26.5, 28) * 10) / 10, ta = Math.round(rnd(33, 35) * 10) / 10;
  var dtL = dl ? rnd(14, 16) : dn ? rnd(7.5, 8.5) : rnd(10.5, 12), dtN = dn ? rnd(12.5, 14.5) : rnd(7.5, 9);
  var Ps = dl ? rnd(.6, .68) : dn ? rnd(.93, .98) : rnd(.83, .88), Id = 7.6, I = Id * (dn ? rnd(1.1, 1.16) : dl ? rnd(.78, .84) : rnd(.86, .94));
  var R = { ti: ti, to: Math.round((ti - dtL) * 10) / 10, tai: ta, tao: Math.round((ta + dtN) * 10) / 10, Ps: Math.round(Ps * 100) / 100, I: Math.round(I * 10) / 10, Id: Id, U: Math.round(rnd(222, 232)), kind: d === "ok" ? "ok" : d };
  R.th1 = Math.round((ti + rnd(-.4, .4)) * 10) / 10; R.th4 = Math.round((R.to + rnd(-.4, .4)) * 10) / 10; return R;
}
T.measureBT = function (o) {
  return { title: o.title, hint: o.hint, crit: o.crit, run: function (panel, stage, done) {
    var st = SIM.st, R = readBT(st, o.phase); st.read = R; if (o.phase === "truoc") st.before = R; else st.after = R;
    bg(stage, "#f4f7f9"); cassette(stage, 30, 22, 80, { label: "DL" }); outdoorUnit(stage, 470, 270, 150, 110, { label: "RZF71" });
    instBox(stage, 130, 14, "Nhiệt kế – gió vào (hồi) dàn lạnh", fmt(R.ti, 1) + " °C"); instBox(stage, 130, 56, "Nhiệt kế – gió ra (thổi) dàn lạnh", fmt(R.to, 1) + " °C");
    instBox(stage, 330, 14, "Điều khiển – TH1 gió hồi", fmt(R.th1, 1) + " °C", "#b3e5fc"); instBox(stage, 330, 56, "Điều khiển – TH4 gió ra", fmt(R.th4, 1) + " °C", "#b3e5fc");
    instBox(stage, 20, 130, "Nhiệt kế – gió vào dàn nóng", fmt(R.tai, 1) + " °C"); instBox(stage, 220, 130, "Nhiệt kế – gió ra dàn nóng", fmt(R.tao, 1) + " °C");
    instBox(stage, 20, 176, "Đồng hồ – áp suất đường về (hút)", fmt(R.Ps, 2) + " MPa", "#82b1ff"); instBox(stage, 220, 176, "Ampe kìm (định mức " + fmt(R.Id, 1) + " A)", fmt(R.I, 1) + " A", "#ffd98a");
    instBox(stage, 20, 222, "Đồng hồ điện – điện áp", R.U + " V (đm 230 V)", "#ffd98a"); instBox(stage, 220, 222, "Mã lỗi trên điều khiển", "Không có", "#ffd98a");
    txt(stage, 20, 290, o.phase === "truoc" ? "ĐO TRƯỚC BẢO TRÌ – máy chạy làm lạnh ổn định" : "ĐO SAU BẢO TRÌ – sau 15 phút vận hành", { fs: 13, fw: "bold", fill: "#0a4f8c" });
    if (o.phase === "sau" && st.before) txt(stage, 20, 312, "Trước BT: Δt DL " + fmt(st.before.ti - st.before.to, 1) + " · Δt DN " + fmt(st.before.tao - st.before.tai, 1) + " · Ps " + fmt(st.before.Ps, 2) + " MPa · I " + fmt(st.before.I, 1) + " A", { fs: 11 });
    txt(stage, 20, 334, "Tham chiếu máy sạch: Δt DL 10 ~ 12 °C · Δt DN 7 ~ 9 °C · Ps ≈ 0,8 ~ 0,9 MPa · I < 100 % đm", { fs: 10.5, fill: "#5f6b76" });
    var F = [["dl", "Chênh nhiệt độ gió dàn lạnh Δt DL (°C)"], ["dn", "Chênh nhiệt độ gió dàn nóng Δt DN (°C)"], ["ps", "Áp suất đường về (MPa)"], ["ip", "Dòng điện / định mức (%)"], ["sen", "Sai lệch TH1 so với nhiệt kế gió hồi (°C)"]];
    var tb = E("table", { cls: "mtab" }), inp = {}; F.forEach(function (f) { var tr = E("tr"); tr.appendChild(E("td", null, f[1])); var td = E("td"); var i = E("input", { type: "number", step: "0.1" }); inp[f[0]] = i; td.appendChild(i); tr.appendChild(td); tb.appendChild(tr); });
    panel.appendChild(E("div", { cls: "q" }, "Ghi vào bảng đo thông số bảo trì:")); panel.appendChild(tb);
    var ev = E("select"), OPT = o.phase === "truoc" ? [["", "— Nhận định —"], ["ok", "Thông số bình thường"], ["dl", "Lưu lượng gió dàn lạnh giảm – lưới lọc / dàn lạnh bẩn (áp suất hút thấp, gió ra rất lạnh)"], ["dn", "Giải nhiệt dàn nóng kém – dàn nóng bẩn (dòng điện cao, gió ra dàn nóng rất nóng)"], ["both", "Cả dàn lạnh và dàn nóng đều bẩn"]]
      : [["", "— Kết luận sau bảo trì —"], ["ok", "Thông số trở về bình thường – bảo trì đạt, ghi bảng, báo khách hàng"], ["dl", "Dàn lạnh còn bẩn – vệ sinh lại"], ["dn", "Dàn nóng còn bẩn – vệ sinh lại"], ["both", "Cả hai dàn còn bẩn"]];
    ev.style.width = "100%"; ev.style.maxWidth = "100%"; OPT.forEach(function (p) { ev.appendChild(E("option", { value: p[0] }, p[1])); }); panel.appendChild(ev);
    var b = E("button", { cls: "btn pri" }, "Ghi bảng & nhận định"); panel.appendChild(b);
    b.onclick = function () { var exp = { dl: R.ti - R.to, dn: R.tao - R.tai, ps: R.Ps, ip: R.I / R.Id * 100, sen: R.th1 - R.ti }, tol = { dl: .3, dn: .3, ps: .02, ip: 2, sen: .3 }, bad = [];
      F.forEach(function (f) { var x = parseFloat(String(inp[f[0]].value).replace(",", ".")); var ok = isFinite(x) && Math.abs(Math.abs(x) - Math.abs(exp[f[0]])) <= tol[f[0]]; inp[f[0]].className = ok ? "c" : "x"; inp[f[0]].disabled = true; if (!ok) bad.push(f[1] + (SIM.mode === "learn" ? " (≈ " + fmt(exp[f[0]], f[0] === "ps" ? 2 : 1) + ")" : "")); });
      if (bad.length) SIM.fault(o.item, "Bảng đo chưa đúng: " + bad.join("; ")); var okv = ev.value === R.kind;
      if (!okv) SIM.fault(o.item, "Nhận định sai" + (SIM.mode === "learn" ? " – đúng là: " + OPT.filter(function (p) { return p[0] === R.kind; })[0][1] : ""));
      ev.disabled = true; b.remove(); SIM.msg(!bad.length && okv ? "✔ Ghi bảng và nhận định đúng." : (SIM.mode === "learn" ? "✗ " + bad.concat(okv ? [] : ["Nhận định sai"]).join("<br>✗ ") : "Đã ghi nhận."), !bad.length && okv ? "ok" : (SIM.mode === "learn" ? "bad" : "")); done(); };
  } };
};
