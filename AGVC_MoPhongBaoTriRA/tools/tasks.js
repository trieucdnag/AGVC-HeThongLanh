/* Công việc chuyên biệt: cắt ống, bộ đồng hồ – hút chân không – thử xì, nạp bổ sung, đo thông số */
"use strict";
/* ---------- Cắt ống ---------- */
T.cut = function (o) {
  return { title: o.title, hint: o.hint, brief: o.brief, crit: o.crit, run: function (panel, stage, done) {
    var c = SIM.st.cut = { rot: 0, depth: 0, set: 0, dent: false, rev: 0 };
    function draw() { while (stage.firstChild) stage.removeChild(stage.firstChild); sceneCut(stage, SIM.st); }
    var bx = E("div", { cls: "acts" }); panel.appendChild(bx);
    function act(t, f) { var b = E("button", { cls: "act" }, t); b.onclick = function () { if (c.depth >= 1) return; f(); draw(); if (c.depth >= 1) fin(); }; bx.appendChild(b); }
    act("🔧 Siết lưỡi dao nhẹ (¼ vòng)", function () { if (c.set - c.depth > .2) { c.dent = true; } c.set = Math.min(1.05, c.set + .25); });
    act("🔩 Siết lưỡi dao mạnh (1 vòng)", function () { c.set = Math.min(1.05, c.set + 1); c.dent = true; });
    act("↻ Xoay dao 1 vòng theo chiều mũi tên", function () { c.rot++; var step = c.dent ? .3 : .09; c.depth = Math.min(1, c.depth + Math.min(Math.max(0, c.set - c.depth), step)); });
    act("↺ Xoay dao ngược chiều mũi tên", function () { c.rev++; c.rot++; });
    function fin() { bx.querySelectorAll("button").forEach(function (b) { b.disabled = true; });
      if (c.dent || c.rot < 12) SIM.fault(o.item, "Cắt ống " + c.rot + " vòng, siết lưỡi dao quá mạnh – ống móp, gờ lớn (yêu cầu 12 – 20 vòng, siết từ từ)");
      else if (c.rot > 20) SIM.fault(o.item, "Cắt ống " + c.rot + " vòng – không đảm bảo 12 – 20 vòng (siết lưỡi dao quá chậm)");
      if (c.rev) SIM.fault(o.item, "Xoay dao cắt ngược chiều mũi tên");
      SIM.st.cutOK = !c.dent && c.rot >= 12 && !c.rev;
      SIM.msg(SIM.mode === "learn" ? (SIM.st.cutOK && c.rot <= 20 ? "✔ Cắt đạt: " + c.rot + " vòng, mặt cắt phẳng." : "Ống đã đứt – xem lỗi trong nhật ký.") : "Đã cắt xong.", SIM.st.cutOK ? "ok" : ""); done(); }
    draw();
  } };
};
/* ---------- Bộ đồng hồ: hút chân không – giữ chân không – thử xì ---------- */
var JOINTS = { DLl: "Rắc co ống lỏng – dàn lạnh", DLh: "Rắc co ống hơi – dàn lạnh", DNl: "Rắc co ống lỏng – van 2 ngả dàn nóng", DNh: "Rắc co ống hơi – van 3 ngả dàn nóng", port: "Cửa nạp – van nạp gas", gauge: "Đầu nối dây nạp – bộ đồng hồ" };
T.gauge = function (o) {
  return { title: o.title, hint: o.hint, brief: o.brief, crit: o.crit, run: function (panel, stage, done) {
    var st = SIM.st, g = st.g = { P: 0, checked0: false, red: false, blue: false, yellow: "", vnap: 0, LO: false, HI: false, pump: false, evac: 0, evacSlow: 0, dry: false, stopped: false,
      mark: null, holdT: 0, concl: "", liq: "closed", gas: "closed", t1: false, soap1: {}, full: false, soap2: {}, caps: "", t: 0, phase: "connect", order: [] };
    st.leaks = st.leaks || {}; var tmin = (st.L || 7) >= 15 ? 15 : 10;
    var info = E("div", { cls: "ginfo" }); panel.appendChild(info);
    var groups = {};
    function grp(name) { var d = E("div", { cls: "grp" }, "<div class='gt'>" + name + "</div>"); panel.appendChild(d); groups[name] = d; return d; }
    function A(gn, t, f, id) { var b = E("button", { cls: "act" }, t); if (id) b.id = id; b.onclick = function () { f(); upd(); }; (groups[gn] || grp(gn)).appendChild(b); return b; }
    function leakAny() { return Object.keys(st.leaks).some(function (k) { return st.leaks[k]; }); }
    function path() { return g.blue && g.vnap >= 1 && g.LO && g.yellow === "pump" && g.pump; }
    function adv(min) {
      var h = .05, n = Math.round(min / h);
      for (var i = 0; i < n; i++) {
        var Pa = g.P + 14.7;
        if (path() && g.liq === "closed") { var tau = g.vnap === 2 ? .7 : 6; Pa = .02 + (Pa - .02) * Math.exp(-h / tau); if (g.vnap === 2) g.evac += h; else g.evacSlow += h; if (g.evac >= tmin) g.dry = true; }
        else if (g.LO && g.blue && g.vnap >= 1 && g.yellow === "loose") { Pa = Math.min(14.7, Pa + 8 * h); }
        else if (g.liq === "closed" && Pa < 14.7) { if (leakAny()) Pa = Math.min(14.7, Pa + 1.4 * h); if (!g.dry && g.evac + g.evacSlow > .5) Pa = Math.min(Math.max(Pa, .9), Pa + .25 * h); }
        else if (Pa > 14.7 && leakAny()) Pa = Math.max(14.7, Pa - .4 * h);
        g.P = Pa - 14.7; g.t += h; if (g.mark !== null) g.holdT += h;
      }
      if (path() && g.vnap === 1 && g.evacSlow >= 1) SIM.fault("D39", "Van nạp chỉ vặn chạm kim ty, chưa mở thêm 90° – đường hút bị tiết lưu, hút chân không chậm");
    }
    function rise() { return g.mark === null ? 0 : g.P - g.mark; }
    grp("1. Kết nối");
    A("1. Kết nối", "Kiểm tra kim đồng hồ ở vị trí «0», tất cả các van đều đóng", function () { g.checked0 = true; SIM.addLog("Kim đồng hồ ở 0, các van đều đóng."); });
    A("1. Kết nối", "Lắp dây xanh (thấp áp) + van nạp vào cửa nạp van chặn ống hơi", function () { g.blue = true; SIM.addLog("Lắp dây xanh vào cửa nạp."); });
    A("1. Kết nối", "Lắp dây đỏ (cao áp) vào cửa nạp van chặn ống hơi", function () { g.red = true; SIM.fault("D37", "Lắp sai dây: máy RA chỉ có cửa nạp phía ống hơi, dùng dây xanh – phía thấp áp"); });
    A("1. Kết nối", "Lắp dây vàng (giữa) vào bơm chân không", function () { g.yellow = "pump"; SIM.addLog("Lắp dây vàng vào bơm chân không."); });
    grp("2. Hút chân không");
    A("2. Hút chân không", "▶ Bật bơm chân không", function () { if (!g.checked0) SIM.fault("D37", "Không kiểm tra vị trí «0» của đồng hồ và trạng thái các van trước khi hút"); if (!(g.blue && g.yellow)) SIM.fault("D38", "Bật bơm khi chưa kết nối xong dây nạp"); if (g.LO) SIM.fault("D38", "Sai thứ tự: phải bật bơm trước rồi mới mở van đồng hồ"); g.pump = true; g.order.push("pump"); });
    A("2. Hút chân không", "Mở van thấp áp (LO) trên đồng hồ", function () { if (!g.pump && !g.stopped) SIM.fault("D38", "Sai thứ tự: mở van đồng hồ trước khi bật bơm"); g.LO = true; g.order.push("LO"); });
    A("2. Hút chân không", "Mở van cao áp (HI) trên đồng hồ", function () { g.HI = true; SIM.fault("D38", "Mở van cao áp khi hút chân không máy RA – van cao áp phải đóng (dây đỏ hở ra ngoài)"); });
    A("2. Hút chân không", "Van nạp: vặn đến khi chạm kim ty", function () { if (!g.LO) SIM.fault("D38", "Sai thứ tự: mở van nạp trước van đồng hồ (thứ tự: bơm → van đồng hồ → van nạp)"); g.vnap = Math.max(g.vnap, 1); });
    A("2. Hút chân không", "Van nạp: vặn thêm 90° sau khi chạm kim ty", function () { if (!g.LO) SIM.fault("D38", "Sai thứ tự: mở van nạp trước van đồng hồ"); g.vnap = 2; });
    A("2. Hút chân không", "⏩ +1 phút", function () { adv(1); });
    A("2. Hút chân không", "⏩ +5 phút", function () { adv(5); });
    A("2. Hút chân không", "Đóng van thấp áp (LO)", function () { if (g.pump && g.evac < tmin && !g.stopped) SIM.fault("D40", "Dừng hút chân không khi mới " + fmt(g.evac, 1) + " phút – yêu cầu tối thiểu " + tmin + " phút"); g.LO = false; });
    A("2. Hút chân không", "Nới lỏng dây vàng ở đầu bơm", function () { if (g.LO) SIM.fault("D40", "Nới dây vàng khi van thấp áp còn mở – không khí lọt vào hệ thống"); g.yellow = "loose"; });
    A("2. Hút chân không", "■ Tắt bơm chân không", function () { if (!g.pump) return; if (g.LO) { SIM.fault("D40", "Tắt bơm khi van thấp áp còn mở – không khí, dầu bơm hồi ngược vào hệ thống"); g.dry = false; g.P = 0; }
      else if (g.yellow !== "loose") SIM.fault("D40", "Tắt bơm khi chưa nới dây vàng – dầu bơm có thể hồi vào dây nạp");
      if (g.evac < tmin) SIM.fault("D40", "Thời gian hút chân không " + fmt(g.evac, 1) + " phút < " + tmin + " phút"); g.pump = false; g.stopped = true; });
    grp("3. Giữ chân không 5 phút");
    A("3. Giữ chân không 5 phút", "Dán băng keo đánh dấu vị trí kim", function () { if (g.P > -13) { SIM.msg("Hệ thống chưa ở trạng thái chân không.", "bad"); return; } g.mark = g.P; g.holdT = 0; SIM.addLog("Đánh dấu kim tại " + vacTxt(g.P)); });
    A("3. Giữ chân không 5 phút", "Kết luận: kim KHÔNG dâng – đạt", function () { if (g.mark === null || g.holdT < 4.95) SIM.fault("D41", "Không duy trì, theo dõi trạng thái chân không đủ 5 phút (dán băng keo đánh dấu kim)"); if (rise() > .4) SIM.fault("D42", "Kim đồng hồ đã dâng " + fmt(rise() / 14.7 * 76, 1) + " cmHg nhưng vẫn kết luận đạt"); g.concl = "ok"; });
    A("3. Giữ chân không 5 phút", "Kết luận: kim DÂNG – kiểm tra rắc co, siết lại và hút chân không lại", function () {
      if (g.mark === null || g.holdT < 4.95) SIM.fault("D41", "Kết luận khi chưa giữ chân không đủ 5 phút");
      if (rise() <= .4) { SIM.msg("Kim không dâng – kết luận sai.", "bad"); SIM.fault("D41", "Đánh giá sai trạng thái kim đồng hồ"); return; }
      if (st.penalize) SIM.fault("D42", "Kim đồng hồ dâng lên – hệ thống chưa kín / còn ẩm");
      Object.keys(st.leaks).forEach(function (k) { st.leaks[k] = false; }); st.fixed = true;
      g.mark = null; g.holdT = 0; g.stopped = false; g.evac = Math.min(g.evac, tmin - 5); g.yellow = "pump"; SIM.addLog("Đã siết lại các rắc co. Lắp lại dây vàng vào bơm – hút chân không lại, giữ 5 phút.");
      SIM.msg("Đã xử lý. Hút chân không lại (bơm → LO), dừng đúng cách, giữ 5 phút.", "ok"); });
    grp("4. Thử xì bằng áp lực môi chất");
    A("4. Thử xì bằng áp lực môi chất", "Mở van chặn ống lỏng 90° (lục giác 4 mm)", function () { if (g.concl !== "ok") SIM.fault("D41", "Mở van chặn khi chưa hoàn tất giữ chân không 5 phút"); g.liq = "crack"; g.crackT = g.t; });
    A("4. Thử xì bằng áp lực môi chất", "Mở van chặn ống hơi", function () { if (!g.t1) SIM.fault("D43", "Mở van chặn ống hơi trước – phải mở van đường đi (ống lỏng) 90° trước"); g.gas = "open"; g.P = 120; });
    [["2 giây", 15], ["5 giây", 35], ["20 giây", 120]].forEach(function (x) {
      A("4. Thử xì bằng áp lực môi chất", "Đóng van ống lỏng sau " + x[0], function () { if (g.liq !== "crack") { SIM.msg("Van ống lỏng chưa mở.", "bad"); return; } g.liq = "closed"; g.P = x[1]; g.t1 = true; if (x[1] < 30 || x[1] > 40) SIM.fault("D44", "Áp suất thử xì lần 1 = " + x[1] + " psi – yêu cầu 30 ~ 40 psi (mở 90° trong 5 giây)"); SIM.addLog("Áp suất trong ống: " + x[1] + " psig."); });
    });
    grp("5. Bôi xà phòng kiểm tra");
    var sb = groups["5. Bôi xà phòng kiểm tra"];
    Object.keys(JOINTS).forEach(function (k) { var b = E("button", { cls: "act sm" }, "🫧 " + JOINTS[k]); b.onclick = function () {
      if (g.P <= 0) { SIM.msg("Trong ống chưa có áp suất dương – bọt xà phòng không chỉ ra chỗ xì" + (g.P < -1 ? " (đang chân không: nước xà phòng bị hút vào!)" : "") + ".", "bad"); if (g.P < -1) SIM.fault("D45", "Bôi xà phòng khi hệ thống đang chân không"); return; }
      var sk = g.full ? g.soap2 : g.soap1; sk[k] = true; var lk = st.leaks[k] && (k !== "gauge" && k !== "port" || true);
      if (lk) { SIM.msg("🫧🫧 Có bọt khí sủi lên tại <b>" + JOINTS[k] + "</b> – mối nối bị xì!", "bad"); g.seen = g.seen || {}; g.seen[k] = 1; }
      else SIM.msg("Bọt đứng yên tại " + JOINTS[k] + " – kín.", "ok"); upd(); }; sb.appendChild(b); });
    A("5. Bôi xà phòng kiểm tra", "🔧 Xả áp, loe lại – siết lại mối nối bị xì (rồi hút chân không lại)", function () {
      var any = false; Object.keys(st.leaks).forEach(function (k) { if (st.leaks[k]) any = true; st.leaks[k] = false; });
      if (!any) { SIM.msg("Không có mối nối nào xì.", ""); return; }
      if (st.penalize) SIM.fault(g.full ? "D48" : "D46", "Có rò rỉ gas tại mối nối (phát hiện khi thử xì)"); st.fixed = true;
      g.liq = "closed"; g.gas = "closed"; g.full = false; g.t1 = false; g.soap1 = {}; g.soap2 = {}; g.mark = null; g.concl = ""; g.stopped = false; g.P = 0; g.evac = 0; g.dry = false; g.yellow = "pump"; g.LO = false; g.pump = false;
      SIM.addLog("Đã thu hồi / xả áp, loe lại và siết lại mối nối. Phải hút chân không lại từ đầu."); });
    grp("6. Mở van – thử xì lần 2 – hoàn thiện");
    A("6. Mở van – thử xì lần 2 – hoàn thiện", "Mở hoàn toàn van ống lỏng, sau đó van ống hơi", function () {
      if (!g.t1) SIM.fault("D43", "Mở hoàn toàn van chặn khi chưa thử xì lần 1 bằng áp lực 30 – 40 psi");
      var miss = Object.keys(JOINTS).filter(function (k) { return !g.soap1[k]; }); if (miss.length) SIM.fault("D45", "Thử xì lần 1 bỏ sót: " + miss.map(function (k) { return JOINTS[k]; }).join(", "));
      if (leakAny()) SIM.fault("D46", "Còn mối nối rò rỉ khi kết thúc thử xì lần 1");
      g.full = true; g.liq = "open"; g.gas = "open"; g.P = 265; SIM.addLog("Mở hoàn toàn 2 van chặn – áp suất cân bằng ≈ 265 psig (R32, 30 °C)."); });
    A("6. Mở van – thử xì lần 2 – hoàn thiện", "Lắp nắp van chặn, siết bằng 2 cờ lê", function () { g.caps = "ok"; });
    A("6. Mở van – thử xì lần 2 – hoàn thiện", "Lắp nắp van chặn, siết chặt bằng tay", function () { g.caps = "hand"; SIM.fault("D49", "Siết nắp van chặn bằng tay – phải dùng 2 cờ lê (cờ lê lực)"); });
    var fin = A("6. Mở van – thử xì lần 2 – hoàn thiện", "✅ Hoàn tất hút chân không – thử xì", function () {
      if (!g.full) { SIM.msg("Chưa mở van chặn – chưa thể hoàn tất.", "bad"); return; }
      var miss = Object.keys(JOINTS).filter(function (k) { return !g.soap2[k]; }); if (miss.length) SIM.fault("D47", "Thử xì lần 2 bỏ sót: " + miss.map(function (k) { return JOINTS[k]; }).join(", "));
      if (leakAny()) SIM.fault("D48", "Còn rò rỉ gas sau khi mở van");
      if (!g.caps) SIM.fault("D49", "Quên lắp nắp van chặn (mũ van)");
      st.leakLeft = leakAny();
      panel.querySelectorAll("button.act").forEach(function (b) { b.disabled = true; }); fin.disabled = true; SIM.msg("Đã hoàn tất phần hút chân không – thử xì.", "ok"); done(); });
    function vacTxt(P) { return P < 0 ? fmt(P / 14.7 * 76, 1) + " cmHg" : fmt(P, 0) + " psig"; }
    function upd() {
      while (stage.firstChild) stage.removeChild(stage.firstChild); stageInit(stage); V("rect", { x: 0, y: 0, width: 640, height: 420, fill: "#f4f7f9" }, stage);
      // bộ đồng hồ
      V("rect", { x: 120, y: 120, width: 220, height: 50, rx: 10, fill: "#cfd6dc", stroke: "#7d8a94" }, stage);
      gaugeDial(stage, 165, 80, 52, g.P, "THẤP ÁP", true); gaugeDial(stage, 295, 80, 52, 0, "CAO ÁP", false);
      V("rect", { x: 128, y: 136, width: 26, height: 22, rx: 5, fill: g.LO ? "#1e5bd6" : "#99a" }, stage); txt(stage, 141, 182, "LO " + (g.LO ? "mở" : "đóng"), { anchor: "middle", fs: 10, fill: g.LO ? "#1e5bd6" : "#555" });
      V("rect", { x: 306, y: 136, width: 26, height: 22, rx: 5, fill: g.HI ? "#c5221f" : "#99a" }, stage); txt(stage, 319, 182, "HI " + (g.HI ? "mở" : "đóng"), { anchor: "middle", fs: 10, fill: g.HI ? "#c5221f" : "#555" });
      // dây nạp
      if (g.blue) V("path", { d: "M150,170 C150,260 380,240 452,300", stroke: "#1e5bd6", "stroke-width": 6, fill: "none" }, stage);
      if (g.red) V("path", { d: "M310,170 C330,240 420,250 452,300", stroke: "#c5221f", "stroke-width": 6, fill: "none" }, stage);
      if (g.yellow) V("path", { d: "M230,170 C230,260 120,280 " + (g.yellow === "loose" ? "92,322" : "100,330"), stroke: "#e8b400", "stroke-width": 6, fill: "none" }, stage);
      // bơm
      V("rect", { x: 40, y: 330, width: 120, height: 60, rx: 8, fill: g.pump ? "#2d8a4e" : "#5f6b76" }, stage); txt(stage, 100, 365, "Bơm chân không " + (g.pump ? "ĐANG CHẠY" : "dừng"), { anchor: "middle", fill: "#fff", fs: 11 });
      // dàn nóng + van
      outdoorUnit(stage, 470, 250, 150, 120, { label: "Dàn nóng" });
      V("rect", { x: 440, y: 300, width: 28, height: 22, fill: g.gas === "open" ? "#2d8a4e" : "#8d6e63" }, stage); txt(stage, 434, 315, "Van 3 ngả (hơi) " + (g.gas === "open" ? "mở" : "khóa"), { fs: 10, anchor: "end" });
      V("rect", { x: 440, y: 340, width: 28, height: 18, fill: g.liq === "open" ? "#2d8a4e" : g.liq === "crack" ? "#f0a400" : "#8d6e63" }, stage); txt(stage, 434, 354, "Van 2 ngả (lỏng) " + (g.liq === "open" ? "mở" : g.liq === "crack" ? "mở 90°" : "khóa"), { fs: 10, anchor: "end" });
      V("circle", { cx: 452, cy: 300, r: 6, fill: g.vnap === 2 ? "#2d8a4e" : g.vnap === 1 ? "#f0a400" : "#777" }, stage);
      txt(stage, 434, 290, "Van nạp: " + ["đóng", "chạm kim ty", "mở thêm 90°"][g.vnap], { fs: 10, anchor: "end" });
      // đồng hồ số
      V("rect", { x: 370, y: 14, width: 262, height: 100, rx: 8, fill: "#1f2a33" }, stage);
      txt(stage, 380, 38, "Áp suất thấp áp: " + vacTxt(g.P), { fill: "#9ef0b6", fs: 13, fw: "bold" });
      txt(stage, 380, 58, "Thời gian: " + fmt(g.t, 1) + " phút · đã hút: " + fmt(g.evac + g.evacSlow, 1) + " phút", { fill: "#e8eef2", fs: 11 });
      txt(stage, 380, 78, g.mark !== null ? "Kim đã đánh dấu – giữ " + fmt(g.holdT, 1) + " phút, thay đổi " + fmt(rise() / 14.7 * 76, 1) + " cmHg" : "Chưa đánh dấu vị trí kim", { fill: "#ffd98a", fs: 10 });
      txt(stage, 380, 98, "Ống dài " + fmt(st.L || 7, 1) + " m → hút tối thiểu " + tmin + " phút", { fill: "#e8eef2", fs: 10 });
      if (g.seen) Object.keys(g.seen).forEach(function (k, i) { if (st.leaks[k] === false) return; txt(stage, 470, 395 + i * 0, "🫧 xì: " + JOINTS[k], { fs: 10, fill: C.bad }); });
      info.innerHTML = SIM.mode === "learn" ? "<b>Gợi ý:</b> " + nextHint() : "";
    }
    function nextHint() {
      if (!g.checked0) return "Kiểm tra kim đồng hồ ở 0 và các van đều đóng.";
      if (!g.blue || !g.yellow) return "Lắp dây xanh vào cửa nạp, dây vàng vào bơm.";
      if (!g.stopped && !g.pump) return "Bật bơm, sau đó mở van LO, rồi mở van nạp (chạm kim ty, vặn thêm 90°).";
      if (g.pump && (!g.LO || g.vnap < 2)) return "Mở van LO, mở van nạp thêm 90° sau khi chạm kim ty.";
      if (g.pump && g.evac < tmin) return "Tua thời gian – hút tối thiểu " + tmin + " phút.";
      if (g.pump) return "Đủ thời gian: đóng van LO → nới dây vàng ở bơm → tắt bơm.";
      if (g.mark === null && g.concl !== "ok") return "Dán băng keo đánh dấu kim, tua 5 phút, rồi kết luận.";
      if (g.concl !== "ok") return "Tua đủ 5 phút, quan sát kim rồi kết luận.";
      if (!g.t1) return "Mở van ống lỏng 90°, đóng lại sau 5 giây (30 – 40 psi).";
      if (!g.full) return "Bôi xà phòng đủ 6 vị trí; nếu xì thì xử lý; sau đó mở hoàn toàn 2 van.";
      return "Bôi xà phòng lại 6 vị trí (lần 2), lắp nắp van bằng 2 cờ lê, bấm Hoàn tất.";
    }
    upd();
  } };
};
/* ---------- Nạp bổ sung ---------- */
T.charge = function (o) {
  return T.param({ title: o.title, hint: o.hint, crit: o.crit,
    fields: [{ k: "m", label: "Lượng R32 nạp bổ sung (g)", type: "number", min: 0, max: 500, step: 5, val: 0, unit: "g" }],
    scene: function (s, v, st) { stageInit(s); V("rect", { x: 0, y: 0, width: 640, height: 420, fill: "#f4f7f9" }, s);
      txt(s, 320, 40, "Ống thực tế L = " + fmt(st.L, 1) + " m · Máy FTKC25UAVMV (R32)", { anchor: "middle", fs: 15, fw: "bold" });
      txt(s, 320, 70, "Nhãn máy: nạp sẵn cho 10 m · nạp thêm 20 g/m · L max 15 m", { anchor: "middle", fs: 13 });
      V("rect", { x: 250, y: 220, width: 140, height: 30, rx: 4, fill: "#37474f" }, s); txt(s, 320, 240, fmt(v.m) + " g", { anchor: "middle", fill: "#9ef0b6", fs: 16, fw: "bold" });
      V("rect", { x: 280, y: 110, width: 80, height: 110, rx: 20, fill: "#4fc3f7", stroke: "#0277bd" }, s); txt(s, 320, 170, "R32", { anchor: "middle", fill: "#fff", fs: 18, fw: "bold" }); txt(s, 320, 280, "Cân điện tử", { anchor: "middle", fs: 12 }); },
    check: function (v, st) { var need = Math.max(0, (st.L - 10) * 20); st.charged = v.m; st.need = need; return Math.abs(v.m - need) <= 5 ? [] : [[o.item, "Nạp bổ sung " + v.m + " g – đúng phải là (" + fmt(st.L, 1) + " − 10) × 20 = " + need + " g"]]; },
    oneShot: true, okmsg: "Nạp bổ sung đúng khối lượng." });
};
/* ---------- Đo thông số vận hành ---------- */
function makeReadings(st) {
  var need = st.need || 0, ch = st.charged === undefined ? need : st.charged; var pre = 650; var r = (pre + ch - (st.leakLeft ? 120 : 0)) / (pre + need);
  var P = 118 + (r - 1) * 160 + rnd(-3, 3); P = Math.round(P * 2) / 2; var ts = tsatR32(P);
  var sh = r < .97 ? 6 + (1 - r) * 60 : r > 1.03 ? Math.max(.5, 6 - (r - 1) * 90) : rnd(4.5, 6.5); var tr = Math.round((ts + sh) * 10) / 10;
  var A = Math.round(rnd(31, 34) * 10) / 10, B = Math.round((A + rnd(.5, 2.5)) * 10) / 10, Cc = Math.round((B + rnd(7, 9) * (r > 1.03 ? 1.15 : r < .97 ? .8 : 1)) * 10) / 10;
  var ti = Math.round(rnd(26.5, 28) * 10) / 10, dt = r < .97 ? rnd(5, 7) : rnd(9.5, 12), to = Math.round((ti - dt) * 10) / 10;
  var Id = 4.2, I = Math.round(Id * (r > 1.03 ? 1.12 : r < .97 ? .82 : rnd(.86, .95)) * 100) / 100;
  return { P: P, ts: Math.round(ts * 10) / 10, tr: tr, A: A, B: B, C: Cc, ti: ti, to: to, I: I, Id: Id, kind: r < .97 ? 'low' : r > 1.03 ? 'high' : 'ok', U0: Math.round(rnd(222, 228)), U1: Math.round(rnd(216, 222)), R: Math.round(rnd(20, 99)), ok: r >= .97 && r <= 1.03 };
}
function tsatR32(psig) { var p = (psig + 14.696) / 14.5038, P = R32.P, Tt = R32.T; for (var i = 1; i < P.length; i++) if (p <= P[i]) return Tt[i - 1] + (Tt[i] - Tt[i - 1]) * (p - P[i - 1]) / (P[i] - P[i - 1]); return Tt[Tt.length - 1]; }
T.measure = function (o) {
  return { title: o.title, hint: o.hint, brief: o.brief, crit: o.crit, run: function (panel, stage, done) {
    var st = SIM.st, R = st.read = makeReadings(st);
    stageInit(stage); V("rect", { x: 0, y: 0, width: 640, height: 420, fill: "#f4f7f9" }, stage);
    indoorUnit(stage, 40, 40, 230, 70, { label: "FTKC25UAVMV" }); outdoorUnit(stage, 400, 210, 190, 140, { label: "RKC25UAVMV" });
    function inst(x, y, t, v, col) { V("rect", { x: x, y: y, width: 150, height: 40, rx: 6, fill: "#1f2a33" }, stage); txt(stage, x + 8, y + 15, t, { fill: "#cfd8dc", fs: 10 }); txt(stage, x + 8, y + 33, v, { fill: col || "#9ef0b6", fs: 14, fw: "bold" }); }
    inst(30, 125, "Nhiệt kế – gió vào DL", fmt(R.ti, 1) + " °C"); inst(190, 125, "Nhiệt kế – gió ra DL", fmt(R.to, 1) + " °C");
    inst(30, 190, "Đồng hồ thấp áp (R32)", fmt(R.P, 1) + " psig", "#82b1ff"); inst(190, 190, "Nhiệt kế – ống ga về", fmt(R.tr, 1) + " °C");
    inst(30, 255, "Ampe kìm (định mức " + fmt(R.Id, 1) + " A)", fmt(R.I, 2) + " A", "#ffd98a"); inst(190, 255, "Vôn kế – máy nén dừng / chạy", R.U0 + " / " + R.U1 + " V", "#ffd98a");
    inst(30, 320, "Mêgômmét 500 V – nguồn", R.R + " MΩ", "#ffd98a");
    inst(400, 40, "[A] Môi trường ngoài trời", fmt(R.A, 1) + " °C"); inst(400, 95, "[B] Gió hút dàn nóng", fmt(R.B, 1) + " °C"); inst(400, 150, "[C] Gió thổi dàn nóng", fmt(R.C, 1) + " °C");
    txt(stage, 320, 410, "Máy chạy làm lạnh 16 °C, quạt cao, sau 15 phút", { anchor: "middle", fs: 11 });
    var tb = E("table", { cls: "mtab" }); var F = [["P", "Áp suất thấp áp (psig)"], ["ts", "Nhiệt độ bão hòa t₀ (°C)"], ["tr", "Nhiệt độ ống ga về (°C)"], ["sh", "Độ quá nhiệt SH (K)"], ["ab", "|A − B| dàn nóng (°C)"], ["cb", "C − B dàn nóng (°C)"], ["dt", "Δt dàn lạnh (°C)"], ["ip", "Dòng điện / định mức (%)"], ["R", "Cách điện (MΩ)"]];
    var inp = {}; F.forEach(function (f) { var tr = E("tr"); tr.appendChild(E("td", null, f[1])); var td = E("td"); var i = E("input", { type: "number", step: "0.1" }); inp[f[0]] = i; td.appendChild(i); tr.appendChild(td); tb.appendChild(tr); });
    panel.appendChild(E("div", { cls: "q" }, "Ghi bảng thông số vận hành (đọc trên dụng cụ đo, tra bảng R32 để có t₀):"));
    var tt = "<details class='r32'><summary>Bảng áp suất – nhiệt độ bão hòa R32</summary><table class='mtab'>"; [-4, -2, 0, 2, 4, 6, 8, 10, 12].forEach(function (t) { var p = R32.P[R32.T.indexOf(t)] * 14.5038 - 14.696; tt += "<tr><td>" + t + " °C</td><td>" + fmt(p, 1) + " psig</td></tr>"; }); tt += "</table></details>";
    panel.appendChild(tb); panel.insertAdjacentHTML("beforeend", tt);
    var ev = E("select"); [["", "— Kết luận —"], ["ok", "Máy vận hành ĐẠT"], ["low", "KHÔNG ĐẠT – nghi thiếu gas"], ["high", "KHÔNG ĐẠT – nghi dư gas"]].forEach(function (p) { ev.appendChild(E("option", { value: p[0] }, p[1])); }); panel.appendChild(ev);
    var b = E("button", { cls: "btn pri" }, "Ghi bảng & kết luận"); panel.appendChild(b);
    b.onclick = function () { var exp = { P: R.P, ts: R.ts, tr: R.tr, sh: R.tr - R.ts, ab: Math.abs(R.A - R.B), cb: R.C - R.B, dt: R.ti - R.to, ip: R.I / R.Id * 100, R: R.R };
      var tol = { P: 1, ts: 1.2, tr: .3, sh: 1.5, ab: .3, cb: .3, dt: .3, ip: 2, R: 1 }; var bad = [];
      F.forEach(function (f) { var x = parseFloat(String(inp[f[0]].value).replace(",", ".")); var okk = isFinite(x) && Math.abs(x - exp[f[0]]) <= tol[f[0]]; inp[f[0]].className = okk ? "c" : "x"; if (!okk) bad.push(f[1] + (SIM.mode === "learn" ? " (đúng ≈ " + fmt(exp[f[0]], 1) + ")" : "")); inp[f[0]].disabled = true; });
      var right = R.kind;
      if (bad.length) SIM.fault(o.item, "Bảng dữ liệu chưa đúng / thiếu: " + bad.join("; "));
      if (ev.value !== right) SIM.fault(o.item2 || o.item, "Kết luận vận hành sai" + (SIM.mode === "learn" ? " – đúng là: " + ev.options[["", "ok", "low", "high"].indexOf(right)].text : ""));
      if (o.chargeItem && !R.ok) SIM.fault(o.chargeItem, "Lượng gas trong máy không đúng – thông số vận hành ngoài tiêu chuẩn");
      ev.disabled = true; b.remove(); SIM.msg(!bad.length && ev.value === right ? "✔ Ghi bảng và kết luận đúng." : (SIM.mode === "learn" ? "✗ " + bad.join("<br>✗ ") : "Đã ghi nhận."), !bad.length && ev.value === right ? "ok" : (SIM.mode === "learn" ? "bad" : "")); done(); };
  } };
};
