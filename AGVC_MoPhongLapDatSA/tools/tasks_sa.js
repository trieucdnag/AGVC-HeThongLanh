/* Công việc riêng SkyAir: thử kín nitơ 3 bước + hút chân không ≥ 2 giờ, nạp bổ sung theo bảng, đo thông số vận hành */
"use strict";
var JSA = { DLl: "Rắc co ống lỏng – dàn lạnh", DLh: "Rắc co ống hơi – dàn lạnh", TF: "Khớp nối Tightfit đường ống hơi", W: "Mối hàn ống lỏng", DNl: "Rắc co ống lỏng – van chặn dàn nóng", DNh: "Rắc co ống hơi – van chặn dàn nóng" };
function fmtP(P) { return P < -0.0005 ? fmt(P, 3) + " MPa (chân không)" : fmt(P, 2) + " MPa"; }
T.nitro = function (o) {
  return { title: o.title, hint: o.hint, brief: o.brief, crit: o.crit, run: function (panel, stage, done) {
    var st = SIM.st, g = st.n = { P: 0, chk: false, blue: false, red: false, pumpHose: false, liq: false, LO: false, HI: false, n2: false, reg: 0, steps: { 1: 0, 2: 0, 3: 0 }, lastStep: 0,
      iso: false, held: 0, mark: null, concl1: "", soap: {}, vented: false, pump: false, vac0: null, vacT: 0, stopped: false, hold2: 0, concl2: "", t: 0 };
    st.leaks = st.leaks || {}; var design = 4.0;
    var info = E("div", { cls: "ginfo" }); panel.appendChild(info); var groups = {};
    function grp(n) { var d = E("div", { cls: "grp" }, "<div class='gt'>" + n + "</div>"); panel.appendChild(d); groups[n] = d; }
    function A(gn, t, f, cls) { var b = E("button", { cls: "act" + (cls ? " " + cls : "") }, t); b.onclick = function () { f(); upd(); }; groups[gn].appendChild(b); return b; }
    function leak() { return Object.keys(st.leaks).some(function (k) { return st.leaks[k]; }); }
    function adv(min) {
      var h = .5, n = Math.max(1, Math.round(min / h)), hh = min / n;
      for (var i = 0; i < n; i++) {
        g.t += hh;
        if (g.n2 && g.HI && g.red && g.blue && !g.pump) { g.P = g.reg; if (g.reg > 0) { var k = g.reg === .3 ? 1 : g.reg === 1.5 ? 2 : g.reg >= 4 ? 3 : 0; if (k) g.steps[k] += hh; } }
        else if (g.pump && g.LO && g.pumpHose && g.blue) { g.P = -0.1 + (g.P + 0.1) * Math.exp(-hh / 3); if (g.P < -0.0995) { if (g.vac0 === null) g.vac0 = g.t; g.vacT += hh; } }
        else if (g.P > 0 && leak()) { g.P = Math.max(0, g.P - (g.P > 2 ? .0012 : .0004) * hh); }
        else if (g.P < 0 && !g.pump && leak()) { g.P = Math.min(0, g.P + .0008 * hh); }
        if (g.iso && g.P > 0) g.held += hh; if (g.stopped && !g.pump) g.hold2 += hh;
      }
    }
    grp("1. Chuẩn bị – kết nối thử kín");
    A("1. Chuẩn bị – kết nối thử kín", "Kiểm tra van chặn đường lỏng, đường hơi đang ĐÓNG", function () { g.chk = true; SIM.addLog("Van chặn hai đường đang đóng."); });
    A("1. Chuẩn bị – kết nối thử kín", "Nối dây ga (đầu có ti) từ đồng hồ vào cửa dịch vụ đường về (van chặn ống hơi)", function () { g.blue = true; });
    A("1. Chuẩn bị – kết nối thử kín", "Nối dây phía cao áp (HI) của đồng hồ vào van giảm áp chai nitơ", function () { g.red = true; });
    A("1. Chuẩn bị – kết nối thử kín", "Nối dây phía cao áp (HI) vào máy hút chân không", function () { SIM.fault("S31", "Thử kín: dây phía cao áp phải nối chai nitơ (máy hút chân không nối phía hạ áp khi hút)"); });
    grp("2. Van đồng hồ – chai nitơ");
    A("2. Van đồng hồ – chai nitơ", "Mở van HI", function () { g.HI = true; }); A("2. Van đồng hồ – chai nitơ", "Đóng van HI", function () { g.HI = false; if (g.n2) { g.iso = false; } else if (g.P > 0) g.iso = true; });
    A("2. Van đồng hồ – chai nitơ", "Mở van LO", function () { if (g.P > 1) SIM.fault("S31", "Mở van hạ áp khi đang thử nitơ áp cao – đồng hồ thấp áp / máy hút có thể hỏng"); g.LO = true; });
    A("2. Van đồng hồ – chai nitơ", "Đóng van LO", function () { g.LO = false; if (g.pump && g.vac0 !== null) { g.stopped = true; } });
    [[.3, "0,3 MPa (bước 1)"], [1.5, "1,5 MPa (bước 2)"], [4.0, "4,0 MPa – áp suất thiết kế trên nhãn (bước 3)"], [5.0, "5,0 MPa"]].forEach(function (x) {
      A("2. Van đồng hồ – chai nitơ", "Mở van chai, chỉnh van giảm áp → " + x[1], function () {
        if (!(g.blue && g.red)) { SIM.msg("Chưa kết nối đủ dây đồng hồ – chai nitơ.", "bad"); return; }
        if (!g.chk) SIM.fault("S31", "Không kiểm tra van chặn đã đóng trước khi nén nitơ");
        if (!g.HI) SIM.msg("Van HI đang đóng – nitơ chưa vào hệ thống.", "");
        if (g.LO) SIM.fault("S31", "Van LO đang mở khi nén nitơ (phải đóng van hạ áp, mở van cao áp)");
        var k = x[0] === .3 ? 1 : x[0] === 1.5 ? 2 : x[0] === 4 ? 3 : 4;
        if (k === 4) SIM.fault("S33", "Nén nitơ 5,0 MPa vượt áp suất thiết kế 4,0 MPa ghi trên nhãn dàn nóng");
        if (k >= 2 && k <= 3 && g.steps[k - 1] < 3) SIM.fault("S32", "Tăng áp " + x[1] + " khi chưa giữ bước trước đủ 3 phút (0,3 MPa → 3 phút → 1,5 MPa → 3 phút → áp thiết kế)");
        g.n2 = true; g.reg = x[0]; g.iso = false; g.mark = null; g.held = 0; if (g.HI) g.P = x[0]; g.lastStep = Math.max(g.lastStep, k); });
    });
    A("2. Van đồng hồ – chai nitơ", "Khóa van chai nitơ và van HI (cô lập hệ thống)", function () { g.n2 = false; g.HI = false; if (g.P > 0) { g.iso = true; g.mark = g.P; g.held = 0; SIM.addLog("Cô lập hệ thống ở " + fmtP(g.P) + " – ghi nhận áp suất."); } });
    grp("3. Theo dõi thời gian");
    ["+1 phút", "+3 phút", "+1 giờ", "+6 giờ"].forEach(function (t) { A("3. Theo dõi thời gian", "⏩ " + t, function () { adv(t === "+1 phút" ? 1 : t === "+3 phút" ? 3 : t === "+1 giờ" ? 60 : 360); }); });
    grp("4. Đánh giá thử kín – thử xà phòng");
    A("4. Đánh giá thử kín – thử xà phòng", "Kết luận: áp suất KHÔNG giảm – hệ thống kín", function () {
      if (g.lastStep < 3 || !g.iso) SIM.fault("S32", "Kết luận khi chưa nén đến áp suất thiết kế và cô lập hệ thống");
      else if (g.held < 120) SIM.fault("S32", "Giữ áp suất thiết kế " + fmt(g.held / 60, 1) + " giờ – yêu cầu 2 ~ 24 giờ");
      if (g.mark !== null && g.mark - g.P > .02) SIM.fault("S35", "Áp suất đã giảm " + fmt(g.mark - g.P, 2) + " MPa nhưng vẫn kết luận kín");
      g.concl1 = "ok"; });
    A("4. Đánh giá thử kín – thử xà phòng", "Kết luận: áp suất GIẢM – tìm chỗ xì", function () { if (g.mark === null || g.mark - g.P <= .02) { SIM.fault("S34", "Đánh giá sai: áp suất không giảm"); return; } SIM.msg("Đúng – áp suất giảm. Bôi xà phòng các mối nối để tìm chỗ xì.", "ok"); g.concl1 = "leak"; });
    Object.keys(JSA).forEach(function (k) { A("4. Đánh giá thử kín – thử xà phòng", "🫧 " + JSA[k], function () { if (g.P <= .05) { SIM.msg("Không có áp suất dương – không thử xà phòng được.", "bad"); return; } g.soap[k] = 1; SIM.msg(st.leaks[k] ? "🫧🫧 Bọt khí sủi tại <b>" + JSA[k] + "</b> – xì!" : "Kín tại " + JSA[k] + ".", st.leaks[k] ? "bad" : "ok"); }, "sm"); });
    A("4. Đánh giá thử kín – thử xà phòng", "🔧 Xả nitơ, làm lại mối nối xì, thử lại từ bước 1", function () { if (!leak()) { SIM.msg("Không có mối nối xì.", ""); return; }
      if (st.penalize) SIM.fault("S35", "Có mối nối rò rỉ khi thử kín"); Object.keys(st.leaks).forEach(function (k) { st.leaks[k] = false; });
      g.P = 0; g.n2 = false; g.reg = 0; g.steps = { 1: 0, 2: 0, 3: 0 }; g.lastStep = 0; g.iso = false; g.mark = null; g.held = 0; g.concl1 = ""; g.soap = {}; SIM.addLog("Đã làm lại mối nối – thử kín lại từ bước 1."); });
    A("4. Đánh giá thử kín – thử xà phòng", "Lau sạch xà phòng, xả nitơ khỏi hệ thống", function () {
      var miss = Object.keys(JSA).filter(function (k) { return !g.soap[k]; }); if (miss.length) SIM.fault("S34", "Thử xà phòng bỏ sót: " + miss.map(function (k) { return JSA[k]; }).join(", "));
      if (g.concl1 !== "ok") SIM.fault("S32", "Xả nitơ khi chưa hoàn tất đánh giá thử kín");
      if (leak()) SIM.fault("S35", "Còn mối nối rò rỉ sau thử kín");
      g.P = 0; g.n2 = false; g.vented = true; g.iso = false; });
    grp("5. Hút chân không");
    A("5. Hút chân không", "Nối phía van hạ áp (LO) của đồng hồ với máy hút chân không", function () { g.pumpHose = true; });
    A("5. Hút chân không", "Nối thêm dây vào cửa dịch vụ van chặn đường lỏng (hút cả 2 đường)", function () { g.liq = true; });
    A("5. Hút chân không", "▶ Bật máy hút chân không", function () { if (!g.vented) SIM.fault("S36", "Hút chân không khi chưa xả nitơ / chưa hoàn tất thử kín"); if (g.HI) SIM.fault("S36", "Van HI đang mở khi hút chân không (đóng van cao áp, mở van hạ áp)"); g.pump = true; });
    A("5. Hút chân không", "■ Tắt máy hút chân không", function () { if (g.LO) SIM.fault("S37", "Tắt máy hút khi van hạ áp còn mở – không khí, dầu bơm hồi vào hệ thống"); if (g.vacT < 120) SIM.fault("S36", "Sau khi đạt −0,1 MPa chỉ hút thêm " + fmt(g.vacT, 0) + " phút – yêu cầu ít nhất 2 giờ"); if (!g.liq) SIM.fault("S36", "Chỉ hút chân không phía đường hơi – phải hút cả đường lỏng và đường hơi"); g.pump = false; g.stopped = true; g.hold2 = 0; g.mark2 = g.P; });
    A("5. Hút chân không", "Kết luận: giữ vài phút, áp suất không tăng – đạt", function () { if (!g.stopped || g.pump) { SIM.msg("Chưa dừng máy hút.", "bad"); return; } if (g.hold2 < 5) SIM.fault("S37", "Chưa giữ trạng thái chân không vài phút để kiểm tra"); if (g.P - g.mark2 > .002) SIM.fault("S37", "Áp suất đã tăng sau khi dừng hút nhưng vẫn kết luận đạt"); g.concl2 = "ok";
      panel.querySelectorAll("button.act").forEach(function (b) { b.disabled = true; }); SIM.msg("Hoàn tất thử kín – hút chân không.", "ok"); st.leakLeft = leak(); done(); });
    function upd() {
      while (stage.firstChild) stage.removeChild(stage.firstChild); bg(stage, "#f4f7f9");
      dialMPa(stage, 150, 95, 70, g.P, "HỆ THỐNG", "#c5221f", 5);
      V("rect", { x: 100, y: 175, width: 110, height: 36, rx: 8, fill: "#cfd6dc", stroke: "#7d8a94" }, stage);
      V("rect", { x: 108, y: 183, width: 22, height: 20, rx: 4, fill: g.LO ? "#1e5bd6" : "#99a" }, stage); V("rect", { x: 180, y: 183, width: 22, height: 20, rx: 4, fill: g.HI ? "#c5221f" : "#99a" }, stage);
      txt(stage, 119, 226, "LO " + (g.LO ? "mở" : "đóng"), { anchor: "middle", fs: 10 }); txt(stage, 191, 226, "HI " + (g.HI ? "mở" : "đóng"), { anchor: "middle", fs: 10 });
      V("rect", { x: 280, y: 60, width: 34, height: 130, rx: 14, fill: "#1565c0" }, stage); txt(stage, 297, 205, "N₂", { anchor: "middle", fs: 12, fw: "bold" }); V("rect", { x: 284, y: 44, width: 26, height: 16, fill: g.n2 ? "#2e7d32" : "#555" }, stage);
      txt(stage, 297, 36, g.n2 ? "giảm áp " + fmt(g.reg, 1) + " MPa" : "chai khóa", { anchor: "middle", fs: 10 });
      if (g.red) V("path", { d: "M202,193 C240,193 260,60 290,52", stroke: "#c5221f", "stroke-width": 5, fill: "none" }, stage);
      V("rect", { x: 40, y: 330, width: 130, height: 56, rx: 8, fill: g.pump ? "#2d8a4e" : "#5f6b76" }, stage); txt(stage, 105, 362, "Máy hút CK " + (g.pump ? "CHẠY" : "dừng"), { anchor: "middle", fill: "#fff", fs: 11 });
      if (g.pumpHose) V("path", { d: "M119,211 C119,280 100,300 100,330", stroke: "#e8b400", "stroke-width": 5, fill: "none" }, stage);
      outdoorUnit(stage, 440, 230, 180, 150, { label: "Dàn nóng RZF71" });
      V("rect", { x: 410, y: 300, width: 26, height: 20, fill: "#8d6e63" }, stage); txt(stage, 405, 296, "Van chặn ống hơi", { fs: 10, anchor: "end" });
      V("rect", { x: 410, y: 345, width: 26, height: 18, fill: "#8d6e63" }, stage); txt(stage, 405, 374, "Van chặn ống lỏng", { fs: 10, anchor: "end" });
      if (g.blue) V("path", { d: "M130,211 C150,300 340,290 412,310", stroke: "#1e5bd6", "stroke-width": 5, fill: "none" }, stage);
      if (g.liq) V("path", { d: "M140,211 C170,330 330,350 412,354", stroke: "#1e5bd6", "stroke-width": 4, fill: "none", "stroke-dasharray": "7 3" }, stage);
      V("rect", { x: 360, y: 20, width: 270, height: 100, rx: 8, fill: "#1f2a33" }, stage);
      txt(stage, 370, 44, "Áp suất: " + fmtP(g.P), { fill: "#9ef0b6", fs: 13, fw: "bold" });
      txt(stage, 370, 64, "Thời gian: " + (g.t >= 60 ? fmt(g.t / 60, 1) + " giờ" : fmt(g.t, 0) + " phút") + " · bước đạt: " + (g.lastStep > 3 ? "quá áp" : g.lastStep), { fill: "#e8eef2", fs: 11 });
      txt(stage, 370, 84, g.iso ? "Cô lập ở " + fmt(g.mark, 2) + " MPa · giữ " + fmt(g.held / 60, 1) + " h · giảm " + fmt(Math.max(0, g.mark - g.P), 3) + " MPa" : g.vac0 !== null ? "Đã đạt −0,1 MPa · hút thêm " + fmt(g.vacT, 0) + " phút" : "—", { fill: "#ffd98a", fs: 10.5 });
      txt(stage, 370, 104, "B1: 0,3 MPa 3 ph · B2: 1,5 MPa 3 ph · B3: 4,0 MPa 2 ~ 24 h", { fill: "#cfd8dc", fs: 9.5 });
      info.innerHTML = SIM.mode === "learn" ? "<b>Gợi ý:</b> " + hint() : "";
    }
    function hint() {
      if (!g.chk) return "Kiểm tra van chặn hai đường đang đóng.";
      if (!g.blue || !g.red) return "Nối dây ga (đầu có ti) vào cửa dịch vụ đường về; dây phía cao áp vào chai nitơ.";
      if (g.lastStep < 3) return "Mở van HI (LO đóng), nén từng bước: 0,3 MPa → giữ 3 phút → 1,5 MPa → giữ 3 phút → 4,0 MPa.";
      if (!g.iso && g.concl1 === "") return "Khóa van chai nitơ và van HI để cô lập, theo dõi 2 ~ 24 giờ.";
      if (g.concl1 === "") return "Theo dõi áp suất (≥ 2 giờ), rồi kết luận.";
      if (!g.vented) return "Thử xà phòng đủ 6 vị trí (xử lý nếu xì), lau sạch, xả nitơ.";
      if (!g.pumpHose || !g.liq) return "Nối phía LO với máy hút chân không, nối thêm cửa dịch vụ đường lỏng.";
      if (!g.pump && !g.stopped) return "Mở van LO (HI đóng), bật máy hút chân không.";
      if (g.pump && g.vacT < 120) return "Hút đến −0,1 MPa rồi hút tiếp ít nhất 2 giờ.";
      if (g.pump) return "Đóng van LO, tắt máy hút.";
      return "Giữ vài phút (tua +3 phút), kiểm tra áp suất không tăng rồi kết luận.";
    }
    upd();
  } };
};
/* Nạp bổ sung theo bảng (RZF71: 30 < L < 40 m: 0,25 kg; 40 ≤ L < 50 m: 0,5 kg) */
function needSA(L) { return L <= 30 ? 0 : L < 40 ? .25 : L < 50 ? .5 : -1; }
T.chargeSA = function (o) {
  return T.param({ title: o.title, hint: o.hint, crit: o.crit, oneShot: true,
    fields: [{ k: "m", label: "Lượng R32 nạp bổ sung", type: "select", val: "", opts: [["", "— chọn —"], ["0", "Không cần nạp bổ sung"], ["0.25", "0,25 kg"], ["0.5", "0,5 kg"], ["1", "1,0 kg"], ["gm", "20 g/m × chiều dài vượt 10 m"]] }],
    scene: function (s, v, st) { bg(s, "#f4f7f9"); txt(s, 320, 40, "Dàn nóng RZF71 (R32) · chiều dài đường ống lỏng thực tế L = " + fmt(st.L, 1) + " m", { anchor: "middle", fs: 14, fw: "bold" });
      var rows = [["Chiều dài đường ống", "Lượng nạp thêm"], ["L ≤ 30 m", "Không nạp thêm"], ["30 m < L < 40 m", "0,25 kg"], ["40 m ≤ L < 50 m", "0,5 kg"]];
      rows.forEach(function (r, i) { V("rect", { x: 170, y: 70 + i * 30, width: 300, height: 30, fill: i ? "#fff" : "#eaf1f8", stroke: "#c5ced6" }, s); txt(s, 180, 90 + i * 30, r[0], { fs: 12, fw: i ? "normal" : "bold" }); txt(s, 330, 90 + i * 30, r[1], { fs: 12, fw: i ? "normal" : "bold" }); });
      txt(s, 320, 210, "Bảng nạp bổ sung RZF50, 60, 71, 100 (tài liệu Daikin, ống kích cỡ tiêu chuẩn)", { anchor: "middle", fs: 11 });
      V("rect", { x: 280, y: 240, width: 80, height: 100, rx: 20, fill: "#4fc3f7", stroke: "#0277bd" }, s); txt(s, 320, 295, "R32", { anchor: "middle", fill: "#fff", fs: 16, fw: "bold" }); V("rect", { x: 250, y: 340, width: 140, height: 26, fill: "#37474f" }, s); txt(s, 320, 358, v.m && v.m !== "gm" ? fmt(parseFloat(v.m) * 1000) + " g" : "— g", { anchor: "middle", fill: "#9ef0b6", fs: 14, fw: "bold" }); },
    check: function (v, st) { var n = needSA(st.L); st.charged = v.m === "gm" ? -1 : parseFloat(v.m || "-9"); st.need = n; return st.charged === n ? [] : [[o.item, "Nạp bổ sung sai – L = " + fmt(st.L, 1) + " m thì " + (n === 0 ? "không cần nạp thêm" : "nạp thêm " + fmt(n, 2) + " kg") + " (20 g/m chỉ áp dụng RNQ09-26)"]]; } });
};
/* Bảng thông số vận hành SkyAir */
function tsatMPa(Pg) { var p = (Pg + .1013) * 10, P = R32.P, Tt = R32.T; for (var i = 1; i < P.length; i++) if (p <= P[i]) return Tt[i - 1] + (Tt[i] - Tt[i - 1]) * (p - P[i - 1]) / (P[i] - P[i - 1]); return Tt[Tt.length - 1]; }
function readSA(st) {
  var need = st.need || 0, ch = st.charged === undefined ? need : st.charged; var r = st.leakLeft ? .85 : ch < 0 ? .9 : 1 + (ch - need) / 2.2;
  var kind = r < .97 ? "low" : r > 1.03 ? "high" : "ok";
  var Pd = Math.round((2.62 + (r - 1) * 1.6 + rnd(-.03, .03)) * 100) / 100, Ps = Math.round((0.86 + (r - 1) * 1.1 + rnd(-.02, .02)) * 100) / 100;
  var td = tsatMPa(Pd), ts = tsatMPa(Ps); var sh = kind === "low" ? rnd(11, 15) : kind === "high" ? rnd(.5, 1.5) : rnd(4, 7), sc = kind === "low" ? rnd(1, 2) : kind === "high" ? rnd(10, 13) : rnd(4, 7);
  var ti = Math.round(rnd(26.5, 28) * 10) / 10, to = Math.round((ti - (kind === "low" ? rnd(5, 7) : rnd(9.5, 12))) * 10) / 10;
  var Id = 7.6, I = Math.round(Id * (kind === "high" ? 1.13 : kind === "low" ? .8 : rnd(.86, .95)) * 10) / 10;
  return { Pd: Pd, Ps: Ps, td: Math.round(td * 10) / 10, ts: Math.round(ts * 10) / 10, tr: Math.round((ts + sh) * 10) / 10, tl: Math.round((td - sc) * 10) / 10, ti: ti, to: to, I: I, Id: Id, U: Math.round(rnd(222, 232)), R: Math.round(rnd(20, 99)), kind: kind };
}
T.measureSA = function (o) {
  return { title: o.title, hint: o.hint, crit: o.crit, run: function (panel, stage, done) {
    var R = SIM.st.read = readSA(SIM.st); bg(stage, "#f4f7f9");
    cassette(stage, 40, 30, 90, { label: "DL" }); outdoorUnit(stage, 450, 250, 170, 130, { label: "RZF71" });
    function inst(x, y, t, v, col) { V("rect", { x: x, y: y, width: 182, height: 38, rx: 6, fill: "#1f2a33" }, stage); txt(stage, x + 7, y + 14, t, { fill: "#cfd8dc", fs: 9.5 }); txt(stage, x + 7, y + 31, v, { fill: col || "#9ef0b6", fs: 13, fw: "bold" }); }
    inst(150, 20, "Gió vào dàn lạnh", fmt(R.ti, 1) + " °C"); inst(150, 62, "Gió ra dàn lạnh", fmt(R.to, 1) + " °C");
    inst(20, 140, "Áp suất đường đi (ngưng tụ)", fmt(R.Pd, 2) + " MPa", "#ff8a80"); inst(210, 140, "Áp suất đường về (bay hơi)", fmt(R.Ps, 2) + " MPa", "#82b1ff");
    inst(20, 184, "Nhiệt độ đường về (ống hơi)", fmt(R.tr, 1) + " °C"); inst(210, 184, "Nhiệt độ lỏng trước van tiết lưu", fmt(R.tl, 1) + " °C");
    inst(20, 228, "Ampe kìm (định mức " + fmt(R.Id, 1) + " A)", fmt(R.I, 1) + " A", "#ffd98a"); inst(210, 228, "Điện áp khi vận hành", R.U + " V (đm 230 V)", "#ffd98a");
    inst(20, 272, "Mêgômmét – trước vận hành", R.R + " MΩ", "#ffd98a");
    var F = [["td", "(10) t bão hòa áp suất đường đi (°C)"], ["ts", "(11) t bão hòa áp suất đường về (°C)"], ["sh", "(12) Độ quá nhiệt = (7) − (11) (K)"], ["sc", "(13) Độ quá lạnh = (10) − (9) (K)"], ["dt", "Δt dàn lạnh (°C)"], ["ip", "Dòng điện / định mức (%)"], ["R", "Cách điện (MΩ)"]];
    var tb = E("table", { cls: "mtab" }), inp = {}; F.forEach(function (f) { var tr = E("tr"); tr.appendChild(E("td", null, f[1])); var td = E("td"); var i = E("input", { type: "number", step: "0.1" }); inp[f[0]] = i; td.appendChild(i); tr.appendChild(td); tb.appendChild(tr); });
    panel.appendChild(E("div", { cls: "q" }, "Ghi bảng kiểm tra vận hành (tra bảng R32 để có nhiệt độ bão hòa):")); panel.appendChild(tb);
    var tt = "<details class='r32'><summary>Bảng áp suất (MPa, áp suất dư) – nhiệt độ bão hòa R32</summary><table class='mtab'>"; [-2, 0, 2, 4, 6, 8, 10, 12, 38, 40, 42, 44, 46, 48, 50].forEach(function (t) { tt += "<tr><td>" + t + " °C</td><td>" + fmt(R32.P[R32.T.indexOf(t)] / 10 - .1013, 2) + " MPa</td></tr>"; }); panel.insertAdjacentHTML("beforeend", tt + "</table></details>");
    var ev = E("select"); [["", "— Kết luận —"], ["ok", "Vận hành ĐẠT"], ["low", "KHÔNG ĐẠT – nghi thiếu gas"], ["high", "KHÔNG ĐẠT – nghi dư gas"]].forEach(function (p) { ev.appendChild(E("option", { value: p[0] }, p[1])); }); panel.appendChild(ev);
    var b = E("button", { cls: "btn pri" }, "Ghi bảng & kết luận"); panel.appendChild(b);
    b.onclick = function () { var exp = { td: R.td, ts: R.ts, sh: R.tr - R.ts, sc: R.td - R.tl, dt: R.ti - R.to, ip: R.I / R.Id * 100, R: R.R }, tol = { td: 1.2, ts: 1.2, sh: 1.5, sc: 1.5, dt: .3, ip: 2, R: 1 }, bad = [];
      F.forEach(function (f) { var x = parseFloat(String(inp[f[0]].value).replace(",", ".")); var ok = isFinite(x) && Math.abs(x - exp[f[0]]) <= tol[f[0]]; inp[f[0]].className = ok ? "c" : "x"; inp[f[0]].disabled = true; if (!ok) bad.push(f[1] + (SIM.mode === "learn" ? " (≈ " + fmt(exp[f[0]], 1) + ")" : "")); });
      if (bad.length) SIM.fault(o.item, "Bảng thông số chưa đúng: " + bad.join("; ")); if (ev.value !== R.kind) SIM.fault(o.item, "Kết luận vận hành sai" + (SIM.mode === "learn" ? " – đúng là: " + ev.options[["", "ok", "low", "high"].indexOf(R.kind)].text : ""));
      ev.disabled = true; b.remove(); SIM.msg(!bad.length && ev.value === R.kind ? "✔ Ghi bảng và kết luận đúng." : (SIM.mode === "learn" ? "✗ " + bad.concat(ev.value !== R.kind ? ["Kết luận sai"] : []).join("<br>✗ ") : "Đã ghi nhận."), !bad.length && ev.value === R.kind ? "ok" : (SIM.mode === "learn" ? "bad" : "")); done(); };
  } };
};
